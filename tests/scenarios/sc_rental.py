"""Location multi-loueurs : loueur et bien créés dans l'admin, catalogue public, demande de réservation,
réponse du loueur depuis son espace, dates bloquées, commission, sitemap et API partenaires."""
import io
import os
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ.pop('INES_API_KEY', None)
from datetime import date, timedelta
import app as appmod
from extensions import db, cache
app = appmod.create_app('testing'); appmod.app = app
from models.rental import RentalBlock, RentalItem, RentalOwner, RentalRequest
from models.role import Role
from models.user import User

sent = []
import utils.email as email_mod
email_mod.send_email = lambda **kw: sent.append(kw)

with app.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    r = Role(name='admin'); db.session.add(r); db.session.flush()
    u = User(username='boss', email='b@x.com', role_id=r.id); u.set_password('pw123456'); db.session.add(u)
    db.session.commit()

pub = app.test_client()
assert pub.get('/admin/location').status_code in (302, 401, 403)
cl = app.test_client()
cl.post('/auth/admin-login', data={'username': 'boss', 'password': 'pw123456'})

# Admin : loueur, puis bien (brouillon, puis en ligne)
assert 'Aucun loueur' in cl.get('/admin/location').get_data(as_text=True)
r = cl.post('/admin/location/loueurs/nouveau', data={'name': 'Tampon Autos', 'email': 'loueur@x.com', 'phone': '0693 00 00 00',
                                                     'city': 'Le Tampon', 'commission_rate': '12',
                                                     'conditions': 'Caution par chèque, permis de 3 ans.'})
assert r.status_code == 302, r.status_code
bad = cl.post('/admin/location/loueurs/nouveau', data={'name': 'X', 'email': 'x@x.com', 'commission_rate': '80'})
assert 'entre 0 et 50' in bad.get_data(as_text=True)
with app.app_context():
    owner = RentalOwner.query.one()
    owner_id, token = owner.id, owner.manage_token
    assert owner.commission_rate == 12 and len(token) >= 30
r = cl.post('/admin/location/biens/nouveau', data={
    'owner_id': owner_id, 'category': 'vehicules', 'title': 'Clio V automatique', 'price_day': '35', 'price_week': '210',
    'deposit': '800', 'min_days': '2', 'status': 'brouillon', 'feat_places': '5', 'feat_boite': 'Automatique',
    'photos': 'https://exemple.re/clio.jpg\npas-une-adresse',
    'photo_files': [(io.BytesIO(b'\x89PNG fake'), 'clio2.png'), (io.BytesIO(b'exe'), 'virus.exe')]},
    content_type='multipart/form-data')
assert r.status_code == 302
with app.app_context():
    it = RentalItem.query.one()
    item_id, slug = it.id, it.slug
    photos = it.get_photos()
    assert slug == 'clio-v-automatique' and it.city == 'Le Tampon'
    assert photos[0] == 'https://exemple.re/clio.jpg' and len(photos) == 2 and photos[1].startswith('/static/uploads/location/'), photos
    assert dict(it.get_features()) == {'Places': '5', 'Boîte (manuelle, automatique)': 'Automatique'}
    os.remove(os.path.join(ROOT, photos[1].lstrip('/')))
    # Tarif : 3 jours au jour, 7 jours au tarif semaine, 9 jours = semaine + 2 jours
    d0 = date.today()
    assert it.quote(d0, d0 + timedelta(days=3)) == (3, 105)
    assert it.quote(d0, d0 + timedelta(days=7)) == (7, 210)
    assert it.quote(d0, d0 + timedelta(days=9)) == (9, 280)
    assert it.quote(d0, d0) == (1, 35)
assert pub.get(f'/location/bien/{item_id}').status_code == 404  # brouillon : pas en ligne
assert 'Clio' not in pub.get('/location/vehicules').get_data(as_text=True)
with app.app_context():
    db.session.get(RentalItem, item_id).status = 'en_ligne'; db.session.commit()
print('admin OK')

