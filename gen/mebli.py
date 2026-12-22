"""MebliBook pages: /mebli/ (product), /povernennia/ (refunds) and the MebliBook part of the privacy page.
Every text is written once as T(ua, en); the English goes into the same strings table the generator uses."""
import html
D = {}
LAZY = ' loading="lazy"'
def T(ua, en): D[' '.join(ua.split())] = en; return ua

def usd(n): return f'${n}'
def uah(n, rate): return f'≈ {round(n * rate / 50) * 50:,} ₴'.replace(',', ' ')

def shot(n, ua, en, cls=''): return f'<img src="/img/mebli/{n}.jpg" alt="{html.escape(T(ua, en))}" width="640" height="1385" loading="lazy" class="mb-shot {cls}">'

# the show: one screen = one slide; marks = where the numbered dots sit on the picture (percent from the top)
SLIDES = [
 (("Почніть за хвилину", "Start in a minute"), (35.2, 48.6, 67), [("Впишіть назву своєї майстерні.", "Enter the name of your workshop."), ("Додайте своє ім'я.", "Add your own name."), ("Перелічіть, хто з вами працює. Можна й пізніше.", "List who works with you. You can do it later.")]),
 (("Заведіть об'єкт", "Add a job"), (22.4, 57, 79.2), [("Назвіть так, щоб упізнати: кухня, вулиця, ім'я.", "Give it a name you will recognise: kitchen, street, client."), ("Оберіть, на якому етапі робота.", "Choose the stage it is at."), ("Впишіть ціну, про яку домовились.", "Enter the price you agreed on.")]),
 (("Запишіть гроші від клієнта", "Record the client’s payment"), (22.4, 58, 79.3), [("Виберіть об'єкт.", "Pick the job."), ("Впишіть суму в гривні, доларах чи євро.", "Enter the amount in hryvnias, dollars or euros."), ("Вкажіть, куди вона прийшла: готівка чи картка.", "Say where it went: cash or card.")]),
 (("Запишіть витрату", "Record an expense"), (22.4, 71.5, 92.6), [("Сфотографуйте чек, щоб не загубився.", "Take a photo of the receipt so it is never lost."), ("Прив'яжіть витрату до об'єкта.", "Link the expense to a job."), ("Тип підбереться сам за назвою.", "The type is picked from the name.")]),
 (("Побачте, скільки заробили", "See what you earned"), (57.3, 67.1, 79), [("Матеріали й робота людей уже враховані.", "Materials and labour are already counted."), ("Частина прибутку відкладена на загальні потреби.", "Part of the profit is set aside for shared costs."), ("Стільки припадає кожному співвласнику.", "This is each co-owner’s share.")]),
 (("Тримайте всі об'єкти перед очима", "Keep every job in view"), (18.8, 59.3, 76), [("Скільки днів лишилося до здачі.", "Days left until handover."), ("Скільки клієнт ще винен.", "How much the client still owes."), ("На якому етапі робота.", "The stage the job is at.")]),
 (("Не забудьте докупити", "Don’t forget to buy it"), (25.2, 61, 80.2), [("Купили — впишіть ціну, і вона стане витратою об'єкта.", "Bought it? Enter the price and it becomes an expense of that job."), ("Доробили — поставте галочку.", "Finished it? Tick the box."), ("Виберіть гаманець, з якого платили.", "Choose the wallet you paid from.")]),
 (("Знайте, кому скільки винні", "Know who you owe"), (15, 27, 49.7), [("Гортайте місяці.", "Browse the months."), ("Скільки ще треба виплатити людям.", "How much you still have to pay your people."), ("Зелене — людина працювала цього дня.", "Green means the person worked that day.")]),
 (("Рахуйте гроші в кожному гаманці", "Count the money in every wallet"), (4.4, 29.6, 90.6), [("Усе разом, у гривнях.", "The total, in hryvnias."), ("Долари та євро окремо.", "Dollars and euros separately."), ("Обміняли валюту чи зняли з картки — запишіть тут.", "Exchanged currency or withdrew cash? Record it here.")])]
