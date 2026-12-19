"""Builds the Setup Motafar site from data/site.json.

Run:  python3 build.py
Pages: index.html (souris list), souris/<key>.html (one page per mouse with its price table),
       confidentialite.html, 404.html, stats.html, setup.html, sitemap.xml,
       assets/site.css and assets/site.js.
Layout: a price-comparison site. Search header, budget tiles, filter sidebar, product tiles,
        and an offers table on each mouse page.
"""
import hashlib
import html
import json
import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).parent
SITE_URL = "https://forzeoussama1.github.io/"
d = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
P = d["products"]
e = html.escape
IG = d["instagram"]
C = d["creator"]
IG_URL = f"https://www.instagram.com/{IG}/"
DISCORD = d["creator"].get("discord") or "https://discord.gg/a42KZGbjvw"
API = d.get("api", "").rstrip("/")
TRUSTED = set(d["trusted_shops"])
# Shop facts read from each shop's own site on 19 Dec 2026 (None = the site doesn't say)
SHOP_INFO = {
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
    "PCPortable": dict(c=["Casablanca"], cod=1, card=1, vir=1, dl="24–48 h f les grandes villes"),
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
CITY_NOTE = {"Rabat": "Rabat, Salé w Témara"}
REGION = {"Salé": "Rabat", "Témara": "Rabat"}


def shop_tags(name):
    i = SHOP_INFO.get(name)
    if not i:
        return ""
    t = []
    if i.get("cod"):
        t.append("Khlles mli tweslek")
    if i.get("free") == 0:
        t.append("Livraison batel")
    elif i.get("free"):
        t.append(f"Livraison batel men {num(i['free'])} DH")
    if i.get("c"):
        t.append("Magasin: " + ", ".join(i["c"]))
    return '<span class="otags">' + "".join(f"<i>{e(x)}</i>" for x in t) + "</span>" if t else ""
SETUP_LIVE = bool(d.get("setup_live"))
EXT = 'target="_blank" rel="noopener"'
# The daily price check marks offers it finds out of stock ("oos"). They are hidden here,
# a mouse with no offer left drops out of the list, and a budget whose pick sold out falls back
# to its backup pick.
for _p in P.values():
    if "offers" in _p:
        _n = len(_p["offers"])
        _p["offers"] = sorted((o for o in _p["offers"] if not o.get("oos")),
                              key=lambda o: (o["price"], o.get("domain") not in TRUSTED))
        _p["stores_in_stock"] = max(len(_p["offers"]), _p.get("stores_in_stock", 0) - (_n - len(_p["offers"])))
d["catalog"] = [k for k in d.get("catalog", []) if P[k].get("offers")]
for _t in d["tiers"]:
    if not P[_t["product"]].get("offers") and _t.get("backup") and P.get(_t["backup"], {}).get("offers"):
        _t["product"] = _t["backup"]
tiers = d["tiers"]
N = len(tiers)
TIER_OF = {t["product"]: t for t in tiers}


def dh(n):
    return f"{n:,}".replace(",", " ") + " DH"


def num(n):
    return f"{int(n):,}".replace(",", " ")


def best(k):
    return P[k]["offers"][0]["price"]


def img_src(k):
    p = P[k]
    if p.get("img_local"):
        return p["img_local"]
    for x in ("webp", "png", "jpg"):
        if (ROOT / "assets" / "img" / f"{k}.{x}").exists():
            return f"assets/img/{k}.{x}"
    return p.get("img") or "assets/noimg.svg"


def img(k, root="", eager=False, size=400):
    src = img_src(k)
    if size <= 320 and src.endswith(f"/{k}.webp") and (ROOT / "assets" / "img" / f"{k}-s.webp").exists():
        src = f"assets/img/{k}-s.webp"            # card-size copy, half the weight on phones
    local = src.startswith("assets/")
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    rp = "" if local else ' referrerpolicy="no-referrer"'
    return (f'<img src="{e(root + src if local else src)}" alt="{e(P[k]["name"])}" width="{size}" height="{size}" '
            f'{load} decoding="async"{rp}>')


def out_url(o):
    return o["url"] + ("&" if "?" in o["url"] else "?") + "utm_source=setupmotafar&utm_medium=referral"


def budget_label(t):
    return f"9el mn {num(t['id'])} DH"


def stars(v):
    return f'<span class="note">Niveau {str(v).replace(".", ",")}/5</span><span class="stars" style="--v:{v}" aria-hidden="true">★★★★★</span>'


def tags(p):
    return ["wl" if p.get("wireless") else "wired"] + [u.lower().replace("é", "e") for u in p.get("uses", [])]


def spec_lines(p):
    out = ["Bla khit" if p.get("wireless") else "B lkhit"]
    if p.get("weight"):
        out.append(p["weight"])
    if p.get("dpi"):
        out.append(f"{num(p['dpi'])} DPI")
    return out


I = {
    "search": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
    "yt": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="5.5" width="20" height="13" rx="4"/><path d="M10 15l5-3-5-3z" fill="currentColor" stroke="none"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 21l1.6-4.7A8.5 8.5 0 1 1 8 19.6z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1.3-1.3-2-1-1 .8a4 4 0 0 1-2.3-2.3l.8-1-1-2z" fill="currentColor" stroke="none"/></svg>',
    "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    "shop": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9l1.5-5h13L20 9M4 9v11h16V9M4 9h16M9 20v-6h6v6"/></svg>',
    "box": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8l9-5 9 5v8l-9 5-9-5zM3 8l9 5 9-5M12 13v8"/></svg>',
    "ban": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M6 18L18 6"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "wire": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 2v6M15 2v6M7 8h10v3a5 5 0 0 1-10 0zM12 16v6"/></svg>',
    "wl": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 13 0M9 16a5 5 0 0 1 6 0"/><circle cx="12" cy="19.5" r="1.2"/></svg>',
    "weight": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 8h12l2 12H4z"/><circle cx="12" cy="5" r="2.5"/></svg>',
    "dpi": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path d="M12 1v4M12 19v4M1 12h4M19 12h4"/></svg>',
    "bat": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="7" width="17" height="10" rx="2"/><path d="M22 10v4M6 10v4M10 10v4"/></svg>',
    "tag": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.3"/></svg>',
    "sun": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    "mouse": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="3" width="12" height="18" rx="6"/><path d="M12 7v4"/></svg>',
    "setup": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="5" width="13" height="10" rx="1.5"/><path d="M6 19h5M8.5 15v4"/><rect x="18" y="4" width="4" height="16" rx="1"/></svg>',
    "clavier": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/></svg>',
    "casque": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="2.5" y="14" width="4" height="6" rx="1.5"/><rect x="17.5" y="14" width="4" height="6" rx="1.5"/></svg>',
    "ecran": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></svg>',
    "tapis": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="6" width="20" height="13" rx="2.5"/><rect x="14" y="9" width="4.5" height="7" rx="2.2"/></svg>',
    "cmp": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 20V4M16 4v16M4 8l4-4 4 4M12 16l4 4 4-4"/></svg>',
    "quiz": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.6 2.3c-.7.4-1.1 1-1.1 1.7M12 17h.01"/></svg>',
    "chev": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>',
    "truck": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 6h11v10H2zM13 9h4l4 4v3h-8z"/><circle cx="6.5" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/></svg>',
    "moon": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>',
    "filter": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18l-7 8v6l-4-2v-4z"/></svg>',
}

CSS = r"""
.dsc{display:flex;align-items:center;gap:14px;margin-top:18px;padding:14px 16px;border:2px solid var(--line);border-radius:12px;background:var(--card)}
.dsc>svg{width:30px;height:30px;flex:none;color:#5865F2}.dsc p{flex:1;margin:0;font-size:14.5px;color:var(--muted)}.dsc b{display:block;color:var(--ink);font-weight:600}
.dsc .btn{flex:none}@media (max-width:560px){.dsc{flex-wrap:wrap}.dsc .btn{width:100%;justify-content:center}}

.instbar{position:fixed;left:12px;right:12px;bottom:12px;z-index:60;display:flex;align-items:center;gap:12px;background:#151515;color:#fff;border:2px solid var(--y);border-radius:12px;padding:10px 12px;box-shadow:0 8px 24px rgba(0,0,0,.25);max-width:560px;margin:0 auto;font-size:14px;line-height:1.35}
.instbar img{border-radius:9px;flex:none}.instbar span{flex:1}.instbar b{display:block;font-weight:600}.instbar i{font-style:normal;color:var(--y);font-weight:600}
.instbar .go{background:var(--y);color:#151515;border-color:var(--y);flex:none}.instbar .x{background:none;border:0;color:#bbb;font-size:18px;cursor:pointer;padding:4px;flex:none}

.c-setup .bbud{margin-top:14px}.stog{display:inline-flex;margin:18px auto 0;border:2px solid #151515;border-radius:999px;background:#fff;padding:3px;gap:2px}
.stog button{border:0;background:none;border-radius:999px;padding:8px 18px;font:600 15px Inter,sans-serif;color:#151515;cursor:pointer}.stog button.on{background:#151515;color:var(--y)}
.sres{margin-top:14px}.setup{background:#fff;color:#2d2d2d;border:2px solid #151515;border-radius:10px;box-shadow:0 6px 0 #151515;padding:16px;text-align:left}
.sgrid{display:grid;gap:8px}.sitem{display:grid;grid-template-columns:72px 1fr;gap:12px;align-items:center;text-decoration:none;color:inherit;padding:6px;border-radius:8px}.sitem:hover{background:#f6f6f6}
.sitem img{width:72px;height:72px;object-fit:contain;mix-blend-mode:multiply}.sitem small{display:block;color:#6b6b6b;font-size:12px}.sitem b{display:block;font-weight:600;font-size:15px;line-height:1.25}
.sitem .rt{margin:3px 0}.sitem .sp{font-weight:600;color:var(--price,#e8590c);font-size:15px}.sitem .sp em{font-style:normal;color:#6b6b6b;font-weight:400;font-size:13px}
.stot{margin:12px 6px 0;padding-top:12px;border-top:1px solid #e6e6e6;font-size:15px}.stot b{font:900 22px/1 "Brand",sans-serif;color:#151515}.stot span{display:block;color:#6b6b6b;font-size:12.5px;margin-top:4px}
.snone{background:#fff;border:2px solid #151515;border-radius:10px;padding:16px;color:#2d2d2d}

.card .cup{position:absolute;top:12px;left:12px;z-index:2;font-size:12px;font-weight:600;background:var(--y);color:#151515;border-radius:3px;padding:2px 8px}
.card.up{border-style:dashed}
.cats .ci.soon .lk{width:12px;height:12px;fill:none;stroke:currentColor;stroke-width:2;vertical-align:-1px;margin-right:4px}
.cats a.on{color:var(--ink);font-weight:600;box-shadow:inset 0 -3px 0 var(--ink);align-self:stretch}
.xcats{margin:44px 0 8px}.xgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}
.xcat{display:grid;grid-template-columns:auto 1fr;grid-template-rows:auto auto;column-gap:14px;align-items:center;padding:16px 18px;border:2px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink);text-decoration:none;transition:border-color .15s}
.xcat:hover{border-color:var(--ink)}.xcat>span{grid-row:span 2;width:46px;height:46px;border-radius:10px;background:var(--y);color:#151515;display:grid;place-items:center}.xcat>span svg{font-size:26px;stroke-width:1.7}
.xcat b{font-weight:600}.xcat small{color:var(--muted);font-size:13px}

@font-face{font-family:"Inter";src:url(fonts/Inter-Regular.woff) format("woff");font-weight:400;font-display:swap}
@font-face{font-family:"Inter";src:url(fonts/Inter-Medium.woff) format("woff");font-weight:500;font-display:swap}
@font-face{font-family:"Inter";src:url(fonts/Inter-SemiBold.woff) format("woff");font-weight:600;font-display:swap}
@font-face{font-family:"Inter";src:url(fonts/Inter-Bold.woff) format("woff");font-weight:700;font-display:swap}
@font-face{font-family:"Brand";src:url(fonts/InterDisplay-Black.woff) format("woff");font-weight:900;font-display:swap}
:root{--bg:#fff;--card:#fff;--soft:#f4f5f7;--ink:#1a1a1a;--muted:#8c8c8c;--line:#e3e3e3;--line2:#c9c9c9;--navy:#151515;--navy2:#2b2b2b;--blue:#151515;--bluesoft:#fff6c2;--price:#f26b00;--or:#f26b00;--y:#ffd400;--yd:#f0c800;--ok:#1c8a3c;--w:1720px;--r:6px;color-scheme:light}
:root[data-theme=dark]{--bg:#121417;--card:#1a1d21;--soft:#22262b;--ink:#e6e6e6;--muted:#9a9a9a;--line:#2e3238;--line2:#454a52;--navy:#0b0c0e;--navy2:#26282c;--blue:#ededed;--bluesoft:#2a2716;--price:#ff8a2b;--or:#ff8a2b;--ok:#4cc47c;color-scheme:dark}
*{box-sizing:border-box}
[hidden]{display:none!important}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 "Inter",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;-webkit-font-smoothing:antialiased}
h1,h2,h3,h4{margin:0;line-height:1.25}
p{margin:0}
a{color:inherit}
img{display:block;max-width:100%;height:auto}
svg{width:1em;height:1em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:0 0 auto}
button,input,select{font:inherit;color:inherit}
.wrap{width:100%;max-width:var(--w);margin:0 auto;padding:0 clamp(14px,2.4vw,40px)}
.num,.price,.pr{font-variant-numeric:tabular-nums}
:focus-visible{outline:2px solid var(--blue);outline-offset:2px}

/* header */
.hdr{position:sticky;top:0;z-index:30;background:var(--navy);color:#fff}
.tabs{display:flex;justify-content:center;gap:28px;padding-top:8px}
.tabs a{font-size:12.5px;letter-spacing:.04em;color:#c9d6e5;text-decoration:none;padding:2px 0 5px;border-bottom:3px solid transparent}
.tabs a:hover{color:#fff}
.tabs a.on{color:#fff;border-color:var(--y)}
.hdr .wrap{display:flex;align-items:center;gap:28px;min-height:64px;padding-bottom:6px}
.logo{font-family:"Brand",sans-serif;font-weight:900;font-size:16px;letter-spacing:.03em;background:var(--y);color:#151515;padding:8px 12px;border-radius:4px;text-decoration:none;white-space:nowrap}
.search{flex:1;min-width:0;max-width:760px;display:flex;align-items:center;height:46px;background:#fff;border-radius:4px;padding:0 6px 0 16px}
.search input{flex:1;min-width:0;border:0;background:transparent;font-size:16px;color:#2d2d2d;outline:none}
.search input::placeholder{color:#6b6b6b}
.search button{border:0;background:none;color:#555;width:38px;height:38px;display:grid;place-items:center;font-size:20px;cursor:pointer;border-radius:4px}
.search button:hover{background:#f0f0f0}
.search:focus-within{box-shadow:0 0 0 3px var(--y)}
.hnav{margin-left:auto;display:flex;gap:6px}
.hnav a{display:flex;flex-direction:column;align-items:center;gap:4px;padding:6px 12px;border-radius:4px;color:#fff;text-decoration:none;font-size:12.5px;white-space:nowrap}
.hnav a svg{font-size:22px;stroke-width:1.7}
.hnav a:hover,.hbt:hover{background:rgba(255,255,255,.12)}
.hbt{display:flex;flex-direction:column;align-items:center;gap:4px;padding:6px 12px;border:0;border-radius:4px;background:none;color:#fff;font-size:12.5px;cursor:pointer;white-space:nowrap}
.hbt svg{font-size:22px;stroke-width:1.7}
.cats{background:var(--card);border-bottom:1px solid var(--line)}
.cats .wrap{display:flex;align-items:center;gap:26px;overflow-x:auto;scrollbar-width:none;min-height:48px}
.cats a,.cats span{display:flex;align-items:center;gap:6px;font-size:14px;color:var(--muted);text-decoration:none;white-space:nowrap}
.cats a:hover{color:var(--ink)}
.cats a[aria-current]{color:var(--ink);font-weight:600;box-shadow:inset 0 -3px 0 var(--ink);align-self:stretch}
.cats .ci{flex-direction:column;justify-content:center;gap:3px;align-self:stretch;padding:6px 2px}.cats .ci>span{display:flex;align-items:center;gap:6px;font-size:14px}.cats .ci.soon{opacity:.8}
.cats .ci b{background:var(--y);color:#151515;font-size:11px;font-weight:600;padding:1px 8px;border-radius:2px;line-height:1.4}
.cats small{font-size:11px;background:var(--soft);color:var(--muted);border-radius:3px;padding:1px 6px}
@media (max-width:760px){.hdr .wrap{flex-wrap:wrap;gap:10px;padding-block:10px}.search{order:3;flex-basis:100%;max-width:none}.hnav a,.hbt{font-size:0;padding:6px}.hnav a svg,.hbt svg{font-size:22px}}

/* buttons */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:42px;padding:0 20px;border-radius:4px;border:1px solid transparent;background:var(--y);color:#151515;font-weight:600;font-size:15px;text-decoration:none;cursor:pointer;white-space:nowrap}
.btn:hover{background:var(--yd)}
.btn.ghost{background:var(--card);color:var(--ink);border-color:var(--line2)}
.btn.ghost:hover{background:var(--soft);border-color:var(--ink)}
.btn.navy{background:var(--navy);color:#fff}
.btn.navy:hover{background:var(--navy2)}
.btn.sm{min-height:34px;padding:0 14px;font-size:14px}
.btn svg{font-size:18px}
.lnk{color:var(--ink);text-decoration:underline;text-decoration-color:var(--line2);text-underline-offset:3px}
.lnk:hover{text-decoration-color:currentColor}

/* rating pill (like the "Note" pill) */
.rt{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.note{display:inline-block;border:1px solid var(--line2);color:var(--ink);border-radius:999px;padding:0 9px;font-size:12px;line-height:20px;white-space:nowrap;font-variant-numeric:tabular-nums}
.stars{font-size:11px;letter-spacing:1px;background:linear-gradient(90deg,var(--ink) calc(var(--v)/5*100%),var(--line2) 0);-webkit-background-clip:text;background-clip:text;color:transparent}

/* banner = budget picker */
.banner{position:relative;overflow:hidden;isolation:isolate;margin-top:24px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 180' fill='none' stroke='%23151515' stroke-width='5' stroke-opacity='.13' stroke-linecap='round'%3E%3Crect x='6' y='6' width='108' height='168' rx='54'/%3E%3Cpath d='M60 6v58M6 64h108'/%3E%3Crect x='52' y='22' width='16' height='28' rx='8'/%3E%3C/svg%3E") no-repeat -50px calc(100% + 70px)/230px auto,url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 180' fill='none' stroke='%23151515' stroke-width='5' stroke-opacity='.13' stroke-linecap='round'%3E%3Crect x='6' y='6' width='108' height='168' rx='54'/%3E%3Cpath d='M60 6v58M6 64h108'/%3E%3Crect x='52' y='22' width='16' height='28' rx='8'/%3E%3C/svg%3E") no-repeat calc(50% + 10px) -80px/150px auto,url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 180' fill='none' stroke='%23151515' stroke-width='5' stroke-opacity='.13' stroke-linecap='round'%3E%3Crect x='6' y='6' width='108' height='168' rx='54'/%3E%3Cpath d='M60 6v58M6 64h108'/%3E%3Crect x='52' y='22' width='16' height='28' rx='8'/%3E%3C/svg%3E") no-repeat calc(100% + 40px) calc(100% + 110px)/200px auto,radial-gradient(ellipse at 74% 50%,#fff07a 0,#ffd400 45%,#ffc400 100%);color:#151515;border-radius:var(--r);padding:clamp(28px,3.2vw,52px) clamp(16px,3vw,56px);text-align:center;display:grid;gap:28px 56px;align-items:center;box-shadow:inset 0 0 0 3px #151515}.banner::before{content:"";position:absolute;inset:0;z-index:-1;background:repeating-linear-gradient(120deg,#151515 0 7px,transparent 7px 30px);-webkit-mask:linear-gradient(120deg,#000 0,transparent 14%),linear-gradient(300deg,#000 0,transparent 12%);mask:linear-gradient(120deg,#000 0,transparent 14%),linear-gradient(300deg,#000 0,transparent 12%);opacity:.85}.banner::after{content:"";position:absolute;inset:0;z-index:-1;background:radial-gradient(#151515 2.2px,transparent 2.6px) 0 0/14px 14px;-webkit-mask:radial-gradient(circle at 75% 50%,#000 0,#000 18%,transparent 46%);mask:radial-gradient(circle at 75% 50%,#000 0,#000 18%,transparent 46%);opacity:.3}@media (max-width:1099px){.banner::after{-webkit-mask:radial-gradient(circle at 50% 78%,#000 0,transparent 55%);mask:radial-gradient(circle at 50% 78%,#000 0,transparent 55%)}}.bstk{position:absolute;top:18px;left:20px;width:80px;height:80px;border-radius:50%;background:#151515;color:var(--y);display:grid;place-content:center;font:800 12px/1.05 Inter,sans-serif;text-transform:none;transform:rotate(-14deg);box-shadow:0 0 0 4px var(--y),0 0 0 7px #151515}.bstk b{font:900 22px/1 "Brand",sans-serif;color:#fff;display:block;margin:2px 0}.banner .lead{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:8px;font-weight:600;font-size:clamp(13px,.95vw,16px);margin:18px auto 0;max-width:none}.banner .lead span{font-size:14px;background:#fff;border:2px solid #151515;border-radius:999px;padding:6px 12px;white-space:nowrap;box-shadow:0 3px 0 #151515}.banner .lead i{font-style:normal;font-weight:900;font-size:16px}.bstats{list-style:none;padding:0;margin:22px auto 0;display:grid;grid-template-columns:minmax(0,1fr);gap:10px;max-width:240px}.bstats li{background:#151515;color:#fff;border-radius:10px;padding:10px 8px;font-size:12.5px;line-height:1.25;display:grid;gap:3px}.bstats b{color:var(--y);font:900 clamp(17px,1.4vw,22px)/1 "Brand",sans-serif;letter-spacing:.01em}
@media (min-width:1100px){.banner{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.bbud{display:grid;grid-template-columns:repeat(5,minmax(0,1fr))}.hb{justify-content:center;padding:0 8px}.br .bq{margin-top:0}}
.banner h1{color:#fff;-webkit-text-stroke:7px #151515;paint-order:stroke fill;text-shadow:0 5px 0 #151515;letter-spacing:.01em!important;font-family:"Brand",sans-serif;font-weight:900;font-size:clamp(28px,3.4vw,50px);line-height:1.05;letter-spacing:-.01em;max-width:22ch;margin:0 auto}
.banner .lead{font-size:clamp(15px,1.15vw,18px);margin:12px auto 0;max-width:60ch}
.bq{font:900 clamp(19px,1.7vw,26px)/1.15 "Brand",sans-serif;letter-spacing:.01em;margin-top:24px}
.bq span{display:inline-grid;place-items:center;width:32px;height:32px;border-radius:50%;background:#151515;color:var(--y);font-size:17px;margin-right:10px;vertical-align:2px}
.bbud{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:12px auto 0;max-width:980px}
.hb{min-height:44px;padding:0 18px;border:2px solid #151515;border-radius:999px;background:#fff;color:#151515;font-weight:600;font-size:15.5px;cursor:pointer;font-variant-numeric:tabular-nums;text-decoration:none;display:inline-flex;align-items:center}
.hb:hover{background:#fff6c2}
.hb.on{background:#151515;color:#fff}
.bres{max-width:820px;margin:14px auto 0}
.banner>div{min-width:0}
.pick{display:grid;grid-template-columns:minmax(120px,240px) 1fr;gap:24px;align-items:center;text-align:left;background:#fff;color:#2d2d2d;border-radius:10px;padding:20px 24px;border:2px solid #151515;box-shadow:0 6px 0 #151515}
.pick img{width:100%;aspect-ratio:1;object-fit:contain}
.pick>div{min-width:0}
.pick .pl{font-size:13.5px;color:#666}
.pick .pl b{color:#151515}
.pick h2{font-size:clamp(20px,1.8vw,26px);font-weight:600;margin-top:4px;color:#151515}
.pick .rt{margin-top:8px}
.pick .note,.setup .note{border-color:#c9c9c9;color:#151515}
.pick .stars,.setup .stars{background:linear-gradient(90deg,#2d2d2d calc(var(--v)/5*100%),#c9c9c9 0);-webkit-background-clip:text;background-clip:text}
.pick .why{margin-top:10px;font-size:15px}
.pick .pp{margin-top:12px;font-size:14.5px}
.pick .pp b{font-size:clamp(24px,2vw,30px);color:#f26b00;margin:0 4px}
.pick .btn{margin-top:14px}
@media (max-width:1599px){.bstk{display:none}}@media (min-width:1100px) and (max-width:1399px){.banner .lead i{display:none}.banner .lead{gap:6px}.banner .lead span{font-size:13px;padding:5px 10px}}@media (max-width:600px){.banner .lead{gap:6px;font-size:13px}.banner .lead i{display:none}.banner .lead span{padding:5px 11px}.bstats li{font-size:11px;padding:8px 4px}.banner h1{-webkit-text-stroke:5px #151515;text-shadow:0 3px 0 #151515;letter-spacing:.02em!important}.pick{grid-template-columns:100px 1fr;gap:14px;padding:14px}.pick .why{display:none}.pick .btn{width:100%;white-space:normal;text-align:center;padding:8px 12px}.hb{padding:0 13px;font-size:14.5px;min-height:40px}}

/* rows of cards */
.row{margin-top:40px}
.blist{margin-top:28px}
.blist .row-h{flex-wrap:wrap;align-items:center}
.blist h2{font-size:22px;font-weight:600}
.blb{background:var(--y);color:#151515;padding:0 8px;border-radius:6px}
.blc{font-size:15px;color:var(--muted);font-weight:500}
.bltools{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{border:1.5px solid var(--line2);background:var(--card);color:var(--ink);border-radius:999px;padding:8px 14px;font:600 13.5px Inter,sans-serif;cursor:pointer;min-height:36px}
.chip[aria-pressed="true"]{background:#151515;border-color:#151515;color:var(--y)}
.blsl{display:flex;align-items:center;gap:6px;font-size:13.5px;color:var(--muted)}
.blsort{font:600 13.5px Inter,sans-serif;padding:6px 8px;border:1.5px solid var(--line2);border-radius:8px;background:var(--card);color:var(--ink)}
.bgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:14px}
.card.bo,.card.fo{display:none}
.srch .blist .card.bo{display:flex}
.blnone{padding:24px;text-align:center;color:var(--muted)}
@media (max-width:600px){.bgrid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.blist h2{font-size:18px}}
.row-h{display:flex;justify-content:space-between;align-items:baseline;gap:16px;margin-bottom:12px}
.row-h h2{font-size:20px;font-weight:500}
.row-h a{font-size:14px}
.rail-w{position:relative}
.rail{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(200px,calc((100% - 6*14px)/7));gap:14px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;padding:2px}
.rail::-webkit-scrollbar{display:none}
@media (max-width:1400px){.rail{grid-auto-columns:minmax(190px,calc((100% - 4*14px)/5.3))}}
@media (max-width:700px){.rail{grid-auto-columns:46%}}
.arr{position:absolute;top:34%;z-index:2;width:40px;height:40px;border-radius:50%;border:1px solid var(--line);background:var(--card);box-shadow:0 2px 8px rgba(0,0,0,.15);display:grid;place-items:center;cursor:pointer;font-size:18px;color:var(--ink)}
.arr.prev{left:-14px}.arr.prev svg{transform:rotate(180deg)}
.arr.next{right:-14px}
@media (hover:none){.arr{display:none}}
.card{position:relative;scroll-snap-align:start;display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:12px 12px 16px;min-width:0}
.card:hover{box-shadow:0 2px 14px rgba(0,0,0,.12)}
.cimg{display:block;background:#fff;border-radius:4px}
.cimg img{width:100%;aspect-ratio:1;object-fit:contain}
.clab{font-size:12px;line-height:16px;color:var(--muted);margin-top:12px;min-height:32px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.clab b{color:var(--muted);font-weight:600;margin-right:6px}
.cname{font-weight:600;font-size:14.5px;line-height:1.35;text-decoration:none;margin-top:3px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:2.7em}
.cname::after{content:"";position:absolute;inset:0}
.card:hover .cname{text-decoration:underline}
.card .rt{margin-top:10px}
.cpr{margin-top:auto;padding-top:8px;font-size:13px}
.cpr b{font-size:20px;font-weight:600;color:var(--price);margin-left:4px}
.bpics b{color:var(--or)!important}
.cshops{display:none}
.card .cimg{margin-top:30px}
.cmpi{position:absolute;top:8px;right:8px;z-index:2;width:36px;height:36px;border-radius:50%;background:var(--card);box-shadow:0 1px 6px rgba(0,0,0,.18);display:grid;place-items:center;cursor:pointer;color:var(--ink);font-size:19px}
.cmpi input{position:absolute;opacity:0;width:100%;height:100%;margin:0;cursor:pointer}
.cmpi:has(input:checked){background:#151515;color:var(--y)}
.cmpi:has(input:focus-visible){outline:2px solid var(--blue);outline-offset:2px}
.nores{padding:24px;border:1px dashed var(--line2);border-radius:var(--r);text-align:center;color:var(--muted)}

/* budget tiles (category tiles) */
.tiles2{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px}
@media (max-width:1100px){.tiles2{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:640px){.tiles2{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.bt{min-height:64px;padding:10px 12px}.bt img{display:none}}
.bt{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:84px;background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:0 0 0 14px;text-decoration:none;overflow:hidden}
.bt:hover{box-shadow:0 2px 12px rgba(0,0,0,.12)}
.bt.on{border-color:var(--y);box-shadow:0 0 0 2px var(--y)}
.bt b{display:block;font-size:15px;font-weight:600}
.bt span{display:block;font-size:12.5px;color:var(--muted);margin-top:2px}
.bt img{width:84px;height:84px;object-fit:contain;background:var(--soft);padding:6px;flex:0 0 auto}

/* centered blocks: quiz, vote */
.mid{margin-top:48px;text-align:center}
.mid h2{font-size:19px;font-weight:500}
.mid .sub{color:var(--muted);margin-top:6px}
.quiz,.vote{max-width:900px;margin-inline:auto}
.qstep{margin-top:18px}
.qstep>p{font-weight:600;margin-bottom:10px}
.qopts,.opts{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:16px}
.qstep .qopts{margin-top:0}
.qopts button,.opts button{min-height:44px;padding:0 18px;border:2px solid var(--ink);border-radius:999px;background:var(--card);color:var(--ink);font-weight:600;font-size:15px;cursor:pointer;font-variant-numeric:tabular-nums;transition:background-color .15s cubic-bezier(.22,1,.36,1)}
.qopts button:hover,.opts button:hover{background:var(--y);color:#151515}
.qopts button:disabled,.opts button:disabled{opacity:.5;cursor:default}
.qout{margin-top:18px}
.qres{display:inline-grid;grid-template-columns:90px auto;gap:14px;align-items:center;text-align:left;border:1px solid var(--line);border-radius:var(--r);padding:12px 16px}
.qres img{width:90px;height:90px;object-fit:contain;background:#fff}
.qres small{display:block;color:var(--muted);font-size:12.5px}
.qres b{display:block;font-size:16px}
.qres .btn{margin-top:8px}
.qagain{margin-top:12px;border:0;background:none;color:var(--blue);cursor:pointer;font-size:14px}
.vres{margin:18px auto 0;max-width:560px;text-align:left}
.bars{display:grid;gap:10px}
.barrow .lab{display:flex;justify-content:space-between;font-size:14px;margin-bottom:4px}
.barrow.mine .lab span:first-child{font-weight:600}
.track{height:8px;background:var(--soft);border-radius:4px;overflow:hidden}
.fill{height:100%;width:0;background:var(--ink);transition:width .6s ease}
.barrow.mine .fill{background:var(--y)}
.vnote{font-size:13px;color:var(--muted);margin-top:10px}
.vfollow{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-top:14px;font-size:14px}

.news{margin-top:44px;text-align:center}
.news h2{font-size:18px;font-weight:500}
.news .btn{margin-top:12px}
/* soon (trend circles) */
.soon{display:flex;flex-wrap:wrap;justify-content:center;gap:clamp(20px,4vw,64px);list-style:none;margin:20px 0 0;padding:0}
.soon li{display:grid;justify-items:center;gap:8px;font-size:14px;color:var(--ink)}
.soon li span{width:84px;height:84px;border-radius:50%;background:var(--soft);display:grid;place-items:center;font-size:34px;color:var(--navy)}
:root[data-theme=dark] .soon li span{color:var(--blue)}
.soon li span svg{stroke-width:1.5}
.soon li em{font-style:normal;font-size:11px;background:var(--y);color:#151515;padding:0 7px;border-radius:2px}

/* about block */
.faq{margin-top:64px}.faq h2{text-align:center;font-size:clamp(22px,2vw,28px);font-weight:500}
.fql{max-width:900px;margin:24px auto 0;display:grid;gap:10px}
.faq details{border:1px solid var(--line);border-radius:12px;background:var(--card)}
.faq summary{cursor:pointer;list-style:none;padding:16px 48px 16px 20px;font-weight:600;font-size:15.5px;position:relative}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";position:absolute;right:20px;top:50%;transform:translateY(-50%);font-size:22px;font-weight:400;color:var(--muted)}
.faq details[open] summary::after{content:"–"}
.fqa{padding:0 20px 18px;font-size:14.5px;color:var(--muted)}
.fqa ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(340px,100%),1fr));gap:0 32px}
.fqa li{display:flex;gap:8px;align-items:baseline;padding:6px 0;border-bottom:1px solid var(--line)}
.fqa li a{color:var(--ink);font-weight:500;text-decoration:none;flex:1}.fqa li a:hover{text-decoration:underline}
.fqa li span{font-size:12.5px}.fqa li b{color:var(--ink);font-variant-numeric:tabular-nums;white-space:nowrap}
.about{margin-top:64px;padding-top:40px;border-top:1px solid var(--line)}
.about h2{text-align:center;font-size:clamp(22px,2vw,28px);font-weight:500}
.about ul{list-style:none;margin:28px auto 0;padding:0;max-width:900px;display:grid;gap:22px}
.about li{display:grid;grid-template-columns:64px 1fr;gap:20px;align-items:start}
.about li>span{font-size:52px;color:#a9c4e4;display:grid;place-items:center}
.about li>span svg{stroke-width:1.4}
.about li>span img{width:56px;height:56px;border-radius:50%;object-fit:cover}
.about b{display:block;font-size:14.5px}
.about li p{font-size:14px;margin-top:3px}
.about .aa{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}

/* compare bar + dialog */
.cmpbar{position:fixed;left:50%;bottom:16px;z-index:40;display:flex;align-items:center;gap:14px;padding:8px 8px 8px 18px;background:var(--navy);color:#fff;border-radius:6px;font-size:14.5px;transform:translate(-50%,150%);visibility:hidden;transition:transform .2s,visibility .2s;box-shadow:0 6px 20px rgba(0,0,0,.25)}
.cmpbar.on{transform:translate(-50%,0);visibility:visible}
.cmpbar .go:disabled{opacity:.5;cursor:default}
.cmpbar .x{border:0;background:none;color:#fff;cursor:pointer;font-size:16px;width:32px;height:32px}
dialog{width:min(860px,calc(100vw - 24px));max-height:calc(100vh - 32px);padding:0;border:0;border-radius:8px;background:var(--card);color:var(--ink)}
dialog::backdrop{background:rgba(0,0,0,.5)}
.dlg-h{display:flex;justify-content:space-between;align-items:center;padding:14px 20px;background:var(--navy);color:#fff;position:sticky;top:0;z-index:1}
.dlg-h h3{font-size:17px;font-weight:600}
.dlg-h .close{background:transparent;color:#fff;border-color:#fff}
.dlg-b{padding:20px}
.cvh{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.cvh>div{display:grid;justify-items:start;gap:3px;border:1px solid var(--line);border-radius:6px;padding:14px}
.cvh img{width:100%;max-width:140px;aspect-ratio:1;object-fit:contain;background:#fff}
.cvh b{font-size:15px;margin-top:6px}
.cvh .pr{font-weight:600;font-size:21px;color:var(--price)}
.cvh small{color:var(--muted);font-size:12.5px}
.cvh .btn{margin-top:8px;min-height:36px;font-size:14px}
.cvv{margin-top:16px;padding:12px 14px;background:#fff8d1;color:#2d2d2d;border-radius:6px;font-size:14.5px}
.cvt{font-size:15px;margin:20px 0 8px}
.hand{margin-top:56px}.hand h2{font-size:clamp(22px,2vw,28px);font-weight:500;text-align:center}
.hgrid{display:grid;grid-template-columns:1fr 1fr;gap:24px;max-width:980px;margin:20px auto 0;align-items:start}
.hin label{display:block;font-weight:600;font-size:14.5px}.hin label small{display:block;font-weight:400;color:var(--muted);font-size:12.5px}
.hrow{display:flex;align-items:center;gap:12px;margin-top:8px}.hrow input{flex:1;accent-color:#FFD400}.hrow output{font-weight:700;font-variant-numeric:tabular-nums;min-width:64px}
.hq{font-weight:600;font-size:14.5px;margin:16px 0 8px}.hres{margin-top:14px;font-size:14.5px}
.gcards1{display:grid;gap:10px}.gcards1 .gcard{grid-template-columns:72px 1fr}.gcards1 .gcard img{grid-row:1/3}.gcards1 .gcard .gp{grid-column:2}
.hnote{max-width:980px;margin:14px auto 0;font-size:12.5px;color:var(--muted);text-align:center}
@media (max-width:760px){.hgrid{grid-template-columns:1fr}}
.tblw{overflow-x:auto}.shops td,.shops th{vertical-align:top;font-size:14px}.shops td a{color:var(--ink);text-decoration:none}.shops .trusted{display:flex;align-items:center;gap:4px;font-size:12px;color:var(--muted);margin-top:2px}.shops .trusted svg{color:var(--ok);width:14px;height:14px;stroke-width:3}
.shops td:nth-child(4){min-width:200px}.shops td:nth-child(2){min-width:160px}.shops td.num{font-variant-numeric:tabular-nums;white-space:nowrap}.shops td.num small{display:block;color:var(--muted);font-size:12px}
.fk{display:grid;gap:12px;padding-left:22px}.fk li b{display:block}
.otags{display:flex;flex-wrap:wrap;gap:4px;margin-top:5px}.otags i{font-style:normal;font-size:11.5px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:1px 8px}
.cityf{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 12px;font-size:14px}.cityf label{font-weight:600}
.cityf select{font:inherit;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink)}.cityr{color:var(--muted);font-size:13.5px}
.offer.near{background:rgba(255,212,0,.16);box-shadow:inset 4px 0 0 #FFD400}
.pchk .pck{display:flex;align-items:center;gap:8px;max-width:320px}.pchk input{font:inherit;font-size:18px;flex:1;padding:12px 14px;border:2px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink)}
.pchk input:focus{outline:none;border-color:#FFD400}.pcout{margin-top:12px;font-size:15px;padding:0;border-radius:10px}
.pcout.ok,.pcout.bad,.pcout.hi{padding:12px 14px}.pcout.ok{background:rgba(31,157,85,.12)}.pcout.bad{background:rgba(220,60,40,.12)}.pcout.hi{background:#fff8d1;color:#2d2d2d}.pcout a{color:inherit;font-weight:600}
.gpro{text-align:center;margin-top:14px;font-size:14.5px}.gpro a{color:var(--ink);font-weight:600}
.pros-h{min-height:auto}.pro-gs{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:32px}
.pro-g{border:1px solid var(--line);border-radius:12px;padding:20px;background:var(--card)}.pro-g h3{font-size:22px;font-weight:600}.pr-s{font-size:13px;color:var(--muted);margin:2px 0 12px}
.pro-l{list-style:none;margin:0;padding:0;display:grid;gap:4px}
.pro-l li{display:grid;grid-template-columns:28px 1fr auto;gap:4px 12px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line)}
.pr-n{width:26px;height:26px;border-radius:50%;background:#FFD400;color:#111;display:grid;place-items:center;font-weight:700;font-size:13px;grid-row:1/3}
.pr-m b{display:block;font-size:15px}.pr-m small{font-size:12.5px;color:var(--muted)}
.pr-bar{display:block;height:6px;border-radius:3px;background:var(--line);margin-top:6px;overflow:hidden}.pr-bar i{display:block;height:100%;background:#FFD400}
.pr-p{font-weight:700;font-variant-numeric:tabular-nums}.pro-l .btn{grid-column:2/4;justify-self:start;margin-top:4px;max-width:100%;white-space:normal;text-align:left;height:auto}
.pro-set{margin-top:56px}.pro-set h2{text-align:center;font-size:clamp(22px,2vw,28px);font-weight:500}
.pro-cards{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:20px}.pro-cards .edpi{grid-column:2;grid-row:1/3;display:flex;flex-direction:column;justify-content:center}.pros-x h2{text-align:center;margin-bottom:16px}.pro-cards>div{border:1px solid var(--line);border-radius:12px;padding:18px;background:var(--card)}
.pro-cards h3{font-size:17px;margin-bottom:8px}.pro-cards ul{margin:0;padding-left:18px;font-size:14.5px;display:grid;gap:6px}
.edpi label{display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:14px;margin-top:8px}.edpi input,.edpi select{font:inherit;width:120px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)}
.eout{margin-top:12px;font-size:14px;background:#fff8d1;color:#2d2d2d;padding:10px 12px;border-radius:8px}
.pr-src{margin-top:16px;font-size:12.5px;color:var(--muted);text-align:center}.pr-src a{color:inherit}
@media (max-width:860px){.pro-gs,.pro-cards{grid-template-columns:1fr}.pro-cards .edpi{grid-column:auto;grid-row:auto}}
.games{margin-top:56px}.games h2{font-size:clamp(22px,2vw,28px);font-weight:500;text-align:center}
.gsel{display:grid;grid-template-columns:auto 1fr;gap:10px 16px;align-items:center;max-width:980px;margin:20px auto 0}.gsel>p{font-size:13.5px;color:var(--muted);font-weight:600}
.gchips{display:flex;flex-wrap:wrap;gap:8px}.gchips button{font:inherit;font-size:14px;padding:8px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.gchips button:hover{border-color:var(--ink)}.gchips button[aria-pressed="true"]{background:#FFD400;border-color:#FFD400;color:#111;font-weight:600}
.gout{max-width:980px;margin:22px auto 0}.gh{font-size:14.5px;margin-bottom:10px}
.gcards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.gcard{text-align:left;display:grid;grid-template-columns:auto 72px 1fr;grid-template-rows:auto auto;gap:4px 12px;align-items:center;padding:12px;border:1px solid var(--line);border-radius:12px;background:var(--card);color:var(--ink);text-decoration:none}
.gcard:hover{border-color:var(--ink)}.gcard .gn{grid-row:1/3;width:26px;height:26px;border-radius:50%;background:#FFD400;color:#111;display:grid;place-items:center;font-weight:700;font-size:13px}
.gcard img{grid-row:1/3;width:72px;height:72px;object-fit:contain;background:#fff;border-radius:8px}.gcard .gt b{display:block;font-size:14.5px}.gcard .gt small{font-size:12.5px;color:var(--muted)}
.gcard .gp{grid-column:3;font-weight:700;color:var(--price);font-variant-numeric:tabular-nums}
@media (max-width:760px){.gcards{grid-template-columns:1fr}.gsel{grid-template-columns:1fr}.gsel>p{text-align:left}.gg{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding-bottom:4px;max-width:100%}.gg button{flex:none}}
.szv{display:flex;flex-wrap:wrap;gap:12px 28px;align-items:flex-end;justify-content:center;padding:16px;border:1px solid var(--line);border-radius:6px}
.szv figure{margin:0;display:grid;justify-items:center;gap:6px}.szv svg{max-width:100%;height:auto;overflow:visible}
.szv figcaption{font-size:12.5px;color:var(--muted)}
.szv .sa path{fill:rgba(21,21,21,.06);stroke:var(--ink);stroke-width:1.6}
.szv .sb path{fill:rgba(255,212,0,.45);stroke:#b38f00;stroke-width:1.6;stroke-dasharray:5 3}
.szv .sg{stroke:var(--line);stroke-width:.4}
.szl{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin-top:10px;font-size:13.5px}.szl small{color:var(--muted);margin-right:14px}
.szl span{width:14px;height:14px;border-radius:3px;display:inline-block}.szl .ka{background:rgba(21,21,21,.08);border:1.6px solid var(--ink)}.szl .kb{background:rgba(255,212,0,.45);border:1.6px dashed #b38f00}
.szd{margin-top:6px;font-size:14px}
.cvp{display:grid;grid-template-columns:1fr 1fr;gap:14px;font-size:14px}
.cvp p{font-weight:600}
.cvp ul{margin:6px 0 0;padding-left:18px}
.tbl{width:100%;border-collapse:collapse;font-size:14px}
.tbl th,.tbl td{text-align:left;vertical-align:top;padding:10px 12px;border-top:1px solid var(--line)}
.tbl tr:first-child th,.tbl tr:first-child td{border-top:0}
.tbl th{font-weight:500;color:var(--muted);width:34%}
.tbl th small{display:block;font-size:12px;font-weight:400}
.tbl td.win{font-weight:600}
.okdot{color:var(--ok);margin-right:6px;font-weight:600}
.meter{display:none}
.lv{font-size:12px;color:var(--muted)}
@media (max-width:600px){.cvh,.cvp{grid-template-columns:1fr}}
.fbar{position:fixed;right:16px;bottom:16px;z-index:41;display:flex;align-items:center;gap:12px;max-width:calc(100vw - 32px);padding:10px 10px 10px 16px;background:var(--navy);color:#fff;border-radius:6px;font-size:14.5px;opacity:0;transform:translateY(10px);transition:.2s}
.fbar.on{opacity:1;transform:none}
.fbar .x{border:0;background:none;color:#fff;cursor:pointer;font-size:16px}

/* mouse page */
.crumbs{padding-top:18px;font-size:13px;color:var(--muted)}
.crumbs a{color:var(--blue);text-decoration:underline;text-decoration-color:var(--line2);text-underline-offset:3px}
.crumbs a:hover{text-decoration:underline}
.crumbs i{font-style:normal;margin:0 7px}
.ptop{display:grid;gap:28px;padding:18px 0 32px}
@media (min-width:900px){.ptop{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
@media (min-width:1240px){.ptop{grid-template-columns:minmax(0,.8fr) minmax(0,1.1fr) 360px;gap:36px}}
.gal{border:1px solid var(--line);border-radius:var(--r);background:#fff;padding:24px;align-self:start}
.gal img{width:100%;height:auto;aspect-ratio:1;object-fit:contain;max-width:420px;margin:0 auto}
.tagy{display:inline-block;background:var(--y);color:#151515;font-size:12.5px;font-weight:600;border-radius:3px;padding:2px 8px}
.pinfo h1{font-size:clamp(24px,2.2vw,32px);font-weight:600;margin-top:10px}
.pinfo .rt{margin-top:10px}
.pinfo .why{font-size:16px;margin-top:14px;max-width:56ch}
.specs{display:grid;grid-template-columns:1fr 1fr;margin:22px 0 0;border:1px solid var(--line);border-radius:var(--r);overflow:hidden}
.specs div{padding:11px 14px;border-top:1px solid var(--line)}
.specs div:nth-child(-n+2){border-top:0}
.specs div:nth-child(even){border-left:1px solid var(--line)}
.specs dt{font-size:12.5px;color:var(--muted)}
.specs dd{margin:2px 0 0;font-weight:600}
.pbox{border:1px solid var(--line);border-radius:var(--r);padding:20px;align-self:start;display:grid;gap:10px;background:var(--card)}
@media (min-width:1240px){.pbox{position:sticky;top:calc(var(--hh,76px) + 16px)}}
@media (min-width:900px) and (max-width:1239px){.pbox{grid-column:2}}
.pbox .lbl{font-size:13px;color:var(--muted)}
.pbox .big{font-size:38px;font-weight:600;line-height:1;color:var(--price)}
.pbox .at{font-size:14.5px}
.pbox .btn{width:100%;min-height:48px;font-size:16px}
.pbox .meta{border-top:1px solid var(--line);padding-top:12px;display:grid;gap:6px;font-size:13.5px;color:var(--muted)}
.pbox .meta .ok{color:var(--ok);font-weight:600}
.pbox .meta a{color:var(--blue);text-decoration:underline;text-decoration-color:var(--line2);text-underline-offset:3px}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--ok);margin-right:7px}
.pbar{position:fixed;left:0;right:0;top:var(--hh,76px);z-index:25;background:var(--card);box-shadow:0 2px 8px rgba(0,0,0,.12);transform:translateY(-110%);visibility:hidden;transition:transform .2s}
.pbar.on{transform:none;visibility:visible}
.pbar .wrap{display:flex;align-items:center;gap:14px;min-height:56px}
.pbar img{width:38px;height:38px;object-fit:contain;background:#fff}
.pbar .nm{flex:1;min-width:0;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pbar .pr{font-weight:600;font-size:18px;color:var(--price)}
@media (max-width:560px){.pbar img{display:none}}
.sec{margin-top:36px}
.sec-h{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:6px 20px;margin-bottom:12px}
.sec-h h2{font-size:20px;font-weight:500}
.sec-h p{color:var(--muted);font-size:14px}
.offers{border:1px solid var(--line);border-radius:var(--r);overflow:hidden;background:var(--card)}
.ohead,.offer{display:grid;grid-template-columns:minmax(0,1fr) 150px 140px 190px;gap:18px;align-items:center;padding:0 20px}
.ohead{height:40px;background:var(--soft);font-size:12.5px;color:var(--muted)}
.ohead span:nth-child(3),.ck{display:block;font-size:12px;color:var(--muted);margin-top:2px;padding-left:14px}
.offer .pr{text-align:right}
.offer{min-height:66px;padding-block:10px;border-top:1px solid var(--line)}
.offer:hover{background:var(--soft)}
.offer .sn{font-weight:600;font-size:15px}
.offer .trusted{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;color:var(--muted);margin-top:2px}
.offer .trusted svg{color:var(--ok);stroke-width:3}
.offer .st{font-size:13.5px;color:var(--ok)}
.offer .pr{font-size:19px;font-weight:600;color:var(--price)}
.offer .pr small{display:block;font-size:11.5px;font-weight:600;color:var(--ok)}
.offer .btn{min-height:38px;font-size:14.5px}
details.moreoffers>summary{list-style:none;cursor:pointer;padding:14px 20px;border-top:1px solid var(--line);color:var(--blue);text-align:center}
details.moreoffers>summary::-webkit-details-marker{display:none}
details.moreoffers[open]>summary{display:none}
.note2{font-size:13px;color:var(--muted);margin-top:10px}
@media (max-width:700px){.ohead{display:none}.offer{grid-template-columns:minmax(0,1fr) auto;gap:6px 12px;padding:12px 14px}.offer .st{order:3}.offer .btn{grid-column:1/-1;order:4}}
.cols{display:grid;gap:20px}
@media (min-width:960px){.cols{grid-template-columns:1fr 1fr;align-items:start}}
.cols>div{border:1px solid var(--line);border-radius:var(--r);padding:20px;background:var(--card)}
.cols h2{font-size:18px;font-weight:600;margin-bottom:12px}
.pickif{background:var(--bluesoft);border-radius:4px;padding:12px 14px}
.pickif p{font-weight:600}
.pickif ul{margin:6px 0 0;padding-left:20px;display:grid;gap:4px}
.pc{list-style:none;padding:0;margin:14px 0 0;display:grid;gap:5px}
.pc li{position:relative;padding-left:24px}
.pc li::before{position:absolute;left:0;top:0;font-weight:600;width:16px;text-align:center}
.pc .pro::before{content:"+";color:var(--ok)}
.pc .con::before{content:"−";color:#c2410c}
.linkrow{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
.backup{margin-top:12px;font-size:14px}
.backup a{color:var(--blue)}

/* footer + small pages */
footer{margin-top:64px;border-top:1px solid var(--line);padding:40px 0 28px;font-size:14px;color:#5f6b7a}
:root[data-theme=dark] footer{color:var(--muted)}
.fgrid{display:grid;gap:28px}
@media (min-width:860px){.fgrid{grid-template-columns:2fr 1fr 1fr}}
footer h4{font-size:14px;margin-bottom:10px;color:#5f6b7a}
footer ul{list-style:none;margin:0;padding:0;display:grid;gap:0}
footer ul a{display:inline-block;padding:6px 0}
footer a{text-decoration:none}
footer a:hover{text-decoration:underline}
.social{display:flex;gap:8px;margin-top:14px}
.social a{display:grid;place-items:center;width:36px;height:36px;border:1px solid var(--line2);border-radius:4px;font-size:18px;color:var(--ink)}
.fine{display:flex;flex-wrap:wrap;justify-content:center;text-align:center;gap:8px 24px;margin-top:32px;padding-top:18px;border-top:1px solid var(--line);font-size:12px;color:var(--muted)}
.tgl{border:0;background:none;padding:0;cursor:pointer;font-size:12px;color:var(--blue)}
.hdr .hbt.tgl{color:#fff;font-size:12.5px;padding:6px 12px}
@media (max-width:760px){.hdr .hbt.tgl{font-size:0;padding:6px}}
.prose{max-width:760px;padding-block:40px}
.prose h1{font-size:30px;margin-bottom:16px}
.prose p{margin:0 0 12px}
"""

JS = r"""
(function(){
var d=document,H=d.documentElement.dataset,API=H.api||'',ROOT=H.root||'',CHECKED=H.checked;
function $(s,c){return (c||d).querySelector(s)}
function $$(s,c){return [].slice.call((c||d).querySelectorAll(s))}
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
function beacon(path,obj){if(!API)return;try{var b=JSON.stringify(obj);if(navigator.sendBeacon){navigator.sendBeacon(API+path,new Blob([b],{type:'text/plain'}))}else{fetch(API+path,{method:'POST',body:b,keepalive:true})}}catch(e){}}
var q=new URLSearchParams(location.search),tag=q.get('r')||q.get('utm_campaign')||'';
if(tag){ls('sm_tag',tag);beacon('/visit',{r:tag})}else{tag=ls('sm_tag')||''}
// header height for sticky parts; product bar shows once the top of a mouse page is scrolled away
var hd=$('.hdr'),pb=$('.pbar'),pg=$('.pgrid');
function hh(){if(hd)d.documentElement.style.setProperty('--hh',hd.offsetHeight+'px')}
hh();addEventListener('resize',hh);
if(pb&&pg&&'IntersectionObserver' in window){new IntersectionObserver(function(es){var en=es[0];pb.classList.toggle('on',!en.isIntersecting&&en.boundingClientRect.top<0)}).observe(pg)}
// banner: tap a budget, the card shows the best mouse for it
var hbs=$$('.hb'),pks=$$('.pick');
function pickB(a){hbs.forEach(function(x){var on=x===a;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on?'true':'false')});pks.forEach(function(c){c.hidden=c.dataset.k!==a.dataset.k});if(window.blSet)blSet(a.dataset.b)}
hbs.forEach(function(a){a.addEventListener('click',function(ev){ev.preventDefault();pickB(a)})});
var qb0=q.get('b'),hb0=qb0&&$('.hb[data-b="'+qb0+'"]');if(hb0)pickB(hb0);
// rails: arrow buttons
$$('.rail-w').forEach(function(w){var r=$('.rail',w);$$('.arr',w).forEach(function(b){b.addEventListener('click',function(){r.scrollBy({left:(b.classList.contains('prev')?-1:1)*r.clientWidth*.8,behavior:'smooth'})})})});
// light / dark switch
function tglTxt(){var dk=d.documentElement.dataset.theme==='dark';$$('.tgl-t').forEach(function(t){t.textContent=dk?'Clair':'Sombre'})}
$$('.tgl').forEach(function(tg){tg.addEventListener('click',function(){var r=d.documentElement,cur=r.dataset.theme||'light',nx=cur==='dark'?'light':'dark';r.dataset.theme=nx;ls('sm_theme',nx);tglTxt()})});tglTxt();
// "checked X days ago"
var days=Math.max(0,Math.floor((Date.now()-new Date(CHECKED+'T12:00:00').getTime())/864e5));
var ago=days===0?'lyoum':(days===1?'lbare7':'9bel '+days+' iyam');
$$('.ago').forEach(function(el){el.textContent=ago});
// shop clicks: count them, and offer a follow when the visitor comes back
var away=false,fbar=$('.fbar');
$$('a[data-shop]').forEach(function(a){a.addEventListener('click',function(){beacon('/click',{p:a.dataset.p,s:a.dataset.shop,r:tag});away=true})});
d.addEventListener('visibilitychange',function(){if(d.visibilityState==='visible'&&away&&fbar&&!ls('sm_fbar')){ls('sm_fbar','1');fbar.hidden=false;requestAnimationFrame(function(){fbar.classList.add('on')})}});
if(fbar){$('.x',fbar).addEventListener('click',function(){fbar.classList.remove('on')})}

// ---- budget list: everything within the chosen budget; a short last row is filled with the next ones up ----
var bl=$('.blist');
function cols(g){var t=getComputedStyle(g).gridTemplateColumns;return t&&t!=='none'?t.split(' ').length:1}
function dhs(n){return (+n).toLocaleString('fr-FR').replace(/\u202f|\u00a0/g,' ')+' DH'}
if(bl){var bg=$('.bgrid',bl),bcs=$$('.card',bg),bF={},hbon=$('.hb.on'),bB=hbon?+hbon.dataset.b:1e9,bsel=$('.blsort',bl),noun=bl.dataset.noun||'';
 function fok(D){var tg=' '+D.tags+' ';return Object.keys(bF).every(function(k){return !bF[k]||tg.indexOf(' '+k+' ')>-1})}
 function blU(){var n=0,s=bsel.value,ok=[],up=[];
  bcs.forEach(function(c){var D=c.dataset,f=fok(D),inb=+D.price<=bB;c.classList.remove('up');$('.cup',c).hidden=true;if(f&&inb){ok.push(c)}else if(f){up.push(c)}c.classList.add('bo')});
  ok.sort(function(a,b){var A=a.dataset,B=b.dataset;return s==='pa'?A.price-B.price:s==='pd'?B.price-A.price:(B.lv-A.lv)||(B.price-A.price)});
  up.sort(function(a,b){return a.dataset.price-b.dataset.price});
  n=ok.length;var k=cols(bg),fill=n===0?0:(k-n%k)%k;if(n>0&&n<k)fill=k-n;
  var add=up.slice(0,fill);add.forEach(function(c){c.classList.add('up');var x=$('.cup',c);x.textContent='Zid '+dhs(c.dataset.price-bB);x.hidden=false});
  ok.concat(add).forEach(function(c){c.classList.remove('bo');bg.appendChild(c)});
  up.slice(fill).concat(bcs.filter(function(c){return ok.indexOf(c)<0&&up.indexOf(c)<0})).forEach(function(c){bg.appendChild(c)});
  $('.blc',bl).textContent='('+n+' '+noun+')';$('.blnone',bl).hidden=n>0}
 window.blSet=function(b){bB=+b;$('.blb',bl).textContent=dhs(b);blU()};
 $$('.chip',bl).forEach(function(c){c.addEventListener('click',function(){var on=c.getAttribute('aria-pressed')!=='true';c.setAttribute('aria-pressed',on?'true':'false');bF[c.dataset.f]=on;blU()})});
 bsel.addEventListener('change',blU);
 $$('.blreset',bl).forEach(function(b){b.addEventListener('click',function(){bF={};$$('.chip',bl).forEach(function(c){c.setAttribute('aria-pressed','false')});blU()})});
 var rz;addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(blU,150)});
 blU()}

// ---- search: filter the rows of cards ----
var rows=$$('[data-row]'),nores=$('.nores');
if(rows.length){
 var search=$('.search input');
 function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
 var WORDS={wl:'bla khit sans fil wireless',wired:'b lkhit filaire',fps:'fps',mmo:'mmo',light:'khfif leger',meca:'mecanique',compact:'tkl 60% 75% compact sghir',rt:'rapid trigger magnetique',s71:'7.1 surround',console:'ps5 console telephone',xl:'xl xxl kbir',hard:'rigide',cloth:'tissu',rgb:'rgb',hz240:'240hz 240 hz',qhd:'2k 1440p qhd',big:'27',curve:'incurve curved'};
 function txt(D){return D.name+' '+D.brand+' '+(D.tags||'').split(' ').map(function(t){return WORDS[t]||t}).join(' ')}
 function apply(){var term=norm(search.value.trim()),any=false;document.body.classList.toggle('srch',!!term);
  rows.forEach(function(r){var n=0;$$('.card',r).forEach(function(c){var ok=!term||norm(txt(c.dataset)).indexOf(term)>-1;c.hidden=!ok;if(ok)n++});r.hidden=n===0;if(n)any=true});
  if(nores)nores.hidden=any}
 search.addEventListener('input',apply);
 $('.search').addEventListener('submit',function(ev){ev.preventDefault();apply();var f=rows.filter(function(r){return !r.hidden})[0]||nores;f.scrollIntoView()});
 $$('.freset').forEach(function(b){b.addEventListener('click',function(){search.value='';apply()})});
 if(q.get('q')){search.value=q.get('q');apply();var f0=rows.filter(function(r){return !r.hidden})[0];if(f0)f0.scrollIntoView()}
}

// ---- compare ----
var dataEl=d.getElementById('cmpdata'),data=dataEl?JSON.parse(dataEl.textContent):{},sel=[],bar=$('.cmpbar'),dlg=$('dialog'),N1=bar?bar.dataset.n1:'';
function stars(v){return '<span class="note">Niveau '+String(v).replace('.',',')+'/5</span>'}
var SP={s:'M50,0C78,0 90,14 92,34C95,56 100,74 96,88C92,97 75,100 50,100C25,100 8,97 4,88C0,74 5,56 8,34C10,14 22,0 50,0Z',e:'M46,0C74,0 88,10 92,30C97,52 100,72 96,88C92,98 74,100 52,100C30,100 14,96 10,84C6,72 14,62 10,50C6,40 0,30 6,16C12,4 28,0 46,0Z',d:'M0,100L0,62C10,50 30,30 55,8C68,0 80,0 90,14C97,26 100,50 100,100Z'};
function mm(n){return String(Math.round(n*10)/10).replace('.',',')}
function sizeV(A,B){if(!A.dims||!B.dims)return '';var a=A.dims,b=B.dims,P=6;
 function sh(p,w,h,x,y,cl){return '<g class="'+cl+'" transform="translate('+x+' '+y+') scale('+(w/100)+' '+(h/100)+')"><path d="'+p+'" vector-effect="non-scaling-stroke"/></g>'}
 var TW=Math.max(a[1],b[1])+P*2,TH=Math.max(a[0],b[0])+P*2,SW=Math.max(a[0],b[0])+P*2,SH=Math.max(a[2],b[2])+P*2;
 var top='<svg viewBox="0 0 '+TW+' '+TH+'" style="width:'+(TW*2.2)+'px">'+[[B,b,'sb'],[A,a,'sa']].map(function(z){return sh(z[0].ergo?SP.e:SP.s,z[1][1],z[1][0],(TW-z[1][1])/2,TH-P-z[1][0],z[2])}).join('')+'</svg>';
 var side='<svg viewBox="0 0 '+SW+' '+SH+'" style="width:'+(SW*2.2)+'px">'+[[b,'sb'],[a,'sa']].map(function(z){return sh(SP.d,z[0][0],z[0][2],P,SH-P-z[0][2],z[1])}).join('')+'<line x1="0" x2="'+SW+'" y1="'+(SH-P)+'" y2="'+(SH-P)+'" class="sg"/></svg>';
 function df(x,y,more,less){var v=x-y;return Math.abs(v)<1?'':(v>0?more:less).replace('#',mm(Math.abs(v))+' mm')}
 var t=[df(a[0],b[0],'atwal b #','9sar b #'),df(a[1],b[1],'a3rad b #','dye9 b #'),df(a[2],b[2],'a3la b #','a9al f l3olw b #')].filter(Boolean);
 return '<h4 class="cvt">L 7jem: jouj b nafs l echelle</h4><div class="szv"><figure>'+top+'<figcaption>Mn l foug</figcaption></figure><figure>'+side+'<figcaption>Mn l jnb</figcaption></figure></div>'
 +'<p class="szl"><span class="ka"></span>'+A.name+' <small>'+mm(a[0])+' × '+mm(a[1])+' × '+mm(a[2])+' mm</small><span class="kb"></span>'+B.name+' <small>'+mm(b[0])+' × '+mm(b[1])+' × '+mm(b[2])+' mm</small></p>'
 +(t.length?'<p class="szd"><b>'+A.name+'</b> '+t.join(', ')+' men <b>'+B.name+'</b>.</p>':'<p class="szd">Jouj 9rib b nafs l 7jem.</p>')}
function openCmp(){var A=data[sel[0]],B=data[sel[1]],L=[A,B];if(!A||!B)return;
 function cell(win,txt){return '<td class="'+(win?'win':'')+'">'+(win?'<span class="okdot">✓</span>':'')+txt+'</td>'}
 function r(label,hint,fa,fb,wa,wb){return '<tr><th>'+label+(hint?'<small>'+hint+'</small>':'')+'</th>'+cell(wa,fa)+cell(wb,fb)+'</tr>'}
 var cheap=A.pnum<B.pnum?A:(B.pnum<A.pnum?B:null),diff=Math.abs(A.pnum-B.pnum);
 var better=A.lv>B.lv?A:(B.lv>A.lv?B:null),verdict;
 if(better&&cheap&&better!==cheap){verdict='<b>'+better.name+'</b> a7san (niveau '+String(better.lv).replace('.',',')+'/5). <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>.<br>3andek l budget: khoud <b>'+better.name+'</b>. Bghiti t9tased: khoud <b>'+cheap.name+'</b>.'}
 else if(better){verdict='<b>'+better.name+'</b> a7san'+(cheap===better?' w ar5es b <b>'+diff+' DH</b>. Khoudo bla tfkir.':', w b nafs taman.')}
 else if(cheap){verdict='Jouj f nafs niveau. <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>.'}
 else{verdict='Jouj f nafs niveau w nafs taman: khtar 3la 7sab chno bghiti.'}
 var spec='';(A.rows||[]).forEach(function(ra,i){var rb=(B.rows||[])[i]||['','—',0,''],wa=false,wb=false;
  if(ra[3]&&ra[2]&&rb[2]&&ra[2]!==rb[2]){var hiA=ra[2]>rb[2];wa=ra[3]==='hi'?hiA:!hiA;wb=!wa}
  spec+=r(ra[0],'',ra[1]||'—',rb[1]||'—',wa,wb)});
 $('.dlg-b',dlg).innerHTML='<div class="cvh">'+L.map(function(p){return '<div><img src="'+p.img+'" alt=""><b>'+p.name+'</b><span class="pr">'+p.price+'</span><small>'+p.shop+', '+p.tier+'</small><a class="btn" href="'+p.url+'">Chouf les prix</a></div>'}).join('')+'</div>'
 +'<p class="cvv">'+verdict+'</p>'
 +sizeV(A,B)
 +'<h4 class="cvt">Chkoun nchri?</h4><div class="cvp">'+L.map(function(p){return '<div><p>Khoud <b>'+p.name+'</b> ila:</p><ul>'+p.pick.map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul></div>'}).join('')+'</div>'
 +'<h4 class="cvt">L far9 b sor3a</h4><table class="tbl"><tbody>'
 +r('Niveau','Ch7al mzyan f kolchi',stars(A.lv),stars(B.lv),better===A,better===B)
 +r('Prix','',A.price,B.price,cheap===A,cheap===B)
 +spec
 +r('Marque','',A.brand||'—',B.brand||'—',false,false)
 +r('Machi mzyan','',A.cons.join('<br>'),B.cons.join('<br>'),false,false)
 +'</tbody></table>';
 dlg.showModal()}
(function(){var gd=d.getElementById('gamedata');if(!gd)return;var G=JSON.parse(gd.textContent),sec=d.getElementById('games'),out=$('.gout',sec);
 function cur(sel){var b=$(sel+' [aria-pressed="true"]',sec);return b}
 function draw(){var g=cur('.gg'),b=cur('.gb');if(!g||!b)return;var bud=+b.dataset.b,A=G.r[g.dataset.g].filter(function(x){return G.i[x[0]].p<=bud}),L=[],bs={};while(L.length<3&&A.length){var x=A[0];if(bs[G.i[x[0]].b]){for(var j=1;j<A.length&&A[j][2]>=x[2]-1;j++){if(!bs[G.i[A[j][0]].b]){x=A[j];break}}}A.splice(A.indexOf(x),1);bs[G.i[x[0]].b]=1;L.push(x)}
  out.innerHTML=L.length?'<p class="gh">Ahsan '+L.length+' l <b>'+g.textContent+'</b>'+(bud<99999?' b '+b.textContent:'')+':</p><div class="gcards">'+L.map(function(x,i){var it=G.i[x[0]];return '<a class="gcard" href="'+it.u+'"><span class="gn">'+(i+1)+'</span><img src="'+it.i+'" alt="" loading="lazy" width="96" height="96"><span class="gt"><b>'+it.n+'</b><small>'+x[1]+'</small></span><span class="gp">'+String(it.p).replace(/\B(?=(\d{3})+(?!\d))/g,' ')+' DH</span></a>'}).join('')+'</div>':'<p class="gh">Ma kayna 7ta souris b had l budget. Zid chwiya f l budget.</p>'}
 $$('.gchips',sec).forEach(function(w){w.addEventListener('click',function(e){var t=e.target.closest('button');if(!t)return;$$('button',w).forEach(function(x){x.setAttribute('aria-pressed',x===t?'true':'false')});draw()})});
 draw()})();
(function(){var sel=d.getElementById('cty');if(!sel)return;var rows=$$('.offer[data-city]'),out=$('.cityr');
 function ap(){var c=sel.value,n=0;rows.forEach(function(r){var on=c&&(' '+r.dataset.city+' ').indexOf(' '+c+' ')>=0;r.classList.toggle('near',!!on);if(on){n++;var dt=r.closest('details');if(dt)dt.open=true}});
  out.textContent=c?(n?n+' boutique 3andha magasin f '+c+': mrkouma b lasfar.':'7ta boutique ma 3andha magasin f '+c+'. Kolhom kaywslo b livraison.'):'';try{localStorage.setItem('sm_city',c)}catch(e){}}
 try{var v=localStorage.getItem('sm_city');if(v)sel.value=v}catch(e){}sel.addEventListener('change',ap);ap()})();
(function(){var s=d.getElementById('pchk');if(!s)return;var i=d.getElementById('pcin'),o=$('.pcout',s),mn=+s.dataset.min,R=s.dataset.root||'../';
 function f(n){return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g,' ')+' DH'}
 i.addEventListener('input',function(){var p=+i.value;o.className='pcout';if(!p){o.innerHTML='';return}var df=p-mn,r=p/mn;
  if(r<0.7){o.classList.add('bad');o.innerHTML='<b>Rkhis bzaf ('+Math.round((1-r)*100)+'% ta7t ar5es boutique).</b> 7di rassek: momkin tkon fake, occasion wla bla garantie. <a href="'+R+'fake.html">Kifach t3ref souris original</a>.'}
  else if(r<=1.03){o.classList.add('ok');o.innerHTML='<b>Prix mzyan.</b> Ar5es boutique marocaine 3andna: '+f(mn)+' ('+s.dataset.shop+').'+(r<0.95?' Ila kan l bay3 machi boutique, talab facture w garantie.':'')}
  else{o.classList.add('hi');o.innerHTML='<b>Ghali b '+f(df)+'.</b> Kayna b '+f(mn)+' f '+s.dataset.shop+'. <a href="#offres">Chouf les prix</a>.'}})})();
(function(){var gd=d.getElementById('gamedata'),sec=d.getElementById('hand');if(!gd||!sec)return;var G=JSON.parse(gd.textContent).i,hl=d.getElementById('hl'),hv=d.getElementById('hlv'),out=$('.hout',sec),res=$('.hres',sec),F={palm:[.60,.67],claw:[.55,.62],tip:[.50,.57]};
 function go(){var h=+hl.value,g=$('.hg [aria-pressed="true"]',sec).dataset.k,lo=Math.round(h*10*F[g][0]),hi=Math.round(h*10*F[g][1]);hv.textContent=String(h).replace('.',',')+' cm';
  var L=Object.keys(G).filter(function(k){return G[k].L>=lo&&G[k].L<=hi}).sort(function(a,b){return G[b].lv-G[a].lv||G[a].p-G[b].p});
  var pick=[],seen={};[[0,350],[350,800],[800,99999]].forEach(function(r){var k=L.filter(function(k){return G[k].p>=r[0]&&G[k].p<r[1]&&!seen[k]})[0];if(k){seen[k]=1;pick.push(k)}});
  res.innerHTML='Souris li tol dyalha bin <b>'+lo+' w '+hi+' mm</b>. 3andna <b>'+L.length+'</b> souris f had l 7jem.';
  out.innerHTML=pick.map(function(k){var it=G[k];return '<a class="gcard" href="'+it.u+'"><img src="'+it.i+'" alt="" loading="lazy" width="96" height="96"><span class="gt"><b>'+it.n+'</b><small>'+String(it.L).replace('.',',')+' mm</small></span><span class="gp">'+String(it.p).replace(/\B(?=(\d{3})+(?!\d))/g,' ')+' DH</span></a>'}).join('')||'<p>Ma l9ina 7ta souris f had l 7jem. Jreb grip akhor.</p>'}
 hl.addEventListener('input',go);$('.hg',sec).addEventListener('click',function(e){var t=e.target.closest('button');if(!t)return;$$('.hg button',sec).forEach(function(x){x.setAttribute('aria-pressed',x===t?'true':'false')});go()});go()})();
function updBar(){if(!bar)return;bar.classList.toggle('on',sel.length>0);$('.cnt',bar).textContent=sel.length===1?'Khtar '+N1+' akhor':'2 m5tarin';$('.go',bar).disabled=sel.length<2}
if(bar&&dlg){
 function mark(k,on){$$('.cmp input[value="'+k+'"]').forEach(function(x){x.checked=on})}
 $$('.cmp input').forEach(function(c){c.addEventListener('change',function(){var k=c.value;
  if(c.checked){if(sel.indexOf(k)<0){if(sel.length===2){mark(sel.shift(),false)}sel.push(k)}mark(k,true)}else{sel=sel.filter(function(x){return x!==k});mark(k,false)}updBar()})});
 $('.x',bar).addEventListener('click',function(){sel=[];$$('.cmp input').forEach(function(c){c.checked=false});updBar()});
 $('.go',bar).addEventListener('click',openCmp);
 $('.close',dlg).addEventListener('click',function(){dlg.close()});
 dlg.addEventListener('click',function(ev){if(ev.target===dlg)dlg.close()});
 var m=location.hash.match(/^#cmp=([\w]+),([\w]+)$/);
 if(m&&data[m[1]]&&data[m[2]]){sel=[m[1],m[2]];sel.forEach(function(k){mark(k,true)});updBar();openCmp()}
}

// ---- quiz: budget, then the category's own questions ----
var qz=$('.quiz');
if(qz){var ans={},steps=$$('.qstep',qz),res=$('.qout',qz),again=$('.qagain',qz);qz.hidden=false;
 $$('.qopts button',qz).forEach(function(b){b.addEventListener('click',function(){var st=b.closest('.qstep');ans[st.dataset.q]=b.dataset.v;st.hidden=true;var nx=st.nextElementSibling;
  if(nx&&nx.classList.contains('qstep')){nx.hidden=false}else{show()}})});
 function show(){var L=Object.keys(data).map(function(k){return data[k]}).filter(function(x){return x.pnum<=+ans.b});
  steps.slice(1).forEach(function(st){var v=ans[st.dataset.q];if(!v||v==='any')return;var f=L.filter(function(x){return x.tags.indexOf(v)>-1});if(f.length)L=f});
  L.sort(function(a,b){return (b.lv-a.lv)||(b.pnum-a.pnum)});var p=L[0];
  res.innerHTML=p?'<div class="qres"><img src="'+p.img+'" alt=""><div><small>Hada li ynasbek</small><b>'+p.name+'</b>men '+p.price+', '+p.tier+'<br><a class="btn sm" href="'+p.url+'">Chouf les prix</a></div></div>':'<p>Ma l9ina walo b had l budget.</p>';
  res.hidden=false;again.hidden=false}
 again.addEventListener('click',function(){ans={};steps.forEach(function(s,i){s.hidden=i>0});res.hidden=true;again.hidden=true})}


// ---- setup kamel: budget + with/without screen ----
var sres=$('.sres');
if(sres){var sB=2000,sS='0',sbs=$$('.c-setup .hb'),sts=$$('.stog button');
 function sU(){var any=false;$$('.setup',sres).forEach(function(x){var on=x.dataset.b==String(sB)&&x.dataset.s===sS;x.hidden=!on;if(on)any=true});$('.snone',sres).hidden=any}
 sbs.forEach(function(b){b.addEventListener('click',function(){sB=+b.dataset.b;sbs.forEach(function(x){var o=x===b;x.classList.toggle('on',o);x.setAttribute('aria-pressed',o?'true':'false')});sU()})});
 sts.forEach(function(b){b.addEventListener('click',function(){sS=b.dataset.s;sts.forEach(function(x){var o=x===b;x.classList.toggle('on',o);x.setAttribute('aria-pressed',o?'true':'false')});sU()})});
 var qs=q.get('b');if(qs){var hb2=sbs.filter(function(x){return x.dataset.b===qs})[0];if(hb2)hb2.click()}}

// ---- install as an app (add to home screen) ----
if('serviceWorker' in navigator){addEventListener('load',function(){navigator.serviceWorker.register((d.documentElement.dataset.root||'')+'sw.js').catch(function(){})})}
(function(){var standalone=matchMedia('(display-mode: standalone)').matches||navigator.standalone;if(standalone)return;
 var seen;try{seen=localStorage.getItem('sm_inst')}catch(e){}if(seen)return;
 var ios=/iphone|ipad|ipod/i.test(navigator.userAgent)&&!/crios|fxios/i.test(navigator.userAgent),deferred=null;
 function bar(html,onGo){var b=d.createElement('div');b.className='instbar';b.setAttribute('role','status');b.innerHTML='<img src="'+(d.documentElement.dataset.root||'')+'assets/icon-192.png" alt="" width="40" height="40"><span>'+html+'</span>'+(onGo?'<button class="btn sm go" type="button">Zid l app</button>':'')+'<button class="x" type="button" aria-label="Sedd">✕</button>';
  d.body.appendChild(b);function bye(){b.remove();try{localStorage.setItem('sm_inst','1')}catch(e){}}
  $('.x',b).addEventListener('click',bye);if(onGo)$('.go',b).addEventListener('click',function(){onGo();bye()})}
 addEventListener('beforeinstallprompt',function(ev){ev.preventDefault();deferred=ev;setTimeout(function(){bar('<b>Setup Motafar f telephone dyalek</b>Zidha l écran d’accueil, t7ellha b click wa7d.',function(){deferred.prompt()})},8000)});
 if(ios&&/safari/i.test(navigator.userAgent)){setTimeout(function(){bar('<b>Zid Setup Motafar l écran d’accueil</b>Wrek 3la <i aria-label="Partager"><svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px"><path d="M12 3v12M7 8l5-5 5 5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg></i> lta7t, mn b3d «Sur l’écran d’accueil».',null)},8000)}
})();
// ---- vote ----
var vb=$('.vote');
if(vb&&API){var opts=$('.opts',vb),out=$('.vres',vb);
 var dev=ls('sm_dev');if(!dev){dev=(crypto.randomUUID?crypto.randomUUID():String(Math.random()).slice(2)+Date.now());ls('sm_dev',dev)}
 var mine=ls('sm_vote');
 function draw(r){var t=0,c=r.counts||{};Object.keys(c).forEach(function(k){t+=c[k]});
  out.innerHTML='<div class="bars">'+$$('button',opts).map(function(b){var k=b.dataset.v,n=c[k]||0,pc=t?Math.round(n*100/t):0;return '<div class="barrow'+(k===mine?' mine':'')+'"><div class="lab"><span>'+b.dataset.l+'</span><span>'+pc+'% ('+n+')</span></div><div class="track"><div class="fill" data-w="'+pc+'"></div></div></div>'}).join('')+'</div><p class="vnote">'+t+' vote f total.</p><div class="vfollow"><span>Li rb7at ghadi tji f Reel. Follow bach matfoutekch.</span><a class="btn sm" href="'+H.ig+'" target="_blank" rel="noopener">Follow @forze.oussama</a></div>';
  opts.hidden=true;out.hidden=false;requestAnimationFrame(function(){$$('.fill',out).forEach(function(f){f.style.width=f.dataset.w+'%'})})}
 function err(){out.innerHTML='<p class="vnote">Ma9dernach nsajlo l vote daba. 3awed men b3d.</p>';out.hidden=false;$$('button',opts).forEach(function(b){b.disabled=false})}
 if(mine){fetch(API+'/results').then(function(r){return r.json()}).then(draw).catch(function(){})}
 $$('button',opts).forEach(function(b){b.addEventListener('click',function(){$$('button',opts).forEach(function(x){x.disabled=true});
  fetch(API+'/vote',{method:'POST',headers:{'content-type':'text/plain'},body:JSON.stringify({c:b.dataset.v,d:dev})}).then(function(r){return r.json()}).then(function(r){if(r.error&&!r.counts){err();return}mine=r.mine||b.dataset.v;ls('sm_vote',mine);draw(r)}).catch(err)})})}
})();
"""


# category banners: the faint outlines behind the yellow show that category's object
def _outline(icon):
    inner = re.sub(r"^<svg[^>]*>|</svg>$", "", I[icon])
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='-1 -1 26 26' fill='none' stroke='%23151515' stroke-width='1.1' "
           "stroke-opacity='.13' stroke-linecap='round' stroke-linejoin='round'>" + inner.replace('"', "'").replace("#", "%23") + "</svg>")
    return 'url("data:image/svg+xml,' + svg.replace("<", "%3C").replace(">", "%3E") + '")'


