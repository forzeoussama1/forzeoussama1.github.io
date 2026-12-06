"""Daily price + stock refresh for data/site.json (run by GitHub Actions).

For every stored shop link it reads the shop page, takes the price and the stock state,
then updates the offer. Out-of-stock offers are hidden, offers are re-sorted with the
trusted-first rule, and the previous best price is kept for the "price drop" badge.
If a shop can't be read (blocked, timeout, layout change), the old data for it is kept.
Only the Python standard library is used.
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
MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
          "septembre", "octobre", "novembre", "décembre"]
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
OUT_WORDS = ["rupture de stock", "en rupture", "indisponible", "out of stock", "épuisé",
             "outofstock", "plus disponible", "sold out"]
IN_WORDS = ["produit en stock", "en stock", "instock", "disponible", "in stock"]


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


def jsonld_offers(page):
    out = []
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            data = json.loads(block.strip())
        except Exception:
            continue
        stack = [data]
        while stack:
            x = stack.pop()
            if isinstance(x, list):
                stack.extend(x)
            elif isinstance(x, dict):
                if "price" in x or "lowPrice" in x:
                    out.append(x)
                stack.extend(v for v in x.values() if isinstance(v, (dict, list)))
    return out


def read_offer(page):
    """Returns (price or None, in_stock True/False/None)."""
    price, stock = None, None
    for o in jsonld_offers(page):
        p = num(o.get("price") or o.get("lowPrice"))
        if p:
            price = price or p
        av = str(o.get("availability", "")).lower()
        if av:
            stock = "instock" in av or "preorder" in av
            if stock is False and "outofstock" not in av and "soldout" not in av:
                stock = None
    if not price:
        m = (re.search(r'property=["\'](?:product|og):price:amount["\'][^>]*content=["\']([^"\']+)', page, re.I)
             or re.search(r'itemprop=["\']price["\'][^>]*content=["\']([^"\']+)', page, re.I)
             or re.search(r'data-price-amount=["\']([\d.]+)', page))
        if m:
            price = num(m.group(1))
    if stock is None:
        text = re.sub(r"<[^>]+>", " ", page[:1_500_000]).lower()
        main = text
        if any(w in main for w in OUT_WORDS) and not any(w in main for w in ("produit en stock",)):
            stock = False
        elif any(w in main for w in IN_WORDS):
            stock = True
    return price, stock


def sort_offers(offers, trusted):
    rank = {s: i for i, s in enumerate(trusted)}
    return sorted(offers, key=lambda o: (o["price"], rank.get(o.get("domain", ""), 99)))


def main():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    trusted = d["trusted_shops"]
    changed = False
    checked = failed = 0
    for key, p in d["products"].items():
        pool = p.get("all_offers") or p["offers"]
        old_best = p["offers"][0]["price"] if p["offers"] else None
        live = []
        for o in pool:
            checked += 1
            try:
                page = fetch(o["url"])
                price, stock = read_offer(page)
            except Exception as ex:
                failed += 1
                print(f"  ! {key} {o['shop']}: {ex.__class__.__name__}", file=sys.stderr)
                price, stock = None, None
            o = dict(o)
            if price and abs(price - o["price"]) / o["price"] < 0.6:
                if price != o["price"]:
                    print(f"  {key} {o['shop']}: {o['price']} -> {price}")
                    o["price"] = price
            if stock is not None:
                o["in_stock"] = stock
            live.append(o)
            time.sleep(0.4)
        p["all_offers"] = live
        shown = sort_offers([o for o in live if o.get("in_stock", True)], trusted)
        if shown:
            if shown != p["offers"]:
                changed = True
            p["offers"] = shown
            p["stores_in_stock"] = max(p.get("stores_in_stock", 0) - (len(pool) - len(shown)), len(shown))
            new_best = shown[0]["price"]
            if old_best and new_best < old_best:
                p["prev_price"] = old_best
            elif old_best and new_best > old_best:
                p.pop("prev_price", None)
        else:
            print(f"  ! {key}: no shop in stock among stored links, keeping old list", file=sys.stderr)
    t = date.today()
    d["checked"] = t.isoformat()
    d["checked_label"] = f"{t.day} {MONTHS[t.month - 1]} {t.year}"
    DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"checked {checked} links, {failed} could not be read, list changed: {changed}")


if __name__ == "__main__":
    main()
