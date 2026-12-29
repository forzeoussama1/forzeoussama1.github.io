"""Builds the Setup Motafar site.

Run:  python3 build.py   (standard library only)
Data: data/site.json  mice, shops, prices (the daily price check updates it)
      data/text.json  every sentence on the site, one opinion per mouse
Look: assets/style.css, assets/app.js
Pages: index.html, souris/<key>.html, boutiques.html, fake.html, pros.html,
       confidentialite.html, 404.html, stats.html, sitemap.xml, manifest.webmanifest, sw.js
"""
import hashlib
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://forzeoussama1.github.io/"
d = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
T = json.loads((ROOT / "data" / "text.json").read_text(encoding="utf-8"))
P, U, V, G = d["products"], T["ui"], T["verdicts"], T["pages"]
LOGO = (ROOT / "assets" / "logo.svg.txt").read_text(encoding="utf-8").strip()
VER = hashlib.sha1(b"".join((ROOT / "assets" / f).read_bytes() for f in ("style.css", "app.js"))).hexdigest()[:8]
IG = f"https://www.instagram.com/{d['instagram']}/"
YT = d["creator"]["youtube"]
DISCORD = d["creator"].get("discord") or "https://discord.gg/a42KZGbjvw"
API = d.get("api", "").rstrip("/")
TRUSTED = set(d["trusted_shops"])
EXT = 'target="_blank" rel="noopener"'
MONTHS = "يناير فبراير مارس أبريل ماي يونيو يوليوز غشت شتنبر أكتوبر نونبر دجنبر".split()
TODAY = date.fromisoformat(d["checked"])
FIRST = d.get("prices_from", d["checked"])     # date of the first price reading, for offers never re-read
FRESH, MAX_AGE = 10, 30                        # days: a price older than FRESH never leads, older than MAX_AGE is hidden

# Shop facts read from each shop's own site on 19 Dec 2026 (nothing listed = the site doesn't say)
SHOPS = {
    "UltraPC": dict(c=["Casablanca", "Rabat", "Marrakech", "Agadir", "Tanger"], cod=1, card=1, vir=1, dl="24–48 h"),
    "Techspace": dict(c=["Casablanca", "Marrakech"]),
    "Asus Store": dict(c=["Casablanca"]),
    "Bestmark": dict(c=["Casablanca"], cod=1),
    "CasaConfig": dict(c=["Casablanca"]),
    "SetupGame": dict(c=["Tanger", "Témara", "Casablanca", "Marrakech"], cod=1, vir=1),
    "NextLevel PC": dict(c=["Rabat", "Casablanca", "Marrakech"], cod=1, card=1, vir=1),
    "Africa Gaming": dict(c=["Tanger"], cod=1, vir=1, free=499, fee=40),
    "AgaGaming": dict(c=["Agadir"]),
    "Lehardware": dict(c=[], cod=1),
    "PCPortable": dict(c=["Casablanca"], cod=1, card=1, vir=1, dl="24–48 h"),
    "PCStore": dict(c=["Salé"], cod=1, dl="24–72 h"),
    "IderGame": dict(c=["Casablanca"], free=0),
    "Inbit": dict(c=["Casablanca"], cod=1, free=1000),
    "Osaka Gaming": dict(c=["Casablanca", "Rabat", "Oujda"], dl="24–48 h"),
    "ProGear": dict(c=["Casablanca"], cod=1),
    "Qwerty": dict(c=["Nador"], cod=1, free=2000, dl="48 h"),
    "GamingLab": dict(c=["Casablanca"], vir=1, free=2000),
    "Myordi": dict(c=["Casablanca"], vir=1),
    "Maydan": dict(c=["Témara"], free=499),
    "SmartMarket": dict(c=[], cod=1, vir=1, dl="24–72 h"),
    "Espace Gamers": dict(c=["Agadir"], cod=1, dl="24–48 h"),
    "Petitsprix": dict(c=["Casablanca"]),
}
CITIES = ["Casablanca", "Rabat", "Marrakech", "Tanger", "Agadir", "Oujda", "Nador"]
NEAR = {"Salé": "Rabat", "Témara": "Rabat"}


# ---------- text helpers ----------
def e(s):
    return html.escape(str(s))


def bi(s):
    """Arabic text with its Latin words and numbers isolated, so nothing jumps around."""
    s = re.sub(r"(?:(?<= )|^)([وفبل]) (?=\S)", "\\1\u00a0", str(s))
    w = r"[A-Za-zÀ-ÿ0-9@~](?:[A-Za-zÀ-ÿ0-9]|[.,'%/+\-–](?=[A-Za-zÀ-ÿ0-9]))*%?"
    s = re.sub(r"(\d) (DH|Hz|DPI|h|g)\b", "\\1\u00a0\\2", s)
    s = re.sub(r"(\d) و\u00a0(\d)", "\\1\u00a0و\u00a0\\2", s)
    return re.sub(r"\{\w\}(?: DH)?|" + w + r"(?:[ \u00a0]" + w + ")*", lambda m: f"<bdi>{m.group(0)}</bdi>", html.escape(s, quote=False))


