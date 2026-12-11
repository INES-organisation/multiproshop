"""Fiche produit admin : boutiques et vitrines cochées → le produit apparaît sur ces sites (API partenaire),
et plus ailleurs ; vitrine en pause : masqué ; codes inconnus conservés"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ.pop('INES_API_KEY', None)
import app as appmod
from extensions import db, cache
app = appmod.create_app('testing')
from models.category import Category
from models.product import Product
from models.user import User
from models.role import Role
with app.app_context():
    db.drop_all(); db.create_all(); cache.clear()
    c = Category(name='Déco', slug='deco', level=1, is_active=True, visible=True); db.session.add(c); db.session.flush()
    p = Product(name='Lampe de sel', slug='lampe', sku='L1', price=29.9, cost_price=10, stock=20, category_id=c.id,
                is_active=True, projects='ancien'); db.session.add(p)
    r = Role(name='admin'); db.session.add(r); db.session.flush()
    u = User(username='boss', email='b@x.com', role_id=r.id); u.set_password('pw123456'); db.session.add(u)
    db.session.commit(); pid, cid = p.id, c.id
cl = app.test_client(); cl.post('/auth/admin-login', data={'username': 'boss', 'password': 'pw123456'})
pub = app.test_client()
ids = lambda code: {x['id'] for x in pub.get(f'/api/partner/catalogue?project={code}').get_json()['products']}

h = cl.get(f'/admin/products/edit/{pid}').get_data(as_text=True)
assert 'Boutiques et vitrines' in h and 'value="serenis"' in h and 'value="tonyalpha"' in h and 'value="digita"' in h, h[-3000:]
assert 'name="projects" value="ancien"' in h, 'code inconnu gardé'
assert pid not in ids('serenis')

form = {'name': 'Lampe de sel', 'price': '29.90', 'stock': '20', 'compare_price': '', 'weight': '', 'category_id': cid,  # champs vides : comme le navigateur
        'projects': ['serenis', 'digita', 'ancien'], 'is_active': 'on'}
r = cl.post(f'/admin/products/edit/{pid}', data=form, follow_redirects=True); t = r.get_data(as_text=True)
assert 'En ligne sur : multiproshop.com, ' in t and 'Sérénis' in t and 'DIGITA' in t, t[-2000:]
with app.app_context(): assert db.session.get(Product, pid).projects == 'ancien,digita,serenis'
assert pid in ids('serenis') and pid in ids('digita') and pid not in ids('tonyalpha'), 'publié sur les sites cochés seulement'
assert pub.get(f'/api/partner/products/{pid}?project=serenis').status_code == 200
assert pub.get(f'/api/partner/products/{pid}?project=tonyalpha').status_code == 404
h = cl.get(f'/admin/products/edit/{pid}').get_data(as_text=True)
assert 'Visible sur' in h and 'https://serenis.multiproshop.com' in h

# Vitrine en pause : produit masqué, signalé dans la fiche
with app.app_context():
    from models.storefront import Storefront
    Storefront.query.filter_by(slug='digita').first().status = 'pause'; db.session.commit()
assert pid not in ids('digita')
assert 'vitrine en pause' in cl.get(f'/admin/products/edit/{pid}').get_data(as_text=True)

# Décocher : retiré du site
form['projects'] = ['digita']
cl.post(f'/admin/products/edit/{pid}', data=form)
assert pid not in ids('serenis')
with app.app_context(): assert db.session.get(Product, pid).projects == 'digita'

# Hors ligne : sur aucun site
form.pop('is_active'); form['projects'] = ['serenis']
t = cl.post(f'/admin/products/edit/{pid}', data=form, follow_redirects=True).get_data(as_text=True)
assert 'visible sur aucun site' in t and pid not in ids('serenis')
# Publication depuis le bouton Publier : le produit coché pour Sérénis y apparaît
with app.app_context():
    q = db.session.get(Product, pid); q.published = False; db.session.commit()
r = cl.post(f'/admin/products/toggle-status/{pid}', headers={'Referer': f'http://localhost/admin/products/edit/{pid}'})
with app.app_context(): q = db.session.get(Product, pid); assert q.is_active and q.published, (q.is_active, q.published)
assert pid in ids('serenis')
print('TOUT OK vitrines depuis la fiche produit')
