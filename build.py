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
    return f'<span class="stars" style="--v:{v}" aria-hidden="true">★★★★★</span><span class="lv">{str(v).replace(".", ",")}/5</span>'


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
    "filter": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18l-7 8v6l-4-2v-4z"/></svg>',
}

CSS = r"""
@font-face{font-family:"Brand";src:url(fonts/InterDisplay-Black.woff) format("woff");font-weight:900;font-display:swap}
:root{--bg:#f2f3f5;--card:#fff;--ink:#1c1e2e;--head:#14163a;--muted:#5b6474;--line:#e3e6ec;--line2:#7a8999;--soft:#f3f4f8;--hl:#fff9d6;--hlb:#ecd76a;--acc:#2f2be0;--act:#2f2be0;--link:#2f2be0;--hdr:#0c0e8c;--hero:#2d2ee8;--price:#cf1741;--y:#ffd400;--yd:#eec400;--black:#0d0f12;--ok:#17803d;--warn:#b45309;--edge:transparent;--w:1760px;--r:8px;color-scheme:light}
:root[data-theme=dark]{--bg:#1b1b1e;--card:#232327;--ink:#ecebe6;--head:#f3f2ec;--muted:#a9a9b3;--line:#35353c;--line2:#62626e;--soft:#2b2b31;--hl:#2b260d;--hlb:#6e5d14;--acc:#9aa0ff;--act:#9aa0ff;--link:#9aa0ff;--hdr:#0a0c80;--hero:#2021b4;--price:#ff6382;--ok:#44c076;--warn:#e58f3f;--edge:#303037;color-scheme:dark}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:120px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Segoe UI",Roboto,system-ui,-apple-system,"Helvetica Neue","Noto Sans",Arial,sans-serif}
a{color:inherit}
img{max-width:100%;display:block}
svg{width:1em;height:1em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:0 0 auto}
button,input,select{font:inherit;color:inherit}
h1,h2,h3{margin:0;line-height:1.2;color:var(--head)}
.wrap{max-width:var(--w);margin:0 auto;padding-inline:clamp(12px,2.6vw,40px)}
.brand{font-family:"Brand",system-ui,sans-serif;font-weight:900}
[hidden]{display:none!important}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid var(--link);outline-offset:2px}

/* header */
.hdr{background:var(--hdr);color:#fff;position:sticky;top:0;z-index:30}
.hdr .wrap{display:grid;grid-template-columns:auto 1fr auto;gap:10px 22px;align-items:center;padding-block:9px}
.logo{font-family:"Brand",sans-serif;font-weight:900;font-size:15px;letter-spacing:.04em;background:var(--y);color:var(--black);padding:8px 11px;border-radius:6px;text-decoration:none;white-space:nowrap}
.search{display:flex;align-items:center;background:#fff;border-radius:999px;width:100%;padding:3px}
.search input{flex:1;min-width:0;border:0;padding:7px 10px 7px 16px;font-size:15.5px;color:#1c1e2e;background:transparent}
.search input:focus{outline:none}
.search:focus-within{box-shadow:0 0 0 3px var(--y)}
.search button{border:0;background:var(--y);color:var(--black);width:34px;height:34px;border-radius:50%;font-size:17px;display:grid;place-items:center;cursor:pointer;flex:0 0 auto}
.search button:hover{background:var(--yd)}
.hnav{display:flex;gap:2px;align-items:center}
.hl{display:none;align-items:center;gap:8px;color:#fff;text-decoration:none;font-size:14px;font-weight:700;padding:8px 12px;border-radius:999px;white-space:nowrap}
.hl svg{font-size:21px;stroke-width:1.8}
.hl:hover{background:rgba(255,255,255,.14)}
.hl.fol{display:inline-flex}
@media (min-width:900px){.hl{display:inline-flex}}
@media (max-width:640px){.hdr .wrap{grid-template-columns:auto auto;justify-content:space-between}.search{grid-column:1/-1;order:3}}
.cats{background:var(--hdr);color:#fff}
.cats .wrap{display:flex;gap:6px;align-items:center;overflow-x:auto;scrollbar-width:none;padding-block:2px 10px}
.cats a,.cats span{flex:0 0 auto;display:inline-flex;align-items:center;gap:7px;padding:5px 13px;font-weight:600;font-size:14px;text-decoration:none;color:#fff;white-space:nowrap;border:1.5px solid transparent;border-radius:999px}
.cats a{border-color:#fff;font-weight:700}
.cats a:hover{background:rgba(255,255,255,.14)}
.cats svg{font-size:18px;stroke-width:1.8}
.cats small{font-size:11px;font-weight:700;background:rgba(255,255,255,.2);border-radius:999px;padding:1px 7px}
.promo{display:flex;justify-content:center;align-items:center;gap:8px;background:var(--y);color:var(--black);font-size:14px;padding:7px 12px;text-decoration:none;text-align:center}
.promo svg{font-size:17px}
.promo:hover span{text-decoration:underline}
.tgl{background:none;border:0;padding:0;color:inherit;font:inherit;text-decoration:underline;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.tgl:hover{color:#fff}

/* hero: pick a budget, see the mouse */
.hero{position:relative;overflow:hidden;display:grid;grid-template-columns:minmax(0,1fr);gap:22px;align-items:center;background:var(--hero);color:#fff;border-radius:var(--r);padding:clamp(20px,2.2vw,34px) clamp(18px,2.6vw,42px);margin-top:14px}
.hero::before{content:"";position:absolute;right:-5%;top:50%;width:min(60%,860px);aspect-ratio:1;border-radius:50%;transform:translateY(-50%);background:radial-gradient(circle,rgba(8,10,110,.6) 0 59%,transparent 59.4%),radial-gradient(circle,transparent 0 66%,var(--y) 66.2% 66.9%,transparent 67.2%)}
.hero>*{position:relative;min-width:0}
.hero .tag{display:inline-block;background:#fff;color:#0c0e8c;font-weight:700;border-radius:999px;padding:4px 14px;font-size:14px;margin-bottom:14px}
.hero h1{font-family:"Brand",sans-serif;font-weight:900;color:var(--y);font-size:clamp(28px,3.1vw,50px);line-height:1.05;letter-spacing:-.02em;max-width:19ch}
.hero p{margin:10px 0 0;font-size:clamp(15px,1.1vw,17.5px);max-width:52ch;color:#eceeff}
.hero .hq{font-weight:700;font-size:clamp(18px,1.5vw,23px);color:#fff;margin:20px 0 10px;display:flex;align-items:center;gap:10px}
.hero .hq svg{font-size:1.1em;color:var(--y);transform:rotate(90deg);stroke-width:3}
.hbud{display:flex;flex-wrap:wrap;gap:8px;max-width:700px}
.hb{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:6px 17px;border:1.5px solid rgba(255,255,255,.8);border-radius:999px;color:#fff;font-weight:700;font-size:15.5px;text-decoration:none;white-space:nowrap}
.hb:hover{background:rgba(255,255,255,.18)}
.hb.on{background:var(--y);border-color:var(--y);color:var(--black)}
.by{display:flex;align-items:center;gap:10px}
.by img{width:40px;height:40px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 2px var(--y)}
.by b{display:block;font-size:14.5px;line-height:1.2}
.by small{color:#d6d9ff;font-size:12.5px}
.by a{display:grid;place-items:center;width:32px;height:32px;border-radius:50%;border:1px solid rgba(255,255,255,.6);font-size:16px;color:#fff}
.by a:hover{background:#fff;color:#0c0e8c}
.hresw{display:grid;grid-template-columns:minmax(0,1fr);justify-items:center}
.hres{position:relative;display:grid;grid-template-columns:minmax(110px,230px) minmax(0,1fr);gap:6px 20px;align-items:center;width:min(100%,620px);background:#fff;color:#1c1e2e;border-radius:16px;padding:48px 20px 20px;text-decoration:none;box-shadow:0 18px 40px rgba(4,5,60,.5)}
.hres:hover .btn{background:var(--yd)}
.hlab{position:absolute;left:0;top:0;background:var(--y);color:var(--black);font-weight:600;font-size:15px;border-radius:16px 0 14px 0;padding:7px 18px}
.hlab b{font-weight:800}
.hres img{width:100%;height:auto;aspect-ratio:1;object-fit:contain}
.hinf{display:grid;gap:4px;min-width:0}
.hinf .nm{font-size:clamp(17px,1.45vw,22px);font-weight:700;line-height:1.25;color:#14163a}
.hinf .lv{color:#1c1e2e}
.hinf .why{font-size:13.5px;color:#5b6474;line-height:1.35}
.hinf .pr{font-weight:700;font-size:clamp(26px,2.2vw,34px);color:#cf1741;line-height:1.1;margin-top:6px}
.hinf .pr small{font-size:14px;color:#5b6474;font-weight:400;margin-right:6px}
.hinf .nshops{margin-top:0;color:#17803d}
.hinf .btn{justify-self:start;margin-top:10px}
@media (min-width:900px){.hero{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);grid-template-rows:auto auto;row-gap:20px}.htxt{grid-column:1;grid-row:1;align-self:end}.hero .by{grid-column:1;grid-row:2;align-self:start}.hresw{grid-column:2;grid-row:1/3}}
@media (max-width:899px){.hero::before{right:-30%;top:auto;bottom:-14%;width:120%;transform:none}.hres{grid-template-columns:104px minmax(0,1fr);padding:44px 12px 14px;gap:6px 12px}.hb{padding:6px 13px;font-size:14.5px}}
.how{display:grid;gap:1px;background:var(--line);border-radius:var(--r);overflow:hidden;list-style:none;margin:12px 0 0;padding:0}
.how li{background:var(--card);display:flex;align-items:center;gap:10px;padding:11px 14px;font-weight:600;font-size:14.5px}
.how li b{flex:0 0 auto;width:26px;height:26px;border-radius:50%;background:var(--y);color:var(--black);display:grid;place-items:center;font-size:14px}
@media (min-width:760px){.how{grid-template-columns:repeat(3,1fr)}.how li{justify-content:center}}

/* panels */
.panel{background:var(--card);border:1px solid var(--edge);border-radius:var(--r)}
.sec{margin-block:20px}
.sec-h{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 14px;margin:0 0 10px}
.sec-h h2{font-weight:700;font-size:clamp(18px,1.5vw,20px)}
.sec-h p{margin:0;color:var(--muted);font-size:14px}

/* product cards in a row */
.budgets{display:grid;grid-auto-flow:column;grid-auto-columns:150px;gap:12px;overflow-x:auto;padding:2px 2px 10px;scroll-snap-type:x proximity}
.bt{position:relative;scroll-snap-align:start;background:var(--card);border:1px solid var(--edge);border-radius:var(--r);padding:12px;text-decoration:none;display:flex;flex-direction:column;gap:3px}
.bt:hover{box-shadow:0 4px 14px rgba(20,22,58,.16)}
.bt:hover .n{text-decoration:underline}
.bt img{width:100%;height:auto;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:4px}
.bt .b{position:absolute;left:12px;top:12px;z-index:1;font-weight:700;font-size:13px;color:var(--black);background:var(--y);border-radius:0 0 6px 0;padding:2px 8px}
.bt .n{font-size:13.5px;line-height:1.3;color:var(--ink);min-height:2.6em;margin-top:6px}
.bt .s .stars{font-size:13px}
.bt .p{font-weight:700;font-size:16px;color:var(--price);margin-top:auto;padding-top:6px}
@media (min-width:1280px){.budgets{grid-auto-flow:row;grid-template-columns:repeat(10,1fr);overflow:visible}.budgets.sim{grid-template-columns:repeat(9,1fr)}}

/* trust strip */
.trust{display:grid;grid-template-columns:repeat(2,1fr);gap:1px;background:var(--line);border-radius:var(--r);overflow:hidden;list-style:none;margin:0;padding:0}
.trust li{background:var(--card);padding:11px 12px;display:flex;gap:9px;align-items:center;font-size:13.5px;font-weight:600;line-height:1.25}
.trust svg{font-size:20px;color:var(--act)}
@media (min-width:900px){.trust{grid-template-columns:repeat(4,1fr)}.trust li{font-size:14.5px;justify-content:center}}

/* listing */
.listing{display:grid;gap:14px;align-items:start}
.listing>*,.pgrid>*{min-width:0}
@media (min-width:1000px){.listing{grid-template-columns:270px 1fr}}
.filters{padding:0;position:relative}
.filters>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;font-weight:700;font-size:18px;color:var(--head);padding:14px 16px}
.filters>summary::-webkit-details-marker{display:none}
.filters .fbody{padding:0 16px 14px;display:grid}
.freset{background:none;border:0;padding:0;color:var(--act);font-size:13.5px;cursor:pointer;text-decoration:underline}
.filters .freset{position:absolute;right:16px;top:18px}
.fg{border-top:1px solid var(--line);padding:2px 0 8px}
.fg>summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:16px;color:var(--head);padding:10px 0 6px}
.fg>summary::-webkit-details-marker{display:none}
.fg>summary svg{font-size:18px;transform:rotate(90deg);transition:transform .15s}
.fg[open]>summary svg{transform:rotate(-90deg)}
.fg label{display:flex;align-items:center;gap:5px;padding:6px 0;font-size:14.5px;cursor:pointer}
.fg label:hover{color:var(--act)}
.fg input[type=checkbox]{order:3;margin:0 0 0 auto;width:18px;height:18px;accent-color:var(--act)}
.fg label span{color:var(--muted);font-size:13.5px}
.fg label span::before{content:"("}
.fg label span::after{content:")"}
.fg select{width:100%;padding:9px 12px;border:1px solid var(--line2);border-radius:999px;background:var(--card);margin:2px 0 6px}
.fhelp{font-size:13.5px;color:var(--muted);margin:0;border-top:1px solid var(--line);padding-top:12px}
.fhelp a{color:var(--act);font-weight:600}
@media (min-width:1000px){.filters{position:sticky;top:calc(var(--hh,58px) + 12px)}.filters>summary{pointer-events:none}.filters>summary svg{display:none}}
.lh{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:2px 14px;padding-bottom:8px;border-bottom:1px solid var(--line2);margin-bottom:12px}
.lh h2{font-size:clamp(20px,1.7vw,24px);font-weight:700}
.lh span{color:var(--muted);font-size:14px}
.chips{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin-bottom:12px;padding:1px}
.chips button{flex:0 0 auto;display:inline-flex;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:6px;padding:7px 12px;font-size:13.5px;cursor:pointer;color:var(--ink)}
.chips button svg{font-size:18px;color:var(--muted);stroke-width:1.8}
.chips button:hover{border-color:var(--act)}
.chips button.on{border-color:var(--act);box-shadow:inset 0 0 0 1px var(--act);font-weight:700}
.chips button.on svg{color:var(--act)}
.toolbar{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin:0 0 12px;font-size:13.5px}
.toolbar .count{font-weight:700}
.toolbar label{display:flex;align-items:center;gap:8px;font-weight:700}
.toolbar select{padding:7px 12px;border:1px solid var(--line2);border-radius:999px;background:var(--card);color:var(--ink);font-weight:400}
.tiles{display:flex;flex-direction:column;gap:12px}
.tile{position:relative;background:var(--card);border:1px solid var(--edge);border-radius:var(--r);display:grid;grid-template-columns:96px 1fr;gap:8px 14px;padding:12px}
.tile:hover{box-shadow:0 4px 16px rgba(20,22,58,.13)}
.tile.pick{box-shadow:0 0 0 2px var(--y)}
.tile .ph img{width:100%;height:auto;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:4px}
.tile .name{font-size:15px;font-weight:600;color:var(--ink);line-height:1.35;text-decoration:none;display:block}
.tile .name::after{content:"";position:absolute;inset:0}
.tile:hover .name{text-decoration:underline}
.rt{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;margin-top:4px}
.stars{font-size:15px;letter-spacing:1px;background:linear-gradient(90deg,#e6a700 calc(var(--v)/5*100%),var(--line2) calc(var(--v)/5*100%));-webkit-background-clip:text;background-clip:text;color:transparent}
.lv{font-size:12.5px;font-weight:700;color:var(--ink);margin-left:5px}
.btag{display:inline-block;font-size:12px;font-weight:700;background:var(--y);color:var(--black);border-radius:4px;padding:1px 7px;white-space:nowrap}
.btag.bdg{background:var(--hdr);color:#fff}
.pts{margin:7px 0 0;padding-left:18px;font-size:13.5px;display:grid;gap:2px}
.pts li::marker{color:var(--muted)}
.nshops{font-size:13.5px;color:var(--ok);font-weight:600;display:flex;align-items:center;gap:6px;margin-top:8px}
.nshops svg{font-size:17px}
.tile .buy{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 12px}
.price small{font-size:13px;color:var(--muted);margin-right:5px}
.price b{font-weight:700;font-size:20px;color:var(--price);white-space:nowrap}
.tile .cmp{position:relative;z-index:1;display:flex;align-items:center;gap:8px;font-size:13px;color:var(--muted);cursor:pointer;flex-basis:100%}
.tile .cmp input{width:16px;height:16px;accent-color:var(--act);margin:0}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:7px;background:var(--y);color:var(--black);font-weight:700;border:0;border-radius:999px;padding:9px 20px;text-decoration:none;cursor:pointer;min-height:40px}
.btn:hover{background:var(--yd)}
.btn.ghost{background:transparent;color:var(--act);border:1.5px solid var(--act)}
.btn.ghost:hover{background:var(--soft)}
.tile:hover .btn.ghost{background:var(--act);color:var(--card)}
.pickline{grid-column:1/-1;justify-self:start;font-size:13px;font-weight:700;background:var(--hdr);color:var(--y);border-radius:4px;padding:3px 10px}
@media (min-width:760px){
 .tile{grid-template-columns:150px 1fr 230px;gap:6px 18px;padding:14px}
 .tile .buy{grid-column:3;flex-direction:column;align-items:stretch;justify-content:flex-start;gap:10px}
 .tile .cmp{flex-basis:auto}
}
.empty{background:var(--card);border:1px dashed var(--line2);border-radius:var(--r);padding:22px;text-align:center;color:var(--muted)}

/* compare bar + dialog */
.cmpbar{border:1px solid var(--edge);position:fixed;left:50%;bottom:14px;transform:translate(-50%,160%);z-index:40;display:flex;gap:10px;align-items:center;background:var(--hdr);color:#fff;border-radius:8px;padding:8px 8px 8px 16px;box-shadow:0 12px 40px rgba(13,15,18,.35);transition:transform .2s;font-weight:700;font-size:14px;max-width:calc(100% - 20px);visibility:hidden}
.cmpbar.on{transform:translate(-50%,0);visibility:visible}
.cmpbar .x{background:none;border:0;color:#fff;font-size:18px;cursor:pointer;padding:6px 8px}
.cmpbar .btn:disabled{opacity:.45;cursor:default}
dialog{width:min(860px,calc(100% - 20px));max-height:calc(100% - 20px);border:1px solid var(--edge);border-radius:12px;padding:0;color:var(--ink);background:var(--card)}
dialog::backdrop{background:rgba(13,15,18,.6)}
.dlg-h{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--card);z-index:1}
.dlg-h h3{font-weight:700;font-size:20px}
.dlg-b{padding:16px}
.cvh{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.cvh>div{display:grid;justify-items:center;text-align:center;gap:3px}
.cvh img{width:100%;max-width:170px;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:8px}
.cvh b{line-height:1.2}
.cvh .pr{font-weight:700;font-size:24px;color:var(--price)}
.cvh small{color:var(--muted);font-size:12.5px}
.cvt{font-weight:700;font-size:18px;margin:18px 0 8px}
.cvp{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.cvp>div{background:var(--hl);border:1px solid var(--hlb);border-radius:var(--r);padding:10px 12px}
.cvp p{margin:0 0 5px;font-size:14px}
.cvp ul{margin:0;padding-left:18px;font-size:14px;display:grid;gap:3px}
.cvv{margin:12px 0 0;background:var(--soft);border-radius:var(--r);padding:10px 12px;font-size:14.5px}
.tbl{width:100%;border-collapse:collapse;font-size:14.5px}
.tbl th,.tbl td{padding:10px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.tbl th{width:24%;color:var(--muted);font-weight:700;font-size:13.5px}
.tbl th small{display:block;font-weight:500;font-size:12px}
.tbl td.win{font-weight:700}
.okdot{display:inline-grid;place-items:center;width:19px;height:19px;border-radius:50%;background:var(--ok);color:#fff;font-size:12px;vertical-align:-3px;margin-right:4px}

/* product page */
.crumbs{font-size:13.5px;padding-block:14px 12px;margin:0}
.crumbs a{color:inherit;text-decoration:none}
.crumbs a:hover{text-decoration:underline}
.crumbs i{font-style:normal;color:var(--muted);margin-inline:6px}
.pgrid{display:grid;gap:12px;align-items:start}
@media (min-width:1000px){.pgrid{grid-template-columns:1fr 340px}}
.pmain{display:grid;gap:18px;padding:14px}
@media (min-width:760px){.pmain{grid-template-columns:minmax(240px,440px) 1fr;padding:16px;gap:24px}}
.gal{display:grid;place-items:center;align-self:start}
.gal img{width:100%;max-width:440px;height:auto;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:4px}
.pinfo h1{font-size:clamp(19px,1.6vw,22px);font-weight:700;line-height:1.3}
.pinfo .for{margin:12px 0 0}
.pf{font-weight:700;margin:14px 0 0}
.pinfo .pts{font-size:14.5px;gap:5px}
.more{display:inline-flex;align-items:center;gap:4px;color:var(--act);margin-top:12px;font-size:14.5px}
.more svg{transform:rotate(90deg);font-size:16px}
.pside{display:grid;gap:10px}
.buybox{padding:16px;display:grid;gap:12px}
.bigp{display:flex;align-items:flex-start;gap:8px;color:var(--price);line-height:1}
.bigp small{align-self:flex-end;color:var(--muted);font-size:14px;line-height:1.5}
.bigp b{font-size:42px;font-weight:700;letter-spacing:-.01em}
.bigp sup{font-size:17px;font-weight:700;margin-top:3px}
.buybox .rng{margin:0;font-size:13.5px;color:var(--muted)}
.buybox .rng b{color:var(--ink)}
.buybox .btn{width:100%;min-height:46px;font-size:16px}
.sidec{padding:12px 16px;font-size:14.5px}
.sidec a{color:var(--act)}
.sidec b.red{color:var(--price)}
.sidec h3{font-size:18px;font-weight:700;padding-bottom:8px;border-bottom:1px solid var(--line);margin-bottom:12px}
.chipl{display:flex;width:fit-content;align-items:center;gap:7px;background:var(--soft);border-radius:4px;padding:5px 9px;font-size:13.5px;font-weight:600;margin:0 0 8px}
.chipl svg{font-size:17px}
.chipl.ok{color:var(--ok)}
.sidec .wa{display:inline-flex;gap:7px;align-items:center;color:var(--ok);font-weight:600;text-decoration:none;margin-top:4px}
.sidec .wa:hover{text-decoration:underline}
.pbar{position:fixed;left:0;right:0;top:var(--hh,58px);z-index:25;background:var(--card);box-shadow:0 2px 10px rgba(20,22,58,.18);transform:translateY(-120%);transition:transform .2s;visibility:hidden}
.pbar.on{transform:none;visibility:visible}
.pbar .wrap{display:flex;align-items:center;gap:12px;padding-block:7px}
.pbar img{width:36px;height:36px;object-fit:contain;background:#fff;border-radius:4px}
.pbar .nm{font-size:14px;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}
.pbar .pr{font-weight:700;font-size:20px;color:var(--price);white-space:nowrap}
.pbar .btn{min-height:36px;padding:6px 16px;white-space:nowrap}
@media (max-width:520px){.pbar img{display:none}}
.offers{overflow:hidden}
.offers h2{font-weight:700;font-size:18px;padding:14px 16px;border-bottom:1px solid var(--line)}
.offers h2 small{font-weight:400;font-size:14px;color:var(--muted);margin-left:8px}
.ohead{display:none}
.offer{display:grid;grid-template-columns:1fr auto;grid-template-areas:"sh pr" "st pr" "btn btn";gap:4px 12px;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line)}
.offer:hover{background:var(--soft)}
.offer .sh{grid-area:sh;display:flex;align-items:center;gap:10px;min-width:0}
.offer .st{grid-area:st;padding-left:50px}
.offer .pr{grid-area:pr;font-weight:700;font-size:20px;color:var(--price);text-align:right;white-space:nowrap}
.offer .btn{grid-area:btn}
.offer .ic{width:40px;height:40px;border-radius:50%;background:var(--soft);display:grid;place-items:center;font-size:19px;color:var(--muted)}
.offer .sn{font-weight:700;color:var(--ink);line-height:1.25}
.offer .meta{display:flex;flex-wrap:wrap;gap:2px 10px;font-size:12.5px;color:var(--muted)}
.offer .instock{color:var(--ok);font-weight:600;font-size:13.5px;display:inline-flex;align-items:center;gap:6px}
.offer .instock svg{font-size:16px}
.offer .trusted{color:var(--muted);font-weight:600;font-size:12.5px;display:inline-flex;align-items:center;gap:3px}
.offer .trusted svg{color:var(--ok);font-size:14px;stroke-width:3}
.offer .cheap{display:block;font-size:11.5px;font-weight:700;line-height:1.2;color:var(--ok)}
@media (min-width:700px){
 .offer,.ohead{grid-template-columns:minmax(0,1fr) 170px 150px 190px;grid-template-areas:"sh st pr btn";gap:4px 18px}
 .offer .st{padding-left:0}
 .ohead{display:grid;padding:8px 16px;background:var(--soft);border-bottom:1px solid var(--line);font-size:12.5px;font-weight:700;color:var(--muted)}
 .ohead span:nth-child(3){text-align:right}
}
details.moreoffers>summary{list-style:none;cursor:pointer;padding:12px 16px;font-weight:600;color:var(--act);text-align:center;text-decoration:underline}
details.moreoffers>summary::-webkit-details-marker{display:none}
details.moreoffers[open]>summary{display:none}
.offers .note,.note{font-size:12.5px;color:var(--muted);margin:0}
.offers .note{padding:10px 16px}
.cols{display:grid;gap:12px;align-items:start}
@media (min-width:900px){.cols{grid-template-columns:1fr 1fr}}
.acc>summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;font-size:18px;font-weight:700;color:var(--head);padding:14px 16px}
.acc>summary::-webkit-details-marker{display:none}
.acc>summary svg{font-size:20px;transform:rotate(90deg);transition:transform .15s}
.acc[open]>summary svg{transform:rotate(-90deg)}
.acc .in{padding:0 16px 16px;display:grid;gap:12px}
.acc .tbl{border-top:1px solid var(--line)}
.pickif{background:var(--hl);border:1px solid var(--hlb);border-radius:var(--r);padding:10px 12px}
.pickif p{margin:0 0 4px;font-weight:700}
.pickif ul{margin:0;padding-left:18px;display:grid;gap:3px}
.pc{list-style:none;margin:0;padding:0;display:grid;gap:5px}
.pc li{padding-left:24px;position:relative}
.pc li::before{position:absolute;left:0;top:1px;width:17px;height:17px;border-radius:50%;display:grid;place-items:center;font-size:12px;font-weight:900;color:#fff}
.pc .pro::before{content:"+";background:var(--ok)}
.pc .con::before{content:"−";background:var(--warn)}
.linkrow{display:flex;flex-wrap:wrap;gap:8px}

/* quiz, vote, soon */
.quiz .in,.vote .in{padding:16px;display:grid;gap:12px}
.qstep p{margin:0 0 8px;font-weight:700}
.qopts,.vote .opts{display:flex;flex-wrap:wrap;gap:8px}
.qopts button,.vote .opts button{background:var(--card);border:1.5px solid var(--line2);border-radius:20px;padding:9px 15px;font-weight:600;cursor:pointer;min-height:42px;display:inline-flex;align-items:center;gap:8px}
.qopts svg,.vote .opts svg{font-size:19px;stroke-width:1.7;color:var(--muted)}
.qopts button:hover,.vote .opts button:hover{border-color:var(--acc);background:var(--soft)}
.vote .opts button:disabled{opacity:.6;cursor:wait}
.qres{display:grid;grid-template-columns:88px 1fr;gap:12px;align-items:center;background:var(--hl);border:1px solid var(--hlb);border-radius:var(--r);padding:10px}
.qres img{width:88px;height:88px;object-fit:contain;background:#fff;border-radius:8px}
.qres b{display:block;font-size:17px}
.qres .btn{margin-top:6px}
.qagain{background:none;border:0;padding:0;color:var(--link);font-weight:700;cursor:pointer;text-decoration:underline;justify-self:start}
.bars{display:grid;gap:9px}
.barrow .lab{display:flex;justify-content:space-between;font-weight:700;font-size:14.5px}
.barrow .lab span:last-child{color:var(--muted);font-weight:600}
.barrow .track{height:12px;border-radius:6px;background:var(--soft);border:1px solid var(--line);overflow:hidden;margin-top:3px}
.barrow .fill{height:100%;background:var(--y);width:0;transition:width .7s}
.barrow.mine .lab span:first-child::after{content:" (vote dyalek)";color:var(--ok);font-size:12.5px}
.vnote{font-size:13px;color:var(--muted);margin:0}
.vfollow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;background:var(--soft);border-radius:var(--r);padding:10px 12px;font-weight:700}
.soon{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;list-style:none;margin:0;padding:0}
.soon li{background:var(--card);border:1px solid var(--edge);border-radius:var(--r);padding:14px;display:flex;align-items:center;gap:10px;font-weight:700}
.soon li svg{font-size:24px;stroke-width:1.6;color:var(--muted)}
.soon li em{margin-left:auto;font-style:normal;font-size:12px;font-weight:700;background:var(--soft);border:1px solid var(--line);border-radius:4px;padding:1px 7px}
.cta{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;border:1px solid var(--edge);background:var(--hdr);color:#fff;border-radius:var(--r);padding:16px 18px}
.cta b{font-weight:700;font-size:18px}
.cta .btn.ghost{background:transparent;color:#fff;border-color:#fff}

/* follow bar after coming back from a shop */
.fbar{border:1px solid var(--edge);position:fixed;left:10px;right:10px;top:118px;z-index:45;max-width:540px;margin:0 auto;display:flex;gap:10px;align-items:center;background:var(--hdr);color:#fff;border-radius:8px;padding:9px 9px 9px 14px;box-shadow:0 12px 40px rgba(13,15,18,.35);transform:translateY(-220%);transition:transform .25s;font-weight:700;font-size:14px}
.fbar.on{transform:none}
.fbar .btn{margin-left:auto;min-height:36px;padding:7px 12px}
.fbar button.x{background:none;border:0;color:#fff;font-size:18px;cursor:pointer;padding:4px 6px}

/* footer */
footer{margin-top:28px;border-top:1px solid var(--edge);background:var(--hdr);color:#cdd6e2;font-size:14px;padding-block:28px 34px}
.fgrid{display:grid;gap:22px}
@media (min-width:800px){.fgrid{grid-template-columns:2fr 1fr 1fr}}
footer h4{color:#fff;margin:0 0 8px;font-size:14.5px}
footer ul{list-style:none;margin:0;padding:0;display:grid;gap:6px}
footer a{text-decoration:none}
footer a:hover{color:#fff;text-decoration:underline}
footer .social{display:flex;gap:8px;margin-top:12px}
footer .social a{display:grid;place-items:center;width:38px;height:38px;border-radius:8px;border:1px solid rgba(255,255,255,.28);font-size:18px}
.fine{margin:22px 0 0;padding-top:16px;border-top:1px solid rgba(255,255,255,.16);font-size:13px;display:flex;flex-wrap:wrap;gap:8px 20px;justify-content:space-between}
.prose{max-width:760px;padding-block:24px 30px}
.prose h1{font-weight:700;font-size:32px;margin-bottom:12px}
.prose a{color:var(--link)}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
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
// home banner: tap a budget, the card shows the mouse for it
var hb=$$('.hb'),hr=$('.hres'),hdEl=d.getElementById('cmpdata');
if(hb.length&&hr&&hdEl){var hdat=JSON.parse(hdEl.textContent);
 hb.forEach(function(a){a.addEventListener('click',function(ev){var p=hdat[a.dataset.k];if(!p)return;ev.preventDefault();
  hb.forEach(function(x){x.classList.toggle('on',x===a);x.setAttribute('aria-pressed',x===a?'true':'false')});
  hr.href=p.url;$('.hlab b',hr).textContent=p.tier;var im=$('img',hr);im.src=p.img;im.alt=p.name;$('.nm',hr).textContent=p.name;
  $('.st',hr).innerHTML='<span class="stars" style="--v:'+p.lv+'">★★★★★</span><span class="lv">'+String(p.lv).replace('.',',')+'/5</span>';
  $('.why',hr).textContent=p.why;$('.prv',hr).textContent=p.price;$('.nsh',hr).textContent='F stock f '+p.n+' boutique'+(p.n>1?'s':'')})})}
// light / dark switch
var tg=$('.tgl');if(tg){tg.addEventListener('click',function(){var r=d.documentElement,cur=r.dataset.theme||'light',nx=cur==='dark'?'light':'dark';r.dataset.theme=nx;ls('sm_theme',nx)})}
// "checked X days ago"
var days=Math.max(0,Math.floor((Date.now()-new Date(CHECKED+'T12:00:00').getTime())/864e5));
var ago=days===0?'lyoum':(days===1?'lbare7':'9bel '+days+' iyam');
$$('.ago').forEach(function(el){el.textContent=ago});
// shop clicks: count them, and offer a follow when the visitor comes back
var away=false,fbar=$('.fbar');
$$('a[data-shop]').forEach(function(a){a.addEventListener('click',function(){beacon('/click',{p:a.dataset.p,s:a.dataset.shop,r:tag});away=true})});
d.addEventListener('visibilitychange',function(){if(d.visibilityState==='visible'&&away&&fbar&&!ls('sm_fbar')){ls('sm_fbar','1');fbar.hidden=false;requestAnimationFrame(function(){fbar.classList.add('on')})}});
if(fbar){$('.x',fbar).addEventListener('click',function(){fbar.classList.remove('on')})}

// ---- listing: search, filters, budget, sort ----
var tiles=$$('.tile'),list=$('.tiles');
if(list){
 var fbox=$('.filters'),search=$('.search input'),sortSel=$('#sort'),budSel=$('#budget'),count=$('.count'),empty=$('.empty');
 if(matchMedia('(min-width:1000px)').matches)fbox.open=true;
 function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'')}
 function apply(){
  var groups={};$$('input[type=checkbox]:checked',fbox).forEach(function(c){(groups[c.name]=groups[c.name]||[]).push(c.value)});
  var b=+budSel.value||0,term=norm(search.value.trim()),shown=[],pick=null;
  tiles.forEach(function(t){var D=t.dataset,ok=true;
   if(groups.wire&&groups.wire.indexOf(D.wire)<0)ok=false;
   if(groups.use&&!groups.use.some(function(u){return D.uses.split(' ').indexOf(u)>-1}))ok=false;
   if(groups.brand&&groups.brand.indexOf(D.brand)<0)ok=false;
   if(b&&+D.price>b)ok=false;
   if(term&&norm(D.name+' '+D.brand+' '+(D.wire==='wl'?'bla khit sans fil wireless':'b lkhit filaire')+' '+D.uses).indexOf(term)<0)ok=false;
   t.hidden=!ok;t.classList.remove('pick');var pl=$('.pickline',t);if(pl)pl.remove();
   if(ok){shown.push(t);if(b&&(!pick||+D.price>+pick.dataset.price))pick=t}});
  var s=sortSel.value;
  shown.sort(function(x,y){var X=x.dataset,Y=y.dataset;return s==='desc'?Y.price-X.price:(s==='level'?(Y.level-X.level)||(X.price-Y.price):X.price-Y.price)});
  shown.forEach(function(t,i){t.style.order=i+1});
  if(pick){pick.style.order=0;pick.classList.add('pick');var p=d.createElement('div');p.className='pickline';p.textContent='Ahsan khtiyar l budget dyalek ('+b+' DH)';pick.insertBefore(p,pick.firstChild)}
  count.textContent=shown.length+' souris';empty.hidden=shown.length>0;
 }
 $$('input,select',fbox).forEach(function(el){el.addEventListener('change',apply)});
 sortSel.addEventListener('change',apply);search.addEventListener('input',apply);
 $('.search').addEventListener('submit',function(ev){ev.preventDefault();apply();$('#top').scrollIntoView()});
 $$('.freset').forEach(function(r){r.addEventListener('click',function(){$$('input[type=checkbox]',fbox).forEach(function(c){c.checked=false});budSel.value='';search.value='';apply()})});
 var chips=$$('.chips button');
 function cin(c){var p=c.dataset.f.split('=');return $('input[name="'+p[0]+'"][value="'+p[1]+'"]',fbox)}
 function sync(){chips.forEach(function(c){var i=cin(c),on=!!(i&&i.checked);c.classList.toggle('on',on);c.setAttribute('aria-pressed',on?'true':'false')})}
 chips.forEach(function(c){c.addEventListener('click',function(){var i=cin(c);if(i){i.checked=!i.checked;apply();sync()}})});
 fbox.addEventListener('change',sync);$$('.freset').forEach(function(r){r.addEventListener('click',sync)});
 if(q.get('q')){search.value=q.get('q')}
 if(q.get('b')&&$('option[value="'+q.get('b')+'"]',budSel)){budSel.value=q.get('b')}
 apply();
 if(q.get('q')||q.get('b'))$('#top').scrollIntoView();
}

// ---- compare ----
var dataEl=d.getElementById('cmpdata'),data=dataEl?JSON.parse(dataEl.textContent):{},sel=[],bar=$('.cmpbar'),dlg=$('dialog');
function stars(v){return '<span class="stars" style="--v:'+v+'">★★★★★</span><span class="lv">'+String(v).replace('.',',')+'/5</span>'}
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
 $$('.cmp input').forEach(function(c){c.addEventListener('change',function(){var k=c.value;
  if(c.checked){if(sel.length===2){var old=sel.shift(),oc=$('.cmp input[value="'+old+'"]');if(oc)oc.checked=false}sel.push(k)}else{sel=sel.filter(function(x){return x!==k})}updBar()})});
 $('.x',bar).addEventListener('click',function(){sel=[];$$('.cmp input').forEach(function(c){c.checked=false});updBar()});
 $('.go',bar).addEventListener('click',openCmp);
 $('.close',dlg).addEventListener('click',function(){dlg.close()});
 dlg.addEventListener('click',function(ev){if(ev.target===dlg)dlg.close()});
 var m=location.hash.match(/^#cmp=([\w]+),([\w]+)$/);
 if(m&&data[m[1]]&&data[m[2]]){sel=[m[1],m[2]];sel.forEach(function(k){var c=$('.cmp input[value="'+k+'"]');if(c)c.checked=true});updBar();openCmp()}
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
  res.innerHTML=p?'<div class="qres"><img src="'+p.img+'" alt=""><div><small>Hadi li tnasbek:</small><b>'+p.name+'</b>'+p.price+', '+p.tier+'<br><a class="btn" href="'+p.url+'">Chouf les prix</a></div></div>':'<p>Ma l9inach souris b had l budget.</p>';
  res.hidden=false;again.hidden=false}
 again.addEventListener('click',function(){ans={};steps.forEach(function(s,i){s.hidden=i>0});res.hidden=true;again.hidden=true})}

// ---- vote ----
var vb=$('.vote');
if(vb&&API){vb.hidden=false;var opts=$('.opts',vb),out=$('.vres',vb);
 var dev=ls('sm_dev');if(!dev){dev=(crypto.randomUUID?crypto.randomUUID():String(Math.random()).slice(2)+Date.now());ls('sm_dev',dev)}
 var mine=ls('sm_vote');
 function draw(r){var t=0,c=r.counts||{};Object.keys(c).forEach(function(k){t+=c[k]});
  out.innerHTML='<div class="bars">'+$$('button',opts).map(function(b){var k=b.dataset.v,n=c[k]||0,pc=t?Math.round(n*100/t):0;return '<div class="barrow'+(k===mine?' mine':'')+'"><div class="lab"><span>'+b.dataset.l+'</span><span>'+pc+'% ('+n+')</span></div><div class="track"><div class="fill" data-w="'+pc+'"></div></div></div>'}).join('')+'</div><p class="vnote">'+t+' vote f total.</p><div class="vfollow"><span>Li rb7at ghadi tji f Reel. Follow bach matfoutekch.</span><a class="btn" href="'+H.ig+'" target="_blank" rel="noopener">Follow @forze.oussama</a></div>';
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
WA_TEXT = "Ahsan souris gaming l kol budget f lMaghrib, b les prix dyal les boutiques 👇 " + SITE_URL + "?r=whatsapp"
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
{meta}{rob}{extra}<meta name="theme-color" content="#0c0e8c">
<meta name="color-scheme" content="light">
<meta name="darkreader-lock">
<script>try{{var t=localStorage.getItem('sm_theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/InterDisplay-Black.woff" as="font" type="font/woff" crossorigin>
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
    setup = (f'<a href="{root}setup.html">{I["setup"]}Setup kamel</a>' if SETUP_LIVE else f'<span>{I["setup"]}Setup kamel<small>9rib</small></span>')
    soon = "".join(f'<span>{I[c["id"]]}{e(c["name"].replace(" gaming", ""))}<small>9rib</small></span>' for c in d["coming"] if c["id"] != "setup")
    return f"""<header class="hdr"><div class="wrap">
  <a class="logo" href="{root or './'}">SETUP MOTAFAR</a>
  <form class="search" action="{root or './'}" method="get" role="search">
    <input type="search" name="q" placeholder="9elleb 3la souris: G305, Razer, bla khit" aria-label="9elleb 3la souris" autocomplete="off">
    <button type="submit" aria-label="9elleb">{I['search']}</button>
  </form>
  <nav class="hnav" aria-label="Raccourcis"><a class="hl" href="{root}#top">{I['cmp']}Compari</a><a class="hl" href="{root}#quiz">{I['quiz']}Quiz</a><a class="hl fol" href="{IG_URL}" {EXT}>{I['ig']}Follow</a></nav>
