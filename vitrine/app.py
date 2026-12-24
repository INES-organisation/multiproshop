"""Boutique d'une niche (Sérénis, Horane…) : petite boutique qui affiche les produits MPS d'un projet.

Tout passe par l'API partenaire de MPS (/api/partner) : catalogue du projet, port, commande et
paiement. MPS reste le vendeur (prix, encaissement, commande CJ, e-mails), la vitrine ne garde
que le panier en session. Une autre niche = le même code, son thème dans vitrine/themes.py
(couleurs, logo, textes) et d'autres variables :

  VITRINE_PROJECT  projet MPS (champ « Vitrines » des fiches), ex. serenis ; choisit aussi le thème
  VITRINE_THEME    thème à utiliser si ce n'est pas celui du projet (facultatif)
  VITRINE_TOKEN    jeton PARTNER_TOKEN_<PROJET> de MPS
  VITRINE_NAME, VITRINE_TAGLINE, VITRINE_URL (https://<projet>.multiproshop.com), VITRINE_COLOR
  VITRINE_HERO     id MPS du produit mis en avant en haut de l'accueil (le premier produit sinon)
  VITRINE_RITUALS  lots présentés à l'accueil, en JSON : [{"name", "text", "ids": [id, …]}, …]
  VITRINE_DELIVERY délai de livraison annoncé, en jours, ex. 12-20
  MPS_API          http://multiproshop-web:8000/api/partner sur le réseau Docker
Les réglages saisis dans l'admin MPS › Boutiques et vitrines (/api/partner/storefront/<projet>) passent
avant les VITRINE_* ci-dessus, qui restent la valeur de secours.
  SECRET_KEY       clé de session
Lancement : gunicorn vitrine.app:app (voir deploy/docker-compose.yml).
"""
import json
import os
import re
import time
from datetime import date, timedelta

import requests
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

from vitrine.themes import theme_for

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or (os.urandom(32) if os.environ.get('VITRINE_TESTING') else None)
if not app.secret_key:
    raise RuntimeError('SECRET_KEY manquante pour la vitrine')
app.config.update(SESSION_COOKIE_SECURE=not app.debug and not os.environ.get('VITRINE_TESTING'),
                  SESSION_COOKIE_SAMESITE='Lax')
API = os.environ.get('MPS_API', 'http://multiproshop-web:8000/api/partner').rstrip('/')
PROJECT = os.environ.get('VITRINE_PROJECT', 'serenis')
THEME = theme_for(os.environ.get('VITRINE_THEME') or PROJECT)
SITE = {
    'name': os.environ.get('VITRINE_NAME', THEME['name']),
    'tagline': os.environ.get('VITRINE_TAGLINE', THEME['tagline']),
    'url': os.environ.get('VITRINE_URL', f'https://{PROJECT}.multiproshop.com').rstrip('/'),
    'color': os.environ.get('VITRINE_COLOR', THEME['color']),
    'hero': os.environ.get('VITRINE_HERO', THEME['hero']),
    'delivery': os.environ.get('VITRINE_DELIVERY', THEME['delivery']),
    # Pixel Meta : chargé seulement après accord du visiteur (bannière de base.html), jamais sans id
    'meta_pixel': os.environ.get('VITRINE_META_PIXEL', ''),
}
# Lots de l'accueil (rituels, coffrets…) : produits existants, vendus ensemble au prix de chacun (MPS recalcule tout)
DEFAULT_RITUALS = THEME['lots']
try:
    RITUALS = json.loads(os.environ['VITRINE_RITUALS']) if os.environ.get('VITRINE_RITUALS') else DEFAULT_RITUALS
except ValueError:
    RITUALS = DEFAULT_RITUALS
MONTHS = ('janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.')
COUNTRIES = {'FR': 'France', 'BE': 'Belgique', 'LU': 'Luxembourg', 'CH': 'Suisse', 'RE': 'La Réunion'}
CUSTOMER = ('first_name', 'last_name', 'email', 'phone', 'address', 'city', 'postal_code')


class ApiError(Exception):
    pass


