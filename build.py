"""Builds index.html, confidentialite.html, 404.html and sitemap.xml from data/mice.json.

Run:  python3 build.py
Edit prices, shops or picks in data/mice.json, then run this again.
"""
import json
import html
from pathlib import Path

ROOT = Path(__file__).parent
SITE_URL = "https://forzeoussama1.github.io/"
d = json.loads((ROOT / "data" / "mice.json").read_text(encoding="utf-8"))
e = html.escape
IG = d["instagram"]


def dh(n):
    return f"{n} درهم"


def bdi(s):
    return f"<bdi>{e(s)}</bdi>"


CSS = """
:root{--bg:#0d1117;--card:#161b22;--line:#2b3440;--text:#f0f3f6;--muted:#a9b4c0;--accent:#7ee787;--accent-ink:#0d1117}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:18px/1.65 system-ui,-apple-system,"Segoe UI","Noto Sans Arabic","Noto Naskh Arabic",Tahoma,sans-serif}
a{color:inherit}
.wrap{max-width:720px;margin:0 auto;padding:0 16px}
"""

PAGE_CSS = CSS + """
header{padding:28px 0 8px}
.brand{display:inline-block;direction:ltr;font-weight:800;letter-spacing:.06em;font-size:14px;line-height:1.4;color:var(--accent-ink);background:var(--accent);padding:4px 10px;border-radius:6px}
h1{font-size:clamp(28px,7.5vw,42px);line-height:1.3;margin:14px 0 8px}
.lead{color:var(--muted);margin:0 0 6px}
.checked{font-size:15px;color:var(--muted);margin:0}
nav.chips{position:sticky;top:0;z-index:5;background:var(--bg);display:flex;gap:8px;overflow-x:auto;padding:12px 16px;margin:16px -16px 0;border-bottom:1px solid var(--line);scrollbar-width:none}
nav.chips a{flex:0 0 auto;text-decoration:none;font-weight:700;font-size:15px;border:1px solid var(--line);border-radius:999px;padding:8px 14px;min-height:44px;display:flex;align-items:center}
nav.chips a:hover,nav.chips a:focus-visible{border-color:var(--accent)}
main{padding:16px 0 8px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin:0 0 16px;scroll-margin-top:80px}
.tier{display:flex;align-items:center;gap:10px;margin:0;font-weight:700;color:var(--accent)}
.num{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--accent);color:var(--accent-ink);font-size:15px;line-height:1}
.card h2{font-size:24px;line-height:1.25;margin:10px 0 2px}
.price{margin:0 0 10px;color:var(--muted)}
.price strong{color:var(--text);font-size:26px}
.specs{list-style:none;padding:0;margin:0 0 10px;display:flex;flex-wrap:wrap;gap:6px}
.specs li{font-size:14px;border:1px solid var(--line);border-radius:6px;padding:2px 8px;color:var(--muted)}
.why{margin:0 0 10px}
.stock{font-size:14px;color:var(--muted);margin:0 0 10px}
.shops{display:grid;gap:8px}
.shop{display:flex;justify-content:space-between;align-items:center;min-height:48px;padding:10px 14px;border-radius:10px;text-decoration:none;background:#21262d;border:1px solid var(--line);font-weight:700}
.shop:first-child{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.shop:focus-visible,nav.chips a:focus-visible,.follow:focus-visible{outline:3px solid #fff;outline-offset:2px}
.backup{font-size:15px;color:var(--muted);margin:12px 0 0}
.next{border:1px dashed var(--line);border-radius:14px;padding:18px;margin:0 0 16px}
.next h2{font-size:21px;margin:0 0 8px}
.next ul{list-style:none;padding:0;margin:0 0 14px}
.next li{padding:4px 0}
.next em{font-style:normal;font-size:13px;color:var(--accent-ink);background:var(--accent);border-radius:4px;padding:1px 8px;margin-inline-start:6px}
.follow{display:block;text-align:center;padding:12px 16px;min-height:48px;border-radius:10px;font-weight:700;text-decoration:none;background:var(--text);color:var(--bg)}
footer{color:var(--muted);font-size:14px;padding:8px 0 40px}
footer p{margin:0 0 8px}
"""


def head(title, desc=None, extra=""):
    meta = f'<meta name="description" content="{e(desc)}">\n' if desc else ""
    return f"""<!doctype html>
<html lang="ar-MA" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
{meta}{extra}<meta name="theme-color" content="#0d1117">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">"""


def shop_link(o):
    url = o["url"] + ("&" if "?" in o["url"] else "?") + "utm_source=setupmotafar&utm_medium=referral"
    return (
        f'<a class="shop" href="{e(url)}" rel="nofollow noopener">'
        f'{bdi(o["shop"])}<strong>{dh(o["price"])}</strong></a>'
    )


cards = []
for i, t in enumerate(d["tiers"], 1):
    specs = "".join(f'<li dir="auto">{e(s)}</li>' for s in t["specs"])
    shops = "".join(shop_link(o) for o in t["offers"])
    backup = ""
    if t.get("backup"):
        b = t["backup"]
        bo = b["offers"][0]
        backup = (
            f'<p class="backup">اختيار آخر مزيان تحت {t["id"]} درهم: '
            f'<a href="{e(bo["url"])}" rel="nofollow noopener">{bdi(b["name"])}</a>، من {dh(b["from"])}.</p>'
        )
    cards.append(f"""
    <article class="card" id="t{e(t['id'])}">
      <p class="tier"><span class="num">{i}</span>{e(t['label'])}</p>
      <h2>{bdi(t['name'])}</h2>
      <p class="price">من <strong>{dh(t['from'])}</strong></p>
      <ul class="specs">{specs}</ul>
      <p class="why">{e(t['why'])}</p>
      <p class="stock">كاينة فالستوك ف {t['stores_in_stock']} بوتيكات نهار {e(d['checked_label'])}</p>
      <div class="shops">{shops}</div>
      {backup}
    </article>""")

