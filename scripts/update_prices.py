"""Daily price + stock UPDATE for data/site.json (run by GitHub Actions).

It reads every stored shop link and updates the site data:
- a price the page confirms is applied, unless it moved more than BIG_MOVE (then it is
  only listed in the report, because a jump that big is usually a wrong reading);
- an offer the page says is out of stock is marked "oos" and hidden by build.py,
  and shown again as soon as a later check finds it back in stock;
- each offer that was read gets "checked": today's date, shown on the mouse page.
Pages that cannot be read (many shops block GitHub's servers) keep their last price and date.
data/price_report.json lists everything that changed or could not be read.

A reading only counts when the page's own product data agrees with itself
(the main product price from meta/JSON-LD), so numbers from "related products"
or WhatsApp links on the page are ignored. Only the Python standard library is used.
"""
from concurrent.futures import ThreadPoolExecutor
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
TIME_BUDGET = 20 * 60                          # seconds of page reading, then save what was read
BIG_MOVE = 0.40                               # a bigger move is reported, not applied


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
    # bestmark.ma keeps "InStock" in its hidden data when the page itself says "Rupture / fin de vie"
    shown = re.search(r'bm-availability-card__status"[^>]*>\s*([^<]+)', page)
    if shown:
        stock = "rupture" not in shown.group(1).lower()
    if stock is None:
        if re.search(r'class="[^"]*nl-stock-text[^"]*"[^>]*>\s*EN STOCK', page):
            stock = True
        elif re.search(r'id="product-availability"[^>]*>[\s\S]{0,200}?Rupture de stock', page):
            stock = False
        elif re.search(r'id="product-availability"[^>]*>[\s\S]{0,200}?Produit en stock', page, re.I):
            stock = True
    return price, stock


MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
          "septembre", "octobre", "novembre", "décembre"]


MISS_LIMIT = 3   # a page that loads but shows no product this many days in a row: the shop dropped it


def gone(o, key, p, report, why):
    o["miss"] = o.get("miss", 0) + 1
    if o["miss"] >= MISS_LIMIT and not o.get("oos"):
        o["oos"] = True
        report["out_of_stock"].append({"product": key, "name": p["name"], "shop": o["shop"], "why": why})


def main():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    today = date.today()
    report = {"date": today.isoformat(), "applied": [], "out_of_stock": [], "back_in_stock": [],
              "not_applied": [], "unreadable": [], "checked": 0, "read": 0}
    live = set(d.get("live_cats") or [])          # locked categories are not checked: the live ones get the full time
    keys = [k for k, p in d["products"].items() if p.get("offers") and (not live or p.get("cat", "souris") in live)]
    # read every shop page first: one thread per shop (pages of the same shop one after another,
    # so no shop gets hammered), with a time budget so the job always finishes and saves
    jobs = {}
    for key in keys:
        for o in d["products"][key].get("offers", []):
            dom = o.get("domain") or re.sub(r"^https?://(www\.)?([^/]+).*", r"\2", o["url"])
            if dom not in SKIP_DOMAINS:
                jobs.setdefault(dom, []).append(o["url"])
    for dom, urls in jobs.items():                 # if time runs out, a different part is missed each day
        r = today.toordinal() % len(urls)
        jobs[dom] = urls[r:] + urls[:r]
    results, t0 = {}, time.time()

    def run_shop(urls):
        gap = 1.5                                  # seconds between two pages of the same shop
        for u in urls:
            for attempt in range(3):
                if time.time() - t0 > TIME_BUDGET:
                    return
                try:
                    results[u] = ("ok", read_offer(fetch(u)))
                    break
                except Exception as ex:
                    results[u] = ("err", ex)
                    if getattr(ex, "code", None) != 429:
                        break
                    gap = min(gap * 2, 12)         # the shop asks us to slow down: wait, then go slower
                    time.sleep(20 * (attempt + 1))
            time.sleep(gap)

    with ThreadPoolExecutor(max_workers=12) as pool:
        list(pool.map(run_shop, jobs.values()))
    for key in sorted(keys):
        p = d["products"][key]
        for o in p.get("offers", []):
            if o["url"] not in results:
                continue
            report["checked"] += 1
            kind, val = results[o["url"]]
            try:
                if kind == "err":
                    raise val
                price, stock = val
            except Exception as ex:
                code = getattr(ex, "code", None)
                if code in (404, 410):
                    gone(o, key, p, report, f"HTTP {code}")
                report["unreadable"].append({"product": key, "shop": o["shop"], "why": ex.__class__.__name__ + (f" {code}" if code else "")})
                continue
            if price is None and stock is None:
                gone(o, key, p, report, "no product data on page")
                report["unreadable"].append({"product": key, "shop": o["shop"], "why": "no product data on page"})
                continue
            o.pop("miss", None)
            report["read"] += 1
            item = {"product": key, "name": p["name"], "shop": o["shop"]}
            if stock is False:
                if not o.get("oos"):
                    report["out_of_stock"].append(item)
                o["oos"] = True
            else:
                if o.pop("oos", None):
                    report["back_in_stock"].append(item)
                if price and price != o["price"]:
                    move = (price - o["price"]) / o["price"]
                    if abs(move) > BIG_MOVE:
                        report["not_applied"].append({**item, "site_price": o["price"], "shop_price": price})
                        continue
                    report["applied"].append({**item, "from": o["price"], "to": price})
                    o["price"] = price
            o["checked"] = today.isoformat()
        p["offers"].sort(key=lambda o: o["price"])
    d["checked"] = today.isoformat()
    d["checked_label"] = f"{today.day} {MONTHS[today.month - 1]} {today.year}"
    DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"checked {report['checked']} links, read {report['read']}: {len(report['applied'])} prices updated, "
          f"{len(report['out_of_stock'])} out of stock, {len(report['back_in_stock'])} back, "
          f"{len(report['not_applied'])} big moves left as they were, {len(report['unreadable'])} unreadable")
    summary = Path(__import__("os").environ.get("GITHUB_STEP_SUMMARY", "/dev/null"))
    with summary.open("a") as f:
        f.write(f"### Price update {report['date']}\n\n{report['read']} of {report['checked']} shop pages read.\n\n")
        for c in report["applied"]:
            f.write(f"- {c['name']} at {c['shop']}: {c['from']} → {c['to']} DH\n")
        for c in report["out_of_stock"]:
            f.write(f"- {c['name']} at {c['shop']}: out of stock, hidden\n")
        for c in report["back_in_stock"]:
            f.write(f"- {c['name']} at {c['shop']}: back in stock\n")
        for c in report["not_applied"]:
            f.write(f"- NOT applied, check by hand: {c['name']} at {c['shop']} {c['site_price']} → {c['shop_price']} DH\n")


if __name__ == "__main__":
    sys.exit(main())