for _c, _ic in (("clavier", "clavier"), ("casque", "casque"), ("tapis", "tapis"), ("ecran", "ecran"), ("setup", "setup")):
    _u = _outline(_ic)
    CSS += (f".banner.c-{_c}{{background-image:{_u},{_u},{_u},radial-gradient(ellipse at 74% 50%,#fff07a 0,#ffd400 45%,#ffc400 100%);"
            f"background-size:240px auto,170px auto,220px auto,auto}}\n")

(ROOT / "assets" / "site.css").write_text(CSS.strip() + "\n", encoding="utf-8")
(ROOT / "assets" / "site.js").write_text(JS.strip() + "\n", encoding="utf-8")
VER = hashlib.md5((CSS + JS).encode()).hexdigest()[:8]
WA_TEXT = "Ahsan souris gaming l kol budget f l’Mghrib, b les prix dyal les boutiques 👇 " + SITE_URL + "?r=whatsapp"
WA_URL = "https://wa.me/?text=" + urllib.parse.quote(WA_TEXT)


def head(title, desc=None, root="", extra="", noindex=False):
    meta = f'<meta name="description" content="{e(desc)}">\n' if desc else ""
    rob = '<meta name="robots" content="noindex">\n' if noindex else ""
    return f"""<!doctype html>
<html lang="fr-MA" data-api="{e(API)}" data-root="{root}" data-checked="{d['checked']}" data-ig="{IG_URL}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
{meta}{rob}{extra}<meta name="theme-color" content="#151515">
<meta name="color-scheme" content="light">
<meta name="darkreader-lock">
<script>try{{var t=localStorage.getItem('sm_theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="apple-touch-icon" href="{root}assets/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Setup Motafar">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<link rel="preload" href="{root}assets/fonts/Inter-Regular.woff" as="font" type="font/woff" crossorigin>
<link rel="preload" href="{root}assets/fonts/Inter-SemiBold.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="{root}assets/site.css?v={VER}">
</head>
<body>"""


