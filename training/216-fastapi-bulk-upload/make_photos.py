"""연습용 상품 사진을 만들어요. 휴대폰으로 찍은 사진처럼 크고, 옆으로 누워 있고, 찍은 위치가 적혀 있어요. 코드는 읽지 않아도 돼요.

실행: uv run make_photos.py        samples 폴더에 pen.jpg와 잘못된 파일 세 개
      uv run make_photos.py 20     samples 폴더에 product01.jpg부터 스무 장
"""

import io
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

BOX = Path("samples")
BOX.mkdir(exist_ok=True)
WIDE, HIGH = 3000, 4000
INKS = ["#2F5DA8", "#C0392B", "#2E7D5B", "#1F2933", "#7D5BA6", "#D9822B", "#2C8C99", "#B5476B"]
DESKS = ["#E9DFD0", "#CFE0E8", "#F3E3E3", "#DDE8D5", "#EADCF0"]


def draw(number):
    dice = random.Random(number)
    ink = INKS[number % len(INKS)]
    photo = Image.new("RGB", (WIDE, HIGH), DESKS[number % len(DESKS)])
    pen = ImageDraw.Draw(photo)
    pen.rounded_rectangle((300, 800, 2700, 3800), 60, fill="#FFFFFF", outline="#C9C2B8", width=24)
    for y in range(920, 3700, 360):
        pen.line((420, y, 2580, y), fill="#8FAAC4", width=5)
    for x in range(420, 2600, 360):
        pen.line((x, 920, x, 3440), fill="#8FAAC4", width=5)
    pen.rounded_rectangle((1440, 900, 1560, 1160), 40, fill="#4A5568")
    pen.rounded_rectangle((1290, 1080, 1710, 2900), 90, fill=ink)
    pen.rounded_rectangle((1370, 1180, 1430, 2800), 30, fill="#F4F1EC")
    pen.rounded_rectangle((1640, 1200, 1800, 2050), 60, fill="#D5D9DE", outline="#9AA3AD", width=16)
    pen.rectangle((1290, 2560, 1710, 2900), fill="#3B4252")
    pen.polygon([(1290, 2900), (1710, 2900), (1550, 3300), (1450, 3300)], fill="#D5D9DE")
    pen.polygon([(1450, 3300), (1550, 3300), (1500, 3420)], fill="#4A5568")
    pen.line([(600, 3520), (900, 3400), (1200, 3520), (1500, 3420)], fill=ink, width=36, joint="curve")
    pen.rounded_rectangle((780, 250, 2220, 620), 60, fill="#3B2F2F")
    pen.text((1500, 435), f"PRODUCT {number:02d}", fill="#FFFFFF", font_size=210, anchor="mm")
    grain = Image.frombytes("L", (WIDE // 2, HIGH // 2), dice.randbytes(WIDE * HIGH // 4))
    grain = grain.filter(ImageFilter.GaussianBlur(0.6)).resize((WIDE, HIGH))
    return Image.blend(photo, Image.merge("RGB", (grain, grain, grain)), 0.198)


def save_like_phone(photo, path):
    tags = Image.Exif()
    tags[0x010F] = "Phone"
    tags[0x0112] = 6
    place = tags.get_ifd(0x8825)
    place[1], place[2] = "N", (37.0, 34.0, 0.0)
    place[3], place[4] = "E", (126.0, 58.0, 0.0)
    photo.transpose(Image.Transpose.ROTATE_90).save(path, quality=88, exif=tags)


if len(sys.argv) > 1:
    for number in range(1, int(sys.argv[1]) + 1):
        save_like_phone(draw(number), BOX / f"product{number:02d}.jpg")
else:
    save_like_phone(draw(1), BOX / "pen.jpg")
    whole = (BOX / "pen.jpg").read_bytes()
    (BOX / "cut.jpg").write_bytes(whole[: len(whole) // 2])
    (BOX / "note.png").write_text("사진이 아니라 글자예요\n", encoding="utf-8")
    Image.new("1", (12000, 12000)).save(BOX / "wide.png")
for path in sorted(BOX.iterdir()):
    print(f"{path}  {path.stat().st_size:,}바이트")
