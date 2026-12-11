"""Fiche produit : chaque photo de variante a sa miniature (data-src), pour la synchroniser au choix de variante"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ.pop('INES_API_KEY', None)
import app as appmod
from extensions import db, cache
app = appmod.create_app('testing')
from models.category import Category
from models.product import Product
from models.product_variant import ProductVariant
with app.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    c = Category(name='Mode', slug='mode', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    p = Product(name='T-shirt', slug='t', sku='T1', price=19.9, stock=50, category_id=c.id, is_active=True, cj_pid='PT',
                image_url='http://img/main.jpg'); p.set_images_list(['http://img/g1.jpg']); db.session.add(p); db.session.flush()
    for col, img in (('Rouge', 'http://img/red.jpg'), ('Bleu', 'http://img/blue.jpg')):
        for size in ('M', 'L'):
            db.session.add(ProductVariant(product_id=p.id, cj_vid=col+size, color=col, size=size, price=19.9, stock=5, image_url=img, active=True))
    db.session.commit(); pid = p.id
html = app.test_client().get(f'/products/{pid}').get_data(as_text=True)

assert 'data-src="http://img/red.jpg"' in html and 'data-src="http://img/blue.jpg"' in html and 'data-src="http://img/g1.jpg"' in html
print('photos des variantes en miniatures OK')
