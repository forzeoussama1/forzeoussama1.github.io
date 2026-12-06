"""Daily price + stock CHECK for data/site.json (run by GitHub Actions).

It never changes the site by itself. It reads each stored shop link and writes
data/price_report.json listing what looks different (price moved, out of stock,
page unreadable). A person confirms those changes before they go live.

A reading only counts when the page's own product data agrees with itself
(the main product price from meta/JSON-LD), so numbers from "related products"
or WhatsApp links on the page are ignored. Only the Python standard library is used.
"""
import json
import re
import ssl
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "site.json"
REPORT = ROOT / "data" / "price_report.json"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SKIP_DOMAINS = {"electrostore.ma"}            # prices in its pages are placeholders
BIG_MOVE = 0.15                               # flag anything that moved more than 15 %


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "fr-MA,fr;q=0.9"})
    with urllib.request.urlopen(req, timeout=25, context=ssl.create_default_context()) as r:
        return r.read(3_000_000).decode("utf-8", "ignore")


def num(s):
    s = re.sub(r"[^\d,.]", "", str(s))
    if not s:
        return None
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".") if len(s.split(",")[-1]) <= 2 else s.replace(",", "")
    try:
        v = float(s)
    except ValueError:
        return None
    return int(round(v)) if 10 <= v <= 200000 else None


def product_jsonld(page):
    """Offers that belong to the page's main Product only."""
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(block.strip())
        except Exception:
            continue
        items = data if isinstance(data, list) else data.get("@graph", [data]) if isinstance(data, dict) else []
        for it in items:
            if isinstance(it, dict) and "Product" in str(it.get("@type", "")):
                off = it.get("offers")
                off = off[0] if isinstance(off, list) and off else off
                if isinstance(off, dict):
                    return num(off.get("price") or off.get("lowPrice")), str(off.get("availability", "")).lower()
    return None, ""


def read_offer(page):
    """(price or None, in_stock True/False/None, how)."""
    lp, av = product_jsonld(page)
    m = re.search(r'property=["\'](?:product|og):price:amount["\'][^>]*content=["\']([^"\']+)', page, re.I)
    mp = num(m.group(1)) if m else None
    price = None
    if lp and mp:
        price = lp if lp == mp else None          # two sources disagree: don't trust either
    else:
        price = lp or mp
    stock = None
    if av:
        stock = True if ("instock" in av or "limitedavailability" in av) else (False if ("outofstock" in av or "soldout" in av) else None)
    if stock is None:
        if re.search(r'class="[^"]*nl-stock-text[^"]*"[^>]*>\s*EN STOCK', page):
            stock = True
        elif re.search(r'id="product-availability"[^>]*>[\s\S]{0,200}?Rupture de stock', page):
            stock = False
        elif re.search(r'id="product-availability"[^>]*>[\s\S]{0,200}?Produit en stock', page, re.I):
            stock = True
    return price, stock


def main():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    report = {"date": date.today().isoformat(), "changes": [], "unreadable": [], "checked": 0}
    for key, p in d["products"].items():
        for o in p.get("offers", [])[:4]:                 # the shops visitors actually see
            dom = o.get("domain") or re.sub(r"^https?://(www\.)?([^/]+).*", r"\2", o["url"])
            if dom in SKIP_DOMAINS:
                continue
            report["checked"] += 1
            try:
                price, stock = read_offer(fetch(o["url"]))
            except Exception as ex:
                report["unreadable"].append({"product": key, "shop": o["shop"], "why": ex.__class__.__name__})
                continue
            item = {"product": key, "name": p["name"], "shop": o["shop"], "url": o["url"], "site_price": o["price"]}
            if stock is False:
                report["changes"].append({**item, "what": "out of stock"})
            elif price and price != o["price"]:
                move = (price - o["price"]) / o["price"]
                report["changes"].append({**item, "what": "price", "shop_price": price,
                                          "move_pct": round(move * 100, 1), "big": abs(move) > BIG_MOVE})
            elif price is None and stock is None:
                report["unreadable"].append({"product": key, "shop": o["shop"], "why": "no product data on page"})
            time.sleep(0.4)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"checked {report['checked']} links: {len(report['changes'])} to confirm, {len(report['unreadable'])} unreadable")
    for c in report["changes"]:
        print("  CONFIRM:", c["name"], "@", c["shop"], c["what"], c.get("site_price"), "->", c.get("shop_price", ""))
    summary = Path(__import__("os").environ.get("GITHUB_STEP_SUMMARY", "/dev/null"))
    with summary.open("a") as f:
        f.write(f"### Price check {report['date']}\n\n{report['checked']} links checked. Nothing on the site was changed.\n\n")
        for c in report["changes"]:
            f.write(f"- **{c['name']}** at {c['shop']}: {c['what']} {c.get('site_price','')} → {c.get('shop_price','')}\n")


if __name__ == "__main__":
    sys.exit(main())
