"""Draws assets/og.jpg (the link-preview image) from data/site.json, in the yellow brand colour.
Needs Playwright with Chromium: pip install playwright && playwright install chromium
"""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
font = (ROOT / "assets" / "fonts" / "InterDisplay-Black.woff").as_uri()
n = len(d["tiers"])
prices = "".join(f"<span>{int(t['id']):,} DH</span>".replace(",", " ") for t in d["tiers"])
html = f"""<!doctype html><html lang="fr-MA"><head><meta charset="utf-8"><style>
@font-face{{font-family:B;src:url({font}) format("woff");font-weight:900}}
body{{margin:0;width:1200px;height:630px;background:#ffd400;color:#111;font-family:"DejaVu Sans",sans-serif;padding:60px 70px;box-sizing:border-box;position:relative;overflow:hidden}}
body::after{{content:"";position:absolute;right:-120px;bottom:-160px;width:520px;height:520px;border-radius:50%;background:rgba(0,0,0,.07)}}
.b{{display:inline-block;background:#111;color:#ffd400;font:900 28px/1 B,sans-serif;letter-spacing:3px;padding:14px 20px;border-radius:12px}}
h1{{font:900 82px/1.02 B,sans-serif;letter-spacing:-2px;margin:34px 0 30px}}
.p{{display:flex;flex-wrap:wrap;gap:9px;max-width:1080px}} .p span{{white-space:nowrap;background:#111;color:#ffd400;border-radius:12px;padding:9px 11px;font:900 23px/1 B,sans-serif}}
.f{{position:absolute;left:70px;bottom:52px;font-size:28px;font-weight:700}}
</style></head><body><span class="b">SETUP MOTAFAR</span>
<h1>Top {n} souris gaming<br>l kol budget f lMaghrib</h1><div class="p">{prices}</div>
<div class="f">Prix men {d['stores_checked']} boutique marocaine · @{d['instagram']}</div></body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.set_content(html)
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(ROOT / "assets" / "og.jpg"), type="jpeg", quality=85)
    b.close()
print("wrote assets/og.jpg")