def show():
    n = len(SLIDES); out = ''
    for i, (t, ys, cap) in enumerate(SLIDES, 1):
        dots = ''.join(f'<span class="mb-dot" style="top:{y}%" aria-hidden="true">{k}</span>' for k, y in enumerate(ys, 1))
        out += (f'<li class="mb-slide" id="s{i}"><div class="mb-pic"><img src="/img/mebli/p{i}.jpg" alt="{html.escape(T(*t))}" width="640" height="1050"{" loading=" + chr(34) + "lazy" + chr(34) if i > 2 else ""}>{dots}</div>'
                f'<div class="mb-cap"><p class="mb-num">{i} / {n}</p><h3>{T(*t)}</h3><ol>' + ''.join('<li>' + T(*c) + '</li>' for c in cap) + '</ol></div></li>')
    prev, nxt = T("Попередній екран", "Previous screen"), T("Наступний екран", "Next screen")
    return (f'<section class="mb-sec" id="how"><div class="mb-in"><div class="mb-showhead"><h2>{T("Як це працює", "How it works")}</h2><div class="mb-nav"><button type="button" data-show="-1" aria-label="{prev}">←</button><button type="button" data-show="1" aria-label="{nxt}">→</button></div></div>'
            f'<ul class="mb-show" tabindex="0" aria-label="{T("Екрани MebliBook", "MebliBook screens")}">{out}</ul></div></section>')