def t(s, /, **k):
    return bi(s.format(**k))


def num(n):
    return f"{int(n):,}".replace(",", "\u00a0")


def nm(n):
    for a in ("G502 X", "V2 X", "V3 X", "Naga V2", "Haste 2", "G Pro X2", "G Pro X", "G Pro 2", "Superlight 2", "Viper V3", "DeathAdder V3", "DeathAdder V2", "Basilisk V3", "V4 Pro", "V3 Pro"):
        n = n.replace(a, a.replace(" ", "\u00a0"))
    return n


def dm(iso):
    x = date.fromisoformat(iso)
    return f"{x.day} {MONTHS[x.month - 1]}"


# ---------- offers: in stock, cheapest first, then recently checked, then the shops he trusts ----------
def seen(o):
    return o.get("checked") or FIRST


def age(o):
    return (TODAY - date.fromisoformat(seen(o))).days


for p in P.values():
    if "offers" in p:
        on = [o for o in p["offers"] if not o.get("oos")]
        on = [o for o in on if age(o) <= MAX_AGE] or on
        lead = [o for o in on if age(o) <= FRESH]
        low = min((o["price"] for o in lead), default=0)
        p["on"] = sorted(on, key=lambda o: (age(o) > FRESH and o["price"] <= low, o["price"], age(o) > FRESH,
                                            o.get("domain") not in TRUSTED, age(o), o["shop"]))
        if lead and age(p["on"][0]) > FRESH:
            p["on"].sort(key=lambda o: age(o) > FRESH)
KEYS = sorted((k for k in d["catalog"] if P[k].get("on")), key=lambda k: (P[k]["on"][0]["price"], P[k]["name"]))


def best(k):
    return P[k]["on"][0]


def price(k):
    return best(k)["price"]


def grams(k):
    m = re.search(r"\d+", P[k].get("weight") or "")
    return int(m.group()) if m else 0


# one pick per budget: his pick, else its backup, else the best mouse that fits the budget
PICK, taken = {}, set()
for x in d["tiers"]:
    b = int(x["id"])
    k = next((k for k in (x["product"], x.get("backup")) if k in KEYS and price(k) <= b and k not in taken), None)
    if not k:
        fit = [j for j in KEYS if price(j) <= b and j not in taken]
        k = max(fit, key=lambda j: (P[j].get("level", 0), price(j)), default=None)
    if k:
        PICK[b] = k
        taken.add(k)
TIER = {k: b for b, k in PICK.items()}


def light(b):
    x = T["light"].get(str(b))
    return x if x and x["k"] in KEYS and x["k"] != PICK.get(b) and price(x["k"]) <= b else None


def out(o):
    return e(o["url"] + ("&" if "?" in o["url"] else "?") + "utm_source=setupmotafar&utm_medium=referral")


def shop_link(o, k):
    return f'href="{out(o)}" target="_blank" rel="nofollow noopener" data-shop="{e(o["shop"])}" data-p="{k}"'


def pic(k, root="", small=True, eager=False):
    s = f'assets/img/{k}{"-s" if small else ""}.webp'
    n = 120 if small else 640
    return (f'<img src="{root}{s}" alt="{"" if small else e(P[k]["name"])}" width="{n}" height="{n}" '
            + ('fetchpriority="high"' if eager else 'loading="lazy"') + ">")


def kind(k):
    return ", ".join(filter(None, [f"{grams(k)} غرام" if grams(k) else "", U["f_wl"] if P[k].get("wireless") else U["f_wd"]])).replace(",", "،")


def nshops(n):
    return U["n1"] if n == 1 else U["n2"] if n == 2 else (U["n10"] if n <= 10 else U["n11"]).format(n=n)


def brand(k):
    return re.sub(r" *\(.*", "", P[k].get("brand") or "") or P[k]["name"].split()[0]


# hand sizes a mouse suits: from its length and width, corrected where the written opinion says otherwise
BIG_ONLY = {"dae", "dav3hs", "dav3pro", "sl2dex", "g502x"}


def hands(k):
    m = re.findall(r"\d+(?:,\d+)?", P[k].get("dims") or "")
    if len(m) < 2:
        return []
    L, W = (float(x.replace(",", ".")) for x in m[:2])
    if k in BIG_ONLY:
        return ["l"]
    return [h for h, on in (("s", L <= 120 and W <= 70), ("m", 116 <= L <= 127.5 and W <= 70), ("l", L >= 124 or W > 72)) if on]


SOON = "".join(f'<span><bdi>{x}</bdi> <i>{U["soon"]}</i></span>' for x in ("Claviers", "Casques", "Écrans", "Tapis"))


