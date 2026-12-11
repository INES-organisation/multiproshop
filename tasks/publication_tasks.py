"""Mise en ligne d'un produit CJ après rédaction de sa fiche en français par Claude (via INES)"""
from celery_app import celery
from app import app


@celery.task(name='tasks.publication_tasks.write_and_publish')
def write_and_publish(product_id, attempt=0):
    with app.app_context():
        from services.publication import write_and_publish as run
        return run(product_id, attempt)


@celery.task(name='tasks.publication_tasks.write_copy')
def write_copy(product_id):
    with app.app_context():
        from services.publication import write_copy as run
        return run(product_id)
