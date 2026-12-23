"""Build the static site fabriture.com from the approved prototype artboards (gen/proto/*.dc.html).
Output: ../docs-less root (index.html, roboty/, ...). Run: python3 gen/build.py"""
import re, json, os, shutil, html, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mebli as MB
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, 'gen'); P = os.path.join(G, 'proto')
OUT = os.path.join(ROOT, 'docs')
DOMAIN = 'https://fabriture.com'
CFG = json.load(open(os.path.join(G, 'config.json')))
BLOB = json.load(open(os.path.join(G, 'blobmap.json')))   # upload id -> img/works/oNN-key.jpg

PAGES = {'Main.dc.html': '/', 'Works.dc.html': '/roboty/', 'About.dc.html': '/pro-nas/',
         'Apps.dc.html': '/zastosunky/', 'Privacy.dc.html': '/pryvatnist/'}
SERVICES = json.load(open(os.path.join(G, 'services.json')))
for s in SERVICES: PAGES[s['proto']] = '/' + s['slug'] + '/'

def read(n): return open(os.path.join(P, n), encoding='utf-8').read()
def body(src):
    b = src[src.find('<x-dc>') + 6: src.find('</x-dc>')]
    return re.sub(r'<helmet>.*?</helmet>', '', b, flags=re.S).strip()

def works_data():
    s = read('Works.dc.html')
    out = []
    for i, t, ty, f in re.findall(r"\{id:'(o\d+)',t:'([^']*)',types:'([^']*)',frames:\[([^\]]*)\]\}", s):
        fr = ['/' + BLOB[b] for b in re.findall(r"/_blob/([0-9a-f]+)", f)]
        # t = Ivan's own object name, used only to pick works for a service page; the site shows c, furniture types only
        out.append({'id': i, 't': t, 'types': ty, 'c': ty[0].upper() + ty[1:], 'frames': fr})
    return out
WORKS = works_data()
def small(u): return u.replace('.jpg', '-s.jpg')

def fix_links(h):
    for k, v in PAGES.items():
        h = h.replace(f'href="{k}#', f'href="{v}#').replace(f'href="{k}"', f'href="{v}"')
    h = h.replace('href="#how"', 'href="/#how"').replace('href="#top"', 'href="/"')
    h = re.sub(r'/_blob/4bca0aafd5ceba6ee59246ac0d2f3b01', '/img/logo.svg', h)
    h = re.sub(r'/_blob/([0-9a-f]+)', lambda m: '/' + BLOB.get(m.group(1), m.group(0)), h)
    h = re.sub(r'<a href="#contacts"([^>]*)>Написати в Instagram</a>', r'<a href="https://www.instagram.com/fabriture_lviv/" target="_blank" rel="noopener"\1>Написати в Instagram</a>', h)
    return h

SERV_ROW = None
def contacts_fix(h, active=None):
    """Phone/messenger links from config; 'What we do' row before the privacy link."""
    c = CFG
    if not c.get('phone'):
        h = re.sub(r'<div style="[^"]*"><span style="[^"]*"><svg[^>]*>(?:(?!</svg>).)*</svg></span><span style="[^"]*"><span style="[^"]*">Телефон</span>.*?</span></span></div>\s*', '', h, flags=re.S)
    else:
        h = h.replace('+380 00 000 00 00', c['phone'])
    for name in ('Telegram', 'Viber', 'WhatsApp'):
        url = c.get(name.lower())
        pat = re.compile(r'<a href="#contacts"([^>]*)>(<svg.*?</svg>)' + name + r'</a>\s*', re.S)
        h = pat.sub((lambda m, u=url, n=name: f'<a href="{u}" target="_blank" rel="noopener"{m.group(1)}>{m.group(2)}{n}</a>\n') if url else '', h)
    h = re.sub(r'<div style="max-width: 900px; text-align: center; font-size: 15px; line-height: 2[^"]*">.*?</div>\n', '', h, flags=re.S)
    links = ' <span class="sep">·</span> '.join(
        f'<a href="/{s["slug"]}/"{" aria-current=\"page\"" if s["slug"] == active else ""}>{s["menu"]}</a>' for s in SERVICES)
    row = f'<nav class="services-row" aria-label="Що ми робимо"><span>Що ми робимо:</span> {links}</nav>\n'
    i = h.find('<a href="Privacy.dc.html"')
    if i < 0: i = h.find('<a href="/pryvatnist/"')
    return h[:i] + row + h[i:]

