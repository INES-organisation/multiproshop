"""Création des notifications de l'admin. Une notification ratée ne doit jamais casser l'action qui
la déclenche (paiement, synchro, webhook) : toutes les erreurs sont absorbées."""
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

KINDS = {
    'order': 'Commande payée', 'cj_order_error': 'Commande CJ en échec', 'stock': 'Rupture',
    'margin': 'Marge', 'dispute': 'Litige CJ', 'cj_status': 'Suivi CJ', 'publication': 'Publication',
    'error': 'Erreur du site', 'backup': 'Sauvegarde', 'refund': 'Remboursement',
    'stripe_dispute': 'Contestation bancaire', 'rental': 'Location', 'assistant': 'Assistant client',
}


def notify(kind, title, message=None, url=None, level='info', dedupe=None, commit=True, site=None):
    """Ajoute une notification. dedupe : clé qui évite un doublon tant que la précédente n'est pas lue.
    Une commande payée (tous les sites) et une alerte « danger » partent aussi vers INES, qui les relaie
    sur Telegram et dans ses notifications. site : où la commande a été passée (Sérénis, ALIAS…)."""
    from extensions import db
    from models.admin_notification import AdminNotification
    try:
        if dedupe and AdminNotification.query.filter_by(dedupe_key=dedupe, read_at=None).first():
            return None
        n = AdminNotification(kind=kind, title=title[:200], message=message, url=url, level=level, dedupe_key=dedupe)
        db.session.add(n)
        if commit:
            db.session.commit()
        if level == 'danger':
            _email_admins(n)
        if kind == 'order' or level == 'danger':
            _ines_alert(n, site)
        return n
    except Exception as e:  # noqa: BLE001
        logger.error("Notification non enregistrée (%s) : %s", title, e)
        try:
            db.session.rollback()
        except Exception:  # noqa: BLE001
            pass
        return None


def _email_admins(n):
    """Une alerte « danger » (paiement, commande CJ, erreur au panier, sauvegarde) part aussi par e-mail
    aux administrateurs : la cloche de l'admin ne suffit pas si personne ne s'y connecte."""
    try:
        from flask import current_app
        if current_app.testing:
            return
        from models.role import Role
        from models.user import User
        from markupsafe import escape
        from utils.email import send_email
        emails = [u.email for u in User.query.join(Role).filter(Role.name == 'admin').all() if u.email]
        link = f'<p><a href="https://multiproshop.com{n.url}">Ouvrir dans l\'admin</a></p>' if n.url else ''
        for email in emails:
            send_email(subject=f'[MultiProShop] {n.title}', to=email,
                       html=f'<p><strong>{escape(n.title)}</strong></p><p>{escape(n.message or "")}</p>{link}')
    except Exception as e:  # noqa: BLE001
        logger.error("Alerte e-mail non envoyée (%s) : %s", n.title, e)


def _ines_alert(n, site=None):
    """Alerte vers INES (POST /api/v1/external/alerts) : Telegram + notifications INES. Envoyée dans un
    fil à part, pour ne jamais retarder un paiement ; INES injoignable = journalisé, rien d'autre."""
    try:
        from flask import current_app
        if current_app.testing and not current_app.config.get('INES_ALERTS_IN_TESTS'):
            return
        import os
        import threading
        import requests
        from utils import ines_key
        if not ines_key.get():
            return
        url = os.getenv('INES_API_URL', 'http://ines-backend:8000').rstrip('/') + '/api/v1/external/alerts'
        base = current_app.config.get('SITE_URL', 'https://multiproshop.com')
        body = {'site': (site or 'multiproshop.com')[:80], 'kind': n.kind, 'level': n.level, 'title': n.title,
                'message': (n.message or '')[:2000] or None, 'url': f'{base}{n.url}' if n.url else None}
        headers = ines_key.headers()

        def send():
            try:
                requests.post(url, json=body, headers=headers, timeout=10).raise_for_status()
            except Exception as e:  # noqa: BLE001
                logger.error("Alerte INES non envoyée (%s) : %s", body['title'], e)
        threading.Thread(target=send, daemon=True).start()
        return body
    except Exception as e:  # noqa: BLE001
        logger.error("Alerte INES non préparée (%s) : %s", n.title, e)


def unread_count():
    from models.admin_notification import AdminNotification
    try:
        return AdminNotification.query.filter_by(read_at=None).count()
    except Exception:  # noqa: BLE001
        return 0


def check_margin(product, commit=True):
    """Alerte si un produit en ligne a une variante active vendue à perte (après un changement de coût CJ)"""
    if not product.is_active:
        return
    mi = product.margin_info()
    if mi and mi['margin'][0] <= 0:
        notify('margin', f'Marge négative : {product.name}',
               f"Une variante active est vendue {mi['margin'][0]:.2f} € sous son coût CJ. Ajustez le prix ou désactivez-la.",
               url=f'/admin/products/edit/{product.id}', level='danger', dedupe=f'margin:{product.id}', commit=commit)


def mark_read(ids=None):
    from extensions import db
    from models.admin_notification import AdminNotification
    q = AdminNotification.query.filter_by(read_at=None)
    if ids:
        q = q.filter(AdminNotification.id.in_(ids))
    q.update({'read_at': datetime.utcnow()}, synchronize_session=False)
    db.session.commit()