def mebli(c):
    sale = c.get('sale'); app, buy = c['app'], c.get('buy'); r = c['rate']; P = c['price']
    go = f'<a href="{app}" class="mb-btn">{T("Спробувати 30 днів", "Try it for 30 days")}</a>'
    b2 = f'<a href="{buy}" class="mb-btn mb-btn-o">{T("Купити", "Buy")}</a>' if buy else f'<a href="#price" class="mb-btn mb-btn-o">{T("Скільки коштує", "See the price")}</a>'
    if not sale:   # before the sale: what it is and how it works; no price, no trial button
        go = f'<a href="#how" class="mb-btn">{T("Подивитися, як працює", "See how it works")}</a>'
        b2 = f'<a href="https://www.instagram.com/fabriture_lviv/" class="mb-btn mb-btn-o" target="_blank" rel="noopener">{T("Написати в Instagram", "Message us on Instagram")}</a>'
    pains = [("Завдаток за одну кухню пішов на плиту для іншої, і де чиї гроші — вже не згадати.", "The deposit for one kitchen paid for boards for another, and nobody remembers whose money is whose."),
             ("Об'єкт здали, а скільки на ньому заробили — так ніхто й не порахував.", "The job is done, and nobody ever worked out what it earned."),
             ("Чеки в бардачку, терміни в голові, домовленості в месенджері.", "Receipts in the glovebox, deadlines in your head, agreements in a messenger."),
             ("На монтажі з'ясовується, що петлі забули докупити.", "At the installation you find out nobody bought the hinges.")]
    rows = [("quote2", ("Прорахунок: роботи, матеріали й сума", "Quote: work, materials and total"),
             ("Прорахунок, який не соромно надіслати", "A quote you can be proud to send"),
             ("Один раз заносите свій прайс, далі вибираєте позиції й кількість. Клієнт отримує PDF з вашим логотипом і контактами.", "Enter your price list once, then pick items and quantities. The client gets a PDF with your logo and contacts."))]
    feats = [(("Календар", "Calendar"), ("Заміри, монтажі й дні зарплати.", "Measurements, installations and paydays.")),
             (("Чеки", "Receipts"), ("Фото чека зберігається біля витрати на вашому Google Диску.", "The receipt photo is kept with the expense, on your Google Drive.")),
             (("Excel", "Excel"), ("Увесь облік можна вивантажити однією таблицею.", "Export all your records as one spreadsheet."))]
    safe = [(("Працює без інтернету", "Works offline"), ("На об'єкті немає зв'язку — записуйте далі. Копія оновиться, коли він з'явиться.", "No signal on site? Keep writing. The copy updates once you are back online.")),
            (("Записи лишаються у вас", "Your records stay with you"), ("Вони на вашому пристрої та у вашій папці на Google Диску. На наші сервери вони не потрапляють.", "They live on your device and in your own Google Drive folder. They never reach our servers.")),
            (("Без підписки", "No subscription"), ("Ліцензію купуєте один раз.", "You buy the licence once."))]
    faq = [(("На чому працює?", "What does it run on?"), ("На iPhone, iPad, Android, Windows і Mac. Відкриваєте в браузері й додаєте іконку на екран. Мова застосунку — українська.", "iPhone, iPad, Android, Windows and Mac. Open it in the browser and add the icon to your screen. The app itself is in Ukrainian.")),
           (("Що буде після 30 днів?", "What happens after 30 days?"), ("Якщо не купите, усі записи залишаться: їх можна дивитися й вивантажити. Додавати нові можна буде після покупки.", "If you don’t buy, all your records stay: you can view and export them. Adding new ones needs a licence.")),
           (("Чи бачите ви мої записи?", "Can you see my records?"), ("Ні. MebliBook має доступ лише до файлів, які сам створив на вашому Диску, а ми їх не отримуємо.", "No. MebliBook can only open the files it created on your Drive, and we do not receive them.")),
           (("Купив новий телефон. Що робити?", "I got a new phone. What now?"), ("Відкрийте MebliBook і увійдіть тим самим акаунтом Google. Записи підтягнуться.", "Open MebliBook and sign in with the same Google account. Your records will come back.")),
           (("Чи можна без Google?", "Can I use it without Google?"), ("Так. Тоді записи є тільки на цьому пристрої, і копію у файл треба зберігати самому: застосунок про це нагадує. Для ключа після покупки вхід через Google потрібен.", "Yes. Your records then exist on this device only, and you save a backup file yourself; the app reminds you. The licence key does need a Google sign-in.")),
           (("А якщо не підійде?", "What if it doesn’t suit me?"), ("Спершу 30 днів безкоштовно. Якщо вже купили й передумали, протягом 14 днів повернемо гроші.", "You get 30 free days first. If you have already bought it and changed your mind, we refund you within 14 days."))]
    if not sale:
        faq = [x for x in faq if x[0][0] not in ("Що буде після 30 днів?", "А якщо не підійде?")]
        faq = [(t, ("Так. Тоді записи є тільки на цьому пристрої, і копію у файл треба зберігати самому: застосунок про це нагадує.", "Yes. Your records then exist on this device only, and you save a backup file yourself; the app reminds you.")) if t[0] == "Чи можна без Google?" else (t, d) for t, d in faq]
        safe = safe[:2] + [(("Копія завжди під рукою", "A copy at hand"), ("Усі записи можна зберегти одним файлом або вивантажити в Excel.", "Save all your records as one file or export them to Excel."))]
    q = lambda t: T(*t)
    price = lambda name, n, items, note='': f'<div class="mb-card mb-price"><h3>{name}</h3><div class="mb-uah">{uah(n, r)}</div><div class="mb-usd">{usd(n)}</div><ul>{"".join("<li>" + i + "</li>" for i in items)}</ul>{note}</div>'
    base = [q(("Об'єкти, гроші, терміни", "Jobs, money, deadlines")), q(("Люди, календар, «Докупити»", "People, calendar, shopping list")), q(("Усі ваші пристрої", "All your devices"))]
    add = [q(("Ваш прайс", "Your price list")), q(("Прорахунок і акт для клієнта", "Quote and completion certificate for the client")), q(("PDF з вашим логотипом", "PDF with your logo"))]
    return f"""<section class="mb-hero"><div>
<p class="mb-name">MebliBook</p>
<h1>{T("Облік для тих, хто робить меблі", "Bookkeeping for people who make furniture")}</h1>
<p class="mb-lead">{T("Видно, скільки ви заробили на кожному об'єкті, хто ще винен і що пора здавати. З телефона, навіть без інтернету.", "See what each job earned, who still owes you and what is due. From your phone, even offline.")}</p>
<div class="mb-row">{go}{b2}</div>
<p class="mb-small">{T("30 днів безкоштовно. Картка не потрібна.", "30 days free. No card needed.") if sale else T("Скоро. Зараз перевіряємо застосунок у роботі.", "Coming soon. We are testing the app at work.")}</p>
</div>{shot("home", "MebliBook на телефоні: головний екран", "MebliBook on a phone: the home screen").replace(LAZY, "")}</section>
<section class="mb-band"><div class="mb-in"><h2>{T("Знайомо?", "Sound familiar?")}</h2><ul class="mb-pains">{"".join("<li>" + q(p) + "</li>" for p in pains)}</ul></div></section>
{show()}
<section class="mb-sec mb-line"><div class="mb-in">{"".join(f'<div class="mb-feat"><div><h2>{q(t)}</h2><p>{q(d)}</p>' + (f'<p class="mb-tag">{T("Доповнення «Прорахунки й PDF»", "“Quotes and PDF” add-on")}</p>' if n == "quote2" else "") + f'</div>{shot(n, *a)}</div>' for n, a, t, d in rows)}</div></section>
<section class="mb-band"><div class="mb-in"><h2>{T("Що ще є", "Also inside")}</h2><div class="mb-grid">{"".join(f"<div><h3>{q(t)}</h3><p>{q(d)}</p></div>" for t, d in feats)}</div></div></section>
<section class="mb-sec"><div class="mb-in"><h2>{T("Чому можна довірити свої цифри", "Why you can trust it with your numbers")}</h2><div class="mb-grid">{"".join(f"<div><h3>{q(t)}</h3><p>{q(d)}</p></div>" for t, d in safe)}</div></div></section>
{"" if not sale else f'''<section class="mb-band" id="price"><div class="mb-in"><h2>{T("Ціна", "Price")}</h2>
<p class="mb-lead">{T("Платите один раз. Це ціна для перших 20 майстрів, далі буде дорожче.", "You pay once. This is the price for the first 20 makers; after that it goes up.")}</p>
<div class="mb-prices">{price("MebliBook", P["base"], base)}{price(T("Доповнення «Прорахунки й PDF»", "“Quotes and PDF” add-on"), P["addon"], add)}{price(T("Разом", "Both together"), P["bundle"], [T("MebliBook і доповнення", "MebliBook and the add-on"), T("Дешевше, ніж окремо", "Cheaper than buying separately")])}</div>
<p class="mb-small">{T("Оплата проходить у доларах за курсом вашого банку, сума в гривні приблизна.", "Payment is in US dollars at your bank’s rate; the hryvnia amount is approximate.")} <a href="/povernennia/">{T("Повернення коштів", "Refunds")}</a></p>
<div class="mb-row">{go}{b2 if buy else ""}</div></div></section>'''}
<section class="mb-sec"><div class="mb-in mb-faq"><h2>{T("Питання", "Questions")}</h2>{"".join(f"<details><summary>{q(t)}</summary><p>{q(d)}</p></details>" for t, d in faq)}</div></section>
<section class="mb-end"><h2>{T("Занесіть один об'єкт і подивіться самі", "Enter one job and see for yourself") if sale else T("Хочете спробувати серед перших? Напишіть нам", "Want to be among the first to try it? Write to us")}</h2>{go if sale else b2}</section>
"""