def circle(w, big=False):
    return (f'<a href="/roboty/#{w["id"]}" class="svc-work"><img src="{small(w["frames"][0])}" alt="{html.escape(w["c"])}" loading="lazy" '
            f'style="width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 50%; border: 1px solid #1E1E1E; box-sizing: border-box">'
            f'<span>{html.escape(w["c"])}</span></a>')

# ---------- page builders ----------
def page_main():
    h = body(read('Main.dc.html'))
    a = h.find('<sc-for list="{{works}}"'); b = h.find('</sc-for>', a) + 9
    tpl = h[a:b]; inner = tpl[tpl.find('>') + 1: tpl.rfind('</sc-for>')]
    circles = ''.join(inner.replace('href="Works.dc.html"', 'href="/roboty/" data-pick')
                      .replace('src="{{w.img}}"', 'src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" loading="lazy"')
                      .replace('alt="{{w.t}}"', 'alt=""') for _ in range(5))
    h = h[:a] + circles + h[b:]
    js = read('Main.dc.html'); js = js[js.find('steps: ['):]
    steps = re.findall(r"\{n:'(\d)',i1:(\w+),i2:(\w+),i3:(\w+),i4:(\w+),i5:(\w+),t:'([^']*)',s:'([^']*)'\}", js)
    a = h.find('<sc-for list="{{steps}}"'); b = h.find('</sc-for>', a) + 9
    tpl = h[a:b]; inner = tpl[tpl.find('>') + 1: tpl.rfind('</sc-for>')]
    out = ''
    for n, *ic, t, s in steps:
        x = inner.replace('{{st.n}}', n).replace('{{st.t}}', t).replace('{{st.s}}', s)
        for k in range(5):
            x = re.sub(r'<sc-if value="\{\{st\.i%d\}\}">(.*?)</sc-if>' % (k + 1), (lambda m, on=ic[k] == 'true': m.group(1) if on else ''), x, flags=re.S)
        out += x
    h = h[:a] + out + h[b:]
    pool = [{'id': w['id'], 't': w['c'], 'img': small(w['frames'][0])} for w in WORKS[:12]]
    i = h.find('>MebliBook<'); h = h[:i] + h[i:].replace('href="Apps.dc.html"', 'href="/mebli/"', 1)
    script = '<script>window.FAB_POOL=' + json.dumps(pool, ensure_ascii=False) + ';</script>'
    return h, script

def page_works():
    h = body(read('Works.dc.html'))
    a = h.find('<sc-for list="{{items}}"'); b = h.find('</sc-for>', a) + 9
    tpl = h[a:b]; inner = tpl[tpl.find('>') + 1: tpl.rfind('</sc-for>')]
    items = ''
    TYPES_LINE = '<span style="font-size: 15px; font-weight: 500; color: #6F5A44">{{w.types}}</span>'
    assert TYPES_LINE in inner
    for k, w in enumerate(WORKS):
        x = (inner.replace('onClick="{{w.open}}"', f'data-open="{w["id"]}"' + (' class="more-item" hidden' if k >= 12 else ''))
             .replace(TYPES_LINE, '').replace('{{w.t}}', html.escape(w['c']))
             .replace('src="{{w.img}}"', f'src="{small(w["frames"][0])}" loading="lazy"'))
        items += x
    h = h[:a] + items + h[b:]
    h = re.sub(r'<sc-if value="\{\{more\}\}"[^>]*>(.*?)</sc-if>', lambda m: m.group(1), h, flags=re.S)
    h = h.replace('onClick="{{showAll}}"', 'id="show-all"').replace('{{moreLabel}}', f'Показати всі роботи ({len(WORKS)})')
    # dialog: keep markup as a hidden template driven by site.js
    a = h.find('<sc-if value="{{isOpen}}"'); b = h.find('</sc-if>\n\n</div>', a)
    dlg = h[a:b + 8]
    dlg = dlg[dlg.find('>') + 1: dlg.rfind('</sc-if>')]
    dlg = dlg.replace('role="dialog"', 'role="dialog" id="album" hidden', 1)
    dlg = dlg.replace('{{album.title}}', '').replace('{{album.place}}', '').replace('{{album.counter}}', '')
    dlg = re.sub(r'<span([^>]*)></span><span([^>]*)></span></div>', r'<span\1 data-a="title"></span><span\2 data-a="place"></span></div>', dlg, count=1)
    dlg = re.sub(r'<div([^>]*)><span([^>]*)></span>\s*<button', r'<div\1><span\2 data-a="counter"></span>\n<button', dlg, count=1)
    dlg = dlg.replace('onClick="{{close}}"', 'data-a="close"').replace('onClick="{{album.prev}}"', 'data-a="prev"').replace('onClick="{{album.next}}"', 'data-a="next"')
    dlg = re.sub(r'<sc-if value="\{\{album\.multi\}\}"[^>]*>(.*?)</sc-if>', r'\1', dlg, flags=re.S)
    dlg = re.sub(r'src="\{\{album\.img\}\}" alt="[^"]*"', 'src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="" data-a="img"', dlg)
    t0 = dlg.find('<sc-for list="{{album.thumbs}}"'); t1 = dlg.find('</sc-for>', t0) + 9
    th = dlg[t0:t1]; th = th[th.find('>') + 1: th.rfind('</sc-for>')]
    dlg = dlg[:t0] + '<template data-a="thumb">' + th.replace('onClick="{{th.pick}}"', '').replace('src="{{th.img}}"', 'src=""').replace('style="{{th.st}}"', 'style="width: 72px; height: 72px; object-fit: cover; border-radius: 8px"') + '</template>' + dlg[t1:]
    dlg = re.sub(r'<div([^>]*)>(\s*)<template', r'<div\1 data-a="thumbs">\2<template', dlg, count=1)
    h = h[:a] + dlg + h[b + 8:]
    data = {w['id']: {'t': w['c'], 'f': w['frames']} for w in WORKS}
    return h, '<script>window.FAB_WORKS=' + json.dumps(data, ensure_ascii=False) + ';</script>'