# ---------- page shell ----------
def page(path, title, desc, body, root="", h=False, noindex=False, ld=None, og="assets/og.jpg"):
    url = SITE + ("" if path == "index.html" else path)
    home = root or "./"
    meta = ('<meta name="robots" content="noindex">' if noindex else f"""<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="ar_MA"><meta property="og:site_name" content="Setup Motafar">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">""")
    beacon = (f"""<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "{e(d['cf_beacon'])}"}}'></script>"""
              if d.get("cf_beacon") else "")
    data = f'<script type="application/ld+json">{js(ld)}</script>' if ld else ""
    (ROOT / path).parent.mkdir(exist_ok=True)
    (ROOT / path).write_text(f"""<!DOCTYPE html>
<html lang="ary" dir="rtl" data-api="{e(API)}" data-root="{root}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
{meta}
<meta name="theme-color" content="#161512">
<meta name="color-scheme" content="light">
<meta name="darkreader-lock">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}assets/apple-touch-icon.png">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="preload" href="{root}assets/fonts/lalezar-arabic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/style.css?v={VER}">
</head>
<body>
<header class="top"><div class="w"><a class="logo" href="{home}">{LOGO}</a><form class="se" action="{home}" role="search"><input type="search" name="q" id="q" placeholder="{U['search']}" aria-label="{U['search']}" autocomplete="off"></form>
<nav><a href="{root}comparer.html">{bi(U['nav_cmp'])}</a><a href="{root}boutiques.html">{bi(U['nav_shops'])}</a><a href="{root}pros.html">{bi(U['nav_pros_s'])}</a><a href="{root}fake.html">{bi(U['nav_fake'])}</a></nav></div></header>
<div class="tabs"><div class="w"><a href="{home}"{' aria-current="page"' if h else ''}><bdi>Souris</bdi></a>{SOON}</div></div>
<main class="w">
{body}
</main>
<footer><div class="w"><div><a class="logo" href="{home}">{LOGO}</a><p>{bi(U['follow'])}</p></div>
<ul><li><a href="{IG}" {EXT}>Instagram</a></li><li><a href="{e(YT)}" {EXT}>YouTube</a></li><li><a href="{DISCORD}" {EXT}>Discord</a></li></ul>
<ul><li><a href="{root}comparer.html">{bi(U['cmp_h1'])}</a></li><li><a href="{root}boutiques.html">{bi(U['nav_shops'])}</a></li><li><a href="{root}pros.html">{bi(U['nav_pros'])}</a></li><li><a href="{root}fake.html">{bi(U['nav_fake'])}</a></li><li><a href="{root}confidentialite.html">Confidentialité</a></li></ul></div></footer>
{data}<script src="{root}assets/app.js?v={VER}" defer></script>
{beacon}
</body>
</html>
""", encoding="utf-8")


