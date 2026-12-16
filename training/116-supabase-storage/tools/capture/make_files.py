# 실습에 올릴 파일을 Pillow로 그려요(사진은 실제 사진이 아니에요).
import random, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out = sys.argv[1]
def cup(w, h, bg_top, bg_bot, liquid, foam, noise=0):
    im = Image.new("RGB", (w, h), bg_top)
    d = ImageDraw.Draw(im)
    d.rectangle([0, int(h*0.55), w, h], fill=bg_bot)
    s = w / 400
    def R(x0,y0,x1,y1): return [int(x0*s), int(y0*s), int(x1*s), int(y1*s)]
    d.ellipse(R(70,205,330,245), fill=(222,222,218))
    d.rounded_rectangle(R(118,110,282,225), radius=int(22*s), fill=(242,242,240))
    d.ellipse(R(270,140,316,192), outline=(242,242,240), width=int(10*s))
    d.ellipse(R(118,98,282,132), fill=liquid)
    d.ellipse(R(150,104,250,126), fill=foam)
    d.ellipse(R(182,110,218,120), fill=liquid)
    if noise:
        px = im.load(); rnd = random.Random(1)
        for y in range(h):
            for x in range(w):
                r,g,b = px[x,y]; n = rnd.randint(-noise, noise)
                px[x,y] = (max(0,min(255,r+n)), max(0,min(255,g+n)), max(0,min(255,b+n)))
    return im
small = cup(1200, 900, (250,240,210), (176,128,84), (236,214,160), (252,246,226))
small.save(os.path.join(out, "vanilla.jpg"), quality=85)
small.save(os.path.join(out, "라떼 사진.jpg"), quality=85)
big = cup(4032, 3024, (250,240,210), (176,128,84), (236,214,160), (252,246,226), noise=6)
big.save(os.path.join(out, "phone-photo.jpg"), quality=88)
# 영수증
f = "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"
if not os.path.exists(f):
    import glob; c = glob.glob("/usr/share/fonts/**/*CJK*", recursive=True) + glob.glob("/usr/share/fonts/**/*Nanum*", recursive=True); f = c[0] if c else None
rc = Image.new("RGB", (600, 800), (255,255,255)); d = ImageDraw.Draw(rc)
F = lambda n: ImageFont.truetype(f, n) if f else ImageFont.load_default()
d.text((40,40), "우리 카페 영수증", font=F(40), fill=(40,40,40))
rows = [("아메리카노 2잔", "9,000원"), ("모카 1잔", "5,500원")]
for k,(a,b) in enumerate(rows):
    d.text((40,160+k*60), a, font=F(30), fill=(40,40,40)); d.text((400,160+k*60), b, font=F(30), fill=(40,40,40))
d.line([40,320,560,320], fill=(120,120,120), width=2)
d.text((40,340), "합계", font=F(34), fill=(40,40,40)); d.text((400,340), "14,500원", font=F(34), fill=(40,40,40))
rc.save(os.path.join(out, "receipt.png"))
print(f)
