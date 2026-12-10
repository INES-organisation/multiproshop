"""Catégorie de la boutique pour un produit CJ, sans choix manuel à l'import (« Rechercher sur CJ », sourcing).

Ordre de préférence, d'après l'identifiant de catégorie CJ du produit (categoryId) :
1. La catégorie où sont déjà rangés les produits publiés de la même catégorie CJ (les choix faits en boutique).
2. La correspondance CJ → boutique (category_mapping), remontée jusqu'à la catégorie de la boutique qui
   contient déjà des produits en vente (la correspondance vise souvent une sous-catégorie fine, la boutique
   range plutôt au niveau au-dessus).
3. La catégorie miroir CJ (Category.cj_category_id), remontée de la même façon.
Aucune piste : None, l'import demande alors de choisir la catégorie."""
import json
from collections import Counter, defaultdict

CACHE_KEY = 'cj_category_guess_v1'
CACHE_TIMEOUT = 600


def _cj_category_of(raw):
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except (TypeError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    return data.get('categoryId') or data.get('category_id') or None


def _tables():
    """{catégorie CJ: catégorie boutique la plus utilisée}, {catégorie: parent}, catégories qui contiennent
    des produits en vente. En cache 10 min : la recherche CJ en demande une vingtaine par page."""
    from extensions import cache, db
    from models.category import Category
    from models.product import Product
    try:
        tables = cache.get(CACHE_KEY)
    except Exception:
        tables = None
    if tables:
        return tables
    parents = dict(db.session.query(Category.id, Category.parent_id).all())
    votes = defaultdict(Counter)
    holding = set()
    rows = db.session.query(Product.category_id, Product.cj_raw_data, Product.is_active).filter(
        Product.cj_pid.isnot(None), Product.category_id.isnot(None),
        (Product.is_active == True) | Product.published_at.isnot(None)).all()  # noqa: E712
    for category_id, raw, active in rows:
        if active:
            holding.add(category_id)
        cj = _cj_category_of(raw)
        if cj:
            votes[cj][category_id] += 1
    history = {cj: counter.most_common(1)[0][0] for cj, counter in votes.items()}
    tables = {'history': history, 'parents': parents, 'holding': holding}
    try:
        cache.set(CACHE_KEY, tables, timeout=CACHE_TIMEOUT)
    except Exception:
        pass
    return tables


def _climb(category_id, tables):
    """Première catégorie (elle-même ou un parent) qui contient déjà des produits en vente ; sinon elle-même"""
    parents, holding = tables['parents'], tables['holding']
    current, seen = category_id, set()
    while current and current not in seen:
        if current in holding:
            return current
        seen.add(current)
        current = parents.get(current)
    return category_id


def guess_category_id(cj_category_id):
    """Identifiant de la catégorie de la boutique pour une catégorie CJ, ou None"""
    if not cj_category_id:
        return None
    from models.api_provider import CategoryMapping
    from models.category import Category
    tables = _tables()
    found = tables['history'].get(cj_category_id)
    if found:
        return found
    mapping = CategoryMapping.query.filter_by(external_category_id=cj_category_id).first()
    if mapping and mapping.mps_category_id:
        return _climb(mapping.mps_category_id, tables)
    mirror = Category.query.filter_by(cj_category_id=cj_category_id).first()
    if mirror:
        return _climb(mirror.id, tables)
    return None


def guess_category(cj_category_id):
    """Catégorie (objet) de la boutique pour une catégorie CJ, ou None"""
    from extensions import db
    from models.category import Category
    category_id = guess_category_id(cj_category_id)
    return db.session.get(Category, category_id) if category_id else None