def og_tags(title, desc, path=""):
    return f"""<link rel="canonical" href="{SITE_URL}{path}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_MA">
<meta property="og:site_name" content="Setup Motafar">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
"""


LOCK = '<svg class="lk" viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>'


def header(root="", active="souris", link_active=False):
    c0 = next((c for c in CATS if c["id"] == active), CATS[0])
    tabs = ""
    for c in CATS:
        cur = ' aria-current="page"' if c["id"] == active and not link_active else ""
        on = " on" if c["id"] == active else ""
        tabs += f'<a class="ci{on}" href="{root}{c["page"] or ("./" if not root else "")}"{cur}><b>Top {len(c["tiers"])}</b><span>{e(c["title"])}</span></a>'
    if SETUP_LIVE:
        cur = ' aria-current="page"' if active == "setup" else ""
        tabs += f'<a class="ci{" on" if active == "setup" else ""}" href="{root}setup.html"{cur}><b>L kol budget</b><span>Setup kamel</span></a>'
    for x in coming:
        tabs += f'<span class="ci soon" title="9rib"><b>Top 10</b><span>{LOCK}{e(x["name"].replace(" gaming", ""))}<small>9rib</small></span></span>'
    home = root or "./"
    return f"""<header class="hdr"><div class="wrap">
  <a class="logo" href="{home}">SETUP MOTAFAR</a>
  <form class="search" action="{root}{c0['page']}" method="get" role="search">
    <input type="search" name="q" placeholder="{e(c0['ph'])}" aria-label="9elleb" autocomplete="off">
    <button type="submit" aria-label="9elleb">{I['search']}</button>
  </form>
  <nav class="hnav" aria-label="Raccourcis"><a href="{root}{c0['page']}#top">{I['cmp']}Compari</a><a href="{root}{c0['page']}#quiz">{I['quiz']}Chno {'tnasbek' if c0['fem'] else 'ynasbek'}?</a><a href="{IG_URL}" {EXT}>{I['ig']}Follow</a><button class="hbt tgl" type="button" aria-label="Mode sombre">{I['moon']}<span class="tgl-t">Sombre</span></button></nav>
</div></header>
<nav class="cats" aria-label="Catégories"><div class="wrap">{tabs}</div></nav>
<div class="fbar" role="status" hidden><span>Mzyan? Follow bach tchouf la liste jaya.</span><a class="btn sm" href="{IG_URL}" {EXT}>Follow</a><button class="x" type="button" aria-label="Sedd">✕</button></div>"""


