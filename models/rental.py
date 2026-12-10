"""
Location multi-loueurs (rubrique « Location » de MPS, /location).

MPS met en relation : chaque loueur (une agence, un particulier pro, Anthony lui-même) garde son
assurance, son contrat, sa caution et ses conditions. Le client envoie une demande de réservation,
le loueur la confirme ou la refuse lui-même depuis son espace (lien privé, sans compte), et MPS
facture ensuite sa commission au loueur. Phase 1 : aucun encaissement en ligne.

- RentalOwner : le loueur (fiche, contact, conditions, taux de commission, lien de son espace).
- RentalItem : un bien à louer (véhicule, matériel, lieu pour événement), avec ses tarifs.
- RentalBlock : des dates où le bien n'est pas disponible (saisies par le loueur ou l'admin).
- RentalRequest : une demande de réservation, avec le prix estimé et la commission figés au moment
  de la demande.

Une demande confirmée rend le bien indisponible sur ses dates. Une demande en attente ne bloque rien :
le loueur peut en recevoir plusieurs et choisir.
"""
import json
import secrets
from datetime import date, datetime, timedelta

from extensions import db

CATEGORIES = {
    'vehicules': {'label': 'Véhicules', 'one': 'véhicule', 'icon': 'fa-car',
                  'intro': 'Voitures, utilitaires et deux-roues loués par des loueurs de La Réunion.'},
    'materiel': {'label': 'Matériel', 'one': 'matériel', 'icon': 'fa-toolbox',
                 'intro': 'Outillage, sono, éclairage, mobilier, matériel de réception ou de chantier.'},
    'lieux': {'label': 'Lieux pour événements', 'one': 'lieu', 'icon': 'fa-champagne-glasses',
              'intro': 'Salles, jardins, terrains et espaces pour mariages, anniversaires et séminaires.'},
}

# Caractéristiques proposées dans la fiche selon la catégorie (toutes facultatives)
FEATURES = {
    'vehicules': [('places', 'Places'), ('boite', 'Boîte (manuelle, automatique)'), ('carburant', 'Carburant'),
                  ('km_inclus', 'Kilomètres inclus par jour'), ('age_min', 'Âge minimum du conducteur'),
                  ('permis', 'Années de permis demandées')],
    'materiel': [('marque', 'Marque'), ('quantite', 'Quantité disponible'), ('livraison', 'Livraison possible'),
                 ('notice', 'Mise en route ou notice')],
    'lieux': [('capacite', 'Capacité (personnes)'), ('surface', 'Surface'), ('parking', 'Parking'),
              ('equipements', 'Équipements'), ('horaires', 'Horaires possibles')],
}

OWNER_STATUSES = {'actif': 'Actif', 'pause': 'En pause'}
ITEM_STATUSES = {'brouillon': 'Brouillon', 'en_ligne': 'En ligne', 'pause': 'En pause'}
REQUEST_STATUSES = {'nouvelle': 'En attente du loueur', 'confirmee': 'Confirmée', 'refusee': 'Refusée',
                    'annulee': 'Annulée', 'terminee': 'Terminée'}


def _token():
    return secrets.token_urlsafe(24)


def _load(raw, default):
    try:
        value = json.loads(raw) if raw else default
    except ValueError:
        return default
    return value if isinstance(value, type(default)) else default


class RentalOwner(db.Model):
    __tablename__ = 'rental_owner'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)          # nom affiché : « Location Tampon Autos »
    contact_name = db.Column(db.String(120), nullable=True)
    email = db.Column(db.String(160), nullable=False)          # reçoit les demandes
    phone = db.Column(db.String(30), nullable=True)
    city = db.Column(db.String(80), nullable=True)
    siret = db.Column(db.String(20), nullable=True)
    description = db.Column(db.Text, nullable=True)
    conditions = db.Column(db.Text, nullable=True)            # ses conditions : caution, assurance, annulation…
    commission_rate = db.Column(db.Float, nullable=True)      # en %, vide : taux par défaut (RENTAL_COMMISSION_RATE)
    status = db.Column(db.String(10), nullable=False, default='actif')
    manage_token = db.Column(db.String(64), unique=True, nullable=False, default=_token)
    notes = db.Column(db.Text, nullable=True)                 # notes internes, jamais affichées
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship('RentalItem', backref='owner', lazy='dynamic')

    @property
    def status_label(self):
        return OWNER_STATUSES.get(self.status, self.status)

    def rate(self):
        from flask import current_app
        if self.commission_rate is not None:
            return self.commission_rate
        return float(current_app.config.get('RENTAL_COMMISSION_RATE', 10))

    def new_token(self):
        self.manage_token = _token()


