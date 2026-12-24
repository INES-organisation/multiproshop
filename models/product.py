from extensions import db
from datetime import datetime
from .video import Video
import json

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    
    # Informations de base
    name = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(250), unique=True, nullable=False)
    sku = db.Column(db.String(50), unique=True, nullable=True)  # Référence unique
    description = db.Column(db.Text, nullable=True)
    short_description = db.Column(db.String(500), nullable=True)
    
    # Prix et stock
    price = db.Column(db.Float, nullable=False)
    compare_price = db.Column(db.Float, nullable=True)  # Prix barré
    cost_price = db.Column(db.Float, nullable=True)  # Prix de revient
    stock = db.Column(db.Integer, nullable=False, default=0)
    low_stock_threshold = db.Column(db.Integer, default=5)  # Alerte stock bas
    
    # Images (stockage JSON des URLs)
    image_url = db.Column(db.String(1000), nullable=True)  # Image principale
    images = db.Column(db.Text, nullable=True)  # JSON array des images supplémentaires
    
    # Catégorisation
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    brand = db.Column(db.String(100), nullable=True)
    tags = db.Column(db.Text, nullable=True)  # JSON array des tags
    
    # Caractéristiques physiques
    weight = db.Column(db.Float, nullable=True)  # Poids en kg
    length = db.Column(db.Float, nullable=True)  # Longueur en cm
    width = db.Column(db.Float, nullable=True)   # Largeur en cm
    height = db.Column(db.Float, nullable=True)  # Hauteur en cm
    
    # Caractéristiques techniques (JSON)
    specifications = db.Column(db.Text, nullable=True)  # JSON des specs
    
    # SEO
    meta_title = db.Column(db.String(200), nullable=True)
    meta_description = db.Column(db.String(500), nullable=True)
    meta_keywords = db.Column(db.String(500), nullable=True)
    
    # Statut et visibilité
    is_active = db.Column(db.Boolean, default=True)  # Publié/Brouillon
    is_featured = db.Column(db.Boolean, default=False)  # Produit mis en avant
    is_new = db.Column(db.Boolean, default=False)  # Nouveau produit
    is_on_sale = db.Column(db.Boolean, default=False)  # En promotion
    
    # Statistiques
    views_count = db.Column(db.Integer, default=0)  # Nombre de vues
    sales_count = db.Column(db.Integer, default=0)  # Nombre de ventes
    rating_average = db.Column(db.Float, default=0.0)  # Note moyenne
    rating_count = db.Column(db.Integer, default=0)  # Nombre d'avis
    
    # Champs CJ Dropshipping
    cj_pid = db.Column(db.String(255), unique=True, nullable=True)  # Product ID CJ
    suggested_price = db.Column(db.Float, nullable=True)  # Prix suggéré par CJ
    product_weight = db.Column(db.String(50), nullable=True)  # Poids produit CJ
    material = db.Column(db.String(255), nullable=True)  # Matériau
    published = db.Column(db.Boolean, default=False)  # Publié sur le magasin
    synced_at = db.Column(db.DateTime, nullable=True)  # Dernière synchronisation CJ
    cj_raw_data = db.Column(db.Text, nullable=True)  # Données brutes CJ (JSON) pour audit
    cj_last_sync = db.Column(db.DateTime, nullable=True)  # Dernière sync complète CJ
    stock_checked = db.Column(db.Boolean, default=False)  # True si stock vérifié par API CJ
    # Vitrines (projets) qui affichent ce produit, ex. « tonyalpha,digita » : /api/partner/catalogue?project=<projet>
    size_chart_url = db.Column(db.Text, nullable=True)  # tableau des tailles du fournisseur (image), affiché dans le guide des tailles
    projects = db.Column(db.String(200), nullable=True)
    # Fournisseur qui expédie ce produit (services/providers.py) ; vide = CJ
    provider = db.Column(db.String(30), nullable=True)
    # Réservé à ses boutiques (champ projects) : absent de multiproshop.com (services/mps_visibility.py), et
    # son prix, fixé pour la boutique, n'est jamais remplacé par la grille à la publication.
    storefront_only = db.Column(db.Boolean, default=False, nullable=True)
    
    # Dates
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = db.Column(db.DateTime, nullable=True)
    
    # Relations marketplace
    supplier_id = db.Column(db.Integer, db.ForeignKey('supplier.id'))
    marketplace_id = db.Column(db.Integer, db.ForeignKey('marketplace.id'))
    
    # Relations
    videos = db.relationship('Video', backref='product', lazy=True)
    
    def __repr__(self):
        return f'<Product {self.name}>'
    
    # Méthodes utiles
    def get_images_list(self):
        """Retourne la liste des images supplémentaires"""
        if self.images:
            try:
                return json.loads(self.images)
            except:
                return []
        return []
    
    def set_images_list(self, images_list):
        """Définit la liste des images supplémentaires"""
        self.images = json.dumps(images_list)
    
    def get_tags_list(self):
        """Retourne la liste des tags"""
        if self.tags:
            try:
                return json.loads(self.tags)
            except:
                return []
        return []
    
    def set_tags_list(self, tags_list):
        """Définit la liste des tags"""
        self.tags = json.dumps(tags_list)
    
    def get_specifications_dict(self):
        """Retourne le dictionnaire des spécifications"""
        if self.specifications:
            try:
                return json.loads(self.specifications)
            except:
                return {}
        return {}
    
    def get_specifications(self):
        """Alias pour get_specifications_dict() - compatibilité template"""
        return self.get_specifications_dict()
    
    def set_specifications_dict(self, specs_dict):
        """Définit le dictionnaire des spécifications"""
        self.specifications = json.dumps(specs_dict)
    
    def get_discount_percentage(self):
        """Calcule le pourcentage de réduction"""
        if self.compare_price and self.compare_price > self.price:
            return int(((self.compare_price - self.price) / self.compare_price) * 100)
        return 0
    
    def is_in_stock(self):
        """Vérifie si le produit est en stock"""
        return self.stock > 0
    
    def is_low_stock(self):
        """Vérifie si le stock est bas"""
        return 0 < self.stock <= self.low_stock_threshold
    
    def get_final_price(self):
        """Retourne le prix final (avec réduction si applicable)"""
        return self.price
    
    def increment_views(self):
        """Incrémente le compteur de vues"""
        self.views_count += 1
        db.session.commit()
    
    def increment_sales(self, quantity=1):
        """Incrémente le compteur de ventes"""
        self.sales_count += quantity
        db.session.commit()
    
    def reduce_stock(self, quantity):
        """Réduit le stock"""
        if self.stock >= quantity:
            self.stock -= quantity
            return True
        return False
    
    def increase_stock(self, quantity):
        """Augmente le stock"""
        self.stock += quantity
    
    @property
    def price_range(self):
        """(prix mini, prix maxi) des variantes actives qu'on peut acheter (toutes si aucune), ou (prix, prix)
        sans variante. Achetable = même règle que le panier : stock de la variante, sinon celui du produit.
        ponytail: une à deux requêtes par produit et par appel ; suffit pour une page de 24 à 60 cartes."""
        from models.product_variant import ProductVariant
        base = db.session.query(db.func.min(ProductVariant.price), db.func.max(ProductVariant.price)).filter(
            ProductVariant.product_id == self.id, ProductVariant.active == True,  # noqa: E712
            ProductVariant.price > 0)
        lo, hi = base.one() if (self.stock or 0) > 0 else base.filter(ProductVariant.stock > 0).one()
        if not lo:
            lo, hi = base.one()
        return (lo, hi) if lo else (self.price, self.price)

    @property
    def has_price_range(self):
        """Variantes à des prix différents : le prix affiché est un « à partir de »"""
        lo, hi = self.price_range
        return hi > lo

    @property
    def price_from(self):
        """Prix « à partir de » : celui de la variante la moins chère"""
        return self.price_range[0]

    def calculate_total_stock_from_variants(self):
        """Calcule le stock total depuis les variantes"""
        from models.product_variant import ProductVariant
        variants = ProductVariant.query.filter_by(product_id=self.id).all()
        
        if variants:
            # Les variantes désactivées (trompeuses, retirées) ne comptent pas dans le stock vendable
            total = sum(v.stock for v in variants if v.stock and v.active)
            return total
        return self.stock
    
    def margin_info(self):
        """Coût et marge sur les variantes actives : chaque variante comparée à son propre coût CJ
        (et non le prix le plus bas au coût le plus haut). {'cost': (min, max), 'margin': (min, max)}
        ou None si aucun coût n'est connu."""
        from models.product_variant import ProductVariant
        from models.cart import cost_price
        pairs = []
        variants = ProductVariant.query.filter_by(product_id=self.id, active=True).all()
        for variant in variants:
            cost = cost_price(self, variant)
            sell = variant.price or self.price
            if cost and sell:
                pairs.append((cost, round(sell - cost, 2)))
        if not variants and self.cost_price and self.price:
            pairs.append((self.cost_price, round(self.price - self.cost_price, 2)))
        if not pairs:
            return None
        costs, margins = [c for c, _ in pairs], [m for _, m in pairs]
        return {'cost': (min(costs), max(costs)), 'margin': (min(margins), max(margins)),
                'margin_pct': round(min(margins) / (self.price or 1) * 100)}

    def update_stock_from_variants(self):
        """Met à jour le stock principal depuis les variantes"""
        new_stock = self.calculate_total_stock_from_variants()
        # Variantes toutes à 0 : stock inconnu (CJ ne le donnait pas), pas une rupture.
        # La sync de stock produit, elle, lit le vrai stock et met 0 quand il l'est.
        if new_stock == 0:
            return False
        if new_stock != self.stock:
            self.stock = new_stock
            return True
        return False
    
    @property
    def public_reviews(self):
        """Avis affichés : approuvés et déposés sur le site. Les avis importés de CJ (laissés
        sur d'autres boutiques) ne sont pas présentés comme des avis de nos clients."""
        from models.product_review import ProductReview
        return ProductReview.query.filter(
            ProductReview.product_id == self.id,
            ProductReview.is_approved == True,
            ProductReview.cj_review_id.is_(None),
        )

    @property
    def latest_reviews(self):
        from models.product_review import ProductReview
        return self.public_reviews.order_by(ProductReview.created_at.desc()).limit(10).all()

    @property
    def average_rating(self):
        """Calcule la note moyenne des avis affichés"""
        reviews = self.public_reviews.all()
        if not reviews:
            return 0
        return round(sum(r.rating for r in reviews) / len(reviews), 1)
    
    @property
    def reviews_count(self):
        """Compte le nombre d'avis affichés"""
        return self.public_reviews.count()
