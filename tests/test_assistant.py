"""Assistant client (services/assistant.py) : recherche, faits donnés à Claude, commandes vérifiées,
passage à l'équipe, API du site et des boutiques. Claude (INES) est simulé."""
import json

import pytest

from extensions import db
from models.assistant import AssistantConversation
from models.category import Category
from models.order import Order
from models.product import Product
from models.product_variant import ProductVariant

TOKEN = 'y' * 32
AUTH = {'Authorization': f'Bearer {TOKEN}'}


@pytest.fixture(autouse=True)
def catalogue(app, monkeypatch):
    monkeypatch.setenv('PARTNER_TOKEN_SERENIS', TOKEN)
    from routes import assistant as route
    route._hits.clear()
    with app.app_context():
        cat = Category.query.filter_by(slug='electronique').first()
        perche = Product(name='Perche à selfie trépied Bluetooth', slug='perche-selfie', price=19.9, stock=30,
                         category_id=cat.id, is_active=True, published=True,
                         description='<p>Support compatible avec les smartphones de 4,7 à 6,8 pouces '
                                     '(largeur 56 à 85 mm). Télécommande Bluetooth.</p>',
                         specifications=json.dumps({'Longueur': '20 à 102 cm'}))
        cache = Product(name='Coque magnétique', slug='coque', price=9.9, stock=0, category_id=cat.id,
                        is_active=True, published=True, projects='serenis', description='Coque MagSafe')
        reserved = Product(name='Perche réservée Sérénis', slug='perche-serenis', price=25, stock=5,
                           category_id=cat.id, is_active=True, published=True, projects='serenis',
                           storefront_only=True, description='perche')
        for p in Product.query.filter(Product.slug.in_(['iphone-13', 't-shirt'])):
            p.published = True
        db.session.add_all([perche, cache, reserved])
        db.session.flush()
        db.session.add(ProductVariant(product_id=perche.id, cj_vid='v1', color='Noir', price=19.9, stock=10, active=True))
        db.session.add(ProductVariant(product_id=perche.id, cj_vid='v2', color='Blanc', price=21.9, stock=0, active=True))
        db.session.commit()


@pytest.fixture
def claude(monkeypatch):
    """Claude simulé : renvoie les réponses de la file, garde ce qu'il a reçu."""
    from services import assistant
    calls, queue = [], []
    monkeypatch.setattr(assistant, 'enabled', lambda: True)

    def fake(system, messages):
        calls.append({'system': system, 'messages': messages})
        return queue.pop(0) if queue else json.dumps({'reply': 'Bonjour !', 'products': [], 'handoff': False})
    monkeypatch.setattr(assistant, '_generate', fake)
    return calls, queue


def pid(app, slug):
    with app.app_context():
        return Product.query.filter_by(slug=slug).first().id


def test_keywords_drop_filler_words():
    from services.assistant import keywords
    assert keywords('Est-ce que les perches sont compatibles avec iPhone 15 ?') == ['perche', 'iphone']


def test_find_products_ranks_name_matches_and_hides_reserved(app):
    from services.assistant import find_products
    with app.test_request_context():
        found = find_products('est ce que les perches sont compatible avec iphone 15')
        names = [p.name for p in found]
        assert names[0] == 'Perche à selfie trépied Bluetooth'
        assert 'Perche réservée Sérénis' not in names  # réservée à sa boutique : jamais sur multiproshop.com
    with app.test_request_context('/api/partner/assistant'):
        serenis = [p.name for p in find_products('perche', project='serenis')]
        assert serenis == ['Perche réservée Sérénis']