</div></header>
<nav class="cats" aria-label="Catégories"><div class="wrap"><a href="{root or './'}"{cur}>{I['mouse']}Souris</a>{setup}{soon}</div></nav>
<a class="promo" href="{IG_URL}" {EXT}>{I['ig']}<span>Follow <b>@{e(IG)}</b> f Instagram bach matfoutekch la liste jaya</span></a>
<div class="fbar" role="status" hidden><span>Mzyan? Follow bach tchouf la liste jaya.</span><a class="btn" href="{IG_URL}" {EXT}>Follow</a><button class="x" type="button" aria-label="Sedd">✕</button></div>"""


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
      <p style="margin:12px 0 0;max-width:34em">Ahsan gear gaming l kol budget f lMaghrib, b les prix dyal les boutiques marocaines. Dyal <a href="{IG_URL}" {EXT}>ForZe Oussama</a>.</p>
      <div class="social"><a href="{e(C['youtube'])}" {EXT} aria-label="YouTube">{I['yt']}</a><a href="{IG_URL}" {EXT} aria-label="Instagram">{I['ig']}</a><a href="{WA_URL}" {EXT} aria-label="Partager f WhatsApp">{I['wa']}</a></div></div>
    <div><h4>Pages</h4><ul><li><a href="{root or './'}">Top souris</a></li><li><a href="{root}#quiz">Chno souris tnasbek?</a></li><li><a href="{root}#vote">Vote</a></li><li><a href="{root}confidentialite.html">Confidentialité</a></li></ul></div>
    <div><h4>9rib</h4><ul>{soon}</ul></div>
  </div>
  <p class="fine"><span>Akhir check dyal les prix: {e(d['checked_label'])}. Les prix kaytbedlo dghya: chouf l prix w stock f site dyal l boutique 9bel ma techri. Ma kayn 7ta lien affilié.</span><button class="tgl" type="button">{I['sun']} Bdel l lon: clair / sombre</button></p>
</div></footer>
{js}
</body>
</html>
"""