def js(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# ---------- home ----------
def card(k, i=9, root="", small=None, tag=True):
    em = f'<em>{t(U["tier"], b=num(TIER[k]))}</em>' if tag and k in TIER else ""
    use = " ".join(u for u in ("FPS", "MMO") if u in P[k].get("uses", []))
    return (f'<li data-k="{k}" data-p="{price(k)}" data-w="{int(bool(P[k].get("wireless")))}" data-b="{e(brand(k))}" data-u="{use}" data-h="{" ".join(hands(k))}" data-n="{e(P[k]["name"].lower())}">'
            f'<a href="{root}souris/{k}.html">{em}{pic(k, root, eager=i < 4)}<b dir="ltr">{e(nm(P[k]["name"]))}</b><small>{bi(small or kind(k))}</small>'
            f'<span class="pr"><strong dir="ltr">{num(price(k))} DH</strong><small>{bi(nshops(len(P[k]["on"])))}</small></span></a></li>')


def feature(b):
    """The big first card once a budget is chosen."""
    k = PICK[b]
    o, li = best(k), light(b)
    alt = (f'<p class="alt">{bi(li["t"])} <a href="souris/{li["k"]}.html"><bdi>{e(nm(P[li["k"]]["name"]))}</bdi></a> ب <bdi>{num(price(li["k"]))}&nbsp;DH</bdi></p>'
           if li else "")
    return (f'<a class="fp" href="souris/{k}.html">{pic(k, small=False)}</a><div><em>{t(U["ans"], b=num(b))}</em><h2 dir="ltr"><a href="souris/{k}.html">{e(nm(P[k]["name"]))}</a></h2>'
            f'<p class="big" dir="ltr">{num(o["price"])} DH</p><p class="v">{bi(V[k])}</p>{alt}'
            f'<p class="act"><a class="go" {shop_link(o, k)}><span>{t(U["cta"], s=o["shop"])}</span></a><a class="all" href="souris/{k}.html">{bi(U["all_shops"])}</a></p></div>')


BR = sorted({brand(k) for k in KEYS}, key=lambda b: (-sum(brand(k) == b for k in KEYS), b))
WL = (("", U["f_all"]), ("1", U["f_wl"]), ("0", U["f_wd"]))
HS = (("", U["f_all"]), ("s", U["h_s"]), ("m", U["h_m"]), ("l", U["h_l"]))
US = (("", U["f_all"]), ("FPS", "FPS"), ("MMO", "MMO"))


def group(name, attr, items, cls=""):
    return (f'<div class="g{cls}" role="group" aria-label="{e(name)}"><h2>{bi(name)}</h2>'
            + "".join(f'<button type="button" data-{attr}="{e(a)}" aria-pressed="{"false" if a else "true"}">{bi(n)}</button>' for a, n in items) + "</div>")


def sel(name, attr, items):
    return f'<select data-s="{attr}" aria-label="{e(name)}">' + "".join(f'<option value="{e(a)}">{e(n if a else name)}</option>' for a, n in items) + "</select>"


ALL = U["f_all"]
side = (group(U["h1"][1], "max", [("", ALL)] + [(str(b), f"{num(b)} DH") for b in sorted(PICK)], " bu") + group(U["g_hand"], "h", HS) + f'<p class="ck">{bi(U["h_how"])}</p>'
        + group(U["g_wl"], "w", WL)
        + group(U["g_use"], "u", US) + group(U["g_br"], "b", [("", ALL)] + [(b, b) for b in BR]))
chips = "".join(f'<button type="button" data-max="{b or ""}" aria-pressed="{"false" if b else "true"}">{f"<bdi>{num(b)}</bdi>" if b else ALL}</button>' for b in [0] + sorted(PICK))
page("index.html", "Setup Motafar: أرخص أثمنة les souris gaming ف المغرب",
     f"قارن أثمنة les souris gaming ف المغرب ب الدرهم وشوف أحسن وحدة ف كل budget. {len(KEYS)} souris، من {num(price(KEYS[0]))} DH، والثمن كيتشيكا كل نهار.",
     f"""<div class="cols"><aside>{side}</aside><div>
<div class="chips" role="group" aria-label="{e(U['g_bud'])}"><b>{bi(U['h1'][1])}</b>{chips}</div>
<div class="sels">{sel(U['g_hand_s'], "h", HS)}{sel(U['g_wl'], "w", WL)}{sel(U['g_br'], "b", [("", ALL)] + [(b, b) for b in BR])}</div>
<div class="hd"><h1>{bi(U['home_h1'])}</h1><p id="n" aria-live="polite">{t(U['count'], n=len(KEYS))}</p><p id="hw" class="ck" hidden>{bi(U['h_how'])}</p></div>
<ul class="grid" id="list">{"".join(card(k, i) for i, k in enumerate(KEYS))}</ul>
<div class="none" hidden><p>{bi(U['none'])}</p><button type="button" class="reset">{bi(U['reset'])}</button></div>
</div></div>
<section class="trio"><h2>{bi(U['before'])}</h2><ul>{"".join(f'<li><a href="{u}"><b>{bi(a)}</b><small>{bi(b)}</small></a></li>' for u, a, b in (("comparer.html", U['cmp_h1'], U['b_cmp']), ("boutiques.html", G['shops_h1'], U['b_shops']), ("fake.html", G['fake_h1'], U['b_fake']), ("pros.html", G['pros_h1'], U['b_pros'])))}</ul></section>
<section class="note"><h2>{bi(U['why_h'])}</h2><p>{t(U['why_p'], n=d['stores_checked'])}</p></section>
<script type="application/json" id="data">{js({"f": {str(b): feature(b) for b in PICK}, "p": {str(b): k for b, k in PICK.items()}, "n": bi(U["count"]), "n1": bi(U["count1"])})}</script>""", h=True,
     ld={"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
         {"@type": "ListItem", "position": i + 1, "url": f"{SITE}souris/{PICK[b]}.html", "name": P[PICK[b]]["name"]} for i, b in enumerate(sorted(PICK))]})


# ---------- one page per mouse ----------
def hours(s):
    m = re.search(r"~(\d+) h", s or "")
    return f"، تقريبا {m.group(1)} ساعة" if m else ""


NB = re.compile(r"\b(USB-C|Gen-\d)\b")     # never break a line at these hyphens


