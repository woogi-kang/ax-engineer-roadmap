"""Draws the four menu pictures the deck (102) uses, the size a phone camera saves (4032 x 3024, JPEG quality 92).
They are drawings, not photos: a cup on a table with a little grain so the files weigh what a phone photo weighs.
Usage: python3 tools/make_images.py OUT_DIR  (writes americano.jpg, latte.jpg, mocha.jpg, greentea.jpg)"""
import os, sys, random
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H = 4032, 3024
DRINKS = {   # file: (table color, wall color, drink color, foam color)
    "americano": ((150, 104, 70), (236, 224, 204), (58, 34, 20), None),
    "latte": ((168, 122, 86), (240, 230, 214), (196, 150, 104), (246, 236, 220)),
    "mocha": ((122, 84, 58), (230, 214, 196), (92, 52, 30), (226, 200, 170)),
    "greentea": ((160, 128, 92), (232, 236, 220), (120, 160, 80), (206, 224, 170)),
    "new": ((150, 118, 90), (238, 232, 222), (226, 196, 150), (250, 242, 228)),
}
random.seed(102)
for name, (table, wall, drink, foam) in DRINKS.items():
    im = Image.new("RGB", (W, H), wall)
    d = ImageDraw.Draw(im)
    for y in range(H // 2, H):   # table, darker toward the front
        k = (y - H // 2) / (H // 2)
        d.line([(0, y), (W, y)], fill=tuple(int(c * (1 - 0.25 * k)) for c in table))
    for y in range(0, H // 2):   # wall, light from the top left
        k = y / (H // 2)
        d.line([(0, y), (W, y)], fill=tuple(min(255, int(c * (1.04 - 0.08 * k))) for c in wall))
    cx, cy = W // 2, int(H * 0.56)
    d.ellipse([cx - 1300, cy + 380, cx + 1300, cy + 820], fill=(250, 250, 248))           # saucer
    d.ellipse([cx - 1200, cy + 420, cx + 1200, cy + 760], fill=(236, 236, 232))
    d.rounded_rectangle([cx - 820, cy - 520, cx + 820, cy + 560], 260, fill=(252, 252, 250))  # cup
    d.ellipse([cx + 640, cy - 280, cx + 1160, cy + 260], outline=(252, 252, 250), width=120)  # handle
    d.ellipse([cx - 820, cy - 720, cx + 820, cy - 320], fill=(246, 246, 244))             # rim
    d.ellipse([cx - 740, cy - 680, cx + 740, cy - 360], fill=drink)                       # drink
    if foam:
        d.ellipse([cx - 520, cy - 620, cx + 520, cy - 420], fill=foam)
        d.ellipse([cx - 260, cy - 580, cx + 260, cy - 460], fill=drink)
    im = im.filter(ImageFilter.GaussianBlur(6))
    grain = Image.effect_noise((W, H), 28).convert("RGB")   # sensor grain, so the JPEG weighs like a photo
    im = Image.blend(im, grain, 0.10)
    im.save(os.path.join(OUT, name + ".jpg"), quality=92)
    print(name, os.path.getsize(os.path.join(OUT, name + ".jpg")))
