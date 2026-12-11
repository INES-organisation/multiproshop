"""Fiche admin d'un produit CJ importé : panneau de gestion, rechargement CJ, variantes, rédaction, aperçu"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ.pop('INES_API_KEY', None)
import app as appmod
from extensions import db, cache
app = appmod.create_app('testing')
from models.category import Category
from models.product import Product
from models.product_variant import ProductVariant
from models.user import User
from models.role import Role
with app.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    c = Category(name='Montres', slug='montres', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    p = Product(name='Smart Watch Men', slug='smart-watch-men', sku='W1', price=29.9, cost_price=9.0, stock=0,
                category_id=c.id, is_active=False, cj_pid='PW1', description='<p>watch for men</p>'); db.session.add(p)
    Product(name='Other', slug='other', sku='O1', price=10, category_id=c.id)
    db.session.add(Product(name='Other', slug='montre-fr', sku='O2', price=10, category_id=c.id))
    r = Role(name='admin'); db.session.add(r); db.session.flush()
    u = User(username='boss', email='b@x.com', role_id=r.id); u.set_password('pw123456'); db.session.add(u)
    db.session.commit(); pid = p.id; cid = c.id
cl = app.test_client()
cl.post('/auth/admin-login', data={'username': 'boss', 'password': 'pw123456'})

class Fake:
    def get_product_details(self, pid):
        return {'pid': pid, 'name': 'Smart Watch Men', 'price': 9.0, 'images': ['http://x/1.jpg', 'http://x/2.jpg'],
                'description': '<p>watch</p>', 'variants': [
                    {'vid': 'V1', 'key': 'Black', 'sku': 'W1-B', 'price': 9.0},
                    {'vid': 'V2', 'key': 'Silver', 'sku': 'W1-S', 'price': 12.0}]}
    def get_variant_inventory(self, vid): return [{'country': 'CN', 'total': 40}]
import services.publication as pub
pub._api = lambda: Fake()

h = cl.get(f'/admin/products/edit/{pid}').get_data(as_text=True)
assert 'Gestion du produit' in h and 'Brouillon' in h and 'Publier' in h and 'Recharger depuis CJ' in h, h[-3000:]

r = cl.post(f'/admin/products/{pid}/recharger-cj'); assert r.status_code == 302
with app.app_context():
    p = db.session.get(Product, pid)
    vs = ProductVariant.query.filter_by(product_id=pid).order_by(ProductVariant.id).all()
    assert len(vs) == 2 and all(v.stock == 40 for v in vs) and p.stock == 80 and p.image_url == 'http://x/1.jpg', (len(vs), p.stock, p.image_url)
    assert vs[0].price and vs[1].price, 'prix de la grille'
    v1, v2 = vs[0].id, vs[1].id
h = cl.get(f'/admin/products/edit/{pid}').get_data(as_text=True)
assert 'Variantes (2 actives sur 2)' in h and 'http://x/2.jpg' in h, h[-4000:]

r = cl.post(f'/admin/products/{pid}/variantes', data={'active': [v1], f'price_{v1}': '34.90'}); assert r.status_code == 302
with app.app_context():
    p = db.session.get(Product, pid)
    assert db.session.get(ProductVariant, v2).active is False and p.price == 34.9 and p.stock == 40, (p.price, p.stock)
r = cl.post(f'/admin/products/{pid}/variantes', data={}); assert r.status_code == 302
with app.app_context(): assert db.session.get(ProductVariant, v1).active, 'au moins une variante'

# Rédaction : sans clé INES, refus expliqué ; avec clé, tâche lancée
r = cl.post(f'/admin/products/{pid}/rediger', follow_redirects=True); assert 'Rédaction non lancée' in r.get_data(as_text=True)
from services import ai_copy
ai_copy.enabled = lambda: True
import tasks.publication_tasks as tp
calls = []
tp.write_copy.delay = lambda product_id: calls.append(product_id)
r = cl.post(f'/admin/products/{pid}/rediger', follow_redirects=True); assert calls == [pid] and 'Rédaction en cours' in r.get_data(as_text=True)
ai_copy._generate = lambda system, prompt, max_tokens=3000: '{"name": "Montre connectée homme", "intro": "Une montre.", "bullets": ["Étanche"], "details_html": "<p>Détails</p>", "meta_title": "Montre connectée", "meta_description": "Montre connectée pour homme."}'
import services.translate as tr
tr.translate_options = lambda product: None
with app.app_context():
    assert pub.write_copy(pid) == {'written': pid}
    p = db.session.get(Product, pid); assert p.name == 'Montre connectée homme' and not p.is_active and p.meta_description
h = cl.get(f'/admin/products/edit/{pid}').get_data(as_text=True)
assert 'Rédaction en cours' not in h and 'Montre connectée pour homme.' in h

# Enregistrer la fiche ne casse pas l'adresse et ne duplique pas un slug existant
r = cl.post(f'/admin/products/edit/{pid}', data={'name': 'Montre FR', 'price': '34.90', 'stock': '40', 'category_id': cid,
                                                  'meta_title': 'T', 'meta_description': 'D'})
assert r.status_code == 302 and f'/products/edit/{pid}' in r.headers['Location'], r.headers.get('Location')
with app.app_context():
    p = db.session.get(Product, pid); assert p.slug == f'montre-fr-{pid}' and p.meta_title == 'T', p.slug

# Aperçu client d'un produit hors ligne
r = cl.get(f'/admin/products/{pid}/apercu'); assert r.status_code == 200 and 'Aperçu administrateur' in r.get_data(as_text=True)
anon = app.test_client(); assert anon.get(f'/admin/products/{pid}/apercu').status_code in (302, 401)
print('TOUT OK gestion produit')
