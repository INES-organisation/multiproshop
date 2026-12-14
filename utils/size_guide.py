"""
Guide des tailles des fiches produit : convertit les tailles des fournisseurs (souvent américaines)
en repères que le client comprend.

- Bagues (« Size 7 » à « 12 » chez CJ = tailles US) : taille française (tour de doigt en mm), diamètre
  intérieur, et la taille US à côté. Le bouton « 7 » devient « 54 (US 7) ».
- Chaussures : pointures EU ou US avec la correspondance EU / US homme / US femme / UK et la longueur du pied.

Le guide n'apparaît que si le produit est bien une bague ou une chaussure (nom ou catégorie) et si ses
tailles sont des nombres plausibles pour ce type : un « ring light » ou un porte-clés ne sont pas des bagues.
Les vêtements (S à XXL) n'ont pas de conversion fiable : leur tableau de mesures vient du fournisseur.
"""
import math
import re

_RING = re.compile(r'\b(bagues?|rings?|anneaux?)\b', re.I)
_NOT_RING = re.compile(r'\b(ring ?lights?|anneau lumineux|key ?rings?|porte-cl[ée]s|ear ?rings?|boucles? d.oreilles?|'
                       r'boxing|spring|o-?rings?|rings? doorbell|sonnette|napkin|serviette|bague de serrage|'
                       r'nose|nez|piercing|anneau de (?:yoga|pilates)|pilates ring|ring fit)\b', re.I)
_SHOE = re.compile(r'\b(chaussures?|baskets?|sneakers?|shoes?|bottes?|bottines?|boots?|sandales?|sandals?|'
                   r'escarpins?|mocassins?|loafers?|chaussons?|slippers?|tongs?|claquettes?|mules?)\b', re.I)
_NUM = re.compile(r'^\D{0,8}?(\d{1,2}(?:[.,]5)?)\s*(?:#|号|码)?\s*$')

# Pointures : EU -> (US homme, US femme, UK, longueur du pied en cm), tableau usuel des fabricants
_SHOES = [(35, '3,5', '5', '2,5', '22'), (36, '4', '6', '3,5', '22,5'), (37, '5', '6,5', '4', '23,5'),
          (38, '6', '7,5', '5', '24'), (39, '6,5', '8', '6', '24,5'), (40, '7', '9', '6,5', '25,5'),
          (41, '8', '9,5', '7', '26'), (42, '8,5', '10,5', '8', '26,5'), (43, '9,5', '11,5', '9', '27,5'),
          (44, '10', '12', '9,5', '28'), (45, '11', '13', '10,5', '29'), (46, '12', '—', '11', '29,5'),
          (47, '12,5', '—', '12', '30'), (48, '13,5', '—', '13', '31')]


def _number(value):
    m = _NUM.match((value or '').strip())
    return float(m.group(1).replace(',', '.')) if m else None


def _fmt(x):
    return ('%g' % x).replace('.', ',')


def ring_fr(us):
    """Taille française d'une bague (tour de doigt en mm) depuis la taille US"""
    return 36.5 + 2.55 * us


def _ring(sizes):
    rows, labels = [], {}
    for raw, us in sizes:
        circ = ring_fr(us)
        fr = int(math.floor(circ + 0.5))
        labels[raw] = f'{fr} (US {_fmt(us)})'
        rows.append([str(fr), _fmt(us), f'{circ:.1f}'.replace('.', ','), f'{circ / math.pi:.1f}'.replace('.', ',')])
    return {'kind': 'bague', 'title': 'Guide des tailles de bague',
            'intro': 'Les tailles du fabricant sont américaines (US). La taille française correspond au tour '
                     'de doigt en millimètres : choisissez la ligne qui correspond à votre doigt.',
            'columns': ['Taille FR', 'Taille US', 'Tour de doigt (mm)', 'Diamètre intérieur (mm)'],
            'rows': rows,
            'tip': "Pour mesurer : entourez la base du doigt avec un fil, marquez-le, puis mesurez la longueur "
                   "en mm. Ou mesurez le diamètre intérieur d'une bague que vous portez déjà. Entre deux tailles, "
                   "prenez la plus grande, surtout pour une bague connectée, plus épaisse qu'une bague classique.",
            'dim_label': 'Taille (FR)', 'labels': labels}


def _shoes(sizes):
    nums = [n for _, n in sizes]
    eu = all(33 <= n <= 49 for n in nums)
    if not eu and not all(3 <= n <= 14 for n in nums):
        return None
    table = {row[0]: row for row in _SHOES}
    rows, labels = [], {}
    if eu:
        for raw, n in sizes:
            row = table.get(int(n)) if n == int(n) else None
            rows.append([_fmt(n)] + (list(row[1:]) if row else ['—'] * 4))
        intro = 'Pointures européennes (EU), comme en France. Correspondances à titre indicatif.'
    else:
        by_us = {row[1]: row for row in _SHOES}
        for raw, n in sizes:
            row = by_us.get(_fmt(n))
            if row:
                labels[raw] = f'{row[0]} (US {_fmt(n)})'
            rows.append([str(row[0]) if row else '—', _fmt(n), row[2] if row else '—', row[3] if row else '—',
                         row[4] if row else '—'])
        intro = ('Les pointures du fabricant sont américaines (US homme). La pointure française (EU) est '
                 'indiquée à côté.')
    return {'kind': 'chaussure', 'title': 'Guide des pointures', 'intro': intro,
            'columns': ['EU (France)', 'US homme', 'US femme', 'UK', 'Longueur du pied (cm)'],
            'rows': rows,
            'tip': 'Pour mesurer : posez le pied à plat sur une feuille, talon contre un mur, et mesurez du mur '
                   "au bout du plus grand orteil. Les modèles d'Asie taillent souvent petit : entre deux "
                   'pointures, prenez la plus grande.',
            'dim_label': 'Pointure (EU)' if labels or eu else 'Pointure', 'labels': labels}


def guide(name, category='', sizes=()):
    """Guide des tailles du produit, ou None. sizes : valeurs de taille des variantes, telles quelles."""
    parsed = [(s, _number(s)) for s in dict.fromkeys(x for x in sizes if x and x != '—')]
    if len(parsed) < 2 or any(n is None for _, n in parsed):
        return None
    text = f'{name or ""} {category or ""}'
    nums = [n for _, n in parsed]
    if _RING.search(text) and not _NOT_RING.search(name or '') and all(3 <= n <= 15 for n in nums):
        return _ring(parsed)
    if _SHOE.search(text):
        return _shoes(parsed)
    return None


def apply(ui, name, category=''):
    """Ajoute le guide au sélecteur de variantes (variant_ui) et met les tailles en clair dans ses libellés"""
    if not ui:
        return ui
    dim = next((d for d in ui['dims'] if d['key'] == 'size'), None)
    g = guide(name, category, [v['value'] for v in dim['values']]) if dim else None
    if not g:
        return ui
    for v in dim['values']:
        v['label'] = g['labels'].get(v['value'], v['label'])
    dim['label'] = g['dim_label']
    dim['values'].sort(key=lambda v: _number(v['value']) or 0)
    ui['size_guide'] = {k: g[k] for k in ('kind', 'title', 'intro', 'columns', 'rows', 'tip')}
    return ui