# ---------- per-product data ----------
cmp = {}
for t in tiers:
    k = t["product"]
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
lo, hi = best(tiers[0]["product"]), best(tiers[-1]["product"])
btiles, ptiles, ld_items = [], [], []
for i, t in enumerate(tiers, 1):
    k = t["product"]
    p = P[k]
    o = p["offers"]
    bl = budget_label(t)
    btiles.append(f'<a class="bt" href="souris/{k}.html"><span class="b">{num(t["id"])} DH</span>{img(k, eager=i <= 4, size=200)}'
                  f'<span class="n">{e(p["name"])}</span><span class="s">{stars(p.get("level", 0))}</span><span class="p">{dh(o[0]["price"])}</span></a>')
    badge = f' <span class="btag bdg">{e(p["badge"])}</span>' if p.get("badge") else ""
    ptiles.append(f"""<article class="tile" data-k="{k}" data-name="{e(p['name'])}" data-brand="{e(p.get('brand_key', ''))}" data-price="{o[0]['price']}" data-level="{p.get('level', 0)}" data-wire="{'wl' if p.get('wireless') else 'wired'}" data-uses="{' '.join(tags(p)[1:])}">
  <div class="ph">{img(k, size=300)}</div>
  <div class="info"><a class="name" href="souris/{k}.html">{e(p['name'])}</a>
    <div class="rt"><span>{stars(p.get('level', 0))}</span><span class="btag">{bl}</span>{badge}</div>
    <ul class="pts">{''.join(f'<li>{e(x)}</li>' for x in spec_lines(p))}<li>Mzyana l: {e(p['for_'])}</li></ul>
    <div class="nshops">{I['truck']}F stock f {shops_word(p['stores_in_stock'])}</div></div>
  <div class="buy"><div class="price"><small>men</small><b>{dh(o[0]['price'])}</b></div>
    <span class="btn ghost" aria-hidden="true">Chouf les prix</span>
    <label class="cmp"><input type="checkbox" value="{k}"> Compari</label></div>
</article>""")
    src = img_src(k)
    ld_items.append({"@type": "ListItem", "position": i, "url": f"{SITE_URL}souris/{k}.html", "name": p["name"]})


