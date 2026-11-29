#!/usr/bin/env python3
"""Збирає розділ «Статті» сайту lyubchych.com.ua.

Структура:
  statti/articles.json   — список статей (новіші першими):
      {"slug": "...", "title": "...", "date": "2026-11-29", "tag": "ДТП",
       "summary": "1-2 речення", "description": "мета-опис до 160 символів"}
  statti/src/<slug>.html — тіло статті (HTML без <html>/<head>, починається з <p class="lead">)

Скрипт створює statti/<slug>.html для кожної статті, statti/index.html (список)
і sitemap.xml у корені сайту. Запуск: python3 tools/build_statti.py (з кореня сайту).
"""
import json, html, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST = os.path.join(ROOT, 'statti')
SITE = 'https://lyubchych.com.ua'
MONTHS = ['січня','лютого','березня','квітня','травня','червня','липня','серпня','вересня','жовтня','листопада','грудня']

HEAD = '''<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="{ogtype}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Spectral:wght@500;600;700&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/statti/style.css">
{extra}
</head>
<body>
<header><div class="bar">
 <a class="logo" href="/"><img src="/img/mark.jpg" alt="">Адвокат Любчич Василь</a>
 <nav><a href="/#services">Послуги</a><a href="/#dtp">ДТП</a><a href="/statti/">Статті</a><a href="/#contacts">Контакти</a></nav>
 <a class="tel" href="tel:+380995196339">099 519 63 39</a>
</div></header>
<main>
'''

CTA = '''
<section class="cta">
 <h2>Потрібна допомога у вашій ситуації?</h2>
 <p>Перша онлайн-консультація безоплатна. Розкажіть, що сталося, і я поясню, які у вас є варіанти.</p>
 <div class="btns"><a class="btn b1" href="tel:+380995196339">Зателефонувати: 099 519 63 39</a><a class="btn b2" href="https://wa.me/380995196339">Написати у WhatsApp</a></div>
</section>
'''

FOOT = '''</main>
<footer>© {year} Адвокат Любчич Василь Станіславович, Луцьк. Свідоцтво серія ВЛ № 1315.<br>
Статті мають інформаційний характер і не є юридичною консультацією у вашій справі. Законодавство змінюється, тож перевіряйте актуальність норм.</footer>
</body>
</html>
'''

def hdate(d):
    y, m, dd = map(int, d.split('-'))
    return f'{dd} {MONTHS[m-1]} {y}'

def main():
    arts = json.load(open(os.path.join(ST, 'articles.json'), encoding='utf-8'))
    arts.sort(key=lambda a: a['date'], reverse=True)
    year = datetime.date.today().year
    for a in arts:
        body = open(os.path.join(ST, 'src', a['slug'] + '.html'), encoding='utf-8').read()
        url = f"{SITE}/statti/{a['slug']}.html"
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a['title'],
              "datePublished": a['date'], "inLanguage": "uk",
              "author": {"@type": "Person", "name": "Любчич Василь Станіславович", "jobTitle": "Адвокат"},
              "publisher": {"@type": "Organization", "name": "Адвокат Любчич Василь", "url": SITE}}
        extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
        page = HEAD.format(title=html.escape(a['title']) + ' | Адвокат Любчич Василь', desc=html.escape(a['description']),
                           url=url, ogtype='article', extra=extra)
        page += f'<article>\n<span class="tag">{html.escape(a["tag"])}</span>\n<h1>{html.escape(a["title"])}</h1>\n'
        page += f'<div class="meta">{hdate(a["date"])} · Адвокат Василь Любчич</div>\n{body}\n</article>\n'
        page += CTA + '<p><a href="/statti/">← Усі статті</a></p>\n' + FOOT.format(year=year)
        open(os.path.join(ST, a['slug'] + '.html'), 'w', encoding='utf-8').write(page)

    items = ''.join(
        f'<a class="item" href="/statti/{a["slug"]}.html"><span class="tag">{html.escape(a["tag"])}</span>'
        f'<h2>{html.escape(a["title"])}</h2><p>{html.escape(a["summary"])}</p>'
        f'<p style="margin-top:8px;font-size:14px">{hdate(a["date"])}</p></a>' for a in arts)
    idx = HEAD.format(title='Статті адвоката про ДТП, сімейні та кримінальні справи | Адвокат Любчич Василь',
                      desc='Практичні статті адвоката з Луцька: відшкодування шкоди після ДТП, страхові виплати, аліменти, розлучення, адміністративні та кримінальні справи.',
                      url=SITE + '/statti/', ogtype='website', extra='')
    idx += '<h1>Статті</h1>\n<p class="lead">Пояснюю закон простою мовою: що робити після ДТП, як отримати повне відшкодування, як захистити свої права в сімейних, адміністративних і кримінальних справах.</p>\n'
    idx += f'<div class="list">{items}</div>\n' + CTA + FOOT.format(year=year)
    open(os.path.join(ST, 'index.html'), 'w', encoding='utf-8').write(idx)

    urls = [SITE + '/', SITE + '/statti/'] + [f"{SITE}/statti/{a['slug']}.html" for a in arts]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n'
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
    open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    print(f'OK: {len(arts)} статей')

if __name__ == '__main__':
    main()