def api(method, path, **kwargs):
    headers = {'Authorization': 'Bearer ' + os.environ.get('VITRINE_TOKEN', '')}
    try:
        r = requests.request(method, API + path, headers=headers, timeout=20, **kwargs)
        data = r.json()
    except (requests.RequestException, ValueError):
        raise ApiError('La boutique est momentanément indisponible, réessayez dans un instant.')
    if r.status_code >= 400:
        raise ApiError(data.get('error') or 'Erreur de la boutique')
    return data


_shop = {'at': 0, 'data': None}


def shop():
    """Catalogue complet de la vitrine (60 produits au plus), relu toutes les 5 minutes : accueil, lots,
    suggestions et seuil de livraison offerte."""
    if _shop['data'] is None or time.time() - _shop['at'] > 300:
        _shop['data'] = api('GET', '/catalogue', params={'project': PROJECT, 'per_page': 60})
        _shop['at'] = time.time()
    return _shop['data']


_settings = {'at': 0}


@app.before_request
def load_settings():
    """Réglages saisis dans l'admin MPS › Boutiques et vitrines (nom, slogan, couleur, produit mis en
    avant, lots, délai), relus toutes les 5 minutes. Les VITRINE_* servent si MPS ne répond pas."""
    global RITUALS
    if time.time() - _settings['at'] < 300:
        return
    _settings['at'] = time.time()
    try:
        data = api('GET', f'/storefront/{PROJECT}')
    except ApiError:
        return
    for key, field in (('name', 'name'), ('tagline', 'tagline'), ('color', 'color'), ('url', 'url'),
                       ('hero', 'hero_product_id'), ('delivery', 'delivery_days'), ('meta_pixel', 'meta_pixel_id')):
        if data.get(field):
            SITE[key] = str(data[field]).rstrip('/') if key == 'url' else str(data[field])
    if data.get('lots'):
        RITUALS = data['lots']


def free_shipping():
    try:
        return (shop().get('free_shipping') or {}).get('threshold')
    except ApiError:
        return None


def rituals(products):
    """Lots dont au moins deux produits sont en ligne, avec leurs produits et leur prix total"""
    by_id = {p['id']: p for p in products}
    result = []
    for index, r in enumerate(RITUALS):
        items = [by_id[i] for i in r.get('ids', []) if i in by_id]
        if len(items) >= 2:
            result.append({**r, 'index': index, 'products': items, 'total': round(sum(p['price_from'] for p in items), 2)})
    return result


def delivery_window(today=None, days=None):
    """« entre le 21 nov. et le 29 nov. » d'après le délai du produit (days) ou VITRINE_DELIVERY"""
    try:
        low, high = (int(x) for x in (days or SITE['delivery']).split('-'))
    except ValueError:
        return None
    today = today or date.today()
    fmt = lambda d: f'{d.day} {MONTHS[d.month - 1]}'
    return f'entre le {fmt(today + timedelta(days=low))} et le {fmt(today + timedelta(days=high))}'


@app.template_filter('fill')
def fill(text):
    """Texte ou SVG du thème : {name} = nom de la boutique, {color} = accent, {night} = couleur sombre"""
    return (text or '').replace('{name}', SITE['name']).replace('{color}', SITE['color']).replace(
        '{night}', THEME['palette']['night'])


@app.template_filter('eur')
def eur(value):
    return ('%.2f' % (value or 0)).replace('.', ',') + ' €'


def pixel_id():
    """Id du pixel Meta s'il est valide (des chiffres seulement : il est inséré dans un script)"""
    return SITE['meta_pixel'] if re.fullmatch(r'\d{6,20}', SITE['meta_pixel'] or '') else ''


def category_name(category_id, name):
    return THEME['category_names'].get(category_id) or name


# Prises électriques : la boutique livre la France et l'Europe ; une prise US, UK ou AU y est inutilisable.
PLUG_EU = re.compile(r'^(eu|eu plug|europe|fr)$', re.I)
PLUG_OTHER = re.compile(r'^(us|uk|au|jp|cn|us plug|uk plug|au plug)$', re.I)


def eu_plugs_only(product):
    """Retire les variantes à prise non européenne quand une variante à prise UE existe"""
    variants = product.get('variants') or []
    fields = lambda v: [v.get('color') or '', v.get('size') or '']
    if not any(PLUG_EU.match(x.strip()) for v in variants for x in fields(v)):
        return product
    kept = [v for v in variants if not any(PLUG_OTHER.match(x.strip()) for x in fields(v))]
    return {**product, 'variants': kept}


