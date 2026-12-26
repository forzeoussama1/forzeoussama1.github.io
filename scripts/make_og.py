"""Draws assets/og.jpg, the picture people see when the link is shared.
Needs Playwright with Chromium: pip install playwright && playwright install chromium
"""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
A = (ROOT / "assets").as_uri()
d = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
U = json.loads((ROOT / "data" / "text.json").read_text(encoding="utf-8"))["ui"]
logo = (ROOT / "assets" / "logo.svg.txt").read_text(encoding="utf-8")
bud = "".join(f"<b>{int(t['id']):,}</b>".replace(",", " ") for t in d["tiers"])
page = f"""<!DOCTYPE html><html lang="ary" dir="rtl"><meta charset="utf-8"><style>
@font-face{{font-family:L;src:url({A}/fonts/lalezar-arabic-400-normal.woff2);unicode-range:U+0600-06FF}}
@font-face{{font-family:L;src:url({A}/fonts/lalezar-latin-400-normal.woff2);unicode-range:U+0000-00FF}}
body{{margin:0;width:1200px;height:630px;box-sizing:border-box;padding:56px 72px;background:#ffd90a;color:#161512;font-family:L;display:grid;grid-template-columns:1fr 330px;align-content:space-between;align-items:center}}
h1{{margin:0;font-size:120px;line-height:1.25;font-weight:400}}svg{{width:330px;display:block}}
.b{{grid-column:1/-1;display:grid;grid-template-columns:repeat(5,1fr);gap:3px;background:#161512;border:3px solid #161512;border-radius:12px;overflow:hidden}}
.b b{{background:#ffd90a;font-weight:400;font-size:40px;line-height:74px;text-align:center;direction:ltr;word-spacing:.12em}}
</style><h1>{U['h1'][0].replace('souris', '<bdi>souris</bdi>')}<br>{U['h1'][1]}</h1><div dir="ltr">{logo}</div><div class="b">{bud}</div></html>"""
tmp = ROOT / "og.tmp.html"
tmp.write_text(page, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.goto(tmp.as_uri())
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(ROOT / "assets" / "og.jpg"), type="jpeg", quality=88)
    b.close()
tmp.unlink()
print("wrote assets/og.jpg")