def spec_rows(k):
    p = P[k]
    w, bat, hz, rgb, sh = (p.get(x) or "" for x in ("weight", "battery", "hz", "rgb", "shape"))
    r = [("Capteur", p.get("sensor")), ("DPI", num(p["dpi"]) if p.get("dpi") else "")]
    a = re.match(r"(\d+) Hz \(([\d/]+) b dongle\)", hz)
    r.append(("Polling rate", f"{a[1]} Hz، ولا {a[2]} Hz ب dongle آخر" if a else re.sub(r"Jusqu'à (\d+ Hz)", r"حتى ل \1", hz)))
    r.append(("الوزن", "70 غرام بالحجرة، 60 بلا بيها" if "bla pile" in w else
              f"{grams(k)} غرام" + ("، بالحجرة" if "pile" in w else "") + ("، وتقدر تزيد 18 غرام" if "+18" in w else "") if grams(k) else ""))
    dims = p.get("dims") or ""
    r.append(("القياس", dims if "×" in dims else ""))
    r.append(("الشكل", ("Ergonomique" if sh.startswith("Erg") else "Symétrique") + ("، لليمنى والعسرا" if "gaucher" in sh else "، لليد اليمنى") if sh else ""))
    r.append(("Boutons", p.get("buttons")))
    if p.get("wireless"):
        r.append(("Connexion", re.sub(r" \(dongle USB\)", "", (p.get("conn") or "").replace(" w ", " + ").replace(", ", " + "))))
        r.append(("Batterie", (f"حجرة {'AA ولا AAA' if 'AAA' in bat else 'AA'}" if bat.startswith("Pile") else "كتشارجا" if bat else "") + hours(bat) + ("، معاها dock" if "dock" in bat else "")))
    else:
        r.append(("Connexion", "بالخيط"))
    r.append(("RGB", "لا" if rgb == "La" else "لون واحد" if rgb.startswith("Vert") else "ف dock" if "dock" in rgb else "كاين" if rgb else ""))
    r = [(a, b.replace(" mm", " mm").replace("× ", "× ") if a == "القياس" else b) for a, b in r]
    r.insert(5, ("اليد", "، ".join(U["h1" + h] for h in hands(k))))
    return [(a, f"<bdi dir=ltr>{e(b)}</bdi>" if "×" in str(b) else NB.sub(r"<span class=nb>\1</span>", bi(b))) for a, b in r if b and b != "—"]


def specs(k):
    return "".join(f"<div><dt>{bi(a)}</dt><dd>{b}</dd></div>" for a, b in spec_rows(k))


def shop_row(o, k):
    i = SHOPS.get(o["shop"], {})
    sub = [] if seen(o) == d["checked"] else [t(U["other"], d=dm(seen(o)))]
    if i.get("cod"):
        sub.append(bi(U["cod"]))
    elif i.get("c"):
        sub.append(bi(G["stores"] + " " + "، ".join(i["c"])))
    return (f'<li><a {shop_link(o, k)}><span><b dir="ltr">{e(o["shop"])}</b>' + (f'<small>{"، ".join(sub)}</small>' if sub else "")
            + f'</span><strong dir="ltr">{num(o["price"])} DH</strong><i>{bi(U["see"])}</i></a></li>')


def compare(k, j):
    g = grams(k) - grams(j)
    w = f"أخف ب {g} غرام" if g > 0 else f"أثقل ب {-g} غرام" if g < 0 else "نفس الوزن"
    return w + "، " + (U["f_wl"] if P[j].get("wireless") else U["f_wd"])


def alts(k):
    L = [j for j in T["alts"].get(k, []) if j in KEYS]
    near = sorted((j for j in KEYS if j != k and j not in L), key=lambda j: (not set(P[j].get("uses", [])) & set(P[k].get("uses", [])), abs(price(j) - price(k))))
    return sorted((L + near)[:4], key=price)


for k in KEYS:
    p, o, L = P[k], best(k), P[k]["on"]
    lo, hi = min(x["price"] for x in L), max(x["price"] for x in L)
    rest = len(L) - 6
    label = U["one_shop"] if rest == 1 else U["two_shops"] if rest == 2 else (U["more_shops"] if rest <= 10 else U["more_shops_big"]).format(n=rest)
    more = f'<details><summary><span>{bi(label)}</span></summary><ul class="sh">{"".join(shop_row(x, k) for x in L[6:])}</ul></details>' if rest > 0 else ""
    span = nshops(len(L)) + ("، " + U["span"].format(a=num(lo), b=num(hi)) if hi > lo else "")
    em = f'<em>{t(U["tier"], b=num(TIER[k]))}</em>' if k in TIER else ""
    page(f"souris/{k}.html", f"{p['name']}: الثمن ف المغرب، من {num(o['price'])} DH | Setup Motafar",
         f"{p['name']} كاينة ب {num(o['price'])} DH عند {o['shop']}. {V[k]}",
         f"""<p class="back"><a href="../">{bi(U['nav_all'])}</a></p>
<section class="box prod"><figure>{pic(k, "../", small=False, eager=True)}</figure><div class="pi">{em}<h1 dir="ltr">{e(nm(p['name']))}</h1><p class="k">{bi(kind(k))}</p><p class="big" dir="ltr">{num(o['price'])} DH</p></div>
<div class="pv"><h2>{bi(U['verdict_h'])}</h2><p class="v">{bi(V[k])}</p><p class="act"><a class="go" {shop_link(o, k)}><span>{t(U['cta'], s=o['shop'])}</span></a></p><p class="ck">{t(U['day'], d=dm(seen(o)))}</p></div></section>
<div class="two"><section class="box offers"><div class="bh"><h2>{bi(U['shops_h'])}</h2><p>{bi(span)}</p></div><ul class="sh">{"".join(shop_row(x, k) for x in L[:6])}</ul>{more}
<p class="fk"><a href="../fake.html?m={k}">{bi(U['fake'])}</a></p></section>
<section class="box spec"><h2>{bi(U['specs'])}</h2><dl>{specs(k)}</dl></section></div>
<section class="cmp"><div class="ch"><h2>{bi(U['compare_h'])}</h2><a href="../comparer.html?a={k}">{bi(U['cmp_btn'])}</a></div><ul class="grid g4">{"".join(card(j, root="../", small=compare(k, j)) for j in alts(k))}</ul></section>""",
         root="../", ld={"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": V[k], "image": f"{SITE}assets/img/{k}.webp",
                         "brand": {"@type": "Brand", "name": brand(k)},
                         "offers": {"@type": "AggregateOffer", "priceCurrency": "MAD", "lowPrice": lo,
                                    "highPrice": hi, "offerCount": len(L), "availability": "https://schema.org/InStock"}})
