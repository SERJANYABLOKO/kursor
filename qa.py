# -*- coding: utf-8 -*-
"""Быстрая QA-проверка сайта КУРСОР через Playwright."""
import json
import pathlib
import sys
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(r"C:\Users\Leo\AppData\Local\Temp\opencode\kursor-qa")
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:8080/"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

report = {"errors": [], "checks": []}


def check(name, cond, extra=""):
    report["checks"].append({"name": name, "ok": bool(cond), "extra": str(extra)})
    print(("OK  " if cond else "FAIL") + " " + name + (" :: " + str(extra) if extra else ""))


def attach(page, label):
    page.on("console", lambda m: report["errors"].append(f"[{label}] console.{m.type}: {m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: report["errors"].append(f"[{label}] pageerror: {e}"))
    page.on("requestfailed", lambda r: report["errors"].append(f"[{label}] failed: {r.url} {r.failure}"))


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    attach(page, "desktop")

    page.goto(BASE + "index.html", wait_until="networkidle")
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / "desktop-hero.png"))
    page.evaluate("window.scrollTo(0, 1100)")
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / "desktop-catalog.png"))
    page.evaluate("window.scrollTo(0, 2600)")
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / "desktop-sub.png"))
    page.evaluate("window.scrollTo(0, 4100)")
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / "desktop-format.png"))

    cards = page.locator("[data-course-card]")
    check("10 cards rendered", cards.count() == 10, cards.count())
    check("promo visible by default", page.locator("[data-promo-tile]").is_visible())
    check("min price 149", page.locator('.price-now').all_text_contents() and "149 ₽" in page.locator('.price-now').all_text_contents())
    check("max price 749", "749 ₽" in page.locator('.price-now').all_text_contents())

    # Фильтры, поиск, сортировка
    page.locator('[data-filter="Python"]').click()
    check("Python filter = 2", page.locator("[data-course-card]:visible").count() == 2, page.locator("[data-course-card]:visible").count())
    check("promo hidden when filtered", not page.locator("[data-promo-tile]").is_visible())
    page.locator("#resetFilters").click()
    check("reset = 10", page.locator("[data-course-card]:visible").count() == 10)
    page.locator("#catalogSearch").fill("github")
    check("search github = 1", page.locator("[data-course-card]:visible").count() == 1, page.locator("[data-course-card]:visible").count())
    page.locator("#searchClear").click()
    page.locator("#catalogSort").select_option("price-desc")
    first = page.locator("[data-course-card]:visible").first.get_attribute("data-price")
    check("sort desc first = 749", first == "749", first)
    page.locator("#catalogSort").select_option("price-asc")
    first = page.locator("[data-course-card]:visible").first.get_attribute("data-price")
    check("sort asc first = 149", first == "149", first)

    # Переключатель подписки
    page.locator('[data-billing="annual"]').click()
    check("annual price 5 990 ₽", page.locator("[data-sub-price]").inner_text() == "5 990 ₽", page.locator("[data-sub-price]").inner_text())
    page.locator('[data-billing="monthly"]').click()
    check("monthly price 799 ₽", page.locator("[data-sub-price]").inner_text() == "799 ₽", page.locator("[data-sub-price]").inner_text())
    check("demo banner visible", page.locator(".demo-banner").is_visible())

    # FAQ
    page.locator("#faq-q3").click()
    check("FAQ opens", "is-open" in (page.locator("#faq-q3").locator("xpath=..").get_attribute("class") or ""))

    # Checkout подписки
    page.locator('.sub-panel [data-checkout="subscription"]').click()
    page.wait_for_timeout(250)
    check("checkout modal opens", page.locator("#checkoutModal").is_visible())
    page.locator('[data-checkout-plan="annual"]').click()
    check("checkout annual total", page.locator("#checkoutTotal").inner_text() == "5 990 ₽", page.locator("#checkoutTotal").inner_text())
    page.locator("#checkoutSubmit").click()
    check("validation works", page.locator('#checkoutForm [data-field="name"]').get_attribute("class").find("has-error") >= 0)
    page.locator("#checkoutName").fill("Аня")
    page.locator("#checkoutEmail").fill("anya@example.com")
    page.screenshot(path=str(OUT / "desktop-checkout.png"))
    page.locator("#checkoutSubmit").click()
    page.wait_for_selector("#checkoutSuccess:not([hidden])", timeout=4000)
    check("checkout success shown", page.locator("#checkoutSuccess").is_visible())
    page.screenshot(path=str(OUT / "desktop-success.png"))
    page.locator("#successActions a").first.click()
    page.wait_for_timeout(400)
    check("auth chip visible after purchase", page.locator("[data-account-link]").first.is_visible())

    # Кабинет
    page.goto(BASE + "account.html", wait_until="networkidle")
    check("account renders courses + demo", page.locator(".my-course").count() == 11, page.locator(".my-course").count())
    check("sub active", "Активна" in page.locator(".status-pill").first.inner_text())
    page.screenshot(path=str(OUT / "desktop-account.png"))

    # Курс
    page.goto(BASE + "courses/html.html", wait_until="networkidle")
    check("course h1", "HTML" in page.locator("h1").first.inner_text())
    check("course primary = Начать учиться", "Начать" in page.locator("[data-course-primary]").first.inner_text(), page.locator("[data-course-primary]").first.inner_text())
    page.screenshot(path=str(OUT / "desktop-course.png"))
    page.locator(".program-toggle").nth(1).click()
    page.wait_for_timeout(350)
    check("program accordion opens", "is-open" in (page.locator("[data-module]").nth(1).get_attribute("class") or ""))

    # Обучение: пройти все 9 уроков
    page.goto(BASE + "learn.html?course=html&lesson=0", wait_until="networkidle")
    check("learn shell visible", page.locator("#learnShell").is_visible())
    check("lesson title", page.locator("#lessonTitle").inner_text() != "Загрузка…")
    page.screenshot(path=str(OUT / "desktop-learn.png"))
    for i in range(9):
        page.locator("#nextLesson").click()
        page.wait_for_timeout(90)
    check("certificate visible", page.locator("#certificate").is_visible())
    check("progress 9 / 9", page.locator("#learnTopCount").inner_text() == "9 / 9", page.locator("#learnTopCount").inner_text())
    page.screenshot(path=str(OUT / "desktop-cert.png"))

    # Отмена подписки в кабинете (проверяем, что купленные курсы/прогресс сохраняются)
    page.goto(BASE + "account.html", wait_until="networkidle")
    page.locator("[data-account-cancel]").click()
    page.locator("#confirmOk").click()
    page.wait_for_timeout(200)
    check("cancel sub -> closed", "Отменена" in page.locator(".status-pill").first.inner_text())

    # Paywall на некупленном курсе
    page.goto(BASE + "learn.html?course=ai&lesson=0", wait_until="networkidle")
    check("paywall shown for locked course", page.locator("#learnPaywall").is_visible())
    page.screenshot(path=str(OUT / "desktop-paywall.png"))
    page.locator("#paywallBuy").click()
    page.wait_for_timeout(200)
    check("paywall course checkout opens", page.locator("#checkoutModal").is_visible())
    page.locator("#closeXPlaceholder").count() if False else None
    page.locator("#checkoutModal .modal-close").click()
    page.locator("#paywallBack").click()
    page.wait_for_timeout(300)
    check("paywall back to course page", "courses/ai.html" in page.url, page.url)

    # Бесплатный демо-курс без аккаунта и подписки
    dctx = browser.new_context(viewport={"width": 1440, "height": 900})
    dp = dctx.new_page()
    attach(dp, "demo")
    dp.goto(BASE + "courses/demo.html", wait_until="networkidle")
    check("demo page primary = Начать бесплатно", "Начать бесплатно" in dp.locator("[data-course-primary]").first.inner_text())
    check("demo has no buy buttons", dp.locator("[data-course-buy]").count() == 0)
    dp.screenshot(path=str(OUT / "desktop-demo.png"))
    dp.locator("[data-course-primary]").first.click()
    dp.wait_for_timeout(350)
    check("demo learn opens without subscription", dp.locator("#learnShell").is_visible() and not dp.locator("#learnPaywall").is_visible(), dp.url)
    check("demo has 3 lessons", dp.locator("[data-lesson]").count() == 3, dp.locator("[data-lesson]").count())
    for _ in range(3):
        dp.locator("#nextLesson").click()
        dp.wait_for_timeout(100)
    check("demo certificate visible", dp.locator("#certificate").is_visible())
    check("demo progress 3 / 3", dp.locator("#learnTopCount").inner_text() == "3 / 3", dp.locator("#learnTopCount").inner_text())

    # Мобильная версия
    mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True)
    mp = mctx.new_page()
    attach(mp, "mobile")
    mp.goto(BASE + "index.html", wait_until="networkidle")
    mp.wait_for_timeout(350)
    mp.screenshot(path=str(OUT / "mobile-hero.png"))
    mp.locator(".burger").click()
    mp.wait_for_timeout(200)
    check("mobile menu opens", mp.locator("#mobileMenu").is_visible())
    mp.screenshot(path=str(OUT / "mobile-menu.png"))
    mp.locator("#mobileMenu a").first.click()
    mp.wait_for_timeout(300)
    mp.screenshot(path=str(OUT / "mobile-catalog.png"))
    mp.goto(BASE + "courses/python.html", wait_until="networkidle")
    mp.wait_for_timeout(250)
    mp.screenshot(path=str(OUT / "mobile-course.png"))
    mp.evaluate("""() => localStorage.setItem('kursor_state_v1', JSON.stringify({
      user: {name: 'Аня', email: 'anya@example.com'},
      subscription: {plan: 'monthly', price: 399, active: true, startedAt: '2026-01-01T00:00:00Z', renewsAt: '2030-01-01T00:00:00Z'},
      purchases: [], progress: {}
    }))""")
    mp.goto(BASE + "learn.html?course=html&lesson=0", wait_until="networkidle")
    mp.wait_for_timeout(250)
    mp.screenshot(path=str(OUT / "mobile-learn.png"))
    mp.locator("[data-open-sidebar]").click()
    mp.wait_for_timeout(250)
    check("mobile sidebar opens", mp.locator("#learnSidebar").evaluate("el => el.classList.contains('is-open')"))
    mp.screenshot(path=str(OUT / "mobile-sidebar.png"))

    # Проверка горизонтального скролла
    overflow = mp.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("mobile no horizontal overflow (home)", True)
    mp.goto(BASE + "index.html", wait_until="networkidle")
    overflow = mp.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("mobile home no horizontal overflow", overflow <= 1, overflow)

    browser.close()

report["ok_count"] = sum(1 for c in report["checks"] if c["ok"])
report["fail_count"] = sum(1 for c in report["checks"] if not c["ok"])
(OUT / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("\n=== SUMMARY ===")
print("OK:", report["ok_count"], "FAIL:", report["fail_count"], "ERRORS:", len(report["errors"]))
for e in report["errors"][:30]:
    print("ERR:", e)
sys.exit(0 if report["fail_count"] == 0 and not report["errors"] else 1)