def analytics():
    if not d.get("cf_beacon"):
        return ""
    return (f"<script defer src=\"https://static.cloudflareinsights.com/beacon.min.js\" "
            f"data-cf-beacon='{{\"token\": \"{e(d['cf_beacon'])}\"}}'></script>")


def footer(root="", scripts=True):
    pages = "".join(f'<li><a href="{root}{c["page"] or ("./" if not root else "")}">Top {e(c["short"].lower())}</a></li>' for c in CATS)
    js = f'<script src="{root}assets/site.js?v={VER}" defer></script>\n{analytics()}' if scripts else ""
    return f"""<footer><div class="wrap">
  <div class="fgrid">
    <div><a class="logo" href="{root or './'}">SETUP MOTAFAR</a>
      <p style="margin:14px 0 0;max-width:34em">Ahsan gear gaming l kol budget f l’Mghrib, b les prix dyal les boutiques marocaines. Dyal <a href="{IG_URL}" {EXT}>ForZe Oussama</a>.</p>
      <div class="social"><a href="{e(C['youtube'])}" {EXT} aria-label="YouTube">{I['yt']}</a><a href="{IG_URL}" {EXT} aria-label="Instagram">{I['ig']}</a><a href="{DISCORD}" {EXT} aria-label="Discord"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" stroke="none" d="M19.3 5.3A16.7 16.7 0 0 0 15.2 4l-.5 1.1a15.5 15.5 0 0 0-5.4 0L8.8 4a16.6 16.6 0 0 0-4.1 1.3C2.1 9.2 1.4 13 1.7 16.7a16.8 16.8 0 0 0 5.1 2.6l1.1-1.8c-.6-.2-1.2-.5-1.7-.9l.4-.3a11.9 11.9 0 0 0 10.4 0l.4.3c-.5.4-1.1.7-1.7.9l1.1 1.8a16.7 16.7 0 0 0 5.1-2.6c.4-4.3-.7-8.1-2.6-11.4ZM8.7 14.4c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2Zm6.6 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2Z"/></svg></a><a href="{WA_URL}" {EXT} aria-label="Partager f WhatsApp">{I['wa']}</a></div></div>
    <div><h4>Les tops</h4><ul>{pages}</ul></div>
    <div><h4>Site</h4><ul><li><a href="{root or './'}#vote">Vote</a></li><li><a href="{root}pros.html">Chno kaykhdmo les pros</a></li><li><a href="{root}boutiques.html">Les boutiques</a></li><li><a href="{root}fake.html">Original wla fake?</a></li><li><a href="{root}confidentialite.html">Confidentialité</a></li>{'<li>9rib: ' + ', '.join(e(c["name"]) for c in coming) + '</li>' if coming else ''}</ul></div>
  </div>
  <p class="fine"><span>Akhir check dyal les prix: {e(d['checked_label'])}. Les prix kaytbedlo dghya: chouf l prix w stock f site dyal l boutique 9bel ma techri. Ma kayn 7ta lien affilié.</span><button class="tgl" type="button">Bdel l lon: clair / sombre</button></p>
</div></footer>
{js}
</body>
</html>
"""


