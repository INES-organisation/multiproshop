"""Guide des tailles : bague connectée en tailles US 7 à 12 -> tailles françaises dans le sélecteur et tableau
de conversion, sur multiproshop.com, dans l'API partenaire (ALIAS) et sur la boutique Sérénis ; un ring light
n'a pas de guide ; pointures EU avec correspondances"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ.pop('INES_API_KEY', None)
TOKEN = 's' * 32
os.environ.update(PARTNER_TOKEN_SERENIS=TOKEN, VITRINE_TOKEN=TOKEN, VITRINE_TESTING='1', MPS_API='http://mps/api/partner')
import app as appmod
from extensions import db, cache
mps = appmod.create_app('testing'); appmod.app = mps
from models.category import Category
from models.product import Product
from models.product_variant import ProductVariant
from utils.size_guide import guide

with mps.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    c = Category(name='Montres connectées', slug='mc', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    ring = Product(name='Bague connectée santé', slug='bague', sku='B1', price=59.9, cost_price=20, stock=50, category_id=c.id,
                   is_active=True, published=True, cj_pid='B1', projects='serenis', image_url='https://cdn.example/r.png')
    tee = Product(name='T-shirt oversize', slug='tee', sku='T1', price=19.9, cost_price=6, stock=50, category_id=c.id,
                  is_active=True, published=True, cj_pid='T1', projects='serenis', image_url='https://cdn.example/t.png',
                  size_chart_url='https://cdn.example/chart-tee.jpg')
    light = Product(name='Ring light 10 pouces', slug='rl', sku='L1', price=19.9, cost_price=6, stock=50, category_id=c.id,
                    is_active=True, published=True, cj_pid='L1', image_url='https://cdn.example/l.png')
    lamp = Product(name='Lampe chargeur sans fil', slug='lampe', sku='P1', price=39.9, cost_price=12, stock=0, category_id=c.id,
                   is_active=True, published=True, cj_pid='P1', projects='serenis', image_url='https://cdn.example/p.png')
    db.session.add_all([ring, light, tee, lamp]); db.session.flush()
    for plug, price, stock in (('EU', 39.9, 5), ('UK', 44.9, 5), ('USB', 39.9, 5), ('AU', 9.9, 0)):
        db.session.add(ProductVariant(product_id=lamp.id, cj_vid='P' + plug, size=plug, price=price, stock=stock, active=True))
    for size in ('S', 'M', 'L'):
        db.session.add(ProductVariant(product_id=tee.id, cj_vid='T' + size, size=size, price=19.9, stock=5, active=True))
    for size in ('12', '7', '8', '9', '10', '11', 'Size10', 'Size7'):
        for col in ('Black', 'Silver'):
            db.session.add(ProductVariant(product_id=ring.id, cj_vid=col + size, color=col, size=size, price=59.9, stock=5, active=True))
    for size in ('10', '12'):
        db.session.add(ProductVariant(product_id=light.id, cj_vid='L' + size, size=size, price=19.9, stock=5, active=True))
    db.session.commit(); rid, lid, tid, pid = ring.id, light.id, tee.id, lamp.id

cl = mps.test_client()
page = cl.get(f'/products/{rid}').get_data(as_text=True)
assert '54 (US 7)' in page and '67 (US 12)' in page and 'Taille (FR)' in page, 'tailles françaises dans le sélecteur'
assert page.index('54 (US 7)') < page.index('57 (US 8)') < page.index('67 (US 12)'), 'ordre croissant'
assert 'Guide des tailles de bague' in page and 'Tour de doigt (mm)' in page and '17,3' in page and 'guide-des-tailles' in page
assert page.count('data-label="62 (US 10)"') == 1 and 'Size10' not in page, 'doublon Size10 fusionné'
page = cl.get(f'/products/{lid}').get_data(as_text=True)
assert 'Guide des tailles' not in page and 'US 10' not in page, 'un ring light n est pas une bague'
page = cl.get(f'/products/{tid}').get_data(as_text=True)
assert page.count('src="https://cdn.example/chart-tee.jpg"') == 2 and 'Guide des tailles : quelle taille choisir' in page
page = cl.get(f'/products/{pid}').get_data(as_text=True)
assert 'Type de prise' in page and 'quelle prise choisir' in page and 'à partir de' in page and '>39.90€' in page and '>9.90€' not in page
print('multiproshop.com OK')

data = cl.get(f'/api/partner/products/{rid}?project=serenis', headers={'Authorization': f'Bearer {TOKEN}'}).get_json()
assert cl.get(f'/api/partner/products/{tid}?project=serenis', headers={'Authorization': f'Bearer {TOKEN}'}).get_json()['size_chart'] == 'https://cdn.example/chart-tee.jpg'
assert {v['size'] for v in data['variants']} == {'7', '8', '9', '10', '11', '12'}
assert data['size_labels']['7'] == '54 (US 7)' and data['size_guide']['columns'][0] == 'Taille FR', data.get('size_guide')
print('API partenaire OK')

import requests
class Resp:
    def __init__(self, r): self.status_code, self._json = r.status_code, r.get_json()
    def json(self): return self._json
requests.request = lambda method, url, headers=None, params=None, json=None, timeout=None: Resp(
    cl.open(url.replace('http://mps', ''), method=method, headers=headers, query_string=params, json=json))
from vitrine.app import app as vitrine
page = vitrine.test_client().get(f'/produit/{rid}').get_data(as_text=True)
assert '54 (US 7)' in page and 'Guide des tailles de bague' in page and 'Tour de doigt (mm)' in page
assert page.count('data-label="62 (US 10)"') == 1 and 'Size10' not in page
page = vitrine.test_client().get(f'/produit/{tid}').get_data(as_text=True)
assert page.count('https://cdn.example/chart-tee.jpg') == 1 and 'Guide des tailles : quelle taille' in page
page = vitrine.test_client().get(f'/produit/{pid}').get_data(as_text=True)
assert 'À partir de' in page and 'EU – France, Europe' in page, 'variante plus chère : à partir de'
assert '<span id="price">39,90 €' in page and '>9,90 €' not in page, 'variante épuisée à 9,90 ignorée'
assert 'À partir de' not in vitrine.test_client().get(f'/produit/{tid}').get_data(as_text=True)
print('Sérénis OK')

g = guide('Baskets de running', 'Chaussures', ['39', '40', '41'])
assert g['rows'][1] == ['40', '7', '9', '6,5', '25,5'] and g['labels'] == {}
g = guide('Sneakers homme', '', ['7', '8', '9.5'])
assert g['labels']['9.5'] == '43 (US 9,5)'
assert guide('T-shirt oversize', 'Vêtements', ['S', 'M']) is None
assert guide('Porte-clés ring', '', ['7', '8']) is None and guide('Boucles d oreilles ring', '', ['7', '8']) is None
g = guide('Chaussures de football enfant', '', [str(x) for x in range(28, 40)])
assert g['rows'][0] == ['28', '—', '—', '—', '17'] and g['rows'][-1][0] == '39'
g = guide('Gants de manutention', '', ['7', '8', '9', '10'])
assert g['labels']['8'] == '8 (M)' and g['rows'][0] == ['7', 'S', '17,8']
assert guide('Perruque lace front', '', ['10', '26'])['labels']['26'] == '66 cm (26")'
g = guide('Pantalon cargo homme', '', ['29', '30', '44'])
assert g['labels']['30'] == '40 (W30)' and g['rows'][0] == ['39', 'W29', '74']
assert guide('Pantalon cargo de travail', 'Chaussures et vêtements de travail', ['29', '30'])['kind'] == 'pantalon'
assert guide('Chaussures de sécurité S3', 'Chaussures et vêtements de travail', ['39', '40'])['kind'] == 'chaussure'
assert guide('Pantalon de yoga', '', ['S', 'M']) is None
g = guide('Mini ventilateur', '', ['US', 'EU', 'USB', 'UK', 'AU'])
assert g['kind'] == 'prise' and g['dim_label'] == 'Type de prise' and g['order'][0] == 'EU'
assert g['labels']['USB'] == 'USB – câble USB, sans prise' and g['labels']['EU'] == 'EU – France, Europe'
assert guide('Chargeur', '', ['EU Plug', 'US plug'])['labels']['US plug'].startswith('US – ')
assert guide('Chargeur', '', ['EU', 'S']) is None
with mps.app_context():
    lamp = db.session.get(Product, pid)
    assert lamp.price_range == (39.9, 44.9), 'produit sans stock : variante AU épuisée ignorée'
    lamp.stock = 50; db.session.commit()  # stock du produit : la variante AU s'achète (règle du panier), donc « dès 9,90 »
    assert lamp.price_range == (9.9, 44.9) and lamp.has_price_range
print('TOUT OK guide des tailles')
