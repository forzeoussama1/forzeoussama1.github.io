"""Builds the Setup Motafar site from data/site.json.

Run:  python3 build.py
Pages: index.html (souris), setup.html (setup kamel), confidentialite.html, 404.html, sitemap.xml.
Prices and shops live in data/site.json; scripts/update_prices.py refreshes them every day.
"""
import json
import html
from pathlib import Path

ROOT = Path(__file__).parent
SITE_URL = "https://forzeoussama1.github.io/"
d = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
P = d["products"]
e = html.escape
IG = d["instagram"]
C = d["creator"]
IG_URL = f"https://www.instagram.com/{IG}/"
DM_URL = f"https://ig.me/m/{IG}"


def dh(n):
    return f"{n:,}".replace(",", " ") + " DH"


def best(p):
    return P[p]["offers"][0]["price"]


ICON = {
    "wire": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 2v6M15 2v6M7 8h10v3a5 5 0 0 1-10 0zM12 16v6"/></svg>',
    "wireless": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 9a15 15 0 0 1 20 0M5.5 12.5a10 10 0 0 1 13 0M9 16a5 5 0 0 1 6 0"/><circle cx="12" cy="19.5" r="1.2"/></svg>',
    "dpi": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path d="M12 1v4M12 19v4M1 12h4M19 12h4"/></svg>',
    "weight": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 8h12l2 12H4z"/><circle cx="12" cy="5" r="2.5"/></svg>',
    "star": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/></svg>',
    "yt": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 8.2a3 3 0 0 0-2.1-2.1C18 5.6 12 5.6 12 5.6s-6 0-7.9.5A3 3 0 0 0 2 8.2 31 31 0 0 0 1.6 12 31 31 0 0 0 2 15.8a3 3 0 0 0 2.1 2.1c1.9.5 7.9.5 7.9.5s6 0 7.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .4-3.8 31 31 0 0 0-.4-3.8z"/><path d="M10 15l5-3-5-3z" fill="currentColor" stroke="none"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
    "up": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>',
    "cmp": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4v16M17 4v16M3 8l4-4 4 4M13 16l4 4 4-4"/></svg>',
}

