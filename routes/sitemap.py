"""
Routes pour sitemap.xml et robots.txt
Phase 4 - SEO
"""
from flask import Blueprint, Response, render_template_string, current_app
from extensions import cache
from datetime import datetime
from models.product import Product
from models.category import Category

sitemap_bp = Blueprint('sitemap', __name__)


@sitemap_bp.route('/sitemap.xml')
@cache.cached(timeout=86400)  # 20 000 produits : recalculé une fois par jour
def sitemap():
    """Générer sitemap.xml"""
    
    # URLs statiques
    urls = [
        {
            'loc': '/',
            'lastmod': datetime.utcnow().strftime('%Y-%m-%d'),
            'changefreq': 'daily',
            'priority': '1.0'
        },
        {
            'loc': '/products/',
            'lastmod': datetime.utcnow().strftime('%Y-%m-%d'),
            'changefreq': 'daily',
            'priority': '0.9'
        }
    ]
    
    # Catégories visibles qui ont des produits en ligne, directement ou dans une sous-catégorie
    # active (la page catégorie les affiche) : une page vide n'a rien à faire dans le sitemap.
    parents = {c.id: c.parent_id for c in Category.query.with_entities(Category.id, Category.parent_id)
               .filter(Category.is_active == True)}
    filled = set()
    for (cid,) in Product.query.with_entities(Product.category_id).filter(Product.is_active == True).distinct():
        while cid in parents and cid not in filled:
            filled.add(cid)
            cid = parents[cid]
    categories = Category.query.filter_by(is_active=True, visible=True).all()
    for category in (c for c in categories if c.id in filled):
        urls.append({
            'loc': f'/products/category/{category.id}',
            'lastmod': category.updated_at.strftime('%Y-%m-%d') if getattr(category, 'updated_at', None) else datetime.utcnow().strftime('%Y-%m-%d'),
            'changefreq': 'weekly',
            'priority': '0.8'
        })
    
    # Ajouter les produits actifs
    products = Product.query.with_entities(Product.id, Product.updated_at).filter(Product.is_active == True).all()
    for product in products:
        urls.append({
            'loc': f'/products/{product.id}',
            'lastmod': product.updated_at.strftime('%Y-%m-%d') if product.updated_at else datetime.utcnow().strftime('%Y-%m-%d'),
            'changefreq': 'weekly',
            'priority': '0.7'
        })
    
    # Location multi-loueurs : accueil, catégories et biens en ligne
    from models.rental import CATEGORIES, RentalItem, RentalOwner
    today = datetime.utcnow().strftime('%Y-%m-%d')
    urls.append({'loc': '/location/', 'lastmod': today, 'changefreq': 'weekly', 'priority': '0.8'})
    rentals = RentalItem.query.join(RentalOwner).filter(RentalItem.status == 'en_ligne', RentalOwner.status == 'actif').all()
    for key in CATEGORIES:
        if any(r.category == key for r in rentals):
            urls.append({'loc': f'/location/{key}', 'lastmod': today, 'changefreq': 'weekly', 'priority': '0.7'})
    for r in rentals:
        urls.append({'loc': f'/location/bien/{r.id}-{r.slug}',
                     'lastmod': (r.updated_at or datetime.utcnow()).strftime('%Y-%m-%d'),
                     'changefreq': 'weekly', 'priority': '0.6'})

    # Générer XML
    sitemap_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{% for url in urls %}
    <url>
        <loc>{{ base_url }}{{ url.loc }}</loc>
        <lastmod>{{ url.lastmod }}</lastmod>
        <changefreq>{{ url.changefreq }}</changefreq>
        <priority>{{ url.priority }}</priority>
    </url>
{% endfor %}
</urlset>'''
    
    xml = render_template_string(
        sitemap_xml,
        urls=urls,
        base_url=current_app.config['SITE_URL']
    )
    
    return Response(xml, mimetype='application/xml')


@sitemap_bp.route('/robots.txt')
def robots():
    """Générer robots.txt"""
    
    robots_txt = f"""User-agent: *
Allow: /
Disallow: /admin/
Disallow: /user/
Disallow: /cart/
Disallow: /api/
Disallow: /search

Sitemap: {current_app.config['SITE_URL']}/sitemap.xml
"""
    
    return Response(robots_txt, mimetype='text/plain')