# ---------- categories ----------
def _wnum(p):
    return int("".join(c for c in (p.get("weight") or "0").split("g")[0] if c.isdigit()) or 0)


def _n(s):
    m = re.search(r"\d+(?:[.,]\d+)?", s or "")
    return float(m.group().replace(",", ".")) if m else 0


def ctags(p):
    if p.get("cat", "souris") == "souris":
        t = tags(p)
        if 0 < _wnum(p) < 70:
            t.append("light")
        return t
    t = list(p.get("tags", []))
    t.append("wl" if "wl" in t else "wired")
    if p["cat"] in ("tapis", "ecran") and not ({"xl", "big"} & set(t)):
        t.append("small")
    if p["cat"] == "clavier" and "compact" not in t:
        t.append("full")
    return sorted(set(t))


def sp_top(p):
    c = p.get("cat", "souris")
    s = p.get("spec", {})
    if c == "souris":
        return [("Khit", "Bla khit" if p.get("wireless") else "B lkhit"), ("Wazn", p.get("weight") or "—"),
                ("Capteur", p.get("sensor") or "—"), ("DPI max", f"{num(p['dpi'])} DPI"),
                ("Polling rate", p.get("hz") or "—"), ("Boutons", p.get("buttons") or "—"),
                ("Chkel", p.get("shape") or "—"), ("Batterie", p.get("battery", "—") if p.get("wireless") else "Ma kat7tajch")]
    if c == "clavier":
        return [("Type", s["type"]), ("Switches", s["switches"]), ("Format", s["format"]), ("Connexion", s["conn"]),
                ("RGB", s["rgb"]), ("Zyada", s["extra"])]
    if c == "casque":
        r = [("Connexion", s["conn"]), ("Son", s["son"]), ("Micro", s["micro"]), ("Drivers", s["driver"]),
             ("Wazn", s["wazn"]), ("Kaykhdem m3a", s["compat"])]
        if s.get("bat"):
            r.insert(5, ("Batterie", s["bat"]))
        return r
    if c == "tapis":
        return [("Surface", s["surface"]), ("Taille", s["dims"]), ("Épaisseur", s["ep"]), ("RGB", s["rgb"]), ("Base", s["base"])]
    return [("Taille", s["taille"]), ("Dalle", s["dalle"]), ("Résolution", s["res"]), ("Fréquence", s["hz"]),
            ("Temps de réponse", s["rt"]), ("Incurvé", "Ah" if s.get("curve") else "La")]


def sp_full(p):
    c = p.get("cat", "souris")
    if c == "souris":
        return [("Marque", p.get("brand", "")), ("Connexion", p.get("conn") or ("Bla khit" if p.get("wireless") else "B lkhit")),
                ("Capteur", p.get("sensor") or "—"), ("DPI max", f"{num(p['dpi'])} DPI"), ("Vitesse max", p.get("ips") or "—"),
                ("Polling rate", p.get("hz") or "—"), ("Wazn", p.get("weight") or "—"), ("Dimensions", p.get("dims") or "—"),
                ("Boutons", p.get("buttons") or "—"), ("Switches", p.get("switches") or "—"), ("Chkel", p.get("shape") or "—"),
                ("RGB", p.get("rgb") or "—"),
                ("Batterie", p.get("battery", "—") if p.get("wireless") else "Ma kat7tajch (b lkhit)"),
                ("Mzyana l", p["for_"]), ("Niveau", f"{str(p.get('level', 0)).replace('.', ',')}/5")]
    return [("Marque", p.get("brand", ""))] + sp_top(p) + [("Niveau", f"{str(p.get('level', 0)).replace('.', ',')}/5")]


def cmp_rows(p):
    """[label, text, number, 'lo'|'hi'|''] rows for the compare dialog."""
    c = p.get("cat", "souris")
    if c == "souris":
        return [["Wazn", p.get("weight") or "—", _wnum(p), "lo"], ["Khit", "Bla khit" if p.get("wireless") else "B lkhit", 0, ""],
                ["Batterie", p.get("battery", "") or "—", p.get("bat_h", 0), "hi"], ["Capteur", f"{num(p['dpi'])} DPI", 0, ""]]
    hints = {"Wazn": "lo", "Batterie": "hi", "Fréquence": "hi", "Taille": ""}
    return [[a, b, _n(b) if hints.get(a) else 0, hints.get(a, "")] for a, b in sp_top(p)]


CATS = [
    dict(id="souris", page="", dir="souris", n1="souris", nN="souris", fem=True, title="Souris gaming", short="Souris",
         chips=[("wl", "Bla khit"), ("fps", "FPS"), ("light", "Khfifa (ta7t 70 g)"), ("mmo", "MMO")],
         quiz=[("w", "B lkhit wla bla khit?", [("wired", "B lkhit"), ("wl", "Bla khit"), ("any", "Kif kif")]),
               ("g", "Chno katl3ab ktar?", [("fps", "FPS (Valorant, CS2, CoD)"), ("mmo", "MMO / MOBA"), ("any", "Chwiya mn kolchi")])],
         rails=[("Ahsan souris bla khit", "wl"), ("Ahsan souris l FPS (CS2, Valorant, CoD)", "fps")], cheap=450,
         ph="Chno bghiti? G305, Razer, bla khit..."),
    dict(id="clavier", page="claviers.html", dir="claviers", n1="clavier", nN="claviers", fem=False, title="Claviers gaming", short="Claviers",
         chips=[("wl", "Bla khit"), ("meca", "Mécanique"), ("compact", "Sghir (TKL, 75%, 60%)"), ("rt", "Rapid trigger")],
         quiz=[("w", "B lkhit wla bla khit?", [("wired", "B lkhit"), ("wl", "Bla khit"), ("any", "Kif kif")]),
               ("f", "Chno l format li bghiti?", [("compact", "Sghir (TKL, 75%, 60%)"), ("full", "Kamel b les chiffres"), ("any", "Kif kif")])],
         rails=[("Ahsan claviers bla khit", "wl"), ("Ahsan claviers sghar: TKL, 75%, 60%", "compact"), ("Rapid trigger: l Valorant w CS2", "rt")], cheap=500,
         ph="Chno bghiti? K552, Razer, bla khit..."),
    dict(id="casque", page="casques.html", dir="casques", n1="casque", nN="casques", fem=False, title="Casques gaming", short="Casques",
         chips=[("wl", "Bla khit"), ("s71", "Son 7.1"), ("console", "PS5 / telephone"), ("light", "Khfif")],
         quiz=[("w", "B lkhit wla bla khit?", [("wired", "B lkhit"), ("wl", "Bla khit"), ("any", "Kif kif")]),
               ("p", "Fin ghadi tl3ab bih?", [("s71", "PC (bghit son 7.1)"), ("console", "PS5, Xbox wla telephone"), ("any", "Kolchi")])],
         rails=[("Ahsan casques bla khit", "wl"), ("Ahsan casques l PS5 w telephone", "console"), ("Son 7.1: tsma3 les pas f FPS", "s71")], cheap=500,
         ph="Chno bghiti? Kraken, HyperX, bla khit..."),
    dict(id="tapis", page="tapis.html", dir="tapis", n1="tapis", nN="tapis", fem=False, title="Tapis de souris", short="Tapis",
         chips=[("xl", "Kbir (XL w kter)"), ("cloth", "Tissu"), ("hard", "Rigide"), ("rgb", "RGB")],
         quiz=[("s", "Chno l taille?", [("small", "Ghir l souris"), ("xl", "Kbir: clavier + souris"), ("any", "Kif kif")]),
               ("t", "Chno l surface?", [("cloth", "Tissu (control)"), ("hard", "Rigide (speed)"), ("any", "Kif kif")])],
         rails=[("Tapis kbar: clavier + souris", "xl"), ("Tapis b RGB", "rgb")], cheap=250,
         ph="Chno bghiti? Gigantus, XL, rigide..."),
    dict(id="ecran", page="ecrans.html", dir="ecrans", n1="écran", nN="écrans", fem=False, title="Écrans gaming", short="Écrans",
         chips=[("hz240", "240 Hz w kter"), ("qhd", "2K"), ("big", "27\" w kter"), ("curve", "Incurvé")],
         quiz=[("s", "Chno l taille?", [("small", "24\" (l FPS)"), ("big", "27\" w kter"), ("any", "Kif kif")]),
               ("u", "Chno katdir ktar?", [("hz240", "FPS: bghit speed (240 Hz)"), ("qhd", "Tswira wad7a (2K)"), ("any", "Kolchi")])],
         rails=[("240 Hz w kter: l FPS", "hz240"), ("2K: tswira wad7a", "qhd"), ("Écrans incurvés", "curve")], cheap=1300,
         ph="Chno bghiti? 240 Hz, MSI, 2K..."),
]
CAT_OF = {c["id"]: c for c in CATS}
for c in CATS:
    c["keys"] = sorted([k for k in (d["catalog"] if c["id"] == "souris" else d.get("catalogs", {}).get(c["id"], []))
                        if P.get(k, {}).get("offers")], key=lambda k: (best(k), -P[k].get("level", 0)))
    if c["id"] == "souris":
        c["tiers"] = tiers
    else:
        c["tiers"] = d.get("cat_tiers", {}).get(c["id"], [])
        for _t in c["tiers"]:
            if not P[_t["product"]].get("offers") and _t.get("backup") and P.get(_t["backup"], {}).get("offers"):
                _t["product"] = _t["backup"]
    c["live"] = len(c["tiers"]) >= 3 and c["id"] in d.get("live_cats", [c["id"]])
    c["url"] = c["page"] or "./"