CSS = """
@font-face{font-family:"Brand";src:url(assets/fonts/InterDisplay-Black.woff) format("woff");font-weight:900;font-display:swap}
@font-face{font-family:"Brand";src:url(assets/fonts/InterDisplay-BlackItalic.woff) format("woff");font-weight:900;font-style:italic;font-display:swap}
:root{--bg:#0a0b0d;--bg2:#111317;--card:#16181d;--card2:#1d2027;--line:#2a2e37;--text:#f5f5f2;--muted:#a3a7b0;--y:#ffd400;--y2:#ffe766;--ink:#111;--ok:#3fb950;--warn:#ff8a3d;--w:1720px}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:120px}
body{margin:0;color:var(--text);font:16.5px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif;background:var(--bg);
 background-image:radial-gradient(1200px 600px at 50% -200px,rgba(255,212,0,.13),transparent 70%),radial-gradient(900px 500px at 100% 30%,rgba(255,212,0,.05),transparent 70%),radial-gradient(900px 500px at 0% 60%,rgba(255,212,0,.04),transparent 70%),linear-gradient(rgba(255,255,255,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px);
 background-size:auto,auto,auto,40px 40px,40px 40px;background-attachment:scroll}
a{color:inherit}
img{max-width:100%;display:block}
svg{width:1em;height:1em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex:0 0 auto}
.wrap{max-width:var(--w);margin:0 auto;padding:0 clamp(16px,3vw,48px)}
.brandfont,h1,h2,.price strong,.tile .p,.total{font-family:"Brand",system-ui,sans-serif;font-weight:900}
/* top bar */
.bar{position:sticky;top:0;z-index:30;background:rgba(10,11,13,.82);backdrop-filter:saturate(1.4) blur(12px);-webkit-backdrop-filter:saturate(1.4) blur(12px);border-bottom:1px solid var(--line)}
.bar .wrap{display:flex;align-items:center;gap:14px;height:60px}
.logo{font-family:"Brand",sans-serif;font-weight:900;letter-spacing:.06em;font-size:14px;color:var(--ink);background:var(--y);padding:7px 11px;border-radius:8px;text-decoration:none;white-space:nowrap}
.nav{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;flex:1}
.nav a,.nav span{font-size:14.5px;font-weight:700;text-decoration:none;padding:8px 10px;border-radius:8px;white-space:nowrap;color:var(--muted)}
.nav a:hover{color:var(--text);background:var(--card)}
.nav a[aria-current]{color:var(--text)}
.nav span small{font-size:10px;font-weight:800;color:var(--ink);background:var(--y);border-radius:4px;padding:1px 5px;margin-left:5px;vertical-align:2px}
.follow{display:inline-flex;align-items:center;gap:7px;font-weight:800;font-size:14px;color:var(--ink);background:var(--y);border-radius:999px;padding:9px 14px;text-decoration:none;white-space:nowrap}
.follow:hover{background:var(--y2)}
@media (max-width:640px){.nav{display:none}.bar .wrap{justify-content:space-between}}
/* chips bar */
.chipsbar{position:sticky;top:60px;z-index:20;background:rgba(10,11,13,.9);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.chipsbar .wrap{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;padding-top:10px;padding-bottom:10px;align-items:center}
.chip{flex:0 0 auto;font-size:13.5px;font-weight:800;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:8px 13px;min-height:40px;display:inline-flex;align-items:center;gap:6px;background:var(--card);color:var(--text);cursor:pointer;font-family:inherit}
.chip:hover{border-color:var(--y)}
.chip[aria-pressed="true"]{background:var(--y);color:var(--ink);border-color:var(--y)}
.sep{width:1px;height:24px;background:var(--line);flex:0 0 auto;margin:0 4px}
/* hero */
.hero{display:grid;gap:28px;padding:40px 0 30px;align-items:center}
.kicker{display:inline-flex;gap:8px;align-items:center;font-size:13.5px;font-weight:800;color:var(--y);background:rgba(255,212,0,.08);border:1px solid rgba(255,212,0,.3);padding:6px 12px;border-radius:999px;margin:0}
h1{font-size:clamp(36px,6.2vw,72px);line-height:1;letter-spacing:-.025em;margin:18px 0 16px}
h1 em{font-style:italic;color:var(--y)}
.lead{color:var(--muted);font-size:clamp(17px,1.8vw,20px);margin:0 0 20px;max-width:34em}
.facts{display:flex;flex-wrap:wrap;gap:10px;margin:0;padding:0;list-style:none}
.facts li{font-size:14px;font-weight:700;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:9px 13px}
.facts b{color:var(--y);font-family:"Brand",sans-serif;font-weight:900;font-size:16px;margin-right:3px}
.side{position:relative;display:grid;gap:14px}
.collage{position:relative;height:250px;display:flex;justify-content:center;align-items:center}
.collage .pc3{position:absolute;width:42%;max-width:200px;background:#fff;border-radius:18px;padding:10px 10px 12px;box-shadow:0 24px 50px -18px rgba(0,0,0,.85);transition:transform .3s}
.collage .pc3 img{width:100%;aspect-ratio:1;object-fit:contain;padding:6%}
.collage .pc3 span{display:block;text-align:center;font-family:"Brand",sans-serif;font-weight:900;font-size:16px;color:var(--ink);background:var(--y);border-radius:8px;padding:5px 6px;margin-top:4px;white-space:nowrap}
.collage .a{left:2%;transform:rotate(-8deg) translateY(14px)}
.collage .b{z-index:2;width:46%;max-width:220px;transform:translateY(-6px)}
.collage .c{right:2%;transform:rotate(8deg) translateY(14px)}
.collage:hover .a{transform:rotate(-11deg) translate(-8px,14px)}.collage:hover .c{transform:rotate(11deg) translate(8px,14px)}
.creator{display:flex;gap:14px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:14px 16px}
.creator img{width:60px;height:60px;border-radius:50%;border:3px solid var(--y);object-fit:cover}
.creator p{margin:0}
.creator .who{font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.1em;font-weight:800}
.creator .name{font-family:"Brand",sans-serif;font-weight:900;font-size:19px}
.creator .stats{font-size:13.5px;color:var(--muted)}
.creator .stats b{color:var(--text)}
.creator .links{margin-left:auto;display:flex;gap:6px}
.iconbtn{display:inline-grid;place-items:center;width:40px;height:40px;border-radius:12px;border:1px solid var(--line);background:var(--bg2);text-decoration:none;font-size:19px}
.iconbtn:hover{border-color:var(--y);color:var(--y)}
@media (min-width:600px){.collage{height:290px}}@media (min-width:980px){.hero{grid-template-columns:1.25fr 1fr;padding:56px 0 40px}.collage{height:320px}}
/* sections */
section{margin:0 0 56px}
h2{font-size:clamp(26px,3.4vw,40px);letter-spacing:-.02em;margin:0 0 6px;line-height:1.1}
h2 em{font-style:italic;color:var(--y)}
.sub{color:var(--muted);margin:0 0 20px}
/* overview */
.strip{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(148px,1fr);gap:12px;overflow-x:auto;padding:2px 2px 12px;scroll-snap-type:x mandatory;scrollbar-width:thin}
.tile{scroll-snap-align:start;text-decoration:none;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:10px;display:flex;flex-direction:column;gap:5px;transition:border-color .2s,transform .2s}
.tile:hover{border-color:var(--y);transform:translateY(-3px)}
.tile .ph{background:#fff;border-radius:11px;aspect-ratio:1;overflow:hidden}
.tile .ph img{width:100%;height:100%;object-fit:contain;padding:7%}
.tile .t{font-size:12.5px;font-weight:800;color:var(--y)}
.tile .n{font-size:14px;font-weight:700;line-height:1.25}
.tile .p{font-size:19px;margin-top:auto}
@media (min-width:1200px){.strip{grid-auto-flow:row;grid-template-columns:repeat(5,1fr);overflow:visible}}
/* cards */
.grid{display:grid;gap:18px}
@media (min-width:720px){.grid{grid-template-columns:repeat(2,1fr)}}
@media (min-width:1200px){.grid{grid-template-columns:repeat(3,1fr)}}
.fi{display:inline-grid;width:18px;height:18px}.fi svg{width:18px;height:18px;stroke-width:3}
.fside{display:none}
@media (min-width:1200px){
 .toplay{display:grid;grid-template-columns:1fr 280px;gap:24px;align-items:start}
 .fside{display:grid;gap:10px;position:sticky;top:132px}
 .fsep,.fchip{display:none!important}
}
@media (min-width:1560px){
 .grid{grid-template-columns:repeat(4,1fr)}
 .strip{grid-template-columns:repeat(10,1fr)!important}
 .hero{grid-template-columns:1.1fr 1fr!important}
 h1{font-size:84px}
 .collage{height:380px}
 .collage .pc3{max-width:240px}.collage .b{max-width:270px}
 .steps{grid-template-columns:repeat(4,1fr)}
}
.fside-h{margin:0 0 2px;font-family:"Brand",sans-serif;font-weight:900;font-size:20px}
.ftile{display:grid;grid-template-columns:52px 1fr auto;gap:12px;align-items:center;text-align:left;font:inherit;color:var(--text);background:var(--card);border:1px solid var(--line);border-radius:16px;padding:10px 12px;cursor:pointer;transition:border-color .2s,transform .2s}
.ftile:hover{border-color:var(--y);transform:translateX(-3px)}
.ftile[hidden]{display:none}
.ftile .ficon{width:52px;height:52px;border-radius:14px;background:rgba(255,212,0,.1);color:var(--y);display:grid;place-items:center}
.ftile .ficon svg{width:32px;height:32px;stroke-width:2.4}
.ftile b{display:block;font-size:15.5px}
.ftile small{display:block;font-size:12.5px;color:var(--muted);line-height:1.3}
.ftile em{font-style:normal;font-weight:900;font-size:13px;color:var(--muted);background:var(--bg2);border-radius:8px;padding:3px 8px}
.ftile[aria-pressed="true"]{background:var(--y);border-color:var(--y);color:var(--ink)}
.ftile[aria-pressed="true"] .ficon{background:var(--ink);color:var(--y)}
.ftile[aria-pressed="true"] small{color:#333}
.ftile[aria-pressed="true"] em{background:var(--ink);color:var(--y)}
.card{position:relative;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:14px;display:flex;flex-direction:column;gap:12px;transition:border-color .2s,transform .2s,box-shadow .2s}
.card:hover{border-color:#3a3f4a;transform:translateY(-3px);box-shadow:0 18px 40px -24px rgba(0,0,0,.8)}
.card.best{border-color:rgba(255,212,0,.6);box-shadow:0 0 0 1px rgba(255,212,0,.25),0 20px 50px -30px rgba(255,212,0,.45)}
.card[hidden],.tile[hidden]{display:none}
.photo{position:relative;background:#fff;border-radius:14px;aspect-ratio:4/3;overflow:hidden}
.photo img{width:100%;height:100%;object-fit:contain;padding:6%;transition:transform .35s}
.card:hover .photo img{transform:scale(1.04)}
.tag{position:absolute;top:10px;right:10px;background:var(--y);color:var(--ink);font-family:"Brand",sans-serif;font-weight:900;font-size:19px;padding:5px 11px 5px 15px;border-radius:6px 10px 10px 6px;clip-path:polygon(9px 0,100% 0,100% 100%,9px 100%,0 50%)}
.badge{position:absolute;top:10px;left:10px;display:inline-flex;gap:5px;align-items:center;font-size:12.5px;font-weight:800;color:#fff;background:#111;border:1px solid #333;border-radius:999px;padding:5px 10px}
.badge svg{color:var(--y)}
.tier{display:flex;align-items:center;gap:8px;margin:0;font-weight:800;color:var(--y);font-size:14px}
.num{display:inline-grid;place-items:center;width:24px;height:24px;border-radius:50%;background:var(--y);color:var(--ink);font-size:12.5px}
.card h3{font-size:21px;line-height:1.15;margin:4px 0 0;letter-spacing:-.01em}
.for{font-size:13.5px;font-weight:700;color:var(--muted);margin:2px 0 0}
.for b{color:var(--text)}
.specs{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:6px}
.specs li{display:inline-flex;align-items:center;gap:5px;font-size:13px;font-weight:700;border:1px solid var(--line);border-radius:8px;padding:4px 8px;background:var(--bg2)}
.specs svg{color:var(--y);font-size:15px}
.pc{display:grid;gap:3px;margin:0;padding:0;list-style:none;font-size:14.5px}
.pc li{padding-left:20px;position:relative}
.pc li::before{position:absolute;left:0;top:0;font-weight:900}
.pc .pro::before{content:"+";color:var(--ok)}
.pc .con::before{content:"−";color:var(--warn)}
.why{margin:0;font-size:14.5px;color:#d9dbe0}
.bottom{margin-top:auto;display:grid;gap:8px}
.stock{font-size:12.5px;color:var(--muted);margin:0;display:flex;align-items:center;gap:7px}
.stock::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--ok);box-shadow:0 0 0 3px rgba(63,185,80,.2)}
.drop{font-size:12px;font-weight:800;color:var(--ink);background:var(--ok);border-radius:5px;padding:1px 6px;margin-left:4px}
.shop{display:flex;justify-content:space-between;align-items:center;min-height:50px;padding:9px 13px;border-radius:12px;text-decoration:none;background:var(--card2);border:1px solid var(--line);font-weight:800;transition:background .2s,border-color .2s}
.shop:hover{border-color:var(--y)}
.shop.main{background:var(--y);color:var(--ink);border-color:var(--y)}
.shop.main:hover{background:var(--y2)}
.shop small{display:block;font-size:11.5px;font-weight:700;opacity:.75}
details.more summary{list-style:none;cursor:pointer;font-size:13.5px;font-weight:800;color:var(--muted);padding:6px 2px;display:flex;justify-content:space-between}
details.more summary::-webkit-details-marker{display:none}
details.more summary::after{content:"+";color:var(--y)}
details.more[open] summary::after{content:"−"}
details.more .shop{margin-top:8px}
.backup{font-size:13px;color:var(--muted);margin:0}
.cmpbtn{display:inline-flex;align-items:center;justify-content:center;gap:6px;font:inherit;font-size:13.5px;font-weight:800;color:var(--text);background:transparent;border:1px dashed var(--line);border-radius:10px;padding:8px;cursor:pointer;min-height:40px}
.cmpbtn[aria-pressed="true"]{border-style:solid;border-color:var(--y);color:var(--y)}
.empty{display:none;color:var(--muted);padding:20px;border:1px dashed var(--line);border-radius:16px;text-align:center}
/* compare bar + dialog */
.cmpbar{position:fixed;left:50%;bottom:16px;transform:translate(-50%,140%);z-index:40;display:flex;gap:10px;align-items:center;background:#111;border:1px solid var(--y);border-radius:999px;padding:8px 8px 8px 18px;box-shadow:0 18px 50px rgba(0,0,0,.6);transition:transform .25s,visibility .25s;visibility:hidden;font-weight:800;font-size:14px;max-width:calc(100% - 24px)}
.cmpbar.on{transform:translate(-50%,0);visibility:visible}
.cmpbar button{font:inherit;font-weight:800;border:0;border-radius:999px;padding:10px 16px;cursor:pointer}
.cmpbar .go{background:var(--y);color:var(--ink)}
.cmpbar .go:disabled{opacity:.45;cursor:default}
.cmpbar .x{background:var(--card2);color:var(--text)}
dialog{width:min(900px,calc(100% - 24px));max-height:calc(100% - 24px);border:1px solid var(--line);border-radius:20px;background:var(--bg2);color:var(--text);padding:0}
dialog::backdrop{background:rgba(0,0,0,.7)}
.dlg-h{display:flex;justify-content:space-between;align-items:center;padding:14px 18px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--bg2)}
.dlg-h h3{margin:0;font-family:"Brand",sans-serif;font-weight:900;font-size:22px}
.dlg-h button{font:inherit;font-weight:800;background:var(--card2);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:8px 12px;cursor:pointer}
.cmpt{width:100%;border-collapse:collapse;font-size:14.5px}
.cmpt th,.cmpt td{padding:11px 14px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top;width:42%}
.cmpt th{width:16%;color:var(--muted);font-weight:700;font-size:13px}
.cmpt img{background:#fff;border-radius:10px;width:100%;max-width:200px;aspect-ratio:1;object-fit:contain;padding:6%}
.cmpt .pr{font-family:"Brand",sans-serif;font-weight:900;font-size:22px;color:var(--y)}
.dlg-b{padding:16px 18px 20px}
.cvh{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.cvh>div{display:grid;justify-items:center;text-align:center;gap:4px}
.cvh img{background:#fff;border-radius:14px;width:100%;max-width:180px;aspect-ratio:1;object-fit:contain;padding:6%}
.cvh b{font-size:16px;line-height:1.2}
.cvh .pr{font-family:"Brand",sans-serif;font-weight:900;font-size:26px;color:var(--y)}
.cvh small{color:var(--muted);font-size:12.5px}
.cvt{font-family:"Brand",sans-serif;font-weight:900;font-size:19px;margin:18px 0 10px}
.cvp{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.cvp>div{border:1px solid rgba(255,212,0,.45);background:rgba(255,212,0,.07);border-radius:14px;padding:12px 14px}
.cvp p{margin:0 0 6px;font-size:14px}
.cvp ul{margin:0;padding-left:18px;font-size:14px;display:grid;gap:4px}
.cvv{margin:14px 0 0;background:var(--card);border-radius:12px;padding:10px 14px;font-size:14px}
.cmpt th small{display:block;font-weight:600;font-size:11.5px;color:var(--muted);margin-top:2px}
.cmpt td.win{color:var(--text);font-weight:800}
.stars{color:var(--y);letter-spacing:1px}.stars i{font-style:normal;color:#444}
.cmpt .ok{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:var(--ok);color:#06210d;font-size:12px;font-weight:900}
/* setups */
.setup{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:18px;display:grid;gap:16px}
.setup-h{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:10px}
.setup-h h3{margin:0;font-family:"Brand",sans-serif;font-weight:900;font-size:clamp(24px,3vw,32px)}
.setup-h p{margin:2px 0 0;color:var(--muted)}
.total{font-size:clamp(26px,3vw,36px);color:var(--y);white-space:nowrap}
.total small{display:block;font-family:system-ui,sans-serif;font-weight:700;font-size:12px;color:var(--muted);text-align:right}
.items{display:grid;gap:10px}
@media (min-width:760px){.items{grid-template-columns:repeat(2,1fr)}}
@media (min-width:1150px){.items{grid-template-columns:repeat(var(--n),1fr)}}
.item{display:grid;grid-template-columns:84px 1fr;gap:12px;align-items:center;background:var(--bg2);border:1px solid var(--line);border-radius:16px;padding:10px}
@media (min-width:1150px){.item{grid-template-columns:1fr;align-content:start}}
.item .ph{background:#fff;border-radius:11px;aspect-ratio:1;overflow:hidden}
.item .ph img{width:100%;height:100%;object-fit:contain;padding:7%}
.item .k{font-size:12px;font-weight:800;color:var(--y);text-transform:uppercase;letter-spacing:.06em}
.item .n{font-weight:800;line-height:1.25;margin:2px 0 6px}
.item .shop{min-height:42px;padding:7px 11px;font-size:14px}
/* how, vote, soon */
.how{background:var(--bg2);border:1px solid var(--line);border-radius:22px;padding:22px}
.steps{display:grid;gap:12px;margin:0;padding:0;list-style:none;counter-reset:s}
@media (min-width:760px){.steps{grid-template-columns:repeat(2,1fr)}}
@media (min-width:1100px){.steps{grid-template-columns:repeat(4,1fr)}}
.steps li{counter-increment:s;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 14px 14px 58px;position:relative}
.steps li::before{content:counter(s);position:absolute;left:14px;top:14px;width:30px;height:30px;border-radius:9px;background:var(--y);color:var(--ink);font-family:"Brand",sans-serif;font-weight:900;display:grid;place-items:center}
.steps b{display:block;margin-bottom:2px}
.steps span{color:var(--muted);font-size:14.5px}
.vote{display:grid;gap:14px;background:linear-gradient(135deg,rgba(255,212,0,.12),rgba(255,212,0,.02));border:1px solid rgba(255,212,0,.35);border-radius:22px;padding:22px}
.vote .opts{display:flex;flex-wrap:wrap;gap:10px}
.vote a{display:inline-flex;align-items:center;gap:8px;font-weight:800;text-decoration:none;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px}
.vote a:hover{border-color:var(--y)}
.vote a b{font-size:11.5px;color:var(--ink);background:var(--y);border-radius:5px;padding:2px 6px}
.soon{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:0 0 14px}
.soon div{border:1px dashed var(--line);border-radius:16px;padding:18px;display:flex;align-items:center;gap:12px;font-weight:800}
.soon span{font-size:28px}
.soon em{margin-left:auto;font-style:normal;font-size:12px;font-weight:800;color:var(--ink);background:var(--y);border-radius:6px;padding:2px 8px}
.cta{display:flex;justify-content:center;align-items:center;text-align:center;gap:10px;padding:15px 18px;min-height:56px;border-radius:16px;font-weight:900;text-decoration:none;background:var(--y);color:var(--ink);font-size:17px}
.cta:hover{background:var(--y2)}
/* footer */
footer{border-top:1px solid var(--line);background:rgba(0,0,0,.35);padding:34px 0 40px;color:var(--muted);font-size:14px}
.fgrid{display:grid;gap:24px}
@media (min-width:800px){.fgrid{grid-template-columns:2fr 1fr 1fr}}
footer h4{color:var(--text);margin:0 0 10px;font-size:14px;text-transform:uppercase;letter-spacing:.08em}
footer ul{list-style:none;margin:0;padding:0;display:grid;gap:7px}
footer a{text-decoration:none}
footer a:hover{color:var(--y)}
footer .social{display:flex;gap:8px;margin-top:12px}
.fine{margin-top:26px;padding-top:18px;border-top:1px solid var(--line);font-size:13px}
/* back to top */
.totop{position:fixed;right:16px;bottom:16px;z-index:35;width:48px;height:48px;border-radius:14px;border:1px solid var(--line);background:var(--card2);color:var(--y);display:grid;place-items:center;font-size:20px;opacity:0;pointer-events:none;transform:translateY(10px);transition:opacity .2s,transform .2s;cursor:pointer}
.totop.on{opacity:1;pointer-events:auto;transform:none}
.cmpbar.on~.totop{bottom:84px}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid var(--y);outline-offset:2px}
.reveal{opacity:0;transform:translateY(14px);transition:opacity .5s,transform .5s}
.reveal.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important;animation:none!important;scroll-behavior:auto!important}.reveal{opacity:1;transform:none}}
"""

