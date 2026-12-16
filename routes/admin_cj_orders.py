"""
Routes admin pour la gestion des commandes CJ Dropshipping
"""
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, session
from flask_login import login_required, current_user
from functools import wraps
from models.order import Order, OrderItem
from models.api_provider import ApiProvider
from services.api_providers.cj_dropshipping_optimized import CJDropshippingProvider
from services.cj_order_service import CjOrderService
from extensions import db
import logging

logger = logging.getLogger(__name__)

admin_cj_orders = Blueprint('admin_cj_orders', __name__, url_prefix='/admin/cj/orders')


def admin_required(f):
    """Décorateur pour vérifier que l'utilisateur est admin"""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Accès refusé. Droits administrateur requis.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


def get_cj_order_service():
    """Récupérer une instance de CjOrderService"""
    try:
        provider = ApiProvider.query.filter_by(name='CJ Dropshipping', active=True).first()
        if not provider:
            return None
        
        cj_api = CJDropshippingProvider(provider)
        return CjOrderService(cj_api)
    except Exception as e:
        logger.error(f"Erreur get_cj_order_service: {e}")
        return None


@admin_cj_orders.route('/')
@admin_required
def list_orders():
    """Liste des commandes CJ"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = 20
        status_filter = request.args.get('status', '')
        
        # Construire la requête
        query = Order.query.filter(Order.payment_status.in_(('paid', ADMIN_PAYMENT)))
        
        if status_filter:
            query = query.filter(Order.status == status_filter)
        
        # Pagination
        pagination = query.order_by(Order.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        orders = pagination.items
        
        # Statistiques
        stats = {
            'total': Order.query.filter(Order.payment_status == 'paid').count(),
            'pending': Order.query.filter(Order.status == 'pending', Order.payment_status == 'paid').count(),
            'processing': Order.query.filter(Order.status == 'processing').count(),
            'shipped': Order.query.filter(Order.status == 'shipped').count(),
            'delivered': Order.query.filter(Order.status == 'delivered').count(),
            'with_cj_id': Order.query.filter(Order.cj_order_id.isnot(None)).count()
        }
        
        return render_template('admin/cj_orders.html',
                             orders=orders,
                             pagination=pagination,
                             stats=stats,
                             status_filter=status_filter)
    
    except Exception as e:
        logger.error(f"Erreur list_orders: {e}")
        flash(f'Erreur: {str(e)}', 'error')
        return render_template('admin/cj_orders.html', orders=[], stats={})


@admin_cj_orders.route('/<int:order_id>')
@admin_required
def order_detail(order_id):
    """Détails d'une commande"""
    try:
        order = Order.query.get_or_404(order_id)
        
        # Récupérer les infos CJ si disponibles
        cj_info = None
        if order.cj_order_id:
            service = get_cj_order_service()
            if service:
                cj_info = service.get_order_status(order.cj_order_id)
        
        return render_template('admin/cj_order_detail.html',
                             order=order,
                             cj_info=cj_info)
    
    except Exception as e:
        logger.error(f"Erreur order_detail: {e}")
        flash(f'Erreur: {str(e)}', 'error')
        return redirect(url_for('admin_cj_orders.list_orders'))


