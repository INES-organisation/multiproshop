"""
Boutiques et vitrines vendues par MultiProShop (admin MPS › Boutiques et vitrines).

- Boutique : un site de vente à part entière, à sa marque, servi par MPS (vitrine/app.py), ex. Sérénis.
- Vitrine : une rubrique « produits » sur un site de l'écosystème dont ce n'est pas le métier principal,
  ex. le Magasin d'ALIAS (tonyalpha80.com) ou le matériel recommandé par DIGITA (digita.buzz).

Dans les deux cas MPS reste le vendeur (prix, paiement, commande CJ, e-mails). Le code (« slug ») est
celui du champ « Vitrines » des fiches produits et du paramètre ?project= de /api/partner/catalogue.
Les secrets (jeton PARTNER_TOKEN_<CODE>, clé de session d'une boutique) restent dans deploy/.env :
cette table ne garde que les réglages et l'état de publication.
"""
import json
import os
from datetime import datetime

from extensions import db

KINDS = {'boutique': 'Boutique', 'vitrine': 'Vitrine'}
STATUSES = {'preparation': 'En préparation', 'en_ligne': 'En ligne', 'pause': 'En pause'}

# Réglages de départ : repris tels quels de ce qui tourne déjà (deploy/.env, vitrine/app.py, partner_api).
# order_label est la mention « Commande passée sur … » des commandes : elle sert à les retrouver par site,
# elle ne change donc jamais après la création.
DEFAULTS = [
    {'slug': 'serenis', 'name': 'Sérénis', 'kind': 'boutique', 'status': 'en_ligne',
     'url': 'https://serenis.multiproshop.com', 'order_label': 'serenis.multiproshop.com',
     'tagline': 'Le rituel du soir : sommeil, détente et cocooning', 'color': '#e0975a',
     'hero_product_id': 21582, 'delivery_days': '12-20', 'ines_prefix': 'SERENIS_'},
    {'slug': 'tonyalpha', 'name': 'ALIAS · Tony Alpha 8.0', 'kind': 'vitrine', 'status': 'preparation',
     'url': 'https://tonyalpha80.com/magasin', 'order_label': 'tonyalpha80.com (ALIAS)',
     'tagline': "Le Magasin « Avec quoi ? » : s'équiper pour lancer et faire tourner son activité",
     'color': '#2563eb', 'delivery_days': '12-20', 'ines_prefix': 'TONYALPHA_'},
    {'slug': 'digita', 'name': 'DIGITA', 'kind': 'vitrine', 'status': 'preparation',
     'url': 'https://digita.buzz/boutique', 'order_label': 'digita.buzz',
     'tagline': "Le matériel recommandé par l'agence : créer son contenu et rendre son commerce visible",
     'color': '#7c3aed', 'delivery_days': '12-20', 'ines_prefix': 'DIGITA_'},
] + [
    # Boutiques de niche préparées le 24/11/2026 (thèmes dans vitrine/themes.py), servies chacune par un
    # service <code>-web de deploy/docker-compose.yml une fois lancées (docs/LANCER_UNE_BOUTIQUE.md).
    {'slug': slug, 'name': name, 'kind': 'boutique', 'status': 'preparation',
     'url': f'https://{slug}.multiproshop.com', 'order_label': f'{slug}.multiproshop.com',
     'tagline': tagline, 'color': color, 'delivery_days': '12-20', 'ines_prefix': f'{slug.upper()}_'}
    for slug, name, tagline, color in [
        ('kinova', 'Kinova', 'Récupération, posture et mobilité à la maison', '#2bb38a'),
        ('horane', 'Horane', 'La belle montre au prix honnête', '#b8925a'),
        ('palto', 'Palto', 'Le confort, en grand', '#7a8450'),
        ('felyo', 'Félyo', 'Pour vos petits félins, et tous vos animaux', '#c8643b'),
        ('odysa', 'Odysa', 'Voyager en cabine, malin', '#c96b4b'),
        # Validées le 23/12/2026
        ('orvane', 'Orvane', 'Le bijou de tous les jours, qui ne noircit pas', '#a8813f'),
        ('tablia', 'Tablia', 'Le café du dimanche, tous les jours', '#8a5a3b'),
        ('ordena', 'Ordena', 'Une maison rangée en un week-end', '#3f7f8c'),
        ('signea', 'Signéa', "Offrez quelque chose qui n'existe qu'une fois", '#c2506e'),
        ('soia', 'Soïa', 'Le soin à la maison, sans rendez-vous', '#b0706a'),
        ('altika', 'Altika', 'Partir léger', '#c75a1b'),
        ('verdea', 'Verdéa', 'Un jardin, même sans jardin', '#4f8a3c'),
        ('arenza', 'Arenza', "L'arène des brillants athlètes", '#2251e0'),
    ]
]

