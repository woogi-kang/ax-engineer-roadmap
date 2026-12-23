"""시험용 그림을 그려요(Pillow 필요). 실행: python3 draw.py 폴더"""
import sys
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]
F = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
f = lambda n: ImageFont.truetype(F, n)

def receipt(name, title, rows, total, stamp=None):
    im = Image.new("RGB", (480, 640), "#d8d2c8"); d = ImageDraw.Draw(im)
    d.rectangle((50, 30, 430, 610), fill="white")
    d.text((240, 80), title, font=f(34), fill="black", anchor="mm")
    y = 150
    for a, b in rows:
        d.text((80, y), a, font=f(24), fill="black"); d.text((400, y), b, font=f(24), fill="black", anchor="ra"); y += 48
    d.line((80, y, 400, y), fill="black", width=2)
    d.text((80, y + 20), "합계", font=f(30), fill="black"); d.text((400, y + 20), total, font=f(30), fill="black", anchor="ra")
    if stamp: d.text((240, 540), stamp, font=f(40), fill="red", anchor="mm")
    im.save(f"{out}/{name}.png")

receipt("receipt_cafe", "우리 카페", [("아메리카노 2", "9,000"), ("라떼 1", "5,000")], "14,000원")
receipt("receipt_refund", "우리 카페", [("원두 200g 1", "15,000")], "15,000원", "환불 완료")

def box(name, torn):
    im = Image.new("RGB", (560, 480), "#e9ecef"); d = ImageDraw.Draw(im)
    d.polygon([(100, 170), (330, 200), (330, 420), (100, 380)], fill="#c79a63", outline="#6d4c22")
    d.polygon([(330, 200), (470, 160), (470, 360), (330, 420)], fill="#a97d49", outline="#6d4c22")
    d.polygon([(100, 170), (240, 130), (470, 160), (330, 200)], fill="#dcb27c", outline="#6d4c22")
    d.polygon([(200, 183), (232, 187), (370, 147), (338, 143)], fill="#efe3c4")
    if torn:
        d.polygon([(130, 250), (165, 232), (190, 262), (232, 240), (250, 290), (290, 300), (252, 330), (236, 372), (200, 338), (160, 358), (168, 310)], fill="#1d1208")
        d.polygon([(232, 240), (275, 222), (250, 290)], fill="#e3bd8a", outline="#6d4c22")
        d.polygon([(200, 338), (180, 398), (236, 372)], fill="#e3bd8a", outline="#6d4c22")
    im.save(f"{out}/{name}.png")

box("box_ok", False); box("box_torn", True)
