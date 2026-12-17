"""Sérénis, P0 avant lancement (16/12/2026) : prises UE seulement, noms de catégories de la niche,
page Livraison et retours, robots/sitemap, polices hors Google, pixel Meta seulement après accord."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCRIPT = r'''
import os, sys, json
sys.path.insert(0, os.getcwd())
import vitrine.app as va
plug = [{"id": 11, "color": "White", "size": s, "price": 25.9, "stock": 5, "image_url": ""} for s in ("EU", "US", "UK", "USB")]
products = [{"id": 1, "name": "Lampe", "category_id": 2343, "price": 25.9, "price_from": 25.9, "compare_price": None,
             "is_new": False, "image_url": "https://x/i.jpg", "stock": 5}]
cat = {"products": products, "categories": [{"id": 2343, "name": "Électroménager", "count": 1}], "free_shipping": {"threshold": 39}}
def fake(method, path, **kw):
    if path.startswith("/catalogue"): return cat
    if path.startswith("/storefront"): return {}
    if path.startswith("/products/"):
        return {**products[0], "images": [], "variants": [dict(v, id=10 + i) for i, v in enumerate(plug)], "reviews": None, "description": "", "short_description": ""}
    raise va.ApiError("x")
va.api = fake
cl = va.app.test_client()
out = {u: [cl.get(u).status_code, cl.get(u).get_data(as_text=True)] for u in ("/", "/produit/1", "/livraison-retours", "/robots.txt", "/sitemap.xml")}
out["pixel"] = va.pixel_id()
print(json.dumps(out))
'''


def run(**env):
    e = {**os.environ, 'VITRINE_TESTING': '1', 'VITRINE_PROJECT': 'serenis', 'MPS_API': 'http://x', **env}
    r = subprocess.run([sys.executable, '-c', SCRIPT], cwd=ROOT, env=e, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-3000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def test_serenis_p0_pages():
    out = run()
    for url in ('/', '/produit/1', '/livraison-retours', '/robots.txt', '/sitemap.xml'):
        assert out[url][0] == 200, url
    home, product = out['/'][1], out['/produit/1'][1]
    assert 'Humidificateurs et brumes' in home and 'Électroménager' not in home
    assert 'data-value="EU"' in product and 'data-value="USB"' in product
    assert 'data-value="US"' not in product and 'data-value="UK"' not in product
    assert 'Noël' not in home
    assert 'googleapis' not in home and 'fonts.bunny.net' in home
    assert '14 jours' in out['/livraison-retours'][1] and 'L216-6' in out['/livraison-retours'][1]
    assert 'Sitemap: https://serenis.multiproshop.com/sitemap.xml' in out['/robots.txt'][1]
    assert '/produit/1</loc>' in out['/sitemap.xml'][1]
    # sans pixel : ni bannière ni script Meta
    assert 'fbevents' not in home and 'id="consent"' not in home


def test_pixel_only_after_consent_and_valid_id():
    out = run(VITRINE_META_PIXEL='123456789012345')
    home, product = out['/'][1], out['/produit/1'][1]
    assert out['pixel'] == '123456789012345'
    assert 'id="consent"' in home and 'data-consent="no"' in home and 'data-consent="yes"' in home
    assert "localStorage.getItem(KEY)" in home  # chargé seulement si « yes » est enregistré
    assert '"ViewContent"' in product
    assert run(VITRINE_META_PIXEL="1');alert(1)//")['pixel'] == ''
