"""
Admin MPS › Location (/admin/location) : loueurs, biens, demandes et commissions.

- Tableau de bord : demandes en attente, locations à venir, commissions à facturer par loueur.
- Loueurs : fiche (contact, conditions, taux de commission), lien de son espace, ses biens.
- Biens : catégorie, tarifs, caution, photos (envoi ou adresses), caractéristiques, état.
- Demandes : répondre à la place du loueur (au téléphone par exemple), terminer, annuler, noter la
  commission comme facturée.
"""
import csv
import io
from datetime import date, datetime

from flask import Response, flash, redirect, render_template, request, url_for
from flask_login import login_required
from slugify import slugify

from extensions import db
from routes.admin import admin_bp, admin_required


def _float(raw):
    raw = (raw or '').replace(',', '.').replace('€', '').replace('%', '').strip()
    if not raw:
        return None
    try:
        return round(float(raw), 2)
    except ValueError:
        return False


@admin_bp.route('/location')
@login_required
@admin_required
def rental_dashboard():
    from models.rental import CATEGORIES, RentalItem, RentalOwner, RentalRequest
    status = request.args.get('etat') or ''
    reqs = RentalRequest.query
    if status:
        reqs = reqs.filter_by(status=status)
    reqs = reqs.order_by(RentalRequest.created_at.desc()).limit(100).all()
    owners = RentalOwner.query.order_by(RentalOwner.name).all()
    due = {}
    for r in RentalRequest.query.filter(RentalRequest.status.in_(('confirmee', 'terminee')),
                                        RentalRequest.commission_invoiced_at.is_(None)):
        d = due.setdefault(r.owner_id, {'owner': r.owner, 'count': 0, 'total': 0.0})
        d['count'] += 1
        d['total'] = round(d['total'] + r.commission, 2)
    stats = {
        'pending': RentalRequest.query.filter_by(status='nouvelle').count(),
        'upcoming': RentalRequest.query.filter(RentalRequest.status == 'confirmee',
                                               RentalRequest.end_date >= date.today()).count(),
        'online': RentalItem.query.join(RentalOwner).filter(RentalItem.status == 'en_ligne',
                                                            RentalOwner.status == 'actif').count(),
        'items': RentalItem.query.count(),
    }
    counts = {o.id: {'items': o.items.count(), 'online': o.items.filter_by(status='en_ligne').count()} for o in owners}
    from models.rental import REQUEST_STATUSES
    return render_template('admin/rental_dashboard.html', reqs=reqs, owners=owners, due=list(due.values()),
                           stats=stats, counts=counts, statuses=REQUEST_STATUSES, status=status,
                           categories=CATEGORIES)


@admin_bp.route('/location/commissions.csv')
@login_required
@admin_required
def rental_commissions_csv():
    """Commissions dues (locations confirmées ou terminées), pour facturer chaque loueur"""
    from models.rental import RentalRequest
    out = io.StringIO()
    w = csv.writer(out, delimiter=';')
    w.writerow(['Référence', 'Loueur', 'SIRET', 'Bien', 'Début', 'Fin', 'Prix (€)', 'Taux (%)', 'Commission (€)',
                'État', 'Facturée le'])
    for r in RentalRequest.query.filter(RentalRequest.status.in_(('confirmee', 'terminee'))) \
            .order_by(RentalRequest.owner_id, RentalRequest.start_date):
        w.writerow([r.ref, r.owner.name, r.owner.siret or '', r.item.title, r.start_date.isoformat(),
                    r.end_date.isoformat(), f'{r.price:.2f}'.replace('.', ','), f'{r.commission_rate:g}'.replace('.', ','),
                    f'{r.commission:.2f}'.replace('.', ','), r.status_label,
                    r.commission_invoiced_at.strftime('%d/%m/%Y') if r.commission_invoiced_at else ''])
    return Response('﻿' + out.getvalue(), mimetype='text/csv',
                    headers={'Content-Disposition': 'attachment; filename=commissions-location.csv'})


