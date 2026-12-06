"""Draws assets/og.jpg (the link-preview image) from data/mice.json.
Needs Playwright with Chromium: pip install playwright && playwright install chromium
"""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "data" / "mice.json").read_text(encoding="utf-8"))
prices = "".join(f"<span>{t['from']} DH</span>" for t in d["tiers"])
html = f"""<!doctype html><html lang="fr-MA"><head><meta charset="utf-8"><style>
body{{margin:0;width:1200px;height:630px;background:#0d1117;color:#f0f3f6;font-family:Inter,"DejaVu Sans",sans-serif;padding:64px 72px;box-sizing:border-box}}
.b{{display:inline-block;direction:ltr;background:#7ee787;color:#0d1117;font:800 30px/1 "DejaVu Sans",sans-serif;letter-spacing:2px;padding:14px 20px;border-radius:12px}}
h1{{font-size:66px;line-height:1.35;margin:34px 0 30px}}
.p{{display:flex;gap:18px}} .p span{{white-space:nowrap;border:3px solid #2b3440;background:#161b22;border-radius:14px;padding:12px 16px;color:#7ee787;font-weight:700;font-size:32px}}
.f{{margin-top:34px;color:#a9b4c0;font-size:28px}}
</style></head><body><span class="b">SETUP MOTAFAR</span>
<h1>Ahsan souris gaming<br>l kol budget f lMaghrib</h1><div class="p">{prices}</div>
<div class="f">Les prix tchafo nhar {d['checked_label']} · <bdi>@{d['instagram']}</bdi></div></body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.set_content(html)
    pg.screenshot(path=str(ROOT / "assets" / "og.jpg"), type="jpeg", quality=85)
    b.close()
print("wrote assets/og.jpg")
