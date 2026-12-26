"""
Configuration Celery pour tâches asynchrones CJ Dropshipping
Gère les synchronisations en arrière-plan
"""
from celery import Celery
from celery.schedules import crontab
from config import Config
import os
from dotenv import load_dotenv

# Charger les variables d'environnement depuis .env
load_dotenv()

def make_celery(app_name=__name__):
    """Créer instance Celery"""
    
    # Configuration Redis
    redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    # En production, Celery a sa propre base Redis, séparée du cache
    broker_url = os.getenv('CELERY_BROKER_URL', redis_url)
    
    celery = Celery(
        app_name,
        broker=broker_url,
        backend=broker_url,
        include=[
            'tasks.cj_sync_tasks',
            'tasks.email_tasks',
            'tasks.analytics_tasks',
            'tasks.variant_sync_tasks',  # Nouvelles tâches de synchronisation variantes
            'tasks.payment_tasks',
            'tasks.cart_reminder_tasks',
            'tasks.review_request_tasks',
            'tasks.shipping_rate_tasks',
            'tasks.notification_tasks',
            'tasks.publication_tasks',
            'tasks.research_tasks',
        ]
    )
    
    # Configuration Celery
    celery.conf.update(
        # Timezone
        timezone='UTC',
        enable_utc=True,
        
        # Résultats
        result_expires=3600,  # 1 heure
        result_backend_transport_options={
            'master_name': 'mymaster'
        },
        
        # Tâches
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        
        # Performance
        worker_prefetch_multiplier=4,
        worker_max_tasks_per_child=1000,
        
        # Retry
        task_acks_late=True,
        task_reject_on_worker_lost=True,
        # Redis renvoie une tâche différée non acquittée au bout de visibility_timeout (1 h par défaut) : les relances
        # de rédaction à 3, 6 et 12 h (services/publication.RETRY_DELAYS) partaient ainsi 2 ou 3 fois (26/12/2026).
        # ponytail: plafond = un worker tué net ne rejoue sa tâche qu'après 13 h ; task_reject_on_worker_lost couvre l'arrêt normal.
        broker_transport_options={'visibility_timeout': 13 * 3600},
        
        # Beat schedule (tâches périodiques)
        # CONFIGURATION DÉCALÉE - Évite conflits avec TonyAlpha80 (sync à 3h)
        # MultiProShop synchronise l'après-midi (15h-18h) = 12h d'écart
        beat_schedule={
            # ========================================
            # SYNCHRONISATIONS API CJ - APRÈS-MIDI (15h-18h)
            # Décalé de 12h par rapport à TonyAlpha80 (03h)
            # ========================================
            
            'sync-cj-products-daily': {
                'task': 'tasks.cj_sync_tasks.sync_products_task',
                'schedule': crontab(hour=15, minute=0),  # 15h00 (3h PM) - Décalé de TonyAlpha (03h00)
                'kwargs': {'scheduled': True},  # sans effet sauf CJ_AUTO_IMPORT_PRODUCTS=true
            },
            
            'sync-missing-variants-daily': {
                'task': 'tasks.variant_sync_tasks.sync_missing_variants',
                'schedule': crontab(hour=15, minute=30),  # 15h30 - Après sync produits
            },
            
            'update-stock-from-variants-daily': {
                'task': 'tasks.variant_sync_tasks.update_stock_from_variants',
                'schedule': crontab(hour=16, minute=0),  # 16h00 - Après sync variantes
            },
            
            'refresh-shipping-rates-weekly': {
                'task': 'tasks.shipping_rate_tasks.refresh_shipping_rates',
                'schedule': crontab(hour=1, minute=0, day_of_week='mon'),  # lundi 01h00 UTC (02h00 Paris, 05h00 Réunion)
                'options': {'expires': 6 * 3600},
            },

            'product-research-weekly': {
                'task': 'tasks.research_tasks.run_active_watches',
                'schedule': crontab(hour=5, minute=0, day_of_week='mon'),  # lundi 05h00 UTC, avant la journée
                'options': {'expires': 12 * 3600},
            },

            'sync-cj-stock-hourly': {
                'task': 'tasks.cj_sync_tasks.sync_stock_task',
                'schedule': crontab(minute=30),  # XX:30 - Décalé de TonyAlpha (XX:00)
                'options': {'expires': 50 * 60},  # une file en retard ne rejoue pas les passages manqués
            },
            
            # ========================================
            # AUTRES TÂCHES (pas d'impact API CJ)
            # ========================================
            
            'sync-cj-orders-every-30min': {
                'task': 'tasks.cj_sync_tasks.sync_orders_task',
                'schedule': 1800.0,  # Toutes les 30 minutes (inchangé)
            },
            
            'reconcile-pending-payments-15min': {
                'task': 'tasks.payment_tasks.reconcile_pending_orders',
                'schedule': 900.0,  # Commandes payées sans retour du client sur le site
            },
            
            'send-cart-reminders-15min': {
                'task': 'tasks.cart_reminder_tasks.send_cart_reminders',
                'schedule': 900.0,  # Relances de panier abandonné (1 h, 24 h, 72 h)
            },

            'check-cj-disputes-daily': {
                'task': 'tasks.notification_tasks.check_cj_disputes',
                'schedule': crontab(hour=8, minute=15),  # litiges CJ nouveaux ou mis à jour
            },

            'send-review-requests-daily': {
                'task': 'tasks.review_request_tasks.send_review_requests',
                'schedule': crontab(hour=9, minute=0),  # Demande d'avis 7 jours après la livraison
            },
            
            'cleanup-old-webhooks-weekly': {
                'task': 'tasks.analytics_tasks.cleanup_old_webhooks',
                'schedule': 604800.0,  # Toutes les semaines (inchangé)
            },
            
            # Plus d'import hebdomadaire des avis CJ : ce sont des avis laissés sur d'autres
            # boutiques, qu'on ne peut pas présenter comme ceux de nos clients.
            
            'cleanup-old-data-monthly': {
                'task': 'cleanup_old_data',
                'schedule': crontab(hour=18, minute=0, day_of_month=1),  # 1er du mois 18h
            },
        },
    )
    
    return celery

# Instance Celery globale
celery = make_celery()

if __name__ == '__main__':
    celery.start()
