"""MebliBook pages: /mebli/ (product), /povernennia/ (refunds) and the MebliBook part of the privacy page.
Every text is written once as T(ua, en); the English goes into the same strings table the generator uses."""
import html, re
import guides as GD
D = {}
def tag(book, c):   # the line about money on a book's card: every book is a paid app
    t = T(f"{usd(c['price']['base'])} один раз, перші 30 днів безкоштовно", f"{usd(c['price']['base'])} once, the first 30 days free") if book == 'MebliBook' and c.get('sale') else T("Буде платним", "Will be a paid app")
    return f'<div class="bk-pay">{t}</div>'
LAZY = ' loading="lazy"'
def T(ua, en): D[' '.join(ua.split())] = en; return ua

def usd(n): return f'${n}'
def uah(n, rate): return f'≈ {round(n * rate / 50) * 50:,} ₴'.replace(',', ' ')

def shot(n, ua, en, cls=''): return f'<div class="mb-phone {cls}"><div class="mb-scr"><img src="/img/mebli/{n}.jpg?v=3" alt="{html.escape(T(ua, en))}" width="640" height="1247" loading="lazy"></div></div>'

# the show: one kitchen from the deal to the profit; one thought and one number per slide.
# ring = where that number stands on the picture (left, top, width, height in percent)
SLIDES = [
 (("Домовилися про кухню", "You agreed on a kitchen"), "120 000 ₴", ("Записуєте назву, клієнта й ціну, про яку домовились.", "Enter the name, the client and the price you agreed on."), (1.8, 68.7, 49.2, 8.4)),
 (("Клієнт дав завдаток", "The client paid a deposit"), "60 000 ₴", ("Одразу видно, що клієнт винен ще 60 000 ₴, а до здачі лишилося 60 днів.", "You can see at once that the client still owes 60 000 ₴ and there are 60 days to go."), (53.3, 69.5, 28.1, 5.5)),
 (("Купили плиту й фурнітуру", "You bought boards and hardware"), "62 000 ₴", ("Кожна витрата записана на цю кухню, а не загубилася серед інших.", "Every expense is recorded against this kitchen, not lost among the others."), (2.8, 40.2, 53.8, 5.5)),
 (("Заплатили працівнику", "You paid your worker"), "18 000 ₴", ("Видно, кому заплатили і за що. Працюєте самі — просто пропускаєте цей крок.", "You see who was paid and for what. If you work alone, just skip this step."), (2.8, 49.4, 62.3, 5.5)),
 (("Здали кухню. Скільки заробили?", "The kitchen is done. What did you earn?"), "34 000 ₴", ("Стільки лишилося після всіх витрат. Ще 6 000 ₴ — «Фонд»: гроші, відкладені на авто, оренду й інструмент.", "That is what is left after all expenses. Another 6 000 ₴ is the “Fund”: money set aside for the car, rent and tools."), (5.9, 81.5, 88.2, 4.7)),
 (("І так кожне замовлення", "And so with every job"), "80 000 ₴", ("Стільки разом винні клієнти за три замовлення. Нікого не забудете.", "That is what clients owe you for three jobs together. Nobody gets forgotten."), (46.1, 18, 27, 5.4))]