for f in (ROOT / "souris").glob("*.html"):         # a mouse that sold out everywhere sends its visitors home
    if f.stem not in KEYS:
        f.write_text(f'<!DOCTYPE html><html lang="ary" dir="rtl"><meta charset="utf-8"><title>Setup Motafar</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=../"><p><a href="../">{bi(G["nf_a"])}</a></p></html>', encoding="utf-8")

# ---------- shops ----------
cnt, dom = {}, {}
for k in KEYS:
    for o in P[k]["on"]:
        cnt[o["shop"]] = cnt.get(o["shop"], 0) + 1
        dom[o["shop"]] = o["domain"]


def shop_facts(n):
    i = SHOPS.get(n, {})
    a = [G["stores"] + " " + "، ".join(i["c"]) if i.get("c") else G["online"]]
    pay = [G[x] for x in ("cod", "card", "vir") if i.get(x)]
    ship = [G["free0"]] if i.get("free") == 0 else [G["free"].format(n=num(i["free"]))] if i.get("free") else []
    if i.get("fee"):
        ship.append(G["fee"].format(n=i["fee"]))
    if i.get("dl"):
        ship.append(G["dl"].format(t=i["dl"]))
    lines = [a[0]] + (["، ".join(pay)] if pay else []) + (["، ".join(ship)] if ship else [])
    if not pay and not ship:
        lines.append(G["unknown"])
    return "".join(f"<small>{bi(x)}</small>" for x in lines)


opts = "".join(f'<option value="{c}">{c}</option>' for c in CITIES)
shops = "".join(f'<li data-city="{e(" ".join(sorted({NEAR.get(c, c) for c in SHOPS.get(n, {}).get("c", [])})))}"><a href="https://{e(dom[n])}" {EXT}><span><b dir="ltr">{e(n)}</b>{shop_facts(n)}</span><em>{t(G["has"], n=cnt[n])}</em></a></li>'
                for n in sorted(cnt, key=lambda n: (-cnt[n], n)))
page("boutiques.html", "المحلات ديال les souris gaming ف المغرب: la livraison و le paiement | Setup Motafar",
     f"{len(cnt)} محل ف المغرب عندهم souris gaming ف stock: فين كاينين، كيفاش كتخلص، وشحال la livraison.",
     f"""<div class="ph"><h1>{bi(G['shops_h1'])}</h1><p>{t(G['shops_p'], n=len(cnt))}</p></div>
<section><p class="fld box"><label for="city">{bi(G['city'])}</label><select id="city"><option value="">{bi(G['city_all'])}</option>{opts}</select></p>
<ul class="sl">{shops}</ul><p class="none" hidden>{bi(G['none_city'])}</p><p class="ck">{bi(G['shops_note'])}</p></section>""")

# ---------- two mice side by side ----------
def cmp_data(k):
    p, o = P[k], best(k)
    hz = re.match(r"(?:Jusqu'à )?(\d+)", p.get("hz") or "")
    h = re.search(r"~(\d+) h", p.get("battery") or "")
    return {"n": nm(p["name"]), "p": o["price"], "s": o["shop"], "u": out(o).replace("&amp;", "&"), "c": bi(nshops(len(p["on"]))), "v": bi(V[k]),
            "g": grams(k), "h": int(hz[1]) if hz else 0, "b": int(h[1]) if h else 0, "r": dict(spec_rows(k))}


opt = "".join(f'<option value="{k}">{e(P[k]["name"])}</option>' for k in sorted(KEYS, key=lambda k: P[k]["name"]))
ORDER = ["الوزن", "القياس", "اليد", "الشكل", "Boutons", "Capteur", "DPI", "Polling rate", "Connexion", "Batterie", "RGB"]
page("comparer.html", "قارن بين جوج souris gaming: الثمن، الوزن و القياس | Setup Motafar", "ختار جوج souris gaming وشوف الفرق بيناتهم: الثمن ف المغرب، الوزن، القياس، le capteur و la batterie.",
     f"""<div class="ph"><h1>{bi(U['cmp_h1'])}</h1><p>{bi(U['cmp_p'])}</p></div>
<section class="box vs"><div class="vp"><select id="ca" dir="ltr" aria-label="{e(U['cmp_1'])}">{opt}</select><select id="cb" dir="ltr" aria-label="{e(U['cmp_2'])}">{opt}</select></div>
<div id="vs" aria-live="polite"></div></section>
<script type="application/json" id="cdata">{js({"m": {k: cmp_data(k) for k in KEYS}, "o": [[a, bi(a)] for a in ORDER], "d": [x for x in ("g305", "g309") if x in KEYS] + KEYS[:2], "t": {x: bi(U[x]).replace("} DH", "} DH") for x in ("c_price", "c_shops", "cta", "c_cheap", "c_light", "c_both", "c_same", "c_none", "verdict_h", "c_page")}})}</script>""")

