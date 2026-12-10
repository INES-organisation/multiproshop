"""
Rubrique Location de MPS (/location) : catalogue public, demande de réservation, suivi du client et
espace du loueur.

- /location, /location/<catégorie> : biens en ligne, filtres ville, dates (biens libres) et recherche.
- /location/bien/<id>-<slug> : fiche, jours indisponibles, prix indicatif, formulaire de demande.
- /location/demande/<jeton> : suivi de sa demande par le client (lien reçu par e-mail).
- /location/espace/<jeton> : espace du loueur, sans compte (lien privé reçu par e-mail et donné par
  l'admin) : confirmer ou refuser une demande, bloquer des dates, mettre un bien en pause.
L'admin (routes/admin_rental.py) crée les loueurs et leurs biens, suit les demandes et les commissions.
"""
import re
from datetime import date, timedelta

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from extensions import db
from models.rental import CATEGORIES, RentalBlock, RentalItem, RentalOwner, RentalRequest, busy_days
from services import rental as svc

rental = Blueprint('rental', __name__, url_prefix='/location')

EMAIL = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
PER_PAGE = 24


def online_items():
    return RentalItem.query.join(RentalOwner).filter(RentalItem.status == 'en_ligne', RentalOwner.status == 'actif')


@rental.route('/')
def index():
    counts = {k: online_items().filter(RentalItem.category == k).count() for k in CATEGORIES}
    latest = online_items().order_by(RentalItem.created_at.desc()).limit(8).all()
    return render_template('rental/index.html', categories=CATEGORIES, counts=counts, latest=latest)


@rental.route('/<category>')
def category(category):
    cat = CATEGORIES.get(category) or abort(404)
    query = online_items().filter(RentalItem.category == category)
    city = (request.args.get('ville') or '').strip()[:80]
    q = (request.args.get('q') or '').strip()[:100]
    if city:
        query = query.filter(RentalItem.city.ilike(f'%{city}%'))
    if q:
        query = query.filter(RentalItem.title.ilike(f'%{q}%') | RentalItem.description.ilike(f'%{q}%'))
    start, end = svc.parse_date(request.args.get('du')), svc.parse_date(request.args.get('au'))
    items = query.order_by(RentalItem.price_day).all()
    if start and end and end >= start:
        items = [i for i in items if i.is_free(start, end)]
    else:
        start = end = None
    cities = sorted({c for (c,) in online_items().filter(RentalItem.category == category)
                     .with_entities(RentalItem.city).distinct() if c})
    return render_template('rental/category.html', key=category, cat=cat, items=items[:PER_PAGE * 4],
                           city=city, q=q, start=start, end=end, cities=cities, categories=CATEGORIES)


@rental.route('/bien/<int:item_id>', methods=['GET', 'POST'])
@rental.route('/bien/<int:item_id>-<slug>', methods=['GET', 'POST'])
def item(item_id, slug=None):
    it = db.session.get(RentalItem, item_id)
    if not it or not it.is_online:
        abort(404)
    if request.method == 'GET' and slug != it.slug:
        return redirect(url_for('rental.item', item_id=it.id, slug=it.slug), 301)
    form = {}
    if request.method == 'POST':
        form = {k: (request.form.get(k) or '').strip() for k in
                ('du', 'au', 'name', 'email', 'phone', 'message', 'website', 'accept')}
        if form['website']:  # champ invisible : rempli seulement par les robots
            return redirect(url_for('rental.item', item_id=it.id, slug=it.slug))
        start, end = svc.parse_date(form['du']), svc.parse_date(form['au'])
        error = svc.check_dates(it, start, end)
        if not error and not (form['name'] and form['phone'] and EMAIL.match(form['email'])):
            error = 'Indiquez votre nom, votre téléphone et un e-mail valide.'
        if not error and not form['accept']:
            error = 'Merci de cocher la case : le loueur confirme lui-même, selon ses conditions.'
        if error:
            flash(error, 'error')
        else:
            req = svc.create_request(it, start, end, form['name'], form['email'], form['phone'], form['message'])
            flash('Demande envoyée au loueur. Vous recevez un e-mail dès sa réponse.', 'success')
            return redirect(url_for('rental.request_status', token=req.token))
    start, end = svc.parse_date(request.args.get('du')), svc.parse_date(request.args.get('au'))
    quote = it.quote(start, end) if start and end and end >= start else None
    others = online_items().filter(RentalItem.category == it.category, RentalItem.id != it.id) \
        .order_by(RentalItem.created_at.desc()).limit(4).all()
    return render_template('rental/item.html', it=it, cat=CATEGORIES[it.category], months=_months(busy_days(it)),
                           today=date.today(), form=form, start=start, end=end, quote=quote, others=others,
                           categories=CATEGORIES)