H = '<div style="padding-top: 28px; border-top: 1px solid #DDD0B6"><h2 style="margin: 0 0 10px; font-size: 22px; font-weight: 700; color: #2B241D">%s</h2>%s</div>'
def p(*t): return f'<p style="margin: 0 0 10px; font-size: 18px; line-height: 1.65; color: #4A3E32">{T(*t)}</p>'
MAIL = '<p style="margin: 0; font-size: 18px"><a href="mailto:info@fabriture.com">info@fabriture.com</a></p>'

def refunds():
    return ('<section style="padding: 88px clamp(20px, 4vw, 64px) 72px; display: flex; flex-direction: column; gap: 36px; max-width: 820px"><h1 style="margin: 0; font-size: clamp(38px, 5vw, 58px); line-height: 1.05; font-weight: 800; color: #2B241D">' + T("Повернення коштів", "Refunds") + '</h1>'
        + H % (T("Коли повертаємо", "When we refund"), p("Ви купили MebliBook або доповнення до нього й передумали. Напишіть нам протягом 14 днів від дня оплати, і ми повернемо всю суму. Причину пояснювати не треба.", "You bought MebliBook or its add-on and changed your mind. Write to us within 14 days of payment and we will refund the full amount. You don’t have to give a reason."))
        + H % (T("Як повернути", "How to ask"), p("Надішліть листа з пошти, на яку купували, або вкажіть її в листі. Якщо є номер замовлення, додайте і його.", "Write from the email address you used to buy, or mention it in the message. Add the order number if you have it.") + MAIL)
        + H % (T("Коли прийдуть гроші", "When the money arrives"), p("Гроші повертаються на ту саму картку чи рахунок, з якого ви платили. Скільки це триватиме, залежить від вашого банку.", "The money goes back to the card or account you paid from. How long it takes depends on your bank."))
        + H % (T("Що буде із записами", "What happens to your records"), p("Вони залишаться у вас: на пристрої та на вашому Google Диску. Після повернення їх можна дивитися й вивантажити, а додавати нові — ні.", "They stay with you, on your device and on your Google Drive. After a refund you can view and export them, but not add new ones."))
        + H % (T("Якщо повертаєте лише доповнення", "If you return only the add-on"), p("MebliBook працюватиме далі, закриється тільки доповнення.", "MebliBook keeps working; only the add-on closes."))
        + '</section>')

