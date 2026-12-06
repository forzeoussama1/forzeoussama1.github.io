"""Builds index.html from data/mice.json.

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


def dh(n):
    return f"{n:,}".replace(",", " ") + " DH"


def shop_link(o):
    url = o["url"] + ("&" if "?" in o["url"] else "?") + "utm_source=setupmotafar&utm_medium=referral"
    return (
        f'<a class="shop" href="{e(url)}" rel="nofollow noopener">'
        f'<span>{e(o["shop"])}</span><strong>{dh(o["price"])}</strong></a>'
    )


cards = []
for i, t in enumerate(d["tiers"], 1):
    specs = "".join(f"<li>{e(s)}</li>" for s in t["specs"])
    shops = "".join(shop_link(o) for o in t["offers"])
    backup = ""
    if t.get("backup"):
        b = t["backup"]
        bo = b["offers"][0]
        backup = (
            f'<p class="backup">Autre bon choix sous 150 DH : <a href="{e(bo["url"])}" rel="nofollow noopener">'
            f'{e(b["name"])}</a>, dès {dh(b["from"])}.</p>'
        )
    cards.append(f"""
    <article class="card" id="t{e(t['id'])}">
      <p class="tier"><span class="num">{i}</span>{e(t['label'])}</p>
      <h2>{e(t['name'])}</h2>
      <p class="price">dès <strong>{dh(t['from'])}</strong></p>
      <ul class="specs">{specs}</ul>
      <p class="why">{e(t['why'])}</p>
      <p class="stock">En stock dans {t['stores_in_stock']} boutiques le {e(d['checked_label'])}</p>
      <div class="shops">{shops}</div>
      {backup}
    </article>""")

chips = "".join(
    f'<a href="#t{e(t["id"])}">{e(t["label"].replace("Moins de ", "&lt; "))}</a>'.replace("&amp;lt;", "&lt;")
    for t in d["tiers"]
)
coming = "".join(
    f'<li><span aria-hidden="true">{c["emoji"]}</span> {e(c["name"])} <em>bientôt</em></li>' for c in d["coming"]
)
ig = d["instagram"]
title = "Meilleure souris gamer pour chaque budget au Maroc (2026) | Setup Motafar"
desc = ("De 129 à 639 DH : la meilleure souris gaming pour chaque budget, "
        "avec les prix vérifiés et les boutiques marocaines où elle est en stock.")

page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE_URL}">
<meta name="theme-color" content="#0d1117">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Setup Motafar">
<meta property="og:title" content="La meilleure souris gamer pour chaque budget au Maroc">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{SITE_URL}assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<style>
:root{{--bg:#0d1117;--card:#161b22;--line:#2b3440;--text:#f0f3f6;--muted:#a9b4c0;--accent:#7ee787;--accent-ink:#0d1117}}
*{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%;scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--text);font:17px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","Noto Sans Arabic",sans-serif}}
a{{color:inherit}}
.wrap{{max-width:720px;margin:0 auto;padding:0 16px}}
header{{padding:28px 0 8px}}
.brand{{display:inline-block;font-weight:800;letter-spacing:.06em;font-size:14px;color:var(--accent-ink);background:var(--accent);padding:4px 10px;border-radius:6px}}
h1{{font-size:clamp(28px,7vw,40px);line-height:1.15;margin:14px 0 8px}}
.lead{{color:var(--muted);margin:0 0 6px}}
.checked{{font-size:15px;color:var(--muted);margin:0}}
nav.chips{{position:sticky;top:0;z-index:5;background:var(--bg);display:flex;gap:8px;overflow-x:auto;padding:12px 16px;margin:16px -16px 0;border-bottom:1px solid var(--line);scrollbar-width:none}}
nav.chips a{{flex:0 0 auto;text-decoration:none;font-weight:600;font-size:15px;border:1px solid var(--line);border-radius:999px;padding:8px 14px;min-height:44px;display:flex;align-items:center}}
nav.chips a:hover,nav.chips a:focus-visible{{border-color:var(--accent)}}
main{{padding:16px 0 8px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin:0 0 16px;scroll-margin-top:80px}}
.tier{{display:flex;align-items:center;gap:10px;margin:0;font-weight:700;color:var(--accent)}}
.num{{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--accent);color:var(--accent-ink);font-size:15px}}
.card h2{{font-size:24px;line-height:1.2;margin:10px 0 2px}}
.price{{margin:0 0 10px;color:var(--muted)}}
.price strong{{color:var(--text);font-size:26px}}
.specs{{list-style:none;padding:0;margin:0 0 10px;display:flex;flex-wrap:wrap;gap:6px}}
.specs li{{font-size:14px;border:1px solid var(--line);border-radius:6px;padding:3px 8px;color:var(--muted)}}
.why{{margin:0 0 10px}}
.stock{{font-size:14px;color:var(--muted);margin:0 0 10px}}
.shops{{display:grid;gap:8px}}
.shop{{display:flex;justify-content:space-between;align-items:center;min-height:48px;padding:10px 14px;border-radius:10px;text-decoration:none;background:#21262d;border:1px solid var(--line);font-weight:600}}
.shop:first-child{{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}}
.shop:focus-visible,nav.chips a:focus-visible,.follow:focus-visible{{outline:3px solid #fff;outline-offset:2px}}
.backup{{font-size:15px;color:var(--muted);margin:12px 0 0}}
.next{{border:1px dashed var(--line);border-radius:14px;padding:18px;margin:0 0 16px}}
.next h2{{font-size:20px;margin:0 0 8px}}
.next ul{{list-style:none;padding:0;margin:0 0 14px}}
.next li{{padding:4px 0}}
.next em{{font-style:normal;font-size:13px;color:var(--accent-ink);background:var(--accent);border-radius:4px;padding:1px 6px;margin-left:6px}}
.follow{{display:flex;justify-content:center;align-items:center;text-align:center;padding:10px 16px;min-height:48px;border-radius:10px;font-weight:700;text-decoration:none;background:var(--text);color:var(--bg)}}
footer{{color:var(--muted);font-size:14px;padding:8px 0 40px}}
footer p{{margin:0 0 8px}}
</style>
</head>
<body>
<div class="wrap">
<header>
  <span class="brand">SETUP MOTAFAR</span>
  <h1>La meilleure souris gamer pour chaque budget au Maroc</h1>
  <p class="lead">Une souris par budget, de {dh(d['tiers'][0]['from'])} à {dh(d['tiers'][-1]['from'])}, avec les boutiques où elle est en stock.</p>
  <p class="checked">Prix vérifiés le {e(d['checked_label'])}</p>
  <nav class="chips" aria-label="Budgets">{chips}</nav>
</header>
<main>
{''.join(cards)}
  <section class="next" aria-labelledby="next-title">
    <h2 id="next-title">La suite arrive</h2>
    <ul>{coming}</ul>
    <a class="follow" href="https://www.instagram.com/{e(ig)}/">Suis @{e(ig)} pour ne pas rater la prochaine liste</a>
  </section>
</main>
<footer>
  <p>Les prix viennent des sites des boutiques et changent vite : vérifie le prix et le stock sur la boutique avant d'acheter.</p>
  <p>Aucun lien affilié, aucune boutique ne paie pour apparaître ici.</p>
  <p><a href="confidentialite.html">Confidentialité</a> · Setup Motafar par <a href="https://www.instagram.com/{e(ig)}/">@{e(ig)}</a></p>
</footer>
</div>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, encoding="utf-8")

sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{SITE_URL}</loc><lastmod>{d['checked']}</lastmod></url>
</urlset>
"""
(ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
print("built index.html and sitemap.xml")
