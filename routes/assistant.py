"""Chat de l'assistant client sur multiproshop.com (bulle en bas à droite de chaque page).

- POST /assistant/message  {message, conversation?, product_id?, page?} → réponse, cartes produit
- GET  /assistant/history?conversation=…  messages de la conversation (reprise après un changement de page)

Les boutiques passent par POST /api/partner/assistant (jeton), qui appelle le même service.
"""
import time
from collections import defaultdict, deque

from flask import Blueprint, current_app, jsonify, request
from flask_login import current_user

from services import assistant

assistant_bp = Blueprint('assistant', __name__, url_prefix='/assistant')

# Anti-abus : 12 messages par minute et 60 par heure et par adresse IP (par processus gunicorn).
# ponytail: compteur en mémoire, suffisant pour freiner un script ; passer par Redis si le chat est attaqué.
_hits = defaultdict(deque)
LIMITS = ((60, 12), (3600, 60))


def rate_limited(key):
    now = time.time()
    hits = _hits[key]
    while hits and now - hits[0] > LIMITS[-1][0]:
        hits.popleft()
    if any(sum(1 for t in hits if now - t <= window) >= limit for window, limit in LIMITS):
        return True
    hits.append(now)
    if len(_hits) > 5000:  # mémoire bornée : on oublie les adresses inactives
        for k in [k for k, v in _hits.items() if not v or now - v[-1] > 3600]:
            del _hits[k]
    return False


def reply_or_error(site, data, user=None, email=None, ip=None):
    """Appel commun au chat du site et à l'API partenaire."""
    if not assistant.enabled() and not current_app.testing:
        return jsonify({'error': "L'assistant est indisponible pour le moment."}), 503
    if rate_limited(f'{site}:{ip}'):
        return jsonify({'error': 'Trop de messages en peu de temps : patientez une minute.'}), 429
    message = str(data.get('message') or '').strip()
    if not message:
        return jsonify({'error': 'Message vide'}), 400
    try:
        result = assistant.answer(message, site=site, token=data.get('conversation'), product_id=data.get('product_id'),
                                  user=user, email=email, page=str(data.get('page') or '')[:300], ip=ip)
    except Exception as e:  # noqa: BLE001 — le chat ne doit jamais afficher une page d'erreur
        current_app.logger.exception('Assistant en échec (%s) : %s', site, e)
        from extensions import db
        db.session.rollback()
        return jsonify({'error': 'Un souci technique m\'empêche de répondre. Réessayez dans un instant.'}), 500
    return jsonify(result)


def _client_ip():
    return (request.remote_addr or '')[:64]


@assistant_bp.route('/message', methods=['POST'])
def message():
    data = request.get_json(silent=True) or {}
    user = current_user if current_user.is_authenticated else None
    return reply_or_error('multiproshop', data, user=user, ip=_client_ip())


@assistant_bp.route('/history')
def history():
    return jsonify({'messages': assistant.history(request.args.get('conversation'), 'multiproshop')})


@assistant_bp.route('/status')
def status():
    return jsonify({'enabled': assistant.enabled()})
