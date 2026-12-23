"""Boutiques et vitrines : création, produits (ajout, publication des brouillons, retrait), pause,
réglages publics lus par la boutique, seuil de livraison offerte et mention des commandes."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ.pop('INES_API_KEY', None)
os.environ['PARTNER_TOKEN_DIGITA'] = 'd' * 32
os.environ.pop('PARTNER_TOKEN_MAISON_ZEN', None)
import app as appmod
from extensions import db, cache
app = appmod.create_app('testing')
from models.category import Category
from models.product import Product
from models.role import Role
from models.storefront import Storefront, ensure_defaults
from models.user import User

with app.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    # Boutiques renommées avant leur lancement : fiche, produits rattachés et adresse suivent le nouveau code
    c0 = Category(name='Bien-être', slug='bien-etre', level=1, is_active=True, visible=True); db.session.add(c0); db.session.flush()
    db.session.add_all([
        Storefront(slug='recovia', name='Recovia', kind='boutique', status='preparation', url='https://recovia.multiproshop.com',
                   order_label='recovia.multiproshop.com', ines_prefix='RECOVIA_', notes='lots préparés'),
        Storefront(slug='patto', name='Patto', kind='boutique', status='preparation', url='https://patto.multiproshop.com',
                   order_label='patto.multiproshop.com', tagline='Des accessoires malins pour chats heureux'),
        Storefront(slug='nuvoa', name='Nuvoa', kind='boutique', status='en_ligne', url='https://nuvoa.multiproshop.com',
                   order_label='nuvoa.multiproshop.com'),  # déjà en ligne : jamais renommée
        Product(name='Rouleau', slug='rouleau', sku='RO1', price=19.9, cost_price=6, stock=5, category_id=c0.id,
                is_active=False, projects='recovia,serenis'),
    ])
    db.session.commit()
    ensure_defaults()
    kinova = Storefront.query.filter_by(slug='kinova').first()
    assert (kinova.name, kinova.url, kinova.order_label, kinova.ines_prefix, kinova.notes) == (
        'Kinova', 'https://kinova.multiproshop.com', 'kinova.multiproshop.com', 'KINOVA_', 'lots préparés')
    assert Storefront.query.filter_by(slug='felyo').first().tagline == 'Pour vos petits félins, et tous vos animaux'
    assert Product.query.filter_by(slug='rouleau').first().projects == 'kinova,serenis'
    assert Storefront.query.filter_by(slug='nuvoa').first() and Storefront.query.filter_by(slug='palto').first()
    assert not Storefront.query.filter(Storefront.slug.in_(['recovia', 'patto'])).count()
    print('renommage OK')
    db.session.remove(); db.drop_all(); db.create_all(); cache.clear()

    ensure_defaults(); ensure_defaults()  # une seule fois chacune
    assert {s.slug: s.kind for s in Storefront.query} == {'serenis': 'boutique', 'tonyalpha': 'vitrine', 'digita': 'vitrine',
        **{k: 'boutique' for k in ('kinova', 'horane', 'palto', 'felyo', 'odysa', 'orvane', 'tablia', 'ordena', 'signea',
                                   'soia', 'altika', 'verdea', 'arenza')}}
    horane = Storefront.query.filter_by(slug='horane').first()
    assert 'montres' in horane.description.lower() and 'bracelets interchangeables' in horane.product_type_list
    horane.description = 'Montres choisies par Anthony'; db.session.commit(); ensure_defaults()
    assert horane.description == 'Montres choisies par Anthony'  # un texte modifié dans l'admin reste
    assert Storefront.query.filter_by(slug='tonyalpha').first().order_label == 'tonyalpha80.com (ALIAS)'
    c = Category(name='Studio', slug='st', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    ring = Product(name='Anneau lumineux', slug='ring', sku='R1', price=19.9, cost_price=6, stock=50, category_id=c.id,
                   is_active=False, published=True, projects='digita')  # brouillon, hors CJ : pas d'appel CJ
    mic = Product(name='Micro-cravate', slug='mic', sku='M1', price=14.9, cost_price=5, stock=50, category_id=c.id,
                  is_active=True, published=True, cj_pid='M1', projects='serenis')
    lamp = Product(name='Lampe de bureau', slug='lamp', sku='L1', price=24.9, cost_price=9, stock=50, category_id=c.id,
                   is_active=True, published=True, cj_pid='L1')
    db.session.add_all([ring, mic, lamp])
    r = Role(name='admin'); db.session.add(r); db.session.flush()
    u = User(username='boss', email='b@x.com', role_id=r.id); u.set_password('pw123456'); db.session.add(u)
    db.session.commit()
    ring_id, mic_id, lamp_id = ring.id, mic.id, lamp.id

pub = app.test_client()
assert pub.get('/admin/vitrines').status_code in (302, 401, 403)  # réservé aux admins
cl = app.test_client()
cl.post('/auth/admin-login', data={'username': 'boss', 'password': 'pw123456'})

h = cl.get('/admin/vitrines').get_data(as_text=True)
assert 'Montres choisies par Anthony' in h and 'Fontaines à eau' in h  # type de boutique et types de produits
assert 'Sérénis' in h and 'ALIAS' in h and 'DIGITA' in h and '1 en brouillon' in h, h[-3000:]
print('liste OK')

# Catalogue de DIGITA : le brouillon n'y est pas ; on ajoute le micro et la lampe, puis on publie les brouillons
cat = lambda: {p['id'] for p in pub.get('/api/partner/catalogue?project=digita').get_json()['products']}
assert cat() == set()
cl.post('/admin/vitrines/digita/produits', data={'action': 'add', 'ids': [str(mic_id)], 'id_list': f'{lamp_id}'})
assert cat() == {mic_id, lamp_id}
with app.app_context():
    assert db.session.get(Product, mic_id).projects == 'digita,serenis'  # Sérénis garde le produit
cl.post('/admin/vitrines/digita/produits', data={'action': 'publish'})  # rien de coché : tous les brouillons
assert cat() == {mic_id, lamp_id, ring_id}
with app.app_context():
    ring = db.session.get(Product, ring_id)
    assert ring.is_active and ring.published_at is not None
h = pub.get('/selection/digita').get_data(as_text=True)
assert 'La sélection DIGITA' in h and 'Anneau lumineux' in h and 'Micro-cravate' in h and 'Lampe de bureau' in h, h[-2000:]
assert pub.get('/selection/inconnue').status_code == 404
cache.clear()
cl.post('/admin/vitrines/digita/produits', data={'action': 'remove', 'ids': [str(lamp_id)]})
assert cat() == {mic_id, ring_id}
page = cl.get('/admin/vitrines/digita?q=Lampe').get_data(as_text=True)
assert 'Lampe de bureau' in page and 'Jeton de la vitrine : PARTNER_TOKEN_DIGITA' in page, page[-3000:]
print('produits OK')

# Réglages : seuil propre, pause, réglages publics
cl.post('/admin/vitrines/digita', data={'name': 'DIGITA', 'status': 'en_ligne', 'url': 'https://digita.buzz/boutique',
                                        'free_shipping_threshold': '49', 'color': '#7c3aed', 'delivery_days': '10-18',
                                        'description': 'Vitrine agence', 'product_types': 'Lumière, Son'})
with app.app_context():
    d = Storefront.query.filter_by(slug='digita').first()
    assert d.description == 'Vitrine agence' and d.product_type_list == ['Lumière', 'Son']
assert 'Vitrine agence' in cl.get('/admin/vitrines/digita').get_data(as_text=True)
data = pub.get('/api/partner/catalogue?project=digita').get_json()
assert data['free_shipping']['threshold'] == 49, data['free_shipping']
info = pub.get('/api/partner/storefront/digita').get_json()
assert info['status'] == 'en_ligne' and info['delivery_days'] == '10-18' and info['free_shipping_threshold'] == 49, info
assert pub.get('/api/partner/storefront/inconnue').status_code == 404
r = cl.post('/admin/vitrines/digita', data={'name': 'DIGITA', 'status': 'en_ligne', 'color': 'violet', 'lots': '{pas du json'})
with app.app_context():
    assert Storefront.query.filter_by(slug='digita').first().color == '#7c3aed'  # erreur : rien n'est changé
cl.post('/admin/vitrines/digita', data={'name': 'DIGITA', 'status': 'pause'})
assert cat() == set()
cache.clear()
assert pub.get('/selection/digita').status_code == 404  # en pause : plus de page
assert pub.get(f'/api/partner/products/{mic_id}?project=digita').status_code == 404
assert pub.get(f'/api/partner/products/{mic_id}?project=serenis').status_code == 200  # les autres sites continuent
print('réglages et pause OK')

# Création d'une nouvelle boutique
assert cl.post('/admin/vitrines/nouvelle', data={'slug': 'ines', 'name': 'X', 'url': 'https://x.fr'}).status_code == 200
r = cl.post('/admin/vitrines/nouvelle', data={'slug': 'maison-zen', 'name': 'Maison Zen', 'kind': 'boutique',
                                              'url': 'https://zen.multiproshop.com'})
assert r.status_code == 302 and r.headers['Location'].endswith('/admin/vitrines/maison-zen'), r.status_code
page = cl.get('/admin/vitrines/maison-zen').get_data(as_text=True)
assert 'PARTNER_TOKEN_MAISON_ZEN' in page and 'maison-zen-web' in page and "Lots de l'accueil" in page
with app.app_context():
    zen = Storefront.query.filter_by(slug='maison-zen').first()
    assert zen.order_label == 'zen.multiproshop.com' and zen.status == 'preparation' and not zen.token_configured
    from routes.partner_api import site_label
    assert site_label('maison-zen') == 'zen.multiproshop.com' and site_label('serenis') == 'serenis.multiproshop.com'
print('création OK')