@app.context_processor
def globals_():
    return {'meta_pixel': pixel_id(), 'site': SITE, 'theme': THEME, 'cart_count': sum(line['quantity'] for line in session.get('cart', [])),
            'free_shipping': free_shipping(), 'assistant': os.environ.get('VITRINE_ASSISTANT', '1') != '0'}


@app.errorhandler(404)
def not_found(_e):
    return render_template('error.html', message="Cette page n'existe pas ou plus."), 404


@app.errorhandler(ApiError)
def api_error(e):
    return render_template('error.html', message=str(e)), 503


@app.route('/')
def index():
    everything = shop()
    filtered = any(request.args.get(k) for k in ('category', 'q', 'sort', 'prix'))
    data = everything
    if any(request.args.get(k) for k in ('category', 'q', 'sort')):
        params = {'project': PROJECT, 'per_page': 60}
        params.update({k: request.args[k] for k in ('category', 'q', 'sort') if request.args.get(k)})
        data = api('GET', '/catalogue', params=params)
    products = data.get('products', [])
    try:
        max_price = float(request.args['prix']) if request.args.get('prix') else None
    except ValueError:
        max_price = None
    if max_price:
        products = [p for p in products if p['price_from'] <= max_price]
    all_products = everything.get('products', [])
    categories = [{**c, 'name': category_name(c.get('id'), c.get('name'))} for c in everything.get('categories', [])]
    hero = next((p for p in all_products if str(p['id']) == SITE['hero']), all_products[0] if all_products else None)
    # une photo par collection pour les portes d'entrée
    covers = {}
    for p in all_products:
        covers.setdefault(p.get('category_id'), p.get('image_url'))
    return render_template('index.html', data=data, products=products, args=request.args, hero=hero,
                           rituals=rituals(all_products), covers=covers, filtered=filtered,
                           categories=categories, delivery=delivery_window())


@app.route('/produit/<int:product_id>')
def product(product_id):
    try:
        p = eu_plugs_only(api('GET', f'/products/{product_id}', params={'project': PROJECT}))
    except ApiError:
        abort(404)
    all_products = shop().get('products', [])
    ritual = next((r for r in rituals(all_products) if p['id'] in [x['id'] for x in r['products']]), None)
    related = [x for x in all_products if x['id'] != p['id'] and x.get('category_id') == p.get('category_id')]
    related += [x for x in all_products if x['id'] != p['id'] and x not in related]
    from utils.variant_ui import from_api
    vui = from_api(p)
    # Photos du produit puis celles des variantes absentes : chaque variante a sa miniature
    base = list(dict.fromkeys(x for x in [p.get('image_url')] + list(p.get('images') or []) if x))[:12]
    images = base + [x for x in dict.fromkeys(v['image'] for v in (vui or {}).get('variants', [])) if x and x not in base]
    return render_template('product.html', p=p, ritual=ritual, related=related[:4], delivery=delivery_window(days=p.get('delivery_days')),
                           vui=vui, images=images[:24])


@app.route(f"/{THEME['lot_slug']}/<int:index>")
def ritual(index):
    """Un lot : chaque produit avec son choix de modèle, ajoutés ensemble au panier"""
    found = next((r for r in rituals(shop().get('products', [])) if r['index'] == index), None)
    if not found:
        abort(404)
    details = []
    for p in found['products']:
        try:
            details.append(eu_plugs_only(api('GET', f"/products/{p['id']}", params={'project': PROJECT})))
        except ApiError:
            continue
    return render_template('ritual.html', ritual=found, details=details, delivery=delivery_window())


if THEME['lot_slug'] != 'rituel':  # anciens liens /rituel/<n>
    app.add_url_rule('/rituel/<int:index>', 'ritual_legacy', ritual)