CSS += """
.nav span{cursor:default}
.wa{display:inline-flex;align-items:center;gap:8px;font-weight:800;font-size:14.5px;text-decoration:none;color:#fff;background:#1fa855;border-radius:12px;padding:10px 14px;margin-top:14px}
.wa:hover{background:#25c062}
.wa svg{font-size:18px}
.checked{font-size:12px;color:var(--muted);margin:0}
/* quiz */
.quiz{background:var(--bg2);border:1px solid var(--line);border-radius:22px;padding:22px;display:grid;gap:14px}
.qstep{display:grid;gap:10px}
.qstep[hidden]{display:none}
.qstep p{margin:0;font-weight:800}
.qopts{display:flex;flex-wrap:wrap;gap:8px}
.qopts button{font:inherit;font-weight:800;font-size:14.5px;color:var(--text);background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;cursor:pointer;min-height:44px}
.qopts button:hover{border-color:var(--y)}
.qres{display:grid;grid-template-columns:96px 1fr;gap:14px;align-items:center;background:var(--card);border:1px solid var(--y);border-radius:16px;padding:12px}
.qres img{background:#fff;border-radius:12px;width:96px;height:96px;object-fit:contain;padding:6%}
.qres b{display:block;font-size:18px}
.qres a.go{display:inline-block;margin-top:8px;font-weight:900;color:var(--ink);background:var(--y);border-radius:10px;padding:8px 12px;text-decoration:none}
.qagain{font:inherit;font-size:13.5px;font-weight:800;color:var(--muted);background:none;border:0;cursor:pointer;text-decoration:underline;justify-self:start;padding:0}
/* vote */
.vote .opts button{display:inline-flex;align-items:center;gap:8px;font:inherit;font-weight:800;color:var(--text);background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px 16px;cursor:pointer;min-height:48px}
.vote .opts button:hover{border-color:var(--y)}
.vote .opts button:disabled{opacity:.6;cursor:wait}
.vote .opts[hidden],.vres[hidden],.quiz[hidden],.vote[hidden]{display:none}
.bars{display:grid;gap:10px}
.barrow{display:grid;gap:4px}
.barrow .lab{display:flex;justify-content:space-between;font-weight:800;font-size:14.5px}
.barrow .lab span:last-child{color:var(--muted)}
.barrow .track{height:14px;border-radius:999px;background:var(--card);overflow:hidden;border:1px solid var(--line)}
.barrow .fill{height:100%;background:var(--y);border-radius:999px;width:0;transition:width .8s}
.barrow.mine .lab span:first-child::after{content:" ✓ vote dyalek";color:var(--y);font-size:12.5px}
.vnote{font-size:13px;color:var(--muted);margin:0}
.vfollow{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;background:rgba(255,212,0,.1);border:1px dashed rgba(255,212,0,.5);border-radius:14px;padding:12px 14px;font-weight:800}
.vfollow a{color:var(--ink);background:var(--y);border-radius:10px;padding:8px 12px;text-decoration:none;white-space:nowrap}
/* follow bar after coming back from a shop */
.fbar{position:fixed;left:12px;right:12px;top:72px;z-index:45;max-width:560px;margin:0 auto;display:flex;gap:10px;align-items:center;background:#111;border:1px solid var(--y);border-radius:16px;padding:10px 10px 10px 14px;box-shadow:0 18px 50px rgba(0,0,0,.6);transform:translateY(-160%);transition:transform .3s;font-weight:800;font-size:14px}
.fbar.on{transform:none}
.fbar[hidden]{display:none}
.fbar a{margin-left:auto;color:var(--ink);background:var(--y);border-radius:10px;padding:8px 12px;text-decoration:none;white-space:nowrap}
.fbar button{font:inherit;background:none;border:0;color:var(--muted);cursor:pointer;font-size:18px;padding:4px 6px}
"""