# Ce que vend chaque site, affiché dans l'admin (liste et fiche) : repris des angles de
# scripts/vitrines/<code>.json. Remplit seulement les champs vides : modifiable ensuite dans l'admin.
PROFILES = {
    'serenis': ("Boutique bien-être du soir : sommeil, détente et cocooning, pour adultes qui veulent "
                "ralentir et mieux dormir.",
                "Réveils lumière, projecteurs d'étoiles, plaids et coussins, diffuseurs d'arômes, masques de "
                "sommeil, veilleuses"),
    'tonyalpha': ("Vitrine « Avec quoi ? » du site ALIAS : s'équiper pour lancer et faire tourner son activité "
                  "(entrepreneurs, artisans, vendeurs).",
                  "Bureau nomade, vendre et encaisser, terrain et chantier, expédier, présenter en salon"),
    'digita': ("Vitrine de l'agence DIGITA : le matériel recommandé pour produire son contenu et rendre son "
               "point de vente visible en ligne.",
               "Lumière et son pour la vidéo, trépieds et supports, studio contenu, point de vente connecté, "
               "présenter et former"),
    'kinova': ("Boutique récupération, posture et mobilité, à la maison et au bureau. Pas d'équipement lourd "
                "ni d'objet connecté ; vocabulaire bien-être, jamais médical.",
                "Pistolets de massage, rouleaux et balles, correcteurs de posture, coussins et accessoires de "
                "bureau, élastiques et mobilité"),
    'horane': ("Boutique de montres minimalistes au prix honnête : quartz, bracelets interchangeables, prêtes "
               "à offrir. Pas de smartwatch ni de design copié d'une marque.",
               "Montres, bracelets interchangeables, coffrets cadeaux, accessoires de montre"),
    'palto': ("Boutique de vêtements oversize et loungewear aux couleurs neutres. Que des coupes amples, "
              "aucun vêtement ajusté (moins de retours).",
              "Sweats et t-shirts oversize, ensembles lounge, pantalons amples, cocon et accessoires"),
    'felyo': ("Boutique d'accessoires malins pour chats (et un peu pour chiens) : beaux, ou qui règlent un "
              "vrai problème. Pas d'objet connecté ni de promesse médicale.",
              "Fontaines à eau, griffoirs, brosses anti-poils, jouets, gamelles, anti-stress et soin, "
              "objets déco et cadeaux"),
    'orvane': ("Boutique de bijoux minimalistes en acier inoxydable 316L, dorés à l'or fin, gamme femme d'abord. "
               "Bagues ajustables (pas de taille), aucun design copié d'une marque.",
               "Colliers à initiale, créoles, bagues ajustables, bracelets à superposer, puces d'oreilles, écrins cadeaux"),
    'tablia': ("Boutique café, thé et art de recevoir : des objets qui donnent envie de prendre son temps. Pas "
               "d'appareil 230 V ni de couteau ; contact alimentaire déclaré conforme.",
               "Moulins à café manuels, cafetières filtre, mousseurs à lait, balances café, tasses, planches et kits apéro, "
               "filtres (recharges)"),
    'ordena': ("Boutique rangement et organisation de la maison, pièce par pièce, souvent sans perçage. Pas de "
               "meuble lourd (frais de port vers La Réunion).",
               "Séparateurs de tiroir, boîtes sous-lit, organiseurs de frigo, étagères sans perçage, sacs sous vide, "
               "range-chaussures, étiquettes"),
    'signea': ("Boutique de cadeaux personnalisés fabriqués à la commande (prénom, photo, date). Attend l'éditeur "
               "de personnalisation et un fournisseur d'impression à la demande (Gelato) : pas de produit CJ.",
               "Affiches carte du ciel, mugs, coussins et plaids photo, puzzles, carnets, calendriers, gravure"),
    'soia': ("Boutique d'outils et d'accessoires de soin (visage, cheveux), jamais de cosmétiques. Vocabulaire "
             "bien-être, aucune promesse d'effet sur la peau.",
             "Gua sha et rouleaux, accessoires en satin, brosses et peignes, miroirs, trousses, coffrets"),
    'altika': ("Boutique randonnée et nature : matériel léger et compact, sans gaz ni lame, livrable aussi à "
               "La Réunion (randonnée toute l'année).",
               "Lampes frontales, gourdes filtrantes, hamacs, sacs étanches, bâtons de marche, lanternes solaires"),
    'verdea': ("Boutique jardin de balcon et petit jardin : cultiver sur peu de place. Jamais de plantes ni de "
               "graines (règles sanitaires, outre-mer).",
               "Jardinières à réserve d'eau, potagers verticaux, lumières solaires, goutte-à-goutte, petits outils"),
    'arenza': ("Boutique multisport : équipement solide pour s'entraîner (boxe, foot, tennis, padel, fitness). "
               "Sans marque connue, aucun modèle imité ; articles sans pointure en priorité.",
               "Gants et bandes de boxe, protège-dents, chaussettes antidérapantes, accessoires de raquette, ballons, "
               "cordes à sauter, sacs de sport"),
    'odysa': ("Boutique voyage en bagage cabine : ranger plus pour payer zéro frais de bagage. Léger, plat, "
              "sans batterie.",
              "Cubes de rangement et sacs de compression (en kit), confort en vol (oreillers, masques), "
              "sécurité et organisation de voyage"),
}