@admin_cj_orders.route('/api/create/<int:order_id>', methods=['POST'])
@admin_required
def create_order(order_id):
    """Créer une commande sur CJ"""
    try:
        service = get_cj_order_service()
        if not service:
            return jsonify({
                'success': False,
                'message': 'Service CJ non disponible'
            }), 500
        
        result = service.create_cj_order(order_id)
        
        if result.get('success'):
            flash('Commande créée sur CJ avec succès', 'success')
        else:
            flash(f"Erreur: {result.get('message')}", 'error')
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Erreur create_order: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@admin_cj_orders.route('/api/sync/<int:order_id>', methods=['POST'])
@admin_required
def sync_order(order_id):
    """Synchroniser le statut d'une commande"""
    try:
        service = get_cj_order_service()
        if not service:
            return jsonify({
                'success': False,
                'message': 'Service CJ non disponible'
            }), 500
        
        result = service.sync_order_status(order_id)
        
        if result.get('success'):
            flash('Statut synchronisé avec succès', 'success')
        else:
            flash(f"Erreur: {result.get('message')}", 'error')
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Erreur sync_order: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@admin_cj_orders.route('/api/tracking/<int:order_id>', methods=['GET'])
@admin_required
def get_tracking(order_id):
    """Récupérer les informations de tracking"""
    try:
        order = Order.query.get_or_404(order_id)
        
        if not order.cj_order_id:
            return jsonify({
                'success': False,
                'message': 'Pas de commande CJ associée'
            }), 404
        
        service = get_cj_order_service()
        if not service:
            return jsonify({
                'success': False,
                'message': 'Service CJ non disponible'
            }), 500
        
        result = service.get_tracking_info(order.cj_order_id)
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Erreur get_tracking: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@admin_cj_orders.route('/api/cancel/<int:order_id>', methods=['POST'])
@admin_required
def cancel_order(order_id):
    """Annuler une commande CJ"""
    try:
        order = Order.query.get_or_404(order_id)
        
        if not order.cj_order_id:
            return jsonify({
                'success': False,
                'message': 'Pas de commande CJ à annuler'
            }), 404
        
        reason = request.json.get('reason', 'Admin cancellation')
        
        service = get_cj_order_service()
        if not service:
            return jsonify({
                'success': False,
                'message': 'Service CJ non disponible'
            }), 500
        
        result = service.cancel_cj_order(order.cj_order_id, reason)
        
        if result.get('success'):
            order.status = 'cancelled'
            db.session.commit()
            flash('Commande annulée avec succès', 'success')
        else:
            flash(f"Erreur: {result.get('message')}", 'error')
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Erreur cancel_order: {e}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@admin_cj_orders.route('/api/sync-all', methods=['POST'])
@admin_required
def sync_all_orders():
    """Synchroniser toutes les commandes en attente"""
    try:
        service = get_cj_order_service()
        if not service:
            return jsonify({
                'success': False,
                'message': 'Service CJ non disponible'
            }), 500
        
        result = service.sync_all_pending_orders()
        
        if result.get('success'):
            flash(result.get('message'), 'success')
        else:
            flash(f"Erreur: {result.get('message')}", 'error')
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Erreur sync_all_orders: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@admin_cj_orders.route('/api/bulk-action', methods=['POST'])
@admin_required
def bulk_action():
    """Actions en masse sur les commandes"""
    try:
        data = request.json
        action = data.get('action')
        order_ids = data.get('order_ids', [])
        
        if not action or not order_ids:
            return jsonify({
                'success': False,
                'message': 'Action ou IDs manquants'
            }), 400
        
        service = get_cj_order_service()
        if not service:
            return jsonify({
                'success': False,
                'message': 'Service CJ non disponible'
            }), 500
        
        results = {
            'success': 0,
            'failed': 0,
            'details': []
        }
        
        for order_id in order_ids:
            if action == 'create':
                result = service.create_cj_order(order_id)
            elif action == 'sync':
                result = service.sync_order_status(order_id)
            else:
                continue
            
            if result.get('success'):
                results['success'] += 1
            else:
                results['failed'] += 1
            
            results['details'].append({
                'order_id': order_id,
                'result': result
            })
        
        message = f"{results['success']} réussies, {results['failed']} échouées"
        flash(message, 'success' if results['failed'] == 0 else 'warning')
        
        return jsonify({
            'success': True,
            'message': message,
            'results': results
        })
    
    except Exception as e:
        logger.error(f"Erreur bulk_action: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


# --- Achat au prix CJ : panier admin -------------------------------------------------------------
# La commande part chez CJ au coût CJ (sans marge) ; l'admin la règle lui-même sur cjdropshipping.com.
# payment_status 'admin_cj' : hors chiffre d'affaires et statistiques (qui ne comptent que 'paid').
ADMIN_PAYMENT = 'admin_cj'
_ADDRESS = ('shipping_first_name', 'shipping_last_name', 'shipping_address', 'shipping_city',
            'shipping_postal_code', 'shipping_country', 'customer_phone')


def _buy_lines():
    from models.product import Product
    from models.product_variant import ProductVariant
    from models.cart import cost_price, USD_TO_EUR
    lines = []
    for i, row in enumerate(session.get('admin_cj_cart', [])):
        product = db.session.get(Product, row['product_id'])
        variant = db.session.get(ProductVariant, row['variant_id']) if row.get('variant_id') else None
        if product is None:
            continue
        cost = cost_price(product, variant) or 0
        lines.append({'index': i, 'product': product, 'variant': variant, 'quantity': row['quantity'],
                      'cost': cost, 'cost_usd': round(cost / USD_TO_EUR, 2), 'total': round(cost * row['quantity'], 2)})
    return lines


def _freight(lines, country):
    """Tarifs de port CJ bruts (sans marge) pour le panier admin ; [] si CJ ne livre pas, None si inconnu"""
    if not lines or not country:
        return None
    from services.shipping_service import ShippingService
    items = [{'product': l['product'], 'quantity': l['quantity'],
              'cj_vid': l['variant'].cj_vid if l['variant'] is not None else None} for l in lines]
    try:
        return ShippingService()._cart_freight(items, country)
    except Exception as e:  # noqa: BLE001 — CJ injoignable : on l'affiche, rien n'est perdu
        logger.warning(f"Port CJ du panier admin indisponible : {e}")
        return None


@admin_cj_orders.route('/achat')
@admin_required
def buy():
    from models.product import Product
    lines = _buy_lines()
    last = Order.query.filter_by(payment_status=ADMIN_PAYMENT).order_by(Order.id.desc()).first()
    address = {k: request.args.get(k) or (getattr(last, k) if last else '') or '' for k in _ADDRESS}
    address['shipping_country'] = (address['shipping_country'] or 'RE').upper()
    choose = db.session.get(Product, request.args.get('choisir', type=int) or 0)
    return render_template('admin/cj_buy.html', lines=lines, address=address, choose=choose,
                           subtotal=round(sum(l['total'] for l in lines), 2),
                           methods=_freight(lines, address['shipping_country']))


@admin_cj_orders.route('/achat/ajouter', methods=['POST'])
@admin_required
def buy_add():
    from models.product import Product
    ref = (request.form.get('ref') or '').strip()
    ref = ref.rstrip('/').rsplit('/', 1)[-1]  # lien de fiche MPS ou id collé tel quel
    product = (db.session.get(Product, int(ref)) if ref.isdigit() else None) or \
        (Product.query.filter_by(cj_pid=ref).first() if ref else None)
    if product is None or not product.cj_pid:
        flash("Produit CJ introuvable dans MPS : importez-le d'abord (brouillon) depuis « Rechercher sur CJ ».", 'error')
        return redirect(url_for('admin_cj_orders.buy'))
    variants = [v for v in product.variants if v.active]
    variant_id = request.form.get('variant_id', type=int)
    if variants and variant_id not in {v.id for v in variants}:
        return redirect(url_for('admin_cj_orders.buy', choisir=product.id))
    quantity = max(1, min(request.form.get('quantity', 1, type=int) or 1, 99))
    cart = session.get('admin_cj_cart', [])
    cart.append({'product_id': product.id, 'variant_id': variant_id, 'quantity': quantity})
    session['admin_cj_cart'] = cart
    return redirect(url_for('admin_cj_orders.buy'))


@admin_cj_orders.route('/achat/retirer/<int:index>', methods=['POST'])
@admin_required
def buy_remove(index):
    cart = session.get('admin_cj_cart', [])
    if 0 <= index < len(cart):
        cart.pop(index)
    session['admin_cj_cart'] = cart
    return redirect(url_for('admin_cj_orders.buy'))


@admin_cj_orders.route('/achat/commander', methods=['POST'])
@admin_required
def buy_order():
    from models.order import OrderItem
    from services import providers
    f = request.form
    address = {k: (f.get(k) or '').strip() for k in _ADDRESS}
    address['shipping_country'] = address['shipping_country'].upper()[:2]
    lines = _buy_lines()
    missing = [k for k in _ADDRESS[:-1] if not address[k]]
    method = next((m for m in (_freight(lines, address['shipping_country']) or []) if m['code'] == f.get('shipping_method')), None)
    if not lines or missing or method is None:
        flash('Panier vide, adresse incomplète ou transporteur non choisi.', 'error')
        return redirect(url_for('admin_cj_orders.buy', **{k: v for k, v in address.items() if v}))
    subtotal = round(sum(l['total'] for l in lines), 2)
    order = Order(user_id=current_user.id, customer_email=current_user.email, payment_status=ADMIN_PAYMENT,
                  payment_method='cj', status='pending', subtotal=subtotal, shipping_cost=method['price'],
                  total_price=round(subtotal + method['price'], 2), shipping_method=method['code'],
                  admin_notes='Commande admin au prix CJ : à payer sur cjdropshipping.com (hors chiffre d\'affaires).',
                  **address)
    db.session.add(order)
    db.session.flush()
    for l in lines:
        db.session.add(OrderItem(order_id=order.id, product_id=l['product'].id, quantity=l['quantity'], price=l['cost'],
                                 variant_id=l['variant'].id if l['variant'] is not None else None))
    db.session.commit()
    session.pop('admin_cj_cart', None)
    result = providers.PLACERS['cj'](order)
    if result.get('success'):
        flash(f"Commande envoyée à CJ ({result.get('cj_order_id')}). Réglez-la sur cjdropshipping.com › My Orders.", 'success')
    else:
        flash(f"Commande {order.order_number} enregistrée mais pas créée chez CJ : {result.get('message')}. "
              "Relancez-la depuis cette page.", 'error')
    return redirect(url_for('admin_cj_orders.order_detail', order_id=order.id))
