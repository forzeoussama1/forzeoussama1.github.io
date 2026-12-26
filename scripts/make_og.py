"""Draws assets/og.jpg, the picture people see when the link is shared.
Needs playwright, so it is run by hand, not by the GitHub robot. No prices on it: they change."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
A = (ROOT / "assets").as_uri()
logo = (ROOT / "assets" / "logo.svg.txt").read_text(encoding="utf-8")
h1 = json.loads((ROOT / "data" / "text.json").read_text(encoding="utf-8"))["ui"]["home_h1"].replace("les souris gaming", "<bdi>les souris gaming</bdi>")
mice = "".join(f'<li><img src="{A}/img/{k}.webp"></li>' for k in ("g305", "x11", "sl2", "viper"))
tmp = ROOT / "_og.html"
tmp.write_text(f"""<!DOCTYPE html><html dir="rtl"><meta charset="utf-8"><style>
@font-face{{font-family:L;src:url({A}/fonts/lalezar-arabic-400-normal.woff2);unicode-range:U+0600-06FF}}
@font-face{{font-family:L;src:url({A}/fonts/lalezar-latin-400-normal.woff2);unicode-range:U+0000-00FF}}
body{{margin:0;width:1200px;height:630px;background:#ffd90a;color:#161512;font:76px/1.2 L;display:flex;flex-direction:column}}
div{{display:flex;align-items:center;gap:56px;padding:0 48px;height:270px;background:#161512;color:#fff}}span{{width:270px;flex:none;color:#ffd90a;direction:ltr}}svg{{display:block;width:100%}}
ul{{flex:1;display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:0;padding:32px 48px;list-style:none}}li{{background:#fff;border-radius:10px;display:grid;place-items:center}}img{{width:236px}}
</style><div><span>{logo}</span><p style="margin:0">{h1}</p></div><ul>{mice}</ul></html>""", encoding="utf-8")
with sync_playwright() as p:
    pg = p.chromium.launch().new_page(viewport={"width": 1200, "height": 630})
    pg.goto(tmp.as_uri())
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(ROOT / "assets" / "og.jpg"), type="jpeg", quality=88)
tmp.unlink()
print("wrote assets/og.jpg")
