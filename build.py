# -*- coding: utf-8 -*-
"""Сборка статического сайта КУРСОР: python build.py"""

import html
import json
import pathlib
import re

from covers import cover_svg
from site_data import (
    ALL_COURSES, BRAND, CATEGORIES, CATEGORY_COUNTS, COURSES, COURSES_BY_SLUG,
    DEMO_COURSE, GITHUB_USER, MAX_PRICE, MIN_PRICE, REPO_URL, SITE_URL,
    SUBSCRIPTION, TOTAL_LESSONS, TOTAL_PRICE,
)

ROOT = pathlib.Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
ASSETS = ROOT / "assets"

SHORT = {
    "demo": "Бесплатный демо",
    "html": "HTML с нуля",
    "css": "CSS: вёрстка",
    "javascript": "JavaScript",
    "git-github": "Git и GitHub",
    "python": "Python для начинающих",
    "python-bots": "Python: Telegram-боты",
    "smm": "SMM для IT",
    "sql": "SQL и базы данных",
    "react": "React: интерфейсы",
    "ai": "Нейросети для разработчика",
}

LOGO_MARK = (
    '<span class="logo-mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none">'
    '<path d="M5.2 3.4 19.6 12l-6.9 1.9L9.3 20.8 5.2 3.4Z" fill="currentColor"/>'
    '</svg></span>'
)


def esc(value):
    return html.escape(str(value), quote=True)


def head(title, description, prefix="", extra_css=(), body_class="", body_style="", canonical="", noindex=False, scripts=True):
    css = ["fonts.css", "style.css", "sections.css", "pages.css", *extra_css]
    links = "\n  ".join(f'<link rel="stylesheet" href="{prefix}assets/css/{f}">' for f in css)
    script_tags = ""
    if scripts:
        script_tags = (
            f'\n  <script src="{prefix}assets/js/data.js" defer></script>'
            f'\n  <script src="{prefix}assets/js/app.js" defer></script>'
        )
    canonical_url = canonical or (SITE_URL + "index.html")
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow">'
    style_attr = f' style="{esc(body_style)}"' if body_style else ""
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="theme-color" content="#0b0c0e">
  <meta name="kursor-base" content="{prefix}">
  <link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">
  <link rel="canonical" href="{esc(canonical_url)}">
  {robots}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="КУРСОР">
  <meta property="og:locale" content="ru_RU">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical_url)}">
  <meta property="og:image" content="{SITE_URL}assets/og-image.png">
  <meta name="twitter:card" content="summary_large_image">
  <script>document.documentElement.classList.add('js');</script>
  {links}{script_tags}
</head>
<body class="{body_class}"{style_attr}>
  <a class="skip-link" href="#main">Перейти к содержимому</a>