LOCKED = [c for c in CATS if not c["live"]]
CATS = [c for c in CATS if c["live"]]
DIR_OF = {}
for c in CATS:
    for k in c["keys"]:
        DIR_OF[k] = c["dir"]


def purl(k, root=""):
    return f"{root}{DIR_OF.get(k, 'souris')}/{k}.html"


def shops_word(n):
    return f"{n} boutique" + ("s" if n > 1 else "")


def budget_tiers(c):
    ids = sorted(int(t["id"]) for t in c["tiers"])
    tof = {t["product"]: t for t in c["tiers"]}
    vt = {}
    for k in c["keys"]:
        b = str(next((x for x in ids if x >= best(k)), ids[-1]))
        vt[k] = tof.get(k) or {"id": b, "product": k, "backup": None}
    return vt


VT = {}
for c in CATS:
    c["vt"] = budget_tiers(c)
    VT.update(c["vt"])
NC = len(CATS[0]["keys"])


def card(k, root=""):
    p = P[k]
    t = VT[k]
    lab = f'<b>{e(p["badge"])}</b>' if p.get("badge") else ""
    tg = " ".join(ctags(p))
    return (f'<article class="card" data-k="{k}" data-name="{e(p["name"])}" data-brand="{e(p.get("brand_key", ""))}" '
            f'data-tags="{tg}" data-price="{best(k)}" data-lv="{p.get("level", 0)}">'
            f'<label class="cmpi cmp" title="Compari"><input type="checkbox" value="{k}" aria-label="Compari {e(p["name"])}">{I["cmp"]}</label>'
            f'<a class="cimg" href="{purl(k, root)}" tabindex="-1" aria-hidden="true">{img(k, root, size=300)}</a>'
            f'<p class="clab">{lab}{budget_label(t)}</p><small class="cup" hidden></small>'
            f'<a class="cname" href="{purl(k, root)}">{e(p["name"])}</a>'
            f'<div class="rt">{stars(p.get("level", 0))}</div>'
            f'<p class="cpr">men<b>{dh(best(k))}</b></p></article>')


def rail(title, keys, rid, more=""):
    if not keys:
        return ""
    return (f'<section class="row" id="{rid}" data-row><div class="row-h"><h2>{title}</h2>{more}</div><div class="rail-w">'
            f'<button class="arr prev" type="button" aria-label="Lor">{I["chev"]}</button>'
            f'<div class="rail">{"".join(card(k) for k in keys)}</div>'
            f'<button class="arr next" type="button" aria-label="Zid">{I["chev"]}</button></div></section>')


def cmp_data(c):
    out = {}
    for k in c["keys"]:
        p = P[k]
        o = p["offers"]
        out[k] = {"name": p["name"], "img": img_src(k) if img_src(k).startswith("http") else img_src(k), "url": purl(k),
                  "price": dh(o[0]["price"]), "shop": o[0]["shop"], "tier": budget_label(VT[k]), "tags": ctags(p),
                  "pnum": o[0]["price"], "lv": p.get("level", 0), "cons": p["cons"], "pick": p.get("pick_if", []),
                  "brand": p.get("brand", ""), "rows": cmp_rows(p)}
        dm = [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:,\d+)?", p.get("dims") or "")] if c["id"] == "souris" else []
        if len(dm) >= 3:
            out[k]["dims"] = dm[:3]
            out[k]["ergo"] = 1 if "rgonom" in (p.get("shape") or "") else 0
    return out


coming = [x for x in d["coming"] if x["id"] not in {c["id"] for c in CATS} and not (x["id"] == "setup" and SETUP_LIVE)]


def build_cat(c):
    keys_all = c["keys"]
    tiers_c = c["tiers"]
    n = len(tiers_c)
    root = ""
    hi_c = next((t["product"] for t in tiers_c if P[t["product"]].get("badge") == "Ahsan khtiyar"), tiers_c[min(2, n - 1)]["product"])
    art = "Hadi" if c["fem"] else "Hada"
    n1, nN = c["n1"], c["nN"]
    lo_c, hi_p = best(keys_all[0]), max(best(k) for k in keys_all)
    hbud = "".join(f'<a class="hb{" on" if t["product"] == hi_c else ""}" href="{purl(t["product"])}" data-k="{t["product"]}" data-b="{t["id"]}" role="button" '
                   f'aria-pressed="{"true" if t["product"] == hi_c else "false"}">{num(t["id"])} DH</a>' for t in tiers_c)
    picks = "".join(f"""<article class="pick" data-k="{t['product']}"{'' if t['product'] == hi_c else ' hidden'}>{img(t['product'], eager=t['product'] == hi_c, size=440)}
  <div><p class="pl">Ahsan {n1} <b>{budget_label(t)}</b> f l’Mghrib</p><h2>{e(P[t['product']]['name'])}</h2>
  <div class="rt">{stars(P[t['product']].get('level', 0))}</div><p class="why">{e(P[t['product']]['why'])}</p>
  <p class="pp">men<b>{dh(best(t['product']))}</b>f {e(P[t['product']]['offers'][0]['shop'])}</p>
  <a class="btn navy" href="{purl(t['product'])}">Chouf les prix f {shops_word(P[t['product']]['stores_in_stock'])}</a></div></article>""" for t in tiers_c)
    chips = "".join(f'<button class="chip" type="button" data-f="{f}" aria-pressed="false">{e(l)}</button>' for f, l in c["chips"])
    blist = f"""<section class="blist" id="blist" data-row data-noun="{e(nN)}" aria-labelledby="blh">
  <div class="row-h"><h2 id="blh">Kol {n1} li t9der tchri b <span class="blb">{num(c['vt'][hi_c]["id"])} DH</span> <small class="blc"></small></h2>
  <div class="bltools"><div class="chips" role="group" aria-label="Filtres">{chips}</div>
  <label class="blsl">Rttab<select class="blsort"><option value="lv">Ahsan niveau</option><option value="pa">Ar5es l9dam</option><option value="pd">Aghla l9dam</option></select></label></div></div>
  <div class="bgrid">{"".join(card(k) for k in keys_all)}</div>
  <p class="blnone" hidden>Ma kayn 7ta {n1} b had l filtres f had l budget. <button class="qagain blreset" type="button">7iyed l filtres</button></p>
</section>"""
    budgets_q = "".join(f'<button type="button" data-v="{t["id"]}">{num(t["id"])} DH</button>' for t in tiers_c)
    steps = "".join(f'<div class="qstep" data-q="{q}" hidden><p>{e(lab)}</p><div class="qopts">'
                    + "".join(f'<button type="button" data-v="{v}">{e(l)}</button>' for v, l in opts) + '</div></div>'
                    for q, lab, opts in c["quiz"])
    quiz = f"""<section class="mid quiz" id="quiz" aria-labelledby="qz" hidden>
  <h2 id="qz">Ma3reftich chno tkhtar? Jaweb 3la {1 + len(c['quiz'])} ass2ila</h2>
  <div class="qstep" data-q="b"><p>Ch7al l budget dyalek?</p><div class="qopts">{budgets_q}</div></div>{steps}
  <div class="qout" hidden></div>
  <button class="qagain" type="button" hidden>3awed mn lowel</button>
</section>"""
    rails = ""
    for title_r, tg in c["rails"]:
        ks = sorted([k for k in keys_all if tg in ctags(P[k])], key=lambda k: (-P[k].get("level", 0), best(k)))[:16]
        if len(ks) >= 3:
            rails += rail(title_r, ks, "r-" + tg)
    cheap = [k for k in keys_all if best(k) <= c["cheap"]]
    rails += rail(f"Budget sghir: ta7t {num(c['cheap'])} DH", cheap, "sghir")
    top_keys = [t["product"] for t in tiers_c]
    ld_items = [{"@type": "ListItem", "position": i, "url": f"{SITE_URL}{purl(k)}", "name": P[k]["name"]} for i, k in enumerate(top_keys, 1)]
    title = f"Top {n} {nN} gaming l kol budget f l’Mghrib (2026) | Setup Motafar" if c["id"] != "tapis" else f"Top {n} tapis de souris l kol budget f l’Mghrib (2026) | Setup Motafar"
    noun_g = "tapis de souris" if c["id"] == "tapis" else f"{nN} gaming"
    desc = f"Top {n} {noun_g} men {lo_c} 7tal {num(hi_p)} DH. Compari les prix dyal {d['stores_checked']} boutique marocaine w chouf fin kayn f stock."
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Top {n} {noun_g} f l’Mghrib", "itemListElement": ld_items}
    h1 = f"Ahsan {noun_g} l kol budget f l’Mghrib"
    vote = ""
    if c["id"] == "souris" and d.get("vote"):
        vote_btns = "".join(f'<button type="button" data-v="{e(v["id"])}" data-l="{e(v["label"])}">{e(v["label"])}</button>' for v in d["vote"])
        soon = "".join(f'<li><span>{I.get(x["id"], "")}</span>{e(x["name"])}<em>9rib</em></li>' for x in coming)
        vote = f"""<section class="mid vote" id="vote" aria-labelledby="vt">
  <h2 id="vt">Chno nzidou mn b3d? Vote 3la li bghiti l2wel</h2>
  {'<ul class="soon">' + soon + '</ul>' if soon else ''}
  <div class="opts">{vote_btns}</div>
  <div class="vres" hidden></div>
</section>"""
    games_html = ""
    if c["id"] == "souris":
        def _w(p):
            m = re.search(r"\d+", p.get("weight") or "")
            return int(m.group()) if m else 90
        GP = {"tac": ("Valorant", "CS2"), "br": ("Fortnite", "Warzone", "Apex Legends", "PUBG"),
              "moba": ("League of Legends", "Dota 2"), "mmo": ("World of Warcraft", "Lost Ark"), "cas": ("Minecraft", "GTA V")}
        gdata = {}
        for prof in GP:
            rows = []
            for k in c["keys"]:
                p = P[k]; w = _w(p); u = p.get("uses", []); bt = int(p.get("buttons") or 5); lv = p.get("level", 0)
                hz8 = "8000" in (p.get("hz") or ""); wl = p.get("wireless"); ergo = "rgonom" in (p.get("shape") or "")
                if prof == "tac":
                    sc = 3 * ("FPS" in u) + (2 if w <= 60 else 1 if w <= 75 else -2 if w > 95 else 0) + .5 * hz8 + .5 * lv
                    why = f"{w} g, khfifa w mzyana l aim" + (", 8000 Hz" if hz8 else "") + ("" if "FPS" in u else ". Machi m5douma l FPS")
                elif prof == "br":
                    sc = 3 * ("FPS" in u) + 1 * bool(wl) + (1 if w <= 70 else -1 if w > 100 else 0) + .5 * lv
                    why = ("Bla khit" if wl else "B lkhit") + f", {w} g: mzyana l les longues parties"
                elif prof == "moba":
                    sc = (1 if bt >= 6 else 0) + (1 if 55 <= w <= 95 else 0) + ergo + .4 * lv + .5 * ("Débutant" in u)
                    why = f"{bt} boutons" + (", chkel ergonomique mri7" if ergo else ", chkel mri7 l sa3at") 
                elif prof == "mmo":
                    sc = 4 * ("MMO" in u) + (2 if bt >= 8 else 0) + .4 * lv
                    why = f"{bt} boutons l les sorts w les macros"
                else:
                    sc = 2 * ("Débutant" in u) + .4 * lv + .5 * bool(wl)
                    why = ("Bla khit" if wl else "B lkhit") + ", s7i7a w bla prise de tête"
                rows.append((sc, -p["offers"][0]["price"], k, why))
            rows.sort(reverse=True)
            gdata[prof] = [[k, why, round(sc, 1)] for sc, _, k, why in rows]
        gitems = {k: {"n": P[k]["name"], "b": P[k].get("brand", ""), "L": (lambda m: float(m.group().replace(",", ".")) if m else 0)(re.search(r"\d+(?:,\d+)?", P[k].get("dims") or "")), "lv": P[k].get("level", 0), "p": P[k]["offers"][0]["price"], "u": purl(k), "i": img_src(k).replace(f"/{k}.webp", f"/{k}-s.webp") if (ROOT / "assets" / "img" / f"{k}-s.webp").exists() else img_src(k)} for k in c["keys"]}
        gbtn = "".join(f'<button type="button" data-g="{prof}"{" aria-pressed=\"true\"" if g == "Valorant" else " aria-pressed=\"false\""}>{g}</button>' for prof, gs in GP.items() for g in gs)
        bbtn = "".join(f'<button type="button" data-b="{b}" aria-pressed="{"true" if b == 500 else "false"}">{lab}</button>' for b, lab in ((300, "ta 300 DH"), (500, "ta 500 DH"), (800, "ta 800 DH"), (1200, "ta 1 200 DH"), (99999, "Kolchi")))
        games_html = f"""<section class="mid games" id="games" aria-labelledby="gmh">
  <h2 id="gmh">Chno katl3ab? Ngolo lik ahsan souris l lo3ba dyalek</h2>
  <div class="gsel"><p>Lo3ba</p><div class="gchips gg">{gbtn}</div><p>Budget</p><div class="gchips gb">{bbtn}</div></div>
  <div class="gout" aria-live="polite"></div>
  <p class="gpro"><a href="pros.html">Chouf chno kaykhdmo les pros f Valorant w CS2 →</a></p>
</section>
<section class="mid hand" id="hand" aria-labelledby="hdh">
  <h2 id="hdh">Ch7al kbira yeddek? Ngolo lik ch7al khass tkon souris</h2>
  <div class="hgrid">
    <div class="hin">
      <label for="hl">Tol l yedd <small>men ras sbe3 lwosti 7ta l m3sem</small></label>
      <div class="hrow"><input id="hl" type="range" min="14" max="23" step="0.5" value="18.5"><output id="hlv">18,5 cm</output></div>
      <p class="hq">Kifach kat9bed souris?</p>
      <div class="gchips hg"><button type="button" data-k="palm" aria-pressed="true">Palm: yeddi kamla 3liha</button><button type="button" data-k="claw" aria-pressed="false">Claw: sbab3i m9wsin</button><button type="button" data-k="tip" aria-pressed="false">Fingertip: ghir b sbab3</button></div>
      <p class="hres" aria-live="polite"></p>
    </div>
    <div class="hout gcards1"></div>
  </div>
  <p class="hnote">Règle ta9ribiya: tol souris ~60–67% mn tol l yedd f palm, ~55–62% f claw w ~50–57% f fingertip. Ahsan 7aja: jreb souris f magasin ila 9derti.</p>
</section>
<script type="application/json" id="gamedata">{json.dumps({"r": gdata, "i": gitems}, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>"""
    faq_html, faq_ld = "", ""
    if c["id"] == "souris":
        tp = [(t, t["product"]) for t in c["tiers"]]
        wl = [k for k in c["keys"] if P[k].get("wireless")]
        mid = next((k for t, k in tp if t["id"] == "400"), tp[len(tp) // 2][1])
        qa = [
            (f"Chno hiya ahsan souris gaming f l’Mghrib?",
             "Kat3t9ed 3la budget dyalek. Hadi ahsan wa7da f kol budget: " + "; ".join(f"ta {num(int(t['id']))} DH: {P[k]['name']} ({num(best(k))} DH)" for t, k in tp) + ".",
             "<ul>" + "".join(f'<li><a href="{c["dir"]}/{k}.html">{e(P[k]["name"])}</a><span>ta {num(int(t["id"]))} DH</span><b>{num(best(k))} DH</b></li>' for t, k in tp) + "</ul>"),
            ("Ch7al kayswa souris gaming mzyana?",
             f"F l’Mghrib kayna men {num(best(c['keys'][0]))} DH 7tal {num(best(c['keys'][-1]))} DH. Ila bghiti wa7da mzyana l gaming bla ma tkhser bzaf, {P[mid]['name']} kayna b {num(best(mid))} DH.", None),
            ("Fin nchri souris gaming b ar5es prix f l’Mghrib?",
             f"Kan9arno les prix dyal {d['stores_checked']} boutique marocaine w kanwerriwk ghir les offres li f stock. F page dyal kol souris, l boutique l2ewla hiya l ar5es.", None),
            ("Souris b lkhit wla bla khit?",
             "B lkhit rkhisa w ma kat7tajch tcharjiha." + (f" Bla khit katbda men {num(best(wl[0]))} DH ({P[wl[0]]['name']}) w kat3tik l7orriya f l bureau bla khit ytchebbek." if wl else ""), None),
            ("Wach had les prix m7ddthin?",
             f"Les prix kaytcheckaw kol nhar automatiquement (akher check: {d['checked_label']}). L prix y9der ytbddel f boutique, chouf l prix f site dyal boutique 9bel ma tchri.", None),
        ]
        faq_html = '<section class="faq" aria-labelledby="fq"><h2 id="fq">So2alat li katsowlo bzaf</h2><div class="fql">' + "".join(
            f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><div class="fqa">{h or "<p>" + e(a) + "</p>"}</div></details>' for i, (q, a, h) in enumerate(qa)) + "</div></section>"
        fld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, h in qa]}
        faq_ld = '<script type="application/ld+json">' + json.dumps(fld, ensure_ascii=False).replace("</", "<\\/") + '</script>'
    others = "".join(f'<a class="xcat" href="{x["url"]}"><span>{I.get(x["id"], I["mouse"] if x["id"] == "souris" else "")}</span><b>{e(x["title"])}</b><small>Top {len(x["tiers"])} l kol budget</small></a>'
                     for x in CATS if x["id"] != c["id"])
    page = f"""{head(title, desc, extra=og_tags(h1, desc, c['page']))}
{header(active=c['id'])}
<main class="wrap">
<section class="banner c-{c['id']}" aria-labelledby="bh">
  <span class="bstk" aria-hidden="true">Prix<b>2026</b></span>
  <div class="bl"><h1 id="bh">{h1}</h1>
  <p class="lead"><span>Golina ch7al 3andek</span><i aria-hidden="true">→</i><span>Ngolo lik ahsan {n1}</span><i aria-hidden="true">→</i><span>W fin kayn ar5es</span></p>
  <p class="bq" id="bq1"><span>1</span>Khtar budget dyalek</p>
  <div class="bbud" role="group" aria-labelledby="bq1">{hbud}</div>
  <ul class="bstats"><li><b>{lo_c}–{num(hi_p)}</b>DH, men l ar5es l ghla</li></ul></div>
  <div class="br"><p class="bq"><span>2</span>{art} ahsan {n1} li t9der tchri b had l budget</p>
  <div class="bres" aria-live="polite">{picks}</div></div>
</section>
{blist}
{rail(f"Top {n} {c['short']}", top_keys, "top", '<a class="lnk" href="#quiz">Ma3reftich chno tkhtar?</a>')}
{games_html}
{quiz}
{rails}
{'<section class="xcats" aria-labelledby="xc"><h2 id="xc">Kmmel setup dyalek</h2><div class="xgrid">' + others + '</div></section>' if others else ''}
<section class="news"><h2>Ahsan gear, les prix w la liste jaya: kolchi f Instagram</h2><a class="btn ghost" href="{IG_URL}" {EXT}>{I['ig']} Follow @{e(IG)}</a></section>
<p class="nores" hidden>Ma l9ina walo b had l b7at. <button class="qagain freset" type="button">Chouf kolchi</button></p>
{vote}
{faq_html}
<section class="about" aria-labelledby="ab">
  <h2 id="ab">Setup Motafar: ahsan gear gaming b ar5es prix f l’Mghrib</h2>
  <ul>
    <li><span>{I['shop']}</span><div><b>{d['stores_checked']} boutique marocaine</b><p>Kan9arno les prix dyal {d['stores_checked']} boutique marocaine, w kanwerriwk ghir les offres li f stock. Prix checkina <span class="ago">{e(d['checked_label'])}</span>.</p></div></li>
    <li><span>{I['ban']}</span><div><b>Bla liens sponsorisés</b><p>7ta boutique ma kat5elless bach tban hna. Kol {n1} tkhtar 7it {'hiya ahsan wa7da' if c['fem'] else 'howa ahsan wa7ed'} f budget dyalo, machi 7it chi wa7ed dfe3.</p></div></li>
    <li><span><img src="{e(C['avatar'])}" alt="" width="56" height="56" referrerpolicy="no-referrer"></span><div><b>Mol Chi: {e(C['name'])}</b>
      <div class="aa"><a class="btn sm" href="{IG_URL}" {EXT}>{I['ig']} Follow @{e(IG)}</a><a class="btn ghost sm" href="{e(C['youtube'])}" {EXT}>YouTube</a><a class="btn ghost sm" href="{DISCORD}" {EXT}>Discord</a><a class="btn ghost sm" href="{WA_URL}" {EXT}>Sift l s7abek</a></div></div></li>
  </ul>
</section>
</main>
<div class="cmpbar" role="region" aria-label="Compari" data-n1="{e(n1)}"><span class="cnt">Khtar {n1} akhor</span><button class="btn sm go" type="button" disabled>Compari</button><button class="x" type="button" aria-label="Annuler">✕</button></div>
<dialog aria-label="Comparaison"><div class="dlg-h"><h3>Comparaison</h3><button class="btn ghost sm close" type="button">Sedd</button></div><div class="dlg-b"></div></dialog>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
{faq_ld}
<script type="application/json" id="cmpdata">{json.dumps(cmp_data(c), ensure_ascii=False).replace('</', '<\\/')}</script>
{footer()}"""
    (ROOT / (c["page"] or "index.html")).write_text(page, encoding="utf-8")


def checked_day(o):
    y, m, dd = (o.get("checked") or d.get("prices_from", "2026-12-06")).split("-")
    return f"{int(dd)}/{int(m)}"


def offer_row(o, k, first):
    trusted = f'<span class="trusted">{I["check"]}Boutique kanti9 fiha</span>' if o.get("domain") in TRUSTED else ""
    cheap = '<small>Ar5es prix</small>' if first else ""
    cities = " ".join(sorted({REGION.get(x, x) for x in SHOP_INFO.get(o["shop"], {}).get("c", [])}))
    return f"""<div class="offer" data-city="{e(cities)}">
  <div><div class="sn">{e(o['shop'])}</div>{trusted}{shop_tags(o['shop'])}</div>
  <div class="st"><span class="dot"></span>F stock<small class="ck">Prix dyal {checked_day(o)}</small></div>
  <div class="pr">{dh(o['price'])}{cheap}</div>
  <a class="btn{'' if first else ' ghost'}" href="{e(out_url(o))}" target="_blank" rel="nofollow noopener" data-shop="{e(o['shop'])}" data-p="{k}">{e(o['shop'])}</a>
</div>"""


def build_product(c, i, k):
    R = "../"
    keys_all = c["keys"]
    t = c["vt"][k]
    p = P[k]
    o = p["offers"]
    n1 = c["n1"]
    bl = budget_label(t)
    rows = [offer_row(x, k, j == 0) for j, x in enumerate(o)]
    table = "".join(rows[:6])
    if len(rows) > 6:
        table += f'<details class="moreoffers"><summary>Chouf {len(rows) - 6} boutiques khrin</summary>{"".join(rows[6:])}</details>'
    backup = ""
    if t.get("backup") and P.get(t["backup"], {}).get("offers"):
        b = P[t["backup"]]
        bo = b["offers"][0]
        backup = (f'<p class="backup">Khtiyar akhor {bl}: <a class="lnk" href="{e(out_url(bo))}" target="_blank" '
                  f'rel="nofollow noopener" data-shop="{e(bo["shop"])}" data-p="{t["backup"]}">{e(b["name"])}</a>, {dh(bo["price"])} f {e(bo["shop"])}.</p>')
    cpage = R + c["page"]
    cmplinks = "".join(f'<a class="btn ghost sm" href="{cpage}#cmp={k},{keys_all[j]}">Compari m3a {e(P[keys_all[j]]["name"])}</a>'
                       for j in (i - 1, i + 1) if 0 <= j < len(keys_all))
    more_note = f" Kayn f {p['stores_in_stock']} boutiques, hna {len(o)} li ar5es." if p["stores_in_stock"] > len(o) else ""
    hi_p = max(x["price"] for x in o)
    ptitle = f"{p['name']}: prix f l’Mghrib men {o[0]['price']} DH | Setup Motafar"
    pdesc = f"{p['name']} men {o[0]['price']} DH f {shops_word(p['stores_in_stock'])} marocaines. {p['why']}"
    pld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": p["why"],
           "image": SITE_URL + img_src(k) if img_src(k).startswith("assets/") else img_src(k),
           "brand": {"@type": "Brand", "name": p.get("brand", p.get("brand_key", ""))},
           "offers": {"@type": "AggregateOffer", "priceCurrency": "MAD", "lowPrice": o[0]["price"],
                      "highPrice": hi_p, "offerCount": len(o), "availability": "https://schema.org/InStock"}}
    wa_p = "https://wa.me/?text=" + urllib.parse.quote(f"{p['name']} men {o[0]['price']} DH f l’Mghrib 👇 {SITE_URL}{purl(k)}?r=whatsapp")
    alts = "".join(card(x, R) for x in keys_all[max(0, i - 6):i + 7] if x != k)
    page = f"""{head(ptitle, pdesc, R, og_tags(p['name'] + ' men ' + dh(o[0]['price']), pdesc, purl(k)))}
{header(R, active=c['id'], link_active=True)}
<main class="wrap">
<p class="crumbs"><a href="{R}">Accueil</a><i>/</i><a href="{cpage}#top">{e(c['short'])}</a><i>/</i><b>{e(p['name'])}</b></p>
<div class="ptop pgrid">
  <div class="gal">{img(k, R, eager=True, size=640)}</div>
  <div class="pinfo">
    <span class="tagy">Ahsan {n1} {bl}</span>
    <h1>{e(p['name'])}</h1>
    <div class="rt">{stars(p.get('level', 0))}</div>
    <p class="why">{e(p['why'])}</p>
    <dl class="specs">{''.join(f'<div><dt>{a}</dt><dd>{e(str(b))}</dd></div>' for a, b in sp_top(p))}</dl>
  </div>
  <aside class="pbox">
    <span class="lbl">Ar5es prix</span>
    <span class="big num">{dh(o[0]['price'])}</span>
    <span class="at">f <b>{e(o[0]['shop'])}</b>{(', l prix kaywslo ' + dh(hi_p)) if hi_p > o[0]['price'] else ''}</span>
    <a class="btn" href="{e(out_url(o[0]))}" target="_blank" rel="nofollow noopener" data-shop="{e(o[0]['shop'])}" data-p="{k}">{e(o[0]['shop'])}</a>
    <a class="lnk" href="#offres" style="justify-self:center;font-size:14.5px">Chouf les prix f {shops_word(len(o))}</a>
    <div class="meta"><span class="ok"><span class="dot"></span>F stock f {shops_word(p['stores_in_stock'])}</span><span>Prix checkina <span class="ago">{e(d['checked_label'])}</span></span><a href="{wa_p}" {EXT}>Sift l s7abek f WhatsApp</a></div>
  </aside>
</div>
<div class="pbar"><div class="wrap">{img(k, R, size=76)}<span class="nm">{e(p['name'])}</span><span class="pr">{dh(o[0]['price'])}</span><a class="btn sm" href="#offres">Chouf les prix</a></div></div>
<section class="sec" id="offres">
  <div class="sec-h"><h2>Les prix f {shops_word(len(o))}</h2><p>Men ar5es l aghla, ghir li f stock.</p></div>
  <div class="cityf"><label for="cty">Fin sakn?</label><select id="cty"><option value="">Kolchi (livraison l ga3 l’Mghrib)</option>{''.join(f'<option value="{c_}">{CITY_NOTE.get(c_, c_)}</option>' for c_ in CITIES)}</select><span class="cityr" aria-live="polite"></span></div>
  <div class="offers">
    <div class="ohead"><span>Boutique</span><span>Stock</span><span>Prix</span><span></span></div>
    {table}
  </div>
  <p class="note2">Prix dyal {e(d['checked_label'])}.{more_note} Chouf l prix w stock f site dyal l boutique 9bel ma techri. <a href="{R}boutiques.html">Livraison w paiement dyal kol boutique</a>.</p>
</section>
<section class="sec pchk" id="pchk" data-min="{o[0]['price']}" data-max="{o[-1]['price']}" data-shop="{e(o[0]['shop'])}" data-name="{e(p['name'])}">
  <div class="sec-h"><h2>Wach had l prix mzyan?</h2><p>L9iti {e(p['name'])} f Marketplace, Instagram wla 3and chi boutique? Kteb l prix w ngolo lik.</p></div>
  <div class="pck"><input id="pcin" type="number" inputmode="numeric" min="1" placeholder="Prix b DH"><span>DH</span></div>
  <p class="pcout" aria-live="polite"></p>
</section>
<section class="cols sec">
  <div id="avis"><h2>Wach {'tnasbek' if c['fem'] else 'ynasbek'}?</h2>
    <div class="pickif"><p>{'Khoudha' if c['fem'] else 'Khoudo'} ila:</p><ul>{''.join(f'<li>{e(x)}</li>' for x in p.get('pick_if', []))}</ul></div>
    <ul class="pc">{''.join(f'<li class="pro">{e(x)}</li>' for x in p['pros'])}{''.join(f'<li class="con">{e(x)}</li>' for x in p['cons'])}</ul>
    <div class="dsc"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" stroke="none" d="M19.3 5.3A16.7 16.7 0 0 0 15.2 4l-.5 1.1a15.5 15.5 0 0 0-5.4 0L8.8 4a16.6 16.6 0 0 0-4.1 1.3C2.1 9.2 1.4 13 1.7 16.7a16.8 16.8 0 0 0 5.1 2.6l1.1-1.8c-.6-.2-1.2-.5-1.7-.9l.4-.3a11.9 11.9 0 0 0 10.4 0l.4.3c-.5.4-1.1.7-1.7.9l1.1 1.8a16.7 16.7 0 0 0 5.1-2.6c.4-4.3-.7-8.1-2.6-11.4ZM8.7 14.4c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2Zm6.6 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2Z"/></svg><p><b>3andek so2al 3la {e(p['name'])}?</b>Sowel l community f Discord, kayn chi wa7ed 3ando nafs souris.</p><a class="btn sm" href="{DISCORD}" {EXT}>Dkhol l Discord</a></div>
  </div>
  <div id="fiche"><h2>Fiche technique</h2>
    <table class="tbl"><tbody>{''.join(f'<tr><th>{a}</th><td>{e(str(b))}</td></tr>' for a, b in sp_full(p))}</tbody></table></div>
</section>
<section class="sec" id="autres">
  <div class="sec-h"><h2>Khtiyarat khrin</h2><p>Ahsan {c['nN']} f kol budget.</p></div>
  <div class="rail-w"><button class="arr prev" type="button" aria-label="Lor">{I['chev']}</button><div class="rail">{alts}</div><button class="arr next" type="button" aria-label="Zid">{I['chev']}</button></div>
  <div class="linkrow">{cmplinks}</div>
  {backup}
</section>
</main>
<script type="application/ld+json">{json.dumps(pld, ensure_ascii=False).replace('</', '<\\/')}</script>
{footer(R)}"""
    (ROOT / c["dir"]).mkdir(exist_ok=True)
    (ROOT / c["dir"] / f"{k}.html").write_text(page, encoding="utf-8")