def _cart_lines():
    """Panier en session, avec les prix et noms relus chez MPS (jamais ceux du navigateur)."""
    lines = []
    for line in session.get('cart', []):
        try:
            p = api('GET', f"/products/{line['product_id']}", params={'project': PROJECT})
        except ApiError:
            continue
        variant = next((v for v in p.get('variants', []) if v['id'] == line.get('variant_id')), None)
        price = (variant or {}).get('price') or p['price']
        options = ' / '.join(x for x in ((variant or {}).get('color'), (variant or {}).get('size')) if x)
        lines.append({**line, 'name': p['name'], 'image_url': (variant or {}).get('image_url') or p['image_url'],
                      'options': options, 'price': price, 'total': round(price * line['quantity'], 2)})
    return lines


@app.route('/panier')
def cart():
    lines = _cart_lines()
    in_cart = {line['product_id'] for line in lines}
    suggestions = [p for p in shop().get('products', []) if p['id'] not in in_cart and p['price_from'] < 20][:3]
    return render_template('cart.html', lines=lines, subtotal=round(sum(x['total'] for x in lines), 2),
                           suggestions=suggestions)


def _add(cart, pid, vid, qty):
    for line in cart:
        if line['product_id'] == pid and line.get('variant_id') == vid:
            line['quantity'] = min(20, line['quantity'] + qty)
            return
    cart.append({'product_id': pid, 'variant_id': vid, 'quantity': qty})


@app.route('/panier/ajouter', methods=['POST'])
def cart_add():
    try:
        pid = int(request.form['product_id'])
        vid = int(request.form['variant_id']) if request.form.get('variant_id') else None
        qty = max(1, min(20, int(request.form.get('quantity', 1))))
    except (KeyError, ValueError):
        abort(400)
    cart = session.get('cart', [])
    _add(cart, pid, vid, qty)
    session['cart'] = cart[:30]
    flash('Ajouté au panier')
    return redirect(url_for('cart'))


@app.route('/panier/ajouter-rituel', methods=['POST'])
def cart_add_many():
    """Un lot : product_id et variant_id répétés, une ligne par produit"""
    pids, vids = request.form.getlist('product_id'), request.form.getlist('variant_id')
    if not pids or len(pids) != len(vids) or len(pids) > 10:
        abort(400)
    cart = session.get('cart', [])
    try:
        for pid, vid in zip(pids, vids):
            _add(cart, int(pid), int(vid) if vid else None, 1)
    except ValueError:
        abort(400)
    session['cart'] = cart[:30]
    flash(THEME['lot_added'])
    return redirect(url_for('cart'))


@app.route('/panier/quantite/<int:index>', methods=['POST'])
def cart_quantity(index):
    cart = session.get('cart', [])
    try:
        qty = int(request.form.get('quantity', 1))
    except ValueError:
        abort(400)
    if 0 <= index < len(cart):
        if qty <= 0:
            cart.pop(index)
        else:
            cart[index]['quantity'] = min(20, qty)
    session['cart'] = cart
    return redirect(url_for('cart'))


@app.route('/panier/retirer/<int:index>', methods=['POST'])
def cart_remove(index):
    cart = session.get('cart', [])
    if 0 <= index < len(cart):
        cart.pop(index)
    session['cart'] = cart
    return redirect(url_for('cart'))


def _items():
    return [{k: line.get(k) for k in ('product_id', 'variant_id', 'quantity')} for line in session.get('cart', [])]


@app.route('/commande', methods=['GET', 'POST'])
def checkout():
    if not session.get('cart'):
        return redirect(url_for('cart'))
    form = {k: (request.values.get(k) or '').strip() for k in CUSTOMER + ('country', 'shipping_method', 'notes')}
    form['country'] = form['country'] if form['country'] in COUNTRIES else 'FR'
    if 'coupon_code' in request.form:
        session['coupon'] = request.form['coupon_code'].strip().upper()[:40]
    coupon = session.get('coupon') or ''
    shipping = api('POST', '/shipping', json={'items': _items(), 'country': form['country'], 'coupon_code': coupon,
                                              'email': form['email']})
    coupon_error = (shipping.get('coupon') or {}).get('error') if coupon else None
    if coupon_error:  # code gardé (il peut redevenir valable avec un panier plus grand), mais pas appliqué
        shipping = api('POST', '/shipping', json={'items': _items(), 'country': form['country']})
    if request.method == 'POST' and request.form.get('step') == 'pay':
        missing = [k for k in CUSTOMER if not form[k]]
        if missing or not form['shipping_method']:
            flash('Merci de remplir tous les champs et de choisir une livraison.')
        else:
            try:
                order = api('POST', '/orders', json={
                    'items': _items(), 'country': form['country'], 'shipping_method': form['shipping_method'],
                    'customer': {k: form[k] for k in CUSTOMER}, 'notes': form['notes'], 'coupon_code': '' if coupon_error else coupon,
                    'success_url': SITE['url'] + '/merci?session_id={CHECKOUT_SESSION_ID}',
                    'cancel_url': SITE['url'] + '/panier'})
            except ApiError as e:
                flash(str(e))
            else:
                return redirect(order['checkout_url'], code=303)
    return render_template('checkout.html', form=form, shipping=shipping, countries=COUNTRIES, coupon=coupon, coupon_error=coupon_error,
                           lines=_cart_lines(), delivery=delivery_window())