def fcount(pred):
    return sum(1 for t in tiers if pred(P[t["product"]]))


brands = sorted({P[t["product"]].get("brand_key", "") for t in tiers})
filters = f"""<details class="filters panel">
  <summary>{I['filter']} Filtres</summary>
  <div class="fbody">
    <button class="freset" type="button">Msa7 les filtres</button>
    <details class="fg" open><summary>Budget dyalek{I['chev']}</summary><select id="budget" aria-label="Budget dyalek"><option value="">Kolchi</option>{''.join(f'<option value="{t["id"]}">7tal {num(t["id"])} DH</option>' for t in tiers)}</select></details>
    <details class="fg" open><summary>Khit{I['chev']}</summary>
      <label><input type="checkbox" name="wire" value="wired"> B lkhit <span>{fcount(lambda p: not p.get('wireless'))}</span></label>
      <label><input type="checkbox" name="wire" value="wl"> Bla khit <span>{fcount(lambda p: p.get('wireless'))}</span></label></details>
    <details class="fg" open><summary>Chno katl3ab?{I['chev']}</summary>
      <label><input type="checkbox" name="use" value="fps"> FPS (CS2, Valorant, CoD) <span>{fcount(lambda p: 'fps' in tags(p))}</span></label>
      <label><input type="checkbox" name="use" value="mmo"> MMO / MOBA <span>{fcount(lambda p: 'mmo' in tags(p))}</span></label>
      <label><input type="checkbox" name="use" value="debutant"> Ba9i kanbda <span>{fcount(lambda p: 'debutant' in tags(p))}</span></label></details>
    <details class="fg" open><summary>Marque{I['chev']}</summary>{''.join(f'<label><input type="checkbox" name="brand" value="{e(b)}"> {e(b)} <span>{fcount(lambda p, b=b: p.get("brand_key") == b)}</span></label>' for b in brands)}</details>
    <p class="fhelp">Ma3reftich chno tkhtar? <a href="#quiz">Jaweb 3la 3 so2alat</a>.</p>
  </div>
</details>"""
chips = "".join(f'<button type="button" data-f="{f}" aria-pressed="false">{I[ic]}{e(lab)}</button>' for f, ic, lab in
                [("wire=wl", "wl", "Bla khit"), ("wire=wired", "wire", "B lkhit"), ("use=fps", "dpi", "FPS"), ("use=mmo", "mouse", "MMO / MOBA"),
                 ("use=debutant", "quiz", "Ba9i kanbda")] + [(f"brand={b}", "tag", b) for b in brands])