'''


def site_header(prefix="", home_href=None):
    home = home_href if home_href is not None else f"{prefix}index.html"
    return f'''<header class="site-header" id="siteHeader">
    <div class="wrap header-inner">
      <a class="logo" href="{home}" aria-label="КУРСОР — на главную">
        {LOGO_MARK}
        <span class="logo-word">КУРСОР</span>
      </a>
      <nav class="main-nav" aria-label="Основная навигация">
        <a href="{prefix}courses/demo.html" class="nav-demo">Демо</a>
        <a href="{prefix}index.html#courses">Курсы</a>
        <a href="{prefix}index.html#subscription">Подписка</a>
        <a href="{prefix}index.html#format">Как учимся</a>
        <a href="{prefix}index.html#faq">Вопросы</a>
      </nav>
      <div class="header-actions">
        <a class="user-chip" data-account-link href="{prefix}account.html" hidden>
          <span data-user-initial>Я</span><span data-user-name>Аккаунт</span>
        </a>
        <button class="btn btn-ghost-light btn-sm header-login" type="button" data-open-auth>Войти</button>
        <a class="btn btn-lime btn-sm header-cta" href="{prefix}index.html#courses">К курсам <span class="arr arr-down" aria-hidden="true">↓</span></a>
        <button class="burger" type="button" aria-label="Открыть меню" aria-expanded="false" aria-controls="mobileMenu">
          <span></span><span></span>
        </button>
      </div>
    </div>
  </header>
  <div class="mobile-menu" id="mobileMenu" hidden>
    <nav aria-label="Мобильная навигация">
      <a href="{prefix}courses/demo.html">Бесплатный демо <span>0 ₽</span></a>
      <a href="{prefix}index.html#courses">Курсы <span>10</span></a>
      <a href="{prefix}index.html#subscription">Подписка <span>0 ₽</span></a>
      <a href="{prefix}index.html#format">Как учимся <span>→</span></a>
      <a href="{prefix}index.html#faq">Вопросы <span>?</span></a>
      <a href="{prefix}account.html">Личный кабинет <span>↗</span></a>
    </nav>
    <div class="mobile-menu-actions">
      <a class="btn btn-lime btn-block" href="{prefix}index.html#courses">Выбрать курс</a>
      <button class="btn btn-outline-light btn-block" type="button" data-open-auth>Войти в аккаунт</button>
    </div>
  </div>'''


def site_footer(prefix=""):
    course_links = (
        f'<li><a href="{prefix}courses/demo.html">00 · Бесплатный демо</a></li>\n          '
        + "\n          ".join(
            f'<li><a href="{prefix}courses/{c["slug"]}.html">{c["num"]} · {esc(SHORT[c["slug"]])}</a></li>' for c in COURSES[:4]
        )
    )
    return f'''<footer class="site-footer">
    <div class="wrap footer-top">
      <div class="footer-brand">
        <a class="logo" href="{prefix}index.html" aria-label="КУРСОР — на главную">
          {LOGO_MARK}
          <span class="logo-word">КУРСОР</span>
        </a>
        <p>10 практических курсов по программированию, вёрстке, ботам и продвижению IT-продуктов. Учись в своём темпе и собирай портфолио.</p>
        <a class="footer-gh" href="{REPO_URL}" target="_blank" rel="noopener">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56v-2c-3.2.7-3.87-1.36-3.87-1.36-.52-1.33-1.28-1.69-1.28-1.69-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.75 2.69 1.25 3.35.96.1-.75.4-1.25.73-1.54-2.55-.29-5.23-1.28-5.23-5.68 0-1.25.45-2.28 1.18-3.08-.12-.29-.51-1.46.11-3.04 0 0 .96-.31 3.15 1.18a10.9 10.9 0 0 1 5.74 0c2.18-1.49 3.14-1.18 3.14-1.18.63 1.58.24 2.75.12 3.04.73.8 1.18 1.83 1.18 3.08 0 4.41-2.69 5.38-5.25 5.67.41.35.78 1.05.78 2.13v3.16c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z"/></svg>
          GitHub проекта
        </a>
      </div>
      <div class="footer-col">
        <h4>Начать учиться</h4>
        <ul>
          {course_links}
          <li><a href="{prefix}index.html#courses">Все 10 курсов →</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h4>Разделы</h4>
        <ul>
          <li><a href="{prefix}index.html#courses">Каталог курсов</a></li>
          <li><a href="{prefix}index.html#subscription">Подписка и цены</a></li>
          <li><a href="{prefix}index.html#format">Как устроено обучение</a></li>
          <li><a href="{prefix}index.html#faq">Частые вопросы</a></li>
          <li><a href="{prefix}account.html">Личный кабинет</a></li>
        </ul>
      </div>
      <div class="footer-col footer-price">
        <h4>Цены без звёздочек</h4>
        <p>Курсы отдельно: <b>от {MIN_PRICE} ₽ до {MAX_PRICE} ₽</b>, доступ навсегда.<br>
        Подписка: <b>{SUBSCRIPTION["monthly"]} ₽/мес</b> или <b>{SUBSCRIPTION["annual"]} ₽/год</b>.<br>
        <span class="lime">Все 10 курсов внутри подписки — 0 ₽ доплат.</span></p>
      </div>
    </div>
    <div class="wrap footer-bottom">
      <span>© 2026 КУРСОР. Учись. Пиши код. Расти.</span>
      <span class="demo-dot">Демо-режим: оплата имитируется, деньги не списываются</span>
    </div>
  </footer>'''


def course_card(c, prefix=""):
    href = f"{prefix}courses/{c['slug']}.html"
    search = " ".join([c["title"], c["category"], c["desc"], c["level"], *c["tags"]]).lower()
    return f'''<article class="course-card" data-course-card data-slug="{c["slug"]}" data-category="{esc(c["category"])}" data-price="{c["price"]}" data-popular="{c["popular"]}" data-search="{esc(search)}">
        <div class="cover">
          {cover_svg(c)}
          <span class="cover-chip left">{c["num"]}</span>
          <span class="cover-chip right">{esc(c["category"])}</span>
          <span class="cover-free">0 ₽ в подписке</span>
        </div>
        <div class="course-body">
          <h3 class="course-title"><a href="{href}">{esc(c["title"])}</a></h3>
          <p class="course-desc">{esc(c["desc"])}</p>
          <div class="course-meta">
            <span>{c["modules_count"]} модуля</span><i class="sep"></i>
            <span>{c["lessons_count"]} уроков</span><i class="sep"></i>
            <span>{c["hours"]} ч</span><i class="sep"></i>
            <span>{esc(c["level"])}</span>
          </div>
          <div class="course-footer">
            <div>
              <div class="price-now">{c["price"]} ₽</div>
              <span class="price-note">навсегда · 0 ₽ с подпиской</span>
            </div>
            <span class="go-btn" aria-hidden="true">↗</span>
          </div>
        </div>
      </article>'''


def promo_tile(prefix=""):
    return f'''<aside class="promo-tile" id="promoTile" data-promo-tile>
        <div class="promo-content">
          <span class="promo-kicker">Выгоднее всего</span>
          <h3>Не выбирай один — забери все 10 курсов</h3>
          <p>По отдельности каталог стоит {TOTAL_PRICE:,} ₽. Подписка открывает все курсы сразу: без доплат за самые дорогие и с новыми курсами внутри.</p>
        </div>
        <div class="promo-bottom">
          <div class="promo-price"><b>от {SUBSCRIPTION["annual_per_month"]} ₽/мес</b>при оплате за год · {SUBSCRIPTION["annual"]} ₽</div>
          <button class="btn btn-lime" type="button" data-checkout="subscription">Оформить подписку <span class="arr" aria-hidden="true">→</span></button>
        </div>
      </aside>'''.replace(f"{TOTAL_PRICE:,}", f"{TOTAL_PRICE:,}".replace(",", " "))


def demo_banner():
    return f'''<a class="demo-banner" href="courses/demo.html" data-reveal>
        <span class="db-cover" aria-hidden="true">{cover_svg(DEMO_COURSE)}</span>
        <span class="db-copy">
          <span class="db-badge">✦ Бесплатно всем · без подписки и регистрации</span>
          <strong>Общий демо-курс: первый шаг в IT</strong>
          <span>3 урока · 1 час · попробуй обучение до покупки и собери первую страницу</span>
        </span>
        <span class="db-go">Пройти демо <span aria-hidden="true">→</span></span>
      </a>'''


def replace_between(text, start, end, replacement):
    a = text.find(start)
    if a == -1:
        return text
    a += len(start)
    b = text.find(end, a)
    if b == -1:
        return text
    return text[:a] + replacement + text[b:]


def demo_overrides(page):
    """Адаптируем шаблон страницы курса под бесплатный демо-курс."""
    page = replace_between(
        page,
        '<div class="course-hero-actions">',
        '</div>\n          <p class="course-hero-note">',
        '<button class="btn btn-lime btn-lg" type="button" data-course-primary data-slug="demo">Начать бесплатно <span class="arr" aria-hidden="true">→</span></button>\n          ',
    )
    page = replace_between(
        page,
        '<p class="course-hero-note">',
        '</p>',
        'Демо-курс открыт <b>всем бесплатно</b>: без подписки, оплаты и регистрации. Прогресс сохранится в этом браузере.',
    )
    page = replace_between(
        page,
        '<div class="hero-price-ticket">',
        '</div>\n          <div class="round-sticker"',
        '<div><span class="hpt-old">для всех</span><span class="hpt-price">0 ₽</span></div>\n            <span class="hpt-sep" aria-hidden="true"></span>\n            <span class="hpt-free">✓ без подписки</span>\n          '
    )
    page = replace_between(
        page,
        '<aside class="course-aside" aria-label="Доступ к курсу">',
        '</aside>',
        '''<div class="access-card">
            <span class="access-kicker">Бесплатный демо</span>
            <div class="access-price"><b>0 ₽</b><span>всем желающим</span></div>
            <p>Попробуй, как устроено обучение, прежде чем выбирать подписку или покупать курс. Никаких условий и платежей.</p>
            <ul class="access-perks">
              <li>Без регистрации и подписки</li>
              <li>3 коротких урока и практика</li>
              <li>Первый проект за час</li>
            </ul>
            <button class="btn btn-lime btn-block" type="button" data-course-primary data-slug="demo">Начать бесплатно <span class="arr" aria-hidden="true">→</span></button>
            <div class="access-total"><span>После демо</span><b>10 курсов по подписке</b></div>
            <p class="access-note">Подписка от 499 ₽/мес при оплате за год · демо бесплатно всегда</p>
          </div>
        '''
    )
    page = page.replace("ВСЕ 10 КУРСОВ • 0 ₽ ДОПЛАТ • ", "БЕСПЛАТНЫЙ ДЕМО • 0 ₽ ВСЕМ • ")
    return page


def receipt_rows():
    rows = []
    for c in COURSES:
        rows.append(
            f'<div class="r-row"><span class="r-name"><i>{c["num"]}</i>{esc(SHORT[c["slug"]])}</span>'
            f'<span class="r-old">{c["price"]} ₽</span><span class="r-zero">0 ₽</span></div>'
        )
    return "\n            ".join(rows)


def catalog_chips():
    counts = {"Все": len(COURSES), **CATEGORY_COUNTS}
    labels = [("all", "Все"), *[(cat, cat) for cat in CATEGORIES]]
    out = []
    for value, label in labels:
        active = " is-active" if value == "all" else ""
        pressed = "true" if value == "all" else "false"
        out.append(
            f'<button class="chip{active}" type="button" data-filter="{value}" aria-pressed="{pressed}">'
            f'{esc(label)} <span class="chip-count">{counts[label]}</span></button>'
        )
    return "\n          ".join(out)


def module_word(n):
    mod10, mod100 = n % 10, n % 100
    if 10 < mod100 < 20:
        return "модулей"
    if mod10 == 1:
        return "модуль"
    if 2 <= mod10 <= 4:
        return "модуля"
    return "модулей"


def lessons_word(n):
    mod10, mod100 = n % 10, n % 100
    if 10 < mod100 < 20:
        return "уроков"
    if mod10 == 1:
        return "урок"
    if 2 <= mod10 <= 4:
        return "урока"
    return "уроков"


def hours_word(n):
    mod10, mod100 = n % 10, n % 100
    if 10 < mod100 < 20:
        return "часов"
    if mod10 == 1:
        return "час"
    if 2 <= mod10 <= 4:
        return "часа"
    return "часов"


def course_page_tokens(c, prefix="../"):
    lessons = c["lessons_count"]
    program = []
    for mi, m in enumerate(c["modules"]):
        is_open = " is-open" if mi == 0 else ""
        expanded = "true" if mi == 0 else "false"
        items = []
        n = mi * 3
        for li, lesson in enumerate(m["lessons"]):
            n += 1
            items.append(f'''<li class="lesson-item">
                  <span class="lesson-num">{n:02d}</span>
                  <div><h4>{esc(lesson["t"])}</h4><p>{esc(lesson["d"])}</p></div>
                </li>''')
        program.append(f'''<div class="program-module{is_open}" data-module>
            <button class="program-toggle" type="button" aria-expanded="{expanded}" aria-controls="module-{mi}">
              <span class="pt-left">
                <span class="pt-num">{mi + 1:02d}</span>
                <span><span class="pt-title">{esc(m["title"])}</span><span class="pt-meta">{len(m["lessons"])} урока · практика внутри</span></span>
              </span>
              <span class="pt-right"><span class="pt-arrow" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none"><path d="M3 6l5 5 5-5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span></span>
            </button>
            <div class="module-body" id="module-{mi}">
              <div class="module-body-inner">
                <ol class="lesson-list">
                {"".join(items)}
                </ol>
                <div class="module-foot">После модуля — короткая практика и разбор типичных ошибок</div>
              </div>
            </div>
          </div>''')
    outcomes = "\n        ".join(
        f'<div class="outcome-item"><span class="oc-check" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none"><path d="M3 8.5l3.2 3.2L13 4.5" stroke="#0b0c0e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></span><span>{esc(o)}</span></div>'
        for o in c["outcomes"]
    )
    # Похожие курсы: сначала та же категория, затем соседние по цене
    same_cat = [x for x in COURSES if x["category"] == c["category"] and x["slug"] != c["slug"]]
    others = sorted([x for x in COURSES if x["slug"] != c["slug"] and x not in same_cat], key=lambda x: abs(x["price"] - c["price"]))
    related = (same_cat + others)[:3]
    related_html = "\n        ".join(course_card(x, prefix) for x in related)
    return {
        "%%COVER_SVG%%": cover_svg(c),
        "%%SLUG%%": c["slug"],
        "%%CRUMB_TITLE%%": esc(c["title"]),
        "%%TITLE%%": esc(c["title"]),
        "%%LEAD%%": esc(c["lead"]),
        "%%CAT%%": esc(c["category"]),
        "%%NUM%%": c["num"],
        "%%PRICE%%": str(c["price"]),
        "%%LEVEL%%": esc(c["level"]),
        "%%HOURS%%": str(c["hours"]),
        "%%HOURS_WORD%%": hours_word(c["hours"]),
        "%%NUM_LABEL%%": "бесплатный демо · 00" if c == DEMO_COURSE else f"курс {c['num']} из 10",
        "%%FREE_PILL%%": "0 ₽ без подписки" if c == DEMO_COURSE else "0 ₽ с подпиской",
        "%%LESSONS%%": str(lessons),
        "%%LESSONS_WORD%%": lessons_word(lessons),
        "%%MODULES%%": str(c["modules_count"]),
        "%%MODULES_WORD%%": module_word(c["modules_count"]),
        "%%TOTAL_PRICE%%": f"{TOTAL_PRICE:,}".replace(",", " "),
        "%%OUTCOMES%%": outcomes,
        "%%PROGRAM%%": "\n          ".join(program),
        "%%PROJECT_TITLE%%": esc(c["project"]["title"]),
        "%%PROJECT_DESC%%": esc(c["project"]["desc"]),
        "%%RELATED%%": related_html,
        "%%MONTHLY%%": str(SUBSCRIPTION["monthly"]),
    }


def assign_ranks(courses):
    order = sorted(courses, key=lambda x: (-x["popular"], x["price"]))
    for i, c in enumerate(order, 1):
        c["rank"] = i


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def build():
    assign_ranks(COURSES)
    # ---------- data.js + data/courses.json ----------
    public_courses = []
    for c in COURSES:
        d = {k: c[k] for k in (
            "slug", "num", "title", "category", "price", "level", "hours", "accent", "accent_ink",
            "popular", "rank", "desc", "lead", "tags", "outcomes", "project", "modules",
            "lessons_count", "modules_count", "lesson_list",
        )}
        d["short"] = SHORT[c["slug"]]
        d["cover_svg"] = cover_svg(c)
        d["demo"] = False
        public_courses.append(d)
    demo = {k: DEMO_COURSE[k] for k in (
        "slug", "num", "title", "category", "price", "level", "hours", "accent", "accent_ink",
        "popular", "desc", "lead", "tags", "outcomes", "project", "modules",
        "lessons_count", "modules_count", "lesson_list",
    )}
    demo["short"] = SHORT["demo"]
    demo["cover_svg"] = cover_svg(DEMO_COURSE)
    demo["demo"] = True
    payload = {
        "brand": BRAND,
        "siteUrl": SITE_URL,
        "repoUrl": REPO_URL,
        "subscription": SUBSCRIPTION,
        "totalPrice": TOTAL_PRICE,
        "minPrice": MIN_PRICE,
        "maxPrice": MAX_PRICE,
        "totalLessons": TOTAL_LESSONS,
        "categories": CATEGORIES,
        "courses": public_courses,
        "demoCourse": demo,
    }
    js = "window.KURSOR_DATA = " + json.dumps(payload, ensure_ascii=False).replace("</", "<\\/") + ";\n"
    write(ASSETS / "js" / "data.js", js)
    write(ROOT / "data" / "courses.json", json.dumps(payload, ensure_ascii=False, indent=2))

    # ---------- index ----------
    tpl = (TEMPLATES / "index.html").read_text(encoding="utf-8")
    cards = "\n      ".join(course_card(c) for c in COURSES)
    title = f"КУРСОР — 10 IT-курсов от {MIN_PRICE} ₽. Все курсы входят в подписку"
    description = (
        f"10 практических курсов по программированию: HTML, CSS, JavaScript, Git и GitHub, Python, "
        f"Telegram-боты, SMM, SQL, React и нейросети. Цены от {MIN_PRICE} до {MAX_PRICE} ₽ навсегда, "
        f"все курсы бесплатны по подписке от {SUBSCRIPTION['annual_per_month']} ₽/мес."
    )
    replacements = {
        "<!-- HEAD -->": head(title, description, extra_css=(), body_class="page-home"),
        "<!-- HEADER -->": site_header("", home_href="#top"),
        "<!-- FOOTER -->": site_footer(""),
        "<!-- DEMO_BANNER -->": demo_banner(),
        "<!-- COURSE_CARDS -->": cards,
        "<!-- PROMO_TILE -->": promo_tile(),
        "<!-- RECEIPT_ROWS -->": receipt_rows(),
        "<!-- CATALOG_CHIPS -->": catalog_chips(),
        "%%TOTAL_PRICE%%": f"{TOTAL_PRICE:,}".replace(",", " "),
        "%%TOTAL_PRICE_RAW%%": str(TOTAL_PRICE),
        "%%MONTHLY%%": str(SUBSCRIPTION["monthly"]),
        "%%ANNUAL%%": f"{SUBSCRIPTION['annual']:,}".replace(",", " "),
        "%%ANNUAL_PER_MONTH%%": str(SUBSCRIPTION["annual_per_month"]),
        "%%ANNUAL_SAVE%%": f"{SUBSCRIPTION['annual_save']:,}".replace(",", " "),
        "%%ANNUAL_SAVE_PERCENT%%": str(SUBSCRIPTION["annual_save_percent"]),
        "%%MIN_PRICE%%": str(MIN_PRICE),
        "%%MAX_PRICE%%": str(MAX_PRICE),
        "%%TOTAL_LESSONS%%": str(TOTAL_LESSONS),
        "%%COURSES_COUNT%%": str(len(COURSES)),
    }
    for k, v in replacements.items():
        tpl = tpl.replace(k, v)
    write(ROOT / "index.html", tpl)

    # ---------- course pages ----------
    ctpl = (TEMPLATES / "course.html").read_text(encoding="utf-8")
    for c in ALL_COURSES:
        title_c = (
            f"{c['title']} — бесплатно для всех | КУРСОР" if c == DEMO_COURSE
            else f"{c['title']} — курс за {c['price']} ₽ или 0 ₽ с подпиской | КУРСОР"
        )
        desc_c = c["lead"][:158].rsplit(" ", 1)[0] + "…" if len(c["lead"]) > 158 else c["lead"]
        page = ctpl
        tokens = course_page_tokens(c, "../")
        tokens["<!-- HEAD -->"] = head(
            title_c, desc_c, prefix="../",
            body_class="page-course",
            body_style=f"--accent: {c['accent']}; --accent-ink: {c['accent_ink']};",
            canonical=f"{SITE_URL}courses/{c['slug']}.html",
        )
        tokens["<!-- HEADER -->"] = site_header("../")
        tokens["<!-- FOOTER -->"] = site_footer("../")
        for k, v in tokens.items():
            page = page.replace(k, v)
        if c == DEMO_COURSE:
            page = demo_overrides(page)
        write(ROOT / "courses" / f"{c['slug']}.html", page)

    # ---------- account ----------
    atpl = (TEMPLATES / "account.html").read_text(encoding="utf-8")
    atokens = {
        "<!-- HEAD -->": head(
            "Личный кабинет — КУРСОР",
            "Личный кабинет КУРСОР: подписка, купленные курсы и прогресс обучения.",
            extra_css=("account.css",), body_class="page-account",
            canonical=f"{SITE_URL}account.html", noindex=True,
        ),
        "<!-- HEADER -->": site_header(""),
        "<!-- FOOTER -->": site_footer(""),
    }
    for k, v in atokens.items():
        atpl = atpl.replace(k, v)
    write(ROOT / "account.html", atpl)

    # ---------- learn ----------
    ltpl = (TEMPLATES / "learn.html").read_text(encoding="utf-8")
    ltpl = ltpl.replace("<!-- HEAD -->", head(
        "Обучение — КУРСОР",
        "Личная страница обучения КУРСОР.",
        extra_css=("learn.css",), body_class="page-learn",
        canonical=f"{SITE_URL}learn.html", noindex=True, scripts=False,
    ))
    write(ROOT / "learn.html", ltpl)

    # ---------- 404 ----------
    ntpl = (TEMPLATES / "404.html").read_text(encoding="utf-8")
    ntpl = ntpl.replace("<!-- HEAD -->", head(
        "Страница не найдена — КУРСОР",
        "Такой страницы нет. Все 10 курсов КУРСОР доступны в каталоге.",
        body_class="page-404", canonical=f"{SITE_URL}404.html", noindex=True,
    ))
    ntpl = ntpl.replace("<!-- HEADER -->", site_header(""))
    ntpl = ntpl.replace("<!-- FOOTER -->", site_footer(""))
    write(ROOT / "404.html", ntpl)

    # ---------- static extras ----------
    write(ROOT / ".nojekyll", "")
    write(ROOT / "robots.txt", f"User-agent: *\nAllow: /\nDisallow: /account.html\nDisallow: /learn.html\n\nSitemap: {SITE_URL}sitemap.xml\n")
    urls = [f"{SITE_URL}", f"{SITE_URL}index.html", f"{SITE_URL}courses/demo.html"] + [f"{SITE_URL}courses/{c['slug']}.html" for c in COURSES]
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sitemap.append(f"  <url><loc>{u}</loc><changefreq>weekly</changefreq><priority>0.8</priority></url>")
    sitemap.append("</urlset>\n")
    write(ROOT / "sitemap.xml", "\n".join(sitemap))

    print(f"Собрано: index.html, {len(ALL_COURSES)} страниц курсов (включая бесплатный демо), account.html, learn.html, data.js")
    print(f"Курсы: {MIN_PRICE}–{MAX_PRICE} ₽, сумма {TOTAL_PRICE} ₽, уроков {TOTAL_LESSONS}")


if __name__ == "__main__":
    build()