# Public : accueil, catégorie, fiche (redirection vers l'adresse avec le slug)
h = pub.get('/location/').get_data(as_text=True)
assert 'Location à La Réunion' in h and 'Clio V automatique' in h and 'Lieux pour événements' in h
assert 'Clio V automatique' in pub.get('/location/vehicules?ville=Le+Tampon').get_data(as_text=True)
assert 'Clio V automatique' not in pub.get('/location/materiel').get_data(as_text=True)
assert pub.get('/location/bateaux').status_code == 404
r = pub.get(f'/location/bien/{item_id}')
assert r.status_code == 301 and r.headers['Location'].endswith(f'/location/bien/{item_id}-{slug}')
start, end = date.today() + timedelta(days=10), date.today() + timedelta(days=13)
h = pub.get(f'/location/bien/{item_id}-{slug}?du={start}&au={end}').get_data(as_text=True)
assert 'Caution demandée par le loueur : 800' in h and '105,00 €' in h and 'Caution par chèque' in h, h[-3000:]
assert 'Envoyer la demande' in h
print('catalogue OK')

# Demande : erreurs (durée minimum, case, robot), puis demande valide
url = f'/location/bien/{item_id}-{slug}'
form = {'du': str(start), 'au': str(end), 'name': 'Marie Payet', 'email': 'marie@x.com', 'phone': '0692 11 22 33',
        'message': 'Prise en charge à 9 h', 'accept': '1'}
h = pub.post(url, data={**form, 'au': str(start + timedelta(days=1))}, follow_redirects=True).get_data(as_text=True)
assert 'minimum 2 jour' in h
h = pub.post(url, data={**form, 'accept': ''}, follow_redirects=True).get_data(as_text=True)
assert 'cocher la case' in h
pub.post(url, data={**form, 'website': 'spam'})
with app.app_context():
    assert RentalRequest.query.count() == 0
r = pub.post(url, data=form)
assert r.status_code == 302 and '/location/demande/' in r.headers['Location']
status_url = r.headers['Location']
with app.app_context():
    req = RentalRequest.query.one()
    req_id = req.id
    assert req.days == 3 and req.estimated_price == 105 and req.commission_rate == 12 and req.status == 'nouvelle'
    assert req.commission == 12.6
    from models.admin_notification import AdminNotification
    assert AdminNotification.query.filter_by(kind='rental').count() == 1
assert {m['to'] for m in sent} == {'loueur@x.com', 'marie@x.com'}, sent
owner_mail = next(m for m in sent if m['to'] == 'loueur@x.com')
assert f'/location/espace/{token}' in owner_mail['html'] and '0692 11 22 33' in owner_mail['html']
assert 'En attente du loueur' in pub.get(status_url).get_data(as_text=True)
# Une demande en attente ne bloque pas : une deuxième demande sur les mêmes dates passe
pub.post(url, data={**form, 'name': 'Paul Hoarau', 'email': 'paul@x.com'})
with app.app_context():
    assert RentalRequest.query.count() == 2
    req2_id = RentalRequest.query.filter_by(customer_name='Paul Hoarau').one().id
print('demande OK')

# Espace du loueur : mauvais lien, confirmation avec prix final, puis l'autre demande ne peut plus être confirmée
assert pub.get('/location/espace/mauvais-jeton-de-loueur-123').status_code == 404
h = pub.get(f'/location/espace/{token}').get_data(as_text=True)
assert 'Demandes à traiter (2)' in h and 'Marie Payet' in h
sent.clear()
pub.post(f'/location/espace/{token}/demande/{req_id}', data={'action': 'accept', 'note': 'RDV au Tampon, 9 h', 'final_price': '100'})
with app.app_context():
    req = db.session.get(RentalRequest, req_id)
    assert req.status == 'confirmee' and req.final_price == 100 and req.commission == 12
    assert not db.session.get(RentalItem, item_id).is_free(start, end)