def test_compatibility_question_gets_product_facts_and_card(client, app, claude):
    calls, queue = claude
    perche = pid(app, 'perche-selfie')
    queue.append(json.dumps({'reply': "Oui : l'iPhone 15 (6,1 pouces) entre dans le support (4,7 à 6,8 pouces).",
                             'products': [perche, 99999], 'handoff': False, 'search': None}))
    r = client.post('/assistant/message', json={'message': 'Est-ce que les perches sont compatibles avec iPhone 15 ?'})
    data = r.get_json()
    assert r.status_code == 200 and data['reply'].startswith('Oui')
    assert [c['id'] for c in data['products']] == [perche]  # un numéro inventé par Claude est écarté
    assert data['products'][0]['url'] == f'/products/{perche}' and data['products'][0]['price_from'] is True
    system = calls[0]['system']
    assert '4,7 à 6,8 pouces' in system and 'Longueur : 20 à 102 cm' in system
    assert 'Couleurs ou modèles : Noir, Blanc' in system and 'contact@multiproshop.com' in system
    assert calls[0]['messages'][-1] == {'role': 'user', 'content': 'Est-ce que les perches sont compatibles avec iPhone 15 ?'}
    # la conversation continue avec l'historique relu en base
    client.post('/assistant/message', json={'message': 'Et en blanc ?', 'conversation': data['conversation']})
    assert [m['content'] for m in calls[1]['messages']] == [
        'Est-ce que les perches sont compatibles avec iPhone 15 ?', data['reply'], 'Et en blanc ?']
    assert 'Perche à selfie' in calls[1]['system']  # message court : recherche complétée par le précédent
    hist = client.get(f'/assistant/history?conversation={data["conversation"]}').get_json()['messages']
    assert len(hist) == 4 and hist[1]['products'][0]['id'] == perche


def test_page_product_is_given_in_full(client, app, claude):
    calls, _ = claude
    perche = pid(app, 'perche-selfie')
    client.post('/assistant/message', json={'message': 'ça marche avec un Galaxy S24 ?', 'product_id': perche})
    assert 'PAGE ACTUELLE' in calls[0]['system'] and 'Perche à selfie' in calls[0]['system']


def test_second_search_round(client, app, claude):
    calls, queue = claude
    queue.append(json.dumps({'reply': '…', 'products': [], 'handoff': False, 'search': 'selfie stick'}))
    queue.append(json.dumps({'reply': 'Voici notre perche.', 'products': [pid(app, 'perche-selfie')], 'handoff': False,
                             'search': 'encore'}))
    data = client.post('/assistant/message', json={'message': 'un bâton pour photos de groupe'}).get_json()
    assert len(calls) == 2 and 'NOUVELLE RECHERCHE « selfie stick »' in calls[1]['system']
    assert data['reply'] == 'Voici notre perche.' and data['products'][0]['name'].startswith('Perche')


def _order(app, email='marie@example.re', status='shipped'):
    with app.app_context():
        o = Order(customer_email=email, shipping_first_name='Marie', shipping_last_name='Payet',
                  shipping_address='1 rue', shipping_city='Saint-Pierre', shipping_postal_code='97410',
                  shipping_country='RE', status=status, payment_status='paid', total_price=29.8, shipping_cost=4.9,
                  cj_tracking_number='LP123CN', cj_logistics_name='CJPacket')
        db.session.add(o)
        db.session.commit()
        return o.order_number


def test_order_needs_number_and_matching_email(client, app, claude):
    calls, _ = claude
    number = _order(app)
    client.post('/assistant/message', json={'message': f'Où est ma commande {number} ?'})
    assert 'LP123CN' not in calls[0]['system'] and 'NON vérifiés' in calls[0]['system']
    r = client.post('/assistant/message', json={'message': f'{number.lower()} avec pirate@evil.com'}).get_json()
    assert 'LP123CN' not in calls[1]['system']
    other = client.post('/assistant/message', json={'message': f'Commande {number}, e-mail Marie@Example.re'})
    assert 'LP123CN' in calls[2]['system'] and 'expédiée' in calls[2]['system']
    assert other.status_code == 200 and r['conversation']


def test_handoff_notifies_once_and_lists_in_admin(client, app, claude):
    calls, queue = claude
    for _ in range(2):
        queue.append(json.dumps({'reply': "Je transmets à l'équipe, qui vous répond par e-mail sous 24 h.",
                                 'products': [], 'handoff': True}))
    data = client.post('/assistant/message', json={'message': 'Mon colis est arrivé cassé, je veux un remboursement. '
                                                              'marie@example.re'}).get_json()
    client.post('/assistant/message', json={'message': 'Merci', 'conversation': data['conversation']})
    assert data['handoff'] is True
    with app.app_context():
        from models.admin_notification import AdminNotification
        conv = AssistantConversation.query.filter_by(token=data['conversation']).first()
        assert conv.handoff_at and conv.email == 'marie@example.re'
        assert AdminNotification.query.filter_by(kind='assistant').count() == 1
        conv_id = conv.id
        admin_id = __import__('models.user', fromlist=['User']).User.query.filter_by(username='admin').first().id
    auth_client = app.test_client()
    with auth_client.session_transaction() as s:
        s['_user_id'] = str(admin_id)
        s['_fresh'] = True
    page = auth_client.get('/admin/assistant').get_data(as_text=True)
    assert 'marie@example.re' in page and 'À reprendre' in page
    detail = auth_client.get(f'/admin/assistant/{conv_id}').get_data(as_text=True)
    assert 'arrivé cassé' in detail
    auth_client.post(f'/admin/assistant/{conv_id}')
    with app.app_context():
        assert db.session.get(AssistantConversation, conv_id).resolved_at is not None


