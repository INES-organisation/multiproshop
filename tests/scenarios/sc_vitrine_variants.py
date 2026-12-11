"""Boutique Sérénis : sélecteur couleur / taille comme sur multiproshop.com, miniatures des variantes,
description nettoyée et caractéristiques reprises de MPS (API partenaire)"""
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
IMG = os.environ.get('IMG_BASE', 'https://cdn.example/')
with mps.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    c = Category(name='Sommeil', slug='s', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    p = Product(name='Plaid doux', slug='plaid', sku='S1', price=35.9, cost_price=12, stock=50, category_id=c.id,
                is_active=True, published=True, cj_pid='P1', projects='serenis', image_url=IMG + 'main.png',
                description='<p>Doux</p><script>alert(1)</script><img src="https://cdn.example/chart.jpg">',
                material='Polyester', product_weight='800')
    p.set_images_list([IMG + 'g1.png']); p.set_specifications_dict({'Dimensions': '150 x 200 cm'})
    db.session.add(p); db.session.flush()
    for col, img in (('red', 'red'), ('blue', 'blue')):
        for size in ('M', 'L'):
            db.session.add(ProductVariant(product_id=p.id, cj_vid=col + size, color=col, size=size, price=35.9, stock=5,
                                          active=True, image_url=IMG + img + '.png'))
    db.session.commit(); pid = p.id

import requests
mps_client = mps.test_client()
class Resp:
    def __init__(self, r): self.status_code, self._json = r.status_code, r.get_json()
    def json(self): return self._json
requests.request = lambda method, url, headers=None, params=None, json=None, timeout=None: Resp(
    mps_client.open(url.replace('http://mps', ''), method=method, headers=headers, query_string=params, json=json))

from vitrine.app import app as vitrine
page = vitrine.test_client().get(f'/produit/{pid}').get_data(as_text=True)
if os.environ.get('DUMP'):
    open(os.environ['DUMP'], 'w').write(page)
assert 'id="vsel"' in page and page.count('class="vopt"') == 4 and 'Rouge' in page and 'Bleu' in page, 'couleurs et tailles séparées'
assert f'data-src="{IMG}red.png"' in page and f'data-src="{IMG}blue.png"' in page and f'data-src="{IMG}g1.png"' in page
assert 'alert(1)' not in page and 'https://cdn.example/chart.jpg' in page, 'description nettoyée, images gardées'
assert 'Caractéristiques' in page and '150 x 200 cm' in page and 'Polyester' in page and '800 g' in page
print('TOUT OK Sérénis variantes et fiche')