class RentalItem(db.Model):
    __tablename__ = 'rental_item'

    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('rental_owner.id'), nullable=False, index=True)
    category = db.Column(db.String(12), nullable=False, index=True)  # clé de CATEGORIES
    title = db.Column(db.String(140), nullable=False)
    slug = db.Column(db.String(160), nullable=False)
    city = db.Column(db.String(80), nullable=True)
    description = db.Column(db.Text, nullable=True)
    photos = db.Column(db.Text, nullable=True)       # JSON [url, …], la première est la photo principale
    features = db.Column(db.Text, nullable=True)     # JSON {clé de FEATURES: valeur}
    price_day = db.Column(db.Float, nullable=False)  # tarif par jour (ou par événement pour un lieu loué à la journée)
    price_week = db.Column(db.Float, nullable=True)  # tarif 7 jours, facultatif
    deposit = db.Column(db.Float, nullable=True)     # caution demandée par le loueur (information)
    min_days = db.Column(db.Integer, nullable=False, default=1)
    included = db.Column(db.Text, nullable=True)     # ce qui est compris : assurance, km, livraison…
    status = db.Column(db.String(10), nullable=False, default='brouillon', index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    blocks = db.relationship('RentalBlock', backref='item', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def category_label(self):
        return CATEGORIES.get(self.category, {}).get('label', self.category)

    @property
    def status_label(self):
        return ITEM_STATUSES.get(self.status, self.status)

    @property
    def is_online(self):
        return self.status == 'en_ligne' and self.owner is not None and self.owner.status == 'actif'

    def get_photos(self):
        return [p for p in _load(self.photos, []) if isinstance(p, str) and p]

    def set_photos(self, urls):
        urls = [u.strip() for u in urls if u and u.strip()]
        self.photos = json.dumps(urls[:12], ensure_ascii=False) if urls else None

    @property
    def main_photo(self):
        photos = self.get_photos()
        return photos[0] if photos else None

    def get_features(self):
        """[(libellé, valeur)] dans l'ordre de FEATURES, seulement celles renseignées"""
        values = _load(self.features, {})
        return [(label, values[key]) for key, label in FEATURES.get(self.category, []) if values.get(key)]

    def feature_values(self):
        return _load(self.features, {})

    # ------------------------------------------------------------------ tarifs et disponibilités
    def quote(self, start, end):
        """Prix indicatif de start à end : nombre de jours = écart entre les deux dates (même jour = 1),
        semaines au tarif semaine quand il existe et qu'il est plus avantageux."""
        days = max(1, (end - start).days)
        if self.price_week and days >= 7:
            weeks, rest = divmod(days, 7)
            total = min(weeks * self.price_week + rest * self.price_day, (weeks + 1) * self.price_week)
        else:
            total = days * self.price_day
        return days, round(total, 2)

    def busy_ranges(self, since=None):
        """Périodes indisponibles [(début, fin)] : blocages et demandes confirmées, à partir de since"""
        since = since or date.today()
        ranges = [(b.start_date, b.end_date) for b in self.blocks.filter(RentalBlock.end_date >= since)]
        ranges += [(r.start_date, r.end_date) for r in RentalRequest.query.filter(
            RentalRequest.item_id == self.id, RentalRequest.status == 'confirmee', RentalRequest.end_date >= since)]
        return sorted(ranges)

    def is_free(self, start, end, ignore_request_id=None):
        if self.blocks.filter(RentalBlock.start_date <= end, RentalBlock.end_date >= start).first():
            return False
        q = RentalRequest.query.filter(RentalRequest.item_id == self.id, RentalRequest.status == 'confirmee',
                                       RentalRequest.start_date <= end, RentalRequest.end_date >= start)
        if ignore_request_id:
            q = q.filter(RentalRequest.id != ignore_request_id)
        return q.first() is None

    def public_json(self):
        return {'id': self.id, 'category': self.category, 'title': self.title, 'city': self.city,
                'price_day': self.price_day, 'price_week': self.price_week, 'deposit': self.deposit,
                'min_days': self.min_days, 'photo': self.main_photo, 'owner': self.owner.name,
                'features': dict(self.get_features()),
                'url': f'/location/bien/{self.id}-{self.slug}'}


class RentalBlock(db.Model):
    __tablename__ = 'rental_block'

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('rental_item.id'), nullable=False, index=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.String(120), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RentalRequest(db.Model):
    __tablename__ = 'rental_request'

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('rental_item.id'), nullable=False, index=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('rental_owner.id'), nullable=False, index=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    days = db.Column(db.Integer, nullable=False)
    customer_name = db.Column(db.String(120), nullable=False)
    customer_email = db.Column(db.String(160), nullable=False)
    customer_phone = db.Column(db.String(30), nullable=False)
    message = db.Column(db.Text, nullable=True)
    estimated_price = db.Column(db.Float, nullable=False)    # prix indicatif au moment de la demande
    final_price = db.Column(db.Float, nullable=True)         # prix annoncé par le loueur à la confirmation
    commission_rate = db.Column(db.Float, nullable=False)    # % figé à la demande
    status = db.Column(db.String(10), nullable=False, default='nouvelle', index=True)
    owner_note = db.Column(db.Text, nullable=True)           # réponse du loueur, transmise au client
    token = db.Column(db.String(64), unique=True, nullable=False, default=_token)  # page de suivi du client
    answered_at = db.Column(db.DateTime, nullable=True)
    commission_invoiced_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    item = db.relationship('RentalItem')
    owner = db.relationship('RentalOwner')

    @property
    def ref(self):
        return f'LOC-{self.id:05d}'

    @property
    def status_label(self):
        return REQUEST_STATUSES.get(self.status, self.status)

    @property
    def price(self):
        return self.final_price if self.final_price is not None else self.estimated_price

    @property
    def commission(self):
        return round(self.price * self.commission_rate / 100, 2)

    @property
    def commission_due(self):
        """La commission est due quand la location est confirmée ou terminée"""
        return self.status in ('confirmee', 'terminee')


def overlaps(start, end, ranges):
    return any(s <= end and e >= start for s, e in ranges)


def busy_days(item, horizon=90):
    """Jours indisponibles des prochains `horizon` jours, pour le petit calendrier de la fiche"""
    today = date.today()
    last = today + timedelta(days=horizon)
    out = set()
    for s, e in item.busy_ranges(today):
        d = max(s, today)
        while d <= min(e, last):
            out.add(d)
            d += timedelta(days=1)
    return out