class Storefront(db.Model):
    __tablename__ = 'storefront'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(30), unique=True, nullable=False)  # code projet : minuscules, chiffres, tirets
    name = db.Column(db.String(80), nullable=False)
    kind = db.Column(db.String(10), nullable=False, default='vitrine')
    status = db.Column(db.String(12), nullable=False, default='preparation')
    url = db.Column(db.String(200), nullable=True)
    order_label = db.Column(db.String(80), nullable=False)
    tagline = db.Column(db.String(200), nullable=True)
    color = db.Column(db.String(9), nullable=True)
    hero_product_id = db.Column(db.Integer, nullable=True)
    delivery_days = db.Column(db.String(10), nullable=True)  # « 12-20 »
    free_shipping_threshold = db.Column(db.Float, nullable=True)  # vide : FREE_SHIPPING_THRESHOLD_<CODE>, puis MPS
    lots = db.Column(db.Text, nullable=True)  # JSON [{"name", "text", "ids": [...]}] : lots de l'accueil d'une boutique
    ines_prefix = db.Column(db.String(30), nullable=True)  # préfixe des réglages dans INES › /admin/integrations
    notes = db.Column(db.Text, nullable=True)
    description = db.Column(db.Text, nullable=True)  # type de site, public visé
    product_types = db.Column(db.Text, nullable=True)  # types de produits, séparés par des virgules
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def env_key(self):
        return self.slug.upper().replace('-', '_')

    @property
    def token_configured(self):
        return len(os.environ.get(f'PARTNER_TOKEN_{self.env_key}', '')) >= 24

    @property
    def kind_label(self):
        return KINDS.get(self.kind, self.kind)

    @property
    def status_label(self):
        return STATUSES.get(self.status, self.status)

    @property
    def product_type_list(self):
        return [t.strip() for t in (self.product_types or '').replace('\n', ',').split(',') if t.strip()]

    def get_lots(self):
        try:
            lots = json.loads(self.lots) if self.lots else []
        except ValueError:
            return []
        return lots if isinstance(lots, list) else []

    def public_json(self):
        """Réglages lus par la boutique (vitrine/app.py) et les vitrines : rien de secret"""
        return {'project': self.slug, 'name': self.name, 'kind': self.kind, 'status': self.status,
                'url': self.url, 'tagline': self.tagline, 'color': self.color,
                'hero_product_id': self.hero_product_id, 'delivery_days': self.delivery_days,
                'lots': self.get_lots()}


# Boutiques renommées avant leur lancement (23/12/2026) : ancien code, nouveau code, nouveau nom, et ancien
# slogan par défaut (remplacé seulement s'il n'a pas été modifié dans l'admin).
RENAMED = [
    ('recovia', 'kinova', 'Kinova', None),
    ('nuvoa', 'palto', 'Palto', None),
    ('patto', 'felyo', 'Félyo', 'Des accessoires malins pour chats heureux'),
]


def _rename_before_launch():
    """Passe une boutique pas encore en ligne à son nouveau code : fiche, produits rattachés, adresse.

    Une boutique déjà en ligne, ou dont le nouveau code existe déjà, n'est jamais touchée. La mention des
    commandes (order_label) ne change que si aucune commande ne la porte.
    """
    from sqlalchemy import literal
    from models.order import Order
    from models.product import Product
    defaults = {d['slug']: d for d in DEFAULTS}
    for old, new, name, old_tagline in RENAMED:
        sf = Storefront.query.filter_by(slug=old).first()
        if not sf or sf.status == 'en_ligne' or Storefront.query.filter_by(slug=new).first():
            continue
        sf.slug, sf.name = new, name
        if sf.url == f'https://{old}.multiproshop.com':
            sf.url = defaults[new]['url']
        if sf.ines_prefix == f'{old.upper()}_':
            sf.ines_prefix = defaults[new]['ines_prefix']
        if old_tagline and sf.tagline == old_tagline:
            sf.tagline = defaults[new]['tagline']
        if not Order.query.filter(Order.admin_notes == f'Commande passée sur {sf.order_label}').first():
            sf.order_label = defaults[new]['order_label']
        attached = Product.query.filter((literal(',') + Product.projects + literal(',')).like(f'%,{old},%'))
        for p in attached:
            p.projects = ','.join(new if c == old else c for c in p.projects.split(','))
    db.session.flush()


def ensure_defaults():
    """Crée une fois les boutiques et vitrines qui existent déjà (aucune modification ensuite)"""
    _rename_before_launch()
    known = {s for (s,) in db.session.query(Storefront.slug)}
    for d in DEFAULTS:
        if d['slug'] not in known:
            db.session.add(Storefront(**d))
    db.session.flush()
    for sf in Storefront.query.filter(Storefront.slug.in_(list(PROFILES))).all():
        description, types = PROFILES[sf.slug]
        if not sf.description:
            sf.description = description
        if not sf.product_types:
            sf.product_types = types
    db.session.commit()


def get(slug):
    return Storefront.query.filter_by(slug=slug).first() if slug else None