chips = "".join(f'<a href="#t{e(t["id"])}">{e(t["label"])}</a>' for t in d["tiers"])
coming = "".join(
    f'<li><span aria-hidden="true">{c["emoji"]}</span> {e(c["name"])} <em>قريب</em></li>' for c in d["coming"]
)
lo, hi = d["tiers"][0]["from"], d["tiers"][-1]["from"]
title = "أحسن سوري ڭيمينڭ لكل بودجي فالمغرب (2026) | Setup Motafar"
og_title = "أحسن سوري ڭيمينڭ لكل بودجي فالمغرب"
desc = f"من {lo} حتى {hi} درهم: أحسن سوري ڭيمينڭ لكل بودجي، بالأثمنة اللي تشافت والبوتيكات المغربية فين كاينة."
og = f"""<link rel="canonical" href="{SITE_URL}">
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_MA">
<meta property="og:site_name" content="Setup Motafar">
<meta property="og:title" content="{e(og_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{SITE_URL}assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
"""

page = f"""{head(title, desc, og)}
<style>{PAGE_CSS}</style>
</head>
<body>
<div class="wrap">
<header>
  <span class="brand">SETUP MOTAFAR</span>
  <h1>{e(og_title)}</h1>
  <p class="lead">سوري وحدة لكل بودجي، من {dh(lo)} حتى {dh(hi)}، مع البوتيكات اللي كاينة فيهم دابا.</p>
  <p class="checked">الأثمنة تشافت نهار {e(d['checked_label'])}</p>
  <nav class="chips" aria-label="البودجي">{chips}</nav>
</header>
<main>
{''.join(cards)}
  <section class="next" aria-labelledby="next-title">
    <h2 id="next-title">شنو جاي</h2>
    <ul>{coming}</ul>
    <a class="follow" href="https://www.instagram.com/{e(IG)}/">تابع <bdi>@{e(IG)}</bdi> باش ما تفوتكش اللائحة الجاية</a>
  </section>
</main>
<footer>
  <p>الأثمنة جات من السيتات ديال البوتيكات وكيتبدلو بزربة: شوف الثمن والستوك فالبوتيك قبل ما تشري.</p>
  <p>ما كاين حتى لينك أفلييت، وحتى بوتيك ما خلصات باش تبان هنا.</p>
  <p><a href="confidentialite.html">الخصوصية</a> · <bdi>Setup Motafar</bdi> ديال <a href="https://www.instagram.com/{e(IG)}/"><bdi>@{e(IG)}</bdi></a></p>
</footer>
</div>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, encoding="utf-8")

privacy = f"""{head("الخصوصية | Setup Motafar", extra='<meta name="robots" content="noindex">' + chr(10))}
<style>{CSS}
.wrap{{padding-top:28px;padding-bottom:48px}}
a{{color:var(--accent)}}
h1{{font-size:28px;margin:0 0 16px}}
</style>
</head>
<body>
<div class="wrap">
<p><a href="./">→ رجع لـ <bdi>Setup Motafar</bdi></a></p>
<h1>الخصوصية</h1>
<p>هاد السيت ما فيه لا كوكيز، لا أداة ديال الإحصائيات، لا إشهار. وما كيطلب منك حتى معلومة.</p>
<p>السيت مستضاف عند <bdi>GitHub Pages</bdi> (شركة <bdi>GitHub, Inc.</bdi>). بحال أي مستضيف، <bdi>GitHub</bdi> كيسجل الـ <bdi>IP</bdi> ديال الزوار باش يخدم السيرفيس ويحميه. كثر من المعلومات: <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement" rel="nofollow noopener">سياسة الخصوصية ديال <bdi>GitHub</bdi></a>.</p>
<p>البوطونات ديال البوتيكات كيديوك للسيتات ديالهم. تما، القوانين ديال الخصوصية ديالهم هي اللي كتطبق.</p>
<p>عندك سؤال؟ كتب لـ <a href="https://www.instagram.com/{e(IG)}/"><bdi>@{e(IG)}</bdi></a> فإنستاڭرام.</p>
</div>
</body>
</html>
"""
(ROOT / "confidentialite.html").write_text(privacy, encoding="utf-8")

notfound = f"""{head("الصفحة ما كايناش | Setup Motafar")}
<style>{CSS}
body{{display:grid;place-items:center;min-height:100vh;text-align:center;padding:16px}}
a{{color:var(--accent);font-weight:700}}
</style>
</head>
<body><div><h1>هاد الصفحة ما كايناش</h1><p><a href="/">شوف أحسن سوري لكل بودجي ←</a></p></div></body>
</html>
"""
(ROOT / "404.html").write_text(notfound, encoding="utf-8")

sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{SITE_URL}</loc><lastmod>{d['checked']}</lastmod></url>
</urlset>
"""
(ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
print("built index.html, confidentialite.html, 404.html, sitemap.xml")