@app.route('/merci')
def thanks():
    session_id = request.args.get('session_id', '')
    try:
        order = api('POST', '/orders/confirm', json={'session_id': session_id}) if session_id else None
    except ApiError as e:
        return render_template('error.html', message=str(e)), 502
    if order and order.get('payment_status') == 'paid':
        session.pop('cart', None)
        session.pop('coupon', None)
    return render_template('thanks.html', order=order)


@app.route('/newsletter', methods=['POST'])
def newsletter():
    if request.form.get('website'):  # champ caché anti-robot
        return redirect(url_for('index'))
    try:
        r = api('POST', '/newsletter', json={'email': request.form.get('email'), 'consent': bool(request.form.get('consent')),
                                             'site_name': SITE['name'], 'site_url': SITE['url']})
    except ApiError as e:
        flash(str(e))
    else:
        session['coupon'] = r['code']
        flash(f"Bienvenue ! Votre code -{r['discount']} % ({r['code']}) vient de vous être envoyé par e-mail. "
              "Il est déjà enregistré pour votre première commande.")
    return redirect(url_for('index') + '#newsletter')


@app.route('/livraison-retours')
def shipping_returns():
    return render_template('shipping.html', delivery=delivery_window())


@app.route('/robots.txt')
def robots():
    body = f"User-agent: *\nDisallow: /panier\nDisallow: /commande\nDisallow: /merci\nSitemap: {SITE['url']}/sitemap.xml\n"
    return app.response_class(body, mimetype='text/plain')


@app.route('/sitemap.xml')
def sitemap():
    try:
        products = shop().get('products', [])
        lots = rituals(products)
    except ApiError:
        products, lots = [], []
    urls = [SITE['url'] + '/', SITE['url'] + '/livraison-retours']
    urls += [f"{SITE['url']}/produit/{p['id']}" for p in products]
    urls += [f"{SITE['url']}/{THEME['lot_slug']}/{r['index']}" for r in lots]
    body = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    body += ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n'
    return app.response_class(body, mimetype='application/xml')


# Assistant client : la bulle de chat de MPS (static/js/assistant.js), réponses par l'API partenaire,
# limitées aux produits de la boutique. Le navigateur ne parle qu'à la boutique (même origine).
ASSISTANT_JS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static', 'js', 'assistant.js')


@app.route('/assistant.js')
def assistant_js():
    from flask import send_file
    return send_file(ASSISTANT_JS, mimetype='application/javascript', max_age=3600)


@app.route('/assistant/message', methods=['POST'])
def assistant_message():
    data = request.get_json(silent=True) or {}
    body = {k: data.get(k) for k in ('message', 'conversation', 'product_id', 'page')}
    body['client_ip'] = (request.headers.get('X-Forwarded-For') or request.remote_addr or '').split(',')[0].strip()
    try:
        r = requests.post(API + '/assistant', json=body, timeout=55,
                          headers={'Authorization': 'Bearer ' + os.environ.get('VITRINE_TOKEN', '')})
        return r.json(), r.status_code
    except (requests.RequestException, ValueError):
        return {'error': 'Connexion perdue : réessayez dans un instant.'}, 503


@app.route('/assistant/history')
def assistant_history():
    try:
        return api('GET', '/assistant/history', params={'conversation': request.args.get('conversation', '')})
    except ApiError:
        return {'messages': []}


@app.route('/health')
def health():
    return {'ok': True}
