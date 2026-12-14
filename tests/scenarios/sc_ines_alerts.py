"""Commande payée (tous les sites) et alerte « danger » : envoyées à INES (Telegram + notifications INES) ;
une notification ordinaire reste dans l'admin MPS ; INES en panne ne casse rien."""
import os, sys, threading
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
import app as appmod
from extensions import db
mps = appmod.create_app('testing'); mps.config['INES_ALERTS_IN_TESTS'] = True
import requests
from utils import ines_key
from services.notifications import notify
sent = []
class Sync:
    def __init__(self, target, daemon=None): self.target = target
    def start(self): self.target()
threading.Thread = Sync
ines_key.get = lambda: 'ines_k'
def post(url, json=None, headers=None, timeout=None):
    sent.append((url, json, headers))
    class R:
        def raise_for_status(self): pass
    return R()
requests.post = post
with mps.app_context():
    db.drop_all(); db.create_all()
    notify('order', 'Commande payée MPS-1', '59,90 € — Jo (FR)', url='/admin/orders/1', level='success', site='serenis.multiproshop.com')
    url, body, headers = sent[-1]
    assert url.endswith('/api/v1/external/alerts') and headers['Authorization'] == 'Bearer ines_k'
    assert body == {'site': 'serenis.multiproshop.com', 'kind': 'order', 'level': 'success', 'title': 'Commande payée MPS-1',
                    'message': '59,90 € — Jo (FR)', 'url': 'https://multiproshop.com/admin/orders/1'}, body
    notify('cj_order_error', 'Commande CJ à passer à la main : MPS-1', 'stock', level='danger')
    assert sent[-1][1]['site'] == 'multiproshop.com' and sent[-1][1]['level'] == 'danger'
    n = len(sent)
    notify('stock', 'Rupture', level='warning')
    assert len(sent) == n, 'une notification ordinaire ne part pas sur Telegram'
    def down(*a, **k): raise requests.ConnectionError('INES down')
    requests.post = down
    assert notify('order', 'Commande payée MPS-2', level='success') is not None, 'INES en panne : la notification reste'
print('TOUT OK alertes INES')