def page_service(s):
    h = body(read('Kitchens.dc.html'))
    h = h.replace('Кухні на замовлення у Львові</h1>', s['h1'] + '</h1>')
    h = re.sub(r'(<h1[^>]*>.*?</h1>\s*<p[^>]*>).*?(</p>)', lambda m: m.group(1) + s['lead'] + m.group(2), h, count=1, flags=re.S)
    cards = re.findall(r'<div style="font-size: 20px; font-weight: 800">.*?</div><div style="font-size: 16px; line-height: 1.55; color: #F6EFE6">.*?</div>', h)
    for old, (t, d) in zip(cards, s['cards'] + [['Від заміру до монтажу', 'Замір, проєкт, виготовлення, доставка й встановлення — все робимо самі.']]):
        h = h.replace(old, f'<div style="font-size: 20px; font-weight: 800">{t}</div><div style="font-size: 16px; line-height: 1.55; color: #F6EFE6">{d}</div>', 1)
    h = h.replace('>Наші кухні</h2>', '>' + s['works_h'] + '</h2>')
    ws = [w for w in WORKS if any(k in w['types'] for k in s.get('match', [])) or w['t'] in s.get('names', [])][:8]
    g0 = h.find('<a href="Works.dc.html#'); g1 = h.rfind('</a>', 0, h.find('</div></section>', g0)) + 4
    h = h[:g0] + ''.join(circle(w) for w in ws) + h[g1:]
    return h, '', len(ws)

# ---------- shell ----------
FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
def shell(path, title, desc, inner, extra='', ld=''):
    url = DOMAIN + path
    an = CFG.get('cf_analytics_token')
    analytics = f"<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{\"token\": \"{an}\"}}'></script>" if an else ''
    return f'''<!doctype html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Fabriture"><meta property="og:locale" content="uk_UA">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/{'home-og.jpg' if path == '/' else 'og-image.jpg'}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="96x96" href="/favicon-96.png"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#F6EFE6">
{FONT}
<link rel="stylesheet" href="/site.css">
{ld}
</head>
<body>
{inner}
{extra}
<script src="/site.js" defer></script>
{analytics}
</body>
</html>
'''

SEO = {'/': ('Меблі на замовлення у Львові — Fabriture', 'Кухні, шафи, гардеробні та меблі для комерційних просторів. Проєктуємо в 3D, виготовляємо у власному цеху й монтуємо. 150+ об\'єктів.'),
       '/roboty/': ('Наші роботи — меблі на замовлення · Fabriture', 'Кухні, шафи й гардеробні, які ми зробили для квартир, будинків і комерційних просторів у Львові та області.'),
       '/pro-nas/': ('Про нас — Fabriture, меблі на замовлення у Львові', 'Майстерня меблів на замовлення у Львові: 6+ років досвіду, 150+ об\'єктів, 12+ комерційних просторів. Інші міста — онлайн.'),
       '/zastosunky/': ('Застосунки для майстрів — Fabriture', 'MebliBook, VoltBook і HydraBook — прості застосунки для меблярів, електриків і сантехніків від майстерні Fabriture.'),
       '/pryvatnist/': ('Політика конфіденційності — Fabriture', 'Які дані ми отримуємо і як їх використовуємо.')}