STUB = """<!doctype html><html lang="fr-MA"><head><meta charset="utf-8"><title>9rib | Setup Motafar</title><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={u}"><link rel="canonical" href="{c}"></head><body><p>9rib. <a href="{u}">Rje3 l Setup Motafar</a></p></body></html>"""
for c in LOCKED:
    if c["page"]:
        (ROOT / c["page"]).write_text(STUB.format(u="./", c=SITE_URL), encoding="utf-8")
    (ROOT / c["dir"]).mkdir(exist_ok=True)
    for k in c["keys"]:
        (ROOT / c["dir"] / f"{k}.html").write_text(STUB.format(u="../", c=SITE_URL), encoding="utf-8")
for c in CATS:
    build_cat(c)
    for i, k in enumerate(c["keys"]):
        build_product(c, i, k)
CAT = CATS[0]["keys"]


# ---------- small pages ----------
# ---------- setup kamel: the best full setup for each total budget ----------
SET_W = {"souris": 1.3, "clavier": 1.0, "casque": 1.0, "tapis": 0.5, "ecran": 1.4}
SET_B = [1000, 1500, 2000, 2500, 3000, 3500, 4000, 5000, 6000, 8000]
SET_ORDER = ["ecran", "souris", "clavier", "casque", "tapis"]


