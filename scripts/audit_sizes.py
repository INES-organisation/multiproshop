"""Lecture seule : produits en ligne dont les tailles méritent un guide ou une précision.

  docker exec multiproshop-web python scripts/audit_sizes.py

Liste 1) les produits qui reçoivent maintenant un guide (bagues, chaussures) ; 2) les produits à tailles
numériques sans guide (à vérifier : unité inconnue) ; 3) les vêtements S-XXL dont la description n'a ni
tableau ni image de guide des tailles (« size chart »).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402

app = create_app(os.environ.get('FLASK_ENV') or 'production')
LETTER = re.compile(r'^(\d?x{0,3}[sml]|xxs|xs|\d?xl|free ?size|one ?size)$', re.I)
CHART = re.compile(r'<table|size ?chart|guide des tailles|tableau des tailles|size ?guide', re.I)

with app.app_context():
    from models.product import Product
    from utils.size_guide import guide, _number
    guided, numeric, clothes = [], [], []
    for p in Product.query.filter(Product.is_active.is_(True)).order_by(Product.id):
        sizes = sorted({v.size for v in p.variants if v.active and v.size})
        if len(sizes) < 2:
            continue
        cat = (p.category.name_fr or p.category.name) if p.category else ''
        g = guide(p.name, cat, sizes)
        line = f'{p.id}\t{p.name[:70]}\t{cat}\t{", ".join(sizes)[:80]}'
        if g:
            guided.append(f'{g["kind"]}\t{line}')
        elif all(_number(s) is not None for s in sizes):
            numeric.append(line)
        elif any(LETTER.match(s.strip()) for s in sizes) and not CHART.search(p.description or ''):
            clothes.append(line)
    for title, rows in (('GUIDE AJOUTÉ', guided), ('TAILLES NUMÉRIQUES SANS GUIDE', numeric),
                        ('VÊTEMENTS SANS TABLEAU DE TAILLES', clothes)):
        print(f'\n== {title} : {len(rows)}')
        print('\n'.join(rows))
