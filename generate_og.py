# -*- coding: utf-8 -*-
"""Генерация обложки для соцсетей: assets/og-image.png (1200x630)."""
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE = "http://127.0.0.1:8080"

html = f'''<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">
<style>
@font-face{{font-family:Unbounded;src:url("{BASE}/assets/fonts/unbounded-cyrillic.woff2") format("woff2");font-weight:700;unicode-range:U+0400-04FF}}
@font-face{{font-family:Unbounded;src:url("{BASE}/assets/fonts/unbounded-latin.woff2") format("woff2");font-weight:700;unicode-range:U+0000-024F}}
@font-face{{font-family:Onest;src:url("{BASE}/assets/fonts/onest-cyrillic.woff2") format("woff2");font-weight:500;unicode-range:U+0400-04FF}}
@font-face{{font-family:Onest;src:url("{BASE}/assets/fonts/onest-latin.woff2") format("woff2");font-weight:500;unicode-range:U+0000-024F}}
*{{box-sizing:border-box}} body{{margin:0;width:1200px;height:630px;background:#0b0c0e;color:#f3efe4;font-family:Onest,sans-serif;overflow:hidden;position:relative}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.05) 1px,transparent 1px);background-size:60px 60px;-webkit-mask-image:radial-gradient(ellipse at 60% 40%,#000,transparent 80%)}}
.glow{{position:absolute;width:620px;height:620px;right:-120px;top:-180px;border-radius:50%;background:rgba(204,255,63,.32);filter:blur(110px)}}
.glow2{{position:absolute;width:500px;height:500px;left:-180px;bottom:-220px;border-radius:50%;background:rgba(79,99,255,.36);filter:blur(110px)}}
.inner{{position:relative;z-index:2;padding:60px 70px;height:100%;display:flex;flex-direction:column;justify-content:space-between}}
.logo{{display:flex;align-items:center;gap:14px;font-family:Unbounded;font-weight:700;font-size:28px}}
.mark{{width:48px;height:48px;border-radius:14px;background:#ccff3f;display:grid;place-items:center}}
.mark svg{{width:26px;height:26px}}
h1{{font-family:Unbounded;font-weight:700;font-size:74px;line-height:1.02;letter-spacing:-.04em;margin:0}}
.lime{{color:#ccff3f}}.coral{{color:#ff7b54}}
.sub{{font-size:24px;color:rgba(243,239,228,.72);margin:22px 0 0;max-width:760px;line-height:1.4}}
.row{{display:flex;align-items:center;gap:14px;flex-wrap:wrap;max-width:780px}}
.tag{{height:44px;padding:0 20px;border-radius:999px;border:1.5px solid rgba(255,255,255,.22);display:inline-flex;align-items:center;font-size:17px;font-weight:600}}
.tag.lime{{background:#ccff3f;color:#0b0c0e;border-color:#0b0c0e;font-family:Unbounded;font-size:16px}}
.ticket{{position:absolute;right:64px;bottom:64px;background:#f3efe4;color:#0b0c0e;border:3px solid #0b0c0e;border-radius:22px;padding:22px 28px;box-shadow:9px 9px 0 #ccff3f;transform:rotate(3deg);text-align:center}}
.ticket small{{display:block;font-size:14px;opacity:.6;font-weight:600}}
.ticket b{{display:block;font-family:Unbounded;font-weight:700;font-size:48px;line-height:1.08;letter-spacing:-.04em;margin-top:4px}}
.ticket span{{display:inline-block;margin-top:8px;background:#ccff3f;border:2px solid #0b0c0e;border-radius:999px;padding:4px 12px;font-size:13px;font-weight:700}}
</style></head><body>
<div class="grid"></div><div class="glow"></div><div class="glow2"></div>
<div class="inner">
  <div class="logo"><span class="mark"><svg viewBox="0 0 24 24" fill="none"><path d="M5.2 3.4 19.6 12l-6.9 1.9L9.3 20.8 5.2 3.4Z" fill="#0b0c0e"/></svg></span>КУРСОР</div>
  <div>
    <h1>Освой IT.<br>Собери <span class="lime">портфолио<span class="coral">.</span></span></h1>
    <p class="sub">10 курсов: Python, HTML, CSS, JS, Git и GitHub, SMM, SQL, React и нейросети</p>
  </div>
  <div class="row"><span class="tag lime">10 курсов · все 0 ₽ с подпиской</span><span class="tag">149–749 ₽ навсегда</span><span class="tag">90 уроков · 10 проектов</span></div>
</div>
<div class="ticket"><small>подписка от</small><b>499 ₽/мес</b><span>0 ₽ доплат + бесплатный демо</span></div>
</body></html>'''

tmp = ROOT / "_og_tmp.html"
tmp.write_text(html, encoding="utf-8")
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])
        page = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        page.goto(BASE + "/_og_tmp.html", wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(ROOT / "assets" / "og-image.png"))
        b.close()
finally:
    tmp.unlink(missing_ok=True)
print("OK assets/og-image.png")
