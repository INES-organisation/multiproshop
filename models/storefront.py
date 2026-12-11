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
     'hero_product_id': 20987, 'delivery_days': '12-20', 'ines_prefix': 'SERENIS_'},
    {'slug': 'tonyalpha', 'name': 'ALIAS · Tony Alpha 8.0', 'kind': 'vitrine', 'status': 'preparation',
     'url': 'https://tonyalpha80.com/magasin', 'order_label': 'tonyalpha80.com (ALIAS)',
     'tagline': "Le Magasin « Avec quoi ? » : s'équiper pour lancer et faire tourner son activité",
     'color': '#2563eb', 'delivery_days': '12-20', 'ines_prefix': 'TONYALPHA_'},
    {'slug': 'digita', 'name': 'DIGITA', 'kind': 'vitrine', 'status': 'preparation',
     'url': 'https://digita.buzz/boutique', 'order_label': 'digita.buzz',
     'tagline': "Le matériel recommandé par l'agence : créer son contenu et rendre son commerce visible",
     'color': '#7c3aed', 'delivery_days': '12-20', 'ines_prefix': 'DIGITA_'},
]
# Boutiques de niche déjà préparées (thème dans vitrine/themes.py, sélection CJ dans scripts/vitrines/<code>.json) :
# créées « en préparation », sans produit en ligne ni service sur le VPS tant que leur mise en ligne n'est pas faite.
for _slug, _name, _tag, _color in [
        ('horane', 'Horane', 'La belle montre au prix honnête', '#b8925a'),
        ('patto', 'Patto', 'Des accessoires malins pour chats heureux', '#c8643b'),
        ('recovia', 'Recovia', 'Récupération, posture et mobilité à la maison', '#2bb38a'),
        ('nuvoa', 'Nuvoa', 'Le confort, en grand', '#7a8450'),
        ('odysa', 'Odysa', 'Voyager en cabine, malin', '#c96b4b')]:
    DEFAULTS.append({'slug': _slug, 'name': _name, 'kind': 'boutique', 'status': 'preparation',
                     'url': f'https://{_slug}.multiproshop.com', 'order_label': f'{_slug}.multiproshop.com',
                     'tagline': _tag, 'color': _color, 'delivery_days': '12-20',
                     'ines_prefix': f'{_slug.upper()}_'})

# Ce que vend chaque site, affiché dans l'admin (liste et fiche) : le concept et ses familles de produits.
# Repris une fois dans les fiches qui n'en ont pas encore ; modifiable ensuite dans la fiche.
DESCRIPTIONS = {
    'serenis': ("Boutique bien-être du soir : sommeil, détente et cocooning à la maison.",
                "Veilleuses et lampes d'ambiance, projecteurs ciel étoilé, diffuseurs et brumes, "
                "plaids, coussins et couvertures, accessoires de sommeil (masques, bouchons)."),
    'tonyalpha': ("Vitrine du site ALIAS (tonyalpha80.com) : le Magasin « Avec quoi ? » pour lancer et faire "
                  "tourner son activité.",
                  "Bureau nomade, vendre et encaisser, terrain et chantier, expédier, présenter et vendre en salon."),
    'digita': ("Vitrine de l'agence DIGITA (digita.buzz) : le matériel qu'elle recommande à ses clients.",
               "Studio contenu (lumières, micros, trépieds), point de vente connecté (avis, QR codes, réseaux), "
               "présenter et former."),
    'horane': ("Boutique de montres : la belle montre au prix honnête, prête à offrir. Pas de smartwatch, "
               "pas de design copié d'une grande marque.",
               "Montres minimalistes à quartz homme et femme, squelettes automatiques, vintage, duos pour couple, "
               "coffrets cadeaux ; bracelets interchangeables et accessoires."),
    'patto': ("Boutique d'accessoires pour chats (et chiens) : beaux ou qui règlent un vrai problème. "
              "Pas d'objet connecté, aucune promesse médicale.",
              "Chat (griffoirs, jouets, fontaines, couchages), anti-stress et soin (poils, griffes), "
              "esthétique et cadeau."),
    'recovia': ("Boutique récupération et posture, à la maison et au bureau. Vocabulaire bien-être, jamais médical ; "
                "pas d'équipement lourd.",
                "Récupération (massage, rouleaux, chaud/froid), posture et bureau (coussins, supports), "
                "mobilité et entraînement léger (bandes, tapis)."),
    'nuvoa': ("Boutique de vêtements confort : oversize et loungewear aux couleurs neutres, coupes amples "
              "uniquement (moins de retours).",
              "Essentiels oversize (sweats, t-shirts), ensembles et lounge, cocon et accessoires."),
    'odysa': ("Boutique voyage en cabine : packer plus, zéro frais de bagage. Léger, plat, sans batterie.",
              "Organisation cabine (kits de cubes, trousses), confort en vol (coussins, masques), "
              "sécurité (cadenas, pochettes)."),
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
    description = db.Column(db.Text, nullable=True)  # le concept du site, pour l'admin
    product_types = db.Column(db.Text, nullable=True)  # ses familles de produits, pour l'admin
    notes = db.Column(db.Text, nullable=True)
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


def ensure_defaults():
    """Crée une fois les boutiques et vitrines connues, et remplit une fois leur description si elle est vide"""
    known = {s.slug: s for s in Storefront.query.all()}
    for d in DEFAULTS:
        if d['slug'] not in known:
            known[d['slug']] = Storefront(**d)
            db.session.add(known[d['slug']])
    for slug, (description, product_types) in DESCRIPTIONS.items():
        sf = known.get(slug)
        if sf is not None and not sf.description and not sf.product_types:  # jamais par-dessus une saisie
            sf.description, sf.product_types = description, product_types
    db.session.commit()


def get(slug):
    return Storefront.query.filter_by(slug=slug).first() if slug else None
