"""Copies every product photo into assets/img/<key>.<ext> so the site does not depend on shop
servers. A product with no photo link gets the main photo (og:image / JSON-LD image) of one of
its shop pages. Run by the "Fetch images" workflow (manual)."""
import html, json, re, ssl, sys, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
out = ROOT / "assets" / "img"; out.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
BLOCKED = {"ultrapc.ma", "nextlevelpc.ma", "maxpc.ma", "electrostore.ma"}
# shops whose product photos are clean (white background, product only) come first
GOOD = ["setupgame.ma", "techspace.ma", "asus-store.ma", "agagaming.ma", "africagaming.ma", "pcstore.ma", "bestmark.ma", "progear.ma"]


def get(url, accept):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    return urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context()).read()


def page_image(url):
    page = get(url, "text/html").decode("utf-8", "replace")
    for pat in (r'<meta[^>]+property=["\']og:image(?::secure_url)?["\'][^>]+content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image',
                r'"image"\s*:\s*"([^"]+\.(?:jpe?g|png|webp)[^"]*)"',
                r'"image"\s*:\s*\[\s*"([^"]+)"'):
        m = re.search(pat, page, re.I)
        if m:
            src = html.unescape(m.group(1)).replace("\\/", "/")
            if src.startswith("//"):
                src = "https:" + src
            if src.startswith("http") and "logo" not in src.lower():
                return src
    return None


def save(k, src):
    data = get(src, "image/webp,image/png;q=0.9,image/jpeg;q=0.8")
    if len(data) < 2000 or not (data[:3] == b"\xff\xd8\xff" or data[:4] == b"\x89PNG" or data[8:12] == b"WEBP"):
        raise ValueError("not an image")
    ext = "png" if data[:4] == b"\x89PNG" else ("webp" if data[8:12] == b"WEBP" else "jpg")
    (out / f"{k}.{ext}").write_bytes(data)
    return len(data)


ok = bad = 0
for k, p in d["products"].items():
    if any((out / f"{k}.{x}").exists() for x in ("jpg", "png", "webp")):
        continue
    tries = [p.get("img_src"), p.get("img")]
    offers = sorted((o for o in p.get("offers", []) if o.get("domain") not in BLOCKED and not o.get("oos")),
                    key=lambda o: GOOD.index(o["domain"]) if o.get("domain") in GOOD else 99)
    tries += [("page", o["url"]) for o in offers[:6]]
    for t in tries:
        if not t:
            continue
        try:
            src = page_image(t[1]) if isinstance(t, tuple) else t
            if not src:
                continue
            n = save(k, src); ok += 1; print("saved", k, n, src)
            break
        except Exception as ex:
            print("  miss", k, t if isinstance(t, str) else t[1], ex.__class__.__name__, file=sys.stderr)
    else:
        bad += 1; print("FAILED", k, file=sys.stderr)
print(f"{ok} saved, {bad} failed")
