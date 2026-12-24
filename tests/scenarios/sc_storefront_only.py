"""Produits réservés à leurs boutiques : absents de multiproshop.com (accueil, catalogue, fiche, recherche,
plan du site, panier), servis par l'API partenaire à leur boutique, et prix jamais remplacé par la grille."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ.pop('INES_API_KEY', None)
import app as appmod
from extensions import db, cache
app = appmod.create_app('testing'); appmod.app = app
from models.category import Category
from models.product import Product

with app.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    c = Category(name='Bijoux', slug='bijoux', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    shared = Product(name='Collier partagé Alpha', slug='collier-partage', sku='S1', cj_pid='CJS1', price=9.9, cost_price=2, stock=50,
                     category_id=c.id, is_active=True, published=True, projects='orvane')
    reserved = Product(name='Collier réservé Omega', slug='collier-reserve', sku='R1', cj_pid='CJR1', price=24.9, cost_price=2, stock=50,
                       category_id=c.id, is_active=True, published=True, projects='orvane', storefront_only=True)
    db.session.add_all([shared, reserved]); db.session.commit()
    shared_id, reserved_id = shared.id, reserved.id

cl = app.test_client()
pages = {'/': 200, '/products/': 200, f'/products/category/{1}': 200, '/search/?q=Collier': 200, '/sitemap.xml': 200}
for url in pages:
    r = cl.get(url)
    html = r.get_data(as_text=True)
    assert r.status_code == 200, (url, r.status_code)
    assert 'Omega' not in html and 'collier-reserve' not in html and f'/products/{reserved_id}"' not in html, url
assert 'Alpha' in cl.get('/products/').get_data(as_text=True)
assert cl.get(f'/products/{reserved_id}').status_code == 302  # « Produit introuvable », retour au catalogue
page = cl.get(f'/products/{shared_id}')
assert page.status_code == 200 and 'Omega' not in page.get_data(as_text=True)  # ni dans « produits similaires »
assert cl.post('/cart/add', json={'product_id': reserved_id, 'quantity': 1}).status_code == 404
print('absent de multiproshop.com OK')

# La boutique le voit, à son prix
names = {p['name']: p['price'] for p in cl.get('/api/partner/catalogue?project=orvane').get_json()['products']}
assert names == {'Collier partagé Alpha': 9.9, 'Collier réservé Omega': 24.9}, names
print('servi à sa boutique OK')

# Admin et tâches de fond : tous les produits
with app.app_context():
    assert Product.query.count() == 2 and db.session.get(Product, reserved_id).storefront_only is True

# Publication : la grille ne remplace pas son prix
import services.publication as pub
pub.enrich = lambda product, api: {}
pub.refresh_stock = lambda product, api, deadline: None
pub.check_delivery = lambda product, shipping, deadline: None
pub._api = lambda: object()
pub._shipping = lambda: object()
with app.app_context():
    p = db.session.get(Product, reserved_id); p.published_at = None
    assert pub.prepare(p) is None and p.price == 24.9, p.price
    s = db.session.get(Product, shared_id); s.published_at = None
    assert pub.prepare(s) is None and s.price == 9.9  # grille : 2 € × 2,5 = 5 → plancher 9,90 €
    db.session.rollback()
print('prix de la boutique gardé OK')
