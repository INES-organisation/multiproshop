"""Fiche client d'un produit CJ : référence réservée à l'admin, description nettoyée avec ses images,
poids lisible, options disponibles ; photos CJ complètes (productImageSet) ; images gardées après rédaction"""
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
DESC = ('<p>Great shirt</p><script>alert(1)</script><style>p{color:red}</style>'
        '<img src="https://cj/size-chart.jpg" onerror="x()"><img src="javascript:alert(1)"><table><tr><td colspan="2">S</td></tr></table>')
with app.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    c = Category(name='Mode', name_fr='Mode femme', slug='mode', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    p = Product(name='T-shirt', slug='t', sku='SKU-SECRET', price=19.9, stock=50, category_id=c.id, is_active=True, cj_pid='PT',
                image_url='https://img/main.jpg', description=DESC, product_weight='1200', material='Cotton')
    db.session.add(p); db.session.flush()
    for col in ('Rouge', 'Bleu'):
        db.session.add(ProductVariant(product_id=p.id, cj_vid=col, color=col, size='M', price=19.9, stock=5, active=True))
    r = Role(name='admin'); db.session.add(r); db.session.flush()
    u = User(username='boss', email='b@x.com', role_id=r.id); u.set_password('pw123456'); db.session.add(u)
    db.session.commit(); pid = p.id

h = app.test_client().get(f'/products/{pid}').get_data(as_text=True)
assert 'SKU-SECRET' not in h.split('Caractéristiques techniques')[1] and "visible par l'admin" not in h, 'référence cachée au client'
assert 'alert(1)' not in h and 'color:red' not in h and 'onerror' not in h and 'javascript:' not in h, 'description nettoyée'
assert '<img src="https://cj/size-chart.jpg"' in h and 'colspan="2"' in h, 'images et tableaux gardés'
assert '1,2 kg' in h and 'Mode femme' in h and 'Rouge' in h and 'Bleu' in h, 'poids, catégorie, options'
admin = app.test_client(); admin.post('/auth/admin-login', data={'username': 'boss', 'password': 'pw123456'})
h = admin.get(f'/products/{pid}').get_data(as_text=True)
assert 'SKU-SECRET' in h and "visible par l'admin" in h and f'/admin/products/edit/{pid}' in h, 'référence visible par l\'admin'

from utils.product_html import weight_label, plain_intro
assert weight_label('120') == '120 g' and weight_label('120-150') == '120 g à 150 g' and weight_label('') == ''
assert plain_intro('<p>' + 'mot ' * 200 + '</p>', 50).endswith('…')

# Photos CJ : productImage + productImageSet + bigImage, sans doublon
from services.api_providers.cj_dropshipping_optimized import CJDropshippingApiOptimized
d = CJDropshippingApiOptimized._format_product(None, {'pid': 'X', 'productNameEn': 'A', 'productImage': '["https://a/1.jpg"]',
    'productImageSet': ['https://a/1.jpg', 'https://a/2.jpg'], 'bigImage': 'https://a/1.jpg', 'materialNameEn': '["","Cotton","Polyester"]', 'variants': []})
assert d['images'] == ['https://a/1.jpg', 'https://a/2.jpg'] and d['material'] == 'Cotton, Polyester', (d['images'], d['material'])

# Rédaction par Claude : les images de la description fournisseur restent sous le texte
from services import ai_copy
with app.app_context():
    p = db.session.get(Product, pid)
    ai_copy.apply(p, {'name': 'T-shirt femme', 'intro': 'Doux.', 'details_html': '<p>Coton</p>'})
    assert 'https://cj/size-chart.jpg' in p.description and 'script' not in p.description, p.description
    # Rechargement CJ : nouvelles photos ajoutées à la galerie sans perdre les anciennes
    import services.publication as pub
    p.set_images_list(['https://img/old.jpg'])
    class Api:
        def get_product_details(self, pid): return {'images': ['https://img/main.jpg', 'https://img/new.jpg'], 'variants': []}
    pub.enrich(p, Api())
    assert p.get_images_list() == ['https://img/old.jpg', 'https://img/new.jpg'], p.get_images_list()
from utils.product_html import first_paragraph
assert plain_intro(first_paragraph('<p>Une robe légère.</p><h3>Caractéristiques</h3><ul><li>Polyester</li></ul>')) == 'Une robe légère.'
print('TOUT OK fiche client')
