"""Draws assets/og.jpg (the link-preview image) from data/mice.json."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
d = json.loads((ROOT / "data" / "mice.json").read_text(encoding="utf-8"))
CANDIDATES = {
    "bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/opentype/inter/Inter-Bold.otf"],
    "reg": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/opentype/inter/Inter-Regular.otf"],
}


def font(kind, size):
    for p in CANDIDATES[kind]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


im = Image.new("RGB", (1200, 630), "#0d1117")
g = ImageDraw.Draw(im)
g.rounded_rectangle((70, 70, 430, 130), 12, fill="#7ee787")
g.text((92, 83), "SETUP MOTAFAR", font=font("bold", 32), fill="#0d1117")
g.text((70, 185), "La meilleure souris gamer", font=font("bold", 62), fill="#f0f3f6")
g.text((70, 268), "pour chaque budget au Maroc", font=font("bold", 62), fill="#f0f3f6")
x = 70
for t in d["tiers"]:
    g.rounded_rectangle((x, 410, x + 190, 500), 14, outline="#2b3440", width=3, fill="#161b22")
    g.text((x + 22, 434), f"{t['from']} DH", font=font("bold", 36), fill="#7ee787")
    x += 210
g.text((70, 545), f"Prix vérifiés le {d['checked_label']} · @{d['instagram']}", font=font("reg", 28), fill="#a9b4c0")
im.save(ROOT / "assets" / "og.jpg", quality=85)
print("wrote assets/og.jpg")
