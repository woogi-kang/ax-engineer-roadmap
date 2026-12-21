"""Draws the extra menu pictures for 카페 하루 (same cup drawing as 56's latte.png, other drinks) so no photo is used.
Usage: python3 tools/make_images.py   (writes examples/cafe-site/images/americano.png, greentea.png, choco.png)"""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 4


def cup(path, drink, top):
    w, h = 400 * S, 300 * S
    im = Image.new("RGB", (w, h), "#F4ECE1")
    d = ImageDraw.Draw(im)
    d.ellipse([50 * S, 208 * S, 350 * S, 266 * S], fill="#E2D3BF")
    d.rounded_rectangle([100 * S, 92 * S, 300 * S, 242 * S], radius=50 * S, fill="#FFFFFF")
    d.ellipse([284 * S, 125 * S, 350 * S, 200 * S], outline="#FFFFFF", width=15 * S)
    d.ellipse([108 * S, 75 * S, 292 * S, 117 * S], fill=drink)
    if top:
        d.ellipse([166 * S, 84 * S, 234 * S, 108 * S], fill=top)
    im.resize((400, 300), Image.LANCZOS).save(path)


IMG = os.path.join(HERE, "examples/cafe-site/images")
cup(os.path.join(IMG, "americano.png"), "#4A2E1C", None)
cup(os.path.join(IMG, "greentea.png"), "#7FA65A", "#EEF3E2")
cup(os.path.join(IMG, "choco.png"), "#6B4226", "#F3E3CF")
print("images done")