def _months(busy, count=3):
    """Petit calendrier des `count` prochains mois : [(« décembre 2026 », cases vides avant le 1er, [(jour, passé ou pris ?)])]"""
    names = ('janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre',
             'novembre', 'décembre')
    today = date.today()
    first = today.replace(day=1)
    out = []
    for _ in range(count):
        nxt = (first + timedelta(days=32)).replace(day=1)
        days = []
        d = first
        while d < nxt:
            days.append((d.day, d < today or d in busy))
            d += timedelta(days=1)
        out.append((f'{names[first.month - 1]} {first.year}', first.weekday(), days))
        first = nxt
    return out


@rental.route('/demande/<token>', methods=['GET', 'POST'])
def request_status(token):
    req = RentalRequest.query.filter_by(token=token).first_or_404()
    if request.method == 'POST' and request.form.get('action') == 'cancel' and req.status == 'nouvelle':
        req.status = 'annulee'
        db.session.commit()
        svc._send(req.owner.email, f'Demande {req.ref} annulée par le client',
                  f'<p>{svc.escape(req.customer_name)} a annulé sa demande {req.ref} '
                  f'({svc.escape(req.item.title)}, du {svc.fr_date(req.start_date)} au {svc.fr_date(req.end_date)}). '
                  'Rien à faire de votre côté.</p>', 'location_annulee')
        flash('Demande annulée. Le loueur est prévenu.', 'success')
        return redirect(url_for('rental.request_status', token=token))
    return render_template('rental/request_status.html', req=req, fr_date=svc.fr_date, euros=svc.euros)


# ------------------------------------------------------------------------------- espace du loueur
def _owner(token):
    owner = RentalOwner.query.filter_by(manage_token=token).first()
    if not owner or len(token) < 20:
        abort(404)
    return owner


@rental.route('/espace/<token>')
def owner_space(token):
    owner = _owner(token)
    reqs = RentalRequest.query.filter_by(owner_id=owner.id).order_by(RentalRequest.created_at.desc()).limit(200).all()
    pending = [r for r in reqs if r.status == 'nouvelle']
    upcoming = [r for r in reqs if r.status == 'confirmee' and r.end_date >= date.today()]
    others = [r for r in reqs if r not in pending and r not in upcoming][:50]
    items = owner.items.order_by(RentalItem.category, RentalItem.title).all()
    blocks = {i.id: i.blocks.filter(RentalBlock.end_date >= date.today()).order_by(RentalBlock.start_date).all()
              for i in items}
    return render_template('rental/owner_space.html', owner=owner, pending=pending, upcoming=upcoming,
                           others=others, items=items, blocks=blocks, fr_date=svc.fr_date, euros=svc.euros,
                           today=date.today())


@rental.route('/espace/<token>/demande/<int:req_id>', methods=['POST'])
def owner_answer(token, req_id):
    owner = _owner(token)
    req = RentalRequest.query.filter_by(id=req_id, owner_id=owner.id).first_or_404()
    accept = request.form.get('action') == 'accept'
    raw = (request.form.get('final_price') or '').replace(',', '.').replace('€', '').strip()
    try:
        final_price = float(raw) if raw else None
    except ValueError:
        final_price = None
    error = svc.answer(req, accept, request.form.get('note'), final_price)
    if error:
        flash(error, 'error')
    else:
        flash(f'Demande {req.ref} {"confirmée" if accept else "refusée"} : le client est prévenu par e-mail.', 'success')
    return redirect(url_for('rental.owner_space', token=token))


@rental.route('/espace/<token>/disponibilites', methods=['POST'])
def owner_block(token):
    owner = _owner(token)
    it = RentalItem.query.filter_by(id=request.form.get('item_id', type=int), owner_id=owner.id).first_or_404()
    action = request.form.get('action')
    if action == 'unblock':
        RentalBlock.query.filter_by(id=request.form.get('block_id', type=int), item_id=it.id).delete()
        db.session.commit()
        flash('Dates libérées.', 'success')
    elif action in ('pause', 'resume'):
        if it.status != 'brouillon':  # un brouillon est mis en ligne par MPS, après relecture
            it.status = 'pause' if action == 'pause' else 'en_ligne'
            db.session.commit()
            flash(f'« {it.title} » {"en pause : il n’apparaît plus sur le site" if action == "pause" else "de nouveau en ligne"}.', 'success')
    else:
        start, end = svc.parse_date(request.form.get('du')), svc.parse_date(request.form.get('au') or request.form.get('du'))
        if not start or not end or end < start:
            flash('Dates à bloquer : début et fin, la fin après le début.', 'error')
        else:
            db.session.add(RentalBlock(item_id=it.id, start_date=start, end_date=end,
                                       reason=(request.form.get('reason') or '').strip()[:120] or 'Indisponible'))
            db.session.commit()
            flash(f'« {it.title} » indisponible du {svc.fr_date(start)} au {svc.fr_date(end)}.', 'success')
    return redirect(url_for('rental.owner_space', token=token) + f'#bien-{it.id}')
