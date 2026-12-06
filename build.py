"""Builds index.html, confidentialite.html, 404.html and sitemap.xml from data/mice.json.

Run:  python3 build.py
Edit prices, shops, picks, photos or text in data/mice.json, then run this again.
"""
import json
import html
from pathlib import Path

ROOT = Path(__file__).parent
SITE_URL = "https://forzeoussama1.github.io/"
d = json.loads((ROOT / "data" / "mice.json").read_text(encoding="utf-8"))
e = html.escape
IG = d["instagram"]
C = d["creator"]


def dh(n):
    return f"{n} DH"


BASE_CSS = """
:root{--bg:#0b0e14;--bg2:#10151d;--card:#151b24;--card2:#1b2330;--line:#263040;--text:#f2f5f8;--muted:#9fadbd;--accent:#7ee787;--accent2:#3fb950;--ink:#06110a;--warn:#f0883e}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:17px/1.55 Inter,system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif}
a{color:inherit}
img{max-width:100%;display:block}
.wrap{max-width:1120px;margin:0 auto;padding:0 18px}
"""

CSS = BASE_CSS + """
.top{display:flex;justify-content:space-between;align-items:center;padding:16px 0}
.brand{font-weight:900;letter-spacing:.08em;font-size:14px;color:var(--ink);background:var(--accent);padding:6px 11px;border-radius:7px;text-decoration:none}
.toplink{font-size:15px;font-weight:600;color:var(--muted);text-decoration:none;padding:10px 4px}
.toplink:hover{color:var(--text)}
.hero{position:relative;padding:26px 0 34px;display:grid;gap:26px}
.hero::before{content:"";position:absolute;inset:-40px -18px auto;height:420px;background:radial-gradient(600px 260px at 15% 20%,rgba(126,231,135,.16),transparent 70%),radial-gradient(500px 240px at 90% 10%,rgba(88,166,255,.10),transparent 70%);z-index:-1;pointer-events:none}
.kicker{display:inline-flex;gap:8px;align-items:center;font-size:14px;font-weight:700;color:var(--accent);background:rgba(126,231,135,.1);border:1px solid rgba(126,231,135,.25);padding:5px 11px;border-radius:999px;margin:0}
h1{font-size:clamp(32px,6.5vw,58px);line-height:1.05;letter-spacing:-.02em;margin:16px 0 14px;font-weight:900}
h1 em{font-style:normal;color:var(--accent)}
.lead{color:var(--muted);font-size:clamp(17px,2.2vw,20px);margin:0 0 18px;max-width:36em}
.facts{display:flex;flex-wrap:wrap;gap:10px;margin:0;padding:0;list-style:none}
.facts li{font-size:14px;font-weight:600;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 12px}
.facts b{color:var(--accent)}
.creator{display:flex;gap:16px;align-items:center;background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:18px;padding:18px;align-self:start}
.creator img{width:72px;height:72px;border-radius:50%;border:3px solid var(--accent);object-fit:cover;flex:0 0 auto}
.creator p{margin:0}
.creator .who{font-size:13px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;font-weight:700}
.creator .name{font-size:20px;font-weight:800}
.creator .stats{font-size:14px;color:var(--muted)}
.creator .stats b{color:var(--text)}
.creator .links{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}
.pill{font-size:13px;font-weight:700;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:6px 11px;background:var(--bg2)}
.pill:hover{border-color:var(--accent)}
h2.sec{font-size:clamp(22px,3vw,30px);letter-spacing:-.01em;margin:0 0 6px}
.sub{color:var(--muted);margin:0 0 18px}
.overview{margin:0 0 40px}
.strip{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(150px,1fr);gap:12px;overflow-x:auto;padding:2px 2px 12px;scroll-snap-type:x mandatory;scrollbar-width:thin}
.tile{scroll-snap-align:start;text-decoration:none;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px;display:flex;flex-direction:column;gap:6px;transition:border-color .15s,transform .15s}
.tile:hover{border-color:var(--accent);transform:translateY(-2px)}
.tile .ph{background:#fff;border-radius:12px;aspect-ratio:1;display:grid;place-items:center;overflow:hidden}
.tile .ph img{width:100%;height:100%;object-fit:contain;padding:6%}
.tile .t{font-size:13px;font-weight:700;color:var(--accent)}
.tile .n{font-size:15px;font-weight:700;line-height:1.25}
.tile .p{font-size:18px;font-weight:900}
.grid{display:grid;gap:18px;margin:0 0 44px}
.card{position:relative;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:16px;scroll-margin-top:20px;display:grid;gap:14px}
.card.best{border-color:rgba(126,231,135,.55);box-shadow:0 0 0 1px rgba(126,231,135,.25),0 18px 40px -20px rgba(126,231,135,.35)}
.info{display:grid;gap:14px;align-content:start}
.photo{position:relative;background:#fff;border-radius:14px;aspect-ratio:16/11;display:grid;place-items:center;overflow:hidden}
.photo img{width:100%;height:100%;object-fit:contain;padding:4%}
.badge{position:absolute;top:10px;left:10px;font-size:13px;font-weight:800;color:var(--ink);background:var(--accent);border-radius:999px;padding:5px 11px}
.badge.alt{background:#58a6ff}
.tier{display:flex;align-items:center;gap:9px;margin:0;font-weight:800;color:var(--accent);font-size:15px}
.num{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;background:var(--accent);color:var(--ink);font-size:14px}
.card h3{font-size:25px;line-height:1.15;margin:6px 0 4px;letter-spacing:-.01em}
.price{margin:0;color:var(--muted)}
.price strong{color:var(--text);font-size:30px;font-weight:900}
.for{display:inline-block;font-size:14px;font-weight:700;background:var(--bg2);border:1px solid var(--line);border-radius:8px;padding:5px 10px;margin:8px 0 0}
.specs{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:6px}
.specs li{font-size:13px;font-weight:600;border:1px solid var(--line);border-radius:6px;padding:3px 8px;color:var(--muted)}
.pc{display:grid;gap:4px;margin:0;padding:0;list-style:none;font-size:15px}
.pc li{padding-left:24px;position:relative}
.pc li::before{position:absolute;left:0;top:0;font-weight:900}
.pc .pro::before{content:"+";color:var(--accent)}
.pc .con::before{content:"−";color:var(--warn)}
.why{margin:0;color:var(--text)}
.stock{font-size:13px;color:var(--muted);margin:0;display:flex;align-items:center;gap:7px}
.stock::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--accent2);box-shadow:0 0 0 3px rgba(63,185,80,.2)}
.shops{display:grid;gap:8px}
.shop{display:flex;justify-content:space-between;align-items:center;min-height:50px;padding:10px 14px;border-radius:12px;text-decoration:none;background:var(--card2);border:1px solid var(--line);font-weight:700}
.shop:hover{border-color:var(--accent)}
.shop:first-child{background:var(--accent);color:var(--ink);border-color:var(--accent)}
.shop:first-child small{color:var(--ink)}
.shop small{display:block;font-size:12px;font-weight:600;color:var(--muted)}
.backup{font-size:14px;color:var(--muted);margin:0}
.how{background:var(--bg2);border:1px solid var(--line);border-radius:20px;padding:22px;margin:0 0 44px}
.steps{display:grid;gap:14px;margin:0;padding:0;list-style:none;counter-reset:s}
.steps li{counter-increment:s;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 14px 14px 58px;position:relative}
.steps li::before{content:counter(s);position:absolute;left:14px;top:14px;width:30px;height:30px;border-radius:9px;background:var(--accent);color:var(--ink);font-weight:900;display:grid;place-items:center}
.steps b{display:block;margin-bottom:2px}
.steps span{color:var(--muted);font-size:15px}
.reel{display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:20px;margin:0 0 44px}
.next{display:grid;gap:12px;margin:0 0 44px}
.soon{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.soon div{border:1px dashed var(--line);border-radius:16px;padding:18px;display:flex;align-items:center;gap:12px;font-weight:700}
.soon span{font-size:28px}
.soon em{margin-left:auto;font-style:normal;font-size:12px;font-weight:800;color:var(--ink);background:var(--accent);border-radius:6px;padding:2px 8px}
.cta{display:flex;justify-content:center;align-items:center;text-align:center;gap:10px;padding:14px 18px;min-height:54px;border-radius:14px;font-weight:800;text-decoration:none;background:var(--text);color:var(--bg);font-size:17px}
.cta:hover{background:#fff}
footer{border-top:1px solid var(--line);color:var(--muted);font-size:14px;padding:22px 0 44px}
footer p{margin:0 0 8px}
a:focus-visible{outline:3px solid #fff;outline-offset:2px}
@media (min-width:760px){
 .grid{grid-template-columns:1fr 1fr}
 .card{padding:18px}
 .card:last-child:nth-child(odd){grid-column:1/-1;grid-template-columns:1fr 1fr;align-items:start}
 .card:last-child:nth-child(odd) .photo{aspect-ratio:1;position:sticky;top:18px}
 .steps{grid-template-columns:repeat(2,1fr)}
}
@media (min-width:980px){
 .hero{grid-template-columns:1.5fr 1fr;align-items:center;padding:40px 0 50px}
 .strip{grid-auto-flow:row;grid-template-columns:repeat(5,1fr);overflow:visible}
 .steps{grid-template-columns:repeat(4,1fr)}
}
"""


