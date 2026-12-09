"""Clé API INES de la boutique (INES_API_KEY) : celle saisie dans l'admin (/admin/ines), sinon deploy/.env.

La clé saisie est gardée dans instance/ines_api_key : ce dossier est un volume partagé par le site et le
worker Celery, et le fichier est relu à chaque appel, donc une nouvelle clé sert tout de suite partout,
sans redémarrage. ponytail: une lecture de fichier par appel à INES, négligeable à côté de l'appel HTTP.
"""
import os
from pathlib import Path

import requests


def _path():
    return Path(os.getenv('INES_KEY_FILE') or Path(__file__).resolve().parent.parent / 'instance' / 'ines_api_key')


def get():
    try:
        saved = _path().read_text().strip()
    except OSError:
        saved = ''
    return saved or os.getenv('INES_API_KEY', '')


def source():
    try:
        if _path().read_text().strip():
            return 'admin'
    except OSError:
        pass
    return 'env' if os.getenv('INES_API_KEY') else None


def headers(key=None):
    return {'Authorization': 'Bearer ' + (key or get())}


def check(key):
    """Essaie la clé auprès d'INES. Renvoie None si INES l'accepte, sinon la raison en clair."""
    url = os.getenv('INES_API_URL', 'http://ines-backend:8000').rstrip('/') + '/api/v1/external/site-config/multiproshop'
    try:
        r = requests.get(url, headers=headers(key), timeout=10)
    except requests.RequestException as e:
        return f'INES injoignable ({type(e).__name__})'
    if r.status_code == 200:
        return None
    try:
        detail = r.json().get('detail')
    except ValueError:
        detail = None
    if r.status_code == 403:
        return "clé d'un compte INES qui n'est pas administrateur : créez-la depuis un compte admin"
    return f'INES refuse la clé ({detail if isinstance(detail, str) else "HTTP %d" % r.status_code})'


def save(key):
    """Enregistre la clé (droits 600). key vide : on revient à celle de deploy/.env."""
    path = _path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write(key.strip())
    os.replace(tmp, path)


def masked(key):
    return f'{key[:16]}…{key[-4:]}' if key and len(key) > 24 else ('…' if key else '')