# ---------------------------------------------------------------------------------------- loueurs
@admin_bp.route('/location/loueurs/nouveau', methods=['GET', 'POST'])
@admin_bp.route('/location/loueurs/<int:owner_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def rental_owner(owner_id=None):
    from models.rental import OWNER_STATUSES, RentalOwner
    owner = db.session.get(RentalOwner, owner_id) if owner_id else None
    if owner_id and not owner:
        return redirect(url_for('admin.rental_dashboard'))
    if request.method == 'POST':
        f = request.form
        if owner and f.get('action') == 'new_token':
            owner.new_token()
            db.session.commit()
            flash("Nouveau lien d'espace créé : l'ancien ne fonctionne plus. Envoyez le nouveau au loueur.", 'success')
            return redirect(url_for('admin.rental_owner', owner_id=owner.id))
        name, email = (f.get('name') or '').strip()[:120], (f.get('email') or '').strip()[:160]
        rate = _float(f.get('commission_rate'))
        errors = []
        if not name or '@' not in email:
            errors.append('Nom et e-mail du loueur obligatoires.')
        if rate is False or (rate is not None and not 0 <= rate <= 50):
            errors.append('Commission : un pourcentage entre 0 et 50, ou vide pour le taux par défaut.')
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('admin/rental_owner.html', owner=owner, form=f, statuses=OWNER_STATUSES)
        is_new = owner is None
        owner = owner or RentalOwner()
        owner.name, owner.email = name, email
        for key, size in (('contact_name', 120), ('phone', 30), ('city', 80), ('siret', 20)):
            setattr(owner, key, (f.get(key) or '').strip()[:size] or None)
        for key in ('description', 'conditions', 'notes'):
            setattr(owner, key, (f.get(key) or '').strip() or None)
        owner.commission_rate = rate
        owner.status = f.get('status') if f.get('status') in OWNER_STATUSES else 'actif'
        if is_new:
            db.session.add(owner)
        db.session.commit()
        flash('Loueur créé. Ajoutez maintenant ses biens.' if is_new else 'Loueur enregistré.', 'success')
        return redirect(url_for('admin.rental_owner', owner_id=owner.id))
    return render_template('admin/rental_owner.html', owner=owner, form={}, statuses=OWNER_STATUSES)


# ------------------------------------------------------------------------------------------ biens
@admin_bp.route('/location/biens/nouveau', methods=['GET', 'POST'])
@admin_bp.route('/location/biens/<int:item_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def rental_item(item_id=None):
    import json
    from models.rental import CATEGORIES, FEATURES, ITEM_STATUSES, RentalItem, RentalOwner
    from services.rental import save_photo
    it = db.session.get(RentalItem, item_id) if item_id else None
    if item_id and not it:
        return redirect(url_for('admin.rental_dashboard'))
    owners = RentalOwner.query.order_by(RentalOwner.name).all()
    if not owners:
        flash("Créez d'abord le loueur.", 'error')
        return redirect(url_for('admin.rental_owner'))
    if request.method == 'POST':
        f = request.form
        errors = []
        owner = db.session.get(RentalOwner, f.get('owner_id', type=int) or 0)
        category = f.get('category')
        title = (f.get('title') or '').strip()[:140]
        price_day, price_week, deposit = _float(f.get('price_day')), _float(f.get('price_week')), _float(f.get('deposit'))
        if not owner:
            errors.append('Choisissez le loueur.')
        if category not in CATEGORIES:
            errors.append('Choisissez la catégorie.')
        if not title:
            errors.append('Titre obligatoire.')
        if not price_day or price_day <= 0:
            errors.append('Tarif par jour obligatoire (en euros).')
        if price_week is False or deposit is False:
            errors.append('Tarif semaine et caution : des montants en euros, ou vides.')
        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('admin/rental_item.html', it=it, form=f, owners=owners, categories=CATEGORIES,
                                   features=FEATURES, statuses=ITEM_STATUSES, photos=f.get('photos', ''), values={})
        is_new = it is None
        it = it or RentalItem()
        it.owner_id, it.category, it.title = owner.id, category, title
        it.slug = slugify(title)[:160] or 'bien'
        it.city = (f.get('city') or '').strip()[:80] or owner.city
        it.description = (f.get('description') or '').strip() or None
        it.included = (f.get('included') or '').strip() or None
        it.price_day, it.price_week, it.deposit = price_day, price_week or None, deposit or None
        it.min_days = max(1, f.get('min_days', type=int) or 1)
        it.status = f.get('status') if f.get('status') in ITEM_STATUSES else 'brouillon'
        values = {k: (f.get(f'feat_{k}') or '').strip()[:120] for k, _ in FEATURES[category]}
        values = {k: v for k, v in values.items() if v}
        it.features = json.dumps(values, ensure_ascii=False) if values else None
        urls = [u for u in (f.get('photos') or '').splitlines() if u.strip().startswith(('https://', '/static/'))]
        rejected = 0
        for storage in request.files.getlist('photo_files'):
            if storage and storage.filename:
                url = save_photo(storage)
                if url:
                    urls.append(url)
                else:
                    rejected += 1
        it.set_photos(urls)
        if is_new:
            db.session.add(it)
        db.session.commit()
        if rejected:
            flash(f'{rejected} photo(s) refusée(s) : jpg, png ou webp de 6 Mo au plus.', 'error')
        flash('Bien enregistré.' + (' Il est en brouillon : passez-le « En ligne » après relecture.'
                                    if it.status == 'brouillon' else ''), 'success')
        return redirect(url_for('admin.rental_item', item_id=it.id))
    preset = {'owner_id': request.args.get('owner', type=int)}
    return render_template('admin/rental_item.html', it=it, form=preset, owners=owners, categories=CATEGORIES,
                           features=FEATURES, statuses=ITEM_STATUSES,
                           photos='\n'.join(it.get_photos()) if it else '',
                           values=it.feature_values() if it else {})


# --------------------------------------------------------------------------------------- demandes
@admin_bp.route('/location/demandes/<int:req_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def rental_request(req_id):
    from models.rental import RentalRequest
    from services import rental as svc
    req = db.session.get(RentalRequest, req_id)
    if not req:
        return redirect(url_for('admin.rental_dashboard'))
    if request.method == 'POST':
        action = request.form.get('action')
        if action in ('accept', 'refuse'):
            price = _float(request.form.get('final_price'))
            error = svc.answer(req, action == 'accept', request.form.get('note'), price or None)
            flash(error or 'Réponse enregistrée : le client est prévenu par e-mail.', 'error' if error else 'success')
        elif action == 'done' and req.status == 'confirmee':
            req.status = 'terminee'
            flash('Location terminée.', 'success')
        elif action == 'cancel' and req.status in ('nouvelle', 'confirmee'):
            req.status = 'annulee'
            flash('Demande annulée (aucun e-mail envoyé : prévenez le client et le loueur si besoin).', 'success')
        elif action == 'invoiced' and req.commission_due:
            req.commission_invoiced_at = None if req.commission_invoiced_at else datetime.utcnow()
            flash('Commission notée comme facturée.' if req.commission_invoiced_at else 'Commission à facturer.', 'success')
        elif action == 'price':
            price = _float(request.form.get('final_price'))
            if price:
                req.final_price = price
                flash('Prix de la location mis à jour : la commission suit.', 'success')
        db.session.commit()
        return redirect(url_for('admin.rental_request', req_id=req.id))
    return render_template('admin/rental_request.html', req=req, fr_date=svc.fr_date, euros=svc.euros)