# the same screens in another language: own pictures and own ring places (gen/shots/mebli-screens-en.mjs)
RINGS = {'en': [[1.8, 68.7, 96.4, 8.4], [53.3, 66.8, 24.1, 5.5], [2.8, 40.2, 52.6, 5.5], [2.8, 49.3, 48.1, 5.5], [5.9, 81.4, 88.2, 4.7], [46.1, 18, 23.1, 5.4]]}
def localize(h, L):
    n = iter(RINGS[L])
    h = re.sub(r'(class="mb-ring" style=")[^"]*', lambda x: x.group(1) + 'left:%s%%;top:%s%%;width:%s%%;height:%s%%' % tuple(next(n)), h)
    h = re.sub(r'/img/mebli/(k\d)\.jpg\?v=\d+', r'/img/mebli/' + L + r'/\1.jpg?v=2', h).replace('?install"', '?install&amp;lang=' + L + '"').replace('?example"', '?example&amp;lang=' + L + '"')
    # the story abroad is told in dollars: one tenth of the hryvnia sums, the same as on the pictures
    h = re.sub(r'(\d{1,3}(?:[ \u00a0]\d{3})+)[ \u00a0]₴(?!</div>)', lambda x: '$' + format(int(re.sub(r'\D', '', x.group(1))) // 10, ','), h)
    # abroad the price in dollars leads, the hryvnia amount means nothing
    return re.sub(r'<div class="mb-uah">[^<]*</div><div class="mb-usd">([^<]*)</div>', r'<div class="mb-uah">\1</div>', h)
NB = '\u00a0'
def nb(t):   # «60 000 ₴» never breaks across lines; the strings table keeps the same text for the translation
    r = re.sub(r'(\d) (?=\d{3})', r'\1' + NB, t).replace(' ₴', NB + '₴'); D[' '.join(r.split())] = re.sub(r'(\d) (?=\d{3})', r'\1' + NB, D[' '.join(t.split())]).replace(' ₴', NB + '₴'); return r
def agree():   # stands by every button that leads to the app
    return f'<p class="mb-agree"><span>{T("Завантажуючи застосунок, ви приймаєте", "By downloading the app you accept the")}</span> <a href="/umovy/">{T("Умови використання", "Terms of use")}</a></p>'
def show(app):
    n = len(SLIDES); out = ''
    def step(i):   # the way forward stands right under the text, named by the next step; the last one leads to the app
        if i < n: return f'<button type="button" class="mb-btn mb-step" data-show="1"><span>{T("Далі:", "Next:")}</span> <span>{T(*SLIDES[i][0])}</span> <i aria-hidden="true">→</i></button>'
        return f'<a href="{app}?install" class="mb-btn mb-step">{T("Спробувати безкоштовно 30 днів", "Try it free for 30 days")}</a>{agree()}'
    for i, (t, num, cap, ring) in enumerate(SLIDES, 1):
        box = '<span class="mb-ring" style="left:%s%%;top:%s%%;width:%s%%;height:%s%%" aria-hidden="true"></span>' % ring if ring else ''
        lz = LAZY if i > 2 else ''
        out += (f'<li class="mb-slide"><div class="mb-cap"><p class="mb-num">{i} / {n}</p><h3>{T(*t)}</h3><p class="mb-big">{num}</p><p class="mb-say">{nb(T(*cap))}</p>{step(i)}</div>'
                f'<div class="mb-phone"><div class="mb-scr"><div class="mb-view"><img src="/img/mebli/k{i}.jpg?v=3" alt="{html.escape(T(*t))}" width="640" height="1247"{lz}>{box}</div></div></div></li>')
    prev, nxt = T("Попередній екран", "Previous screen"), T("Наступний екран", "Next screen")
    return (f'<section class="mb-sec" id="story"><div class="mb-in"><div class="mb-showhead"><h2>{T("Історія однієї кухні", "The story of one kitchen")}</h2><div class="mb-nav"><button type="button" data-show="-1" aria-label="{prev}">←</button><button type="button" class="mb-next" data-show="1" aria-label="{nxt}">→</button></div></div>'
            f'<ul class="mb-show" tabindex="0" aria-label="{T("Екрани MebliBook", "MebliBook screens")}">{out}</ul></div></section>')

def mebli(c):
    sale = c.get('sale'); app, buy = c['app'], c.get('buy'); r = c['rate']; P = c['price']
    go = f'<a href="{app}?install" class="mb-btn">{T("Спробувати безкоштовно 30 днів", "Try it free for 30 days")}</a>'
    b2 = f'<a href="{buy}" class="mb-btn mb-btn-o" target="_blank" rel="noopener">{T(f"Купити за {usd(P['base'])}", f"Buy for {usd(P['base'])}")}</a>' if buy else f'<a href="#price" class="mb-btn mb-btn-o">{T("Скільки коштує", "See the price")}</a>'
    extra = P['bundle'] - P['base']
    b3 = f'<p class="mb-small">{T(f"На {usd(extra)} більше, ніж без прорахунків.", f"{usd(extra)} more than without quotes.")}</p><div class="mb-row"><a href="{c["buy_bundle"]}" class="mb-btn" target="_blank" rel="noopener">{T(f"Купити за {usd(P['bundle'])}", f"Buy for {usd(P['bundle'])}")}</a></div>' if c.get('buy_bundle') else f'<p class="mb-soon">{T("Скоро", "Soon")}</p>'
    if not sale:   # before the sale: what it is and how it works; no price, no trial button
        go = f'<a href="#story" class="mb-btn">{T("Подивитися, як працює", "See how it works")}</a>'
        b2 = go.replace('class="mb-btn"', 'class="mb-btn mb-btn-o"'); go = f'<a href="{app}?install" class="mb-btn">{T("Завантажити MebliBook", "Download MebliBook")}</a>'
    pains = [("Завдаток за одну кухню пішов на плиту для іншої, і де чиї гроші — вже не згадати.", "The deposit for one kitchen paid for boards for another, and nobody remembers whose money is whose."),
             ("Об'єкт здали, а скільки на ньому заробили, до кінця так і невідомо.", "The job is done, and you still don’t really know what it earned."),
             ("Чеки в бардачку, терміни в голові, домовленості в месенджері.", "Receipts in the glovebox, deadlines in your head, agreements buried in chats."),
             ("На монтажі з'ясовується, що петлі забули докупити.", "At the installation you find out nobody bought the hinges.")]
    feats = [(("Докупити", "To buy"), ("Що ще купити й доробити по кожному замовленню.", "What is left to buy and finish for each job.")),
             (("Гаманці", "Wallets"), ("Скільки у вас готівки й на картці, у гривні, доларах і євро.", "How much you have in cash and on the card. Keep your book in dollars, euros, pounds or hryvnias.")),
             (("Працівники", "Workers"), ("Години, аванси й скільки кому винні.", "Hours, advances and what you owe to whom.")),
             (("Календар", "Calendar"), ("Заміри, монтажі й дні зарплати.", "Measurements, installations and paydays.")),
             (("Чеки", "Receipts"), ("Сфотографували чек, і він лишається біля витрати. Навіть через пів року видно, за що платили.", "Take a photo of the receipt and it stays with the expense. Even six months later you can see what you paid for.")),
             (("Excel", "Excel"), ("Увесь облік можна вивантажити однією таблицею.", "Export all your records as one spreadsheet."))]
    safe = [(("Працює без інтернету", "Works offline"), ("На об'єкті немає зв'язку — записуйте далі. Копія оновиться, коли він з'явиться.", "No signal on site? Keep writing. The copy updates once you are back online.")),
            (("Записи лишаються у вас", "Your records stay with you"), ("Вони на вашому пристрої та у вашій папці на Google Диску. На наші сервери вони не потрапляють.", "They live on your device and in your own Google Drive folder. They never reach our servers.")),
            (("Без підписки", "No subscription"), ("Ліцензію купуєте один раз.", "You buy the licence once."))]
    faq = [(("На чому працює?", "What does it run on?"), ("На iPhone, iPad, Android, Windows і Mac. Відкриваєте MebliBook, і він підкаже, як поставити іконку саме на ваш пристрій. Мова застосунку — українська або англійська.", "iPhone, iPad, Android, Windows and Mac. Open MebliBook and it shows how to put its icon on your very device. The app is in English and Ukrainian; you choose the main currency at the start: dollars, euros, pounds or hryvnias.")),
           (("Що буде після 30 днів?", "What happens after 30 days?"), ("Усі записи залишаться, їх можна дивитися й вивантажити. Щоб додавати нові, потрібна ліцензія.", "All your records stay: you can view and export them. Adding new ones needs a licence.")),
           (("Чи бачите ви мої записи?", "Can you see my records?"), ("Ні. MebliBook має доступ лише до файлів, які сам створив на вашому Диску, а ми їх не отримуємо.", "No. MebliBook can only open the files it created on your Drive, and we do not receive them.")),
           (("Купив новий телефон. Що робити?", "I got a new phone. What now?"), ("Відкрийте MebliBook і увійдіть тим самим акаунтом Google. Записи підтягнуться.", "Open MebliBook and sign in with the same Google account. Your records will come back.")),
           (("А якщо в мене немає Google?", "What if I don’t have Google?"), ("Теж можна. Записи будуть лише на цьому пристрої, а копію у файл зберігаєте самі: застосунок нагадає.", "That works too. Your records will be on this device only, and you save a backup file yourself; the app reminds you.")),
           (("Як відкрити застосунок після оплати?", "How do I unlock the app after paying?"), ("Ключ приходить на пошту, яку ви вказали під час оплати. У MebliBook відкрийте «Налаштування», натисніть «Ввести ключ» і вставте його. Не вийшло? Напишіть на info@fabriture.com.", "The key comes to the email address you gave when paying. In MebliBook open “Settings”, tap “Enter key” and paste it. Trouble? Write to info@fabriture.com.")),
           (("А якщо не підійде?", "What if it doesn’t suit me?"), ("Для цього й є 30 безкоштовних днів: перевірте все до покупки. Після оплати гроші не повертаємо, крім випадків, коли застосунок не працює й ми не змогли це виправити, або коли цього вимагає закон.", "That is what the 30 free days are for: check everything before you buy. After payment we do not give refunds, except when the app does not work and we could not fix it, or when the law requires it."))]
    if not sale:
        faq = [x for x in faq if x[0][0] not in ("Що буде після 30 днів?", "Як відкрити застосунок після оплати?", "А якщо не підійде?")]
        faq = [(t, ("MebliBook працює й без нього: усе зберігається всередині застосунку, на вашому телефоні чи комп'ютері. Щоб мати копію, раз на тиждень натискаєте «Зберегти копію» і надсилаєте файл собі в Telegram чи на пошту. Застосунок нагадає. З цього файлу все відновлюється на новому телефоні.", "MebliBook works without it: everything is stored inside the app, on your phone or computer. To have a copy, tap “Save a backup” once a week and send the file to yourself by Telegram or email; the app reminds you. That file restores everything on a new phone.")) if t[0] == "А якщо в мене немає Google?" else (t, d) for t, d in faq]
        safe = safe[:2] + [(("Копія завжди під рукою", "A copy at hand"), ("Усі записи можна зберегти одним файлом або вивантажити в Excel.", "Save all your records as one file or export them to Excel."))]
    q = lambda t: T(*t)
    # first screen: one big button, then the price in plain words; buying at once is a quiet link
    like = T(f"Сподобається, купите один раз за {usd(P['base'])}, без підписки. Не сподобається, нічого не платите.", f"If you like it, you buy it once for {usd(P['base'])}, no subscription. If you don’t, you pay nothing.")
    free = T("Для iPhone, iPad, Android, Windows і Mac. Поки перевіряємо застосунок у роботі, він безкоштовний.", "For iPhone, iPad, Android, Windows and Mac. Free while we are testing it at work.")
    once = T(f"Платите один раз. Перші {c['early']} ліцензій по {usd(P['base'])}, далі {usd(P['next'])}.", f"You pay once. The first {c['early']} licences are {usd(P['base'])} each, then {usd(P['next'])}.")
    first = (f'<div class="mb-row mb-first">{go}</div><p class="mb-nocard">{T("Банківську картку вводити не треба.", "No bank card needed.")}</p>'
             f'<p class="mb-small"><span>{like}</span> <a href="#price">{T("Купити одразу →", "Buy now →")}</a></p>{agree()}') if sale else f'<div class="mb-row">{go}{b2}</div><p class="mb-small">{free}</p>'
    price = lambda name, n, items, note='': f'<div class="mb-card mb-price"><h3>{name}</h3><div class="mb-uah">{uah(n, r)}</div><div class="mb-usd">{usd(n)}</div><ul>{"".join("<li>" + i + "</li>" for i in items)}</ul>{note}</div>'
    base = [q(("Об'єкти, гроші, терміни", "Jobs, money, deadlines")), q(("Працівники, календар, «Докупити»", "Workers, calendar, “To buy” list")), q(("Усі ваші пристрої", "All your devices"))]
    add = [q(("Ваш прайс", "Your price list")), q(("Прорахунок і акт для клієнта", "Quote and completion certificate for the client")), q(("PDF з вашим логотипом", "PDF with your logo"))]
    return f"""<section class="mb-hero"><div>
<p class="mb-name">MebliBook</p>
<h1>{T("Скільки ви заробили на останній кухні?", "How much did you earn on your last kitchen?")}</h1>
<p class="mb-lead">{T("MebliBook — це облік для меблярів. Записуєте оплати й витрати з телефона, а він показує прибуток з кожного замовлення, борги клієнтів і терміни.", "MebliBook is bookkeeping for furniture makers. You enter payments and expenses on your phone; it shows the profit of every job, what clients owe and what is due.")}</p>
<p class="mb-more"><a href="#features">{T("Що вміє MebliBook ↓", "What MebliBook can do ↓")}</a></p>
{first}
</div>{shot("k0", "MebliBook на телефоні: замовлення в роботі", "MebliBook on a phone: jobs in progress").replace(LAZY, "")}</section>
<section class="mb-band"><div class="mb-in"><h2>{T("Знайомо?", "Sound familiar?")}</h2><ul class="mb-pains">{"".join("<li>" + q(p) + "</li>" for p in pains)}</ul></div></section>
{show(app)}
{GD.teaser()}
<section class="mb-band" id="features"><div class="mb-in"><h2>{T("Що ще вміє", "What else it does")}</h2><div class="mb-grid">{"".join(f"<div><h3>{q(t)}</h3><p>{q(d)}</p></div>" for t, d in feats)}</div>
<p class="mb-note">{T("Працюєте з партнером? MebliBook поділить прибуток порівну.", "Working with a partner? MebliBook splits the profit equally.")}<br>{T("Є й прорахунки: ціни з вашого прайсу і PDF для клієнта з вашим логотипом.", "Quotes too: prices from your own price list and a PDF for the client with your logo.")} <a href="{app}?example">{T("Подивитися на прикладі", "See it in a filled-in example")}</a></p></div></section>
<section class="mb-sec"><div class="mb-in"><h2>{T("Чому можна довірити свої цифри", "Why you can trust it with your numbers")}</h2><div class="mb-grid">{"".join(f"<div><h3>{q(t)}</h3><p>{q(d)}</p></div>" for t, d in safe)}</div></div></section>
{"" if not sale else f'''<section class="mb-band" id="price"><div class="mb-in"><h2>{T("Ціна", "Price")}</h2>
<p class="mb-lead">{once}</p>
<div class="mb-prices mb-two">{price("MebliBook", P["base"], base, f'<div class="mb-row">{b2.replace(" mb-btn-o", "")}</div>')}{price(T("MebliBook + Прорахунки й PDF", "MebliBook + Quotes and PDF"), P["bundle"], [T("Усе, що в MebliBook", "Everything in MebliBook")] + add, b3)}</div>
<p class="mb-lead">{T("Перші 30 днів відкрито все, разом із прорахунками й PDF. Спробуйте, а тоді вирішуйте, чи вони вам потрібні.", "Everything is open for the first 30 days, quotes and PDF included. Try them, then decide whether you need them.")} <a href="{app}?example">{T("Подивитися на прикладі", "See it in a filled-in example")}</a></p>
<p class="mb-small">{T("Платите карткою або через PayPal, у доларах за курсом вашого банку; сума в гривні приблизна. Оплату приймає сервіс Freemius, його сторінка англійською.", "Pay by card or PayPal, in US dollars. The payment is handled by Freemius.")} <a href="/povernennia/">{T("Повернення коштів", "Refunds")}</a></p>
<p class="mb-agree"><span>{T("Купуючи чи завантажуючи застосунок, ви приймаєте", "By buying or downloading the app you accept the")}</span> <a href="/umovy/">{T("Умови використання", "Terms of use")}</a></p>
<div class="mb-row">{go}</div></div></section>'''}
<section class="mb-sec"><div class="mb-in mb-faq"><h2>{T("Питання", "Questions")}</h2>{"".join(f"<details><summary>{q(t)}</summary><p>{q(d)}</p></details>" for t, d in faq)}</div></section>
<section class="mb-end"><h2>{T("Занесіть один об'єкт і подивіться самі", "Enter one job and see for yourself")}</h2>{go}{agree()}</section>
"""

H = '<div style="padding-top: 28px; border-top: 1px solid #DDD0B6"><h2 style="margin: 0 0 10px; font-size: 22px; font-weight: 700; color: #2B241D">%s</h2>%s</div>'
def p(*t): return f'<p style="margin: 0 0 10px; font-size: 18px; line-height: 1.65; color: #4A3E32">{T(*t)}</p>'
MAIL = '<p style="margin: 0; font-size: 18px"><a href="mailto:info@fabriture.com">info@fabriture.com</a></p>'

def refunds():
    return ('<section style="padding: 88px clamp(20px, 4vw, 64px) 72px; display: flex; flex-direction: column; gap: 36px; max-width: 820px"><h1 style="margin: 0; font-size: clamp(38px, 5vw, 58px); line-height: 1.05; font-weight: 800; color: #2B241D">' + T("Повернення коштів", "Refunds") + '</h1>'
        + H % (T("Спершу спробуйте", "Try it first"), p("Перші 30 днів застосунок безкоштовний, і відкрито все. Перевірте його на своїх замовленнях до покупки.", "The app is free for the first 30 days, with everything open. Check it on your own jobs before you buy."))
        + H % (T("Коли повертаємо", "When we refund"), p("Після оплати гроші не повертаємо, крім випадків, коли застосунок не працює й ми не змогли це виправити, або коли цього вимагає закон.", "After payment we do not give refunds, except when the app does not work and we could not fix it, or when the law requires it."))
        + H % (T("Як повернути", "How to ask"), p("Напишіть, що саме не працює і на якому пристрої, спершу спробуємо виправити. Пишіть із пошти, на яку купували, або вкажіть її в листі. Якщо є номер замовлення, додайте і його.", "Tell us what does not work and on which device; we will try to fix it first. Write from the email address you used to buy, or mention it in the message. Add the order number if you have it.") + MAIL)
        + H % (T("Коли прийдуть гроші", "When the money arrives"), p("Гроші повертаються на ту саму картку чи рахунок, з якого ви платили. Скільки це триватиме, залежить від вашого банку.", "The money goes back to the card or account you paid from. How long it takes depends on your bank."))
        + H % (T("Що буде із записами", "What happens to your records"), p("Вони залишаться у вас: на пристрої та на вашому Google Диску. Після повернення їх можна дивитися й вивантажити, а додавати нові — ні.", "They stay with you, on your device and on your Google Drive. After a refund you can view and export them, but not add new ones."))
        + H % (T("Якщо повертаєте лише доповнення", "If you return only the add-on"), p("MebliBook працюватиме далі, закриється тільки доповнення.", "MebliBook keeps working; only the add-on closes."))
        + '</section>')

def terms():
    return ('<section style="padding: 88px clamp(20px, 4vw, 64px) 72px; display: flex; flex-direction: column; gap: 36px; max-width: 820px"><h1 style="margin: 0; font-size: clamp(38px, 5vw, 58px); line-height: 1.05; font-weight: 800; color: #2B241D">' + T("Умови використання", "Terms of use") + '</h1>'
        + p("Ці умови діють для всіх застосунків Fabriture. Завантажуючи або відкриваючи застосунок, ви їх приймаєте.", "These terms apply to all Fabriture apps. By downloading or opening an app you accept them.")
        + H % (T("Що робить застосунок", "What the app does"), p("Застосунок допомагає записувати й рахувати, але рішення ухвалюєте ви. Важливі цифри перевіряйте самі. Це не бухгалтерська, податкова чи юридична порада.", "The app helps you keep records and do the sums, but the decisions are yours. Check important figures yourself. It is not accounting, tax or legal advice."))
        + H % (T("Ваші записи", "Your records"), p("Записи належать вам. Вони зберігаються на вашому пристрої, а якщо ви увійшли через Google, то і у вашій папці на Google Диску. У нас їх немає, тому відновити їх ми не зможемо. За збереження копії відповідаєте ви.", "Your records belong to you. They are kept on your device and, if you signed in with Google, in your own Google Drive folder. We do not have them, so we cannot restore them. Keeping a backup is your responsibility."))
        + H % (T("Ліцензія", "Licence"), p("Одна ліцензія діє для однієї майстерні. Перепродавати застосунок, передавати ключ іншим, копіювати чи змінювати код не можна.", "One licence covers one workshop. You may not resell the app, pass the key to others, copy the code or change it."))
        + H % (T("Оплата й повернення", "Payment and refunds"), p("Перші 30 днів безкоштовні. Далі ліцензію купуєте один раз, без підписки. Оплату приймає сервіс Freemius.", "The first 30 days are free. After that you buy the licence once, with no subscription. Payments are handled by Freemius.") + f'<p style="margin: 0; font-size: 18px"><a href="/povernennia/">{T("Повернення коштів", "Refunds")}</a></p>')
        + H % (T("Наша відповідальність", "Our liability"), p("Ми дбаємо, щоб застосунок працював справно, але не можемо обіцяти, що помилок чи перерв не буде ніколи. Наша відповідальність не більша за суму, яку ви заплатили за ліцензію. Прав, які вам гарантує закон, ці умови не обмежують.", "We take care that the app works properly, but we cannot promise there will never be an error or an interruption. Our liability is no greater than the amount you paid for the licence. These terms do not limit the rights the law gives you."))
        + H % (T("Зміни та питання", "Changes and questions"), p("Умови можуть оновлюватися, чинна версія завжди на цій сторінці. Якщо щось незрозуміло, напишіть нам.", "The terms may be updated; the current version is always on this page. If anything is unclear, write to us.") + MAIL)
        + f'<p style="margin: 0; font-size: 14px; color: #6B5D4C">{T("Чинні з 24 грудня 2026 року.", "In force from 24 December 2026.")}</p></section>')

def shop(h, c):   # the first card of the add-on shop; switched on with "addon_sale" when the add-on can really be bought
    old = "Тут згодом з'являться доповнення до застосунків."; assert old in h
    h = h.replace(old, T(f"Прорахунки й PDF, {usd(c['price']['addon'])}. Для тих, хто вже має MebliBook. Купується прямо в застосунку.", f"Quotes and PDF, {usd(c['price']['addon'])}. For those who already have MebliBook. Bought right in the app."), 1)
    return re.sub(r'<span [^>]*>Згодом</span>', '<a href="/mebli/" class="btn">Детальніше →</a>', h)

def privacy():
    li = lambda *t: f'<li>{T(*t)}</li>'
    ul = lambda *x: '<ul style="margin: 0 0 10px; padding-left: 22px; font-size: 18px; line-height: 1.65; color: #4A3E32">' + ''.join(x) + '</ul>'
    g = '<a href="https://developers.google.com/terms/api-services-user-data-policy" target="_blank" rel="noopener">Google API Services User Data Policy</a>'
    return ('<div id="meblibook" style="padding-top: 28px; border-top: 2px solid #6F5A44"><h2 style="margin: 0; font-size: 30px; font-weight: 800; color: #2B241D">' + T("Застосунок MebliBook", "The MebliBook app") + '</h2></div>'
        + H % (T("Що MebliBook отримує від Google", "What MebliBook gets from Google"), p("Увійти через Google можна за бажанням. Якщо ви входите, застосунок просить дві речі:", "Signing in with Google is optional. If you do, the app asks for two things:")
            + ul(li("адресу вашої пошти — щоб показати, під ким ви увійшли, і перевірити, що ключ ліцензії виданий саме вам;", "your email address, to show which account is signed in and to check that the licence key was issued to you;"),
                 li("доступ лише до файлів, які створив сам MebliBook на вашому Google Диску. Інших файлів він не бачить.", "access only to the files MebliBook itself created on your Google Drive. It cannot see any other files.")))
        + H % (T("Де лежать ваші записи", "Where your records are kept"), p("Об'єкти, гроші, фото чеків та інші записи зберігаються на вашому пристрої та в папці MebliBook на вашому Google Диску. Застосунок звертається до Диска прямо з вашого пристрою. На наші сервери записи не потрапляють, і ми не можемо їх прочитати.", "Jobs, money, receipt photos and other records are kept on your device and in the MebliBook folder on your Google Drive. The app talks to Drive directly from your device. Your records do not go to our servers and we cannot read them.")
            + p("Щоб прочитати суму з фото чека, застосунок створює тимчасовий файл на вашому ж Диску, а потім його видаляє. PDF для клієнта робиться на самому пристрої.", "To read the total from a receipt photo, the app creates a temporary file on your own Drive and then deletes it. The PDF for the client is made on the device itself."))
        + H % (T("Щоб не входити щоразу", "Staying signed in"), p("Застосунок пам'ятає ваш вхід. Дозвіл від Google зберігається зашифрованим на вашому пристрої. Наш сервер отримує його лише на мить, щоб поновити, і не зберігає.", "The app remembers your sign-in. Google’s permission is kept encrypted on your device. Our server receives it only for a moment, to renew it, and does not store it."))
        + H % (T("Що зберігаємо ми", "What we keep"), p("Для пробного місяця й ліцензії ми зберігаємо зашифрований відбиток вашої пошти, дату початку, номер замовлення і ключ, у якому вказана ваша пошта. Дані картки бачить лише платіжний сервіс, ми їх не отримуємо.", "For the trial month and the licence we keep a hashed form of your email, the start date, the order number and the key, which contains your email. Card details are seen only by the payment service; we never receive them."))
        + H % (T("Чого ми не робимо", "What we don’t do"), p("Не продаємо дані, отримані від Google, не показуємо за ними рекламу, не передаємо їх іншим і не навчаємо на них штучний інтелект.", "We do not sell data received from Google, use it for advertising, pass it on to others or train AI on it.")
            + f'<p style="margin: 0; font-size: 18px; line-height: 1.65; color: #4A3E32"><span>{T("Використання й передача даних, отриманих від Google API, відповідають правилам", "MebliBook’s use and transfer of information received from Google APIs adheres to the")}</span> {g}<span>{T(", зокрема вимогам обмеженого використання (Limited Use).", ", including the Limited Use requirements.")}</span></p>')
        + H % (T("Як усе видалити", "How to delete everything"), p("Видаліть папку MebliBook на своєму Google Диску й дані сайту mebli.fabriture.com у браузері. Доступ застосунку до Google можна забрати в налаштуваннях акаунта Google, розділ «Сторонні застосунки й сервіси». Щоб ми видалили дані про ліцензію, напишіть нам.", "Delete the MebliBook folder on your Google Drive and the site data of mebli.fabriture.com in your browser. You can withdraw the app’s access in your Google account settings, under “Third-party apps and services”. To have your licence data deleted, write to us.") + MAIL))
SEO = {'/mebli/': (T('MebliBook — облік для меблярів · Fabriture', 'MebliBook — bookkeeping for furniture makers · Fabriture'), T("Прибуток з кожного об'єкта, борги клієнтів, терміни й розрахунки з людьми. Працює на телефоні без інтернету.", "Profit per job, client debts, deadlines and pay. Works on your phone offline.")),
       '/povernennia/': (T('Повернення коштів — Fabriture', 'Refunds — Fabriture'), T('Коли повертаємо гроші за MebliBook і як про це написати.', 'When we refund MebliBook and how to ask.')),
       '/umovy/': (T('Умови використання застосунків — Fabriture', 'Terms of use of the apps — Fabriture'), T('Умови використання застосунків Fabriture: записи, ліцензія, оплата й відповідальність.', 'Terms of use of the Fabriture apps: records, licence, payment and liability.'))}
