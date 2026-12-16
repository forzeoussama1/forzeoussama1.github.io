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
API = d.get("api", "").rstrip("/")
TRUSTED = set(d["trusted_shops"])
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
    return p["img"]


def img(k, root="", eager=False, size=400):
    src = img_src(k)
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
.pick .note{border-color:#c9c9c9;color:#151515}
.pick .stars{background:linear-gradient(90deg,#2d2d2d calc(var(--v)/5*100%),#c9c9c9 0);-webkit-background-clip:text;background-clip:text}
.pick .why{margin-top:10px;font-size:15px}
.pick .pp{margin-top:12px;font-size:14.5px}
.pick .pp b{font-size:clamp(24px,2vw,30px);color:#f26b00;margin:0 4px}
.pick .btn{margin-top:14px}
@media (max-width:1599px){.bstk{display:none}}@media (min-width:1100px) and (max-width:1399px){.banner .lead i{display:none}.banner .lead{gap:6px}}@media (max-width:600px){.banner .lead{gap:6px;font-size:13px}.banner .lead i{display:none}.banner .lead span{padding:5px 11px}.bstats li{font-size:11px;padding:8px 4px}.banner h1{-webkit-text-stroke:5px #151515;text-shadow:0 3px 0 #151515;letter-spacing:.02em!important}.pick{grid-template-columns:100px 1fr;gap:14px;padding:14px}.pick .why{display:none}.pick .btn{width:100%;white-space:normal;text-align:center;padding:8px 12px}.hb{padding:0 13px;font-size:14.5px;min-height:40px}}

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

// ---- budget list: every mouse within the chosen budget ----
var bl=$('.blist');
if(bl){var bg=$('.bgrid',bl),bcs=$$('.card',bg),bF={},hbon=$('.hb.on'),bB=hbon?+hbon.dataset.b:1e9,bsel=$('.blsort',bl);
 function blU(){var n=0;bcs.forEach(function(c){var D=c.dataset,ok=+D.price<=bB,f=(!bF.wl||D.wire==='wl')&&(!bF.fps||D.uses.indexOf('fps')>-1)&&(!bF.light||(+D.w>0&&+D.w<70))&&(!bF.mmo||D.uses.indexOf('mmo')>-1);c.classList.toggle('bo',!ok);c.classList.toggle('fo',!f);if(ok&&f)n++});
  $('.blc',bl).textContent='('+n+' souris)';$('.blnone',bl).hidden=n>0;var s=bsel.value;
  bcs.slice().sort(function(a,b){var A=a.dataset,B=b.dataset;return s==='pa'?A.price-B.price:s==='pd'?B.price-A.price:(B.lv-A.lv)||(B.price-A.price)}).forEach(function(c){bg.appendChild(c)})}
 window.blSet=function(b){bB=+b;$('.blb',bl).textContent=(+b).toLocaleString('fr-FR').replace(/\u202f|\u00a0/g,' ')+' DH';blU()};
 $$('.chip',bl).forEach(function(c){c.addEventListener('click',function(){var on=c.getAttribute('aria-pressed')!=='true';c.setAttribute('aria-pressed',on?'true':'false');bF[c.dataset.f]=on;blU()})});
 bsel.addEventListener('change',blU);
 $$('.blreset',bl).forEach(function(b){b.addEventListener('click',function(){bF={};$$('.chip',bl).forEach(function(c){c.setAttribute('aria-pressed','false')});blU()})});
 blU()}

// ---- search: filter the rows of cards ----
var rows=$$('[data-row]'),nores=$('.nores');
if(rows.length){
 var search=$('.search input');
 function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
 function apply(){var term=norm(search.value.trim()),any=false;document.body.classList.toggle('srch',!!term);
  rows.forEach(function(r){var n=0;$$('.card',r).forEach(function(c){var D=c.dataset,ok=!term||norm(D.name+' '+D.brand+' '+(D.wire==='wl'?'bla khit sans fil wireless':'b lkhit filaire')+' '+D.uses).indexOf(term)>-1;c.hidden=!ok;if(ok)n++});r.hidden=n===0;if(n)any=true});
  if(nores)nores.hidden=any}
 search.addEventListener('input',apply);
 $('.search').addEventListener('submit',function(ev){ev.preventDefault();apply();var f=rows.filter(function(r){return !r.hidden})[0]||nores;f.scrollIntoView()});
 $$('.freset').forEach(function(b){b.addEventListener('click',function(){search.value='';apply()})});
 if(q.get('q')){search.value=q.get('q');apply();var f0=rows.filter(function(r){return !r.hidden})[0];if(f0)f0.scrollIntoView()}
 var qb=q.get('b'),bt=qb&&$('.bt[data-b="'+qb+'"]');if(bt){bt.classList.add('on')}
}

// ---- compare ----
var dataEl=d.getElementById('cmpdata'),data=dataEl?JSON.parse(dataEl.textContent):{},sel=[],bar=$('.cmpbar'),dlg=$('dialog');
function stars(v){return '<span class="note">Niveau '+String(v).replace('.',',')+'/5</span>'}
function openCmp(){var A=data[sel[0]],B=data[sel[1]],L=[A,B];if(!A||!B)return;
 function cell(win,txt){return '<td class="'+(win?'win':'')+'">'+(win?'<span class="okdot">✓</span>':'')+txt+'</td>'}
 function r(label,hint,fa,fb,wa,wb){return '<tr><th>'+label+(hint?'<small>'+hint+'</small>':'')+'</th>'+cell(wa,fa)+cell(wb,fb)+'</tr>'}
 var cheap=A.pnum<B.pnum?A:(B.pnum<A.pnum?B:null),diff=Math.abs(A.pnum-B.pnum);
 var light=(A.wnum&&B.wnum&&Math.abs(A.wnum-B.wnum)>=10)?(A.wnum<B.wnum?A:B):null;
 var batw=(A.bh&&B.bh&&Math.max(A.bh,B.bh)>=1.3*Math.min(A.bh,B.bh))?(A.bh>B.bh?A:B):null;
 var better=A.lv>B.lv?A:(B.lv>A.lv?B:null),dpiOk=A.dnum>=8000&&B.dnum>=8000,verdict;
 if(better&&cheap&&better!==cheap){verdict='<b>'+better.name+'</b> a7san (niveau '+String(better.lv).replace('.',',')+'/5). <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>.<br>3andek l budget: khoud <b>'+better.name+'</b>. Bghiti tw9er flous: khoud <b>'+cheap.name+'</b>.'}
 else if(better){verdict='<b>'+better.name+'</b> a7san'+(cheap===better?' w ar5es b <b>'+diff+' DH</b>. Khoudha bla tfkir.':', w b nafs taman.')}
 else if(cheap){verdict='Jouj f nafs niveau. <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>, khtar 3la 7sab chno katl3ab.'}
 else{verdict='Jouj f nafs niveau w nafs taman: khtar 3la 7sab chno katl3ab.'}
 $('.dlg-b',dlg).innerHTML='<div class="cvh">'+L.map(function(p){return '<div><img src="'+p.img+'" alt=""><b>'+p.name+'</b><span class="pr">'+p.price+'</span><small>'+p.shop+', '+p.tier+'</small><a class="btn" href="'+p.url+'">Chouf les prix</a></div>'}).join('')+'</div>'
 +'<p class="cvv">'+verdict+'</p>'
 +'<h4 class="cvt">Chkoun nchri?</h4><div class="cvp">'+L.map(function(p){return '<div><p>Khoud <b>'+p.name+'</b> ila:</p><ul>'+p.pick.map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul></div>'}).join('')+'</div>'
 +'<h4 class="cvt">L far9 b sor3a</h4><table class="tbl"><tbody>'
 +r('Niveau','Ch7al mzyana f kolchi',stars(A.lv),stars(B.lv),better===A,better===B)
 +r('Prix','',A.price,B.price,cheap===A,cheap===B)
 +r('Wazn',light?'Khfif = ahsan f FPS':'Far9 sghir, ma kaybanch',A.weight||'—',B.weight||'—',light===A,light===B)
 +r('Khit','',A.wireless?'Bla khit':'B lkhit',B.wireless?'Bla khit':'B lkhit',false,false)
 +r('Batterie','',A.bat||'—',B.bat||'—',batw===A,batw===B)
 +r('Marque','',A.brand||'—',B.brand||'—',false,false)
 +r('Capteur',dpiOk?'Jouj mzyanin, l far9 ma kaybanch f l3ab':'',A.dpi+' DPI',B.dpi+' DPI',!dpiOk&&A.dnum>B.dnum,!dpiOk&&B.dnum>A.dnum)
 +r('Machi mzyan','',A.cons.join('<br>'),B.cons.join('<br>'),false,false)
 +'</tbody></table>';
 dlg.showModal()}
function updBar(){if(!bar)return;bar.classList.toggle('on',sel.length>0);$('.cnt',bar).textContent=sel.length===1?'Khtar souris akhra':'2 souris m5tarin';$('.go',bar).disabled=sel.length<2}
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

// ---- quiz ----
var qz=$('.quiz');
if(qz){var ans={},steps=$$('.qstep',qz),res=$('.qout',qz),again=$('.qagain',qz);qz.hidden=false;
 $$('.qopts button',qz).forEach(function(b){b.addEventListener('click',function(){var st=b.closest('.qstep');ans[st.dataset.q]=b.dataset.v;st.hidden=true;var nx=st.nextElementSibling;
  if(nx&&nx.classList.contains('qstep')){nx.hidden=false}else{show()}})});
 function show(){var L=Object.keys(data).map(function(k){return data[k]}).filter(function(x){return x.pnum<=+ans.b});
  var w=L.filter(function(x){return ans.w==='any'||(ans.w==='wl'?x.wireless:!x.wireless)});if(!w.length)w=L;
  var g=w.filter(function(x){return ans.g==='all'||x.uses.indexOf(ans.g)>-1});if(!g.length)g=w;
  g.sort(function(a,b){return b.pnum-a.pnum});var p=g[0];
  res.innerHTML=p?'<div class="qres"><img src="'+p.img+'" alt=""><div><small>Hadi li tnasbek</small><b>'+p.name+'</b>men '+p.price+', '+p.tier+'<br><a class="btn sm" href="'+p.url+'">Chouf les prix</a></div></div>':'<p>Ma l9inach souris b had l budget.</p>';
  res.hidden=false;again.hidden=false}
 again.addEventListener('click',function(){ans={};steps.forEach(function(s,i){s.hidden=i>0});res.hidden=true;again.hidden=true})}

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


def header(root="", active="souris"):
    cur = ' aria-current="page"' if active == "souris" else ""
    setup = (f'<a class="ci" href="{root}setup.html"><b>Top {N}</b><span>Setup kamel</span></a>' if SETUP_LIVE
             else f'<span class="ci soon"><b>Top {N}</b><span>Setup kamel<small>9rib</small></span></span>')
    soon = "".join(f'<span class="ci soon"><b>Top {N}</b><span>{e(c["name"].replace(" gaming", ""))}<small>9rib</small></span></span>' for c in d["coming"] if c["id"] != "setup")
    return f"""<header class="hdr"><div class="wrap">
  <a class="logo" href="{root or './'}">SETUP MOTAFAR</a>
  <form class="search" action="{root or './'}" method="get" role="search">
    <input type="search" name="q" placeholder="Chno bghiti? G305, Razer, bla khit..." aria-label="9elleb 3la souris" autocomplete="off">
    <button type="submit" aria-label="9elleb">{I['search']}</button>
  </form>
  <nav class="hnav" aria-label="Raccourcis"><a href="{root}#top">{I['cmp']}Compari</a><a href="{root}#quiz">{I['quiz']}Chno tnasbek?</a><a href="{IG_URL}" {EXT}>{I['ig']}Follow</a><button class="hbt tgl" type="button" aria-label="Mode sombre">{I['moon']}<span class="tgl-t">Sombre</span></button></nav>
</div></header>
<nav class="cats" aria-label="Catégories"><div class="wrap"><a class="ci" href="{root}#top"{cur}><b>Top {N}</b><span>Souris gaming</span></a>{setup}{soon}</div></nav>
<div class="fbar" role="status" hidden><span>Mzyan? Follow bach tchouf la liste jaya.</span><a class="btn sm" href="{IG_URL}" {EXT}>Follow</a><button class="x" type="button" aria-label="Sedd">✕</button></div>"""


def analytics():
    if not d.get("cf_beacon"):
        return ""
    return (f"<script defer src=\"https://static.cloudflareinsights.com/beacon.min.js\" "
            f"data-cf-beacon='{{\"token\": \"{e(d['cf_beacon'])}\"}}'></script>")


def footer(root="", scripts=True):
    soon = "".join(f'<li>{e(c["name"])}</li>' for c in d["coming"])
    js = f'<script src="{root}assets/site.js?v={VER}" defer></script>\n{analytics()}' if scripts else ""
    return f"""<footer><div class="wrap">
  <div class="fgrid">
    <div><a class="logo" href="{root or './'}">SETUP MOTAFAR</a>
      <p style="margin:14px 0 0;max-width:34em">Ahsan gear gaming l kol budget f l’Mghrib, b les prix dyal les boutiques marocaines. Dyal <a href="{IG_URL}" {EXT}>ForZe Oussama</a>.</p>
      <div class="social"><a href="{e(C['youtube'])}" {EXT} aria-label="YouTube">{I['yt']}</a><a href="{IG_URL}" {EXT} aria-label="Instagram">{I['ig']}</a><a href="{WA_URL}" {EXT} aria-label="Partager f WhatsApp">{I['wa']}</a></div></div>
    <div><h4>Pages</h4><ul><li><a href="{root or './'}">Top souris</a></li><li><a href="{root}#quiz">Chno souris tnasbek?</a></li><li><a href="{root}#vote">Vote</a></li><li><a href="{root}confidentialite.html">Confidentialité</a></li></ul></div>
    <div><h4>9rib</h4><ul>{soon}</ul></div>
  </div>
  <p class="fine"><span>Akhir check dyal les prix: {e(d['checked_label'])}. Les prix kaytbedlo dghya: chouf l prix w stock f site dyal l boutique 9bel ma techri. Ma kayn 7ta lien affilié.</span><button class="tgl" type="button">Bdel l lon: clair / sombre</button></p>
</div></footer>
{js}
</body>
</html>
"""


# ---------- catalogue: every mouse, each placed in a budget ----------
CAT = sorted(d.get("catalog") or [t["product"] for t in tiers], key=lambda k: (best(k), -P[k].get("level", 0)))
_tids = sorted(int(t["id"]) for t in tiers)


def bucket(price):
    return str(next((x for x in _tids if x >= price), _tids[-1]))


VT = {k: TIER_OF.get(k) or {"id": bucket(best(k)), "product": k, "backup": None} for k in CAT}
NC = len(CAT)

# ---------- per-product data ----------
cmp = {}
for k in CAT:
    t = VT[k]
    p = P[k]
    o = p["offers"]
    cmp[k] = {"name": p["name"], "img": img_src(k), "url": f"souris/{k}.html", "price": dh(o[0]["price"]), "shop": o[0]["shop"],
              "tier": budget_label(t), "uses": p.get("uses", []), "wireless": bool(p.get("wireless")),
              "dpi": num(p["dpi"]), "weight": p.get("weight"), "cons": p["cons"], "pnum": o[0]["price"],
              "wnum": int("".join(c for c in (p.get("weight") or "0") if c.isdigit()) or 0), "dnum": int(p["dpi"]),
              "pick": p.get("pick_if", []), "bat": p.get("battery", ""), "bh": p.get("bat_h", 0), "lv": p.get("level", 0),
              "why": p["why"], "n": p["stores_in_stock"],
              "brand": p.get("brand", "")}


def shops_word(n):
    return f"{n} boutique" + ("s" if n > 1 else "")


# ---------- index ----------
lo, hi = best(CAT[0]), max(best(k) for k in CAT)
TIER = VT


def disc(k):
    o = P[k]["offers"]
    hi_p = max(x["price"] for x in o)
    sv = hi_p - o[0]["price"]
    return f'<span class="cdisc" title="Far9 bin ar5es boutique w aghla boutique">Tw9er {dh(sv)}</span>' if sv >= 20 else '<span class="cdisc0"></span>'


def card(k, root=""):
    p = P[k]
    t = TIER[k]
    lab = f'<b>{e(p["badge"])}</b>' if p.get("badge") else ""
    return (f'<article class="card" data-k="{k}" data-name="{e(p["name"])}" data-brand="{e(p.get("brand_key", ""))}" '
            f'data-wire="{"wl" if p.get("wireless") else "wired"}" data-uses="{" ".join(tags(p)[1:])}" data-price="{best(k)}" '
            f'data-lv="{p.get("level", 0)}" data-w="{int("".join(c for c in (p.get("weight") or "0").split("g")[0] if c.isdigit()) or 0)}">'
            f'<label class="cmpi cmp" title="Compari"><input type="checkbox" value="{k}" aria-label="Compari {e(p["name"])}">{I["cmp"]}</label>'
            f'<a class="cimg" href="{root}souris/{k}.html" tabindex="-1" aria-hidden="true">{img(k, root, size=300)}</a>'
            f'<p class="clab">{lab}{budget_label(t)}</p>'
            f'<a class="cname" href="{root}souris/{k}.html">{e(p["name"])}</a>'
            f'<div class="rt">{stars(p.get("level", 0))}</div>'
            f'<p class="cpr">men<b>{dh(best(k))}</b></p></article>')


def rail(title, keys, rid, more=""):
    if not keys:
        return ""
    return (f'<section class="row" id="{rid}" data-row><div class="row-h"><h2>{title}</h2>{more}</div><div class="rail-w">'
            f'<button class="arr prev" type="button" aria-label="Lor">{I["chev"]}</button>'
            f'<div class="rail">{"".join(card(k) for k in keys)}</div>'
            f'<button class="arr next" type="button" aria-label="Zid">{I["chev"]}</button></div></section>')


keys = [t["product"] for t in tiers]
ld_items = [{"@type": "ListItem", "position": i, "url": f"{SITE_URL}souris/{k}.html", "name": P[k]["name"]} for i, k in enumerate(keys, 1)]
btiles = "".join(f'<a class="bt" href="souris/{t["product"]}.html" data-b="{t["id"]}"><div><b>{budget_label(t)}</b><span>{e(P[t["product"]]["name"])}, {dh(best(t["product"]))}</span></div>'
                 f'{img(t["product"], size=168)}</a>' for t in tiers)


def _pick(badge, fallback):
    return next((t["product"] for t in tiers if P[t["product"]].get("badge") == badge), tiers[fallback]["product"])


hk = _pick("Ahsan khtiyar", 1)
hbud = "".join(f'<a class="hb{" on" if t["product"] == hk else ""}" href="souris/{t["product"]}.html" data-k="{t["product"]}" data-b="{t["id"]}" role="button" '
               f'aria-pressed="{"true" if t["product"] == hk else "false"}">{num(t["id"])} DH</a>' for t in tiers)
picks = "".join(f"""<article class="pick" data-k="{t['product']}"{'' if t['product'] == hk else ' hidden'}>{img(t['product'], eager=t['product'] == hk, size=440)}
  <div><p class="pl">Ahsan souris <b>{budget_label(t)}</b> f l’Mghrib</p><h2>{e(P[t['product']]['name'])}</h2>
  <div class="rt">{stars(P[t['product']].get('level', 0))}</div><p class="why">{e(P[t['product']]['why'])}</p>
  <p class="pp">men<b>{dh(best(t['product']))}</b>f {e(P[t['product']]['offers'][0]['shop'])}</p>
  <a class="btn navy" href="souris/{t['product']}.html">Chouf les prix f {shops_word(P[t['product']]['stores_in_stock'])}</a></div></article>""" for t in tiers)
bp = []
blcards = "".join(card(k) for k in CAT)
blist = f"""<section class="blist" id="blist" data-row aria-labelledby="blh">
  <div class="row-h"><h2 id="blh">Kol souris li t9der tchri b <span class="blb">{num(VT[hk]["id"])} DH</span> <small class="blc"></small></h2>
  <div class="bltools"><div class="chips" role="group" aria-label="Filtres"><button class="chip" type="button" data-f="wl" aria-pressed="false">Bla khit</button><button class="chip" type="button" data-f="fps" aria-pressed="false">FPS</button><button class="chip" type="button" data-f="light" aria-pressed="false">Khfifa (ta7t 70 g)</button><button class="chip" type="button" data-f="mmo" aria-pressed="false">MMO</button></div>
  <label class="blsl">Rttab<select class="blsort"><option value="lv">Ahsan niveau</option><option value="pa">Ar5es l9dam</option><option value="pd">Aghla l9dam</option></select></label></div></div>
  <div class="bgrid">{blcards}</div>
  <p class="blnone" hidden>Ma kayna 7ta souris b had l filtres f had l budget. <button class="qagain blreset" type="button">7iyed l filtres</button></p>
</section>"""


budgets_q = "".join(f'<button type="button" data-v="{t["id"]}">{num(t["id"])} DH</button>' for t in tiers)
quiz = f"""<section class="mid quiz" id="quiz" aria-labelledby="qz" hidden>
  <h2 id="qz">Ma3reftich chno tkhtar? Jaweb 3la 3 ass2ila</h2>
  <div class="qstep" data-q="b"><p>Ch7al l budget dyalek?</p><div class="qopts">{budgets_q}</div></div>
  <div class="qstep" data-q="w" hidden><p>B lkhit wla bla khit?</p><div class="qopts"><button type="button" data-v="wired">B lkhit</button><button type="button" data-v="wl">Bla khit</button><button type="button" data-v="any">Kif kif</button></div></div>
  <div class="qstep" data-q="g" hidden><p>Chno katl3ab ktar?</p><div class="qopts"><button type="button" data-v="FPS">FPS (Valorant, CS2, CoD)</button><button type="button" data-v="MMO">MMO / MOBA</button><button type="button" data-v="all">Chwiya mn kolchi</button></div></div>
  <div class="qout" hidden></div>
  <button class="qagain" type="button" hidden>3awed mn lowel</button>
</section>"""
vote_btns = "".join(f'<button type="button" data-v="{e(v["id"])}" data-l="{e(v["label"])}">{e(v["label"])}</button>' for v in d["vote"])
coming = "".join(f'<li><span>{I.get(c["id"], "")}</span>{e(c["name"])}<em>9rib</em></li>' for c in d["coming"])
wl = [k for k in CAT if P[k].get("wireless")]
fps = sorted([k for k in CAT if "fps" in tags(P[k])], key=lambda k: (-P[k].get("level", 0), best(k)))[:16]
cheap = [k for k in CAT if best(k) <= 450]

title = f"Top {N} souris gaming l kol budget f l’Mghrib (2026) | Setup Motafar"
desc = f"Top {N} souris gaming men {lo} 7tal {hi} DH. Compari les prix dyal {d['stores_checked']} boutique marocaine w chouf fin kayna f stock."
ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Top {N} souris gaming f l’Mghrib", "itemListElement": ld_items}
index = f"""{head(title, desc, extra=og_tags('Ahsan souris gaming l kol budget f l’Mghrib', desc))}
{header()}
<main class="wrap">
<section class="banner" aria-labelledby="bh">
  <span class="bstk" aria-hidden="true">Prix<b>2026</b></span>
  <div class="bl"><h1 id="bh">Ahsan souris gaming l kol budget f l’Mghrib</h1>
  <p class="lead"><span>Golina ch7al 3andek</span><i aria-hidden="true">→</i><span>Ngolo lik ahsan souris</span><i aria-hidden="true">→</i><span>W fin kayna ar5es</span></p>
  <p class="bq" id="bq1"><span>1</span>Khtar budget dyalek</p>
  <div class="bbud" role="group" aria-labelledby="bq1">{hbud}</div>
  <ul class="bstats"><li><b>{lo}–{hi}</b>DH, men l ar5es l ghla</li></ul></div>
  <div class="br"><p class="bq"><span>2</span>Hadi ahsan souris li t9der tchri b had l budget</p>
  <div class="bres" aria-live="polite">{picks}</div></div>
</section>
{blist}
{rail(f"Top {N} Souris", keys, "top", '<a class="lnk" href="#quiz">Ma3reftich chno tkhtar?</a>')}
{quiz}
{rail("Ahsan souris bla khit", wl, "blakhit")}
{rail("Ahsan souris l FPS (CS2, Valorant, CoD)", fps, "fps")}
{rail("Budget sghir: ta7t 450 DH", cheap, "sghir")}
<section class="news"><h2>Ahsan souris, les prix w la liste jaya: kolchi f Instagram</h2><a class="btn ghost" href="{IG_URL}" {EXT}>{I['ig']} Follow @{e(IG)}</a></section>
<p class="nores" hidden>Ma l9ina 7ta souris b had l b7at. <button class="qagain freset" type="button">Chouf kolchi</button></p>
<section class="mid vote" id="vote" aria-labelledby="vt">
  <h2 id="vt">Chno nzidou mn b3d? Vote 3la li bghiti l2wel</h2>
  <ul class="soon">{coming}</ul>
  <div class="opts">{vote_btns}</div>
  <div class="vres" hidden></div>
</section>
<section class="about" aria-labelledby="ab">
  <h2 id="ab">Setup Motafar: ahsan souris b ar5es prix f l’Mghrib</h2>
  <ul>
    <li><span>{I['shop']}</span><div><b>{d['stores_checked']} boutique marocaine</b><p>Kan9arno les prix dyal {d['stores_checked']} boutique marocaine, w kanwerriwk ghir les offres li f stock. Prix checkina <span class="ago">{e(d['checked_label'])}</span>.</p></div></li>
    <li><span>{I['ban']}</span><div><b>Bla liens sponsorisés</b><p>7ta boutique ma kat5elless bach tban hna. Kol souris tkhtarat 7it hiya ahsan wa7da f budget dyalha, machi 7it chi wa7ed dfe3.</p></div></li>
    <li><span><img src="{e(C['avatar'])}" alt="" width="56" height="56" referrerpolicy="no-referrer"></span><div><b>Mol Chi: {e(C['name'])}</b>
      <div class="aa"><a class="btn sm" href="{IG_URL}" {EXT}>{I['ig']} Follow @{e(IG)}</a><a class="btn ghost sm" href="{e(C['youtube'])}" {EXT}>YouTube</a><a class="btn ghost sm" href="{WA_URL}" {EXT}>Sift l s7abek</a></div></div></li>
  </ul>
</section>
</main>
<div class="cmpbar" role="region" aria-label="Compari"><span class="cnt">Khtar souris akhra</span><button class="btn sm go" type="button" disabled>Compari</button><button class="x" type="button" aria-label="Annuler">✕</button></div>
<dialog aria-label="Comparaison"><div class="dlg-h"><h3>Comparaison</h3><button class="btn ghost sm close" type="button">Sedd</button></div><div class="dlg-b"></div></dialog>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
<script type="application/json" id="cmpdata">{json.dumps(cmp, ensure_ascii=False).replace('</', '<\\/')}</script>
{footer()}"""
(ROOT / "index.html").write_text(index, encoding="utf-8")

# ---------- one page per mouse ----------
(ROOT / "souris").mkdir(exist_ok=True)
R = "../"


def checked_day(o):
    y, m, dd = (o.get("checked") or d.get("prices_from", "2026-12-06")).split("-")
    return f"{int(dd)}/{int(m)}"


def offer_row(o, k, first):
    trusted = f'<span class="trusted">{I["check"]}Boutique kanti9 fiha</span>' if o.get("domain") in TRUSTED else ""
    cheap = '<small>Ar5es prix</small>' if first else ""
    return f"""<div class="offer">
  <div><div class="sn">{e(o['shop'])}</div>{trusted}</div>
  <div class="st"><span class="dot"></span>F stock<small class="ck">Prix dyal {checked_day(o)}</small></div>
  <div class="pr">{dh(o['price'])}{cheap}</div>
  <a class="btn{'' if first else ' ghost'}" href="{e(out_url(o))}" target="_blank" rel="nofollow noopener" data-shop="{e(o['shop'])}" data-p="{k}">{e(o['shop'])}</a>
</div>"""


def alt_card(x):
    k = x["product"]
    return (f'<a class="alt" href="{k}.html">{img(k, R, size=240)}<small>{budget_label(x)}</small><b>{e(P[k]["name"])}</b>'
            f'<span>{dh(best(k))}</span></a>')


for i, k in enumerate(CAT):
    t = VT[k]
    p = P[k]
    o = p["offers"]
    bl = budget_label(t)
    rows = [offer_row(x, k, j == 0) for j, x in enumerate(o)]
    table = "".join(rows[:6])
    if len(rows) > 6:
        table += f'<details class="moreoffers"><summary>Chouf {len(rows) - 6} boutiques khrin</summary>{"".join(rows[6:])}</details>'
    keys = [f'<li>{I["wl"] if p.get("wireless") else I["wire"]}{"Bla khit" if p.get("wireless") else "B lkhit"}</li>']
    if p.get("weight"):
        keys.append(f'<li>{I["weight"]}{e(p["weight"])}</li>')
    keys.append(f'<li>{I["dpi"]}Capteur {num(p["dpi"])} DPI</li>')
    if p.get("wireless") and p.get("battery"):
        keys.append(f'<li>{I["bat"]}{e(p["battery"])}</li>')
    spec_rows = [("Marque", p.get("brand", "")), ("Connexion", p.get("conn") or ("Bla khit" if p.get("wireless") else "B lkhit")),
                 ("Capteur", p.get("sensor") or "—"), ("DPI max", f"{num(p['dpi'])} DPI"), ("Vitesse max", p.get("ips") or "—"),
                 ("Polling rate", p.get("hz") or "—"), ("Wazn", p.get("weight") or "—"), ("Dimensions", p.get("dims") or "—"),
                 ("Boutons", p.get("buttons") or "—"), ("Switches", p.get("switches") or "—"), ("Chkel", p.get("shape") or "—"),
                 ("RGB", p.get("rgb") or "—"),
                 ("Batterie", p.get("battery", "—") if p.get("wireless") else "Ma kat7tajch (b lkhit)"),
                 ("Mzyana l", p["for_"]), ("Niveau", f"{str(p.get('level', 0)).replace('.', ',')}/5")]
    backup = ""
    if t.get("backup"):
        b = P[t["backup"]]
        bo = b["offers"][0]
        backup = (f'<p class="backup">Khtiyar akhor {bl}: <a class="lnk" href="{e(out_url(bo))}" target="_blank" '
                  f'rel="nofollow noopener" data-shop="{e(bo["shop"])}" data-p="{t["backup"]}">{e(b["name"])}</a>, {dh(bo["price"])} f {e(bo["shop"])}.</p>')
    cmplinks = "".join(f'<a class="btn ghost sm" href="{R}#cmp={k},{CAT[j]}">Compari m3a {e(P[CAT[j]]["name"])}</a>'
                       for j in (i - 1, i + 1) if 0 <= j < NC)
    more_note = ""
    if p["stores_in_stock"] > len(o):
        more_note = f" Kayna f {p['stores_in_stock']} boutiques, hna {len(o)} li ar5es."
    hi_p = max(x["price"] for x in o)
    rng = f" 7tal {dh(hi_p)}" if hi_p > o[0]["price"] else ""
    ptitle = f"{p['name']}: prix f l’Mghrib men {o[0]['price']} DH | Setup Motafar"
    pdesc = f"{p['name']} men {o[0]['price']} DH f {shops_word(p['stores_in_stock'])} marocaines. {p['why']}"
    pld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": p["why"],
           "image": SITE_URL + img_src(k) if img_src(k).startswith("assets/") else img_src(k),
           "brand": {"@type": "Brand", "name": p.get("brand_key", "")},
           "offers": {"@type": "AggregateOffer", "priceCurrency": "MAD", "lowPrice": o[0]["price"],
                      "highPrice": max(x["price"] for x in o), "offerCount": len(o), "availability": "https://schema.org/InStock"}}
    wa_p = "https://wa.me/?text=" + urllib.parse.quote(f"{p['name']} men {o[0]['price']} DH f l’Mghrib 👇 {SITE_URL}souris/{k}.html?r=whatsapp")
    sp = [("Khit", "Bla khit" if p.get("wireless") else "B lkhit"), ("Wazn", p.get("weight") or "—"),
          ("Capteur", p.get("sensor") or "—"), ("DPI max", f"{num(p['dpi'])} DPI"),
          ("Polling rate", p.get("hz") or "—"), ("Boutons", p.get("buttons") or "—"),
          ("Chkel", p.get("shape") or "—"), ("Batterie", p.get("battery", "—") if p.get("wireless") else "Ma kat7tajch")]
    alts = "".join(card(x, R) for x in CAT[max(0, i - 6):i + 7] if x != k)
    page = f"""{head(ptitle, pdesc, R, og_tags(p['name'] + ' men ' + dh(o[0]['price']), pdesc, f'souris/{k}.html'))}
{header(R, active='')}
<main class="wrap">
<p class="crumbs"><a href="{R}">Accueil</a><i>/</i><a href="{R}#top">Souris</a><i>/</i><b>{e(p['name'])}</b></p>
<div class="ptop pgrid">
  <div class="gal">{img(k, R, eager=True, size=640)}</div>
  <div class="pinfo">
    <span class="tagy">Ahsan souris {bl}</span>
    <h1>{e(p['name'])}</h1>
    <div class="rt">{stars(p.get('level', 0))}</div>
    <p class="why">{e(p['why'])}</p>
    <dl class="specs">{''.join(f'<div><dt>{a}</dt><dd>{e(str(b))}</dd></div>' for a, b in sp)}</dl>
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
  <div class="offers">
    <div class="ohead"><span>Boutique</span><span>Stock</span><span>Prix</span><span></span></div>
    {table}
  </div>
  <p class="note2">Prix dyal {e(d['checked_label'])}.{more_note} Chouf l prix w stock f site dyal l boutique 9bel ma techri.</p>
</section>
<section class="cols sec">
  <div id="avis"><h2>Wach tnasbek?</h2>
    <div class="pickif"><p>Khoudha ila:</p><ul>{''.join(f'<li>{e(x)}</li>' for x in p.get('pick_if', []))}</ul></div>
    <ul class="pc">{''.join(f'<li class="pro">{e(x)}</li>' for x in p['pros'])}{''.join(f'<li class="con">{e(x)}</li>' for x in p['cons'])}</ul>
  </div>
  <div id="fiche"><h2>Fiche technique</h2>
    <table class="tbl"><tbody>{''.join(f'<tr><th>{a}</th><td>{e(str(b))}</td></tr>' for a, b in spec_rows)}</tbody></table></div>
</section>
<section class="sec" id="autres">
  <div class="sec-h"><h2>Khtiyarat khrin</h2><p>Ahsan souris f kol budget.</p></div>
  <div class="rail-w"><button class="arr prev" type="button" aria-label="Lor">{I['chev']}</button><div class="rail">{alts}</div><button class="arr next" type="button" aria-label="Zid">{I['chev']}</button></div>
  <div class="linkrow">{cmplinks}</div>
  {backup}
</section>
</main>
<script type="application/ld+json">{json.dumps(pld, ensure_ascii=False).replace('</', '<\\/')}</script>
{footer(R)}"""
    (ROOT / "souris" / f"{k}.html").write_text(page, encoding="utf-8")

# ---------- small pages ----------
setup = f"""<!doctype html><html lang="fr-MA"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url=./"><link rel="canonical" href="{SITE_URL}"><title>Setup kamel, 9rib | Setup Motafar</title></head>
<body><p>Setup kamel 9rib. <a href="./">Chouf ahsan souris l kol budget</a></p></body></html>
"""
(ROOT / "setup.html").write_text(setup, encoding="utf-8")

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

urls = [SITE_URL] + [f"{SITE_URL}souris/{k}.html" for k in CAT]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{d['checked']}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
print(f"built index.html, {NC} mouse pages, confidentialite.html, 404.html, stats.html, sitemap.xml, assets/site.css, assets/site.js")