def test_fallback_when_ines_fails(client, app, monkeypatch):
    from services import assistant
    monkeypatch.setattr(assistant, 'enabled', lambda: True)

    def down(system, messages):
        raise assistant.AssistantError('INES injoignable')
    monkeypatch.setattr(assistant, '_generate', down)
    data = client.post('/assistant/message', json={'message': 'perche selfie'}).get_json()
    assert data['fallback'] is True and data['products'][0]['name'].startswith('Perche')


def test_plain_text_reply_is_kept():
    from services.assistant import parse
    assert parse('Bonjour, je peux vous aider.')['reply'] == 'Bonjour, je peux vous aider.'
    assert parse('```json\n{"reply": "Oui", "products": ["#12"], "handoff": true}\n```') == {
        'reply': 'Oui', 'products': [12], 'handoff': True, 'search': None}


def test_prose_then_cut_json_block_keeps_only_the_prose():
    from services.assistant import parse
    # réponse réelle de Claude Sonnet (24/12/2026) : texte en clair, puis le JSON coupé par la limite de jetons
    out = parse('Je ne peux pas vous le confirmer.\n\n```json\n{"reply": "Je ne peux pas vous le confirmer.", "')
    assert out['reply'] == 'Je ne peux pas vous le confirmer.' and '```' not in out['reply']
    # texte puis JSON complet : le JSON gagne (produits proposés)
    assert parse('Voici.\n```json\n{"reply": "Oui", "products": [3]}\n```')['products'] == [3]
    # JSON seul mais coupé : on retrouve le champ reply
    assert parse('{"reply": "Oui, elle tient un iPhone 15.", "products": [21')['reply'] == 'Oui, elle tient un iPhone 15.'


def test_partner_assistant_is_scoped_to_its_shop(client, app, claude):
    calls, _ = claude
    assert client.post('/api/partner/assistant', json={'message': 'perche'}).status_code == 401
    data = client.post('/api/partner/assistant', json={'message': 'Avez-vous une perche ?'}, headers=AUTH).get_json()
    assert 'Perche réservée Sérénis' in calls[0]['system'] and 'trépied Bluetooth' not in calls[0]['system']
    with app.app_context():
        assert AssistantConversation.query.filter_by(token=data['conversation']).first().site == 'serenis'
    # une conversation d'un site ne se reprend pas depuis un autre
    assert client.get(f'/assistant/history?conversation={data["conversation"]}').get_json()['messages'] == []
    hist = client.get(f'/api/partner/assistant/history?conversation={data["conversation"]}', headers=AUTH).get_json()
    assert len(hist['messages']) == 2


def test_rate_limit_and_empty_message(client, claude):
    assert client.post('/assistant/message', json={'message': '  '}).status_code == 400
    codes = [client.post('/assistant/message', json={'message': 'bonjour'}).status_code for _ in range(13)]
    assert codes[:11].count(200) == 11 and codes[-1] == 429


def test_claude_first_then_free_model(monkeypatch):
    from services import assistant
    tried = []

    def fake(model, system, messages):
        tried.append(model)
        if model == 'claude-sonnet-5-5':
            raise assistant.AssistantError('crédits INES')
        return '{"reply": "ok"}'
    monkeypatch.setattr(assistant, '_generate_with', fake)
    assert assistant._generate('s', [{'role': 'user', 'content': 'x'}]) == '{"reply": "ok"}'
    assert tried == ['claude-sonnet-5-5', 'openai/gpt-oss-120b']


def test_reply_hides_internal_product_numbers(client, app, claude):
    _, queue = claude
    queue.append(json.dumps({'reply': 'Oui, la perche #21410 convient aussi (produit #21409).', 'products': []}))
    data = client.post('/assistant/message', json={'message': 'perche iphone'}).get_json()
    assert data['reply'] == 'Oui, la perche convient aussi.'