def ld_home():
    """What Google (and its AI overview) should know about the firm: one entity, its name, services and pages."""
    org = {'@type': ['FurnitureStore', 'LocalBusiness'], '@id': DOMAIN + '/#fabriture', 'name': 'Fabriture', 'alternateName': ['Фабрітуре', 'Фабритуре', 'Fabriture меблі на замовлення'], 'url': DOMAIN + '/',
           'logo': DOMAIN + '/icon-512.png', 'image': [DOMAIN + '/home-square.jpg', DOMAIN + '/home-og.jpg'], 'email': 'info@fabriture.com', 'description': SEO['/'][1], 'areaServed': ['Львів', 'Львівська область'],
           'address': {'@type': 'PostalAddress', 'addressLocality': 'Львів', 'addressRegion': 'Львівська область', 'addressCountry': 'UA'}, 'sameAs': ['https://www.instagram.com/fabriture_lviv/'],
           'makesOffer': [{'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': s['h1'], 'url': f"{DOMAIN}/{s['slug']}/"}} for s in SERVICES]}
    if CFG.get('phone'): org['telephone'] = CFG['phone']
    site = {'@type': 'WebSite', '@id': DOMAIN + '/#site', 'name': 'Fabriture', 'alternateName': 'fabriture.com', 'url': DOMAIN + '/', 'inLanguage': ['uk', 'en'], 'publisher': {'@id': DOMAIN + '/#fabriture'}}
    # the photo Google may show next to the home page in search
    org['photo'] = {'@type': 'ImageObject', 'url': DOMAIN + '/home-square.jpg', 'width': 1100, 'height': 1100}
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': [site, org]}, ensure_ascii=False) + '</script>'

def _save(path, txt):
    f = os.path.join(OUT, path.strip('/'), 'index.html') if path != '/404' else os.path.join(OUT, '404.html')
    os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf-8').write(txt)

# ---------- languages ----------
# Ukrainian is the source; every other language is a strings file gen/i18n/<lang>.json (UA text -> translation) + a slug map.
LANGS = {'en': {'prefix': '/en', 'locale': 'en_GB', 'switch': 'EN', 'slugs': {
    '/': '/en/', '/roboty/': '/en/works/', '/pro-nas/': '/en/about/', '/zastosunky/': '/en/apps/', '/pryvatnist/': '/en/privacy/',
    '/kukhni/': '/en/kitchens/', '/shafy/': '/en/wardrobes/', '/mebli-dlia-vannoi/': '/en/bathroom-furniture/', '/spalni/': '/en/bedrooms/',
    '/harderobni/': '/en/walk-in-closets/', '/peredpokoi/': '/en/hallways/', '/komertsiini-prostory/': '/en/commercial-spaces/',
    '/stinovi-paneli/': '/en/wall-panels/', '/mebli/': '/en/mebli/', '/povernennia/': '/en/refunds/'}}}
for L in LANGS: LANGS[L]['dict'] = json.load(open(os.path.join(G, 'i18n', L + '.json'), encoding='utf-8'))['strings']
MISSING = set()
SEO.update(MB.SEO)
def part(inner):
    """the common page (header, contacts) with its first section replaced"""
    h = body(read('Privacy.dc.html')); a = h.find('<section style="padding: 88px'); b = h.find('</section>', a) + 10
    return h[:a] + inner + h[b:]
UA_BTN = re.compile(r'<button type="button" style="([^"]*)">UA</button>')
def lang_link(style, href, label, hl):
    return f'<a href="{href}" hreflang="{hl}" lang="{hl}" class="lang-switch" style="{style}; text-decoration: none; display: flex; align-items: center">{label}</a>'