ICON["wa"] = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 21l1.6-4.7A8.5 8.5 0 1 1 8 19.6z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1.3-1.3-2-1-1 .8a4 4 0 0 1-2.3-2.3l.8-1-1-2z" fill="currentColor" stroke="none"/></svg>'

API = d.get("api", "").rstrip("/")
CHECKED = d["checked"]

JS = """
(function(){
var d=document,API=__API__,CHECKED=__CHECKED__;
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
function beacon(path,obj){if(!API)return;try{var b=JSON.stringify(obj);if(navigator.sendBeacon){navigator.sendBeacon(API+path,new Blob([b],{type:'text/plain'}))}else{fetch(API+path,{method:'POST',body:b,keepalive:true})}}catch(e){}}
var q=new URLSearchParams(location.search),tag=q.get('r')||q.get('utm_campaign')||'';
if(tag){ls('sm_tag',tag);beacon('/visit',{r:tag})}else{tag=ls('sm_tag')||''}
// reveal on scroll
var io='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{rootMargin:'0px 0px -40px'}):null;
d.querySelectorAll('.reveal').forEach(function(el){io?io.observe(el):el.classList.add('in')});
if(matchMedia('(min-width:1200px)').matches){d.querySelectorAll('details.more').forEach(function(x){x.open=true})}
// checked X days ago
var days=Math.max(0,Math.floor((Date.now()-new Date(CHECKED+'T12:00:00').getTime())/864e5));
d.querySelectorAll('.checked').forEach(function(el){el.textContent=days===0?'Prix checkina lyoum':(days===1?'Prix checkina lbare7':'Prix checkina 9bel '+days+' iyam')});
// back to top
var tt=d.querySelector('.totop');
if(tt){addEventListener('scroll',function(){tt.classList.toggle('on',scrollY>900)},{passive:true});tt.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})}
// shop clicks: count them, and offer a follow when the visitor comes back
var away=false;
d.querySelectorAll('a[data-shop]').forEach(function(a){a.addEventListener('click',function(){beacon('/click',{p:a.dataset.p,s:a.dataset.shop,r:tag});away=true})});
var fbar=d.querySelector('.fbar');
d.addEventListener('visibilitychange',function(){if(d.visibilityState==='visible'&&away&&fbar&&!ls('sm_fbar')){ls('sm_fbar','1');fbar.hidden=false;requestAnimationFrame(function(){fbar.classList.add('on')})}});
if(fbar){fbar.querySelector('button').addEventListener('click',function(){fbar.classList.remove('on')})}
// filters
var fb=d.querySelectorAll('[data-filter]');
fb.forEach(function(b){b.hidden=false});
d.querySelectorAll('.fsep').forEach(function(s){s.hidden=false});
function apply(f){var n=0;d.querySelectorAll('[data-tags]').forEach(function(el){var ok=f==='all'||el.dataset.tags.split(' ').indexOf(f)>-1;el.hidden=!ok;if(ok&&el.classList.contains('card'))n++});
 var em=d.querySelector('.empty');if(em)em.style.display=n?'none':'block';}
fb.forEach(function(b){b.addEventListener('click',function(){fb.forEach(function(x){x.setAttribute('aria-pressed',x.dataset.filter===b.dataset.filter)});apply(b.dataset.filter);if(b.classList.contains('ftile')){var g=d.getElementById('top');if(g&&g.getBoundingClientRect().top<0)g.scrollIntoView({behavior:'smooth'})}})});
// compare
var data=JSON.parse((d.getElementById('cmpdata')||{}).textContent||'{}');
var sel=[],bar=d.querySelector('.cmpbar'),dlg=d.querySelector('dialog');
d.querySelectorAll('.cmpbtn').forEach(function(b){b.hidden=false;b.addEventListener('click',function(){var k=b.dataset.k,i=sel.indexOf(k);
 if(i>-1){sel.splice(i,1)}else{if(sel.length===2){var old=sel.shift();var ob=d.querySelector('.cmpbtn[data-k="'+old+'"]');if(ob)ob.setAttribute('aria-pressed','false')}sel.push(k)}
 b.setAttribute('aria-pressed',sel.indexOf(k)>-1);upd()})});
function upd(){if(!bar)return;bar.classList.toggle('on',sel.length>0);bar.querySelector('.cnt').textContent=sel.length===1?'Khtar souris akhra':'2 souris m5tarin';bar.querySelector('.go').disabled=sel.length<2}
function row(l,f){return '<tr><th>'+l+'</th>'+sel.map(function(k){return '<td>'+f(data[k])+'</td>'}).join('')+'</tr>'}
if(bar){bar.querySelector('.x').addEventListener('click',function(){sel=[];d.querySelectorAll('.cmpbtn').forEach(function(b){b.setAttribute('aria-pressed','false')});upd()});
 bar.querySelector('.go').addEventListener('click',function(){var A=data[sel[0]],B=data[sel[1]],L=[A,B];
  function cell(p,win,txt){return '<td class="'+(win?'win':'')+'">'+(win?'<span class="ok">✓</span> ':'')+txt+'</td>'}
  function r(label,hint,fa,fb,wa,wb){return '<tr><th>'+label+(hint?'<small>'+hint+'</small>':'')+'</th>'+cell(A,wa,fa)+cell(B,wb,fb)+'</tr>'}
  var cheap=A.pnum<B.pnum?A:(B.pnum<A.pnum?B:null),diff=Math.abs(A.pnum-B.pnum);
  var light=(A.wnum&&B.wnum&&Math.abs(A.wnum-B.wnum)>=10)?(A.wnum<B.wnum?A:B):null;
  var batw=(A.bh&&B.bh&&Math.max(A.bh,B.bh)>=1.3*Math.min(A.bh,B.bh))?(A.bh>B.bh?A:B):null;
  var better=A.lv>B.lv?A:(B.lv>A.lv?B:null);
  var dpiOk=A.dnum>=8000&&B.dnum>=8000;
  function stars(v){var f=Math.floor(v),h=v-f>=.5;return '<span class="stars">'+'★'.repeat(f)+(h?'⯪':'')+'<i>'+'★'.repeat(5-f-(h?1:0))+'</i></span> '+String(v).replace('.',',')+'/5'}
  var verdict;
  if(better&&cheap&&better!==cheap){verdict='<b>'+better.name+'</b> a7san (niveau '+String(better.lv).replace('.',',')+'/5). <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>.<br>3andek l budget → <b>'+better.name+'</b>. Bghiti tw9er flous → <b>'+cheap.name+'</b>.'}
  else if(better){verdict='<b>'+better.name+'</b> a7san'+(cheap===better?' w ar5es b <b>'+diff+' DH</b>. Khoudha bla tfkir.':', w b nafs taman.')}
  else if(cheap){verdict='Jouj f nafs niveau. <b>'+cheap.name+'</b> ar5es b <b>'+diff+' DH</b>, khtar 3la 7sab chno katl3ab (chouf lfo9).'}
  else{verdict='Jouj f nafs niveau w nafs taman: khtar 3la 7sab chno katl3ab (chouf lfo9).'}
  var h='<div class="cvh">'+L.map(function(p){return '<div><img src="'+p.img+'" alt="" referrerpolicy="no-referrer"><b>'+p.name+'</b><span class="pr">'+p.price+'</span><small>'+p.shop+' · '+p.tier+'</small></div>'}).join('')+'</div>'
  +'<h4 class="cvt">Chkoun nchri?</h4><div class="cvp">'+L.map(function(p){return '<div><p>Khoud <b>'+p.name+'</b> ila:</p><ul>'+p.pick.map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul></div>'}).join('')+'</div>'
  +'<p class="cvv">💡 '+verdict+'</p>'
  +'<h4 class="cvt">L far9 b sor3a</h4><table class="cmpt"><tbody>'
  +r('Niveau','Ch7al mzyana f kolchi',stars(A.lv),stars(B.lv),better===A,better===B)
  +r('Prix','',A.price,B.price,cheap===A,cheap===B)
  +r('Wazn',light?'Khfif = ahsan f FPS':'Far9 sghir, ma kaybanch',A.weight||'—',B.weight||'—',light===A,light===B)
  +r('Khit','',A.wireless?'Bla khit':'B lkhit',B.wireless?'Bla khit':'B lkhit',false,false)
  +r('Batterie','',A.bat||'—',B.bat||'—',batw===A,batw===B)
  +r('Marque','',A.brand||'—',B.brand||'—',false,false)
  +r('Capteur',dpiOk?'Jouj mzyanin, l far9 ma kaybanch f l3ab':'',A.dpi+' DPI',B.dpi+' DPI',!dpiOk&&A.dnum>B.dnum,!dpiOk&&B.dnum>A.dnum)
  +r('Machi mzyan','',A.cons.join('<br>'),B.cons.join('<br>'),false,false)
  +'</tbody></table>';
 dlg.querySelector('.dlg-b').innerHTML=h;dlg.showModal()});
 dlg.querySelector('.close').addEventListener('click',function(){dlg.close()});
 dlg.addEventListener('click',function(ev){if(ev.target===dlg)dlg.close()})}
// quiz
var qz=d.querySelector('.quiz');
if(qz){var ans={},steps=qz.querySelectorAll('.qstep'),res=qz.querySelector('.qout');
 qz.hidden=false;
 qz.querySelectorAll('.qopts button').forEach(function(b){b.addEventListener('click',function(){var st=b.closest('.qstep');ans[st.dataset.q]=b.dataset.v;st.hidden=true;var nx=st.nextElementSibling;
  if(nx&&nx.classList.contains('qstep')){nx.hidden=false}else{show()}})});
 function show(){var list=Object.keys(data).map(function(k){var x=data[k];x.k=k;return x}).filter(function(x){return x.budget<=+ans.b});
  var w=list.filter(function(x){return ans.w==='any'||(ans.w==='wl'?x.wireless:!x.wireless)});if(!w.length)w=list;
  var g=w.filter(function(x){return ans.g==='all'||x.uses.indexOf(ans.g)>-1||x.uses.indexOf('Kolchi')>-1});if(!g.length)g=w;
  g.sort(function(a,b){return b.budget-a.budget});var p=g[0];
  res.innerHTML=p?'<div class="qres"><img src="'+p.img+'" alt="" referrerpolicy="no-referrer"><div><small>Hadi li tnasbek:</small><b>'+p.name+'</b>'+p.price+' · '+p.tier+'<br><a class="go" href="#t'+p.tid+'">Chouf fin tcherriha →</a></div></div>':'';
  res.hidden=false;qz.querySelector('.qagain').hidden=false}
 qz.querySelector('.qagain').addEventListener('click',function(){ans={};steps.forEach(function(s,i){s.hidden=i>0});res.hidden=true;this.hidden=true})}
// vote
var vb=d.querySelector('.vote');
if(vb&&API){vb.hidden=false;var opts=vb.querySelector('.opts'),out=vb.querySelector('.vres');
 var dev=ls('sm_dev');if(!dev){dev=(crypto.randomUUID?crypto.randomUUID():String(Math.random()).slice(2)+Date.now());ls('sm_dev',dev)}
 var mine=ls('sm_vote');
 function draw(r){var t=0,ks=Object.keys(r.counts||{});ks.forEach(function(k){t+=r.counts[k]});
  out.innerHTML='<div class="bars">'+[].map.call(opts.querySelectorAll('button'),function(b){var k=b.dataset.v,n=(r.counts||{})[k]||0,pc=t?Math.round(n*100/t):0;return '<div class="barrow'+(k===mine?' mine':'')+'"><div class="lab"><span>'+b.dataset.l+'</span><span>'+pc+'% · '+n+'</span></div><div class="track"><div class="fill" data-w="'+pc+'"></div></div></div>'}).join('')+'</div><p class="vnote">'+t+' vote f total.</p><div class="vfollow"><span>Li rb7at ghadi tji f Reel. Follow bach matfoutekch.</span><a href="'+vb.dataset.ig+'" target="_blank" rel="noopener">Follow @forze.oussama</a></div>';
  opts.hidden=true;out.hidden=false;requestAnimationFrame(function(){out.querySelectorAll('.fill').forEach(function(f){f.style.width=f.dataset.w+'%'})})}
 function err(){out.innerHTML='<p class="vnote">Ma9dernach nsajlo l vote daba. 3awed men b3d.</p>';out.hidden=false;opts.querySelectorAll('button').forEach(function(b){b.disabled=false})}
 if(mine){fetch(API+'/results').then(function(r){return r.json()}).then(draw).catch(function(){})}
 opts.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){opts.querySelectorAll('button').forEach(function(x){x.disabled=true});
  fetch(API+'/vote',{method:'POST',headers:{'content-type':'text/plain'},body:JSON.stringify({c:b.dataset.v,d:dev})}).then(function(r){return r.json()}).then(function(r){if(r.error&&!r.counts){err();return}mine=r.mine||b.dataset.v;ls('sm_vote',mine);draw(r)}).catch(err)})})}
})();
""".replace("__API__", json.dumps(API)).replace("__CHECKED__", json.dumps(CHECKED))