budgets_q = "".join(f'<button type="button" data-v="{t["id"]}">{num(t["id"])} DH</button>' for t in tiers)
quiz = f"""<section class="sec quiz panel" id="quiz" aria-labelledby="qz" hidden><div class="in">
  <div class="sec-h" style="margin:0"><h2 id="qz">Chno souris tnasbek?</h2><p>3 so2alat, w ngolo lik ahsan wa7da.</p></div>
  <div class="qstep" data-q="b"><p>1. Ch7al l budget dyalek?</p><div class="qopts">{budgets_q}</div></div>
  <div class="qstep" data-q="w" hidden><p>2. B lkhit wla bla khit?</p><div class="qopts"><button type="button" data-v="wired">B lkhit</button><button type="button" data-v="wl">Bla khit</button><button type="button" data-v="any">Kif kif</button></div></div>
  <div class="qstep" data-q="g" hidden><p>3. Chno katl3ab ktar?</p><div class="qopts"><button type="button" data-v="FPS">FPS (Valorant, CS2, CoD)</button><button type="button" data-v="MMO">MMO / MOBA</button><button type="button" data-v="all">Chwiya mn kolchi</button></div></div>
  <div class="qout" hidden></div>
  <button class="qagain" type="button" hidden>3awed mn lowel</button>
</div></section>"""
vote_btns = "".join(f'<button type="button" data-v="{e(v["id"])}" data-l="{e(v["label"])}">{I.get(v["id"], "")}{e(v["label"])}</button>' for v in d["vote"])
coming = "".join(f'<li>{I.get(c["id"], "")}{e(c["name"])}<em>9rib</em></li>' for c in d["coming"])
reel = ""
if d.get("reel_url"):
    reel = f'<section class="sec cta"><b>Chouf l Reel fin chra7t kol souris</b><a class="btn" href="{e(d["reel_url"])}" {EXT}>Chouf l Reel</a></section>'