def privacy():
    li = lambda *t: f'<li>{T(*t)}</li>'
    ul = lambda *x: '<ul style="margin: 0 0 10px; padding-left: 22px; font-size: 18px; line-height: 1.65; color: #4A3E32">' + ''.join(x) + '</ul>'
    g = '<a href="https://developers.google.com/terms/api-services-user-data-policy" target="_blank" rel="noopener">Google API Services User Data Policy</a>'
    return ('<div id="meblibook" style="padding-top: 28px; border-top: 2px solid #6F5A44"><h2 style="margin: 0; font-size: 30px; font-weight: 800; color: #2B241D">' + T("Застосунок MebliBook", "The MebliBook app") + '</h2></div>'
        + H % (T("Що MebliBook отримує від Google", "What MebliBook gets from Google"), p("Увійти через Google можна за бажанням. Якщо ви входите, застосунок просить дві речі:", "Signing in with Google is optional. If you do, the app asks for two things:")
            + ul(li("адресу вашої пошти — щоб показати, під ким ви увійшли, і перевірити, що ключ ліцензії виданий саме вам;", "your email address, to show which account is signed in and to check that the licence key was issued to you;"),
                 li("доступ лише до файлів, які створив сам MebliBook на вашому Google Диску. Інших файлів він не бачить.", "access only to the files MebliBook itself created on your Google Drive. It cannot see any other files.")))
        + H % (T("Де лежать ваші записи", "Where your records are kept"), p("Об'єкти, гроші, фото чеків та інші записи зберігаються на вашому пристрої та в папці MebliBook на вашому Google Диску. Застосунок звертається до Диска прямо з вашого пристрою. На наші сервери записи не потрапляють, і ми не можемо їх прочитати.", "Jobs, money, receipt photos and other records are kept on your device and in the MebliBook folder on your Google Drive. The app talks to Drive directly from your device. Your records do not go to our servers and we cannot read them.")
            + p("Щоб прочитати суму з фото чека або зробити PDF, застосунок створює тимчасовий файл на вашому ж Диску, а потім його видаляє.", "To read the total from a receipt photo or to make a PDF, the app creates a temporary file on your own Drive and then deletes it."))
        + H % (T("Що зберігаємо ми", "What we keep"), p("Для пробного місяця й ліцензії ми зберігаємо зашифрований відбиток вашої пошти, дату початку, номер замовлення і ключ, у якому вказана ваша пошта. Дані картки бачить лише платіжний сервіс, ми їх не отримуємо.", "For the trial month and the licence we keep a hashed form of your email, the start date, the order number and the key, which contains your email. Card details are seen only by the payment service; we never receive them."))
        + H % (T("Чого ми не робимо", "What we don’t do"), p("Не продаємо дані, отримані від Google, не показуємо за ними рекламу, не передаємо їх іншим і не навчаємо на них штучний інтелект.", "We do not sell data received from Google, use it for advertising, pass it on to others or train AI on it.")
            + f'<p style="margin: 0; font-size: 18px; line-height: 1.65; color: #4A3E32"><span>{T("Використання й передача даних, отриманих від Google API, відповідають правилам", "MebliBook’s use and transfer of information received from Google APIs adheres to the")}</span> {g}<span>{T(", зокрема вимогам обмеженого використання (Limited Use).", ", including the Limited Use requirements.")}</span></p>')
        + H % (T("Як усе видалити", "How to delete everything"), p("Видаліть папку MebliBook на своєму Google Диску й дані сайту mebli.fabriture.com у браузері. Доступ застосунку до Google можна забрати в налаштуваннях акаунта Google, розділ «Сторонні застосунки й сервіси». Щоб ми видалили дані про ліцензію, напишіть нам.", "Delete the MebliBook folder on your Google Drive and the site data of mebli.fabriture.com in your browser. You can withdraw the app’s access in your Google account settings, under “Third-party apps and services”. To have your licence data deleted, write to us.") + MAIL))
SEO = {'/mebli/': (T('MebliBook — облік для меблярів · Fabriture', 'MebliBook — bookkeeping for furniture makers · Fabriture'), T("Прибуток з кожного об'єкта, борги клієнтів, терміни, люди й прорахунки. Працює на телефоні без інтернету.", "Profit per job, client debts, deadlines, people and quotes. Works on your phone offline.")),
       '/povernennia/': (T('Повернення коштів — Fabriture', 'Refunds — Fabriture'), T('Як повернути гроші за MebliBook: 14 днів від дня оплати, без пояснень.', 'How to get a refund for MebliBook: 14 days from payment, no reason needed.'))}