def head(title, desc=None, extra="", noindex=False):
    meta = f'<meta name="description" content="{e(desc)}">\n' if desc else ""
    rob = '<meta name="robots" content="noindex">\n' if noindex else ""
    gsc = f'<meta name="google-site-verification" content="{e(d["gsc"])}">\n' if d.get("gsc") else ""
    return f"""<!doctype html>
<html lang="fr-MA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
{meta}{rob}{gsc}{extra}<meta name="theme-color" content="#0a0b0d">
<meta name="color-scheme" content="dark">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/InterDisplay-Black.woff" as="font" type="font/woff" crossorigin>
<style>{CSS}</style>
</head>
<body>"""


def analytics():
    if not d.get("cf_beacon"):
        return ""
    return (f"<script defer src=\"https://static.cloudflareinsights.com/beacon.min.js\" "
            f"data-cf-beacon='{{\"token\": \"{e(d['cf_beacon'])}\"}}'></script>")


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


EXT = 'target="_blank" rel="noopener"'
SETUP_LIVE = bool(d.get("setup_live"))


def topbar(active):
    def link(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    setup_link = link('setup.html', 'Setup kamel', 'setup') if SETUP_LIVE else '<span>Setup kamel<small>9RIB</small></span>'
    soon = "".join(f'<span>{e(c["name"].replace(" gaming", ""))}<small>9RIB</small></span>' for c in d["coming"] if c["id"] != "setup")
    return f"""<header class="bar"><div class="wrap">
  <a class="logo" href="./">SETUP MOTAFAR</a>
  <nav class="nav" aria-label="Menu">{link('./', 'Souris', 'souris')}{setup_link}{soon}</nav>
  <a class="follow" href="{IG_URL}" {EXT}>{ICON['ig']} Follow</a>
</div></header>"""


def footer():
    setup_li = '<li><a href="setup.html">Setup kamel</a></li>' if SETUP_LIVE else ""
    soon = "".join(f'<li>{e(c["name"])}</li>' for c in d["coming"] if SETUP_LIVE is False or c["id"] != "setup")
    return f"""<footer><div class="wrap">
  <div class="fgrid">
    <div><a class="logo" href="./">SETUP MOTAFAR</a>
      <p style="margin:12px 0 0;max-width:30em">Ahsan gear gaming l kol budget f lMaghrib, b les prix dyal les boutiques marocaines. Dyal <a href="{IG_URL}" {EXT}>ForZe Oussama</a>.</p>
      <div class="social"><a class="iconbtn" href="{e(C['youtube'])}" {EXT} aria-label="YouTube">{ICON['yt']}</a><a class="iconbtn" href="{IG_URL}" {EXT} aria-label="Instagram">{ICON['ig']}</a><a class="iconbtn" href="{WA_URL}" {EXT} aria-label="Partager f WhatsApp">{ICON['wa']}</a></div></div>
    <div><h4>Pages</h4><ul><li><a href="./">Top souris</a></li>{setup_li}<li><a href="./#quiz">Chno souris tnasbek?</a></li><li><a href="./#vote">Vote</a></li><li><a href="confidentialite.html">Confidentialité</a></li></ul></div>
    <div><h4>Bientôt</h4><ul>{soon}</ul></div>
  </div>
  <p class="fine">Akhir check dyal les prix: {e(d['checked_label'])}. Les prix kaytbedlo dghya: chouf l prix w stock f boutique 9bel ma techri. Ma kayn 7ta lien affilié.</p>
</div></footer>
<button class="totop" aria-label="Rje3 l fo9">{ICON['up']}</button>"""


IMG_DIR = ROOT / "assets" / "img"


def img_src(k):
    for x in ("png", "jpg", "webp"):
        if (IMG_DIR / f"{k}.{x}").exists():
            return f"assets/img/{k}.{x}"
    return P[k]["img"]


def ph(src, alt, eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    rp = '' if src.startswith("assets/") else ' referrerpolicy="no-referrer"'
    return f'<img src="{e(src)}" alt="{e(alt)}" width="400" height="400" {load} decoding="async"{rp}>'


def shop_a(o, k, cls="shop", label=None):
    url = o["url"] + ("&" if "?" in o["url"] else "?") + "utm_source=setupmotafar&utm_medium=referral"
    small = f"<small>{label}</small>" if label else ""
    return (f'<a class="{cls}" href="{e(url)}" target="_blank" rel="nofollow noopener" data-shop="{e(o["shop"])}" data-p="{k}">'
            f'<span>{e(o["shop"])}{small}</span><strong>{dh(o["price"])}</strong></a>')


def specs(p):
    out = [f'<li>{ICON["wireless"]}Bla khit</li>' if p.get("wireless") else f'<li>{ICON["wire"]}B lkhit</li>']
    if p.get("dpi"):
        out.append(f'<li>{ICON["dpi"]}{int(p["dpi"]):,} DPI</li>'.replace(",", " "))
    if p.get("weight"):
        out.append(f'<li>{ICON["weight"]}{e(p["weight"])}</li>')
    if p.get("extra"):
        out.append(f'<li>{ICON["star"]}{e(p["extra"])}</li>')
    return "".join(out)


def tags(p):
    t = ["wl" if p.get("wireless") else "wired"] + [u.lower().replace("é", "e") for u in p.get("uses", [])]
    return " ".join(t)


WA_TEXT = "Ahsan souris gaming l kol budget f lMaghrib, b les prix dyal les boutiques 👇 " + SITE_URL + "?r=whatsapp"
WA_URL = "https://wa.me/?text=" + __import__("urllib.parse").parse.quote(WA_TEXT)

# ---------- index (souris) ----------
tiers = d["tiers"]
N = len(tiers)
lo, hi = best(tiers[0]["product"]), best(tiers[-1]["product"])
tiles, cards, cmp, ld_items = [], [], {}, []
for i, t in enumerate(tiers, 1):
    k = t["product"]
    p = P[k]
    label = f"9el mn {int(t['id']):,} DH".replace(",", " ")
    o = p["offers"]
    src = img_src(k)
    tiles.append(f"""<a class="tile" href="#t{t['id']}" data-tags="{tags(p)}"><div class="ph">{ph(src, p['name'], eager=i <= 3)}</div>
      <span class="t">{label}</span><span class="n">{e(p['name'])}</span><span class="p">{dh(o[0]['price'])}</span></a>""")
    extra_shops = o[1:3]
    more = ""
    if extra_shops:
        more = (f'<details class="more"><summary>+{len(extra_shops)} boutiques</summary>'
                + "".join(shop_a(x, k, label="Kayna 7ta hna") for x in extra_shops) + "</details>")
    badge = f'<span class="badge">{ICON["star"]}{e(p["badge"])}</span>' if p.get("badge") else ""
    backup = ""
    if t.get("backup"):
        bk = t["backup"]
        b = P[bk]
        bo = b["offers"][0]
        bu = bo["url"] + ("&" if "?" in bo["url"] else "?") + "utm_source=setupmotafar&utm_medium=referral"
        backup = (f'<p class="backup">Khtiyar akhor {label.lower()}: <a href="{e(bu)}" target="_blank" rel="nofollow noopener" '
                  f'data-shop="{e(bo["shop"])}" data-p="{bk}">{e(b["name"])}</a>, {dh(bo["price"])} f {e(bo["shop"])}.</p>')
    drop = ""
    if p.get("prev_price") and p["prev_price"] > o[0]["price"]:
        drop = f'<span class="drop">−{p["prev_price"] - o[0]["price"]} DH</span>'
    pc = "".join(f'<li class="pro">{e(x)}</li>' for x in p["pros"]) + "".join(f'<li class="con">{e(x)}</li>' for x in p["cons"])
    cards.append(f"""
    <article class="card reveal{' best' if p.get('badge') == 'Ahsan khtiyar' else ''}" id="t{t['id']}" data-tags="{tags(p)}">
      <div class="photo">{badge}<span class="tag">{dh(o[0]['price'])}</span>{ph(src, p['name'])}</div>
      <p class="tier"><span class="num">{i}</span>{label}</p>
      <div><h3>{e(p['name'])}</h3><p class="for">Mzyana l: <b>{e(p['for_'])}</b></p></div>
      <ul class="specs">{specs(p)}</ul>
      <ul class="pc">{pc}</ul>
      <p class="why">{e(p['why'])}</p>
      <div class="bottom">
        <p class="stock">Kayna f stock f {p['stores_in_stock']} boutiques{drop}</p>
        <p class="checked">Prix checkina {e(d['checked_label'])}</p>
        {shop_a(o[0], k, 'shop main', 'Ar5es prix')}
        {more}
        {backup}
        <button class="cmpbtn" type="button" data-k="{k}" aria-pressed="false" hidden>{ICON['cmp']} Compari</button>
      </div>
    </article>""")
    cmp[k] = {"name": p["name"], "img": src, "price": dh(o[0]["price"]), "shop": o[0]["shop"], "tier": label,
              "budget": int(t["id"]), "tid": t["id"], "uses": p.get("uses", []),
              "wireless": p.get("wireless"), "dpi": f'{int(p["dpi"]):,}'.replace(",", " "), "weight": p.get("weight"),
              "for": p["for_"], "pros": p["pros"], "cons": p["cons"],
              "pnum": o[0]["price"], "wnum": int("".join(c for c in (p.get("weight") or "0") if c.isdigit()) or 0),
              "dnum": int(p["dpi"]), "pick": p.get("pick_if", []), "bat": p.get("battery", ""), "bh": p.get("bat_h", 0), "lv": p.get("level", 0), "brand": p.get("brand", "")}
    ld_items.append({"@type": "ListItem", "position": i, "item": {
        "@type": "Product", "name": p["name"], "image": SITE_URL + src if src.startswith("assets/") else src,
        "description": p["why"],
        "offers": {"@type": "AggregateOffer", "priceCurrency": "MAD", "lowPrice": o[0]["price"],
                   "highPrice": max(x["price"] for x in o), "offerCount": len(o),
                   "availability": "https://schema.org/InStock"}}})

chips = "".join(f'<a class="chip" href="#t{t["id"]}">{int(t["id"]):,} DH</a>'.replace(",", " ") for t in tiers)
FICON = {
    "all": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="6" y="6" width="15" height="15" rx="7"/><rect x="27" y="6" width="15" height="15" rx="7"/><rect x="6" y="27" width="15" height="15" rx="7"/><rect x="27" y="27" width="15" height="15" rx="7"/></svg>',
    "wired": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 4c0 5-6 5-6 10"/><rect x="12" y="14" width="24" height="30" rx="12"/><path d="M24 14v9"/></svg>',
    "wl": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect x="12" y="16" width="24" height="28" rx="12"/><path d="M24 16v8"/><path d="M15 8a13 13 0 0 1 18 0M19 12a7 7 0 0 1 10 0"/></svg>',
    "fps": '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="15"/><circle cx="24" cy="24" r="3" fill="currentColor"/><path d="M24 3v10M24 35v10M3 24h10M35 24h10"/></svg>',
    "mmo": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M6 6l16 16"/><path d="M6 6h7l13 13-6 6L7 12z"/><path d="M16 29l-5 5M11 26l11 11"/><path d="M34 18c-4 0-7 1.5-9 3v8c0 6 4 10 9 12 5-2 9-6 9-12v-8c-2-1.5-5-3-9-3z"/></svg>',
    "debutant": '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M14 18h20a10 10 0 0 1 10 10v3a6 6 0 0 1-11 3l-3-4H18l-3 4a6 6 0 0 1-11-3v-3a10 10 0 0 1 10-10z"/><path d="M14 23v6M11 26h6"/><path d="M33 7l1.8 3.6 4 .6-2.9 2.8.7 4-3.6-1.9-3.6 1.9.7-4-2.9-2.8 4-.6z" fill="currentColor"/></svg>',
}
FILTERS = [("all", "Kolchi", "Ga3 les souris"), ("fps", "FPS", "CS2, Valorant, CoD"), ("mmo", "MMO / MOBA", "WoW, LoL, Dota"),
           ("debutant", "Débutant", "L li bda f gaming"), ("wired", "B lkhit", "Bla batterie"), ("wl", "Bla khit", "Bla khit, bla mochkil")]
def _fcount(f):
    return N if f == "all" else sum(1 for t in tiers if f in tags(P[t["product"]]).split())
filters = '<span class="sep fsep" hidden></span>' + "".join(
    f'<button class="chip fchip" type="button" data-filter="{f}" aria-pressed="{str(f == "all").lower()}" hidden><span class="fi">{FICON[f]}</span>{lab}</button>'
    for f, lab, sub in FILTERS)
fside = ('<aside class="fside" aria-label="Filtres"><p class="fside-h">Chno katl3ab?</p>' + "".join(
    f'<button class="ftile" type="button" data-filter="{f}" aria-pressed="{str(f == "all").lower()}" hidden>'
    f'<span class="ficon">{FICON[f]}</span><span class="ft"><b>{lab}</b><small>{sub}</small></span><em>{_fcount(f)}</em></button>'
    for f, lab, sub in FILTERS) + '</aside>')
def _ci(k):
    s = img_src(k)
    rp = "" if s.startswith("assets/") else ' referrerpolicy="no-referrer"'
    return f'<img src="{e(s)}" alt=""{rp}>'
collage = "".join(f'<div class="pc3 {c}">{_ci(k)}<span>{dh(best(k))}</span></div>'
                  for c, k in [("a", "g305"), ("b", "g102"), ("c", "sl1")])
budgets = "".join(f'<button type="button" data-v="{t["id"]}">{int(t["id"]):,} DH</button>'.replace(",", " ") for t in tiers)
quiz = f"""<section class="quiz reveal" id="quiz" aria-labelledby="qz" hidden>
  <div><h2 id="qz">Chno souris <em>tnasbek?</em></h2><p class="sub" style="margin:0">3 so2alat, w ngolo lik ahsan wa7da.</p></div>
  <div class="qstep" data-q="b"><p>1. Ch7al l budget dyalek?</p><div class="qopts">{budgets}</div></div>
  <div class="qstep" data-q="w" hidden><p>2. B lkhit wla bla khit?</p><div class="qopts"><button type="button" data-v="wired">B lkhit</button><button type="button" data-v="wl">Bla khit</button><button type="button" data-v="any">Kif kif</button></div></div>
  <div class="qstep" data-q="g" hidden><p>3. Chno katl3ab ktar?</p><div class="qopts"><button type="button" data-v="FPS">FPS (Valorant, CS, CoD)</button><button type="button" data-v="MMO">MMO / MOBA</button><button type="button" data-v="all">Chwiya mn kolchi</button></div></div>
  <div class="qout" hidden></div>
  <button class="qagain" type="button" hidden>3awed mn lowel</button>
</section>"""
vote_btns = "".join(f'<button type="button" data-v="{e(v["id"])}" data-l="{e(v["label"])}"><span aria-hidden="true">{v["emoji"]}</span>{e(v["label"])}</button>' for v in d["vote"])
coming = "".join(f'<div><span aria-hidden="true">{c["emoji"]}</span>{e(c["name"])}<em>9rib</em></div>' for c in d["coming"])
reel = ""
if d.get("reel_url"):
    reel = f"""<section class="reveal"><h2>Chouf <em>l video</em></h2><p class="sub">L Reel fin chra7t kol souris.</p>
    <a class="cta" href="{e(d['reel_url'])}" {EXT}>▶ Chouf l Reel f Instagram</a></section>"""
ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Top {N} souris gaming f lMaghrib", "itemListElement": ld_items}

title = "Top souris gaming l kol budget f lMaghrib (2026) | Setup Motafar"
desc = f"Top {N} souris gaming men {lo} 7tal {hi} DH, b les prix li tchafo f {d['stores_checked']} boutique marocaine w fin kayna f stock."
index = f"""{head(title, desc, og_tags('Ahsan souris gaming l kol budget f lMaghrib', desc))}
{topbar('souris')}
<div class="chipsbar"><div class="wrap">{chips}{filters}</div></div>
<div class="fbar" role="status" hidden><span>Mzyan? Follow bach tchouf la liste jaya.</span><a href="{IG_URL}" {EXT}>Follow</a><button type="button" aria-label="Sedd">✕</button></div>
<div class="wrap">
<section class="hero">
  <div>
    <p class="kicker">🖱️ Souris gaming · {e(d['checked_label'])}</p>
    <h1>Ahsan souris gaming <em>l kol budget</em> f lMaghrib</h1>
    <p class="lead">{N} souris, men {dh(lo)} 7tal {dh(hi)}. Kol wa7da m3a les boutiques li kayna fihom daba w b ar5es prix.</p>
    <ul class="facts"><li><b>{d['stores_checked']}</b> boutique checkina</li><li><b>{N}</b> budgets</li><li><b>0</b> lien sponsorisé</li></ul>
    <a class="wa" href="{WA_URL}" {EXT}>{ICON['wa']} Sift la liste l s7abek f WhatsApp</a>
  </div>
  <div class="side">
    <div class="collage" aria-hidden="true">{collage}</div>
    <aside class="creator">
      <img src="{e(C['avatar'])}" alt="{e(C['name'])}" width="60" height="60" referrerpolicy="no-referrer">
      <div><p class="who">Mol Chi</p><p class="name">{e(C['name'])} ✔</p><p class="stats"><b>{e(C['subs'])}</b> abonné f YouTube · <b>{e(C['videos'])}</b> video</p></div>
      <div class="links"><a class="iconbtn" href="{e(C['youtube'])}" {EXT} aria-label="YouTube">{ICON['yt']}</a><a class="iconbtn" href="{IG_URL}" {EXT} aria-label="Instagram">{ICON['ig']}</a></div>
    </aside>
  </div>
</section>
<section class="reveal" aria-labelledby="ov">
  <h2 id="ov">Liste dial <em>les souris</em></h2>
  <p class="sub">Clicki 3la chi souris bach tchouf tafasil w fin tcherriha.</p>
  <nav class="strip" aria-label="Liste dial les souris">{''.join(tiles)}</nav>
</section>
{quiz}
<section aria-labelledby="top">
  <h2 id="top">Top {N} <em>Souris</em></h2>
  <p class="sub">Clicki 3la «Compari» f 2 souris bach tchouf l far9 binathom.</p>
  <div class="toplay"><div><div class="grid">{''.join(cards)}</div>
  <p class="empty">Ma kayna 7ta souris b had l filtre.</p></div>{fside}</div>
</section>
{reel}
<section class="how reveal" aria-labelledby="how">
  <h2 id="how">Kifach <em>kankhtaro</em></h2>
  <p class="sub">Bla blabla, ghir l ar9am.</p>
  <ol class="steps">
    <li><b>{d['stores_checked']} boutique marocaine</b><span>Kan9raw les prix dyal kol boutique online f lMaghrib.</span></li>
    <li><b>Ghir li kayna f stock</b><span>Ila souris ma kaynach, ma katbanch.</span></li>
    <li><b>Ar5es prix lowel</b><span>W ila tsawaw, l boutiques li kanti9 fihom homa lowlin.</span></li>
    <li><b>Kan3awdo nchoufo</b><span>Kol prix checkinah f site dyal l boutique, w kankatbo fo9ach.</span></li>
  </ol>
</section>
<section class="vote reveal" id="vote" aria-labelledby="vt" data-ig="{IG_URL}" hidden>
  <div><h2 id="vt">Chno <em>nzidou</em> mn b3d?</h2><p class="sub" style="margin:0">Vote wa7d l kol wa7d, w chouf chno khtaro nass.</p></div>
  <div class="opts">{vote_btns}</div>
  <div class="vres" hidden></div>
</section>
<section class="reveal" aria-labelledby="next">
  <h2 id="next">Chno <em>jay</em></h2>
  <div class="soon">{coming}</div>
  <a class="cta" href="{IG_URL}" {EXT}>Follow @{e(IG)} bach matfoutekch la liste jaya →</a>
</section>
</div>
<div class="cmpbar" role="region" aria-label="Compari"><span class="cnt">Khtar souris akhra</span><button class="go" type="button" disabled>Compari</button><button class="x" type="button" aria-label="Annuler">✕</button></div>
{footer()}
<dialog aria-label="Comparaison"><div class="dlg-h"><h3>Comparaison</h3><button class="close" type="button">Sedd ✕</button></div><div class="dlg-b"></div></dialog>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
<script type="application/json" id="cmpdata">{json.dumps(cmp, ensure_ascii=False).replace('</', '<\\/')}</script>
<script>{JS}</script>
{analytics()}
</body>
</html>
"""
(ROOT / "index.html").write_text(index, encoding="utf-8")

# ---------- setup page (only published when setup_live is true) ----------
KIND = {"souris": "Souris", "clavier": "Clavier", "casque": "Casque", "tapis": "Tapis", "ecran": "Écran"}
if SETUP_LIVE:
    blocks = []
    for s in d["setups"]:
        items, total = [], 0
        for k in s["items"]:
            p = P[k]
            o = p["offers"][0]
            total += o["price"]
            items.append(f"""<div class="item"><div class="ph">{ph(img_src(k), p['name'])}</div><div>
            <span class="k">{KIND[p['cat']]}</span><p class="n">{e(p['name'])}</p>{shop_a(o, k, 'shop main')}</div></div>""")
        blocks.append(f"""<section class="setup reveal" id="s{s['id']}" style="--n:{len(s['items'])}">
          <div class="setup-h"><div><h3>{e(s['name'])}</h3><p>{e(s['tagline'])}</p></div>
          <div class="total">{dh(total)}<small>total, ar5es prix</small></div></div>
          <div class="items">{''.join(items)}</div></section>""")
    schips = "".join(f'<a class="chip" href="#s{s["id"]}">{e(s["name"].replace("Setup ", ""))}</a>' for s in d["setups"])
    stitle = "Setup gaming kamel b 1000, 2000 w 5000 DH f lMaghrib | Setup Motafar"
    sdesc = "Setups gaming kamlin b 1000, 2000 w 5000 DH, b les prix dyal les boutiques marocaines."
    setup = f"""{head(stitle, sdesc, og_tags('Setup gaming kamel l kol budget f lMaghrib', sdesc, 'setup.html'))}
{topbar('setup')}
<div class="chipsbar"><div class="wrap">{schips}</div></div>
<div class="wrap">
<section class="hero" style="grid-template-columns:1fr">
  <div><p class="kicker">🖥️ Setup kamel · {e(d['checked_label'])}</p>
  <h1>Setup gaming <em>kamel</em> l kol budget</h1>
  <p class="lead">Souris, clavier, casque w tapis (w écran f setup dyal 5000). Kolchi f stock f boutiques marocaines, b ar5es prix.</p></div>
</section>
{''.join(blocks)}
<section class="reveal"><a class="cta" href="{IG_URL}" {EXT}>Follow @{e(IG)} bach tchouf setups jdad →</a></section>
</div>
{footer()}
<script>{JS}</script>
{analytics()}
</body>
</html>
"""
else:
    setup = f"""<!doctype html><html lang="fr-MA"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url=./"><link rel="canonical" href="{SITE_URL}"><title>Setup kamel · 9rib | Setup Motafar</title></head>
<body><p>Setup kamel 9rib. <a href="./">Chouf ahsan souris l kol budget →</a></p></body></html>
"""
(ROOT / "setup.html").write_text(setup, encoding="utf-8")

privacy = f"""{head("Confidentialité | Setup Motafar", noindex=True)}
{topbar('')}
<div class="wrap" style="max-width:760px;padding-top:30px;padding-bottom:50px">
<h1 style="font-size:40px">Confidentialité</h1>
<p>Had site ma fih la cookies, la publicité, w ma kaytlob mennek 7ta information (la smiya, la email).</p>
<p><b>Hébergement:</b> site héberger 3and GitHub Pages (GitHub, Inc.). Bhal ay hébergeur, GitHub kaysajel l adresse IP dyal les visiteurs bach ykhdem service w y7mih. <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="nofollow noopener" style="color:var(--y)">Politique dyal GitHub</a>.</p>
<p><b>Statistiques:</b> kankhdmo b Cloudflare Web Analytics bach n3erfo ch7al men wa7d dkhel l site. Bla cookies, w ma kayt3e9belch 3lik men site l site. <a href="https://www.cloudflare.com/fr-fr/privacypolicy/" target="_blank" rel="nofollow noopener" style="color:var(--y)">Politique dyal Cloudflare</a>.</p>
<p><b>Vote w clicks:</b> mli katvoti, kansajlo l khtiyar dyalek w wa7d l numéro 3chwa2i li kaytsajel f l navigateur dyalek (bach ma tvotich jouj merrat). L adresse IP katt7wel l code ma kayt9rach (hash) w kankhdmo biha ghir bach nw9fo l spam; ma kansajlouhach kif ma hiya. Mli katclicki 3la boutique, kan7esbo l click (souris + boutique) bla ma n3erfo chkoun nta. Had les données kaytsajlo 3and Cloudflare.</p>
<p><b>Tsawer:</b> tswira dyal ForZe Oussama katchargaw men YouTube (Google){'' if all(img_src(t['product']).startswith('assets/') for t in tiers) else ', w chi tsawer dyal les produits men sites dyal les boutiques'}.</p>
<p>Les boutons dyal les boutiques, Instagram w WhatsApp kaydiwk l les sites dyalhom. Temma, les règles dyalhom homa li kaytab9o.</p>
<p>3andek chi so2al? Kteb l <a href="{IG_URL}" target="_blank" rel="noopener" style="color:var(--y)">@{e(IG)}</a> f Instagram.</p>
</div>
{footer()}
<script>{JS}</script>
</body>
</html>
"""
(ROOT / "confidentialite.html").write_text(privacy, encoding="utf-8")

notfound = f"""{head("Page ma kaynach | Setup Motafar", noindex=True)}
{topbar('')}
<div class="wrap" style="min-height:60vh;display:grid;place-items:center;text-align:center">
<div><h1>Had la page <em>ma kaynach</em></h1><p><a class="cta" href="/">Chouf ahsan souris l kol budget →</a></p></div></div>
{footer()}
</body>
</html>
"""
(ROOT / "404.html").write_text(notfound, encoding="utf-8")


# ---------- private stats page (key needed, not linked anywhere) ----------
stats = f"""{head("Stats | Setup Motafar", noindex=True)}
<div class="wrap" style="max-width:860px;padding-top:30px;padding-bottom:50px">
<h1 style="font-size:36px">Stats <em>dyal l site</em></h1>
<p class="sub">Visites, pages w pays: f Cloudflare &gt; Web Analytics. Hna: clicks, votes w Reels.</p>
<form id="f" style="display:flex;gap:8px;margin:0 0 18px"><input id="k" type="password" placeholder="Stats key" style="flex:1;font:inherit;padding:10px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--text)"><button class="follow" style="border:0">Chouf</button></form>
<div id="o"></div></div>
<script>
var API={json.dumps(API)},o=document.getElementById('o'),k=document.getElementById('k');
try{{k.value=localStorage.getItem('sm_key')||''}}catch(e){{}}
function t(title,rows,a,b){{return '<h3>'+title+'</h3><table class="cmpt"><tbody>'+(rows.length?rows.map(function(r){{return '<tr><td>'+(r[a]||'(bla tag)')+'</td><td><b>'+r[b]+'</b></td></tr>'}}).join(''):'<tr><td>Walo ba9i</td></tr>')+'</tbody></table>'}}
function go(e){{if(e)e.preventDefault();try{{localStorage.setItem('sm_key',k.value)}}catch(x){{}}
fetch(API+'/stats?key='+encodeURIComponent(k.value)).then(function(r){{return r.json()}}).then(function(s){{if(s.error){{o.textContent='Key ghalta.';return}}
var v=Object.keys(s.votes).map(function(x){{return {{c:x,n:s.votes[x]}}}}).sort(function(a,b){{return b.n-a.n}});
o.innerHTML=t('Votes',v,'c','n')+t('Clicks 3la kol souris',s.clicksByProduct,'p','n')+t('Clicks 3la kol boutique',s.clicksByShop,'s','n')+t('Visites men kol Reel / lien',s.visitsByTag,'r','n')+t('Clicks men kol Reel / lien',s.clicksByTag,'r','n')+t('Clicks kol nhar',s.clicksByDay,'day','n')}}).catch(function(){{o.textContent='Ma9dernach nchargiw.'}})}}
document.getElementById('f').addEventListener('submit',go);if(k.value)go();
</script>
</body>
</html>
"""
(ROOT / "stats.html").write_text(stats, encoding="utf-8")

urls = [SITE_URL] + ([SITE_URL + "setup.html"] if SETUP_LIVE else [])
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{d['checked']}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
print("built index.html, setup.html, confidentialite.html, 404.html, sitemap.xml")