def _pick(badge, fallback):
    for t in tiers:
        if P[t["product"]].get("badge") == badge:
            return t["product"]
    return tiers[fallback]["product"]


hk = _pick("Ahsan khtiyar", 1)
ht = next(t for t in tiers if t["product"] == hk)
hbud = "".join(f'<a class="hb{" on" if t["product"] == hk else ""}" href="souris/{t["product"]}.html" data-k="{t["product"]}" role="button" '
               f'aria-pressed="{"true" if t["product"] == hk else "false"}">{num(t["id"])} DH</a>' for t in tiers)
title = f"Top {N} souris gaming l kol budget f lMaghrib (2026) | Setup Motafar"
desc = f"Top {N} souris gaming men {lo} 7tal {hi} DH. Compari les prix dyal {d['stores_checked']} boutique marocaine w chouf fin kayna f stock."
ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Top {N} souris gaming f lMaghrib", "itemListElement": ld_items}
index = f"""{head(title, desc, extra=og_tags('Ahsan souris gaming l kol budget f lMaghrib', desc))}
{header()}
<main class="wrap">
<section class="hero">
  <div class="htxt"><span class="tag">{d['stores_checked']} boutique marocaine checkina</span>
    <h1>Ahsan souris gaming l kol budget f lMaghrib</h1>
    <p>Khtar budget dyalek, w chouf ahsan souris li t9der tchriha bih w fin kayna b ar5es prix.</p>
    <p class="hq" id="hq">Ch7al l budget dyalek?{I['chev']}</p>
    <div class="hbud" role="group" aria-labelledby="hq">{hbud}</div></div>
  <div class="hresw" aria-live="polite"><a class="hres" href="souris/{hk}.html">
    <span class="hlab">Ahsan souris <b>{budget_label(ht)}</b></span>
    {img(hk, eager=True, size=400)}
    <span class="hinf"><span class="nm">{e(P[hk]['name'])}</span><span class="st">{stars(P[hk].get('level', 0))}</span>
      <span class="why">{e(P[hk]['why'])}</span>
      <span class="pr"><small>men</small><span class="prv">{dh(best(hk))}</span></span>
      <span class="nshops">{I['truck']}<span class="nsh">F stock f {shops_word(P[hk]['stores_in_stock'])}</span></span>
      <span class="btn">Chouf les prix</span></span></a></div>
  <div class="by"><img src="{e(C['avatar'])}" alt="" width="40" height="40" referrerpolicy="no-referrer">
      <div><b>{e(C['name'])}</b><small>Mol Chi, {e(C['subs'])} abonné f YouTube</small></div>
      <a href="{e(C['youtube'])}" {EXT} aria-label="YouTube">{I['yt']}</a><a href="{IG_URL}" {EXT} aria-label="Instagram">{I['ig']}</a></div>
</section>
<ol class="how" aria-label="Kifach khdama">
  <li><b>1</b>Khtar budget dyalek</li><li><b>2</b>Chouf ahsan souris f had taman</li><li><b>3</b>Sir l boutique li 3andha ar5es prix</li>
</ol>
<section class="sec" aria-labelledby="bud">
  <div class="sec-h"><h2 id="bud">Liste dial les souris</h2><p>Khtar budget dyalek w chouf les prix.</p></div>
  <nav class="budgets" aria-label="Budgets">{''.join(btiles)}</nav>
</section>
<ul class="trust sec">
  <li>{I['shop']}<span>{d['stores_checked']} boutique marocaine checkina</span></li>
  <li>{I['box']}<span>Ghir li kayna f stock</span></li>
  <li>{I['ban']}<span>0 lien sponsorisé</span></li>
  <li>{I['clock']}<span>Prix checkina <span class="ago">{e(d['checked_label'])}</span></span></li>
</ul>
<section class="sec" id="top" aria-labelledby="toph">
  <div class="listing">
    {filters}
    <div>
      <div class="lh"><h2 id="toph">Top {N} Souris</h2><span>Khtar jouj b «Compari» bach tchouf chkoun tchri.</span></div>
      <div class="chips" role="group" aria-label="Filtres rapides">{chips}</div>
      <div class="toolbar"><span class="count">{N} souris</span>
        <label>Rtteb b : <select id="sort"><option value="asc">Prix: men ar5es</option><option value="desc">Prix: men aghla</option><option value="level">Niveau</option></select></label></div>
      <div class="tiles">{''.join(ptiles)}</div>
      <p class="empty" hidden>Ma kayna 7ta souris b had les filtres. <button class="freset" type="button">Msa7 les filtres</button></p>
    </div>
  </div>
</section>
{quiz}
{reel}
<section class="sec vote panel" id="vote" aria-labelledby="vt" hidden><div class="in">
  <div class="sec-h" style="margin:0"><h2 id="vt">Chno nzidou mn b3d?</h2><p>Vote wa7d l kol wa7d, w chouf chno khtaro nass.</p></div>
  <div class="opts">{vote_btns}</div>
  <div class="vres" hidden></div>
</div></section>
<section class="sec" aria-labelledby="next">
  <div class="sec-h"><h2 id="next">Chno jay</h2></div>
  <ul class="soon">{coming}</ul>
</section>
<section class="sec cta"><b>Follow @{e(IG)} bach matfoutekch la liste jaya</b>
  <span class="linkrow"><a class="btn" href="{IG_URL}" {EXT}>{I['ig']} Follow</a><a class="btn ghost" href="{WA_URL}" {EXT}>{I['wa']} Sift l s7abek</a></span></section>
</main>
<div class="cmpbar" role="region" aria-label="Compari"><span class="cnt">Khtar souris akhra</span><button class="btn go" type="button" disabled>Compari</button><button class="x" type="button" aria-label="Annuler">✕</button></div>
<dialog aria-label="Comparaison"><div class="dlg-h"><h3>Comparaison</h3><button class="btn ghost close" type="button">Sedd</button></div><div class="dlg-b"></div></dialog>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
<script type="application/json" id="cmpdata">{json.dumps(cmp, ensure_ascii=False).replace('</', '<\\/')}</script>
{footer()}"""
(ROOT / "index.html").write_text(index, encoding="utf-8")

