"""Generates every slide of the deck "백엔드를 쪼갤까 말까" (FastAPI 24강) and slides/deck.json.

Story: twenty photos take the product board down with them. Part 1: one server falls whole, and there are three ways to divide it. Part 2: what MSA is.
Part 3: the photo part becomes a server with a database of its own. Part 4: what got worse, measured. Part 5: what got better, measured.
Part 6: when to split, and why this shop does not.

Terminal lines, times and counts are real: tools/demo.py ran both shapes and saved tools/out/res.json.
Usage: python3 tools/gen.py slides
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from apideck import *

use(__file__)
d = Deck(sys.argv[1], "백엔드를 쪼갤까 말까", subject="FastAPI", n=24, created="2026-12-30T12:00:00Z")
_C = C


def C(*a, **k):
    k.setdefault("path", "shop-msa")
    return _C(*a, **k)


P1, P2, P3 = "1. 사진 때문에 꺼진 상품 목록", "2. MSA가 뭔가요", "3. 사진 서버를 떼어 봐요"
P4, P5, P6 = "4. 나빠진 것 재기", "5. 좋아진 것 재기", "6. 쪼갤까 말까"
REAL = " 로컬에서 실행한 결과예요. 숫자는 컴퓨터마다 달라요."
MS = {k: sorted(v)[1] for k, v in FACTS["board_ms"].items()}
PHOTO = CODE["photo-api/main.py"]


def fails(scene, i=0, what="상품 목록"):
    a, z = re.search(what + r"\s+(\d+)[번장] 가운데 (\d+)[번장] 실패", out(scene, i)).groups()
    return int(a), int(z)


def app(x, y, w, h, name, color, sub=None, order=None, off=False):
    """A running server: a box with its name."""
    c_ = "#B9BEC8" if off else color
    return (f'<div{rise(order) if order else ""} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:4px {"dashed" if off else "solid"} {c_};border-radius:18px;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">'
            + p(f"font-size:36px;font-weight:900;color:{c_}", e(name)) + (p(f"font-size:26px;color:{SUB}", e(sub)) if sub else "") + "</div>")


# ---------------------------------------------------------------- cover
art = [f'<div{rise(2)} style="position:absolute;left:1060px;top:300px;width:640px;height:190px;box-sizing:border-box;border-radius:18px;background:#2A3342;border:2px solid #475164;display:flex;align-items:center;justify-content:center">' + p("font-size:40px;font-weight:700;color:#F6F5F1", "상품 · 주문 · 채팅 · 사진") + "</div>",
       arrow(1380, 510, 1380, 590, "#7FD3D9", 3, 6, 20)]
for k, t in enumerate(("상품 · 주문 · 채팅", "사진")):
    art.append(f'<div{rise(3)} style="position:absolute;left:{1060 + k * 430}px;top:610px;width:{400 if k == 0 else 210}px;height:170px;box-sizing:border-box;border-radius:18px;background:#2A3342;border:3px solid {"#7FD3D9" if k else "#475164"};display:flex;align-items:center;justify-content:center">' + p("font-size:36px;font-weight:700;color:#F6F5F1", t) + "</div>")
d.cover(["백엔드를", "쪼갤까 말까"], ["사진 기능을 다른 서버로 떼어 보고", "좋아진 것과 나빠진 것을 재요"], art,
        "MSA라는 말을 들어 봤을 거예요. 큰 회사들이 백엔드를 작은 서버 여러 개로 나누는 방식이에요. 좋다는 글도 많고, 후회한다는 글도 많아요. 오늘은 우리 문구 API에서 사진 기능을 진짜로 떼어 보고, 무엇이 좋아지고 무엇이 나빠지는지 하나씩 재요. 미리 말하면 우리 문구는 쪼개지 않는 편이 나아요. 왜 그런지 숫자로 말할 수 있게 되는 것이 오늘의 목표예요.")

# ================================================================ part 1
o = d.page("crash", P1, "사진 스무 장에 상품 목록까지 꺼졌어요")
n_, bad_ = fails("crash")
t1 = T(96, 196, 1728, [*cmd_row("crash", 0)] + [("err", l) for l in out("crash").split("\n")] + [*cmd_row("crash", 1)] + [("out", l) for l in out("crash", 1).split("\n")] + [*cmd_row("crash", 2), ("err", out("crash", 2))], 26, "21강 코드를 메모리 700MB로 켜고", lh=1.72)
o.append(t1.html())
o += [t1.box(1, 1, f"{bad_}번 실패", RED), t1.box(2, 5, "Exited (137)", OR)]
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "관리자가 사진을 올렸을 뿐인데 " + b("상품을 보던 고객", RED) + "도 화면이 안 떠요.", RED, 1, 36))
o.append(note_box(990, yy, 834, "137은 메모리를 넘겨서 " + b("강제로 꺼졌다", OR) + "는 뜻이에요.", OR, 2, 36))
o.append(caption(yy + 190, "사진 기능의 잘못인데 왜 상품 목록까지 꺼졌을까요?", 3, size=42))
d.save("crash", o, f"21강 끝의 코드를 메모리가 700MB인 컨테이너로 켰어요. knock.py는 0.1초마다 상품 목록을 열어 보면서 사진 스무 장을 한꺼번에 보내요. 켜자마자 서버가 꺼져서 상품 목록 {n_}번 가운데 {bad_}번이 실패했어요. 값싼 서버는 메모리가 1GB도 안 되는 것이 많아서 실제로 자주 보는 일이에요. 휴대폰 사진 한 장은 몇 메가바이트지만, 펼치면 수십 메가바이트가 돼요. 열 장을 한꺼번에 펼치면 넘쳐요." + REAL, part=("p1", "사진 때문에 꺼진 상품 목록"))

o = d.page("one", P1, "한 덩어리로 켜면 함께 꺼져요")
o.append(f'<div style="position:absolute;left:96px;top:220px;width:1000px;height:430px;box-sizing:border-box;border:5px solid {CLI};border-radius:22px;background:#FFFFFF"></div>')
o.append(say(130, 240, "fastapi run 하나 = 메모리 한 칸", CLI, 32, weight=900))
for k, (t, c_) in enumerate((("상품", CLI), ("주문", CLI), ("로그인", CLI), ("채팅", CLI), ("리포트", CLI), ("사진", RED))):
    o.append(block(136 + (k % 3) * 312, 316 + (k // 3) * 158, 296, 136, t, c_, None if k < 5 else 1, 36))
o.append(cyl(1290, 250, 330, 200, "shop_demo", DB, "데이터베이스 하나", fs=32))
o.append(arrow(1106, 350, 1280, 350, SUB, None, 6, 20))
o.append(note_box(1160, 500, 664, b("사진", RED) + "이 메모리를 다 쓰면 같은 칸을 쓰는 다섯도 함께 꺼져요.", RED, 1, 34))
o.append(note_box(96, 720, 1728, "이렇게 한 프로그램으로 켜는 백엔드를 " + b("모놀리스", CLI) + "라고 불러요. 뜻은 “한 덩어리”예요. 나쁜 말이 아니에요. 지금까지 우리가 만든 것도, 세상의 많은 서비스도 이 모양이에요.", CLI, 2, 36))
o.append(caption(920, "함께 꺼지는 대신, 켤 것도 고칠 것도 한 곳이에요", 3, size=42))
d.save("one", o, "11강에서 파일은 여러 개로 나눴지만, 켜면 프로그램 하나예요. 프로그램 하나는 메모리 한 칸을 써요. 그래서 한 기능이 메모리를 다 쓰면 나머지도 함께 꺼져요. 이런 모양을 모놀리스라고 해요. 돌 하나를 통째로 깎은 기념비에서 온 말이에요. 옛날 방식이라는 뜻으로 쓰는 글도 있지만, 켜는 명령도 하나, 데이터베이스도 하나, 기록도 한 곳이라 편해요. 오늘 끝까지 가면 이 편함이 얼마나 큰지 보여요.")

o = d.page("solved", P1, "그런데 22강에서 이미 고쳤어요")
n2, bad2 = fails("solved")
t1 = T(96, 196, 1728, [*cmd_row("solved", 0)] + [("ok", l) for l in out("solved").split("\n")] + [*cmd_row("solved", 1)] + [("out", l) for l in out("solved", 1).split("\n")], 27, "22강 코드를 똑같이 700MB로 켜고", lh=1.75)
o.append(t1.html())
o += [t1.box(1, 1, f"{bad2}번 실패", SRV), t1.box(1, 2, "0장 실패", SRV)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "올리는 요청은 " + b("원본만 담고", SRV) + " 바로 답해요. 무거운 줄이기는 작업자가 한 장씩 해요.", SRV, 2, 36))
o.append(note_box(990, yy, 834, "서버를 쪼갠 게 아니에요. 같은 코드에서 " + b("작업자를 따로", PUR) + " 켰을 뿐이에요.", PUR, 3, 36))
o.append(caption(yy + 230, "꺼지는 문제만 보면 쪼개지 않고도 풀렸어요. 그럼 왜 쪼갤까요?", 4, size=42))
d.save("solved", o, "22강 끝의 코드를 같은 메모리로 켜고 똑같이 두드렸어요. 상품 목록은 한 번도 안 끊겼고 사진도 모두 받았어요. 작업자도 700MB짜리 컨테이너에서 따로 돌았어요. 이 장이 오늘에서 가장 중요할지도 몰라요. 문제가 생겼을 때 서버를 쪼개는 것이 첫 번째 답은 아니에요. 더 싼 방법이 있으면 그것부터 해요." + REAL)

o = d.page("ways", P1, "나누는 방법은 세 가지예요")
o.append(table(96, 200, 1728, [("", 480), ("코드", 312), ("켜는 프로그램", 312), ("데이터베이스", 312), ("따로 내보내기", 312)],
               [["파일로 나누기 (11강)", "나눠요", "하나", "하나", "못 해요"], ["작업자로 나누기 (18, 22강)", "나눠요", "둘", "하나", "어려워요"], ["서버로 나누기 (오늘)", "나눠요", "둘", "둘", "돼요"]], 34, 130, attrs=STAGGER(1, 130),
               colors={(0, 0): CLI, (1, 0): PUR, (2, 0): SRV, (1, 2): PUR, (2, 2): SRV, (2, 3): SRV, (2, 4): SRV}))
o.append(note_box(96, 720, 830, "아래로 갈수록 " + b("더 많이 떨어져요", SRV) + ". 한쪽이 꺼져도 다른 쪽이 살아요.", SRV, 2, 36))
o.append(note_box(990, 720, 834, "대신 " + b("서로 부탁하는 길", RED) + "이 길어져요. 얼마나 비싼지 4파트에서 재요.", RED, 3, 36))
o.append(caption(910, "셋째 줄을 여러 번 한 것이 MSA예요", 4, size=42))
d.save("ways", o, "지금까지 백엔드를 두 번 나눴어요. 11강에서 main.py를 여러 파일로 나눴고, 18강과 22강에서 오래 걸리는 일을 작업자에게 넘겼어요. 작업자는 따로 켜지만 같은 코드와 같은 데이터베이스를 써요. 그래서 표를 바꾸면 서버와 작업자를 함께 새로 켜야 해요. 셋째 방법은 데이터베이스까지 나눠요. 그러면 사진 서버만 새 판으로 바꿔도 돼요.")

# ================================================================ part 2
o = d.page("def", P2, "일 하나씩 맡은 작은 서버로 나눠요")
o.append(app(96, 220, 560, 190, "shop-api", CLI, "상품, 주문, 로그인, 채팅", 1)); o.append(app(1264, 220, 560, 190, "photo-api", SRV, "사진", 1))
o.append(cyl(210, 490, 330, 170, "shop_demo", DB, fs=32, attrs=rise(1))); o.append(cyl(1380, 490, 330, 170, "photo_demo", DB, fs=32, attrs=rise(1)))
o.append(arrow(376, 416, 376, 484, SUB, 1, 6, 18)); o.append(arrow(1545, 416, 1545, 484, SUB, 1, 6, 18))
o.append(arrow(666, 290, 1254, 290, OR, 2, 7, 22)); o.append(say(666, 236, "“1번 상품 사진 주세요”", OR, 30, 588, 2, align="center"))
o.append(arrow(1254, 350, 666, 350, OR, 2, 7, 22)); o.append(say(666, 366, "API로만 부탁해요", OR, 30, 588, 2, align="center"))
o.append(note_box(96, 730, 1728, b("MSA", SRV) + "(마이크로서비스)는 백엔드를 일 하나씩 맡은 작은 서버로 나누는 방식이에요. 서버마다 " + b("자기 데이터베이스", DB) + "를 갖고 " + b("따로 내보내고", SRV) + ", 서로는 " + b("API로만", OR) + " 부탁해요.", SRV, 3, 38))
o.append(caption(930, "프런트엔드가 백엔드에 묻듯이, 백엔드끼리도 물어요", 4, size=40))
d.save("def", o, "MSA는 Microservices Architecture의 줄임말이에요. 우리말로는 작은 서비스로 나눈 구조라는 뜻이에요. 여기서 서비스는 혼자 켜고 끌 수 있는 서버 하나를 말해요. 오늘은 사진만 떼어서 두 개로 나눠요. 큰 회사는 이런 서버가 수십 개, 수백 개예요. 서로 묻는 방법은 새로 배울 것이 없어요. 15강에서 배송비 서버에 물어본 것과 똑같아요. 그 서버를 이번에는 우리가 만드는 거예요.", part=("p2", "MSA가 뭔가요"))

o = d.page("rules", P2, "지켜야 할 약속이 세 가지예요")
for k, (h_, t_, bad__, c_) in enumerate((("데이터베이스는 자기 것만", "photo-api는 shop_demo의 표를 읽지 않아요.", "남의 표를 읽으면 그쪽이 칸 이름을 바꾼 날 함께 고장 나요.", DB), ("서로는 API로만", "필요한 것은 주소로 물어보고 JSON으로 받아요.", "파이썬 함수를 바로 부를 수 없어요. 다른 프로그램이니까요.", OR), ("따로 내보내기", "photo-api만 새 판으로 바꿔도 shop-api는 그대로예요.", "꼭 함께 바꿔야 한다면 아직 나눈 것이 아니에요.", SRV))):
    y = 206 + k * 220
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:194px;box-sizing:border-box;border:3px solid {LINE};border-left:12px solid {c_};border-radius:14px;background:#FFFFFF"></div>')
    o.append(say(144, y + 66, h_, c_, 40, 560, k + 1, 900)); o.append(say(720, y + 34, t_, INK, 34, 1080, k + 1)); o.append(say(720, y + 104, bad__, SUB, 32, 1080, k + 1, 400))
o.append(caption(896, "첫째 약속을 깨면 불편한 것만 남고 좋은 것은 사라져요", 4, size=42))
d.save("rules", o, "세 약속은 한 묶음이에요. 서버는 두 개인데 데이터베이스를 함께 쓰면, 표 하나를 바꿀 때마다 두 서버를 함께 고치고 함께 내보내야 해요. 켜는 것만 두 배가 되고 따로 내보내는 좋은 점은 없어요. 이런 모양을 흩어진 한 덩어리라고 놀리기도 해요. 셋째 약속이 잘 지켜지는지 확인하는 방법은 쉬워요. 이번 달에 서버 하나만 내보낸 날이 있었는지 봐요. 늘 함께 내보냈다면 나눈 값을 못 하고 있는 거예요.")

o = d.page("mono", P2, "모노레포와는 묻는 것이 달라요")
o.append(say(560, 206, "백엔드 서버가 하나", INK, 34, 600, align="center")); o.append(say(1190, 206, "백엔드 서버가 여럿 (MSA)", SRV, 34, 634, align="center"))
for r_, (h_, cells) in enumerate((("레포 하나에\n모두 (모노레포)", (("화면과 백엔드를 한 레포에", "Next.js 폴더와 FastAPI 폴더", CLI), ("오늘 만드는 모양", "shop-msa 레포에 서버 두 개", SRV))), ("레포를 따로", (("23강까지의 모양", "shop-api 레포 하나, 서버 하나", CLI), ("팀마다 레포 하나씩", "회사가 커지면 많이 써요", SRV))))):
    y = 270 + r_ * 236
    o.append(p(f"position:absolute;left:96px;top:{y + 60}px;width:420px;font-size:34px;font-weight:700;line-height:1.4;color:{PUR if r_ == 0 else INK}", h_.replace("\n", "<br>")))
    for c, (a, z, col) in enumerate(cells):
        now = (r_, c) == (0, 1)
        o.append(f'<div{rise(1 + (c if r_ == 0 else 1 - c) + r_)} style="position:absolute;left:{560 + c * 630}px;top:{y}px;width:{600 if c == 0 else 634}px;height:210px;box-sizing:border-box;border:{5 if now else 3}px solid {col if now else LINE};border-radius:16px;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">'
                 + p(f"font-size:36px;font-weight:900;color:{col}", a) + p(f"font-size:28px;color:{SUB}", z) + "</div>")
o.append(note_box(96, 790, 830, b("모노레포", PUR) + "는 " + b("코드를 어디에 두나", PUR) + "예요. 레포가 하나냐 여럿이냐를 말해요.", PUR, 3, 36))
o.append(note_box(990, 790, 834, b("MSA", SRV) + "는 " + b("무엇을 따로 켜나", SRV) + "예요. 레포가 하나여도 MSA일 수 있어요.", SRV, 3, 36))
d.save("mono", o, "모노레포와 MSA는 이름이 비슷하게 쓰여서 헷갈려요. 서로 반대말도 아니에요. 모노레포는 여러 프로젝트의 코드를 레포 하나에 모아 두는 것이에요. MSA는 서버를 여럿으로 나눠 켜는 것이에요. 그래서 네 가지 짝이 다 있어요. 구글처럼 아주 큰 레포 하나에 서버 수천 개의 코드를 두는 회사도 있어요. 오늘은 레포 하나에 서버 두 개를 둬요. 처음 나눌 때는 이 모양이 편해요. 두 서버를 함께 고치는 PR을 하나로 볼 수 있거든요.")

o = d.page("tree", P2, "레포 하나에 앱 두 개를 넣어요")
TREE = [("~/shop-msa", INK), ("├── pyproject.toml      여기 아래 apps가 모두 한 식구예요", PUR), ("├── uv.lock             버전은 한 파일에 모여요", PUR), ("├── nginx.conf          고객이 두드리는 주소 하나", OR), ("└── apps", INK), ("    ├── shop-api        상품, 주문, 로그인 …", CLI), ("    │   ├── main.py", SUB), ("    │   └── .env        DSN은 shop_demo", SUB), ("    └── photo-api       사진", SRV), ("        ├── main.py", SUB), ("        └── .env        DSN은 photo_demo", SUB)]
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1090px;height:640px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {LINE};padding:34px 40px">' + "".join(p(f"font-family:{MONO};font-size:27px;line-height:1.93;color:{c_};white-space:pre;font-weight:{700 if c_ not in (SUB,) else 400}", e(t)) for t, c_ in TREE) + "</div>")
c1 = C(1230, 200, 594, CODE["s218/pyproject.toml"].rstrip(), "pyproject.toml", 28, lh=1.7, lang="toml")
o.append(c1.html()); o.append(c1.box(1, 1, "apps/*", PUR))
yy = c1.top + c1.h + 40
o.append(note_box(1230, yy, 594, "uv의 " + b("작업 공간", PUR) + "이에요. " + m("uv sync --all-packages", PUR) + " 한 번이면 두 앱의 패키지를 다 깔아요.", PUR, 1, 32))
o.append(note_box(1230, yy + 240, 594, "앱마다 " + m("pyproject.toml", SRV) + "과 " + m(".env", SRV) + "가 따로예요. 사진 서버에는 " + b("SECRET_KEY가 없어요", SRV) + ".", SRV, 2, 32))
o.append(caption(890, "파일은 한곳에, 켜는 것과 데이터베이스는 따로", 3, size=42))
d.save("tree", o, "지금 쓰는 shop-api는 그대로 두고 shop-msa 폴더에 복사본을 만들어 해 봐요. 나중에 돌아올 곳이 필요하니까요. 맨 위의 pyproject.toml은 네 줄도 안 돼요. apps 아래의 폴더가 모두 한 식구라고 uv에게 알려 주는 파일이에요. 이것을 workspace, 작업 공간이라고 불러요. 버전 목록인 uv.lock이 하나라서 두 앱이 다른 버전의 FastAPI를 쓰는 일이 없어요. 두 앱은 서로 import하지 않아요. 한 폴더에 있어도 남이에요. 연습에서는 두 앱이 같은 데이터베이스 비밀번호를 쓰지만, 실제 서비스에서는 앱마다 자기 데이터베이스만 열 수 있는 계정을 따로 만들어요.")

# ================================================================ part 3
o = d.page("photoapi", P3, "사진 코드를 새 앱으로 옮겨요")
c1 = C(96, 196, 1080, part_of(PHOTO, "@app.post(", "@app.get(").rstrip(), "photo-api › main.py", 25, lh=1.5, lang="py")
o.append(c1.html())
o += [c1.box(1, 3, "Depends(get_admin)", OR), c1.box(1, 3, "Depends(check_product)", OR)]
c2 = C(96, c1.top + c1.h + 24, 1080, "\n".join(CODE["photo-api/photos.sql"].split("\n")[:6]), "photo-api › photos.sql", 25, lh=1.5, lang="sql")
o.append(c2.html()); o.append(c2.box(2, 2, "product_id integer NOT NULL", RED))
o.append(note_box(1230, 220, 594, "안쪽은 " + b("21강 코드 그대로", SRV) + "예요. 줄이고, 이름 짓고, 적어요.", SRV, 1, 33))
o.append(note_box(1230, 400, 594, "바뀐 것은 앞의 두 확인이에요. 누구인지, 있는 상품인지 " + b("다른 서버에 물어요", OR) + ".", OR, 1, 33))
o.append(note_box(1230, c2.top + 10, 594, m("REFERENCES products", RED) + "가 사라졌어요. " + b("products 표가 여기 없으니까요", RED) + ". 다른 데이터베이스의 표는 가리킬 수 없어요.", RED, 2, 33))
d.save("photoapi", o, "photo-api의 main.py예요. 사진을 확인하고 줄이는 make_small은 21강과 같아서 안 실었어요. 22강의 작업 줄까지 옮기면 코드가 길어져서, 오늘은 요청 안에서 바로 줄이는 21강 방식으로 해요. 달라진 것은 두 군데예요. 권한과 상품을 확인할 때 표를 읽지 않고 shop-api에 물어요. 그리고 표를 만드는 SQL에서 products를 가리키던 줄이 없어요. 21강에서는 없는 상품의 사진을 데이터베이스가 막아 줬고, 상품을 지우면 사진 줄도 함께 지워 줬어요. 이제 둘 다 우리가 할 일이에요. status 칸은 22강의 줄을 그대로 옮겨 담으려고 남겼고, 새 사진은 늘 완료예요.", part=("p3", "사진 서버를 떼어 봐요"))

o = d.page("move", P3, "사진 표를 새 데이터베이스로 옮겨요")
t1 = T(96, 196, 1728, [*cmd_row("move", 0), *cmd_row("move", 1)] + [("dim", l) for l in out("move", 1).split("\n")] + [*cmd_row("move", 2), ("dim", "… (줄였어요)"), *cmd_row("move", 3)] + [("ok", l) for l in out("move", 3).split("\n")], 23, "~/shop-msa에서", lh=1.75)
o.append(t1.html())
o.append(t1.box(1, 4, "pg_dump", DB)); o.append(t1.box(2, 9, "60 |  60", SRV))
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, m("pg_dump", DB) + "가 표의 줄을 글로 뽑고, " + m("|", INK) + "로 이어서 새 데이터베이스가 받아요.", DB, 1, 35))
o.append(note_box(990, yy, 834, "사진 60장의 " + b("번호까지 그대로", SRV) + "예요. 다음 번호도 61부터 이어져요.", SRV, 2, 35))
o.append(caption(yy + 210, "옛 표는 바로 안 지워요. 새 길이 잘 되는 것을 본 다음에 지워요", 3, size=40))
d.save("move", o, "같은 PostgreSQL 컨테이너 안에 데이터베이스를 하나 더 만들었어요. 따로 쓰는 데이터베이스라는 약속만 지키면 컨테이너까지 둘일 필요는 없어요. 서비스가 커지면 그때 다른 컴퓨터로 옮겨요. pg_dump는 데이터베이스를 글로 뽑아 주는 도구이고, 백업할 때도 써요. 사진 파일이 담긴 files 폴더도 복사해요. 옮기는 동안에 새로 올라온 사진은 빠질 수 있어서, 실제 서비스에서는 잠깐 올리기를 막고 옮겨요. 재기 좋게 상품을 30개로 늘리고 상품마다 사진을 두 장씩 넣어 뒀어요." + REAL)

o = d.page("menu", P3, "없는 상품의 사진을 받아 버려요")
t1 = T(96, 190, 1728, [*cmd_row("nocheck", 0), ("err", out("nocheck"))], 25, "상품을 확인하지 않는 코드로", lh=1.6)
o.append(t1.html()); o.append(t1.box(1, 1, '"productId":999', RED))
c1 = C(96, t1.top + t1.h + 20, 1080, part_of(PHOTO, "def ask_shop", "def get_admin").rstrip() + "\n\n" + part_of(PHOTO, "def check_product", "def make_small").rstrip(), "photo-api › main.py", 25, lh=1.33, lang="py", attrs=fade(2))
o.append(c1.html())
o += [c1.box(2, 10, 'f"/products/{product_id}"', OR), c1.box(3, 7, "503", RED)]
o.append(note_box(1230, c1.top + 2, 594, "999번 상품은 없어요. 외래 키가 없으니 " + b("아무도 안 막아요", RED) + ".", RED, 1, 33))
o.append(note_box(1230, c1.top + 142, 594, "넣기 전에 shop-api에 " + b("그 상품이 있는지", OR) + " 물어요.", OR, 2, 33))
o.append(note_box(1230, c1.top + 282, 594, "shop-api가 꺼져 있으면 확인할 수 없어요. " + b("503", RED) + "으로 거절해요.", RED, 3, 33))
t2 = T(96, max(c1.top + c1.h, c1.top + 400) + 20, 1728, [*cmd_row("check", 0), ("ok", out("check"))], 24, "확인하는 코드로", fade(4), lh=1.6)
o.append(t2.html())
d.save("menu", o, "사진 서버는 상품 표를 모르니 999번 상품의 사진도 그대로 받아요. 21강에서는 데이터베이스가 외래 키로 막아 줬어요. 이제는 shop-api에 GET /products/999를 보내서 404가 오면 우리도 404로 거절해요. 표를 한 번 보던 일이 다른 서버에 다녀오는 일이 됐어요. 그리고 새로운 경우가 하나 생겼어요. 물어볼 서버가 꺼져 있을 때예요. 이때는 있는지 없는지 모르니 503, 지금은 할 수 없다고 답해요. 상대가 500을 줬을 때도 마찬가지예요. 고장 난 답을 “그런 상품은 없어요”로 읽으면 안 돼요. 물어보고 넣는 사이에 상품이 지워지면 이 확인도 소용없어요. 그 이야기는 4파트에서 해요." + REAL)

o = d.page("who", P3, "관리자인지도 물어봐야 알아요")
c1 = C(96, 200, 1728, part_of(PHOTO, "def get_admin", "def check_product").rstrip(), "photo-api › main.py", 28, lh=1.6, lang="py")
o.append(c1.html())
o += [c1.box(1, 1, '"/users/me"', OR), c1.box(1, 1, '{"Authorization": authorization}', CLI)]
yy = c1.top + c1.h + 46
o.append(table(96, yy, 1728, [("이렇게 하면", 560), ("좋은 점", 520), ("나쁜 점", 648)],
               [["shop-api에 물어요 (오늘)", "비밀 키를 안 나눠 줘요", "올릴 때마다 한 번 더 다녀와요"], ["비밀 키를 함께 써요", "안 물어보고 토큰을 확인해요", "키가 두 곳에 있고, 관리자인지는 몰라요"]], 33, 104, attrs=STAGGER(2, 120), colors={(0, 0): OR, (1, 0): CLI}))
o.append(caption(yy + 340, "우리 토큰에는 고객 번호만 있어요. isAdmin은 users 표에 있어요", 3, size=40))
d.save("who", o, "올리는 사람이 관리자인지 알아야 해요. 받은 토큰을 그대로 shop-api의 /users/me에 보내면 이름과 isAdmin이 와요. 토큰이 진짜인지는 비밀 키만 있으면 데이터베이스를 안 봐도 확인할 수 있어요. 그래서 비밀 키를 photo-api에도 주면 안 물어봐도 되지 않을까 싶어요. 토큰이 진짜인지는 알 수 있어요. 그런데 우리 토큰에는 고객 번호만 들어 있고, 관리자인지는 users 표에 있어요. 게다가 키를 아는 서버는 토큰을 만들 수도 있어서, 한 곳이 뚫리면 모두 뚫려요. 서비스가 많은 회사는 토큰에 권한을 담고, 만드는 키와 확인하는 키를 나눠요.")

o = d.page("nginx", P3, "고객이 아는 주소는 여전히 하나예요")
c1 = C(96, 196, 1000, "\n".join(CODE["s218/nginx.conf"].split("\n")[7:18]).rstrip(), "nginx.conf 가운데", 25, lh=1.45, lang="nginx")
o.append(c1.html())
o += [c1.box(1, 1, ":8000", CLI), c1.box(2, 5, ":8001", SRV), c1.box(2, 9, ":8001", SRV)]
o.append(app(1230, 200, 594, 110, "nginx :8080", OR)); o.append(app(1230, 420, 280, 130, "shop-api", CLI, ":8000", 1)); o.append(app(1544, 420, 280, 130, "photo-api", SRV, ":8001", 2))
o.append(arrow(1370, 318, 1370, 412, CLI, 1, 6, 18)); o.append(arrow(1684, 318, 1684, 412, SRV, 2, 6, 18))
o.append(say(1230, 352, "나머지", CLI, 26, 130, 1, align="right")); o.append(say(1694, 352, "사진", SRV, 26, 120, 2))
t1 = T(96, c1.top + c1.h + 24, 1728, [*cmd_row("nginx", 0), ("out", out("nginx")), *cmd_row("nginx", 1), ("out", out("nginx", 1))], 25, "", fade(3), lh=1.6)
o.append(t1.html())
o.append(caption(t1.top + t1.h + 24, "고객이 치는 주소는 그대로예요. 뒤에서 나뉜 줄도 몰라요", 4, size=40))
d.save("nginx", o, "Docker 과목 3강에서 쓴 nginx예요. 주소의 앞부분을 보고 사진은 8001번, 나머지는 8000번으로 보내요. 물결표가 붙은 줄은 정규 표현식이에요. products 다음에 숫자, 그다음 photos로 끝나는 주소를 찾아요. 화면은 여전히 주소 하나만 알면 돼요. 뒤의 서버를 나누거나 합쳐도 주소를 안 고쳐요. 다만 답의 모양까지 그대로여야 화면이 그대로 돌아가요. 우리 사진 서버는 21강 방식이라 status를 안 줘요. 그래서 22강의 여러 장 올리기 화면은 고쳐야 쓸 수 있어요. 이렇게 여러 서버의 문 앞에서 길을 나눠 주는 것을 API 게이트웨이라고 불러요. 설정에서 host.docker.internal은 컨테이너 안에서 내 컴퓨터를 부르는 이름이에요." + REAL)

# ================================================================ part 4
o = d.page("join", P4, "전에는 SQL 한 번이면 됐어요")
c1 = C(96, 196, 1728, part_of(CODE["v/join"], "SQL = ", "~~").replace("\n\n\n", "\n\n").rstrip(), "나누기 전 · board.py", 25, lh=1.4, lang="py")
o.append(c1.html()); o.append(c1.box(1, 2, "FROM photos WHERE product_id = products.id", DB))
t1 = T(96, c1.top + c1.h + 28, 1728, [*cmd_row("board", 0), ("out", out("board")[:112] + " …"), *cmd_row("join", 0), ("ok", out("join"))], 24, "", lh=1.7, attrs=fade(2))
o.append(t1.html()); o.append(t1.box(2, 3, f"{MS['join']}ms", SRV))
o.append(caption(t1.top + t1.h + 30, "상품 목록 한 화면에 상품과 사진 번호가 함께 필요해요. 이제 표가 떨어져 있어요", 3, size=38))
d.save("join", o, f"상품 목록 화면에 쓸 GET /board예요. 상품 30개와 상품마다 딸린 사진 번호를 줘요. 표가 한 데이터베이스에 있을 때는 SQL 한 번이면 끝나고 {MS['join']}밀리초가 걸렸어요. ARRAY는 괄호 안의 SQL이 찾은 값을 목록 하나로 모아 줘요. 20강에서 배운 대로 데이터베이스는 이런 일을 아주 잘해요. photos 표가 다른 데이터베이스로 가면 이 SQL은 못 써요. measure.py는 같은 주소를 50번 열어 보고 가운데 시간을 알려 줘요." + REAL, part=("p4", "나빠진 것 재기"))

o = d.page("each", P4, f"상품마다 물으면 {MS['each'] / MS['join']:.0f}배 느려요")
c1 = C(96, 196, 1100, part_of(CODE["v/each"], "def ask_photos", "~~").replace("\n\n\n", "\n\n").rstrip(), "나눈 뒤 · 처음 쓴 board.py", 25, lh=1.5, lang="py")
o.append(c1.html())
ln = [k for k, l in enumerate(part_of(CODE["v/each"], "def ask_photos", "~~").replace("\n\n\n", "\n\n").rstrip().split("\n")) if "for product in products" in l][0]
o.append(c1.box(1, ln, "for product in products", RED)); o.append(c1.box(1, ln + 1, 'ask_photos([product["id"]])', RED))
o.append(big(1250, 210, 574, f"{MS['each']:.0f}", "ms", f"전에는 {MS['join']}ms", RED, 1))
o.append(note_box(1250, 470, 574, "상품이 30개라 " + b("30번 다녀와요", RED) + ". 한 번은 4밀리초도 안 되는데 모이면 커요.", RED, 2, 33))
t1 = T(96, c1.top + c1.h + 28, 1728, [*cmd_row("each", 0), ("err", out("each"))], 26, "", lh=1.7, attrs=fade(1))
o.append(t1.html())
o.append(caption(t1.top + t1.h + 36, "두 서버가 한 컴퓨터에 있어도 이만큼이에요. 떨어진 컴퓨터라면 더 걸려요", 3, size=38))
ratio = MS["each"] / MS["join"]
d.save("each", o, f"가장 먼저 떠오르는 코드예요. 상품을 돌면서 사진 서버에 하나씩 물어요. {MS['each']:.0f}밀리초가 걸려서 전보다 {ratio:.0f}배쯤 느려요. 20강에서 배운 N+1 문제와 똑같아요. 그때는 데이터베이스에 여러 번 물었고, 이번에는 다른 서버에 여러 번 물어요. 다녀오는 길이 더 멀어서 더 아파요. 상품이 300개면 1초가 넘어요. 함수를 부르던 자리에 네트워크가 들어왔다는 것을 자꾸 떠올려야 해요." + REAL)

o = d.page("once", P4, "번호를 모아 한 번만 물어요")
ONCE_ = part_of(CODE["v/once"], "    found = defaultdict", None).rstrip()
c1 = C(96, 196, 1728, ONCE_, "board.py", 25, lh=1.45, lang="py")
o.append(c1.html()); o.append(c1.box(1, 1, '[product["id"] for product in products]', SRV))
c2 = C(96, c1.top + c1.h + 24, 1728, part_of(PHOTO, '@app.get("/photos")', '@app.get("/photos/{').rstrip(), "photo-api › main.py", 24, lh=1.4, lang="py", attrs=fade(2))
o.append(c2.html()); o.append(c2.box(2, 4, "ANY(%s)", DB))
yy = c2.top + c2.h + 34
mx = MS["each"]
for k, (n, key, c_) in enumerate((("SQL 한 번 (나누기 전)", "join", CLI), ("상품마다 묻기", "each", RED), ("모아서 한 번 묻기", "once", SRV))):
    y = yy + k * 60
    o.append(say(96, y + 6, n, INK, 30, 400, 3)); o.append(f'<div{fade(3)} style="position:absolute;left:500px;top:{y}px;width:{max(10, MS[key] / mx * 1100):.0f}px;height:48px;border-radius:8px;background:{c_}"></div>')
    o.append(say(520 + max(10, MS[key] / mx * 1100), y + 5, f"{MS[key]}ms", c_, 32, order=3, weight=900))
o.append(caption(yy + 190, "훨씬 나아졌어요. 그래도 나누기 전보다는 두 배 걸려요", 4, size=38))
d.save("once", o, f"상품 번호를 다 모아서 한 번에 물어요. 주소가 /photos?productId=1&productId=2처럼 돼요. 사진 서버에는 번호 여러 개를 받는 주소가 있어야 하고, SQL은 ANY로 목록 안에 있는 것을 찾아요. 그다음 받은 사진을 상품 번호대로 나눠 담아요. defaultdict(list)는 처음 보는 번호를 꺼내면 빈 목록을 만들어 주는 딕셔너리예요. 데이터베이스가 해 주던 일을 우리가 파이썬으로 하는 거예요. {MS['once']}밀리초로 줄었어요. 처음의 {MS['join']}밀리초로는 못 돌아가요. 다른 서버에 한 번은 다녀와야 하니까요. 한 번에 묻는 번호는 500개까지로 막아 뒀어요. 상품이 그보다 많아지면 나눠서 물어야 해요." + REAL)

o = d.page("off", P4, "사진 서버가 꺼지면 상품 목록도 고장 나요")
rl = [l for l in out("off").split("\n") if l.strip()]
t1 = T(96, 196, 1728, [*cmd_row("off", 0), ("err", rl[0]), ("dim", "… (헤더는 줄였어요)"), ("err", rl[-1])], 28, "photo-api를 끄고", lh=1.75)
o.append(t1.html()); o.append(t1.box(1, 1, "500 Internal Server Error", RED))
yy = t1.top + t1.h + 90
o.append(app(96, yy, 380, 150, "shop-api", CLI, "켜져 있어요")); o.append(app(840, yy, 380, 150, "photo-api", SRV, "꺼졌어요", off=True))
o.append(arrow(490, yy + 75, 826, yy + 75, RED, 1, 7, 22, dash=True)); o.append(say(490, yy + 20, "연결이 안 돼요", RED, 28, 336, 1, align="center"))
o.append(note_box(1280, yy - 6, 544, "상품 이름은 shop-api가 다 알아요. 그런데 " + b("사진 하나 때문에", RED) + " 화면 전체를 못 줘요.", RED, 2, 33))
o.append(caption(yy + 290, "꺼져도 괜찮으라고 나눴는데, 함께 고장 나는 모양이 됐어요", 3, size=42))
d.save("off", o, "사진 서버를 끄고 상품 목록을 열었어요. 500이 나와요. 쪼갠 까닭이 한쪽이 꺼져도 다른 쪽이 살게 하려는 것이었는데, 지금은 어느 하나만 꺼져도 고장이 나요. 켜 둬야 할 것이 하나일 때보다 둘일 때 고장 날 자리가 더 많아요. 나누기만 하면 저절로 튼튼해지는 것이 아니에요. 꺼졌을 때 어떻게 할지를 코드로 적어야 해요. 결과의 헤더는 줄였어요." + REAL)

o = d.page("safe", P4, "못 받으면 사진 없이라도 보여 줘요")
BOARD_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "131-fastapi-first", "tools", "shop-api-steps", "s218", "apps", "shop-api", "board.py"), encoding="utf-8").read()
c1 = C(96, 196, 1080, [l for l in BOARD_.split("\n") if l.startswith("photo_api")][0] + "\n\n" + part_of(BOARD_, "def ask_photos", "@router").rstrip(), "board.py", 25, lh=1.42, lang="py")
o.append(c1.html())
o += [c1.box(1, 0, "timeout=0.5", OR), c1.box(2, 6, "except httpx2.HTTPError", SRV), c1.box(2, 8, "return []", SRV)]
o.append(note_box(1230, 206, 594, b("0.5초", OR) + "만 기다려요. 안 적으면 5초를 기다려요.", OR, 1, 33))
o.append(note_box(1230, 370, 594, "안 되면 " + b("기록만 남기고", SRV) + " 빈 목록을 줘요. 고객은 상품을 고를 수 있어요.", SRV, 2, 33))
c5, s5 = out("slow", 1).split(); c0, s0 = out("slow", 0).split()
t1 = T(96, c1.top + c1.h + 28, 1728, [*cmd_row("safe", 0), ("ok", out("safe")[:104] + " …")], 24, "사진 서버를 끄고", fade(2), lh=1.7)
o.append(t1.html())
yy = t1.top + t1.h + 24
o.append(table(96, yy, 1728, [("사진 서버가 멈춰서 답을 안 할 때", 700), ("답", 300), ("걸린 시간", 728)], [["고치기 전", c5, f"{float(s5[:-1]):.1f}초"], ["고친 뒤", f"{c0}, 사진만 비어요", f"{float(s0[:-1]):.1f}초"]], 31, 74, attrs=fade(3), colors={(0, 1): RED, (0, 2): RED, (1, 1): SRV, (1, 2): SRV}))
d.save("safe", o, f"15강에서 배송비 서버에 하던 것과 같아요. 오래 안 기다리고, 안 되면 없이도 갈 수 있는 답을 줘요. 꺼진 서버보다 더 나쁜 것은 멈춘 서버예요. 연결은 되는데 답이 없어서 끝까지 기다리게 돼요. httpx2는 따로 안 적으면 5초를 기다려요. 그동안 고객도 기다리고, 19강에서 만든 번호표 열 장 가운데 한 장도 붙잡혀요. 열 명이 이러고 있으면 다른 주소까지 막혀요. 그래서 {float(s5[:-1]):.1f}초 뒤에 500을 받던 것이 {float(s0[:-1]):.1f}초 뒤에 사진만 빈 상품 목록이 됐어요. 사진은 없어도 되지만 돈 계산은 그러면 안 돼요. 무엇이 없어도 되는지는 코드가 아니라 사람이 정해요." + REAL)

o = d.page("orphan", P4, "상품을 지웠는데 사진은 남아요")
rl = [l for l in out("orphan").split("\n") if l.strip()]
t1 = T(96, 196, 1728, [*cmd_row("orphan", 0), ("out", rl[0]), ("dim", "… (헤더는 줄였어요)"), *cmd_row("orphan", 1), ("err", out("orphan", 1))], 27, "딸기 라테를 지우고, photo-api 폴더에서 찾아보면", lh=1.75)
o.append(t1.html()); o.append(t1.box(1, 4, re.search(r"상품이 없는 것 \d+장", out("orphan", 1))[0], RED))
yy = t1.top + t1.h + 90
o.append(note_box(96, yy, 830, "전에는 " + m("ON DELETE CASCADE", DB) + "가 함께 지웠어요. 이제 데이터베이스는 " + b("서로를 몰라요", RED) + ".", RED, 1, 36))
o.append(note_box(990, yy, 834, "가끔 두 쪽을 견줘서 " + b("짝이 없는 것", SRV) + "을 찾는 프로그램을 돌려요. 21강의 sweep.py와 같은 생각이에요.", SRV, 2, 36))
o.append(caption(yy + 240, "외래 키가 해 주던 청소가 우리 일이 됐어요", 3, size=42))
d.save("orphan", o, "관리자로 딸기 라테를 만들고 사진을 두 장 올린 다음 상품을 지웠어요. 상품은 지워졌는데 사진 서버에는 두 장이 그대로 있어요. orphans.py는 shop-api에서 상품 목록을 받아 와서, 사진 가운데 상품이 없는 것을 찾아 번호만 보여 줘요. 바로 지우지 않는 까닭이 있어요. 상품 목록을 잘못 받은 날 멀쩡한 사진을 다 지울 수 있거든요. 큰 서비스에서는 상품을 지울 때 “지웠어요”라는 소식을 줄에 넣고, 사진 서버가 받아서 지우기도 해요." + REAL)

o = d.page("both", P4, "두 서버에 걸친 일은 함께 취소되지 않아요")
o.append(say(96, 200, "나누기 전", CLI, 36, weight=900)); o.append(say(990, 200, "나눈 뒤", SRV, 36, weight=900))
o.append(f'<div style="position:absolute;left:96px;top:262px;width:800px;height:310px;box-sizing:border-box;border:4px solid {CLI};border-radius:18px;background:#FFFFFF"></div>')
o.append(say(130, 282, "트랜잭션 하나", CLI, 30))
o.append(block(136, 350, 340, 100, "상품 지우기", CLI, None, 32)); o.append(block(516, 350, 340, 100, "사진 지우기", CLI, None, 32))
o.append(say(130, 486, "하나가 실패하면 둘 다 없던 일이 돼요", SRV, 31, order=1))
o.append(f'<div style="position:absolute;left:990px;top:262px;width:390px;height:310px;box-sizing:border-box;border:4px solid {CLI};border-radius:18px;background:#FFFFFF"></div>'); o.append(f'<div style="position:absolute;left:1434px;top:262px;width:390px;height:310px;box-sizing:border-box;border:4px solid {SRV};border-radius:18px;background:#FFFFFF"></div>')
o.append(say(1016, 282, "shop-api", CLI, 30)); o.append(say(1460, 282, "photo-api", SRV, 30))
o.append(block(1020, 350, 330, 100, "상품 지우기 ✓", CLI, 1, 32)); o.append(block(1464, 350, 330, 100, "사진 지우기 ✕", RED, 2, 32))
o.append(say(1016, 486, "이미 저장했어요", CLI, 28, order=1)); o.append(say(1460, 486, "꺼져 있었어요", RED, 28, order=2))
o.append(note_box(96, 630, 830, "8강의 트랜잭션은 " + b("데이터베이스 하나 안에서만", CLI) + " 통해요. 둘을 묶어 주지 못해요.", CLI, 2, 36))
o.append(note_box(990, 630, 834, "반만 된 일을 " + b("다시 하거나 되돌리는 코드", RED) + "를 직접 써요. 그 코드도 실패할 수 있어요.", RED, 3, 36))
o.append(caption(830, "그래서 함께 되거나 함께 안 돼야 하는 일은 한 서버에 둬요", 4, size=42))
o.append(say(96, 910, "주문과 결제 금액, 재고와 주문이 그런 짝이에요", SUB, 34, 1728, 4, 400))
d.save("both", o, "나눌 때 가장 비싼 값이에요. 한 데이터베이스에서는 여러 SQL을 묶어서 모두 되거나 모두 안 되게 할 수 있었어요. 데이터베이스가 둘이면 그 묶음이 없어요. 상품은 이미 지웠는데 사진 서버가 꺼져 있었다면 사진만 남아요. 사진이 남는 것은 큰일이 아니에요. 그런데 주문은 들어갔는데 재고가 안 줄었거나, 돈은 나갔는데 주문이 없다면 큰일이에요. 이런 것을 맞추려고 실패하면 앞의 일을 거꾸로 되돌리는 코드를 쓰고, 이 방법을 사가라고 불러요. 이름만 알아 두면 돼요. 어디를 자를지 고를 때 이 짝을 자르지 않는 것이 훨씬 쉬워요.")

# ================================================================ part 5
o = d.page("apart", P5, "사진 서버가 꺼져도 상품 목록은 살아요")
n5, b5 = fails("apart"); ph5, pb5 = fails("apart", 0, "사진")
t1 = T(96, 196, 1728, [*cmd_row("apart", 0), ("ok", out("apart").split("\n")[0]), ("err", out("apart").split("\n")[1]), *cmd_row("apart", 1)] + [("out", l) for l in out("apart", 1).split("\n")] + [*cmd_row("apart", 2), ("ok", out("apart", 2) + " …")], 25, "photo-api만 700MB로 켜고, 처음과 똑같이 두드리면", lh=1.72)
o.append(t1.html())
o += [t1.box(1, 1, f"{b5}번 실패", SRV), t1.box(2, 5, re.search(r"Exited \(137\)", out("apart", 1))[0], RED)]
yy = t1.top + t1.h + 46
o.append(note_box(96, yy, 830, "처음에는 상품 목록이 " + b(f"{bad_}번", RED) + " 실패했어요. 이번에는 " + b(f"{b5}번", SRV) + "이에요.", SRV, 1, 36))
o.append(note_box(990, yy, 834, "사진 서버는 " + b("여전히 꺼졌어요", RED) + ". 고장을 고친 게 아니라 번지지 않게 한 거예요.", RED, 2, 36))
o.append(caption(yy + 200, "이것이 쪼개서 얻는 첫째예요. 고장이 그 안에서 끝나요", 3, size=42))
d.save("apart", o, f"처음의 실험을 다시 했어요. 사진 스무 장을 한꺼번에 보내니 사진 서버는 똑같이 메모리를 넘겨 꺼졌어요. 그런데 상품 목록은 {n5}번 모두 떴어요. knock.py가 여는 GET /products는 사진 서버에 묻지 않으니 서버를 나눈 것만으로 살았어요. 사진 번호를 함께 주는 GET /board는 달라요. 못 받으면 빈 목록을 주게 고쳐 둔 덕분에 사진만 비어 있어요. 고치지 않았다면 함께 고장 났을 거예요. 꺼진 서버를 저절로 다시 켜는 것은 도커의 --restart 같은 옵션이 해 줘요. 그래도 스무 장이 또 오면 또 꺼져요. 까닭을 고치는 일은 따로 남아 있어요." + REAL, part=("p5", "좋아진 것 재기"))

o = d.page("cause", P5, "쪼개도 꺼지는 까닭은 그대로예요")
pool_ = [l for l in PHOTO.split("\n") if l.startswith("pool = ")][0]
c1 = C(96, 200, 1728, pool_ + "\n" + [l for l in CODE["v/three"].split("\n") if l.startswith("pool = ")][0], "photo-api › main.py, 위는 지금, 아래는 고친 줄", 25, lh=1.6, lang="py")
o.append(c1.html()); o.append(c1.box(1, 0, "max_size=10", RED)); o.append(c1.box(2, 1, "min_size=1, max_size=3", SRV))
t1 = T(96, c1.top + c1.h + 30, 1728, [*cmd_row("three", 0)] + [("ok", l) for l in out("three").split("\n")] + [*cmd_row("three", 1)] + [("out", l) for l in out("three", 1).split("\n")], 25, "고친 줄로, 같은 700MB", fade(2), lh=1.6)
o.append(t1.html()); o.append(t1.box(3, 2, re.search(r"\d+장 실패", out("three"))[0], SRV))
yy = t1.top + t1.h + 46
o.append(note_box(96, yy, 830, "사진 한 장을 줄이는 동안 연결을 하나 쥐고 있어요. 연결이 열 개라 " + b("열 장을 한꺼번에", RED) + " 펼쳤어요.", RED, 1, 35))
o.append(note_box(990, yy, 834, "세 개로 줄이니 " + b("세 장씩 줄을 서요", SRV) + ". 같은 메모리로 스무 장이 다 들어갔어요.", SRV, 3, 35))
o.append(caption(yy + 180, "쪼개기는 고장을 가둬 줘요. 고치는 일은 따로 해요", 4, size=42))
d.save("cause", o, "사진 서버가 꺼진 까닭은 큰 사진을 한꺼번에 너무 많이 펼친 거예요. 사진 하나를 처리하는 동안 데이터베이스 연결을 하나 쥐고 있어서, 연결 수가 곧 함께 펼치는 사진 수였어요. 그 수를 열에서 셋으로 줄이니 같은 메모리로 스무 장을 모두 받았어요. 나머지는 줄을 서서 기다려요. min_size는 처음부터 열어 둘 연결 수예요. 안 적으면 넷이라 셋보다 커서 오류가 나요. 그래서 함께 적었어요. 한 덩어리였다면 이 숫자를 줄일 때 상품 목록도 같은 연결을 기다려야 해요. 떼어 놓으니 사진에만 다른 숫자를 줄 수 있어요. 나누지 않을 거라면 22강처럼 작업자가 한 장씩 하면 돼요. 어느 쪽이든 까닭을 고치는 일은 나누는 일과 별개예요." + REAL)

o = d.page("deploy", P5, "사진만 새로 내보내도 주문이 안 끊겨요")
a1, z1 = fails("deploy_one"); a2, z2 = fails("deploy_apart")
t1 = T(96, 196, 1728, [("dim", "한 덩어리: 두드리는 동안 docker restart shop"), *cmd_row("deploy_one", 0), ("err", out("deploy_one")), ("dim", "나눈 뒤: 두드리는 동안 docker restart photo"), *cmd_row("deploy_apart", 0), ("ok", out("deploy_apart"))], 28, "10초 동안 상품 목록 두드리기", lh=1.75)
o.append(t1.html())
o += [t1.box(1, 2, f"{z1}번 실패", RED), t1.box(2, 5, f"{z2}번 실패", SRV)]
yy = t1.top + t1.h + 56
o.append(note_box(96, yy, 830, "한 덩어리는 사진 글자 하나를 고쳐도 " + b("주문까지 껐다 켜요", RED) + ". 1초쯤 끊겼어요.", RED, 1, 36))
o.append(note_box(990, yy, 834, "사진 팀이 하루에 다섯 번 내보내도 " + b("주문 팀은 몰라요", SRV) + ". 기다릴 일도, 물어볼 일도 없어요.", SRV, 2, 36))
o.append(caption(yy + 230, "둘째예요. 큰 회사가 쪼개는 진짜 까닭은 대개 이것이에요", 3, size=42))
d.save("deploy", o, f"새 이미지로 바꾸는 순간을 흉내 냈어요. 0.1초마다 상품 목록을 열면서 가운데에 컨테이너를 껐다 켰어요. 한 덩어리는 {a1}번 가운데 {z1}번이 실패했고, 나눈 쪽은 사진 서버를 껐다 켜는 동안에도 상품 목록이 한 번도 안 끊겼어요. 한 덩어리도 새 서버를 먼저 켜고 옛 서버를 끄면 안 끊기게 할 수 있어요. 그래서 끊기는 것 자체보다 중요한 것은 사람이에요. 개발자가 백 명인 회사에서 모두가 서버 하나를 고치면, 내보낼 때마다 남의 코드가 괜찮은지 기다려야 해요. 나누면 팀마다 자기 속도로 내보내요." + REAL)

o = d.page("cafeoff", P5, "거꾸로 쇼핑몰 서버가 꺼지면 반만 살아요")
o.append(app(96, 220, 520, 160, "shop-api", CLI, "꺼졌어요", off=True)); o.append(app(1304, 220, 520, 160, "photo-api", SRV, "켜져 있어요"))
o.append(arrow(1290, 300, 630, 300, RED, 2, 7, 22, dash=True)); o.append(say(630, 236, "“이 사람 관리자인가요?”", RED, 30, 660, 2, align="center"))
t1 = T(96, 430, 1728, [*cmd_row("shop_off", 0), ("ok", out("shop_off")[:92] + " …"), *cmd_row("shop_off", 1), ("err", out("shop_off", 1))], 26, "shop-api를 끄고", fade(1), lh=1.75)
o.append(t1.html()); o.append(t1.box(2, 3, "쇼핑몰 서버에 물어볼 수 없어요", RED))
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, b("보여 주기", SRV) + "는 혼자 할 수 있는 일이라 계속 돼요.", SRV, 1, 36))
o.append(note_box(990, yy, 834, b("올리기", RED) + "는 shop-api에 물어봐야 해서 함께 멈춰요.", RED, 2, 36))
o.append(caption(yy + 170, "물어볼 것이 적을수록 잘 자른 거예요", 3, size=42))
d.save("cafeoff", o, "반대로 shop-api를 껐어요. 사진 목록은 그대로 나와요. 사진을 올리는 것은 503이에요. 관리자인지, 있는 상품인지 물어볼 곳이 없으니까요. 나눴다고 완전히 떨어진 것이 아니에요. 서로 묻는 만큼 묶여 있어요. 그래서 어디를 자를지 정할 때는 기능의 크기보다 서로 얼마나 묻는지를 봐요. 주문과 상품을 자르면 주문 하나마다 가격을 물어야 해요. 사진은 올릴 때만 물으니 그나마 자르기 좋은 자리예요." + REAL)

o = d.page("paths", P5, "고친 앱만 테스트하고 내보내요")
c1 = C(96, 200, 1000, CODE["v/paths"].rstrip(), ".github/workflows/photo-api.yml 앞부분", 28, lh=1.6, lang="yml")
o.append(c1.html()); o.append(c1.box(1, 4, '"apps/photo-api/**"', SRV)); o.append(c1.box(2, 5, '"uv.lock"', PUR))
o.append(note_box(1150, 220, 674, b("사진 폴더", SRV) + "가 바뀐 PR에서만 돌아요. shop-api의 테스트 59개를 기다리지 않아요.", SRV, 1, 34))
o.append(note_box(1150, 420, 674, "버전 목록은 함께 쓰니 " + m("uv.lock", PUR) + "이 바뀌면 둘 다 돌려요.", PUR, 2, 34))
yy = max(c1.top + c1.h, 640) + 50
o.append(note_box(96, yy, 830, "대신 워크플로도 이미지도 " + b("앱마다 하나씩", OR) + "이에요. 고칠 곳이 두 배예요.", OR, 3, 36))
o.append(note_box(990, yy, 834, "두 앱을 " + b("함께 켜서 보는 테스트", RED) + "는 어디에도 없어요. 따로 만들어야 해요.", RED, 3, 36))
o.append(caption(yy + 210, "각자 초록이어도 둘을 이어 보면 고장일 수 있어요", 4, size=42))
d.save("paths", o, "23강의 워크플로를 앱마다 하나씩 둬요. paths는 적어 둔 파일이 바뀐 PR에서만 돌리라는 뜻이에요. 사진 서버만 고치면 사진 테스트 일곱 개만 돌아서 금방 끝나요. 조심할 것이 하나 있어요. main 규칙에서 이 확인을 꼭 통과해야 한다고 골라 두면, 안 돌아간 PR은 확인을 계속 기다리면서 병합이 안 돼요. 그럴 때는 paths로 건너뛰지 말고, 늘 돌되 안에서 할 일이 없으면 바로 끝나게 해요. 그리고 우리 테스트는 상대 서버를 가짜로 바꿔 두었어요. photo-api가 productId의 이름을 바꿔도 shop-api의 테스트는 초록이에요. 진짜 둘을 켜고 보는 테스트가 필요한데, 25강에서 배우는 방법이 여기에 맞아요.")

# ================================================================ part 6
o = d.page("ledger", P6, "오늘 잰 것을 한 장에 모으면")
o.append(table(96, 192, 1728, [("", 560), ("한 덩어리", 520), ("사진을 뗀 뒤", 648)],
               [["사진 스무 장이 몰릴 때 상품 목록", f"{n_}번 가운데 {bad_}번 실패", f"{b5}번 실패"], ["사진 코드만 내보낼 때 상품 목록", f"{a1}번 가운데 {z1}번 실패", f"{z2}번 실패"], ["사진까지 보이는 상품 목록 여는 시간", f"{MS['join']}ms", f"{MS['once']}ms (처음에는 {MS['each']:.0f}ms)"], ["상품을 지울 때 사진 줄", "함께 지워져요", "남아요. 찾는 프로그램이 필요해요"], ["없는 상품, 관리자 확인", "표를 한 번 봐요", "다른 서버에 물어요. 꺼지면 503"], ["켜야 할 것", "서버 하나, DB 하나", "서버 둘, DB 둘, nginx"]], 31, 104, attrs=STAGGER(1, 90),
               colors={(0, 1): RED, (0, 2): SRV, (1, 1): RED, (1, 2): SRV, (2, 1): SRV, (2, 2): RED, (3, 1): SRV, (3, 2): RED, (4, 1): SRV, (4, 2): RED, (5, 1): SRV, (5, 2): RED}))
o.append(caption(926, "좋아진 줄은 둘, 나빠진 줄은 넷이에요. 줄 수가 아니라 우리에게 급한 줄을 봐요", 2, size=38))
d.save("ledger", o, "위의 두 줄이 좋아진 것이에요. 고장이 번지지 않고, 따로 내보낼 수 있어요. 아래 네 줄이 나빠진 것이에요. 느려지고, 데이터가 어긋날 수 있고, 물어볼 것이 생기고, 켜고 지켜볼 것이 많아져요. 우리 문구에서 위의 첫 줄은 22강의 작업자로 이미 풀렸어요. 둘째 줄은 개발자가 한두 명이라 급하지 않아요. 그러니 우리에게는 나빠진 네 줄만 남아요. 반대로 팀이 여럿이고 하루에 수십 번 내보내는 회사에서는 둘째 줄 하나가 아래 네 줄보다 무거워요." + REAL, part=("p6", "쪼갤까 말까"))

o = d.page("when", P6, "이럴 때 쪼개고, 이럴 때는 안 쪼개요")
YES = [("팀이 여럿이라 서로 기다릴 때", "내보내는 날을 맞추느라 회의를 해요"), ("필요한 컴퓨터가 다를 때", "사진은 메모리, 모델은 GPU가 필요해요"), ("몰리는 때가 아주 다를 때", "그 부분만 여러 개 켜고 싶어요"), ("꺼지면 안 되는 것을 지킬 때", "결제 옆에 위험한 일을 안 둬요")]
NO = [("혼자나 작은 팀이 만들 때", "켤 것만 늘고 기다릴 팀은 없어요"), ("어디가 경계인지 아직 모를 때", "잘못 자르면 늘 함께 고쳐야 해요"), ("늘 함께 저장해야 할 때", "주문과 재고처럼 짝인 일이에요"), ("느려서 쪼개려 할 때", "나눠 보내기, 인덱스, 작업자가 먼저예요")]
for k, (h_, c_, rs) in enumerate((("쪼개는 까닭이 돼요", SRV, YES), ("아직 아니에요", RED, NO))):
    x = 96 + k * 884
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x}px;top:196px;width:844px;height:680px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF"></div>')
    o.append(say(x + 36, 218, h_, c_, 38, order=1 + k, weight=900))
    for j, (a, z) in enumerate(rs):
        o.append(say(x + 36, 300 + j * 140, a, INK, 35, 780, 1 + k)); o.append(say(x + 36, 354 + j * 140, z, SUB, 30, 780, 1 + k, 400))
o.append(caption(912, "“큰 회사가 하니까”는 어느 쪽에도 없어요", 3, size=42))
d.save("when", o, "왼쪽에 하나라도 뚜렷하게 맞으면 떼어 볼 만해요. 말로만 맞는 것 말고, 지난달에 그 일로 정말 아팠던 적이 있어야 해요. 오른쪽은 아직 아니라는 신호예요. 특히 어디가 경계인지 모를 때 나누면 비싸요. 한 덩어리 안에서 경계를 잘못 그으면 파일을 옮기면 되지만, 서버를 잘못 나누면 데이터까지 다시 옮겨야 해요. 느려서 쪼개는 것도 대개 헛일이에요. 20강에서는 주문을 스무 줄씩 나눠 보내서 2.9초가 15밀리초가 됐어요. 서버는 하나 그대로였어요. 서버를 나누면 오히려 다녀오는 시간이 더해져요.")

o = d.page("stairs", P6, "한 계단씩, 까닭이 생기면 올라가요")
ST = [("한 덩어리", "main.py 하나로 시작해요", "3강", CLI), ("안에서 나누기", "파일로 경계를 그어 봐요", "11강", CLI), ("작업자 떼기", "무거운 일만 밖에서 해요", "18, 22강", PUR), ("그 부분만 서버로", "까닭이 생긴 것 하나만 떼요", "오늘", SRV)]
for k, (h_, t_, w_, c_) in enumerate(ST):
    x, y = 96 + k * 438, 560 - k * 104
    o.append(f'<div{rise(1 + k // 2)} style="position:absolute;left:{x}px;top:{y}px;width:414px;height:{800 - y}px;box-sizing:border-box;border:4px solid {c_};border-radius:16px;background:#FFFFFF"></div>')
    o.append(say(x + 26, y + 26, h_, c_, 37, 370, 1 + k // 2, 900)); o.append(say(x + 26, y + 88, t_, INK, 29, 370, 1 + k // 2, 400)); o.append(say(x + 26, 742, w_, SUB, 27, 370, 1 + k // 2, 400))
o.append(note_box(96, 220, 1180, "우리 문구는 " + b("셋째 계단", PUR) + "이면 충분해요. 오늘 만든 shop-msa는 배우려고 해 본 것이고, 앞으로도 " + m("~/shop-api", CLI) + "를 이어 써요.", PUR, 3, 36))
o.append(caption(850, "안에서 잘 나눠 둔 코드가 나중에 떼기도 쉬워요", 4, size=42))
d.save("stairs", o, "처음부터 넷째 계단에서 시작하는 팀이 많이 힘들어해요. 아직 무엇이 중요한지 모르는데 경계부터 정하니까요. 한 덩어리로 시작해서, 파일로 나눠 보고, 무거운 일을 작업자로 떼고, 그래도 까닭이 남으면 그 부분만 떼요. 한꺼번에 다 나누지 않고 하나만 떼요. 오늘 사진을 떼기 쉬웠던 것도 21강에서 photos.py에 따로 모아 둔 덕분이에요. 안에서 엉켜 있는 코드는 밖으로 떼어도 엉켜 있어요. 25강부터도 shop-api를 이어 써요.")

o = d.page("real", P6, "사실은 이미 나눠 쓰고 있었어요")
for k, (h_, t_, w_, c_) in enumerate((("배송비 서버", "배송 회사가 만든 서버에 물었어요", "15강", OR), ("메일 보내기", "영수증 메일은 메일 회사가 보내요", "18강", OR), ("Redis", "기억하기와 줄 세우기를 맡겼어요", "17, 18강", RED), ("모델 서버", "Ollama는 GPU를 쓰는 따로 켠 서버예요. 뒤의 과목에서 만나요", "로컬 LLM", PUR))):
    y = 200 + k * 124
    o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:{y}px;width:10px;height:94px;border-radius:5px;background:{c_}"></div>')
    o.append(say(140, y + 22, h_, c_, 38, order=1, weight=900)); o.append(say(480, y + 26, t_, INK, 33, 1100, 1, 400)); o.append(say(1600, y + 28, w_, SUB, 29, 224, 1, 400, "right"))
o.append(note_box(96, 730, 1728, "남이 잘 만들어 둔 서버를 쓰는 것이 " + b("가장 싸게 나누는 방법", SRV) + "이에요. 만들고 지켜보는 일은 그쪽이 해요.", SRV, 2, 37))
o.append(say(96, 850, "들으면 알아듣기만 하면 되는 이름", SUB, 30, order=3)); o.append(say(96, 900, "쿠버네티스: 서버 수십 개를 켜고 지켜보기   ·   Kafka: 서버끼리 소식 주고받기   ·   사가: 반만 된 일 되돌리기", INK, 32, 1728, 3, 400))
d.save("real", o, "서버를 나눈다는 말이 멀게 느껴지지만 우리는 이미 여러 서버에 일을 맡겨 왔어요. 배송비, 메일, Redis, 데이터베이스가 모두 따로 켜져 있고 API나 접속 주소로 부탁해요. 그때 배운 timeout과 못 받았을 때의 답이 오늘 그대로 쓰였어요. 뒤에 배울 로컬 LLM도 모델을 따로 켠 서버에 물어요. GPU가 필요하고 켜는 데 오래 걸리니 떼어 둘 까닭이 뚜렷해요. 아래 이름들은 서버가 수십 개인 회사가 쓰는 도구예요. 지금 배울 필요는 없어요. 면접이나 글에서 만나면 무슨 문제를 푸는 것인지만 떠올려요.")

d.trouble([("Connection refused, 8001", "photo-api가 안 켜졌어요", "apps/photo-api에서 --port 8001로 켜기"), ("address already in use", "두 앱을 같은 포트로 켰어요", "하나에 --port 8001 적기"), ("401 다시 로그인해 주세요 (올릴 때)", "토큰이 없거나 오래됐어요", "다시 로그인해 BOSS 채우기"), ("503 쇼핑몰 서버에 물어볼 수 없어요", "shop-api가 꺼졌어요", "SHOP_URL과 8000번 확인하기"),
           ("/board의 photoIds가 늘 비어요", "못 받아서 빈 목록을 줬어요", "서버 기록의 WARNING 줄 보기"), ("502 Bad Gateway", "nginx 뒤의 앱이 꺼졌어요", "8000번과 8001번에 바로 물어보기"), ('relation "photos" does not exist', "photo_demo에 표가 없어요", "photos.sql 넣기")],
          "서버가 둘이면 막혔을 때 어디를 볼지부터 정해야 해요. nginx에서 502가 나오면 nginx를 거치지 말고 8000번과 8001번에 바로 물어봐요. 어느 쪽이 꺼졌는지 금방 나와요. 상품 목록의 사진이 늘 비어 있다면 오류를 삼키고 빈 목록을 준 거예요. 고객에게는 좋은 답이지만 우리는 알아야 해요. 그래서 WARNING을 기록에 남겼어요.")
d.recap([("왜 나누는지 물을 때", "까닭부터", "따로 내보내기, 고장 가두기, 다른 컴퓨터", SRV),
         ("다른 서버의 목록이 필요할 때", "모아서 한 번", "GET /photos?productId=1&productId=2", CLI),
         ("상대가 꺼질 수 있을 때", "timeout과 빈 답", "timeout=0.5, except httpx2.HTTPError", OR),
         ("외래 키가 없어졌을 때", "물어보고, 견주고", "GET /products/1, orphans.py", RED),
         ("함께 저장해야 할 때", "안 나누기", "트랜잭션은 데이터베이스 하나 안에서", DB)],
        "25강에서는 화면과 API를 함께 켜고, 고객처럼 눌러 보는 테스트를 만들어요.",
        "언제 무엇을 떠올릴지 한 표에 모았어요. 해 보기는 자르는 자리를 바꿔 보는 거예요. 사진 말고 주문을 떼었다면 무엇을 물어야 했을지 종이에 적어 봐요. 상품의 가격, 품절인지, 누구인지, 작업 줄, 출고 알림까지 줄줄이 나와요. 묻는 것이 많은 자리는 자를 자리가 아니에요. 끝나면 ~/shop-msa는 남겨 두고, 다음 강의는 ~/shop-api에서 이어 가요.")
d.cheatsheet("백엔드를 쪼갤까 말까", ("말", SRV, [("모놀리스", "한 프로그램으로 켜는 백엔드"), ("MSA", "일 하나씩 맡은 작은 서버로 나누기"), ("모노레포", "코드를 레포 하나에 모으기"), ("API 게이트웨이", "문 앞에서 길을 나눠 주는 서버"), ("작업 공간", "uv.lock 하나를 함께 쓰는 앱들"), ("사가", "반만 된 일을 되돌리는 방법")]),
             ("코드와 명령", CLI, [("uv sync --all-packages", "모든 앱의 패키지 깔기"), ("fastapi run --port 8001", "둘째 앱 켜기"), ("product_id = ANY(%s)", "목록 안에 있는 것 찾기"), ("httpx2.Client(timeout=0.5)", "0.5초만 기다리기"), ("pg_dump -t photos", "표 하나를 글로 뽑기"), ('paths: ["apps/…/**"]', "그 폴더가 바뀔 때만")]),
             "왼쪽은 오늘 나온 말이고 오른쪽은 코드와 명령이에요. 셋만 외운다면 모놀리스와 MSA의 뜻, 그리고 한 덩어리로 시작해 까닭이 생긴 것만 뗀다는 순서예요. 누가 MSA로 하자고 하면 지난달에 무엇 때문에 아팠는지부터 물어봐요.", kw=(300, 420))
ORDER = ["cover", "toc", "crash", "one", "solved", "ways", "def", "rules", "mono", "tree", "photoapi", "move", "menu", "who", "nginx", "join", "each", "once", "off", "safe", "orphan", "both",
         "apart", "cause", "deploy", "cafeoff", "paths", "ledger", "when", "stairs", "real", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, "사진 때문에 꺼진 상품 목록", "crash", "ways"), ("Lightbulb", SRV, "MSA가 뭔가요", "def", "tree"), ("Code", CLI, "사진 서버를 떼어 봐요", "photoapi", "nginx"),
                 ("Clock", RED, "나빠진 것 재기", "join", "both"), ("CheckCircle", SRV, "좋아진 것 재기", "apart", "paths"), ("Users", PUR, "쪼갤까 말까", "ledger", "real")],
         "사진 때문에 상품 목록까지 꺼지는 장면에서 시작해요. 2파트에서 MSA의 뜻과 약속을 봐요. 3파트에서 사진 기능을 진짜로 떼어요. 4파트에서 나빠진 것을, 5파트에서 좋아진 것을 재요. 6파트에서 언제 쪼개고 언제 안 쪼갤지 정해요. 끝에는 막힐 때 보는 표와 한 장 요약이 있어요.")