# ---------- fake or original ----------
pc = {k: [price(k), best(k)["shop"]] for k in KEYS}
mice = "".join(f'<option value="{k}">{e(P[k]["name"])}</option>' for k in sorted(KEYS, key=lambda k: P[k]["name"]))
page("fake.html", "كيفاش تعرف souris gaming أصلية ولا مزورة ف المغرب | Setup Motafar",
     "شنو تشوف قبل ما تشري souris gaming من Marketplace ولا Instagram، وواش الثمن اللي عطاوك مزيان.",
     f"""<div class="ph"><h1>{bi(G['fake_h1'])}</h1><p>{bi(G['fake_p'])}</p></div>
<section class="tool box"><h2>{bi(G['pc_h'])}</h2><div class="flds"><p class="fld"><label for="pm">{bi(G['pc_m'])}</label><select id="pm" dir="ltr">{mice}</select></p>
<p class="fld"><label for="pp">{bi(G['pc_p'])}</label><input id="pp" type="number" inputmode="numeric" min="1" dir="ltr"></p></div><p class="res" id="pr" aria-live="polite" hidden></p></section>
<section class="read">{"".join(f'<div class="box"><h2>{bi(a)}</h2><p>{bi(b)}</p></div>' for a, b in G['fk'])}</section>
<script type="application/json" id="pdata">{js({"m": pc, "low": bi(G["pc_low"]), "ok": bi(G["pc_ok"]), "high": bi(G["pc_high"])})}</script>""")

# ---------- what the pros use (prosettings.net, read on 19 Dec 2026) ----------
PRO = [("Valorant", 709, "https://prosettings.net/guides/valorant-mouse",
        [("Razer Viper V4 Pro", 18.76, None, "v3prose"), ("Razer Viper V3 Pro", 11.71, None, "v3prose"),
         ("Logitech G Pro X Superlight 2", 8.18, "sl2", None), ("Logitech G Pro X2 Superstrike", 6.77, "x2ss", None),
         ("Logitech G Pro X Superlight", 6.06, "sl1", None)]),
       ("CS2", 961, "https://prosettings.net/guides/cs2-mouse/",
        [("Logitech G Pro X Superlight 2", 17.79, "sl2", None), ("Razer DeathAdder V4 Pro", 10.82, "dav4p", None),
         ("Logitech G Pro X2 Superstrike", 8.95, "x2ss", None), ("Razer Viper V4 Pro", 8.01, None, "v3prose"),
         ("Razer Viper V3 Pro", 6.97, None, "v3prose")])]


def pro_row(n, pct, k, near):
    j = k if k in KEYS else near if near in KEYS else None
    use = t(G["pros_use"], p=f"{pct:.1f}%".replace(".", ","))
    if k in KEYS:
        return f'<li><a href="souris/{k}.html">{pic(k)}<span><b dir="ltr">{e(nm(n))}</b><small>{use}</small></span><strong dir="ltr">{num(price(k))} DH</strong></a></li>'
    alt = f'<small>{t(G["pros_no"], n=nm(P[j]["name"]) + f" ب {num(price(j))} DH")}</small>' if j else ""
    return (f'<li class="no"><a href="souris/{j}.html">' if j else '<li class="no"><div>') + f'<span><b dir="ltr">{e(nm(n))}</b><small>{use}</small>{alt}</span>' + ("</a></li>" if j else "</div></li>")


pros = "".join(f'<div class="box"><h2><bdi>{g}</bdi></h2><p class="ck"><a href="{src}" {EXT}>{t(G["pros_src"], n=n)}</a></p><ol class="rows">{"".join(pro_row(*r) for r in L)}</ol></div>' for g, n, src, L in PRO)
page("pros.html", "شنو كيستعملو les pros ف Valorant و CS2: la souris و les settings | Setup Motafar",
     "les souris اللي كثر عند les pros ف Valorant و CS2، شحال كيسواو ف المغرب، و les settings ديالهم.",
     f"""<div class="ph"><h1>{bi(G['pros_h1'])}</h1><p>{bi(G['pros_p'])}</p></div>
<section class="pros">{pros}</section>
<div class="two e"><section class="tool box"><h2>{bi(G['edpi_h'])}</h2><div class="flds"><p class="fld"><label for="eg">{bi(G['edpi_g'])}</label><select id="eg" dir="ltr"><option value="v">Valorant</option><option value="c">CS2</option></select></p>
<p class="fld"><label for="ed"><bdi>DPI</bdi></label><input id="ed" type="number" inputmode="numeric" value="800" min="100" dir="ltr"></p><p class="fld"><label for="es"><bdi>la sensibilité</bdi></label><input id="es" type="text" inputmode="decimal" value="0,35" dir="ltr"></p></div><p class="res" id="er" aria-live="polite"></p></section>
<section class="box txt"><h2>{bi(G['set_h'])}</h2><p>{bi(G['set_v'])}</p><p>{bi(G['set_c'])}</p><p class="ck">{bi(G['pros_note'])}</p></section></div>
<script type="application/json" id="edata">{js({"lo": bi(G["edpi_lo"]), "hi": bi(G["edpi_hi"]), "ok": bi(G["edpi_ok"])})}</script>""")

