"""
Location multi-loueurs : création des demandes, réponses du loueur, e-mails et photos.

Les e-mails passent par INES comme tous ceux de MPS (utils.email.send_email). Une erreur d'envoi ne
bloque jamais la demande : elle reste visible dans l'espace du loueur et dans l'admin.
"""
import logging
import os
import secrets
from datetime import date, datetime

from flask import current_app
from markupsafe import escape

from extensions import db
from models.rental import CATEGORIES, RentalRequest

logger = logging.getLogger(__name__)

PHOTO_TYPES = {'jpg', 'jpeg', 'png', 'webp'}
PHOTO_MAX = 6 * 1024 * 1024
PHOTO_DIR = os.path.join('static', 'uploads', 'location')  # volume multiproshop-uploads en production


def fr_date(d):
    months = ('janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.')
    return f'{d.day} {months[d.month - 1]} {d.year}'


def euros(x):
    return ('%.2f' % x).replace('.', ',').replace(',00', '') + ' €'


def _site():
    return current_app.config['SITE_URL'].rstrip('/')


def parse_date(raw):
    try:
        return date.fromisoformat((raw or '').strip())
    except ValueError:
        return None


def check_dates(item, start, end):
    """Message d'erreur, ou None si les dates conviennent"""
    if not start or not end:
        return 'Indiquez la date de début et la date de fin.'
    if start < date.today():
        return 'La date de début est passée.'
    if end < start:
        return 'La date de fin est avant la date de début.'
    if (end - start).days > 365:
        return 'Une demande couvre au plus un an.'
    days = max(1, (end - start).days)
    if days < (item.min_days or 1):
        return f'Ce loueur loue au minimum {item.min_days} jour(s).'
    if not item.is_free(start, end):
        return "Ce bien n'est pas disponible sur ces dates. Essayez d'autres dates ou un autre bien."
    return None


def create_request(item, start, end, name, email, phone, message):
    days, price = item.quote(start, end)
    req = RentalRequest(item_id=item.id, owner_id=item.owner_id, start_date=start, end_date=end, days=days,
                        customer_name=name[:120], customer_email=email[:160], customer_phone=phone[:30],
                        message=(message or '').strip()[:2000] or None, estimated_price=price,
                        commission_rate=item.owner.rate())
    db.session.add(req)
    db.session.commit()
    _mail_owner_new(req)
    _mail_customer_received(req)
    from services.notifications import notify
    notify('rental', f'Location : demande {req.ref} ({item.title})',
           f'{name}, du {fr_date(start)} au {fr_date(end)}, {euros(price)} estimés. Transmise à {item.owner.name}.',
           url=f'/admin/location/demandes/{req.id}')
    return req


def answer(req, accept, note=None, final_price=None):
    """Réponse du loueur (ou de l'admin pour lui). Renvoie un message d'erreur, ou None."""
    if req.status != 'nouvelle':
        return 'Cette demande a déjà reçu une réponse.'
    if accept and not req.item.is_free(req.start_date, req.end_date, ignore_request_id=req.id):
        return 'Ces dates sont déjà prises (blocage ou autre location confirmée). Refusez la demande ou libérez les dates.'
    req.status = 'confirmee' if accept else 'refusee'
    req.owner_note = (note or '').strip()[:2000] or None
    if accept and final_price is not None:
        req.final_price = round(final_price, 2)
    req.answered_at = datetime.utcnow()
    db.session.commit()
    (_mail_customer_confirmed if accept else _mail_customer_refused)(req)
    from services.notifications import notify
    notify('rental', f'Location {req.ref} {"confirmée" if accept else "refusée"} par {req.owner.name}',
           f'{req.item.title}, du {fr_date(req.start_date)} au {fr_date(req.end_date)}'
           + (f' : commission {euros(req.commission)}.' if accept else '.'),
           url=f'/admin/location/demandes/{req.id}')
    return None


# ---------------------------------------------------------------------------------------- e-mails
def _send(to, subject, html, template):
    try:
        from utils.email import send_email
        send_email(to=to, subject=subject, html=html, template=template)
    except Exception as e:  # noqa: BLE001
        logger.error("E-mail de location non envoyé (%s) : %s", subject, e)


def _summary(req):
    it = req.item
    rows = [('Bien', it.title), ('Loueur', req.owner.name), ('Dates', f'du {fr_date(req.start_date)} au {fr_date(req.end_date)}'),
            ('Durée', f'{req.days} jour(s)'), ('Prix indicatif', euros(req.estimated_price))]
    if req.final_price is not None and req.final_price != req.estimated_price:
        rows.append(('Prix confirmé par le loueur', euros(req.final_price)))
    if it.deposit:
        rows.append(('Caution demandée par le loueur', euros(it.deposit)))
    return ''.join(f'<p style="margin:0 0 6px;"><strong>{escape(k)} :</strong> {escape(v)}</p>' for k, v in rows)


