"""/mebli/instruktsii/ : short video guides for MebliBook, Ukrainian only (Ivan 24.12.2026).
Videos and first frames: docs/img/mebli/video/<file>.mp4 and .jpg (made by gen/video, see its README)."""
import html, json, os
VID = '/img/mebli/video/'
# section -> (anchor, file, title, seconds)
GROUPS = [
 ('Спершу', '', [('ohliad', 'overview', 'MebliBook за одну хвилину')]),
 ('Початок', '', [('telefon', 'install', 'Як поставити на телефон'), ('oblik', 'start', 'Як створити свій облік')]),
 ('Оплата і ключ', '', [('kupyty', 'buy', 'Як купити MebliBook'), ('kliuch', 'key', 'Як ввести ключ')]),
 ('Об’єкт', '', [('obiekt', 'object', 'Як додати об’єкт'), ('zavdatok', 'advance', 'Як записати завдаток'), ('etapy', 'stages', 'Як провести до здачі')]),
 ('Гроші', '', [('vytrata', 'expense', 'Як записати витрату'), ('hamantsi', 'wallet', 'Як вести гаманці'), ('obmin', 'exchange', 'Як записати обмін'), ('fond', 'fund', 'Навіщо Фонд')]),
 ('Люди', '', [('pratsivnyk', 'worker', 'Як додати працівника'), ('hodyny', 'hours', 'Як записати години'), ('vydaty', 'salary', 'Як видати гроші')]),
 ('Щодня', '', [("zamir", "event", "Як записати замір"), ('dokupyty', 'buylist', 'Список «Докупити»'), ('dopy', 'extras', 'Як не забути про допи')]),
 ('Прорахунки', 'доповнення', [('prais', 'price', 'Як скласти прайс'), ('prorakhunok', 'quote', 'Як порахувати клієнту'), ('pdf', 'pdf', 'Як надіслати PDF клієнту'), ('v-obiekt', 'toobject', 'З прорахунку в об’єкт')]),
 ('Результат', '', [('zarobitok', 'result', 'Скільки ви заробили')])]
LEN = json.load(open(os.path.join(os.path.dirname(__file__), 'guides.json'), encoding='utf-8'))
def mmss(s): return f'{int(round(s)) // 60}:{int(round(s)) % 60:02d}'
ALL = [(a, f, t, g) for g, _, L in GROUPS for a, f, t in L]
SEO = ('Як користуватися MebliBook: відеоінструкції · Fabriture', 'Короткі відео на кожну дію в MebliBook: від встановлення й ключа до завдатку, витрат, зарплат і PDF для клієнта.')

def page(app):
    n = 0; out = ''
    for g, note, L in GROUPS:
        rows = ''
        for a, f, t in L:
            rows += (f'<li><a href="{VID}{f}.mp4" class="vg-row" data-v="{n}" data-a="{a}" data-f="{f}"><span class="vg-ic" aria-hidden="true"></span>'
                     f'<span class="vg-t">{t}</span><span class="vg-d">{mmss(LEN[f])}</span></a></li>'); n += 1
        out += f'<div class="vg-g"><h2>{g}{f"<small>{note}</small>" if note else ""}</h2><ul>{rows}</ul></div>'
    a, f, t, g = ALL[0]
    return f"""<section class="vg" id="vg"><div class="vg-head"><p class="mb-name"><a href="/mebli/">MebliBook</a></p><h1>Як користуватися</h1>
<p class="mb-lead">Одна дія, одне коротке відео. Виберіть потрібне, і воно відкриється.</p></div>
<div class="vg-main"><div class="vg-play" id="vg-play"><p class="vg-now" aria-live="polite"><span id="vg-sec">{g}</span><b id="vg-title">{t}</b></p>
<div class="vg-box"><video id="vg-v" src="{VID}{f}.mp4" poster="{VID}{f}.jpg" width="720" height="1280" playsinline muted preload="none"></video>
<button type="button" class="vg-big" id="vg-big" aria-label="Увімкнути відео"></button>
<div class="vg-end" id="vg-end" hidden><button type="button" class="mb-btn" id="vg-go"><span>Далі: <b id="vg-next"></b></span></button><button type="button" class="vg-again" id="vg-again">Ще раз</button></div></div>
<div class="vg-nav"><button type="button" id="vg-prev">← Попереднє</button><span id="vg-n">1 / {len(ALL)}</span><button type="button" id="vg-fwd">Наступне →</button></div></div>
<nav class="vg-list" aria-label="Усі відео">{out}</nav></div></section>
<section class="mb-end"><h2>Спробуйте самі, 30 днів безкоштовно</h2><a href="{app}?install" class="mb-btn">Відкрити MebliBook</a><p class="mb-small">Не знайшли відповіді? Напишіть: <a href="mailto:info@fabriture.com">info@fabriture.com</a></p></section>"""

def ld(domain):
    v = [{'@type': 'VideoObject', 'name': ('MebliBook: ' if 'MebliBook' not in t else '') + t, 'description': f'{g}. {t}. Відеоінструкція до MebliBook, обліку для меблярів.', 'thumbnailUrl': domain + VID + f + '.jpg',
          'contentUrl': domain + VID + f + '.mp4', 'uploadDate': '2026-12-24', 'duration': f'PT{int(round(LEN[f]))}S', 'inLanguage': 'uk'} for a, f, t, g in ALL]
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': v}, ensure_ascii=False) + '</script>'

# on /mebli/, Ukrainian page only
def teaser():
    pick = ['object', 'expense', 'pdf', 'result']; by = {f: (a, t) for a, f, t, g in ALL}
    c = ''.join(f'<li><a href="/mebli/instruktsii/#{by[f][0]}"><span class="vg-ph"><img src="{VID}{f}.jpg" alt="" width="720" height="1280" loading="lazy"></span><b>{by[f][1]}</b><small>{mmss(LEN[f])}</small></a></li>' for f in pick)
    return f'<!--ua--><section class="mb-sec" id="video"><div class="mb-in"><h2>Подивіться, як це працює</h2><p class="mb-lead">Короткі відео на кожну дію: від першого об’єкта до PDF клієнту.</p><ul class="vg-tease">{c}</ul><div class="mb-row"><a href="/mebli/instruktsii/" class="mb-btn">Усі {len(ALL)} відео</a></div></div></section><!--/ua-->'