# ---------- small pages ----------
page("confidentialite.html", "Confidentialité | Setup Motafar", "", f"""<div class="ph"><h1><bdi>{G['priv_h1']}</bdi></h1></div>
<section class="box txt">{"".join(f"<p>{bi(x)}</p>" for x in G['priv'])}</section>""", noindex=True)
page("404.html", "Setup Motafar", "", f"""<div class="ph"><h1>{bi(G['nf_h1'])}</h1><p><a class="go" href="/"><span>{bi(G['nf_a'])}</span></a></p></div>
<ul class="grid g4">{"".join(card(PICK[b], root="/") for b in sorted(PICK)[1:5])}</ul>""", root="/", noindex=True)
page("stats.html", "les stats ديالي | Setup Motafar", "", f"""<div class="ph"><h1>{bi("les stats ديالي")}</h1><p>{bi("هاد الصفحة كتبان غير ليك نتا.")}</p></div>
<section class="box lock"><form id="sf"><p>{bi("دخل la clé ديالك مرة وحدة. من بعد، الصفحة غادي تحل بوحدها ف هاد l'appareil.")}</p>
<input type="text" name="username" value="Setup Motafar" autocomplete="username" hidden><p class="fld"><label for="sk">{bi("la clé")}</label><input id="sk" name="password" type="password" dir="ltr" autocomplete="current-password" required></p><button class="go"><span>دخل</span></button></form><p id="se" role="alert"></p></section>
<div id="so" hidden></div>
<script type="application/json" id="names">{js({k: nm(p["name"]) for k, p in P.items()})}</script>""", noindex=True)

for f in ("site.css", "site.js", "fonts/Inter-Bold.woff", "fonts/Inter-Medium.woff", "fonts/Inter-Regular.woff", "fonts/Inter-SemiBold.woff", "fonts/InterDisplay-BlackItalic.woff"):
    (ROOT / "assets" / f).unlink(missing_ok=True)     # files of the previous design

# old pages of the other categories: they send visitors to the mice
STUB = '<!DOCTYPE html><html lang="ary" dir="rtl"><meta charset="utf-8"><title>Setup Motafar</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={u}"><link rel="canonical" href="' + SITE + '"><p><a href="{u}">' + bi(G["nf_a"]) + "</a></p></html>\n"
for f in ("claviers", "casques", "tapis", "ecrans", "setup"):
    (ROOT / f"{f}.html").write_text(STUB.format(u="./"), encoding="utf-8")
    for x in (ROOT / f).glob("*.html") if (ROOT / f).is_dir() else ():
        x.write_text(STUB.format(u="../"), encoding="utf-8")

urls = ["", "comparer.html", "boutiques.html", "fake.html", "pros.html"] + [f"souris/{k}.html" for k in KEYS]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{d['checked']}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(ROOT / "manifest.webmanifest").write_text(json.dumps({
    "name": "Setup Motafar", "short_name": "Setup Motafar", "lang": "ary", "dir": "rtl", "description": "أرخص أثمنة les souris gaming ف المغرب",
    "start_url": "./?r=app", "scope": "./", "display": "standalone", "background_color": "#ffd90a", "theme_color": "#161512",
    "icons": [{"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": "assets/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
    ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "sw.js").write_text("""// pages: network first, saved copy when offline. assets: saved copy first, refreshed in the background.
var C='sm-""" + VER + """';
self.addEventListener('install',function(e){self.skipWaiting();e.waitUntil(caches.open(C).then(function(c){return c.addAll(['./','assets/style.css?v=""" + VER + """','assets/app.js?v=""" + VER + """'])}))});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!==C}).map(function(k){return caches.delete(k)}))}).then(function(){return self.clients.claim()}))});
self.addEventListener('fetch',function(e){var r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){e.respondWith(fetch(r).then(function(res){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)});return res}).catch(function(){return caches.match(r).then(function(m){return m||caches.match('./')})}));return}
 e.respondWith(caches.match(r).then(function(m){var net=fetch(r).then(function(res){if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)})}return res}).catch(function(){return m});return m||net}))});
""", encoding="utf-8")
print(f"built {len(KEYS)} mice, {len(cnt)} shops, picks " + ", ".join(f"{b}:{PICK[b]}" for b in sorted(PICK)))