def _button(url, label):
    return (f'<p style="margin:22px 0;"><a href="{url}" style="background:#0e7490;color:#fff;padding:12px 20px;'
            f'border-radius:8px;text-decoration:none;font-weight:700;">{escape(label)}</a></p>')


def _mail_owner_new(req):
    link = f'{_site()}/location/espace/{req.owner.manage_token}#demande-{req.id}'
    html = (f'<p>Bonjour {escape(req.owner.contact_name or req.owner.name)},</p>'
            f'<p>Vous avez une nouvelle demande de location sur MultiProShop ({req.ref}).</p>{_summary(req)}'
            f'<p style="margin:14px 0 6px;"><strong>Client :</strong> {escape(req.customer_name)}, '
            f'{escape(req.customer_phone)}, {escape(req.customer_email)}</p>'
            + (f'<p><strong>Son message :</strong><br>{escape(req.message)}</p>' if req.message else '')
            + _button(link, 'Confirmer ou refuser')
            + '<p>Le client attend votre réponse : il reçoit un e-mail dès que vous confirmez ou refusez. '
              'Le contrat, la caution et la remise des clés restent entre vous et lui, selon vos conditions.</p>')
    _send(req.owner.email, f'Demande de location {req.ref} : {req.item.title}', html, 'location_demande_loueur')


def _mail_customer_received(req):
    link = f'{_site()}/location/demande/{req.token}'
    html = (f'<p>Bonjour {escape(req.customer_name)},</p>'
            f'<p>Votre demande de réservation {req.ref} est transmise à <strong>{escape(req.owner.name)}</strong>. '
            'Rien n\'est encore réservé ni payé : le loueur vérifie et vous répond, en général sous 24 h.</p>'
            f'{_summary(req)}{_button(link, "Suivre ma demande")}')
    _send(req.customer_email, f'Demande de location {req.ref} envoyée au loueur', html, 'location_demande_client')


def _mail_customer_confirmed(req):
    o = req.owner
    link = f'{_site()}/location/demande/{req.token}'
    html = (f'<p>Bonjour {escape(req.customer_name)},</p>'
            f'<p><strong>{escape(o.name)} confirme votre location</strong> ({req.ref}).</p>{_summary(req)}'
            + (f'<p><strong>Message du loueur :</strong><br>{escape(req.owner_note)}</p>' if req.owner_note else '')
            + f'<p style="margin-top:14px;"><strong>Contact du loueur :</strong> {escape(o.contact_name or o.name)}'
            + (f', {escape(o.phone)}' if o.phone else '') + f', {escape(o.email)}</p>'
            '<p>Le paiement, la caution, le contrat et la remise du bien se font directement avec le loueur, '
            'selon ses conditions.</p>' + _button(link, 'Voir ma réservation'))
    _send(req.customer_email, f'Location {req.ref} confirmée : {req.item.title}', html, 'location_confirmee')


def _mail_customer_refused(req):
    cat = CATEGORIES.get(req.item.category, {})
    html = (f'<p>Bonjour {escape(req.customer_name)},</p>'
            f'<p>{escape(req.owner.name)} ne peut pas accepter votre demande {req.ref} '
            f'({escape(req.item.title)}, du {fr_date(req.start_date)} au {fr_date(req.end_date)}).</p>'
            + (f'<p><strong>Message du loueur :</strong><br>{escape(req.owner_note)}</p>' if req.owner_note else '')
            + _button(f'{_site()}/location/{req.item.category}', f'Voir les autres {cat.get("label", "biens").lower()}'))
    _send(req.customer_email, f'Location {req.ref} : le loueur ne peut pas', html, 'location_refusee')


# ----------------------------------------------------------------------------------------- photos
def save_photo(storage):
    """Enregistre une photo envoyée (jpg, png, webp, 6 Mo au plus). Renvoie son adresse, ou None."""
    if not storage or not storage.filename:
        return None
    ext = storage.filename.rsplit('.', 1)[-1].lower() if '.' in storage.filename else ''
    if ext not in PHOTO_TYPES:
        return None
    data = storage.read(PHOTO_MAX + 1)
    if len(data) > PHOTO_MAX or not data:
        return None
    folder = os.path.join(current_app.root_path, PHOTO_DIR)
    os.makedirs(folder, exist_ok=True)
    name = f'{secrets.token_hex(8)}.{"jpg" if ext == "jpeg" else ext}'
    with open(os.path.join(folder, name), 'wb') as fh:
        fh.write(data)
    return f'/static/uploads/location/{name}'