# ---------- one page per mouse ----------
(ROOT / "souris").mkdir(exist_ok=True)
R = "../"


def offer_row(o, k, first):
    trusted = f'<span class="trusted">{I["check"]}Boutique kanti9 fiha</span>' if o.get("domain") in TRUSTED else ""
    cheap = '<span class="cheap">Ar5es prix</span>' if first else ""
    return f"""<div class="offer">
  <div class="sh"><span class="ic">{I['shop']}</span><div><div class="sn">{e(o['shop'])}</div>
    <div class="meta">{trusted}</div></div></div>
  <div class="st"><span class="instock">{I['truck']}F stock</span></div>
  <div class="pr">{dh(o['price'])}{cheap}</div>
  <a class="btn" href="{e(out_url(o))}" target="_blank" rel="nofollow noopener" data-shop="{e(o['shop'])}" data-p="{k}">Sir l boutique</a>
</div>"""


def alt_card(k, label):
    p = P[k]
    return (f'<a class="alt" href="{k}.html">{img(k, R, size=144)}<div><small>{label}</small><b>{e(p["name"])}</b>'
            f'<span>men {dh(best(k))}</span></div></a>')


for i, t in enumerate(tiers):
    k = t["product"]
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
    spec_rows = [("Marque", p.get("brand", "")), ("Khit", "Bla khit" if p.get("wireless") else "B lkhit"),
                 ("Capteur", f"{num(p['dpi'])} DPI"), ("Wazn", p.get("weight") or "—"),
                 ("Batterie", p.get("battery", "—") if p.get("wireless") else "Ma kat7tajch (b lkhit)"),
                 ("Zyada", p.get("extra") or "—"), ("Mzyana l", p["for_"]), ("Niveau", f"{str(p.get('level', 0)).replace('.', ',')}/5")]
    alts = []
    if i > 0:
        alts.append(alt_card(tiers[i - 1]["product"], f"Ar5es: {budget_label(tiers[i - 1])}"))
    if i < N - 1:
        alts.append(alt_card(tiers[i + 1]["product"], f"Ila 3andek ktar: {budget_label(tiers[i + 1])}"))
    backup = ""
    if t.get("backup"):
        b = P[t["backup"]]
        bo = b["offers"][0]
        backup = (f'<p style="margin:0">Khtiyar akhor {bl}: <a style="color:var(--link);font-weight:700" href="{e(out_url(bo))}" target="_blank" '
                  f'rel="nofollow noopener" data-shop="{e(bo["shop"])}" data-p="{t["backup"]}">{e(b["name"])}</a>, {dh(bo["price"])} f {e(bo["shop"])}.</p>')
    cmplinks = "".join(f'<a class="btn ghost" href="{R}#cmp={k},{tiers[j]["product"]}">Compari m3a {e(P[tiers[j]["product"]]["name"])}</a>'
                       for j in (i - 1, i + 1) if 0 <= j < N)
    more_note = ""
    if p["stores_in_stock"] > len(o):
        more_note = f" Kayna f {p['stores_in_stock']} boutiques, hna {len(o)} li ar5es."
    hi_p = max(x["price"] for x in o)
    rng = f" 7tal {dh(hi_p)}" if hi_p > o[0]["price"] else ""
    sim = "".join(f'<a class="bt" href="{x["product"]}.html"><span class="b">{num(x["id"])} DH</span>{img(x["product"], R, size=200)}'
                  f'<span class="n">{e(P[x["product"]]["name"])}</span><span class="s">{stars(P[x["product"]].get("level", 0))}</span>'
                  f'<span class="p">{dh(best(x["product"]))}</span></a>' for x in tiers if x["product"] != k)
    ptitle = f"{p['name']}: prix f lMaghrib men {o[0]['price']} DH | Setup Motafar"
    pdesc = f"{p['name']} men {o[0]['price']} DH f {shops_word(p['stores_in_stock'])} marocaines. {p['why']}"
    pld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": p["why"],
           "image": SITE_URL + img_src(k) if img_src(k).startswith("assets/") else img_src(k),
           "brand": {"@type": "Brand", "name": p.get("brand_key", "")},
           "offers": {"@type": "AggregateOffer", "priceCurrency": "MAD", "lowPrice": o[0]["price"],
                      "highPrice": max(x["price"] for x in o), "offerCount": len(o), "availability": "https://schema.org/InStock"}}
    wa_p = "https://wa.me/?text=" + urllib.parse.quote(f"{p['name']} men {o[0]['price']} DH f lMaghrib 👇 {SITE_URL}souris/{k}.html?r=whatsapp")
    page = f"""{head(ptitle, pdesc, R, og_tags(p['name'] + ' men ' + dh(o[0]['price']), pdesc, f'souris/{k}.html'))}
{header(R, active='')}
<main class="wrap">
<p class="crumbs"><a href="{R}">Accueil</a><i>/</i><a href="{R}#top">Souris</a><i>/</i><b>{e(p['name'])}</b></p>
<div class="pgrid">
  <section class="pmain panel">
    <div class="gal">{img(k, R, eager=True, size=600)}</div>
    <div class="pinfo"><h1>{e(p['name'])}</h1>
      <div class="rt"><span>{stars(p.get('level', 0))}</span><span class="btag">Ahsan khtiyar {bl}</span></div>
      <p class="for">{e(p['why'])}</p>
      <p class="pf">Points forts :</p>
      <ul class="pts">{''.join(f'<li>{a} : {e(str(b))}</li>' for a, b in spec_rows[:5])}</ul>
      <a class="more" href="#fiche">Chouf la fiche technique{I['chev']}</a></div>
  </section>
  <aside class="pside">
    <div class="buybox panel"><div class="bigp"><small>men</small><b>{num(o[0]['price'])}</b><sup>DH</sup></div>
      <p class="rng">Ar5es prix, 3and <b>{e(o[0]['shop'])}</b></p>
      <a class="btn" href="{e(out_url(o[0]))}" target="_blank" rel="nofollow noopener" data-shop="{e(o[0]['shop'])}" data-p="{k}">Sir l {e(o[0]['shop'])}</a></div>
    <div class="sidec panel"><a href="#offres">{len(o)} offres</a> men <b class="red">{dh(o[0]['price'])}</b>{rng}</div>
    <div class="sidec panel"><h3>Stock</h3>
      <p class="chipl ok">{I['truck']}F stock f {shops_word(p['stores_in_stock'])}</p>
      <p class="chipl">{I['clock']}Prix checkina <span class="ago">{e(d['checked_label'])}</span></p>
      <a class="wa" href="{wa_p}" {EXT}>{I['wa']} Sift l s7abek f WhatsApp</a></div>
  </aside>
</div>
<div class="pbar"><div class="wrap">{img(k, R, size=72)}<span class="nm">{e(p['name'])}</span><span class="pr">{dh(o[0]['price'])}</span><a class="btn" href="#offres">Chouf les prix</a></div></div>
<section class="sec offers panel" id="offres"><h2>Les prix f les boutiques<small>{len(o)} boutiques, men ar5es</small></h2>
  <div class="ohead"><span>Boutique</span><span>Stock</span><span>Prix</span><span></span></div>
  {table}
  <p class="note">Prix dyal {e(d['checked_label'])}.{more_note} Chouf l prix w stock f site dyal l boutique 9bel ma techri.</p>
</section>
<section class="sec" id="autres"><div class="sec-h"><h2>Khtiyarat khrin</h2></div>
  <nav class="budgets sim" aria-label="Souris khrin">{sim}</nav>
  <div class="linkrow" style="margin-top:10px">{cmplinks}</div>
  <div style="margin-top:10px">{backup}</div>
</section>
<div class="cols sec">
  <details class="acc panel" id="avis" open><summary>Wach tnasbek?{I['chev']}</summary><div class="in">
    <div class="pickif"><p>Khoudha ila:</p><ul>{''.join(f'<li>{e(x)}</li>' for x in p.get('pick_if', []))}</ul></div>
    <ul class="pc">{''.join(f'<li class="pro">{e(x)}</li>' for x in p['pros'])}{''.join(f'<li class="con">{e(x)}</li>' for x in p['cons'])}</ul>
  </div></details>
  <details class="acc panel" id="fiche" open><summary>Fiche technique{I['chev']}</summary>
    <table class="tbl"><tbody>{''.join(f'<tr><th>{a}</th><td>{e(str(b))}</td></tr>' for a, b in spec_rows)}</tbody></table></details>
</div>
<section class="sec cta"><b>Follow @{e(IG)} bach matfoutekch la liste jaya</b><a class="btn" href="{IG_URL}" {EXT}>{I['ig']} Follow</a></section>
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
<h1>Had la page ma kaynach</h1><p><a class="btn" style="color:var(--black)" href="/">Chouf ahsan souris l kol budget</a></p>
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

urls = [SITE_URL] + [f"{SITE_URL}souris/{t['product']}.html" for t in tiers]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{d['checked']}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
print(f"built index.html, {N} mouse pages, confidentialite.html, 404.html, stats.html, sitemap.xml, assets/site.css, assets/site.js")