def head(title, desc=None, extra=""):
    meta = f'<meta name="description" content="{e(desc)}">\n' if desc else ""
    return f"""<!doctype html>
<html lang="fr-MA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
{meta}{extra}<meta name="theme-color" content="#0b0e14">
<meta name="color-scheme" content="dark">
<meta name="referrer" content="strict-origin-when-cross-origin">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">"""


def shop_link(o, first):
    url = o["url"] + ("&" if "?" in o["url"] else "?") + "utm_source=setupmotafar&utm_medium=referral"
    label = "Ar5es prix" if first else "Kayna 7ta hna"
    return (
        f'<a class="shop" href="{e(url)}" rel="nofollow noopener">'
        f'<span>{e(o["shop"])}<small>{label}</small></span><strong>{dh(o["price"])}</strong></a>'
    )


def img(src, alt, eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{e(src)}" alt="{e(alt)}" width="400" height="400" {load} decoding="async" referrerpolicy="no-referrer">'


tiles, cards = [], []
for i, t in enumerate(d["tiers"], 1):
    tiles.append(f"""<a class="tile" href="#t{e(t['id'])}">
      <div class="ph">{img(t['img'], t['name'], eager=i <= 2)}</div>
      <span class="t">{e(t['label'])}</span><span class="n">{e(t['name'])}</span><span class="p">{dh(t['from'])}</span></a>""")
    specs = "".join(f"<li>{e(s)}</li>" for s in t["specs"])
    pc = "".join(f'<li class="pro">{e(p)}</li>' for p in t["pros"]) + "".join(
        f'<li class="con">{e(c)}</li>' for c in t["cons"])
    shops = "".join(shop_link(o, j == 0) for j, o in enumerate(t["offers"]))
    badge = ""
    if t.get("badge"):
        cls = "badge" if t["badge"] == "Ahsan khtiyar" else "badge alt"
        badge = f'<span class="{cls}">{e(t["badge"])}</span>'
    backup = ""
    if t.get("backup"):
        b = t["backup"]
        bo = b["offers"][0]
        backup = (f'<p class="backup">Khtiyar akhor ta7t {t["id"]} DH: '
                  f'<a href="{e(bo["url"])}" rel="nofollow noopener">{e(b["name"])}</a>, men {dh(b["from"])}.</p>')
    best = " best" if t.get("badge") == "Ahsan khtiyar" else ""
    cards.append(f"""
    <article class="card{best}" id="t{e(t['id'])}">
      <div class="photo">{badge}{img(t['img'], t['name'])}</div>
      <div class="info">
      <div>
        <p class="tier"><span class="num">{i}</span>{e(t['label'])}</p>
        <h3>{e(t['name'])}</h3>
        <p class="price">men <strong>{dh(t['from'])}</strong></p>
        <span class="for">Mzyana l: {e(t['for'])}</span>
      </div>
      <ul class="specs">{specs}</ul>
      <ul class="pc">{pc}</ul>
      <p class="why">{e(t['why'])}</p>
      <p class="stock">Kayna f stock f {t['stores_in_stock']} boutiques nhar {e(d['checked_label'])}</p>
      <div class="shops">{shops}</div>
      {backup}
      </div>
    </article>""")

coming = "".join(
    f'<div><span aria-hidden="true">{c["emoji"]}</span>{e(c["name"])}<em>9rib</em></div>' for c in d["coming"])
lo, hi = d["tiers"][0]["from"], d["tiers"][-1]["from"]
title = "Ahsan souris gaming l kol budget f lMaghrib (2026) | Setup Motafar"
og_title = "Ahsan souris gaming l kol budget f lMaghrib"
desc = f"Men {lo} 7tal {hi} DH: ahsan souris gaming l kol budget, b les prix li tchafo w les boutiques f lMaghrib fin kayna."
og = f"""<link rel="canonical" href="{SITE_URL}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_MA">
<meta property="og:site_name" content="Setup Motafar">
<meta property="og:title" content="{e(og_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{SITE_URL}assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
"""
reel = ""
if d.get("reel_url"):
    reel = f"""<section class="reel"><div><h2 class="sec">Chouf l video</h2><p class="sub" style="margin:0">L Reel fin chra7t kol souris.</p></div>
    <a class="cta" href="{e(d['reel_url'])}">▶ Chouf l Reel f Instagram</a></section>"""

page = f"""{head(title, desc, og)}
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<div class="top">
  <a class="brand" href="./">SETUP MOTAFAR</a>
  <a class="toplink" href="https://www.instagram.com/{e(IG)}/">@{e(IG)}</a>
</div>
<header class="hero">
  <div>
    <p class="kicker">🖱️ Souris gaming · {e(d['checked_label'])}</p>
    <h1>Ahsan souris gaming <em>l kol budget</em> f lMaghrib</h1>
    <p class="lead">5 souris, men {dh(lo)} 7tal {dh(hi)}. Kol wa7da m3a les boutiques li kayna fihom daba w b ar5es prix.</p>
    <ul class="facts">
      <li><b>{d['stores_checked']}</b> boutique checkina</li>
      <li><b>5</b> budgets</li>
      <li><b>0</b> lien sponsorisé</li>
    </ul>
  </div>
  <aside class="creator">
    <img src="{e(C['avatar'])}" alt="{e(C['name'])}" width="72" height="72" referrerpolicy="no-referrer">
    <div>
      <p class="who">Khtiyar dyal</p>
      <p class="name">{e(C['name'])} ✔</p>
      <p class="stats"><b>{e(C['subs'])}</b> abonné f YouTube · <b>{e(C['videos'])}</b> video</p>
      <div class="links"><a class="pill" href="{e(C['youtube'])}">YouTube</a><a class="pill" href="https://www.instagram.com/{e(IG)}/">Instagram</a></div>
    </div>
  </aside>
</header>
<main>
  <section class="overview" aria-labelledby="ov">
    <h2 class="sec" id="ov">Kolchi f nadra wa7da</h2>
    <p class="sub">Clicki 3la chi souris bach tchouf tafasil w fin tcherriha.</p>
    <nav class="strip" aria-label="Budgets">{''.join(tiles)}</nav>
  </section>
  <h2 class="sec">Les 5 souris</h2>
  <p class="sub">L boutiques li kanti9 fihom kaybanou lowla, ila ma kanch chi wa7d ar5es menhom.</p>
  <div class="grid">{''.join(cards)}
  </div>
  {reel}
  <section class="how" aria-labelledby="how">
    <h2 class="sec" id="how">Kifach kankhtaro</h2>
    <p class="sub">Bla blabla, ghir l ar9am.</p>
    <ol class="steps">
      <li><b>{d['stores_checked']} boutique marocaine</b><span>Kan9raw les prix dyal kol boutique online f lMaghrib.</span></li>
      <li><b>Ghir li kayna f stock</b><span>Ila souris ma kaynach, ma katbanch.</span></li>
      <li><b>Ar5es prix lowel</b><span>W ila tsawaw, l boutiques li kanti9 fihom homa lowlin.</span></li>
      <li><b>7ta wa7d ma khalasna</b><span>Ma kayn 7ta lien affilié w 7ta boutique sponsorisée.</span></li>
    </ol>
  </section>
  <section class="next" aria-labelledby="next">
    <h2 class="sec" id="next">Chno jay</h2>
    <div class="soon">{coming}</div>
    <a class="cta" href="https://www.instagram.com/{e(IG)}/">Tabe3 @{e(IG)} bach matfoutekch la liste jaya →</a>
  </section>
</main>
<footer>
  <p>Les prix jaw men les sites dyal les boutiques nhar {e(d['checked_label'])} w kaytbedlo dghya: chouf l prix w stock f boutique 9bel ma techri. Tsawer dyal les produits men UltraPC.</p>
  <p><a href="confidentialite.html">Confidentialité</a> · Setup Motafar dyal <a href="https://www.instagram.com/{e(IG)}/">@{e(IG)}</a></p>
</footer>
</div>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, encoding="utf-8")

privacy = f"""{head("Confidentialité | Setup Motafar", extra='<meta name="robots" content="noindex">' + chr(10))}
<style>{BASE_CSS}
.wrap{{max-width:720px;padding-top:28px;padding-bottom:48px}}
a{{color:var(--accent)}}
h1{{font-size:30px;margin:0 0 16px}}
</style>
</head>
<body>
<div class="wrap">
<p><a href="./">← Rje3 l Setup Motafar</a></p>
<h1>Confidentialité</h1>
<p>Had site ma fih la cookies, la statistiques, la publicité. W ma kaytlob mennek 7ta information.</p>
<p>Site héberger 3and GitHub Pages (GitHub, Inc.). Bhal ay hébergeur, GitHub kaysajel l adresse IP dyal les visiteurs bach ykhdem service w y7mih. Ktar d les infos: <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement" rel="nofollow noopener">la politique de confidentialité dyal GitHub</a>.</p>
<p>Tsawer dyal les souris kaytchargaw men site dyal UltraPC, w tswira dyal ForZe Oussama men YouTube (Google). Had les sites kaychoufo l adresse IP dyalek mli kaytchargaw tsawer.</p>
<p>Les boutons dyal les boutiques kaydiwk l les sites dyalhom. Temma, les règles de confidentialité dyalhom homa li kaytab9o.</p>
<p>3andek chi so2al? Kteb l <a href="https://www.instagram.com/{e(IG)}/">@{e(IG)}</a> f Instagram.</p>
</div>
</body>
</html>
"""
(ROOT / "confidentialite.html").write_text(privacy, encoding="utf-8")

notfound = f"""{head("Page ma kaynach | Setup Motafar")}
<style>{BASE_CSS}
body{{display:grid;place-items:center;min-height:100vh;text-align:center;padding:16px}}
a{{color:var(--accent);font-weight:700}}
</style>
</head>
<body><div><h1>Had la page ma kaynach</h1><p><a href="/">Chouf ahsan souris l kol budget →</a></p></div></body>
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
