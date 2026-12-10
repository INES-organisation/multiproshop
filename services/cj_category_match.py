"""Catégorie de la boutique où ranger un produit CJ importé, sans la choisir à la main.

Ordre de recherche, du plus sûr au moins sûr :
1. correspondance explicite de la catégorie CJ du produit, puis de ses parents CJ : catégorie de la boutique
   qui porte cet identifiant CJ, ou table de correspondance category_mapping ;
2. où ont été rangés les produits déjà importés de la même catégorie CJ (la catégorie la plus fréquente :
   une catégorie corrigée à la main dans la fiche sert donc aux imports suivants) ;
3. nom de la catégorie CJ (ou de ses parents) identique au nom d'une catégorie de la boutique ;
4. catégorie choisie dans le filtre de la recherche ;
5. Claude (via INES) choisit parmi les catégories actives à partir du titre et du chemin CJ ;
6. à défaut, catégorie « À classer » (masquée), pour ne jamais bloquer l'import.
Une catégorie choisie dans le filtre et plus précise que la correspondance trouvée (sous-catégorie de
celle-ci) l'emporte.
"""
import json
import logging
from collections import Counter

from extensions import cache, db
from models.category import Category

logger = logging.getLogger(__name__)

TREE_KEY = 'cj_category_tree'
FALLBACK_SLUG = 'a-classer'


def cj_tree(api):
    """{identifiant CJ: {'name', 'parent_id', 'path'}} de l'arbre des catégories CJ, gardé 24 h"""
    tree = cache.get(TREE_KEY)
    if tree is None:
        try:
            tree = {c['cj_category_id']: {'name': c.get('name') or '', 'parent_id': c.get('parent_id'),
                                          'path': c.get('path') or c.get('name') or ''}
                    for c in (api.get_categories() or []) if c.get('cj_category_id')}
        except Exception as e:  # arbre indisponible : on se contente de l'identifiant du produit
            logger.warning(f'[CJ catégorie] arbre CJ illisible : {e}')
            tree = {}
        if tree:
            cache.set(TREE_KEY, tree, timeout=24 * 3600)
    return tree


def _chain(cj_id, tree):
    """La catégorie CJ puis ses parents"""
    chain, seen = [], set()
    while cj_id and cj_id not in seen:
        seen.add(cj_id)
        chain.append(cj_id)
        cj_id = (tree.get(cj_id) or {}).get('parent_id')
    return chain


def _mapped(cj_id):
    from models.api_provider import CategoryMapping
    cat = Category.query.filter_by(cj_category_id=cj_id, is_active=True).first()
    if cat:
        return cat
    for m in CategoryMapping.query.filter_by(external_category_id=cj_id).all():
        cat = Category.query.get(m.mps_category_id)
        if cat and cat.is_active:
            return cat
    return None


def _from_past_imports(cj_id):
    from models.product import Product
    needle = '%' + json.dumps({'category_id': cj_id}, ensure_ascii=False)[1:-1] + '%'
    rows = Product.query.with_entities(Product.category_id) \
        .filter(Product.cj_raw_data.like(needle)).limit(200).all()
    counts = Counter(r[0] for r in rows if r[0])
    for cat_id, _ in counts.most_common():
        cat = Category.query.get(cat_id)
        if cat and cat.is_active and cat.slug != FALLBACK_SLUG:
            return cat
    return None


def _by_name(names):
    from sqlalchemy import func, or_
    for name in names:
        name = (name or '').strip().lower()
        if not name:
            continue
        cat = Category.query.filter(Category.is_active.is_(True), or_(
            func.lower(Category.name) == name, func.lower(Category.name_fr) == name)).first()
        if cat:
            return cat
    return None


def _is_under(cat, ancestor):
    while cat is not None:
        if cat.id == ancestor.id:
            return True
        cat = cat.parent
    return False


def _label(cat):
    parts = []
    while cat is not None:
        parts.append(cat.name_fr or cat.name)
        cat = cat.parent
    return ' > '.join(reversed(parts))


def _by_ai(title, cj_path):
    from services import ai_copy
    if not ai_copy.enabled():
        return None
    cats = Category.query.filter(Category.is_active.is_(True), Category.slug != FALLBACK_SLUG).all()
    if not cats or len(cats) > 400:
        return None
    lines = '\n'.join(f'{c.id}: {_label(c)}' for c in sorted(cats, key=_label))
    prompt = (f'Produit : {title}\nCatégorie chez le fournisseur : {cj_path or "inconnue"}\n\n'
              f'Catégories de la boutique (numéro : chemin) :\n{lines}\n\n'
              'Réponds uniquement par le numéro de la catégorie la plus précise qui convient, ou 0 si aucune.')
    try:
        text = ai_copy._generate('Tu ranges des produits dans le catalogue d\'une boutique en ligne française.',
                                 prompt, max_tokens=20)
        cat_id = int(''.join(ch for ch in text if ch.isdigit())[:9] or 0)
    except Exception as e:
        logger.warning(f'[CJ catégorie] choix par Claude impossible : {e}')
        return None
    return next((c for c in cats if c.id == cat_id), None)


def fallback_category():
    cat = Category.query.filter_by(slug=FALLBACK_SLUG).first()
    if not cat:
        cat = Category(name='À classer', slug=FALLBACK_SLUG, level=1, is_active=False, visible=True,
                       description='Produits CJ importés sans catégorie reconnue : à ranger depuis leur fiche.')
        db.session.add(cat)
        db.session.flush()
    return cat


def guess(cj_category_id, api=None, hint=None):
    """(catégorie, source) sans appel coûteux : correspondances, imports passés, noms, filtre. None si rien."""
    tree = cj_tree(api) if api is not None else (cache.get(TREE_KEY) or {})
    chain = _chain(cj_category_id, tree)
    found, source = None, None
    for cj_id in chain:
        found = _mapped(cj_id)
        if found:
            source = 'correspondance'
            break
    if not found and cj_category_id:
        found = _from_past_imports(cj_category_id)
        source = 'imports précédents' if found else None
    if not found:
        found = _by_name([(tree.get(c) or {}).get('name') for c in chain])
        source = 'nom CJ' if found else None
    if hint is not None and (found is None or (hint.id != found.id and _is_under(hint, found))):
        return hint, 'filtre'
    return found, source


def resolve(details, api=None, hint=None):
    """(catégorie, source) pour l'import d'une fiche CJ ; toujours une catégorie"""
    cj_id = details.get('category_id')
    found, source = guess(cj_id, api, hint)
    if found:
        return found, source
    tree = cj_tree(api) if api is not None else {}
    path = (tree.get(cj_id) or {}).get('path') or details.get('category_name') or ''
    found = _by_ai(details.get('name_en') or details.get('name') or '', path)
    if found:
        return found, 'Claude'
    return fallback_category(), 'à classer'
