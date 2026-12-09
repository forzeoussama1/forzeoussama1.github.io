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
    return f'<span class="meter" style="--v:{v}" role="img" aria-label="Niveau {str(v).replace(".", ",")} 3la 5"></span><span class="lv">{str(v).replace(".", ",")}/5</span>'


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
@font-face{font-family:"Inter";src:url(fonts/Inter-Regular.woff) format("woff");font-weight:400;font-display:swap}
@font-face{font-family:"Inter";src:url(fonts/Inter-Medium.woff) format("woff");font-weight:500;font-display:swap}
@font-face{font-family:"Inter";src:url(fonts/Inter-SemiBold.woff) format("woff");font-weight:600;font-display:swap}
@font-face{font-family:"Inter";src:url(fonts/Inter-Bold.woff) format("woff");font-weight:700;font-display:swap}
@font-face{font-family:"Brand";src:url(fonts/InterDisplay-Black.woff) format("woff");font-weight:900;font-display:swap}
:root{--bg:#fff;--alt:#f6f6f4;--card:#fff;--ink:#151515;--ink2:#3b3b3b;--muted:#6a6a6a;--line:#e5e5e1;--line2:#cbcbc6;--bar:#d6d6d1;--y:#ffd400;--yd:#efc700;--ysoft:#fff6c2;--ok:#12793c;--w:1720px;--r:10px;color-scheme:light}
:root[data-theme=dark]{--bg:#111;--alt:#191919;--card:#161616;--ink:#ececec;--ink2:#cdcdcd;--muted:#9b9b9b;--line:#2a2a2a;--line2:#3d3d3d;--bar:#3a3a3a;--ysoft:#3a3410;--ok:#4cc47c;color-scheme:dark}
*{box-sizing:border-box}
[hidden]{display:none!important}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Inter",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;-webkit-font-smoothing:antialiased}
h1,h2,h3,h4{margin:0;line-height:1.2;font-weight:700;letter-spacing:-.015em}
p{margin:0}
a{color:inherit}
img{display:block;max-width:100%}
svg{width:1em;height:1em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:0 0 auto}
button,input,select{font:inherit;color:inherit}
.wrap{width:100%;max-width:var(--w);margin:0 auto;padding:0 clamp(16px,2.4vw,40px)}
.num,.price,.pr,.prv{font-variant-numeric:tabular-nums}
:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}

/* header */
.hdr{position:sticky;top:0;z-index:30;background:var(--bg);border-bottom:1px solid var(--line)}
.hdr .wrap{display:flex;align-items:center;gap:28px;min-height:66px}
.logo{font-family:"Brand",sans-serif;font-weight:900;font-size:14.5px;letter-spacing:.03em;background:var(--y);color:#151515;padding:7px 10px;border-radius:4px;text-decoration:none;white-space:nowrap}
.search{flex:1;max-width:620px;display:flex;align-items:center;gap:10px;height:42px;padding:0 6px 0 14px;border:1px solid var(--line2);border-radius:8px;background:var(--card)}
.search:focus-within{border-color:var(--ink)}
.search input{flex:1;min-width:0;border:0;background:transparent;font-size:15px;outline:none}
.search input::placeholder{color:var(--muted)}
.search button{border:0;background:none;width:32px;height:32px;display:grid;place-items:center;border-radius:6px;cursor:pointer;font-size:18px;color:var(--ink)}
.search button:hover{background:var(--alt)}
.hnav{margin-left:auto;display:flex;align-items:center;gap:22px}
.hnav a{display:inline-flex;align-items:center;gap:7px;font-size:14.5px;font-weight:600;text-decoration:none;white-space:nowrap}
.hnav a:hover{text-decoration:underline;text-underline-offset:3px}
.hnav svg{font-size:18px}
.cats{border-bottom:1px solid var(--line);background:var(--bg)}
.cats .wrap{display:flex;gap:30px;overflow-x:auto;scrollbar-width:none}
.cats a,.cats span{display:flex;align-items:center;height:46px;font-size:14.5px;white-space:nowrap;text-decoration:none;color:var(--muted);border-bottom:2px solid transparent}
.cats a{color:var(--ink);font-weight:600}
.cats a[aria-current]{border-color:var(--ink)}
.cats small{margin-left:6px;font-size:12px;color:var(--muted);font-weight:500}
@media (max-width:760px){.hdr .wrap{flex-wrap:wrap;gap:10px;padding-block:10px}.search{order:3;flex-basis:100%;max-width:none}.hnav .hl{display:none}.cats .wrap{gap:22px}}

/* buttons */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:0 20px;border-radius:8px;border:1px solid transparent;background:var(--y);color:#151515;font-weight:600;font-size:15px;text-decoration:none;cursor:pointer;white-space:nowrap}
.btn:hover{background:var(--yd)}
.btn.ghost{background:var(--card);color:var(--ink);border-color:var(--line2)}
.btn.ghost:hover{border-color:var(--ink)}
.btn.sm{min-height:36px;padding:0 14px;font-size:14px}
.btn svg{font-size:18px}
.lnk{font-weight:600;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}
.lnk:hover{text-decoration-thickness:2px}

/* level meter */
.meter{display:inline-block;vertical-align:middle;width:62px;height:6px;border-radius:1px;background:linear-gradient(90deg,var(--ink) calc(var(--v)/5*100%),var(--bar) 0);-webkit-mask:repeating-linear-gradient(90deg,#000 0 11.2px,transparent 0 12.7px);mask:repeating-linear-gradient(90deg,#000 0 11.2px,transparent 0 12.7px)}
.lv{font-size:13.5px;font-weight:600;margin-left:8px;font-variant-numeric:tabular-nums}

/* home: intro + budget scale */
.intro{display:grid;gap:36px;padding:44px 0 48px;border-bottom:1px solid var(--line)}
@media (min-width:1080px){.intro{grid-template-columns:minmax(0,1fr) minmax(0,.95fr);gap:64px;align-items:start;padding-top:56px}}
.byline{display:flex;align-items:center;gap:10px;font-size:14px;color:var(--muted)}
.byline img{width:30px;height:30px;border-radius:50%;object-fit:cover}
.byline b{color:var(--ink);font-weight:600}
.intro h1{font-size:clamp(32px,3.5vw,54px);line-height:1.06;letter-spacing:-.03em;margin-top:20px;max-width:17ch}
.lead{font-size:clamp(16.5px,1.2vw,19px);color:var(--ink2);max-width:54ch;margin-top:18px}
.scale-l{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin:36px 0 12px}
.scale-l b{font-size:16px}
.scale-l span{font-size:13.5px;color:var(--muted)}
.scale{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));border:1px solid var(--line2);border-radius:var(--r);overflow:hidden;background:var(--card)}
.stop{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:10px;height:112px;padding:0 4px 12px;border-left:1px solid var(--line);text-decoration:none;font-size:14px;font-weight:600;white-space:nowrap;font-variant-numeric:tabular-nums;cursor:pointer}
.stop:first-child{border-left:0}
.stop i{display:block;width:12px;height:calc(10px + var(--h) * 48px);background:var(--bar);border-radius:2px 2px 0 0}
.stop:hover{background:var(--alt)}
.stop:hover i{background:var(--line2)}
.stop.on{background:var(--y);color:#151515}
.stop.on i{background:#151515}
@media (max-width:640px){.scale{grid-template-columns:repeat(5,minmax(0,1fr))}.stop{height:92px;font-size:13px}.stop:nth-child(6){border-left:0}.stop:nth-child(n+6){border-top:1px solid var(--line)}.stop i{height:calc(8px + var(--h) * 34px)}}
.facts{margin-top:18px;font-size:13.5px;color:var(--muted);max-width:60ch}
.pcard{border:1px solid var(--line2);border-radius:14px;background:var(--card);overflow:hidden}
.pc-h{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:14px 22px;border-bottom:1px solid var(--line);font-size:14px;color:var(--muted)}
.pc-h b{color:var(--ink)}
.pc-b{display:grid;grid-template-columns:minmax(110px,190px) minmax(0,1fr);gap:24px;padding:22px;align-items:center}
.pc-b img{width:100%;height:auto;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:8px}
.pc-b h2{font-size:clamp(20px,1.6vw,26px);letter-spacing:-.02em}
.pc-b .rt{margin-top:8px}
.pc-b .why{margin-top:10px;color:var(--ink2);font-size:15px}
.pc-b .sp{margin-top:10px;font-size:14px;color:var(--muted)}
.pc-s{border-top:1px solid var(--line);padding:6px 22px}
.pc-s h3{font-size:13.5px;font-weight:600;color:var(--muted);padding:10px 0 4px}
.pc-s li{display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-top:1px solid var(--line);font-size:15px}
.pc-s li:first-of-type{border-top:0}
.pc-s ul{list-style:none;margin:0;padding:0}
.pc-s li b{font-weight:700}
.pc-s li em{font-style:normal;font-size:12px;font-weight:600;color:var(--ok);margin-left:8px}
.pc-f{padding:0 22px 22px}
.pc-f .btn{width:100%}
@media (max-width:520px){.pc-b{grid-template-columns:96px minmax(0,1fr);gap:14px;padding:16px}.pc-h,.pc-s{padding-inline:16px}.pc-f{padding:0 16px 16px}.pc-b .why{display:none}.pc-h span+span{display:none}}

/* sections */
.sec{padding:52px 0;border-bottom:1px solid var(--line)}
.sec-h{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:6px 20px;margin-bottom:22px}
.sec-h h2{font-size:clamp(24px,2vw,30px);letter-spacing:-.02em}
.sec-h p{color:var(--muted);font-size:15px}

/* top list as a table */
.controls{display:flex;flex-wrap:wrap;align-items:flex-end;gap:12px;margin-bottom:16px}
.ctl{display:grid;gap:5px;font-size:13px;font-weight:500;color:var(--muted)}
.ctl select{appearance:none;-webkit-appearance:none;height:40px;min-width:150px;padding:0 34px 0 12px;border:1px solid var(--line2);border-radius:8px;background:var(--card) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23777' stroke-width='2'%3E%3Cpath d='M6 9l6 6 6-6'/%3E%3C/svg%3E") no-repeat right 10px center/16px;font-size:15px;color:var(--ink);cursor:pointer}
.ctl select:hover{border-color:var(--ink)}
.ctrl-end{margin-left:auto;display:flex;align-items:center;gap:16px;height:40px;font-size:14px}
.count{font-weight:600}
.freset{border:0;background:none;padding:0;cursor:pointer;font-size:14px;text-decoration:underline;text-underline-offset:3px;color:var(--ink)}
.tbl-wrap{border:1px solid var(--line);border-radius:var(--r);overflow:hidden;background:var(--card)}
.tiles{display:flex;flex-direction:column}
.thead,.tile{display:grid;grid-template-columns:120px minmax(240px,2.4fr) 130px 110px 90px 160px 230px;gap:18px;align-items:center;padding:0 22px}
.thead{height:44px;background:var(--alt);border-bottom:1px solid var(--line);font-size:13px;font-weight:600;color:var(--muted)}
.tile{position:relative;min-height:96px;padding-block:12px;border-top:1px solid var(--line)}
.tiles .tile:first-child{border-top:0}
.tile:hover{background:var(--alt)}
.tile.pick{background:var(--ysoft);box-shadow:inset 4px 0 0 var(--y)}
.pickline{grid-column:1/-1;font-size:13px;font-weight:600}
.c-bud{font-weight:600;font-size:14.5px;white-space:nowrap}
.c-prod{display:flex;align-items:center;gap:16px;min-width:0}
.c-prod img{width:68px;height:68px;object-fit:contain;background:#fff;border-radius:6px;border:1px solid var(--line);flex:0 0 auto}
.c-prod .name{font-weight:600;font-size:16px;text-decoration:none;line-height:1.3}
.c-prod .name::after{content:"";position:absolute;inset:0}
.tile:hover .name{text-decoration:underline;text-underline-offset:3px}
.c-prod small{display:block;font-size:13px;color:var(--muted);margin-top:3px}
.badge{display:inline-block;font-size:12px;font-weight:600;border:1px solid var(--line2);border-radius:4px;padding:1px 7px;margin-left:8px;vertical-align:2px;color:var(--ink);background:var(--card)}
.c-prod .mspec{display:none}
.c-lvl,.c-w,.c-wire{font-size:14.5px;white-space:nowrap}
.c-price b{display:block;font-size:19px;font-weight:700;line-height:1.2}
.c-price span{font-size:13px;color:var(--muted)}
.c-act{display:flex;align-items:center;justify-content:flex-end;gap:14px;position:relative;z-index:1}
.cmp{display:inline-flex;align-items:center;gap:7px;font-size:14px;cursor:pointer;white-space:nowrap}
.cmp input{width:17px;height:17px;margin:0;accent-color:#151515;cursor:pointer}
.empty{padding:28px 22px;text-align:center;color:var(--muted)}
@media (max-width:1180px){.thead,.tile{grid-template-columns:minmax(220px,2fr) 120px 100px 150px 210px}.c-bud,.c-w,.thead .h-bud,.thead .h-w{display:none}}
@media (max-width:820px){
 .thead{display:none}
 .tile{grid-template-columns:minmax(0,1fr) auto;gap:10px 14px;padding:14px 16px}
 .c-prod{grid-column:1/-1}
 .c-lvl,.c-wire{display:none}
 .c-prod .mspec{display:block}
 .c-act{gap:10px}
 .ctl{flex:1 1 140px}.ctl select{min-width:0;width:100%}
 .ctrl-end{margin-left:0;flex-basis:100%;justify-content:space-between}
}

/* quiz + vote */
.split{display:grid;gap:24px}
@media (min-width:1000px){.split{grid-template-columns:1fr 1fr;gap:40px}}
.box{border:1px solid var(--line);border-radius:var(--r);padding:28px;background:var(--card)}
.box h2{font-size:22px}
.box .sub{color:var(--muted);margin-top:6px;font-size:15px}
.qstep{margin-top:22px}
.qstep>p,.vq{font-weight:600;margin-bottom:12px}
.qopts,.opts{display:flex;flex-wrap:wrap;gap:8px;margin-top:22px}
.qstep .qopts{margin-top:0}
.qopts button,.opts button{min-height:42px;padding:0 16px;border:1px solid var(--line2);border-radius:8px;background:var(--card);font-weight:500;font-size:14.5px;cursor:pointer}
.qopts button:hover,.opts button:hover{border-color:var(--ink)}
.qopts button:disabled,.opts button:disabled{opacity:.5;cursor:default}
.qout{margin-top:22px}
.qres{display:grid;grid-template-columns:96px 1fr;gap:16px;align-items:center;border:1px solid var(--line);border-radius:8px;padding:14px}
.qres img{width:96px;height:96px;object-fit:contain;background:#fff;border-radius:6px}
.qres small{display:block;color:var(--muted);font-size:13px}
.qres b{display:block;font-size:17px}
.qres .btn{margin-top:10px}
.qagain{margin-top:14px;border:0;background:none;padding:0;text-decoration:underline;text-underline-offset:3px;cursor:pointer;font-size:14px}
.vres{margin-top:20px}
.bars{display:grid;gap:12px}
.barrow .lab{display:flex;justify-content:space-between;font-size:14.5px;margin-bottom:5px}
.barrow.mine .lab span:first-child{font-weight:700}
.track{height:8px;background:var(--alt);border-radius:2px;overflow:hidden}
.fill{height:100%;width:0;background:var(--ink);transition:width .6s ease}
.barrow.mine .fill{background:var(--y)}
.vnote{font-size:13.5px;color:var(--muted);margin-top:12px}
.vfollow{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;margin-top:18px;padding-top:18px;border-top:1px solid var(--line);font-size:14.5px}

/* author */
.author{display:grid;grid-template-columns:84px 1fr;gap:22px;align-items:center;padding:52px 0}
.author img{width:84px;height:84px;border-radius:50%;object-fit:cover}
.author .al{font-size:13.5px;color:var(--muted)}
.author h2{font-size:24px;margin-top:2px}
.author p.t{color:var(--ink2);margin-top:8px;max-width:70ch}
.author .aa{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
@media (min-width:900px){.author{grid-template-columns:84px 1fr auto}.author .aa{margin-top:0}}

/* compare bar + dialog */
.cmpbar{position:fixed;left:50%;bottom:18px;z-index:40;display:flex;align-items:center;gap:14px;padding:8px 8px 8px 18px;background:#151515;color:#fff;border-radius:10px;font-size:14.5px;transform:translate(-50%,140%);visibility:hidden;transition:transform .2s,visibility .2s;box-shadow:0 8px 24px rgba(0,0,0,.25)}
.cmpbar.on{transform:translate(-50%,0);visibility:visible}
.cmpbar .go:disabled{opacity:.45;cursor:default}
.cmpbar .x{border:0;background:none;color:#fff;cursor:pointer;font-size:16px;width:32px;height:32px}
dialog{width:min(860px,calc(100vw - 24px));max-height:calc(100vh - 32px);padding:0;border:1px solid var(--line);border-radius:14px;background:var(--card);color:var(--ink)}
dialog::backdrop{background:rgba(0,0,0,.5)}
.dlg-h{display:flex;justify-content:space-between;align-items:center;padding:16px 22px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--card);z-index:1}
.dlg-h h3{font-size:18px}
.dlg-b{padding:22px}
.cvh{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.cvh>div{display:grid;justify-items:start;gap:4px;border:1px solid var(--line);border-radius:10px;padding:16px}
.cvh img{width:100%;max-width:150px;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:6px}
.cvh b{font-size:16px;margin-top:6px}
.cvh .pr{font-weight:700;font-size:22px}
.cvh small{color:var(--muted);font-size:13px}
.cvh .btn{margin-top:8px;min-height:38px;font-size:14px}
.cvv{margin-top:18px;padding:14px 16px;background:var(--ysoft);border-radius:8px;font-size:15px}
.cvt{font-size:15px;margin:22px 0 10px}
.cvp{display:grid;grid-template-columns:1fr 1fr;gap:16px;font-size:14.5px}
.cvp p{font-weight:600}
.cvp ul{margin:6px 0 0;padding-left:18px}
.tbl{width:100%;border-collapse:collapse;font-size:14.5px}
.tbl th,.tbl td{text-align:left;vertical-align:top;padding:11px 12px;border-top:1px solid var(--line)}
.tbl tr:first-child th,.tbl tr:first-child td{border-top:0}
.tbl th{font-weight:500;color:var(--muted);width:34%}
.tbl th small{display:block;font-size:12px;font-weight:400}
.tbl td.win{font-weight:600}
.okdot{color:var(--ok);margin-right:6px;font-weight:700}
@media (max-width:600px){.cvh,.cvp{grid-template-columns:1fr}}

/* follow toast */
.fbar{position:fixed;right:18px;bottom:18px;z-index:41;display:flex;align-items:center;gap:12px;max-width:calc(100vw - 36px);padding:10px 10px 10px 16px;background:#151515;color:#fff;border-radius:10px;font-size:14.5px;opacity:0;transform:translateY(10px);transition:.2s}
.fbar.on{opacity:1;transform:none}
.fbar .x{border:0;background:none;color:#fff;cursor:pointer;font-size:16px}

/* mouse page */
.crumbs{padding-top:22px;font-size:13.5px;color:var(--muted)}
.crumbs a{text-decoration:none}
.crumbs a:hover{text-decoration:underline}
.crumbs i{font-style:normal;margin:0 8px}
.crumbs b{color:var(--ink);font-weight:500}
.ptop{display:grid;gap:32px;padding:24px 0 48px;border-bottom:1px solid var(--line)}
@media (min-width:900px){.ptop{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
@media (min-width:1240px){.ptop{grid-template-columns:minmax(0,.8fr) minmax(0,1.1fr) 360px;gap:44px}}
.gal{border:1px solid var(--line);border-radius:14px;background:#fff;padding:28px;align-self:start}
.gal img{width:100%;height:auto;aspect-ratio:1;object-fit:contain;max-width:420px;margin:0 auto}
.tagy{display:inline-block;background:var(--y);color:#151515;font-size:13px;font-weight:600;border-radius:4px;padding:3px 9px}
.pinfo h1{font-size:clamp(28px,2.6vw,40px);letter-spacing:-.025em;margin-top:14px}
.pinfo .rt{margin-top:12px}
.pinfo .why{font-size:17.5px;color:var(--ink2);margin-top:16px;max-width:52ch}
.specs{display:grid;grid-template-columns:1fr 1fr;margin:26px 0 0;border-top:1px solid var(--line)}
.specs div{padding:13px 0;border-bottom:1px solid var(--line)}
.specs div:nth-child(odd){padding-right:16px}
.specs dt{font-size:13px;color:var(--muted)}
.specs dd{margin:2px 0 0;font-weight:600}
.pbox{border:1px solid var(--line2);border-radius:14px;padding:24px;align-self:start;display:grid;gap:12px;background:var(--card)}
@media (min-width:1240px){.pbox{position:sticky;top:calc(var(--hh,66px) + 20px)}}
@media (min-width:900px) and (max-width:1239px){.pbox{grid-column:2}}
.pbox .lbl{font-size:13.5px;color:var(--muted)}
.pbox .big{font-size:40px;font-weight:700;line-height:1;letter-spacing:-.02em}
.pbox .at{font-size:15px}
.pbox .btn{width:100%;min-height:50px;font-size:16px}
.pbox .meta{border-top:1px solid var(--line);padding-top:14px;display:grid;gap:8px;font-size:14px;color:var(--muted)}
.pbox .meta .ok{color:var(--ok);font-weight:600}
.pbox .meta a{color:var(--ink)}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--ok);margin-right:8px}
.pbar{position:fixed;left:0;right:0;top:var(--hh,66px);z-index:25;background:var(--bg);border-bottom:1px solid var(--line);transform:translateY(-110%);visibility:hidden;transition:transform .2s}
.pbar.on{transform:none;visibility:visible}
.pbar .wrap{display:flex;align-items:center;gap:14px;min-height:58px}
.pbar img{width:38px;height:38px;object-fit:contain;background:#fff;border-radius:4px}
.pbar .nm{flex:1;min-width:0;font-weight:600;font-size:15px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pbar .pr{font-weight:700;font-size:18px}
@media (max-width:560px){.pbar img{display:none}}
.offers{border:1px solid var(--line);border-radius:var(--r);overflow:hidden;background:var(--card)}
.ohead,.offer{display:grid;grid-template-columns:minmax(0,1fr) 150px 140px 190px;gap:18px;align-items:center;padding:0 22px}
.ohead{height:44px;background:var(--alt);border-bottom:1px solid var(--line);font-size:13px;font-weight:600;color:var(--muted)}
.ohead span:nth-child(3),.offer .pr{text-align:right}
.offer{min-height:68px;padding-block:10px;border-top:1px solid var(--line)}
.offer:first-of-type{border-top:0}
.offer:hover{background:var(--alt)}
.offer .sn{font-weight:600;font-size:15.5px}
.offer .trusted{display:inline-flex;align-items:center;gap:5px;font-size:13px;color:var(--muted);margin-top:2px}
.offer .trusted svg{color:var(--ok);stroke-width:3}
.offer .st{font-size:14px;color:var(--ok);font-weight:600}
.offer .pr{font-size:18px;font-weight:700}
.offer .pr small{display:block;font-size:12px;font-weight:600;color:var(--ok)}
.offer .btn{min-height:40px;font-size:14.5px}
details.moreoffers>summary{list-style:none;cursor:pointer;padding:16px 22px;border-top:1px solid var(--line);font-weight:600;font-size:14.5px;text-decoration:underline;text-underline-offset:3px}
details.moreoffers>summary::-webkit-details-marker{display:none}
details.moreoffers[open]>summary{display:none}
.note{font-size:13.5px;color:var(--muted);margin-top:12px}
@media (max-width:700px){.ohead{display:none}.offer{grid-template-columns:minmax(0,1fr) auto;gap:6px 12px;padding:14px 16px}.offer .st{order:3}.offer .btn{grid-column:1/-1;order:4}}
.cols{display:grid;gap:24px}
@media (min-width:960px){.cols{grid-template-columns:1fr 1fr;gap:40px}}
.cols h2{font-size:22px;margin-bottom:14px}
.pickif{background:var(--alt);border-radius:8px;padding:16px 18px}
.pickif p{font-weight:600}
.pickif ul,.pc{margin:8px 0 0;padding-left:20px;display:grid;gap:5px}
.pc{list-style:none;padding:0;margin-top:18px}
.pc li{position:relative;padding-left:26px}
.pc li::before{position:absolute;left:0;top:0;font-weight:700;width:18px;text-align:center}
.pc .pro::before{content:"+";color:var(--ok)}
.pc .con::before{content:"−";color:#b4540b}
.cols .tbl{border:1px solid var(--line);border-radius:var(--r);border-collapse:separate;border-spacing:0;overflow:hidden}
.alts{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(170px,1fr);gap:12px;overflow-x:auto;padding-bottom:6px}
.alt{display:grid;gap:4px;border:1px solid var(--line);border-radius:var(--r);padding:12px;text-decoration:none;background:var(--card)}
.alt:hover{border-color:var(--ink)}
.alt img{width:100%;height:auto;aspect-ratio:1;object-fit:contain;background:#fff;border-radius:6px}
.alt small{font-size:12.5px;color:var(--muted);margin-top:6px}
.alt b{font-weight:600;font-size:14.5px;line-height:1.3}
.alt span{font-weight:700}
.linkrow{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.backup{margin-top:14px;font-size:14.5px}

/* footer + small pages */
footer{background:var(--alt);border-top:1px solid var(--line);margin-top:0;padding:48px 0 32px;font-size:14.5px;color:var(--ink2)}
.fgrid{display:grid;gap:32px}
@media (min-width:860px){.fgrid{grid-template-columns:2fr 1fr 1fr}}
footer h4{font-size:14px;margin-bottom:10px;color:var(--ink)}
footer ul{list-style:none;margin:0;padding:0;display:grid;gap:7px}
footer a{text-decoration:none}
footer a:hover{text-decoration:underline}
.social{display:flex;gap:8px;margin-top:16px}
.social a{display:grid;place-items:center;width:38px;height:38px;border:1px solid var(--line2);border-radius:8px;font-size:18px;color:var(--ink)}
.fine{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px 24px;margin-top:36px;padding-top:20px;border-top:1px solid var(--line);font-size:13px;color:var(--muted)}
.tgl{border:0;background:none;padding:0;cursor:pointer;font-size:13px;color:var(--ink);text-decoration:underline;text-underline-offset:3px;display:inline-flex;align-items:center;gap:6px}
.prose{max-width:760px;padding-block:48px}
.prose h1{font-size:34px;margin-bottom:18px}
.prose p{margin:0 0 14px}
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
// home: tap a budget on the scale, the card shows the mouse for it
var stops=$$('.stop'),cards=$$('.pcard');
function pickStop(a){stops.forEach(function(x){var on=x===a;x.classList.toggle('on',on);x.setAttribute('aria-pressed',on?'true':'false')});cards.forEach(function(c){c.hidden=c.dataset.k!==a.dataset.k})}
stops.forEach(function(a){a.addEventListener('click',function(ev){ev.preventDefault();pickStop(a)})});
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
 var search=$('.search input'),sortSel=$('#sort'),budSel=$('#budget'),wSel=$('#wire'),uSel=$('#use'),brSel=$('#brand'),count=$('.count'),empty=$('.empty'),rs=$$('.freset');
 function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
 function apply(){
  var b=+budSel.value||0,w=wSel.value,u=uSel.value,br=brSel.value,term=norm(search.value.trim()),shown=[],pick=null;
  tiles.forEach(function(t){var D=t.dataset,ok=true;
   if(w&&D.wire!==w)ok=false;
   if(u&&D.uses.split(' ').indexOf(u)<0)ok=false;
   if(br&&D.brand!==br)ok=false;
   if(b&&+D.price>b)ok=false;
   if(term&&norm(D.name+' '+D.brand+' '+(D.wire==='wl'?'bla khit sans fil wireless':'b lkhit filaire')+' '+D.uses).indexOf(term)<0)ok=false;
   t.hidden=!ok;t.classList.remove('pick');var pl=$('.pickline',t);if(pl)pl.remove();
   if(ok){shown.push(t);if(b&&(!pick||+D.price>+pick.dataset.price))pick=t}});
  var s=sortSel.value;
  shown.sort(function(x,y){var X=x.dataset,Y=y.dataset;return s==='desc'?Y.price-X.price:(s==='level'?(Y.level-X.level)||(X.price-Y.price):X.price-Y.price)});
  shown.forEach(function(t,i){t.style.order=i+1});
  if(pick){pick.style.order=0;pick.classList.add('pick');var p=d.createElement('div');p.className='pickline';p.textContent='Ahsan khtiyar l budget dyalek ('+b+' DH)';pick.insertBefore(p,pick.firstChild)}
  count.textContent=shown.length+' souris';empty.hidden=shown.length>0;
  var active=!!(b||w||u||br||term);rs[0].hidden=!active;
 }
 [budSel,wSel,uSel,brSel,sortSel].forEach(function(el){el.addEventListener('change',apply)});
 search.addEventListener('input',apply);
 $('.search').addEventListener('submit',function(ev){ev.preventDefault();apply();$('#top').scrollIntoView()});
 rs.forEach(function(r){r.addEventListener('click',function(){[budSel,wSel,uSel,brSel].forEach(function(x){x.value=''});search.value='';apply()})});
 if(q.get('q')){search.value=q.get('q')}
 var qb=q.get('b');
 if(qb&&$('option[value="'+qb+'"]',budSel)){budSel.value=qb;var st=$('.stop[data-b="'+qb+'"]');if(st)pickStop(st)}
 apply();
 if(q.get('q'))$('#top').scrollIntoView();
}

// ---- compare ----
var dataEl=d.getElementById('cmpdata'),data=dataEl?JSON.parse(dataEl.textContent):{},sel=[],bar=$('.cmpbar'),dlg=$('dialog');
function stars(v){return '<span class="meter" style="--v:'+v+'"></span><span class="lv">'+String(v).replace('.',',')+'/5</span>'}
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
{meta}{rob}{extra}<meta name="theme-color" content="#ffffff">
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
    setup = (f'<a href="{root}setup.html">Setup kamel</a>' if SETUP_LIVE else '<span>Setup kamel<small>9rib</small></span>')
    soon = "".join(f'<span>{e(c["name"].replace(" gaming", ""))}<small>9rib</small></span>' for c in d["coming"] if c["id"] != "setup")
    return f"""<header class="hdr"><div class="wrap">
  <a class="logo" href="{root or './'}">SETUP MOTAFAR</a>
  <form class="search" action="{root or './'}" method="get" role="search">
    <input type="search" name="q" placeholder="9elleb 3la souris: G305, Razer, bla khit" aria-label="9elleb 3la souris" autocomplete="off">
    <button type="submit" aria-label="9elleb">{I['search']}</button>
  </form>
  <nav class="hnav" aria-label="Raccourcis"><a class="hl" href="{root}#top">Top {N}</a><a class="hl" href="{root}#quiz">Chno tnasbek?</a><a href="{IG_URL}" {EXT}>{I['ig']}Follow</a></nav>
</div></header>
<nav class="cats" aria-label="Catégories"><div class="wrap"><a href="{root or './'}"{cur}>Souris</a>{setup}{soon}</div></nav>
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
      <p style="margin:14px 0 0;max-width:34em">Ahsan gear gaming l kol budget f lMaghrib, b les prix dyal les boutiques marocaines. Dyal <a href="{IG_URL}" {EXT}>ForZe Oussama</a>.</p>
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
ptiles, ld_items, stops, cards = [], [], [], []
hk = next((t["product"] for t in tiers if P[t["product"]].get("badge") == "Ahsan khtiyar"), tiers[1]["product"])
for i, t in enumerate(tiers, 1):
    k = t["product"]
    p = P[k]
    o = p["offers"]
    bl = budget_label(t)
    wire = "Bla khit" if p.get("wireless") else "B lkhit"
    badge = f'<span class="badge">{e(p["badge"])}</span>' if p.get("badge") else ""
    ptiles.append(f"""<div class="tile" data-k="{k}" data-name="{e(p['name'])}" data-brand="{e(p.get('brand_key', ''))}" data-price="{o[0]['price']}" data-level="{p.get('level', 0)}" data-wire="{'wl' if p.get('wireless') else 'wired'}" data-uses="{' '.join(tags(p)[1:])}" data-b="{t['id']}">
  <div class="c-bud">{bl}</div>
  <div class="c-prod">{img(k, size=136)}<div><a class="name" href="souris/{k}.html">{e(p['name'])}</a>{badge}<small>{e(p['for_'])}</small><small class="mspec">{bl}, {wire}{', ' + e(p['weight']) if p.get('weight') else ''}</small></div></div>
  <div class="c-lvl">{stars(p.get('level', 0))}</div>
  <div class="c-wire">{wire}</div>
  <div class="c-w">{e(p.get('weight') or '—')}</div>
  <div class="c-price"><b>{dh(o[0]['price'])}</b><span>f {shops_word(p['stores_in_stock'])}</span></div>
  <div class="c-act"><label class="cmp"><input type="checkbox" value="{k}"> Compari</label><a class="btn ghost sm" href="souris/{k}.html" tabindex="-1">Chouf les prix</a></div>
</div>""")
    ld_items.append({"@type": "ListItem", "position": i, "url": f"{SITE_URL}souris/{k}.html", "name": p["name"]})
    h = round(((int(t["id"]) - int(tiers[0]["id"])) / (int(tiers[-1]["id"]) - int(tiers[0]["id"]))) ** .6, 3)
    on = k == hk
    stops.append(f'<a class="stop{" on" if on else ""}" href="souris/{k}.html" data-k="{k}" data-b="{t["id"]}" role="button" aria-pressed="{"true" if on else "false"}" style="--h:{h}"><i></i>{num(t["id"])} DH</a>')
    top3 = "".join(f'<li><span>{e(x["shop"])}{"<em>Ar5es</em>" if j == 0 else ""}</span><b class="num">{dh(x["price"])}</b></li>' for j, x in enumerate(o[:3]))
    specs = ", ".join(spec_lines(p))
    cards.append(f"""<article class="pcard" data-k="{k}"{'' if on else ' hidden'}>
  <header class="pc-h"><span>Ahsan souris <b>{bl}</b></span><span>{shops_word(p['stores_in_stock'])} f stock</span></header>
  <div class="pc-b">{img(k, eager=on, size=380)}<div><h2>{e(p['name'])}</h2><div class="rt">{stars(p.get('level', 0))}</div><p class="why">{e(p['why'])}</p><p class="sp">{e(specs)}</p></div></div>
  <div class="pc-s"><h3>Ar5es boutiques</h3><ul>{top3}</ul></div>
  <div class="pc-f"><a class="btn" href="souris/{k}.html">Chouf les prix f {shops_word(p['stores_in_stock'])}</a></div>
</article>""")


brands = sorted({P[t["product"]].get("brand_key", "") for t in tiers})
controls = f"""<div class="controls">
  <label class="ctl">Budget<select id="budget"><option value="">Kolchi</option>{''.join(f'<option value="{t["id"]}">7tal {num(t["id"])} DH</option>' for t in tiers)}</select></label>
  <label class="ctl">Khit<select id="wire"><option value="">Kolchi</option><option value="wired">B lkhit</option><option value="wl">Bla khit</option></select></label>
  <label class="ctl">Chno katl3ab<select id="use"><option value="">Kolchi</option><option value="fps">FPS (CS2, Valorant, CoD)</option><option value="mmo">MMO / MOBA</option><option value="debutant">Ba9i kanbda</option></select></label>
  <label class="ctl">Marque<select id="brand"><option value="">Kolchi</option>{''.join(f'<option value="{e(b)}">{e(b)}</option>' for b in brands)}</select></label>
  <label class="ctl">Rtteb b<select id="sort"><option value="asc">Prix: men ar5es</option><option value="desc">Prix: men aghla</option><option value="level">Niveau</option></select></label>
  <div class="ctrl-end"><span class="count">{N} souris</span><button class="freset" type="button" hidden>Msa7 les filtres</button></div>
</div>"""

budgets_q = "".join(f'<button type="button" data-v="{t["id"]}">{num(t["id"])} DH</button>' for t in tiers)
quiz = f"""<section class="box quiz" id="quiz" aria-labelledby="qz" hidden>
  <h2 id="qz">Ma3reftich chno tkhtar?</h2><p class="sub">Jaweb 3la 3 so2alat, w ngolo lik ahsan wa7da.</p>
  <div class="qstep" data-q="b"><p>Ch7al l budget dyalek?</p><div class="qopts">{budgets_q}</div></div>
  <div class="qstep" data-q="w" hidden><p>B lkhit wla bla khit?</p><div class="qopts"><button type="button" data-v="wired">B lkhit</button><button type="button" data-v="wl">Bla khit</button><button type="button" data-v="any">Kif kif</button></div></div>
  <div class="qstep" data-q="g" hidden><p>Chno katl3ab ktar?</p><div class="qopts"><button type="button" data-v="FPS">FPS (Valorant, CS2, CoD)</button><button type="button" data-v="MMO">MMO / MOBA</button><button type="button" data-v="all">Chwiya mn kolchi</button></div></div>
  <div class="qout" hidden></div>
  <button class="qagain" type="button" hidden>3awed mn lowel</button>
</section>"""
vote_btns = "".join(f'<button type="button" data-v="{e(v["id"])}" data-l="{e(v["label"])}">{e(v["label"])}</button>' for v in d["vote"])
soon_txt = ", ".join(c["name"] for c in d["coming"])
reel = ""
if d.get("reel_url"):
    reel = f'<p class="facts"><a class="lnk" href="{e(d["reel_url"])}" {EXT}>Chouf l Reel fin chra7t kol souris</a></p>'

title = f"Top {N} souris gaming l kol budget f lMaghrib (2026) | Setup Motafar"
desc = f"Top {N} souris gaming men {lo} 7tal {hi} DH. Compari les prix dyal {d['stores_checked']} boutique marocaine w chouf fin kayna f stock."
ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Top {N} souris gaming f lMaghrib", "itemListElement": ld_items}
index = f"""{head(title, desc, extra=og_tags('Ahsan souris gaming l kol budget f lMaghrib', desc))}
{header()}
<main class="wrap">
<section class="intro">
  <div>
    <p class="byline"><img src="{e(C['avatar'])}" alt="" width="30" height="30" referrerpolicy="no-referrer"><span>Guide d'achat dyal <b>{e(C['name'])}</b>, prix checkina <span class="ago">{e(d['checked_label'])}</span></span></p>
    <h1>Ahsan souris gaming l kol budget f lMaghrib</h1>
    <p class="lead">Golina ch7al baghi tkhelles. Ngolo lik ahsan souris li katjib b had l flous, w fin kayna b ar5es prix f les boutiques marocaines.</p>
    <div class="scale-l"><b id="hq">Ch7al l budget dyalek?</b><span>{num(lo)} 7tal {dh(hi)}</span></div>
    <div class="scale" role="group" aria-labelledby="hq">{''.join(stops)}</div>
    <p class="facts">{d['stores_checked']} boutique marocaine checkina. Ghir les offres li f stock, w ma kayn 7ta lien sponsorisé.</p>
    {reel}
  </div>
  <div aria-live="polite">{''.join(cards)}</div>
</section>
<section class="sec" id="top" aria-labelledby="toph">
  <div class="sec-h"><h2 id="toph">Top {N} Souris</h2><p>Kol budget, ahsan souris. Khtar jouj b «Compari» bach tchouf chkoun tchri.</p></div>
  {controls}
  <div class="tbl-wrap">
    <div class="thead" aria-hidden="true"><span class="h-bud">Budget</span><span>Souris</span><span>Niveau</span><span>Khit</span><span class="h-w">Wazn</span><span>Ar5es prix</span><span></span></div>
    <div class="tiles">{''.join(ptiles)}</div>
    <p class="empty" hidden>Ma kayna 7ta souris b had les filtres. <button class="freset" type="button">Msa7 les filtres</button></p>
  </div>
</section>
<section class="sec split">
  {quiz}
  <section class="box vote" id="vote" aria-labelledby="vt">
    <h2 id="vt">Chno nzidou mn b3d?</h2><p class="sub">Jayin: {e(soon_txt)}. Vote 3la li bghiti l2wel, w chouf chno khtaro nass.</p>
    <div class="opts">{vote_btns}</div>
    <div class="vres" hidden></div>
  </section>
</section>
<section class="author" aria-label="Mol Chi">
  <img src="{e(C['avatar'])}" alt="{e(C['name'])}" width="84" height="84" referrerpolicy="no-referrer">
  <div><p class="al">Mol Chi</p><h2>{e(C['name'])}</h2><p class="t">{e(C['subs'])} abonné f YouTube, videos 3la setups gaming. Had l liste mbniya 3la les prix li checkina f {d['stores_checked']} boutique marocaine, w kat3awed kat-checka.</p></div>
  <div class="aa"><a class="btn" href="{IG_URL}" {EXT}>{I['ig']} Follow @{e(IG)}</a><a class="btn ghost" href="{e(C['youtube'])}" {EXT}>{I['yt']} YouTube</a><a class="btn ghost" href="{WA_URL}" {EXT}>{I['wa']} Sift l s7abek</a></div>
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


def offer_row(o, k, first):
    trusted = f'<span class="trusted">{I["check"]}Boutique kanti9 fiha</span>' if o.get("domain") in TRUSTED else ""
    cheap = '<small>Ar5es prix</small>' if first else ""
    return f"""<div class="offer">
  <div><div class="sn">{e(o['shop'])}</div>{trusted}</div>
  <div class="st"><span class="dot"></span>F stock</div>
  <div class="pr">{dh(o['price'])}{cheap}</div>
  <a class="btn{'' if first else ' ghost'}" href="{e(out_url(o))}" target="_blank" rel="nofollow noopener" data-shop="{e(o['shop'])}" data-p="{k}">Sir l boutique</a>
</div>"""


def alt_card(x):
    k = x["product"]
    return (f'<a class="alt" href="{k}.html">{img(k, R, size=240)}<small>{budget_label(x)}</small><b>{e(P[k]["name"])}</b>'
            f'<span>{dh(best(k))}</span></a>')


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
    backup = ""
    if t.get("backup"):
        b = P[t["backup"]]
        bo = b["offers"][0]
        backup = (f'<p class="backup">Khtiyar akhor {bl}: <a class="lnk" href="{e(out_url(bo))}" target="_blank" '
                  f'rel="nofollow noopener" data-shop="{e(bo["shop"])}" data-p="{t["backup"]}">{e(b["name"])}</a>, {dh(bo["price"])} f {e(bo["shop"])}.</p>')
    cmplinks = "".join(f'<a class="btn ghost sm" href="{R}#cmp={k},{tiers[j]["product"]}">Compari m3a {e(P[tiers[j]["product"]]["name"])}</a>'
                       for j in (i - 1, i + 1) if 0 <= j < N)
    more_note = ""
    if p["stores_in_stock"] > len(o):
        more_note = f" Kayna f {p['stores_in_stock']} boutiques, hna {len(o)} li ar5es."
    hi_p = max(x["price"] for x in o)
    rng = f" 7tal {dh(hi_p)}" if hi_p > o[0]["price"] else ""
    ptitle = f"{p['name']}: prix f lMaghrib men {o[0]['price']} DH | Setup Motafar"
    pdesc = f"{p['name']} men {o[0]['price']} DH f {shops_word(p['stores_in_stock'])} marocaines. {p['why']}"
    pld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": p["why"],
           "image": SITE_URL + img_src(k) if img_src(k).startswith("assets/") else img_src(k),
           "brand": {"@type": "Brand", "name": p.get("brand_key", "")},
           "offers": {"@type": "AggregateOffer", "priceCurrency": "MAD", "lowPrice": o[0]["price"],
                      "highPrice": max(x["price"] for x in o), "offerCount": len(o), "availability": "https://schema.org/InStock"}}
    wa_p = "https://wa.me/?text=" + urllib.parse.quote(f"{p['name']} men {o[0]['price']} DH f lMaghrib 👇 {SITE_URL}souris/{k}.html?r=whatsapp")
    sp = [("Khit", "Bla khit" if p.get("wireless") else "B lkhit"), ("Wazn", p.get("weight") or "—"),
          ("Capteur", f"{num(p['dpi'])} DPI"), ("Batterie", p.get("battery", "—") if p.get("wireless") else "Ma kat7tajch")]
    alts = "".join(alt_card(x) for x in tiers if x["product"] != k)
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
    <a class="btn" href="{e(out_url(o[0]))}" target="_blank" rel="nofollow noopener" data-shop="{e(o[0]['shop'])}" data-p="{k}">Sir l {e(o[0]['shop'])}</a>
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
  <p class="note">Prix dyal {e(d['checked_label'])}.{more_note} Chouf l prix w stock f site dyal l boutique 9bel ma techri.</p>
</section>
<section class="sec cols">
  <div id="avis"><h2>Wach tnasbek?</h2>
    <div class="pickif"><p>Khoudha ila:</p><ul>{''.join(f'<li>{e(x)}</li>' for x in p.get('pick_if', []))}</ul></div>
    <ul class="pc">{''.join(f'<li class="pro">{e(x)}</li>' for x in p['pros'])}{''.join(f'<li class="con">{e(x)}</li>' for x in p['cons'])}</ul>
  </div>
  <div id="fiche"><h2>Fiche technique</h2>
    <table class="tbl"><tbody>{''.join(f'<tr><th>{a}</th><td>{e(str(b))}</td></tr>' for a, b in spec_rows)}</tbody></table></div>
</section>
<section class="sec" id="autres" style="border-bottom:0">
  <div class="sec-h"><h2>Khtiyarat khrin</h2><p>Ahsan souris f kol budget.</p></div>
  <nav class="alts" aria-label="Souris khrin">{alts}</nav>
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

urls = [SITE_URL] + [f"{SITE_URL}souris/{t['product']}.html" for t in tiers]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{d['checked']}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
print(f"built index.html, {N} mouse pages, confidentialite.html, 404.html, stats.html, sitemap.xml, assets/site.css, assets/site.js")
