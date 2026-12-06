"""Copies every product photo into assets/img/<key>.jpg so the site no longer
depends on shop servers. Run by the "Fetch images" workflow (manual)."""
import json, ssl, sys, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
out = ROOT / "assets" / "img"; out.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
ok = bad = 0
for k, p in d["products"].items():
    src = p.get("img_src") or p.get("img")
    if not src or any((out / f"{k}.{x}").exists() for x in ("jpg", "png", "webp")):
        continue
    try:
        req = urllib.request.Request(src, headers={"User-Agent": UA, "Accept": "image/webp,image/png;q=0.9,image/jpeg;q=0.8"})
        data = urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context()).read()
        if len(data) < 2000 or not (data[:3] == b"\xff\xd8\xff" or data[:4] == b"\x89PNG" or data[8:12] == b"WEBP"):
            raise ValueError("not an image")
        ext = "png" if data[:4] == b"\x89PNG" else ("webp" if data[8:12] == b"WEBP" else "jpg")
        (out / f"{k}.{ext}").write_bytes(data); ok += 1; print("saved", k, len(data))
    except Exception as ex:
        bad += 1; print("FAILED", k, src, ex.__class__.__name__, file=sys.stderr)
print(f"{ok} saved, {bad} failed")
