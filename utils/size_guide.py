"""
Guide des tailles des fiches produit : convertit les tailles des fournisseurs (souvent américaines)
en repères que le client comprend.

- Bagues (« Size 7 » à « 12 » chez CJ = tailles US) : taille française (tour de doigt en mm), diamètre
  intérieur, et la taille US à côté. Le bouton « 7 » devient « 54 (US 7) ».
- Chaussures : pointures EU (adulte et enfant) ou US avec la correspondance EU / US homme / US femme / UK et
  la longueur du pied.
- Pantalons en tailles W (29 à 44, en pouces) : taille française (W + 10) et tour de taille en cm.
- Gants (EN 420, tailles 6 à 12) : lettre et tour de main. Perruques et extensions : pouces convertis en cm.
- Une même taille écrite deux fois par le fournisseur (« 10 » et « Size10 ») ne fait qu'un choix.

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
_PANTS = re.compile(r'\b(pantalons?|jeans?|pants|trousers|shorts?|bermudas?|chinos?|joggings?)\b', re.I)
_GLOVE = re.compile(r'\b(gants?|gloves?)\b', re.I)
_HAIR = re.compile(r'\b(perruques?|wigs?|extensions?|m[èe]ches?|tissages?|hair|cheveux)\b', re.I)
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
    eu = all(16 <= n <= 49 for n in nums) and max(nums) >= 17
    if not eu and not all(3 <= n <= 14 for n in nums):
        return None
    table = {row[0]: row for row in _SHOES}
    rows, labels = [], {}
    if eu:
        for raw, n in sizes:
            row = table.get(int(n)) if n == int(n) else None
            # Pointure hors tableau (enfant) : longueur du pied seule, d'après la règle EU = 1,5 x (pied + 1,5 cm)
            foot = _fmt(round((n / 1.5 - 1.5) * 2) / 2)
            rows.append([_fmt(n)] + (list(row[1:]) if row else ['—', '—', '—', foot]))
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


_GLOVES = {6: ('XS', 15.2), 7: ('S', 17.8), 8: ('M', 20.3), 9: ('L', 22.9), 10: ('XL', 25.4), 11: ('XXL', 27.9),
           12: ('3XL', 30.5)}


def _gloves(sizes):
    if not all(n in _GLOVES for _, n in sizes):
        return None
    rows, labels = [], {}
    for raw, n in sizes:
        letter, cm = _GLOVES[int(n)]
        labels[raw] = f'{_fmt(n)} ({letter})'
        rows.append([_fmt(n), letter, f'{cm:.1f}'.replace('.', ',')])
    return {'kind': 'gant', 'title': 'Guide des tailles de gants',
            'intro': 'La taille de gant (norme EN 420) correspond au tour de main, mesuré au niveau des jointures, '
                     'sans le pouce.',
            'columns': ['Taille', 'Lettre', 'Tour de main (cm)'],
            'rows': rows,
            'tip': 'Pour mesurer : entourez la paume avec un mètre ruban, sous les doigts et sans le pouce, main à '
                   'plat. Entre deux tailles, prenez la plus grande.',
            'dim_label': 'Taille', 'labels': labels}


def _hair(sizes):
    if not all(6 <= n <= 40 for _, n in sizes):
        return None
    rows, labels = [], {}
    for raw, n in sizes:
        cm = round(n * 2.54)
        labels[raw] = f'{cm} cm ({_fmt(n)}")'
        rows.append([f'{cm} cm', f'{_fmt(n)} pouces'])
    return {'kind': 'longueur', 'title': 'Longueurs en centimètres',
            'intro': 'Le fabricant indique la longueur des cheveux en pouces (1 pouce = 2,54 cm), mesurée cheveux '
                     'tendus : bouclés ou ondulés, ils paraissent plus courts.',
            'columns': ['Longueur', 'Pouces'], 'rows': rows,
            'tip': 'Repères sur une personne de taille moyenne : 30 cm aux épaules, 40 cm sous les omoplates, '
                   '50 cm au milieu du dos, 60 cm à la taille.',
            'dim_label': 'Longueur', 'labels': labels}


def _pants(sizes):
    if not all(24 <= n <= 46 and n == int(n) for _, n in sizes):
        return None
    rows, labels = [], {}
    for raw, n in sizes:
        fr = int(n) + 10
        labels[raw] = f'{fr} (W{int(n)})'
        rows.append([str(fr), f'W{int(n)}', f'{round(n * 2.54)}'])
    return {'kind': 'pantalon', 'title': 'Guide des tailles de pantalon',
            'intro': 'Le fabricant indique le tour de taille en pouces (W, comme pour les jeans). La taille '
                     'française correspondante est à côté, à titre indicatif.',
            'columns': ['Taille FR', 'Taille US (W)', 'Tour de taille (cm)'], 'rows': rows,
            'tip': "Pour choisir : mesurez votre tour de taille à l'endroit où vous portez le pantalon, ou "
                   "comparez avec un pantalon qui vous va. Coupe asiatique : entre deux tailles, prenez la plus "
                   'grande.',
            'dim_label': 'Taille (FR)', 'labels': labels}


# Variantes « taille » qui sont en fait des types de prise (chargeurs, appareils électriques chez CJ)
_PLUGS = {
    'EU': ('Europe (France, La Réunion, Belgique…)', '2 broches rondes (types C, E, F)'),
    'UK': ('Royaume-Uni, Irlande, Maurice', '3 broches rectangulaires (type G)'),
    'US': ('États-Unis, Canada, Japon', '2 broches plates (types A, B)'),
    'AU': ('Australie, Nouvelle-Zélande, Chine', '2 broches plates en V (type I)'),
    'USB': ('Partout', 'Sans prise murale : câble USB à brancher sur un chargeur, un ordinateur ou une batterie'),
}
_PLUG_SHORT = {'EU': 'France, Europe', 'UK': 'Royaume-Uni', 'US': 'États-Unis, Canada', 'AU': 'Australie',
               'USB': 'câble USB, sans prise'}
_PLUG_WORD = re.compile(r'[\s_-]*(plug|prise)[\s_-]*', re.I)


def _plug(raw):
    return _PLUG_WORD.sub('', raw or '').strip().upper()


def _plugs(sizes):
    codes = {raw: _plug(raw) for raw in sizes}
    order = list(_PLUGS)
    raws = sorted(codes, key=lambda r: order.index(codes[r]))
    return {'kind': 'prise', 'title': 'Guide des prises', 'question': 'quelle prise choisir ?',
            'intro': "Ce ne sont pas des tailles : choisissez la prise du pays où vous utiliserez l'appareil. "
                     'En France et à La Réunion, prenez EU.',
            'columns': ['Prise', 'Pays', 'Forme'],
            'rows': [[codes[r], *_PLUGS[codes[r]]] for r in raws],
            'tip': "Avec une autre prise que EU, il vous faudra un adaptateur de voyage.",
            'dim_label': 'Type de prise',
            'labels': {r: codes[r] + ' – ' + _PLUG_SHORT[codes[r]] for r in raws},
            'canonical': {r: r for r in raws}, 'order': raws}


def guide(name, category='', sizes=()):
    """Guide des tailles du produit, ou None. sizes : valeurs de taille des variantes, telles quelles."""
    plugs = [x for x in dict.fromkeys(sizes) if x and x != '—']
    if len(plugs) >= 2 and all(_plug(x) in _PLUGS for x in plugs):
        return _plugs(plugs)
    parsed = [(s, _number(s)) for s in dict.fromkeys(x for x in sizes if x and x != '—')]
    if len(parsed) < 2 or any(n is None for _, n in parsed):
        return None
    parsed.sort(key=lambda x: x[1])
    text = f'{name or ""} {category or ""}'
    nums = [n for _, n in parsed]
    if _RING.search(text) and not _NOT_RING.search(name or '') and all(3 <= n <= 15 for n in nums):
        return _with_canonical(_ring(parsed), parsed)
    # Le nom d'abord : un pantalon rangé dans « Chaussures et vêtements de travail » reste un pantalon
    for pattern, make in ((_PANTS, _pants), (_SHOE, _shoes), (_GLOVE, _gloves), (_HAIR, _hair)):
        if pattern.search(name or ''):
            return _with_canonical(make(parsed), parsed)
    for pattern, make in ((_SHOE, _shoes), (_GLOVE, _gloves), (_HAIR, _hair)):
        if pattern.search(category or ''):
            return _with_canonical(make(parsed), parsed)
    return None


def _with_canonical(g, parsed):
    """Une taille écrite de deux façons chez le fournisseur (« 10 » et « Size10 ») : un seul choix pour le client.
    canonical : valeur brute -> première valeur brute de même nombre ; une ligne et un libellé par nombre."""
    if not g:
        return g
    first = {}
    for raw, n in parsed:
        first.setdefault(n, raw)
    g['canonical'] = {raw: first[n] for raw, n in parsed}
    keep = {first[n] for n in first}
    order = [raw for raw, _ in parsed]
    g['rows'] = [r for raw, r in zip(order, g['rows']) if raw in keep]
    g['labels'] = {raw: g['labels'][first[n]] for raw, n in parsed if first[n] in g['labels']}
    return g


def apply(ui, name, category=''):
    """Ajoute le guide au sélecteur de variantes (variant_ui) et met les tailles en clair dans ses libellés"""
    if not ui:
        return ui
    dim = next((d for d in ui['dims'] if d['key'] == 'size'), None)
    g = guide(name, category, [v['value'] for v in dim['values']]) if dim else None
    if not g:
        return ui
    canonical = g['canonical']
    for item in ui['variants']:
        item['size'] = canonical.get(item['size'], item['size'])
    merged = {}
    for v in dim['values']:
        key = canonical.get(v['value'], v['value'])
        if key in merged:
            merged[key]['available'] = merged[key]['available'] or v['available']
            merged[key]['image'] = merged[key]['image'] or v['image']
            merged[key]['price'] = merged[key]['price'] if merged[key]['price'] == v['price'] else ''
        else:
            merged[key] = dict(v, value=key)
    dim['values'] = list(merged.values())
    for v in dim['values']:
        v['label'] = g['labels'].get(v['value'], v['label'])
    dim['label'] = g['dim_label']
    from utils.variant_ui import _mode
    dim['mode'] = _mode(dim['values'])
    order = g.get('order')
    dim['values'].sort(key=lambda v: order.index(v['value']) if order and v['value'] in order else _number(v['value']) or 0)
    ui['size_guide'] = {k: g.get(k) for k in ('kind', 'title', 'question', 'intro', 'columns', 'rows', 'tip')}
    return ui
