"""Makes every product photo light for phones: <key>.webp at most 640 px (product pages)
and <key>-s.webp at most 320 px (cards). Run by the "Fetch images" workflow after new photos."""
from pathlib import Path
from PIL import Image

IMG = Path(__file__).resolve().parent.parent / "assets" / "img"
done = 0
for f in sorted(IMG.iterdir()):
    if f.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or f.stem.endswith("-s"):
        continue
    small = IMG / f"{f.stem}-s.webp"
    big = IMG / f"{f.stem}.webp"
    if f == big and small.exists() and max(Image.open(f).size) <= 640:
        continue                                 # already done: never compress a photo twice
    im = Image.open(f)
    im = im.convert("RGBA") if im.mode in ("P", "LA", "RGBA") else im.convert("RGB")
    for path, size in ((big, 640), (small, 320)):
        c = im.copy()
        c.thumbnail((size, size), Image.LANCZOS)
        c.save(path, "WEBP", quality=80, method=6)
    if f != big:
        f.unlink()
    done += 1
print(f"{done} photos resized")


# app icons (add to home screen), drawn from the site's own display font
def make_icons():
    import io
    from fontTools.ttLib import TTFont
    from PIL import ImageDraw, ImageFont
    root = IMG.parent
    tt = TTFont(root / "fonts" / "InterDisplay-Black.woff")
    tt.flavor = None
    buf = io.BytesIO()
    tt.save(buf)

    def font(s):
        buf.seek(0)
        return ImageFont.truetype(io.BytesIO(buf.getvalue()), s)

    def fit(dr, t, w):
        s = 10
        while dr.textlength(t, font=font(s + 2)) < w:
            s += 2
        return font(s)

    for size, name, safe in ((512, "icon-512.png", .80), (192, "icon-192.png", .80),
                             (180, "apple-touch-icon.png", .78), (512, "icon-maskable-512.png", .62)):
        out = root / name
        if out.exists():
            continue
        im = Image.new("RGB", (size, size), "#FFD400")
        dr = ImageDraw.Draw(im)
        f1, f2 = fit(dr, "SETUP", size * safe), fit(dr, "MOTAFAR", size * safe)
        b1, b2 = dr.textbbox((0, 0), "SETUP", font=f1), dr.textbbox((0, 0), "MOTAFAR", font=f2)
        gap = size * 0.035
        y = (size - ((b1[3] - b1[1]) + (b2[3] - b2[1]) + gap)) / 2
        dr.text(((size - (b1[2] - b1[0])) / 2 - b1[0], y - b1[1]), "SETUP", font=f1, fill="#151515")
        y2 = y + (b1[3] - b1[1]) + gap
        dr.text(((size - (b2[2] - b2[0])) / 2 - b2[0], y2 - b2[1]), "MOTAFAR", font=f2, fill="#151515")
        im.save(out)
        print("made", name)


make_icons()
