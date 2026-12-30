"""연습용 사진을 만들어요. 휴대폰으로 찍은 것처럼 크고, 옆으로 누웠고, 찍은 곳이 적혀 있어요. 코드는 읽지 않아도 돼요.

쓰기: uv run make_photos.py        samples 폴더에 pen.jpg와 이상한 파일 세 개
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
DRINKS = ["#C8A27A", "#6B4226", "#8FB573", "#E7C9A9", "#B5651D", "#F2D7D5", "#A3C9D9", "#7D5BA6"]
TABLES = ["#E9DFD0", "#CFE0E8", "#F3E3E3", "#DDE8D5", "#EADCF0"]


def draw(number):
    dice = random.Random(number)
    photo = Image.new("RGB", (WIDE, HIGH), TABLES[number % len(TABLES)])
    pen = ImageDraw.Draw(photo)
    for y in range(0, HIGH, 500):
        pen.line((0, y, WIDE, y + 60), fill="#D3C6B2", width=14)
    pen.ellipse((300, 1000, 2700, 3400), fill="#FFFFFF", outline="#C9C2B8", width=24)
    pen.arc((2250, 1650, 2950, 2650), 270, 90, fill="#F4F1EC", width=130)
    pen.ellipse((620, 1320, 2380, 3080), fill="#F4F1EC", outline="#D8D2C8", width=30)
    pen.ellipse((760, 1460, 2240, 2940), fill=DRINKS[number % len(DRINKS)])
    pen.ellipse((1100, 1850, 1520, 2270), fill="#FFF7EA")
    pen.ellipse((1480, 1850, 1900, 2270), fill="#FFF7EA")
    pen.polygon([(1130, 2160), (1870, 2160), (1500, 2680)], fill="#FFF7EA")
    pen.rounded_rectangle((900, 250, 2100, 620), 60, fill="#3B2F2F")
    pen.text((1500, 435), f"PRODUCT {number:02d}", fill="#FFFFFF", font_size=220, anchor="mm")
    grain = Image.frombytes("L", (WIDE // 2, HIGH // 2), dice.randbytes(WIDE * HIGH // 4))
    grain = grain.filter(ImageFilter.GaussianBlur(0.6)).resize((WIDE, HIGH))
    return Image.blend(photo, Image.merge("RGB", (grain, grain, grain)), 0.2)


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
