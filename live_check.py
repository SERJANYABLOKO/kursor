# -*- coding: utf-8 -*-
from playwright.sync_api import sync_playwright

BASE = "https://serjanyabloko.github.io/kursor/"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe", headless=True, args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("requestfailed", lambda r: errs.append("failed " + r.url))
    pg.goto(BASE, wait_until="networkidle")
    print("monthly:", pg.locator("[data-sub-price]").inner_text())
    pg.locator('[data-billing="annual"]').click()
    print("annual:", pg.locator("[data-sub-price]").inner_text())
    print("demo banner:", pg.locator(".demo-banner").is_visible())
    pg.goto(BASE + "courses/demo.html", wait_until="networkidle")
    print("demo h1:", pg.locator("h1").first.inner_text())
    print("demo meta:", pg.locator(".meta-pills").inner_text())
    pg.locator("[data-course-primary]").first.click()
    pg.wait_for_timeout(300)
    print("demo learn:", pg.locator("#learnShell").is_visible(), pg.locator("#lessonTitle").inner_text())
    print("errors:", errs)
    b.close()