assert sent and sent[0]['to'] == 'marie@x.com' and '0693 00 00 00' in sent[0]['html'] and 'RDV au Tampon' in sent[0]['html']
h = pub.post(f'/location/espace/{token}/demande/{req2_id}', data={'action': 'accept'}, follow_redirects=True).get_data(as_text=True)
assert 'déjà prises' in h
pub.post(f'/location/espace/{token}/demande/{req2_id}', data={'action': 'refuse', 'note': 'Déjà loué'})
with app.app_context():
    assert db.session.get(RentalRequest, req2_id).status == 'refusee'
h = pub.get(status_url).get_data(as_text=True)
assert 'Confirmée' in h and '0693 00 00 00' in h
# Plus de demande possible sur ces dates ; la catégorie filtrée par dates ne montre plus le bien
h = pub.post(url, data={**form, 'name': 'Jo'}, follow_redirects=True).get_data(as_text=True)
assert "pas disponible sur ces dates" in h
assert 'Clio V automatique' not in pub.get(f'/location/vehicules?du={start}&au={end}').get_data(as_text=True)
print('espace loueur OK')

# Dates bloquées par le loueur, puis libérées ; pause du bien
b0 = date.today() + timedelta(days=30)
pub.post(f'/location/espace/{token}/disponibilites', data={'item_id': item_id, 'du': str(b0), 'au': str(b0 + timedelta(days=2)), 'reason': 'Entretien'})
with app.app_context():
    it = db.session.get(RentalItem, item_id)
    assert not it.is_free(b0 + timedelta(days=1), b0 + timedelta(days=5))
    block_id = RentalBlock.query.one().id
pub.post(f'/location/espace/{token}/disponibilites', data={'item_id': item_id, 'action': 'unblock', 'block_id': block_id})
with app.app_context():
    assert RentalBlock.query.count() == 0
pub.post(f'/location/espace/{token}/disponibilites', data={'item_id': item_id, 'action': 'pause'})
assert pub.get(url).status_code == 404
pub.post(f'/location/espace/{token}/disponibilites', data={'item_id': item_id, 'action': 'resume'})
assert pub.get(url).status_code == 200
print('disponibilités OK')

# Admin : tableau de bord, commission facturée, export, nouveau lien d'espace
h = cl.get('/admin/location').get_data(as_text=True)
assert 'LOC-' in h and 'Tampon Autos' in h and '12,00 €' in h, h[-3000:]
assert 'Marie Payet' in cl.get(f'/admin/location/demandes/{req_id}').get_data(as_text=True)
cl.post(f'/admin/location/demandes/{req_id}', data={'action': 'invoiced'})
with app.app_context():
    assert db.session.get(RentalRequest, req_id).commission_invoiced_at is not None
csv_text = cl.get('/admin/location/commissions.csv').get_data(as_text=True)
assert 'Tampon Autos' in csv_text and '12,00' in csv_text
cl.post(f'/admin/location/demandes/{req_id}', data={'action': 'done'})
cl.post(f'/admin/location/loueurs/{owner_id}', data={'action': 'new_token'})
assert pub.get(f'/location/espace/{token}').status_code == 404
assert cl.get(f'/admin/location/biens/{item_id}').status_code == 200
print('admin suivi OK')

# Sitemap et API partenaires
cache.clear()
xml = pub.get('/sitemap.xml').get_data(as_text=True)
assert f'/location/bien/{item_id}-{slug}' in xml and '/location/vehicules<' in xml and '/location/lieux<' not in xml
data = pub.get('/api/partner/location?category=vehicules').get_json()
assert data['total'] == 1 and data['items'][0]['title'] == 'Clio V automatique' and data['items'][0]['url'].startswith('http')
assert pub.get('/api/partner/location?category=bateaux').status_code == 400
# Loueur en pause : plus rien en ligne
cl.post(f'/admin/location/loueurs/{owner_id}', data={'name': 'Tampon Autos', 'email': 'loueur@x.com', 'status': 'pause'})
assert pub.get('/api/partner/location').get_json()['total'] == 0
assert pub.get(url).status_code == 404
print('sitemap et API OK')