def translate(txt, path, L):
    cfg = LANGS[L]; D = cfg['dict']
    def tr(x):
        k = re.sub(r'\s+', ' ', html.unescape(x)).strip()
        if not k or not re.search('[А-Яа-яІіЇїЄєҐґ]', k): return x
        if k.startswith('Відкрити фото: '): return D['Відкрити фото:'] + ' ' + tr(k[15:])
        if k not in D and k[0].lower() + k[1:] in D:      # work captions: the dictionary has them in lower case
            v = D[k[0].lower() + k[1:]]; x = x.replace(k, v[0].upper() + v[1:]); return x
        if k not in D: MISSING.add(k); return x
        lead = x[:len(x) - len(x.lstrip())]; trail = x[len(x.rstrip()):]
        return lead + html.escape(D[k], quote=False) + trail
    head, _, rest = txt.partition('<body>')
    def scripts_out(t):
        keep = []
        t = re.sub(r'<script.*?</script>', lambda m: keep.append(m.group(0)) or f'\x00{len(keep)-1}\x00', t, flags=re.S)
        return t, keep
    rest, keep = scripts_out(rest)
    rest = re.sub(r'>([^<]+)<', lambda m: '>' + tr(m.group(1)) + '<', rest)
    for i, sc in enumerate(keep):
        m = re.match(r'<script>window\.(FAB_\w+)=(.*);</script>$', sc, flags=re.S)
        if m:
            d = json.loads(m.group(2)); items = d if isinstance(d, list) else d.values()
            for it in items:
                it['t'] = html.unescape(tr(it['t']))
                if it.get('types'): it['types'] = html.unescape(tr(it['types']))
                if 'id' in it and 'img' in it: pass
            sc = f'<script>window.{m.group(1)}=' + json.dumps(d, ensure_ascii=False) + ';</script>'
        rest = rest.replace(f'\x00{i}\x00', sc)
    txt = head + '<body>' + rest
    txt = re.sub(r'(alt|aria-label|content|title)="([^"]*)"', lambda m: f'{m.group(1)}="' + html.escape(html.unescape(tr(m.group(2))), quote=True) + '"', txt)
    txt = re.sub(r'<title>(.*?)</title>', lambda m: '<title>' + tr(m.group(1)) + '</title>', txt)
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', txt, flags=re.S)
    if ld:
        g = json.loads(ld.group(1)); d = g['@graph'][1]; d['description'] = D.get(d['description'], d['description']); d['areaServed'] = ['Lviv', 'Lviv Oblast']
        d['address'].update(addressLocality='Lviv', addressRegion='Lviv Oblast'); d = g; sl0 = cfg['slugs']
        for o in g['@graph'][1]['makesOffer']: x = o['itemOffered']; x['name'] = D.get(x['name'], x['name']); x['url'] = DOMAIN + sl0[x['url'][len(DOMAIN):]]
        txt = txt.replace(ld.group(0), '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>')
    sl = cfg['slugs']
    def link(m):
        u = m.group(2); base, hsh = (u.split('#', 1) + [''])[:2]
        if base in sl: return f'{m.group(1)}="{sl[base]}' + (f'#{hsh}' if hsh else '') + '"'
        return m.group(0)
    txt = re.sub(r'(href)="(/[^"]*)"', link, txt)
    # an English page is its own page for Google (it used to point at the Ukrainian one)
    txt = txt.replace(f'<link rel="canonical" href="{DOMAIN}{path}">', f'<link rel="canonical" href="{DOMAIN}{sl[path]}">').replace(f'property="og:url" content="{DOMAIN}{path}"', f'property="og:url" content="{DOMAIN}{sl[path]}"')
    txt = txt.replace('<html lang="uk">', f'<html lang="{L}">').replace('content="uk_UA"', f'content="{cfg["locale"]}"')
    return txt

def write(path, txt):
    if path == '/404': _save(path, txt); return
    en = LANGS['en']['slugs'][path]
    alt = f'<link rel="alternate" hreflang="uk" href="{DOMAIN}{path}"><link rel="alternate" hreflang="en" href="{DOMAIN}{en}"><link rel="alternate" hreflang="x-default" href="{DOMAIN}{path}">'
    txt = txt.replace('<link rel="canonical"', alt + '\n<link rel="canonical"')
    uk = UA_BTN.sub(lambda m: lang_link(m.group(1), en, 'EN', 'en'), txt)
    _save(path, uk)
    e = translate(txt, path, 'en')
    if path == '/mebli/': e = MB.localize(e, 'en')
    e = UA_BTN.sub(lambda m: lang_link(m.group(1), path, 'UA', 'uk'), e)
    _save(en, e)

