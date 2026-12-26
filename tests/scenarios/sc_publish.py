import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ.pop('INES_API_KEY', None)
import app as appmod
from extensions import db, cache
from datetime import datetime
app = appmod.create_app('testing'); appmod.app = app
from models.category import Category
from models.product import Product
from models.product_variant import ProductVariant
from models.user import User
from models.role import Role
import services.publication as pub
assert [pub.grid_price(c) for c in (1.0, 4.6, 9.99, 10, 14.95, 30, 52.3)] == [9.9, 11.9, 25.9, 25.9, 29.9, 60.9, 83.9], [pub.grid_price(c) for c in (1.0, 4.6, 9.99, 10, 14.95, 30, 52.3)]
stock = {'V1': 5, 'V2': 0}
answer = {'on': True}
class Api:
    def get_variant_inventory(self, vid):
        return [{'country': 'CN', 'total': stock.get(vid, 0)}] if answer['on'] else None
class Ship:
    def refresh_product_rate(self, product, country): return [{'name': 'CJPacket', 'price': 5.0}]
pub._api = lambda: Api(); pub._shipping = lambda: Ship()
with app.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    c = Category(name='Maison', slug='m', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    p = Product(name='Lampe', slug='l', sku='L', price=3, cost_price=4, stock=999, category_id=c.id, is_active=False, cj_pid='PL')
    q = Product(name='Vase', slug='v', sku='V', price=50, cost_price=4, stock=999, category_id=c.id, is_active=False, cj_pid='PV')
    db.session.add_all([p, q]); db.session.flush()
    db.session.add_all([ProductVariant(product_id=p.id, cj_vid='V1', sku='a', price=3, stock=999, active=True, cj_raw_data=json.dumps({'price': 5.0})),
                        ProductVariant(product_id=p.id, cj_vid='V2', sku='b', price=3, stock=999, active=True, cj_raw_data=json.dumps({'price': 20.0})),
                        ProductVariant(product_id=q.id, cj_vid='V2', sku='c', price=50, stock=999, active=True) if False else
                        ProductVariant(product_id=q.id, cj_vid='Q1', sku='c', price=50, stock=999, active=True)])
    ra = Role(name='admin'); db.session.add(ra); db.session.flush()
    a = User(username='boss', email='b@x.com', role_id=ra.id); a.set_password('pw123456'); db.session.add(a)
    db.session.commit(); pid, qid, aid = p.id, q.id, a.id
cl = app.test_client()
with cl.session_transaction() as s: s['_user_id'] = str(aid); s['_fresh'] = True
# CJ muet : refus, rien n'est publié
answer['on'] = False
r = cl.post(f'/admin/api/cj/product/{pid}/publish', json={'active': True}); assert r.status_code == 400 and 'répondu' in r.json['message'], r.json
answer['on'] = True
# Stock relu, grille appliquée par variante, prix affiché = la moins chère
r = cl.post(f'/admin/api/cj/product/{pid}/publish', json={'active': True}); assert r.json['success'], r.json
with app.app_context():
    p = Product.query.get(pid); v1, v2 = ProductVariant.query.filter_by(product_id=pid).order_by(ProductVariant.id).all()
    assert p.is_active and p.stock == 5 and v1.stock == 5 and v2.stock == 0, (p.stock, v1.stock, v2.stock)
    assert v1.price == 11.9 and v2.price == 36.9 and p.price == 11.9, (v1.price, v2.price, p.price)
    v1.price = 15.0; p.price = 15.0; db.session.commit()
# Retirer puis republier : le prix fixé à la main est gardé
cl.post(f'/admin/api/cj/product/{pid}/publish', json={'active': False})
r = cl.post(f'/admin/api/cj/product/{pid}/publish', json={'active': True}); assert r.json['success']
with app.app_context(): assert ProductVariant.query.filter_by(cj_vid='V1').first().price == 15.0
# Rupture chez CJ : refus, mais le stock relu est enregistré
r = cl.post(f'/admin/api/cj/product/{qid}/publish', json={'active': True}); assert r.status_code == 400 and 'rupture' in r.json['message'], r.json
with app.app_context(): assert Product.query.get(qid).stock == 0
# Fiche produit : publier avec un prix saisi à la main le garde
stock['Q1'] = 7
with app.app_context(): q = Product.query.get(qid); form = {'name': q.name, 'sku': q.sku, 'price': '19.90', 'stock': '0', 'category_id': str(q.category_id), 'is_active': 'on'}
r = cl.post(f'/admin/products/edit/{qid}', data=form)
with app.app_context():
    q = Product.query.get(qid); assert q.is_active and q.price == 19.9 and q.stock == 7 and q.published_at, (q.is_active, q.price, q.stock)
print('publication : stock CJ, grille, refus, prix manuel OK')

# --- Enrichissement CJ, variantes réparées, rédaction par Claude via INES (tâche de fond simulée) ---
import services.ai_copy as ai
from utils.variant_keys import split_variant_key
with app.app_context():
    r = Product(name='Mens Retro Loose-fit Casual Athletic Pants', slug='pants', sku='PANTS', price=5, cost_price=8, stock=0,
                category_id=Category.query.first().id, is_active=False, cj_pid='PANTS')
    db.session.add(r); db.session.flush()
    db.session.add(ProductVariant(product_id=r.id, cj_vid='P1', variant_key='Khaki-4XL', color='Mens Retro Loose',
                                  size='fit Casual Athletic Pants Khaki 4XL', sku='p1', stock=0, active=True))
    db.session.commit(); rid = r.id
stock['P1'] = 30; stock['P2'] = 12
def details(self, pid):
    return {'pid': pid, 'description': '<p>Product information: Color: Black, Khaki</p>', 'images': ['http://x/1.jpg', 'http://x/2.jpg'],
            'weight': '500', 'material': 'Polyester', 'raw_data': {'productKeyEn': 'Color-Size'},
            'variants': [{'vid': 'P1', 'key': 'Khaki-4XL', 'price': 8.0, 'sku': 'p1'},
                         {'vid': 'P2', 'key': 'Black-M', 'price': 8.0, 'sku': 'p2'}]}
Api.get_product_details = details
os.environ['INES_API_KEY'] = 'test-key'
ai._generate = lambda system, prompt, max_tokens=3000: json.dumps({
    'name': 'Pantalon cargo homme coupe ample', 'intro': 'Un pantalon de travail confortable.',
    'bullets': ['Coupe ample', 'Tissu légèrement extensible', 'Poches cargo'],
    'details_html': '<p>Texte</p><script>alert(1)</script><h3>Caractéristiques</h3><ul><li onclick="x">Polyester</li></ul>',
    'specs': {'Matière': 'Polyester'}, 'meta_title': 'Pantalon cargo homme', 'meta_description': 'Pantalon cargo ample.',
    'options': {'Khaki': 'Kaki', 'Black': 'Noir'}})
queued = []
pub._queue = lambda product_id: queued.append(product_id)
r = cl.post(f'/admin/api/cj/product/{rid}/publish', json={'active': True}); assert r.json['success'] and r.json['queued'], r.json
with app.app_context():
    r = Product.query.get(rid)
    assert not r.is_active and r.weight == 500 and r.image_url == 'http://x/1.jpg' and r.get_images_list() == ['http://x/2.jpg'] and 'Product information' in r.description  # photo principale hors galerie (pas de doublon)
    v1 = ProductVariant.query.filter_by(cj_vid='P1').first(); v2 = ProductVariant.query.filter_by(cj_vid='P2').first()
    assert (v1.color, v1.size) == ('Khaki', '4XL'), (v1.color, v1.size)
    assert v2 is not None and not v2.active and (v2.color, v2.size) == ('Black', 'M'), 'nouvelle variante CJ inactive'
    assert queued == [rid]
    res = pub.write_and_publish(rid)
    r = Product.query.get(rid); v1 = ProductVariant.query.filter_by(cj_vid='P1').first()
    assert res == {'published': rid} and r.is_active and r.published_at and r.name == 'Pantalon cargo homme coupe ample', (res, r.name)
    assert '<script>' not in r.description and 'onclick' not in r.description and '<h3>Caractéristiques</h3>' in r.description
    assert r.short_description.count('\n') == 2 and r.get_specifications() == {'Matière': 'Polyester'} and v1.color == 'Kaki'
    assert r.price == 18.9, r.price  # coût 8 $ = 7,36 € x 2,5 = 18,40 -> 18,90
print('publication : enrichissement CJ, variantes réparées, rédaction Claude puis mise en ligne OK')

# --- INES refuse la clé (quota) : nouvel essai planifié, puis mise en ligne au retour d'INES ---
from models.admin_notification import AdminNotification
with app.app_context():
    s = Product(name='Kids Football Shoes TF High-top Breathable', slug='shoes', sku='SH', price=5, cost_price=8, stock=5,
                category_id=Category.query.first().id, is_active=False, cj_pid='SH')
    db.session.add(s); db.session.commit(); sid = s.id
def refused(system, prompt, max_tokens=3000):
    raise ai.CopyError('INES a refusé la clé INES_API_KEY du site (Quota mensuel de la clé API atteint)', retry=True)
good = ai._generate
ai._generate = refused
planned = []
pub._queue = lambda product_id, attempt=0, countdown=None: planned.append((product_id, attempt, countdown))
with app.app_context():
    res = pub.write_and_publish(sid)
    assert res['retry'] == 1 and planned == [(sid, 1, 900)] and pub.copy_pending(sid), (res, planned)
    assert not Product.query.get(sid).is_active
    n = AdminNotification.query.filter_by(dedupe_key=f'copy-retry:{sid}').first()
    assert n and 'Nouvel essai automatique dans 15 min' in n.message, n and n.message
    # dernier essai raté : notification « Non publié », plus de nouvel essai
    res = pub.write_and_publish(sid, len(pub.RETRY_DELAYS))
    assert 'retry' not in res and len(planned) == 1 and not pub.copy_pending(sid), res
    assert AdminNotification.query.filter_by(dedupe_key=f'copy:{sid}').first()
    # même relance livrée deux fois par Redis (visibility_timeout) : la seconde ne rappelle pas Claude
    calls = []
    ai._generate = lambda *a, **k: calls.append(1) or refused(*a, **k)
    pub.write_and_publish(sid, 4); pub.write_and_publish(sid, 4)
    assert len(calls) == 1 and planned.pop() == (sid, 5, 12 * 3600), (calls, planned)
    # INES revenu : l'essai suivant rédige et publie
    ai._generate = good
    assert pub.write_and_publish(sid, 2) == {'published': sid} and Product.query.get(sid).is_active
    # publié entre-temps : un essai en retard ne réécrit pas la fiche
    p = Product.query.get(sid); p.name = 'Chaussures écrites à la main'; db.session.commit()
    assert pub.write_and_publish(sid, 3) == {'skipped': 'déjà publié'} and Product.query.get(sid).name == 'Chaussures écrites à la main'
# Erreur de contenu (réponse illisible) : pas de nouvel essai
ai._generate = lambda system, prompt, max_tokens=3000: 'pas du JSON'
with app.app_context():
    t = Product(name='Lamp', slug='lamp2', sku='LP2', price=5, cost_price=8, stock=5, category_id=Category.query.first().id,
                is_active=False, cj_pid='LP2')
    db.session.add(t); db.session.commit()
    res = pub.write_and_publish(t.id)
    assert 'retry' not in res and len(planned) == 1, res
print('publication : INES indisponible, nouveaux essais puis mise en ligne OK')

# CJ muet et produit sans variante ni stock : refus clair au lieu d'une mise en ligne en rupture
with app.app_context():
    z = Product(name='Shoes', slug='shoes0', sku='SH0', price=5, cost_price=8, stock=0, category_id=Category.query.first().id,
                is_active=False, cj_pid='SH0')
    db.session.add(z); db.session.commit(); zid = z.id
Api.get_product_details = lambda self, pid: None
r = cl.post(f'/admin/api/cj/product/{zid}/publish', json={'active': True})
assert r.status_code == 400 and 'stock inconnus' in r.json['message'], r.json
with app.app_context(): assert not Product.query.get(zid).is_active
print('publication : produit sans variante ni stock refusé OK')
