import os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT); os.chdir(ROOT)
os.environ.pop('INES_API_KEY', None)
os.environ['INES_KEY_FILE'] = os.path.join(tempfile.mkdtemp(), 'ines_api_key')
import app as appmod
from extensions import db
app = appmod.create_app('testing'); appmod.app = app
from models.user import User
from models.role import Role
from utils import ines_key
import services.ai_copy as ai

class R:
    def __init__(self, code, detail=None): self.status_code = code; self._d = detail
    def json(self): return {'detail': self._d} if self._d else {}
    def raise_for_status(self): pass
accepted = {'ines_pro_sk_bonne_cle_0000000000'}
calls = []
def fake_get(url, headers=None, timeout=None):
    calls.append(headers['Authorization'])
    key = headers['Authorization'][7:]
    return R(200) if key in accepted else R(401, 'Clé API invalide, révoquée ou expirée')
ines_key.requests.get = fake_get
with app.app_context():
    db.drop_all(); db.create_all()
    ra = Role(name='admin'); db.session.add(ra); db.session.flush()
    a = User(username='boss', email='b@x.com', role_id=ra.id); a.set_password('pw123456'); db.session.add(a)
    db.session.commit(); aid = a.id
cl = app.test_client()
with cl.session_transaction() as s: s['_user_id'] = str(aid); s['_fresh'] = True

# deploy/.env seul : clé affichée masquée, source .env
os.environ['INES_API_KEY'] = 'ines_pro_sk_ancienne_cle_revoquee'
r = cl.get('/admin/ines'); assert r.status_code == 200 and 'deploy/.env' in r.text and 'ancienne_cle_revoquee' not in r.text
r = cl.post('/admin/ines', data={'action': 'test'}, follow_redirects=True); assert 'INES refuse la clé' in r.text
# clé refusée : rien n'est enregistré
r = cl.post('/admin/ines', data={'action': 'save', 'key': 'ines_pro_sk_mauvaise'}, follow_redirects=True)
assert 'non enregistrée' in r.text and ines_key.source() == 'env'
# clé acceptée : enregistrée (600), prioritaire sur .env, utilisée par les appels à INES sans redémarrage
r = cl.post('/admin/ines', data={'action': 'save', 'key': ' ines_pro_sk_bonne_cle_0000000000 '}, follow_redirects=True)
assert 'enregistrée' in r.text and ines_key.source() == 'admin' and ines_key.get() == 'ines_pro_sk_bonne_cle_0000000000'
assert oct(os.stat(os.environ['INES_KEY_FILE']).st_mode & 0o777) == '0o600'
assert ai.enabled() and ines_key.headers() == {'Authorization': 'Bearer ines_pro_sk_bonne_cle_0000000000'}
# retour à la clé de deploy/.env
cl.post('/admin/ines', data={'action': 'reset'}); assert ines_key.source() == 'env' and ines_key.get().endswith('revoquee')
print('connexion INES : clé testée, enregistrée sans redémarrage, retour au .env OK')