def book_tags(h):   # price line under the description on every book card
    for b in ('MebliBook', 'VoltBook', 'HydraBook'):
        i = h.find(f'color: #2B241D">{b}</div>'); assert i > 0, b
        e = h.find('</div>', h.find('</div>', i) + 6) + 6
        h = h[:e] + MB.tag(b, CFG['mebli']) + h[e:]
    return h

def main():
    for n in os.listdir(OUT):  # keep docs/img (photo source of truth)
        if n == 'img': continue
        q = os.path.join(OUT, n); shutil.rmtree(q) if os.path.isdir(q) else os.remove(q)
    for f in ('site.css', 'site.js', 'favicon.ico', 'favicon-32.png', 'favicon-48.png', 'favicon-96.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'og-image.jpg', 'home-og.jpg', 'home-square.jpg', 'CNAME', 'robots.txt'):
        shutil.copy(os.path.join(G, 'static', f), OUT)
    shutil.copy(os.path.join(G, 'logo.svg'), os.path.join(OUT, 'img'))
    built = []
    for b in ('MebliBook', 'VoltBook'): MB.tag(b, CFG['mebli'])
    LANGS['en']['dict'].update(MB.D)   # the cards on the home page are written before the MebliBook page
    for name, fn in (('Main.dc.html', page_main), ('Works.dc.html', page_works)):
        h, ex = fn(); path = PAGES[name]
        if path == '/': h = book_tags(h)
        write(path, shell(path, *SEO[path], contacts_fix(fix_links(h)), ex, ld_home() if path == '/' else '')); built.append(path)
    pages = []
    for name in ('About.dc.html', 'Apps.dc.html', 'Privacy.dc.html'):
        path = PAGES[name]; h = body(read(name))
        if name == 'Privacy.dc.html':
            i = h.find('<p style="margin: 0; font-size: 14px; color: #8A7A66">'); h = h[:i] + MB.privacy() + h[i:]
        if name == 'Apps.dc.html':
            i = h.find('>Скоро</span>'); a = h.rfind('<span', 0, i); h = h[:a] + '<a href="/mebli/" class="btn" style="align-self: flex-start; margin-top: auto">Детальніше →</a>' + h[i + 13:]
        if name == 'Apps.dc.html': h = book_tags(h)
        pages.append((path, h))
    pages += [('/mebli/', part(MB.mebli(CFG['mebli'])))] + ([('/povernennia/', part(MB.refunds()))] if CFG['mebli'].get('sale') else [])
    LANGS['en']['dict'].update(MB.D)
    for path, h in pages: write(path, shell(path, *SEO[path], contacts_fix(fix_links(h)))); built.append(path)
    for s in SERVICES:
        h, ex, n = page_service(s); path = '/' + s['slug'] + '/'
        h = h.replace('<title>', '')
        write(path, shell(path, s['title'], s['desc'], contacts_fix(fix_links(h), s['slug']))); built.append(path)
        print(path, n, 'works')
    nf = body(read('Privacy.dc.html'))
    a = nf.find('<section style="padding: 88px'); b = nf.find('</section>', a) + 10
    nf = nf[:a] + '<section style="padding: 120px clamp(20px, 4vw, 64px); text-align: center; display: flex; flex-direction: column; align-items: center; gap: 20px"><h1 style="margin: 0; font-size: clamp(38px, 5vw, 58px); font-weight: 800; color: #2B241D">Сторінку не знайдено</h1><p style="margin: 0; font-size: 18px; color: #4A3E32">Можливо, адреса змінилася. Почніть з головної або перегляньте наші роботи.</p><div style="display: flex; gap: 12px; flex-wrap: wrap; justify-content: center"><a href="/" class="btn">На головну</a><a href="/roboty/" class="btn btn-o">Наші роботи</a></div></section>' + nf[b:]
    write('/404', shell('/404', 'Сторінку не знайдено — Fabriture', 'Сторінку не знайдено.', contacts_fix(fix_links(nf))).replace('<link rel="canonical" href="https://fabriture.com/404">', '<meta name="robots" content="noindex">'))
    sm = ''.join(f'<url><loc>{DOMAIN}{p}</loc></url><url><loc>{DOMAIN}{LANGS["en"]["slugs"][p]}</loc></url>' for p in built)
    if MISSING: print('MISSING translations:', sorted(MISSING))
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    print('built', len(built), 'pages')

if __name__ == '__main__':
    main()