def best_setup(budget, cats_ids):
    # knapsack over the categories in 10 DH steps: pick one item per category, most weighted niveau
    states = {0: (0.0, [])}
    for cid in cats_ids:
        items = [k for k in CAT_OF[cid]["keys"]]
        nxt = {}
        for cost, (score, chosen) in states.items():
            for k in items:
                c2 = cost + -(-best(k) // 10)
                if c2 * 10 > budget:
                    continue
                s2 = score + SET_W[cid] * P[k].get("level", 0)
                if c2 not in nxt or s2 > nxt[c2][0] + 1e-9:
                    nxt[c2] = (s2, chosen + [k])
        # keep, for each cost, only states better than every cheaper one
        states, top = {}, -1
        for c2 in sorted(nxt):
            if nxt[c2][0] > top + 1e-9:
                states[c2] = nxt[c2]
                top = nxt[c2][0]
    if not states:
        return None
    return max(states.values(), key=lambda v: v[0])[1]


SETUP_CATS = [c for c in SET_ORDER if c in CAT_OF and CAT_OF[c].get("keys")]
setups = []
for withscreen in (False, True):
    ids = [c for c in SETUP_CATS if withscreen or c != "ecran"]
    for b in SET_B:
        ks = best_setup(b, ids)
        if ks:
            setups.append({"b": b, "s": withscreen, "keys": ks, "total": sum(best(k) for k in ks)})


def setup_block(st, on):
    items = "".join(f"""<a class="sitem" href="{purl(k)}">{img(k, size=200)}<div><small>{e(CAT_OF[P[k]['cat'] if P[k].get('cat') in CAT_OF else 'souris']['title'])}</small><b>{e(P[k]['name'])}</b>
  <div class="rt">{stars(P[k].get('level', 0))}</div><span class="sp">{dh(best(k))} <em>f {e(P[k]['offers'][0]['shop'])}</em></span></div></a>""" for k in st["keys"])
    return (f'<article class="setup" data-b="{st["b"]}" data-s="{1 if st["s"] else 0}"{"" if on else " hidden"}>'
            f'<div class="sgrid">{items}</div><p class="stot">Total: <b>{dh(st["total"])}</b> <span>Men l ar5es boutique l kol 9et3a.'
            + (f' Kayb9a lik {dh(st["b"] - st["total"])}: ma kayn 7ta setup a7san b had l budget.' if st["b"] - st["total"] > 0.25 * st["b"] else "")
            + '</span></p></article>')


if not SETUP_LIVE:
    (ROOT / "setup.html").write_text(STUB.format(u="./", c=SITE_URL), encoding="utf-8")
if SETUP_LIVE and setups:
    b0 = 2000
    sb = "".join(f'<button type="button" class="hb{" on" if b == b0 else ""}" data-b="{b}" aria-pressed="{"true" if b == b0 else "false"}">{num(b)} DH</button>' for b in SET_B)
    blocks = "".join(setup_block(st, st["b"] == b0 and not st["s"]) for st in setups)
    stitle = "Setup gaming kamel l kol budget f l’Mghrib (2026) | Setup Motafar"
    sdesc = "3tina l budget dyalek: ngolo lik ahsan souris, clavier, casque, tapis (w écran) li yjiw f dak l budget, b ar5es prix f les boutiques marocaines."
    setup_page = f"""{head(stitle, sdesc, extra=og_tags('Setup gaming kamel l kol budget f l’Mghrib', sdesc, 'setup.html'))}
{header(active='setup')}
<main class="wrap">
<section class="banner c-setup" aria-labelledby="bh">
  <div class="bl"><h1 id="bh">Setup gaming kamel l kol budget f l’Mghrib</h1>
  <p class="lead"><span>Golina ch7al 3andek</span><i aria-hidden="true">→</i><span>Nkhtaro lik setup kamel</span><i aria-hidden="true">→</i><span>B ar5es prix</span></p>
  <p class="bq" id="sq1"><span>1</span>Ch7al 3andek l setup kamel?</p>
  <div class="bbud" role="group" aria-labelledby="sq1">{sb}</div>
  <div class="stog" role="group" aria-label="Écran"><button type="button" class="on" data-s="0" aria-pressed="true">Bla écran</button><button type="button" data-s="1" aria-pressed="false">M3a écran</button></div></div>
  <div class="br"><p class="bq"><span>2</span>Hada ahsan setup b had l budget</p>
  <div class="sres" aria-live="polite">{blocks}<p class="snone" hidden>Had l budget sghir 3la setup m3a écran. Khtar budget kbar wla "Bla écran".</p></div></div>
</section>
<section class="about" aria-labelledby="sh">
  <h2 id="sh">Kifach kankhtaro setup?</h2>
  <ul>
    <li><span>{I['setup']}</span><div><b>Ahsan niveau f l budget kamel</b><p>Kanjarbo kol combinaison dyal souris, clavier, casque w tapis (w écran ila bghiti), w kankhtaro li 3andha ahsan niveau f l majmou3 bla ma tfout l budget. Souris w écran kay7esbo ktar.</p></div></li>
    <li><span>{I['shop']}</span><div><b>Ar5es prix l kol 9et3a</b><p>L prix dyal kol 9et3a howa l ar5es f {d['stores_checked']} boutique marocaine, ghir li f stock. Prix checkina <span class="ago">{e(d['checked_label'])}</span>.</p></div></li>
  </ul>
</section>
</main>
{footer()}"""
    (ROOT / "setup.html").write_text(setup_page, encoding="utf-8")

privacy = f"""{head("Confidentialité | Setup Motafar", noindex=True)}
{header(active='')}
<main class="wrap prose">
<h1>Confidentialité</h1>
<p>Had site ma fih la cookies, la publicité, w ma kaytlob mennek 7ta information (la smiya, la email).</p>
<p><b>Hébergement:</b> site héberger 3and GitHub Pages (GitHub, Inc.). Bhal ay hébergeur, GitHub kaysajel l adresse IP dyal les visiteurs bach ykhdem service w y7mih. <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="nofollow noopener">Politique dyal GitHub</a>.</p>
<p><b>Statistiques:</b> kankhdmo b Cloudflare Web Analytics bach n3erfo ch7al men wa7d dkhel l site. Bla cookies, w ma kayt3e9belch 3lik men site l site. <a href="https://www.cloudflare.com/fr-fr/privacypolicy/" target="_blank" rel="nofollow noopener">Politique dyal Cloudflare</a>.</p>
<p><b>Vote w clicks:</b> mli katvoti, kansajlo l khtiyar dyalek w wa7d l numéro 3chwa2i li kaytsajel f l navigateur dyalek (bach ma tvotich jouj merrat). L adresse IP katt7wel l code ma kayt9rach (hash) w kankhdmo biha ghir bach nw9fo l spam; ma kansajlouhach kif ma hiya. Mli katclicki 3la boutique, kan7esbo l click (souris + boutique) bla ma n3erfo chkoun nta. Had les données kaytsajlo 3and Cloudflare.</p>
<p><b>Tsawer:</b> tswira dyal ForZe Oussama katchargaw men YouTube (Google).</p>
<p>Les boutons dyal les boutiques, Instagram w WhatsApp kaydiwk l les sites dyalhom. Temma, les règles dyalhom homa li kaytab9o.</p>
<p>3andek chi so2al? Kteb l <a href="{IG_URL}" target="_blank" rel="noopener">@{e(IG)}</a> f Instagram.</p>
</main>
{footer()}"""
(ROOT / "confidentialite.html").write_text(privacy, encoding="utf-8")

notfound = f"""{head("Page ma kaynach | Setup Motafar", root="/", noindex=True)}
{header("/", active='')}
<main class="wrap prose" style="text-align:center;min-height:50vh">
<h1>Had la page ma kaynach</h1><p><a class="btn" href="/">Chouf ahsan souris l kol budget</a></p>
</main>
{footer("/")}"""
(ROOT / "404.html").write_text(notfound, encoding="utf-8")

stats = f"""{head("Stats | Setup Motafar", noindex=True)}
{header(active='')}
<main class="wrap prose">
<h1>Stats dyal l site</h1>
<p>Visites, pages w pays: f Cloudflare, Web Analytics. Hna: clicks, votes w Reels.</p>
<form id="f" style="display:flex;gap:8px;margin:0 0 18px"><input id="k" type="password" placeholder="Stats key" style="flex:1;padding:10px;border-radius:8px;border:1px solid var(--line)"><button class="btn">Chouf</button></form>
<div id="o"></div></main>
<script>
var API={json.dumps(API)},o=document.getElementById('o'),k=document.getElementById('k');
try{{k.value=localStorage.getItem('sm_key')||''}}catch(e){{}}
function t(title,rows,a,b){{return '<h3 style="margin:18px 0 6px">'+title+'</h3><table class="tbl"><tbody>'+(rows.length?rows.map(function(r){{return '<tr><td>'+(r[a]||'(bla tag)')+'</td><td><b>'+r[b]+'</b></td></tr>'}}).join(''):'<tr><td>Walo ba9i</td></tr>')+'</tbody></table>'}}
function go(e){{if(e)e.preventDefault();try{{localStorage.setItem('sm_key',k.value)}}catch(x){{}}
fetch(API+'/stats?key='+encodeURIComponent(k.value)).then(function(r){{return r.json()}}).then(function(s){{if(s.error){{o.textContent='Key ghalta.';return}}
var v=Object.keys(s.votes).map(function(x){{return {{c:x,n:s.votes[x]}}}}).sort(function(a,b){{return b.n-a.n}});
o.innerHTML=t('Votes',v,'c','n')+t('Clicks 3la kol souris',s.clicksByProduct,'p','n')+t('Clicks 3la kol boutique',s.clicksByShop,'s','n')+t('Visites men kol Reel / lien',s.visitsByTag,'r','n')+t('Clicks men kol Reel / lien',s.clicksByTag,'r','n')+t('Clicks kol nhar',s.clicksByDay,'day','n')}}).catch(function(){{o.textContent='Ma9dernach nchargiw.'}})}}
document.getElementById('f').addEventListener('submit',go);if(k.value)go();
</script>
{footer(scripts=False)}"""
(ROOT / "stats.html").write_text(stats, encoding="utf-8")

PRO_DATE = "19 décembre 2026"
PRO = [("Valorant", 709, "https://prosettings.net/guides/valorant-mouse",
        [("Razer Viper V4 Pro", 18.76, None, "v3prose"), ("Razer Viper V3 Pro", 11.71, "v3prose", None),
         ("Logitech G Pro X Superlight 2", 8.18, "sl2", None), ("Logitech G Pro X2 Superstrike", 6.77, None, "sl2"),
         ("Logitech G Pro X Superlight", 6.06, "sl1", None)]),
       ("CS2", 961, "https://prosettings.net/guides/cs2-mouse/",
        [("Logitech G Pro X Superlight 2", 17.79, "sl2", None), ("Razer DeathAdder V4 Pro", 10.82, "dav4p", None),
         ("Logitech G Pro X2 Superstrike", 8.95, None, "sl2"), ("Razer Viper V4 Pro", 8.01, None, "v3prose"),
         ("Razer Viper V3 Pro", 6.97, "v3prose", None)])]
if "souris" in CAT_OF and CAT_OF["souris"].get("live"):
    def _prow(i, nm, pct, k, alt):
        if k and P.get(k, {}).get("offers"):
            right = f'<a class="btn sm" href="{purl(k)}">Men {num(best(k))} DH</a>'
            sub = "Kayna f l’Mghrib" + (f" ({e(P[k]['name'])})" if P[k]["name"] != nm else "")
        else:
            right = f'<a class="btn ghost sm" href="{purl(alt)}">{e(P[alt]["name"])}: {num(best(alt))} DH</a>' if alt and P.get(alt, {}).get("offers") else ""
            sub = "Ma l9inahach f les boutiques marocaines. 9rib liha:"
        return (f'<li><span class="pr-n">{i}</span><div class="pr-m"><b>{e(nm)}</b><small>{sub}</small>'
                f'<span class="pr-bar"><i style="width:{pct / 20 * 100:.0f}%"></i></span></div><span class="pr-p">{str(pct).replace(".", ",")}%</span>{right}</li>')
    pro_lists = "".join(f'<div class="pro-g"><h3>{g}</h3><p class="pr-s">{n} pro analysé (prosettings.net, décembre 2026)</p><ol class="pro-l">'
                        + "".join(_prow(i + 1, *r) for i, r in enumerate(rows)) + "</ol></div>" for g, n, src, rows in PRO)
    def _pw(k):
        m = re.search(r"\d+", P[k].get("weight") or "")
        return int(m.group()) if m else 999
    light = sorted([k for k in CAT_OF["souris"]["keys"] if _pw(k) <= 61 and best(k) <= 500], key=best)[:4]
    light_html = "".join(f'<a class="xcat" href="{purl(k)}"><b>{e(P[k]["name"])}</b><small>{_pw(k)} g, {num(best(k))} DH</small></a>' for k in light)
    pros_page = f"""{head("Chno kaykhdmo les pros: souris w settings Valorant, CS2 | Setup Motafar", "Les souris li kaykhdmo biha les pros f Valorant w CS2, ch7al kaysswaw f l’Mghrib, w les settings (DPI, sensibilité) dyalhom.", extra=og_tags("Chno kaykhdmo les pros", "Les souris w les settings dyal les pros f Valorant w CS2, b les prix f l’Mghrib.", "pros.html"))}
{header(active='')}
<main class="wrap">
<section class="banner c-souris pros-h" aria-labelledby="ph"><div class="bl"><h1 id="ph">Chno kaykhdmo les pros f Valorant w CS2</h1>
<p class="lead"><span>Ahsan souris 3and les pros</span><i aria-hidden="true">→</i><span>Ch7al kaysswaw f l’Mghrib</span><i aria-hidden="true">→</i><span>W les settings dyalhom</span></p></div></section>
<section class="pro-gs">{pro_lists}</section>
<section class="xcats pros-x" aria-labelledby="lt"><h2 id="lt">Budget sghir? Les pros kaykhdmo b souris khfifa. Hadi ar5es li ta7t 61 g</h2><div class="xgrid">{light_html}</div></section>
<section class="pro-set" aria-labelledby="st"><h2 id="st">Les settings dyal les pros</h2>
<div class="pro-cards">
<div><h3>Valorant</h3><ul><li><b>800 DPI</b> w sensibilité <b>0,30 7tal 0,40</b></li><li>eDPI (DPI × sensibilité) bin <b>240 w 320</b></li><li>1000 Hz kafya</li></ul></div>
<div><h3>CS2</h3><ul><li>eDPI <b>~800</b>: 400 DPI × 2,0 wla 800 DPI × 1,0</li><li>Ness dyal les pros bin <b>704 w 960</b></li><li><b>1000 Hz</b> 3and 55% dyal les pros</li><li><b>1280×960</b> stretched 3and 57%</li></ul></div>
<div class="edpi"><h3>7seb l eDPI dyalek</h3>
<label>Lo3ba <select id="eg"><option value="v">Valorant</option><option value="c">CS2</option></select></label>
<label>DPI <input id="ed" type="number" inputmode="numeric" value="800" min="100" max="32000"></label>
<label>Sensibilité <input id="es" type="number" inputmode="decimal" value="0.35" step="0.01" min="0.01"></label>
<p class="eout" aria-live="polite"></p></div>
</div>
<p class="pr-src">Sources ({PRO_DATE}): <a href="https://prosettings.net/guides/valorant-mouse" {EXT}>prosettings.net Valorant</a>, <a href="https://prosettings.net/guides/cs2-mouse/" {EXT}>prosettings.net CS2</a>, <a href="https://turbosmurfs.gg/article/best-cs2-mouse-settings" {EXT}>turbosmurfs.gg</a>, <a href="https://pley.gg/?p=63237" {EXT}>pley.gg</a>, <a href="https://gamerhardware.org/valorant-pro-settings-sensitivity/" {EXT}>gamerhardware.org</a>. Les pros kaybdlo souris dghya: had l arqam kaytbdlo.</p>
</section>
</main>
<script>
(function(){{var g=document.getElementById('eg'),dp=document.getElementById('ed'),se=document.getElementById('es'),o=document.querySelector('.eout'),R={{v:[240,320],c:[704,960]}};
function f(){{var e=Math.round((+dp.value||0)*(+String(se.value).replace(',','.')||0)),r=R[g.value],t;
t=e<r[0]?'A9al mn ktar les pros: t9der tzid chwiya f sensibilité.':e>r[1]?'Ktar mn ktar les pros: jreb tna9es sensibilité bach t aimi mzyan.':'Nta f nafs l range dyal les pros.';
o.innerHTML='eDPI dyalek: <b>'+e+'</b>. Les pros: '+r[0]+' 7tal '+r[1]+'. '+t}}
g.addEventListener('change',function(){{if(g.value==='c'&&+se.value<0.6)se.value='1';if(g.value==='v'&&+se.value>0.9)se.value='0.35';f()}});dp.addEventListener('input',f);se.addEventListener('input',f);f()}})();
</script>
{footer()}"""
    (ROOT / "pros.html").write_text(pros_page, encoding="utf-8")

if "souris" in CAT_OF and CAT_OF["souris"].get("live"):
    _cnt, _dom, _cheap = {}, {}, {}
    for k in CAT_OF["souris"]["keys"]:
        for j, x in enumerate(P[k]["offers"]):
            _cnt[x["shop"]] = _cnt.get(x["shop"], 0) + 1; _dom[x["shop"]] = x["domain"]
            if j == 0: _cheap[x["shop"]] = _cheap.get(x["shop"], 0) + 1
    def _pay(i):
        t = [x for x, f in (("Khlles mli tweslek", "cod"), ("Carte", "card"), ("Virement", "vir")) if i.get(f)]
        return ", ".join(t) or "Chouf f site"
    def _dl(i):
        t = []
        if i.get("free") == 0: t.append("Batel")
        elif i.get("free"): t.append(f"Batel men {num(i['free'])} DH" + (f" (ta7tha {i['fee']} DH)" if i.get("fee") else ""))
        if i.get("dl"): t.append(i["dl"])
        return ", ".join(t) or "Chouf f site"
    shop_rows = "".join(
        f'<tr data-city="{e(" ".join(sorted({REGION.get(x, x) for x in SHOP_INFO.get(nm, {}).get("c", [])})))}"><td><a href="https://{_dom[nm]}" {EXT}><b>{e(nm)}</b></a>'
        + (f'<span class="trusted">{I["check"]}Kanti9 fiha</span>' if _dom[nm] in TRUSTED else "")
        + f'</td><td>{e(", ".join(SHOP_INFO.get(nm, {}).get("c", [])) or "Ghir online")}</td><td>{e(_pay(SHOP_INFO.get(nm, {})))}</td><td>{e(_dl(SHOP_INFO.get(nm, {})))}</td><td class="num">{_cnt[nm]}<small>{f" ({_cheap[nm]} l ar5es)" if _cheap.get(nm) else ""}</small></td></tr>'
        for nm in sorted(_cnt, key=lambda x: (-(_dom[x] in TRUSTED), -_cnt[x])))
    shops_page = f"""{head("Les boutiques gaming f l’Mghrib: livraison, paiement, magasins | Setup Motafar", "Livraison, paiement à la livraison w les villes dyal les magasins dyal {len(_cnt)} boutique gaming marocaine.")}
{header(active='')}
<main class="wrap">
<section class="banner c-souris pros-h" aria-labelledby="bh2"><div class="bl"><h1 id="bh2">Les boutiques: livraison, paiement w magasins</h1>
<p class="lead"><span>{len(_cnt)} boutique fihom souris f stock</span><i aria-hidden="true">→</i><span>Chkoun kaykhlles mli tweslek</span><i aria-hidden="true">→</i><span>Fin 3andhom magasin</span></p></div></section>
<section class="sec"><div class="cityf"><label for="cty2">Fin sakn?</label><select id="cty2"><option value="">Kolchi</option>{''.join(f'<option value="{c_}">{CITY_NOTE.get(c_, c_)}</option>' for c_ in CITIES)}</select></div>
<div class="tblw"><table class="tbl shops"><thead><tr><th>Boutique</th><th>Magasin</th><th>Paiement</th><th>Livraison</th><th>Souris f stock</th></tr></thead><tbody>{shop_rows}</tbody></table></div>
<p class="note2">Kolhom kaywslo l ga3 l’Mghrib. Had les infos 9rinahom f site dyal kol boutique ({PRO_DATE}). "Chouf f site" ya3ni l boutique ma ktbatch had l info f site dyalha. L prix dyal livraison w l modalités y9edro ytbdlo: t2kked 9bel ma tcommandi.</p></section>
</main>
<script>(function(){{var s=document.getElementById('cty2'),R=[].slice.call(document.querySelectorAll('.shops tbody tr'));s.addEventListener('change',function(){{var c=s.value;R.forEach(function(r){{r.hidden=!!c&&(' '+r.dataset.city+' ').indexOf(' '+c+' ')<0}})}})}})();</script>
{footer()}"""
    (ROOT / "boutiques.html").write_text(shops_page, encoding="utf-8")

    tr = sorted(d["trusted_shops"])
    fake_page = f"""{head("Kifach t3ref souris gaming original wla fake f l’Mghrib | Setup Motafar", "6 7wayej tchoufhom 9bel ma tchri souris gaming f Marketplace wla Instagram bach ma tkhdach fake.")}
{header(active='')}
<main class="wrap prose">
<h1>Kifach t3ref souris original wla fake</h1>
<p>Souris dyal Logitech, Razer w les marques m3roufin kaytzawro bzaf, khassatan f Marketplace w Instagram. Hadi 6 7wayej tchoufhom 9bel ma tkhlles.</p>
<ol class="fk">
<li><b>L prix rkhis bzaf.</b> Ila l prix a9al b ktar mn 30% mn ar5es boutique marocaine, 7di rassek. F kol page dyal souris 3andna kayn <i>Wach had l prix mzyan?</i>: kteb l prix w ngolo lik.</li>
<li><b>Chkoun li kaybi3.</b> Chri men boutique 3andha site, magasin w facture. Les boutiques li kanti9o fihom: {", ".join(e(x) for x in tr)}. <a href="boutiques.html">Chouf les boutiques kamlin</a>.</li>
<li><b>Logiciel officiel.</b> Rakkeb souris w 7ell l logiciel dyal l marque (Logitech G HUB, Razer Synapse, SteelSeries GG...). Souris original kayt3erf 3liha. Ila l logiciel ma chafhach, ghaliban machi original.</li>
<li><b>L wazn.</b> Wazen souris b mizan dyal l kouzina. F page dyal kol souris 3andna l wazn l 7a9i9i: ila kan far9 kbir, kayn mochkil.</li>
<li><b>L 3elba w l numéro de série.</b> L impression khassha tkon n9iya bla fautes. L numéro de série li ta7t souris khasso ykon nafs li f l 3elba.</li>
<li><b>Facture w garantie.</b> Talab facture fiha smiyt l boutique w l garantie. Bay3 li ma bghach y3tik facture, ma tchrich mno.</li>
</ol>
<p><a class="btn" href="./">Chouf ahsan souris l kol budget</a></p>
</main>
{footer()}"""
    (ROOT / "fake.html").write_text(fake_page, encoding="utf-8")

urls = [SITE_URL + c["page"] for c in CATS] + ([SITE_URL + "setup.html"] if SETUP_LIVE else []) + [SITE_URL + x for x in ("pros.html", "boutiques.html", "fake.html") if (ROOT / x).exists()] + [f"{SITE_URL}{purl(k)}" for c in CATS for k in c["keys"]]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{d['checked']}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
print(f"built {len(CATS)} category pages (" + ", ".join(f"{c['id']} {len(c['keys'])}" for c in CATS) + "), confidentialite.html, 404.html, stats.html, sitemap.xml, assets/site.css, assets/site.js")

# ---------- installable app: manifest + service worker ----------
(ROOT / "manifest.webmanifest").write_text(json.dumps({
    "name": "Setup Motafar", "short_name": "Setup Motafar", "lang": "fr-MA",
    "description": "Ahsan gear gaming l kol budget f l’Mghrib, b ar5es prix.",
    "start_url": "./?r=app", "scope": "./", "display": "standalone",
    "background_color": "#FFD400", "theme_color": "#151515",
    "icons": [{"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": "assets/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
    ensure_ascii=False, indent=1), encoding="utf-8")
(ROOT / "sw.js").write_text("""// pages: network first, saved copy when offline. assets: saved copy first, refreshed in the background.
var C='sm-""" + VER + """';
self.addEventListener('install',function(e){self.skipWaiting();e.waitUntil(caches.open(C).then(function(c){return c.addAll(['./','assets/site.css?v=""" + VER + """','assets/site.js?v=""" + VER + """','assets/fonts/Inter-Regular.woff','assets/fonts/Inter-SemiBold.woff','assets/icon-192.png'])}))});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!==C}).map(function(k){return caches.delete(k)}))}).then(function(){return self.clients.claim()}))});
self.addEventListener('fetch',function(e){var r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){e.respondWith(fetch(r).then(function(res){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)});return res}).catch(function(){return caches.match(r).then(function(m){return m||caches.match('./')})}));return}
 e.respondWith(caches.match(r).then(function(m){var net=fetch(r).then(function(res){if(res.ok){var cp=res.clone();caches.open(C).then(function(c){c.put(r,cp)})}return res}).catch(function(){return m});return m||net}))});
""", encoding="utf-8")
