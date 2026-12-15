"""Draws the two pictures the deck's next-cafe uses: app/opengraph-image.png (1200x630, the link-preview picture) and
app/icon.png (512x512, the tab icon). They are drawings, not photos. Usage: python3 tools/make_images.py OUT_DIR"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
BOLD = "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"
REG = "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"
BROWN, CREAM, AMBER = (120, 53, 15), (254, 243, 199), (217, 119, 6)


def cup(d, x, y, s, body, foam):
    """A coffee cup seen from the side: a rounded body, a handle ring and a saucer, s = cup width."""
    d.rounded_rectangle([x, y, x + s, y + s * 0.82], radius=s * 0.16, fill=body)
    d.ellipse([x + s * 0.78, y + s * 0.16, x + s * 1.18, y + s * 0.56], outline=body, width=max(4, int(s * 0.09)))
    d.rounded_rectangle([x - s * 0.16, y + s * 0.86, x + s * 1.16, y + s * 0.98], radius=s * 0.06, fill=body)
    d.rectangle([x + s * 0.1, y + s * 0.08, x + s * 0.9, y + s * 0.2], fill=foam)


og = Image.new("RGB", (1200, 630), CREAM)
d = ImageDraw.Draw(og)
d.rectangle([0, 0, 1200, 24], fill=BROWN)
cup(d, 820, 200, 230, BROWN, CREAM)
d.text((96, 190), "우리 카페", font=ImageFont.truetype(BOLD, 132), fill=BROWN)
d.text((100, 370), "매일 9시부터 21시까지 열어요", font=ImageFont.truetype(REG, 46), fill=AMBER)
og.save(os.path.join(OUT, "opengraph-image.png"))

ic = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
d = ImageDraw.Draw(ic)
d.rounded_rectangle([0, 0, 511, 511], radius=112, fill=AMBER)
cup(d, 140, 140, 230, (255, 255, 255), AMBER)
ic.save(os.path.join(OUT, "icon.png"))
print("saved", OUT)
