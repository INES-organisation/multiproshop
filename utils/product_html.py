"""HTML des descriptions produit (CJ ou rédigées) affiché sur la fiche client : balises sûres seulement,
images en https conservées (tableaux des tailles, photos de détail), scripts et styles retirés."""
import re
from html import escape
from html.parser import HTMLParser

ALLOWED = {'p', 'ul', 'ol', 'li', 'h2', 'h3', 'h4', 'h5', 'strong', 'b', 'em', 'i', 'u', 'br', 'div', 'span',
           'table', 'thead', 'tbody', 'tr', 'td', 'th', 'img', 'figure', 'figcaption', 'blockquote'}
VOID = {'br', 'img'}
SKIP = {'script', 'style', 'iframe', 'object', 'embed', 'noscript', 'svg', 'head', 'title'}


def _safe_src(src):
    src = (src or '').strip()
    if src.startswith('//'):
        src = 'https:' + src
    return src if re.match(r'^https?://[^\s"\'<>]+$', src) else None


class _Clean(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.images = [], 0, []

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
            return
        if self.skip or tag not in ALLOWED:
            return
        if tag == 'img':
            a = dict(attrs)
            src = _safe_src(a.get('src') or a.get('data-src'))
            if src:
                self.images.append(src)
                self.out.append(f'<img src="{escape(src)}" alt="{escape(a.get("alt") or "", quote=True)}" loading="lazy" decoding="async">')
            return
        if tag in ('td', 'th'):
            span = dict(attrs).get('colspan')
            if span and span.isdigit():
                self.out.append(f'<{tag} colspan="{span}">')
                return
        self.out.append(f'<{tag}>')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(self.skip - 1, 0)
            return
        if not self.skip and tag in ALLOWED and tag not in VOID:
            self.out.append(f'</{tag}>')

    def handle_data(self, data):
        if not self.skip:
            self.out.append(escape(data, quote=False))


def _parse(html):
    p = _Clean()
    p.feed(html or '')
    p.close()
    return p


def clean_description(html):
    """HTML sûr à afficher (balises non fermées : le navigateur les referme dans le conteneur)"""
    return ''.join(_parse(html).out).strip()


def description_images(html):
    """Adresses des images d'une description, dans l'ordre, sans doublon"""
    seen = set()
    return [s for s in _parse(html).images if not (s in seen or seen.add(s))]


def plain_intro(html, limit=300):
    text = re.sub(r'<(br|/p|/li|/h\d|/tr|/div)[^>]*>', ' ', html or '', flags=re.I)
    text = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', text, flags=re.I | re.S)
    text = re.sub(r'<[^>]+>', ' ', text)
    from html import unescape
    text = re.sub(r'\s+', ' ', unescape(text)).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(' ', 1)[0]
    return cut.rstrip(',;:') + '…'


def weight_label(value):
    """Poids CJ (grammes, parfois une fourchette « 120-150 ») lisible : « 120 g », « 1,2 kg »"""
    value = (str(value or '')).strip()
    if not value or value in ('0', '0.0'):
        return ''
    nums = re.findall(r'\d+(?:\.\d+)?', value)
    if not nums or re.search(r'[a-zA-Z]', value):
        return value
    def one(n):
        g = float(n)
        return (f'{g / 1000:.2f}'.rstrip('0').rstrip('.').replace('.', ',') + ' kg') if g >= 1000 else f'{g:g} g'.replace('.', ',')
    return ' à '.join(one(n) for n in nums[:2])


def first_paragraph(html):
    """Début de la description jusqu'au premier titre ou liste (accroche affichée près du prix)"""
    html = html or ''
    m = re.search(r'<(h[1-6]|ul|ol|table)\b', html, flags=re.I)
    head = html[:m.start()] if m else html
    return head if plain_intro(head, 40) else html
