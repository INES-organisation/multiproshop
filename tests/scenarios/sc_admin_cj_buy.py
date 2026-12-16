"""Panier admin au prix CJ : coût sans marge, commande envoyée à CJ, payée par l'admin sur CJ, hors chiffre d'affaires"""
import os, sys, json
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
from models.order import Order
from services import providers
from services.shipping_service import ShippingService
from services.cj_order_service import CjOrderService

with app.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    c = Category(name='Lampes', slug='l', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    p = Product(name='Lampe chargeur', slug='lampe', sku='L1', price=39.9, cost_price=12.0, stock=50, category_id=c.id,
                is_active=True, published=True, cj_pid='PID1')
    db.session.add(p); db.session.flush()
    v = ProductVariant(product_id=p.id, cj_vid='VID1', size='EU', price=39.9, stock=5, active=True,
                       cj_raw_data=json.dumps({'price': 10.0}))
    db.session.add(v)
    r = Role(name='admin'); db.session.add(r); db.session.flush()
    u = User(username='boss', email='b@x.com', role_id=r.id); u.set_password('pw123456'); db.session.add(u)
    db.session.commit(); pid, vid = p.id, v.id

ShippingService._cart_freight = lambda self, items, country: [
    {'code': 'CJPacket', 'name': 'CJPacket', 'price': 4.6, 'price_usd': 5.0, 'delivery_time': '10-20', 'from': 'CN', 'source': 'cj'}]
sent = []
providers.PLACERS['cj'] = lambda order: sent.append(order.id) or {'success': True, 'cj_order_id': 'CJ123'}

cl = app.test_client()
assert cl.get('/admin/cj/orders/achat').status_code == 302, 'réservé à l admin'
cl.post('/auth/admin-login', data={'username': 'boss', 'password': 'pw123456'})
r = cl.post('/admin/cj/orders/achat/ajouter', data={'ref': f'https://multiproshop.com/products/{pid}'})
assert r.headers['Location'].endswith(f'choisir={pid}'), 'variante à choisir'
assert 'EU' in cl.get(f'/admin/cj/orders/achat?choisir={pid}').get_data(as_text=True)
cl.post('/admin/cj/orders/achat/ajouter', data={'ref': str(pid), 'variant_id': str(vid), 'quantity': '2'})
h = cl.get('/admin/cj/orders/achat').get_data(as_text=True)
assert '9.20 €' in h and '10.00 $' in h and '18.40 €' in h and 'CJPacket' in h and '23.00 €' in h, 'coût CJ 10 $ = 9,20 €, x2, + port'
assert '39.9' not in h, 'jamais le prix de vente'
r = cl.post('/admin/cj/orders/achat/commander', data={'shipping_first_name': 'A', 'shipping_last_name': 'B', 'shipping_address': '1 rue',
            'shipping_city': 'Saint-Denis', 'shipping_postal_code': '97400', 'shipping_country': 'RE', 'shipping_method': 'CJPacket'})
assert r.status_code == 302 and sent, r.status_code
with app.app_context():
    o = Order.query.get(sent[0])
    assert o.payment_status == 'admin_cj' and o.total_price == 23.0 and o.order_items[0].price == 9.2 and o.shipping_method == 'CJPacket'
    assert Order.query.filter_by(payment_status='paid').count() == 0, 'hors chiffre d affaires'
    # la vraie création CJ accepte une commande admin (non payée par Stripe)
    calls = []
    class Api:
        def _make_request(self, method, path, data=None):
            calls.append(path); return {'code': 200, 'data': {'orderId': 'CJ9'}}
    o.cj_order_id = None; db.session.commit()
    svc = CjOrderService.__new__(CjOrderService); svc.cj_api = Api()
    CjOrderService._from_country = staticmethod(lambda order: 'CN')
    assert svc.create_cj_order(o.id)['success'] and calls[0] == '/shopping/order/createOrder'
    number = o.order_number
assert number in cl.get('/admin/cj/orders/').get_data(as_text=True), 'visible dans Commandes CJ'
assert cl.get('/admin/cj/orders/achat').get_data(as_text=True).count('Saint-Denis') >= 1, 'adresse reprise de la dernière commande'
print('TOUT OK panier admin au prix CJ')
