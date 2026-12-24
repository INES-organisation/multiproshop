"""Produits réservés à leurs boutiques : invisibles sur multiproshop.com.

Un produit `storefront_only` ne se vend que sur les boutiques de son champ « Vitrines » (API partenaire),
à un prix fixé pour elles. Sur le site MultiProShop lui-même (accueil, catalogue, fiche, recherche, panier,
plan du site), toute requête ORM qui lit des produits l'écarte, grâce à un critère ajouté à chaque SELECT
pendant une requête web servie par un des blueprints publics. L'admin, l'API partenaire et les tâches de
fond voient tous les produits.
"""
from flask import has_request_context, request
from sqlalchemy import event
from sqlalchemy.orm import Session, with_loader_criteria

PUBLIC_BLUEPRINTS = {'main', 'products', 'search', 'cart', 'sitemap', 'marketplace'}


def on_public_site():
    return has_request_context() and request.blueprint in PUBLIC_BLUEPRINTS


def _hide_storefront_only(state):
    if not state.is_select or not on_public_site():
        return
    from models.product import Product
    state.statement = state.statement.options(
        with_loader_criteria(Product, Product.storefront_only.isnot(True), include_aliases=True))


def install():
    if not event.contains(Session, 'do_orm_execute', _hide_storefront_only):
        event.listen(Session, 'do_orm_execute', _hide_storefront_only)
