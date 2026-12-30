"""Generates every slide of the deck "서버를 나눌지 정하기" (FastAPI 24강) and slides/deck.json.

Story: twenty photos take the product list down with them. Part 1: one server falls whole, and there are three ways to divide it. Part 2: what MSA is.
Part 3: the photo part becomes a server with a database of its own. Part 4: what got worse, measured. Part 5: what got better, measured.
Part 6: when to split, and why this shop does not.

Terminal lines, times and counts are real: tools/demo.py ran both shapes and saved tools/out/res.json.
Usage: python3 tools/gen.py slides
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from apideck import *

use(__file__)
d = Deck(sys.argv[1], "서버를 나눌지 정하기", subject="FastAPI", n=24, created="2026-12-30T12:00:00Z")
_C = C


def C(*a, **k):
    k.setdefault("path", "shop-msa")
    return _C(*a, **k)


P1, P2, P3 = "1. 사진 업로드로 함께 멈춘 상품 목록", "2. MSA의 뜻과 규칙", "3. 사진 서버 분리하기"
P4, P5, P6 = "4. 나빠진 점 측정하기", "5. 좋아진 점 측정하기", "6. 서버를 나눌지 판단하기"
REAL = " 로컬에서 실행한 결과이고, 숫자는 컴퓨터마다 달라요."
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
d.cover(["서버를", "나눌지 정하기"], ["사진 기능을 다른 서버로 분리하고", "좋아진 점과 나빠진 점을 측정해요"], art,
        "백엔드를 작은 서버 여러 개로 나누는 방식을 MSA라고 해요. 큰 회사가 쓴다는 글도 많고, 나눴다가 다시 합쳤다는 글도 많아요. 여기서는 우리 문구 API에서 사진 기능을 직접 분리하고, 분리하기 전과 후를 같은 방법으로 측정해요. 결과부터 말하면 우리 문구는 나누지 않는 편이 나아요. 끝나고 나면 그 이유를 측정한 숫자로 설명할 수 있어요.")

# ================================================================ part 1
o = d.page("crash", P1, "사진 20장에 상품 목록까지 멈췄어요")
n_, bad_ = fails("crash")
t1 = T(96, 196, 1728, [*cmd_row("crash", 0)] + [("err", l) for l in out("crash").split("\n")] + [*cmd_row("crash", 1)] + [("out", l) for l in out("crash", 1).split("\n")] + [*cmd_row("crash", 2), ("err", out("crash", 2))], 26, "21강 코드를 메모리 700MB로 실행하고", lh=1.72)
o.append(t1.html())
o += [t1.box(1, 1, f"{bad_}번 실패", RED), t1.box(2, 5, "Exited (137)", OR)]
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "사진과 상관없이 " + b("상품을 보던 고객", RED) + "도 목록을 열 수 없었어요.", RED, 1, 36))
o.append(note_box(990, yy, 834, "137은 메모리 한도를 넘겨서 " + b("강제로 종료됐다", OR) + "는 뜻이에요.", OR, 2, 36))
o.append(caption(yy + 190, "사진 기능에서 생긴 문제로 상품 목록까지 멈췄어요", 3, size=42))
d.save("crash", o, f"21강 끝의 코드를 메모리가 700MB인 컨테이너로 실행했어요. knock.py는 0.1초마다 상품 목록을 요청하면서 사진 20장을 한꺼번에 보내요. 보내자마자 서버가 꺼져서 상품 목록 요청 {n_}번 가운데 {bad_}번이 실패했어요. 저렴한 서버는 메모리가 1GB도 안 되는 것이 많아서 실제로도 생기는 일이에요. 휴대폰 사진 파일은 몇 메가바이트지만, 크기를 줄이려고 메모리에 펼치면 한 장이 수십 메가바이트를 써요. 열 장을 동시에 펼치자 700MB를 넘었어요." + REAL, part=("p1", "사진 업로드로 함께 멈춘 상품 목록"))

o = d.page("one", P1, "서버가 하나면 모든 기능이 함께 멈춰요")
o.append(f'<div style="position:absolute;left:96px;top:220px;width:1000px;height:430px;box-sizing:border-box;border:5px solid {CLI};border-radius:22px;background:#FFFFFF"></div>')
o.append(say(130, 240, "프로그램 하나가 메모리를 함께 써요", CLI, 32, weight=900))
for k, (t, c_) in enumerate((("상품", CLI), ("주문", CLI), ("로그인", CLI), ("채팅", CLI), ("리포트", CLI), ("사진", RED))):
    o.append(block(136 + (k % 3) * 312, 316 + (k // 3) * 158, 296, 136, t, c_, None if k < 5 else 1, 36))
o.append(cyl(1290, 250, 330, 200, "shop_demo", DB, "데이터베이스 하나", fs=32))
o.append(arrow(1106, 350, 1280, 350, SUB, None, 6, 20))
o.append(note_box(1160, 500, 664, b("사진", RED) + " 기능이 메모리를 다 쓰면 나머지 다섯 기능도 함께 멈춰요.", RED, 1, 34))
o.append(note_box(96, 720, 1728, "이렇게 모든 기능을 프로그램 하나로 실행하는 백엔드를 " + b("모놀리스", CLI) + "라고 해요. 지금까지 만든 shop-api도 모놀리스예요. 실제로 이 구조로 운영하는 서비스도 많아요.", CLI, 2, 36))
o.append(caption(920, "대신 실행하고 배포할 서버가 하나라서 관리하기 쉬워요", 3, size=42))
d.save("one", o, "11강에서 파일은 여러 개로 나눴지만 실행하는 프로그램은 하나예요. 모든 기능이 그 프로그램의 메모리를 함께 쓰니, 한 기능이 메모리를 다 쓰면 나머지도 같이 꺼져요. 이런 구조를 모놀리스라고 해요. 원래 돌 하나를 깎아 만든 기념비를 뜻하는 말이에요. 오래된 방식이라는 뜻으로 쓰는 글도 있지만 장점도 분명해요. 실행 명령도, 데이터베이스도, 서버 기록도 하나라서 관리하기 쉬워요. 4파트에서 서버를 나눈 뒤 무엇이 늘어나는지 재 보면 이 장점이 얼마나 큰지 알 수 있어요.")

o = d.page("solved", P1, "22강에서는 작업자로 해결했어요")
n2, bad2 = fails("solved")
t1 = T(96, 196, 1728, [*cmd_row("solved", 0)] + [("ok", l) for l in out("solved").split("\n")] + [*cmd_row("solved", 1)] + [("out", l) for l in out("solved", 1).split("\n")], 27, "22강 코드를 같은 700MB로 실행하고", lh=1.75)
o.append(t1.html())
o += [t1.box(1, 1, f"{bad2}번 실패", SRV), t1.box(1, 2, "0장 실패", SRV)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "업로드 요청은 " + b("원본만 저장하고", SRV) + " 바로 응답해요. 사진 크기는 작업자가 한 장씩 줄여요.", SRV, 2, 36))
o.append(note_box(990, yy, 834, "서버는 나누지 않았어요. 같은 코드에서 " + b("작업자만 따로", PUR) + " 실행했어요.", PUR, 3, 36))
o.append(caption(yy + 230, "상품 목록이 멈추는 문제만 해결한다면 서버를 나누지 않아도 돼요", 4, size=42))
d.save("solved", o, "22강 끝의 코드를 같은 메모리로 실행하고 똑같은 요청을 보냈어요. 상품 목록은 한 번도 실패하지 않았고 사진 20장도 모두 받았어요. 작업자는 700MB짜리 컨테이너를 하나 더 실행해서 맡겼어요. 기능 하나 때문에 서버가 멈춘다고 바로 서버를 나눌 필요는 없어요. 비용이 적게 드는 방법으로 해결되는지 먼저 확인하세요.")

o = d.page("ways", P1, "백엔드를 나누는 세 가지 방법")
o.append(table(96, 200, 1728, [("", 480), ("코드", 312), ("프로그램", 312), ("데이터베이스", 312), ("따로 배포하기", 312)],
               [["파일로 나누기 (11강)", "나눠요", "1개", "1개", "불가능"], ["작업자로 나누기 (18, 22강)", "나눠요", "2개", "1개", "어려움"], ["서버로 나누기 (24강)", "나눠요", "2개", "2개", "가능"]], 34, 130, attrs=STAGGER(1, 130),
               colors={(0, 0): CLI, (1, 0): PUR, (2, 0): SRV, (1, 2): PUR, (2, 2): SRV, (2, 3): SRV, (2, 4): SRV}))
o.append(note_box(96, 720, 830, "아래로 갈수록 " + b("더 많이 분리돼요", SRV) + ". 한쪽이 멈춰도 다른 쪽은 계속 실행돼요.", SRV, 2, 36))
o.append(note_box(990, 720, 834, "대신 " + b("다른 서버에 보내는 요청", RED) + "이 생겨요. 여기에 걸리는 시간은 4파트에서 재요.", RED, 3, 36))
o.append(caption(910, "세 번째 방법으로 여러 기능을 나눈 구조가 MSA예요", 4, size=42))
d.save("ways", o, "지금까지 백엔드를 두 번 나눴어요. 11강에서 main.py를 여러 파일로 나눴고, 18강과 22강에서 오래 걸리는 작업을 작업자에게 맡겼어요. 작업자는 따로 실행하지만 서버와 같은 코드, 같은 데이터베이스를 써요. 그래서 테이블을 바꾸면 서버와 작업자를 함께 다시 배포해야 해요. 세 번째 방법에서는 데이터베이스까지 나눠요. 사진 테이블을 바꿔도 사진 서버만 배포하면 돼요.")

# ================================================================ part 2
o = d.page("def", P2, "기능별로 작은 서버를 만들어요")
o.append(app(96, 220, 560, 190, "shop-api", CLI, "상품, 주문, 로그인, 채팅", 1)); o.append(app(1264, 220, 560, 190, "photo-api", SRV, "사진", 1))
o.append(cyl(210, 490, 330, 170, "shop_demo", DB, fs=32, attrs=rise(1))); o.append(cyl(1380, 490, 330, 170, "photo_demo", DB, fs=32, attrs=rise(1)))
o.append(arrow(376, 416, 376, 484, SUB, 1, 6, 18)); o.append(arrow(1545, 416, 1545, 484, SUB, 1, 6, 18))
o.append(arrow(666, 290, 1254, 290, OR, 2, 7, 22)); o.append(say(666, 236, "GET /photos?productId=1", OR, 30, 588, 2, align="center"))
o.append(arrow(1254, 350, 666, 350, OR, 2, 7, 22)); o.append(say(666, 366, "API로만 요청해요", OR, 30, 588, 2, align="center"))
o.append(note_box(96, 730, 1728, b("MSA", SRV) + "(마이크로서비스 아키텍처)는 백엔드를 기능별 작은 서버로 나누는 방식이에요. 서버마다 " + b("자기 데이터베이스", DB) + "를 쓰고 " + b("따로 배포", SRV) + "하며, 다른 서버의 기능은 " + b("API로만", OR) + " 요청해요.", SRV, 3, 38))
o.append(caption(930, "프런트엔드가 백엔드에 요청하듯 백엔드끼리도 HTTP로 요청해요", 4, size=40))
d.save("def", o, "MSA는 Microservices Architecture의 줄임말이에요. 여기서 서비스는 따로 실행하고 따로 배포할 수 있는 서버 하나를 뜻해요. 이번에는 사진만 분리해서 서버가 두 개예요. 큰 회사는 이런 서버를 수십 개, 수백 개씩 운영해요. 다른 서버에 요청하는 방법은 새로 배우지 않아도 돼요. 15강에서 배송비 서버에 요청한 코드와 같고, 이번에는 요청을 받는 서버도 직접 만들어요.", part=("p2", "MSA의 뜻과 규칙"))

o = d.page("rules", P2, "MSA에서 지키는 세 가지 규칙")
for k, (h_, t_, bad__, c_) in enumerate((("자기 데이터베이스만 쓰기", "photo-api는 shop_demo의 테이블을 읽지 않아요.", "직접 읽으면 상대가 열 이름을 바꿀 때 함께 오류가 나요.", DB), ("API로만 요청하기", "필요한 데이터는 HTTP로 요청하고 JSON으로 받아요.", "서로 다른 프로그램이라 파이썬 함수를 직접 호출할 수 없어요.", OR), ("따로 배포하기", "photo-api만 배포해도 shop-api는 계속 실행돼요.", "항상 같이 배포해야 한다면 서버를 나눈 의미가 없어요.", SRV))):
    y = 206 + k * 220
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:194px;box-sizing:border-box;border:3px solid {LINE};border-left:12px solid {c_};border-radius:14px;background:#FFFFFF"></div>')
    o.append(say(144, y + 66, h_, c_, 40, 560, k + 1, 900)); o.append(say(720, y + 34, t_, INK, 34, 1080, k + 1)); o.append(say(720, y + 104, bad__, SUB, 32, 1080, k + 1, 400))
o.append(caption(896, "데이터베이스를 함께 쓰면 두 서버를 따로 배포하기 어려워요", 4, size=42))
d.save("rules", o, "세 규칙은 함께 지켜야 효과가 있어요. 서버는 두 개인데 데이터베이스를 같이 쓰면, 테이블 하나를 바꿀 때마다 두 서버를 함께 고치고 함께 배포해야 해요. 관리할 서버는 두 배가 됐는데 따로 배포하는 장점은 없어요. 이런 구조를 분산 모놀리스(distributed monolith)라고 불러요. 세 번째 규칙을 지키고 있는지는 배포 기록으로 확인해요. 서버 하나만 배포한 날이 한 번도 없다면 나눈 효과를 못 보고 있는 거예요.")

o = d.page("mono", P2, "모노레포는 코드를 보관하는 방식이에요")
o.append(say(560, 206, "백엔드 서버 하나", INK, 34, 600, align="center")); o.append(say(1190, 206, "백엔드 서버 여러 개 (MSA)", SRV, 34, 634, align="center"))
for r_, (h_, cells) in enumerate((("레포 하나에\n모두 (모노레포)", (("화면과 백엔드를 한 레포에", "Next.js 폴더와 FastAPI 폴더", CLI), ("이번에 만드는 구조", "shop-msa 레포에 서버 두 개", SRV))), ("프로젝트마다\n레포 하나씩", (("23강까지의 구조", "shop-api 레포 하나, 서버 하나", CLI), ("팀마다 레포 하나씩", "팀이 여럿인 회사에서 많이 써요", SRV))))):
    y = 270 + r_ * 236
    o.append(p(f"position:absolute;left:96px;top:{y + 60}px;width:420px;font-size:34px;font-weight:700;line-height:1.4;color:{PUR if r_ == 0 else INK}", h_.replace("\n", "<br>")))
    for c, (a, z, col) in enumerate(cells):
        now = (r_, c) == (0, 1)
        o.append(f'<div{rise(1 + (c if r_ == 0 else 1 - c) + r_)} style="position:absolute;left:{560 + c * 630}px;top:{y}px;width:{600 if c == 0 else 634}px;height:210px;box-sizing:border-box;border:{5 if now else 3}px solid {col if now else LINE};border-radius:16px;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">'
                 + p(f"font-size:36px;font-weight:900;color:{col}", a) + p(f"font-size:28px;color:{SUB}", z) + "</div>")
o.append(note_box(96, 790, 830, b("모노레포", PUR) + "는 " + b("코드를 어디에 보관하는지", PUR) + "를 말해요. 여러 프로젝트를 레포 하나에 둬요.", PUR, 3, 36))
o.append(note_box(990, 790, 834, b("MSA", SRV) + "는 " + b("서버를 어떻게 나누는지", SRV) + "를 말해요. 레포가 하나여도 MSA일 수 있어요.", SRV, 3, 36))
d.save("mono", o, "모노레포와 MSA는 자주 함께 나와서 헷갈리지만 반대말도, 짝을 이루는 말도 아니에요. 모노레포는 여러 프로젝트의 코드를 레포 하나에 보관하는 방식이고, MSA는 서버를 여러 개로 나눠 실행하는 방식이에요. 그래서 표의 네 가지 조합이 모두 가능해요. 구글처럼 큰 레포 하나에 수많은 서비스의 코드를 보관하는 회사도 있어요. 이번 실습에서는 레포 하나에 서버 두 개를 둬요. 처음 나눌 때는 두 서버를 함께 고친 내용을 PR 하나로 볼 수 있어서 이 구조가 편해요.")

o = d.page("tree", P2, "레포 하나에 앱 두 개 넣기")
TREE = [("~/shop-msa", INK), ("├── pyproject.toml      apps 아래의 앱을 한데 묶어요", PUR), ("├── uv.lock             두 앱의 패키지 버전을 적어요", PUR), ("├── nginx.conf          요청을 두 서버로 나눠요", OR), ("└── apps", INK), ("    ├── shop-api        상품, 주문, 로그인 …", CLI), ("    │   ├── main.py", SUB), ("    │   └── .env        DSN은 shop_demo", SUB), ("    └── photo-api       사진", SRV), ("        ├── main.py", SUB), ("        └── .env        DSN은 photo_demo", SUB)]
o.append(f'<div style="position:absolute;left:96px;top:200px;width:1090px;height:640px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:3px solid {LINE};padding:34px 40px">' + "".join(p(f"font-family:{MONO};font-size:27px;line-height:1.93;color:{c_};white-space:pre;font-weight:{700 if c_ not in (SUB,) else 400}", e(t)) for t, c_ in TREE) + "</div>")
c1 = C(1230, 200, 594, CODE["s218/pyproject.toml"].rstrip(), "pyproject.toml", 28, lh=1.7, lang="toml")
o.append(c1.html()); o.append(c1.box(1, 1, "apps/*", PUR))
yy = c1.top + c1.h + 40
o.append(note_box(1230, yy, 594, "uv의 " + b("작업 공간", PUR) + "이에요. " + m("uv sync --all-packages", PUR) + " 한 번으로 두 앱의 패키지를 모두 설치해요.", PUR, 1, 32))
o.append(note_box(1230, yy + 240, 594, "앱마다 " + m("pyproject.toml", SRV) + "과 " + m(".env", SRV) + "를 따로 둬요. 사진 서버에는 " + b("SECRET_KEY를 적지 않아요", SRV) + ".", SRV, 2, 32))
o.append(caption(890, "코드는 레포 하나에 두고, 실행과 데이터베이스는 나눠요", 3, size=42))
d.save("tree", o, "다음 강의에서 shop-api를 이어서 쓰기 때문에, shop-msa 폴더에 복사본을 만들어 실습해요. 맨 위의 pyproject.toml은 apps 아래의 폴더가 한 묶음이라고 uv에 알려 주는 짧은 파일이에요. uv에서는 이 묶음을 workspace, 작업 공간이라고 해요. 버전을 적는 uv.lock이 하나라서 두 앱이 서로 다른 버전의 FastAPI를 쓰는 일이 없어요. 같은 폴더 안에 있어도 두 앱은 서로를 import하지 않아요. 실습에서는 두 앱이 데이터베이스 비밀번호를 같이 쓰지만, 실제 서비스에서는 앱마다 자기 데이터베이스에만 접속할 수 있는 계정을 따로 만들어요.")

# ================================================================ part 3
o = d.page("photoapi", P3, "사진 코드를 새 앱으로 옮기기")
c1 = C(96, 196, 1080, part_of(PHOTO, "@app.post(", "@app.get(").rstrip(), "photo-api › main.py", 25, lh=1.5, lang="py")
o.append(c1.html())
o += [c1.box(1, 3, "Depends(get_admin)", OR), c1.box(1, 3, "Depends(check_product)", OR)]
c2 = C(96, c1.top + c1.h + 24, 1080, "\n".join(CODE["photo-api/photos.sql"].split("\n")[:6]), "photo-api › photos.sql", 25, lh=1.5, lang="sql")
o.append(c2.html()); o.append(c2.box(2, 2, "product_id integer NOT NULL", RED))
o.append(note_box(1230, 220, 594, "함수 안쪽은 " + b("21강 코드와 같아요", SRV) + ". 사진을 줄이고, 이름을 정하고, 저장해요.", SRV, 1, 33))
o.append(note_box(1230, 400, 594, "확인하는 방법이 달라졌어요. 관리자인지, 있는 상품인지 " + b("shop-api에 요청해요", OR) + ".", OR, 1, 33))
o.append(note_box(1230, c2.top + 10, 594, m("REFERENCES products", RED) + "가 없어졌어요. " + b("products 테이블이 여기 없어서", RED) + "예요. 다른 데이터베이스의 테이블은 외래 키로 연결할 수 없어요.", RED, 2, 33))
d.save("photoapi", o, "photo-api의 main.py예요. 사진을 확인하고 줄이는 make_small은 21강과 같아서 화면에서 뺐어요. 22강의 작업 큐까지 옮기면 코드가 길어져서, 요청 안에서 바로 줄이는 21강 방식을 써요. 달라진 곳은 두 군데예요. 권한과 상품을 확인할 때 테이블을 읽지 않고 shop-api에 요청해요. 그리고 테이블을 만드는 SQL에서 products를 참조하던 외래 키를 뺐어요. 21강에서는 없는 상품의 사진을 데이터베이스가 거절했고, 상품을 삭제하면 사진도 함께 삭제했어요. 이제 두 가지 모두 코드로 처리해야 해요. status 열은 22강의 데이터를 그대로 옮기려고 남겼고, 새로 올린 사진은 항상 완료로 저장해요.", part=("p3", "사진 서버 분리하기"))

o = d.page("move", P3, "사진 테이블을 새 데이터베이스로 옮기기")
t1 = T(96, 196, 1728, [*cmd_row("move", 0), *cmd_row("move", 1)] + [("dim", l) for l in out("move", 1).split("\n")] + [*cmd_row("move", 2), ("dim", "… (일부만 보여 줘요)"), *cmd_row("move", 3)] + [("ok", l) for l in out("move", 3).split("\n")], 23, "~/shop-msa에서", lh=1.75)
o.append(t1.html())
o.append(t1.box(1, 4, "pg_dump", DB)); o.append(t1.box(2, 9, "60 |  60", SRV))
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, m("pg_dump", DB) + "로 테이블의 데이터를 텍스트로 뽑고, " + m("|", INK) + "로 이어진 psql이 새 데이터베이스에 넣어요.", DB, 1, 35))
o.append(note_box(990, yy, 834, "사진 60장의 " + b("번호도 그대로", SRV) + " 옮겼어요. 다음 사진은 61번부터 저장돼요.", SRV, 2, 35))
o.append(caption(yy + 210, "원래 테이블은 새 서버가 잘 동작하는지 확인한 다음에 삭제해요", 3, size=40))
d.save("move", o, "같은 PostgreSQL 컨테이너 안에 데이터베이스를 하나 더 만들었어요. 서버마다 자기 데이터베이스만 쓴다는 규칙을 지키면 컨테이너는 하나여도 돼요. 서비스가 커지면 그때 다른 컴퓨터로 옮겨요. pg_dump는 데이터베이스의 내용을 텍스트로 출력하는 도구이고, 백업할 때도 써요. 사진 파일이 있는 files 폴더도 복사해요. 옮기는 동안 새로 올라온 사진은 빠질 수 있으니, 실제 서비스에서는 업로드를 잠시 막고 옮겨요. 화면의 60장은 측정하려고 넣은 데이터예요. 상품을 30개로 늘리고 상품마다 사진을 두 장씩 넣었어요.")

o = d.page("menu", P3, "없는 상품의 사진도 저장돼요")
t1 = T(96, 190, 1728, [*cmd_row("nocheck", 0), ("err", out("nocheck"))], 25, "상품 확인을 뺀 코드로", lh=1.6)
o.append(t1.html()); o.append(t1.box(1, 1, '"productId":999', RED))
c1 = C(96, t1.top + t1.h + 20, 1080, part_of(PHOTO, "def ask_shop", "def get_admin").rstrip() + "\n\n" + part_of(PHOTO, "def check_product", "def make_small").rstrip(), "photo-api › main.py", 25, lh=1.33, lang="py", attrs=fade(2))
o.append(c1.html())
o += [c1.box(2, 10, 'f"/products/{product_id}"', OR), c1.box(3, 7, "503", RED)]
o.append(note_box(1230, c1.top + 2, 594, "999번 상품은 없는데, 외래 키가 없어서 " + b("그대로 저장돼요", RED) + ".", RED, 1, 33))
o.append(note_box(1230, c1.top + 142, 594, "저장하기 전에 shop-api에 " + b("그 상품이 있는지", OR) + " 확인해요.", OR, 2, 33))
o.append(note_box(1230, c1.top + 282, 594, "shop-api가 꺼져 있으면 확인할 수 없어요. " + b("503", RED) + "으로 응답해요.", RED, 3, 33))
t2 = T(96, max(c1.top + c1.h, c1.top + 400) + 20, 1728, [*cmd_row("check", 0), ("ok", out("check"))], 24, "상품을 확인하는 코드로", fade(4), lh=1.6)
o.append(t2.html())
d.save("menu", o, "사진 서버에는 상품 테이블이 없어서 999번 상품의 사진도 그대로 저장해요. 21강에서는 외래 키가 있어서 데이터베이스가 거절했어요. 이제는 shop-api에 GET /products/999를 보내고, 404가 오면 사진 서버도 404로 응답해요. 테이블을 한 번 조회하던 일이 다른 서버에 요청하는 일로 바뀌었어요. 그래서 처리할 경우가 하나 늘었어요. shop-api가 꺼져 있으면 상품이 있는지 알 수 없으니, 지금은 처리할 수 없다는 뜻의 503으로 응답해요. shop-api가 500을 보냈을 때도 503이에요. 서버 오류를 상품이 없다는 뜻으로 받아들이면 안 돼요. 확인하고 저장하는 사이에 상품이 삭제되면 이 확인만으로는 막지 못해요. 이때 남는 사진은 4파트에서 처리해요.")

o = d.page("who", P3, "관리자인지도 shop-api에 확인해요")
c1 = C(96, 200, 1728, part_of(PHOTO, "def get_admin", "def check_product").rstrip(), "photo-api › main.py", 28, lh=1.6, lang="py")
o.append(c1.html())
o += [c1.box(1, 1, '"/users/me"', OR), c1.box(1, 1, '{"Authorization": authorization}', CLI)]
yy = c1.top + c1.h + 46
o.append(table(96, yy, 1728, [("방법", 560), ("장점", 520), ("단점", 648)],
               [["shop-api에 요청하기 (24강)", "비밀 키를 공유하지 않아요", "올릴 때마다 요청이 한 번 늘어요"], ["비밀 키를 함께 쓰기", "요청하지 않고 토큰을 확인해요", "키가 두 곳에 있고, 관리자인지는 몰라요"]], 33, 104, attrs=STAGGER(2, 120), colors={(0, 0): OR, (1, 0): CLI}))
o.append(caption(yy + 340, "토큰에는 사용자 번호만 있어요. isAdmin은 users 테이블에 있어요", 3, size=40))
d.save("who", o, "사진은 관리자만 올릴 수 있어요. 사진 서버는 받은 토큰을 그대로 shop-api의 /users/me에 보내고, 응답의 isAdmin을 확인해요. 비밀 키를 photo-api에도 두면 토큰이 진짜인지는 요청하지 않고 확인할 수 있어요. 하지만 우리 토큰에는 사용자 번호만 있고, 관리자인지는 users 테이블을 봐야 알아요. 또 비밀 키가 있는 서버는 토큰을 만들 수도 있어서, 서버 하나에서 키가 유출되면 모든 서버가 위험해져요. 서비스가 많은 회사는 토큰에 권한을 넣고, 토큰을 만드는 키와 확인하는 키를 따로 써요.")

o = d.page("nginx", P3, "브라우저가 요청하는 주소는 하나예요")
c1 = C(96, 196, 1000, "\n".join(CODE["s218/nginx.conf"].split("\n")[7:18]).rstrip(), "nginx.conf 일부", 25, lh=1.45, lang="nginx")
o.append(c1.html())
o += [c1.box(1, 1, ":8000", CLI), c1.box(2, 5, ":8001", SRV), c1.box(2, 9, ":8001", SRV)]
o.append(app(1230, 200, 594, 110, "nginx :8080", OR)); o.append(app(1230, 420, 280, 130, "shop-api", CLI, ":8000", 1)); o.append(app(1544, 420, 280, 130, "photo-api", SRV, ":8001", 2))
o.append(arrow(1370, 318, 1370, 412, CLI, 1, 6, 18)); o.append(arrow(1684, 318, 1684, 412, SRV, 2, 6, 18))
o.append(say(1230, 352, "나머지", CLI, 26, 130, 1, align="right")); o.append(say(1694, 352, "사진", SRV, 26, 120, 2))
t1 = T(96, c1.top + c1.h + 24, 1728, [*cmd_row("nginx", 0), ("out", out("nginx")), *cmd_row("nginx", 1), ("out", out("nginx", 1))], 25, "", fade(3), lh=1.6)
o.append(t1.html())
o.append(caption(t1.top + t1.h + 24, "서버를 나눠도 화면 코드의 주소는 고치지 않아요", 4, size=40))
d.save("nginx", o, "Docker 과목 3강에서 쓴 nginx예요. 주소를 보고 사진 요청은 8001번으로, 나머지는 8000번으로 보내요. 물결표가 붙은 줄은 정규 표현식이에요. products 다음에 숫자가 오고 photos로 끝나는 주소를 찾아요. 화면은 8080번 주소 하나만 알면 되고, 뒤의 서버를 나누거나 합쳐도 주소를 고치지 않아요. 단, 응답의 모양도 그대로여야 해요. 우리 사진 서버는 21강 방식이라 status를 보내지 않아서, 22강의 여러 장 올리기 화면은 고쳐야 쓸 수 있어요. 이렇게 여러 서버 앞에서 요청을 나눠 보내는 서버를 API 게이트웨이라고 해요. host.docker.internal은 컨테이너 안에서 내 컴퓨터를 가리키는 이름이에요.")

# ================================================================ part 4
o = d.page("join", P4, "분리하기 전에는 SQL 한 번이면 됐어요")
c1 = C(96, 196, 1728, part_of(CODE["v/join"], "SQL = ", "~~").replace("\n\n\n", "\n\n").rstrip(), "분리 전 · board.py", 25, lh=1.4, lang="py")
o.append(c1.html()); o.append(c1.box(1, 2, "FROM photos WHERE product_id = products.id", DB))
t1 = T(96, c1.top + c1.h + 28, 1728, [*cmd_row("board", 0), ("out", out("board")[:112] + " …"), *cmd_row("join", 0), ("ok", out("join"))], 24, "", lh=1.7, attrs=fade(2))
o.append(t1.html()); o.append(t1.box(2, 3, f"{MS['join']}ms", SRV))
o.append(caption(t1.top + t1.h + 30, "상품 목록 화면에는 상품과 사진 번호가 함께 필요한데, 이제 테이블이 나뉘었어요", 3, size=38))
d.save("join", o, f"상품 목록 화면에 쓸 GET /board예요. 상품 30개와 각 상품의 사진 번호를 보내요. 테이블이 한 데이터베이스에 있을 때는 SQL 한 번으로 조회했고 {MS['join']}밀리초가 걸렸어요. ARRAY는 괄호 안의 SQL이 찾은 값을 목록 하나로 묶어요. photos 테이블을 다른 데이터베이스로 옮기면 이 SQL은 쓸 수 없어요. measure.py는 같은 주소를 50번 요청하고, 걸린 시간을 순서대로 놓았을 때 가운데 값을 출력해요.", part=("p4", "나빠진 점 측정하기"))

o = d.page("each", P4, f"상품마다 요청하면 {MS['each'] / MS['join']:.0f}배 느려요")
c1 = C(96, 196, 1100, part_of(CODE["v/each"], "def ask_photos", "~~").replace("\n\n\n", "\n\n").rstrip(), "분리 후 · 처음 작성한 board.py", 25, lh=1.5, lang="py")
o.append(c1.html())
ln = [k for k, l in enumerate(part_of(CODE["v/each"], "def ask_photos", "~~").replace("\n\n\n", "\n\n").rstrip().split("\n")) if "for product in products" in l][0]
o.append(c1.box(1, ln, "for product in products", RED)); o.append(c1.box(1, ln + 1, 'ask_photos([product["id"]])', RED))
o.append(big(1250, 210, 574, f"{MS['each']:.0f}", "ms", f"분리하기 전에는 {MS['join']}ms", RED, 1))
o.append(note_box(1250, 470, 574, "상품이 30개라 " + b("요청을 30번 보내요", RED) + ". 한 번은 4ms가 안 되지만 모이면 길어져요.", RED, 2, 33))
t1 = T(96, c1.top + c1.h + 28, 1728, [*cmd_row("each", 0), ("err", out("each"))], 26, "", lh=1.7, attrs=fade(1))
o.append(t1.html())
o.append(caption(t1.top + t1.h + 36, "두 서버가 한 컴퓨터에 있을 때 잰 값이에요. 다른 컴퓨터에 있으면 더 걸려요", 3, size=38))
ratio = MS["each"] / MS["join"]
d.save("each", o, f"가장 먼저 떠오르는 코드예요. 상품을 하나씩 꺼내면서 사진 서버에 요청해요. {MS['each']:.0f}밀리초가 걸려서 분리하기 전보다 {ratio:.0f}배쯤 느려요. 20강에서 다룬 N+1 문제와 같아요. 20강에서는 데이터베이스에 SQL을 여러 번 보냈고, 여기서는 다른 서버에 HTTP 요청을 여러 번 보내요. 상품이 300개로 늘면 1초가 넘어요. 함수를 호출하던 코드가 네트워크 요청으로 바뀌면, 반복문 안에 들어 있는지부터 확인하세요.")

o = d.page("once", P4, "상품 번호를 모아 한 번에 요청하기")
ONCE_ = part_of(CODE["v/once"], "    found = defaultdict", None).rstrip()
c1 = C(96, 196, 1728, ONCE_, "board.py", 25, lh=1.45, lang="py")
o.append(c1.html()); o.append(c1.box(1, 1, '[product["id"] for product in products]', SRV))
c2 = C(96, c1.top + c1.h + 24, 1728, part_of(PHOTO, '@app.get("/photos")', '@app.get("/photos/{').rstrip(), "photo-api › main.py", 24, lh=1.4, lang="py", attrs=fade(2))
o.append(c2.html()); o.append(c2.box(2, 4, "ANY(%s)", DB))
yy = c2.top + c2.h + 34
mx = MS["each"]
for k, (n, key, c_) in enumerate((("SQL 한 번 (분리 전)", "join", CLI), ("상품마다 요청", "each", RED), ("모아서 한 번에 요청", "once", SRV))):
    y = yy + k * 60
    o.append(say(96, y + 6, n, INK, 30, 400, 3)); o.append(f'<div{fade(3)} style="position:absolute;left:500px;top:{y}px;width:{max(10, MS[key] / mx * 1100):.0f}px;height:48px;border-radius:8px;background:{c_}"></div>')
    o.append(say(520 + max(10, MS[key] / mx * 1100), y + 5, f"{MS[key]}ms", c_, 32, order=3, weight=900))
o.append(caption(yy + 190, "한 번으로 모아도 분리하기 전보다는 두 배 걸려요", 4, size=38))
d.save("once", o, f"상품 번호를 모아서 한 번에 요청해요. 주소는 /photos?productId=1&productId=2처럼 돼요. 사진 서버는 번호 여러 개를 받고, SQL의 ANY로 그 번호에 맞는 사진을 찾아요. 응답을 받으면 상품 번호별로 사진을 나눠요. defaultdict(list)는 처음 나온 번호를 꺼낼 때 빈 목록을 만들어 주는 딕셔너리예요. 데이터베이스가 하던 일을 파이썬 코드로 하는 셈이에요. 걸린 시간은 {MS['once']}밀리초로 줄었어요. 그래도 다른 서버에 한 번은 요청해야 해서 분리하기 전의 {MS['join']}밀리초보다는 느려요. 한 번에 보내는 번호는 500개까지로 제한했으니, 상품이 더 많으면 나눠서 요청해요.")

o = d.page("off", P4, "사진 서버가 꺼지면 상품 화면도 오류가 나요")
rl = [l for l in out("off").split("\n") if l.strip()]
t1 = T(96, 196, 1728, [*cmd_row("off", 0), ("err", rl[0]), ("dim", "… (헤더는 뺐어요)"), ("err", rl[-1])], 28, "photo-api를 종료하고", lh=1.75)
o.append(t1.html()); o.append(t1.box(1, 1, "500 Internal Server Error", RED))
yy = t1.top + t1.h + 90
o.append(app(96, yy, 380, 150, "shop-api", CLI, "실행 중")); o.append(app(840, yy, 380, 150, "photo-api", SRV, "종료됨", off=True))
o.append(arrow(490, yy + 75, 826, yy + 75, RED, 1, 7, 22, dash=True)); o.append(say(490, yy + 20, "연결 실패", RED, 28, 336, 1, align="center"))
o.append(note_box(1280, yy - 6, 544, "상품 이름은 shop-api에 다 있는데, " + b("사진 번호를 못 받아서", RED) + " 화면 전체가 오류예요.", RED, 2, 33))
o.append(caption(yy + 290, "요청이 실패했을 때의 코드가 없으면 서버를 나눠도 함께 멈춰요", 3, size=42))
d.save("off", o, "사진 서버를 종료하고 상품 화면을 열었더니 500이 나와요. 한쪽이 꺼져도 다른 쪽은 계속 쓰려고 서버를 나눴는데, 지금은 둘 중 하나만 꺼져도 오류가 나요. 서버가 둘이면 고장 날 곳도 두 곳이라, 그대로 두면 하나일 때보다 멈출 가능성이 커져요. 상대 서버가 꺼졌을 때 어떻게 응답할지 코드로 정해야 해요. 화면에서는 응답의 헤더를 뺐어요.")

o = d.page("safe", P4, "사진을 못 받아도 상품은 보여 주기")
BOARD_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "131-fastapi-first", "tools", "shop-api-steps", "s218", "apps", "shop-api", "board.py"), encoding="utf-8").read()
c1 = C(96, 196, 1080, [l for l in BOARD_.split("\n") if l.startswith("photo_api")][0] + "\n\n" + part_of(BOARD_, "def ask_photos", "@router").rstrip(), "board.py", 25, lh=1.42, lang="py")
o.append(c1.html())
o += [c1.box(1, 0, "timeout=0.5", OR), c1.box(2, 6, "except httpx2.HTTPError", SRV), c1.box(2, 8, "return []", SRV)]
o.append(note_box(1230, 206, 594, b("0.5초", OR) + "까지만 기다려요. 정하지 않으면 5초를 기다려요.", OR, 1, 33))
o.append(note_box(1230, 370, 594, "요청이 실패하면 " + b("기록만 남기고", SRV) + " 빈 목록을 반환해요. 고객은 상품을 볼 수 있어요.", SRV, 2, 33))
c5, s5 = out("slow", 1).split(); c0, s0 = out("slow", 0).split()
t1 = T(96, c1.top + c1.h + 28, 1728, [*cmd_row("safe", 0), ("ok", out("safe")[:104] + " …")], 24, "사진 서버를 종료하고", fade(2), lh=1.7)
o.append(t1.html())
yy = t1.top + t1.h + 24
o.append(table(96, yy, 1728, [("사진 서버가 응답하지 않을 때", 700), ("응답", 300), ("걸린 시간", 728)], [["고치기 전", c5, f"{float(s5[:-1]):.1f}초"], ["고친 뒤", f"{c0}, 사진만 빠져요", f"{float(s0[:-1]):.1f}초"]], 31, 74, attrs=fade(3), colors={(0, 1): RED, (0, 2): RED, (1, 1): SRV, (1, 2): SRV}))
d.save("safe", o, f"15강에서 배송비 서버에 요청할 때와 같은 방법이에요. 기다리는 시간을 제한하고, 실패하면 사진 없이 응답해요. 서버가 꺼졌을 때보다 멈췄을 때가 더 문제예요. 연결은 되는데 응답이 없어서 제한 시간까지 기다려야 해요. httpx2는 시간을 정하지 않으면 5초를 기다려요. 19강에서 데이터베이스를 쓰는 요청을 동시에 열 개까지만 처리하게 했으니, 열 개가 모두 사진 서버를 기다리면 다른 주소도 응답하지 못해요. 제한 시간을 정하자 {float(s5[:-1]):.1f}초 뒤에 500을 받던 화면이 {float(s0[:-1]):.1f}초 뒤에 사진만 빠진 채로 나왔어요. 사진은 빠져도 되지만 결제 금액은 빈칸으로 두고 넘어가면 안 돼요. 어떤 데이터를 빼도 되는지는 미리 정해 둬요.")

o = d.page("orphan", P4, "상품을 삭제해도 사진은 남아요")
rl = [l for l in out("orphan").split("\n") if l.strip()]
t1 = T(96, 196, 1728, [*cmd_row("orphan", 0), ("out", rl[0]), ("dim", "… (헤더는 뺐어요)"), *cmd_row("orphan", 1), ("err", out("orphan", 1))], 27, "젤펜세트를 삭제하고, photo-api 폴더에서 남은 사진을 찾으면", lh=1.75)
o.append(t1.html()); o.append(t1.box(1, 4, re.search(r"상품이 없는 것 \d+장", out("orphan", 1))[0], RED))
yy = t1.top + t1.h + 90
o.append(note_box(96, yy, 830, "분리 전에는 " + m("ON DELETE CASCADE", DB) + "가 사진도 함께 삭제했어요. 이제는 " + b("데이터베이스가 서로 달라요", RED) + ".", RED, 1, 36))
o.append(note_box(990, yy, 834, "두 서버의 목록을 비교해서 " + b("상품이 없는 사진", SRV) + "을 찾는 프로그램을 가끔 실행해요. 21강의 sweep.py와 같은 방식이에요.", SRV, 2, 36))
o.append(caption(yy + 240, "외래 키가 하던 일을 따로 만든 프로그램으로 해요", 3, size=42))
d.save("orphan", o, "관리자로 젤펜세트를 등록하고 사진을 두 장 올린 다음 상품을 삭제했어요. 상품은 삭제됐지만 사진 서버에는 두 장이 그대로 있어요. orphans.py는 shop-api에서 상품 목록을 받아 와서, 상품이 없는 사진의 번호만 출력하고 삭제하지는 않아요. 상품 목록을 잘못 받은 날에 바로 삭제하면 멀쩡한 사진까지 지워지기 때문이에요. 규모가 큰 서비스에서는 상품을 삭제할 때 큐에 메시지를 넣고, 사진 서버가 그 메시지를 받아서 삭제하기도 해요.")

o = d.page("both", P4, "두 서버의 작업은 함께 취소되지 않아요")
o.append(say(96, 200, "분리 전", CLI, 36, weight=900)); o.append(say(990, 200, "분리 후", SRV, 36, weight=900))
o.append(f'<div style="position:absolute;left:96px;top:262px;width:800px;height:310px;box-sizing:border-box;border:4px solid {CLI};border-radius:18px;background:#FFFFFF"></div>')
o.append(say(130, 282, "트랜잭션 하나", CLI, 30))
o.append(block(136, 350, 340, 100, "상품 삭제", CLI, None, 32)); o.append(block(516, 350, 340, 100, "사진 삭제", CLI, None, 32))
o.append(say(130, 486, "하나가 실패하면 둘 다 취소돼요", SRV, 31, order=1))
o.append(f'<div style="position:absolute;left:990px;top:262px;width:390px;height:310px;box-sizing:border-box;border:4px solid {CLI};border-radius:18px;background:#FFFFFF"></div>'); o.append(f'<div style="position:absolute;left:1434px;top:262px;width:390px;height:310px;box-sizing:border-box;border:4px solid {SRV};border-radius:18px;background:#FFFFFF"></div>')
o.append(say(1016, 282, "shop-api", CLI, 30)); o.append(say(1460, 282, "photo-api", SRV, 30))
o.append(block(1020, 350, 330, 100, "상품 삭제 ✓", CLI, 1, 32)); o.append(block(1464, 350, 330, 100, "사진 삭제 ✕", RED, 2, 32))
o.append(say(1016, 486, "이미 저장했어요", CLI, 28, order=1)); o.append(say(1460, 486, "꺼져 있었어요", RED, 28, order=2))
o.append(note_box(96, 630, 830, "8강의 트랜잭션은 " + b("데이터베이스 하나 안에서만", CLI) + " 적용돼요. 두 데이터베이스는 묶지 못해요.", CLI, 2, 36))
o.append(note_box(990, 630, 834, "일부만 끝난 작업을 " + b("다시 하거나 취소하는 코드", RED) + "를 직접 작성해요. 그 코드도 실패할 수 있어요.", RED, 3, 36))
o.append(caption(830, "함께 저장하거나 함께 취소해야 하는 데이터는 한 서버에 둬요", 4, size=42))
o.append(say(96, 910, "주문과 결제 금액, 주문과 재고가 그런 데이터예요", SUB, 34, 1728, 4, 400))
d.save("both", o, "서버를 나눌 때 가장 다루기 어려운 문제예요. 한 데이터베이스에서는 여러 SQL을 트랜잭션으로 묶어서 모두 저장하거나 모두 취소했어요. 데이터베이스가 둘이면 이렇게 묶을 수 없어요. 상품을 이미 삭제했는데 사진 서버가 꺼져 있으면 사진만 남아요. 사진이 남는 것은 나중에 정리해도 되지만, 주문은 저장됐는데 재고가 줄지 않거나 결제는 됐는데 주문이 없으면 고객이 피해를 봐요. 이럴 때 이미 끝난 작업을 거꾸로 취소하는 코드를 작성하는 방법을 사가라고 해요. 여기서는 이름만 알아 두세요. 함께 저장해야 하는 데이터는 처음부터 한 서버에 두는 편이 훨씬 쉬워요.")

# ================================================================ part 5
o = d.page("apart", P5, "사진 서버가 꺼져도 상품 목록은 열려요")
n5, b5 = fails("apart"); ph5, pb5 = fails("apart", 0, "사진")
t1 = T(96, 196, 1728, [*cmd_row("apart", 0), ("ok", out("apart").split("\n")[0]), ("err", out("apart").split("\n")[1]), *cmd_row("apart", 1)] + [("out", l) for l in out("apart", 1).split("\n")] + [*cmd_row("apart", 2), ("ok", out("apart", 2) + " …")], 25, "photo-api만 700MB로 실행하고 같은 요청을 보내면", lh=1.72)
o.append(t1.html())
o += [t1.box(1, 1, f"{b5}번 실패", SRV), t1.box(2, 5, re.search(r"Exited \(137\)", out("apart", 1))[0], RED)]
yy = t1.top + t1.h + 46
o.append(note_box(96, yy, 830, "분리 전에는 상품 목록이 " + b(f"{bad_}번", RED) + " 실패했어요. 분리 후에는 " + b(f"{b5}번", SRV) + "이에요.", SRV, 1, 36))
o.append(note_box(990, yy, 834, "사진 서버는 " + b("이번에도 꺼졌어요", RED) + ". 상품 목록에 번지지 않았을 뿐, 원인은 그대로예요.", RED, 2, 36))
o.append(caption(yy + 200, "서버를 나누면 한 기능의 장애가 다른 기능으로 번지지 않아요", 3, size=42))
d.save("apart", o, f"처음에 했던 측정을 다시 했어요. 사진 20장을 한꺼번에 보내니 사진 서버는 이번에도 메모리를 넘겨 꺼졌어요. 하지만 상품 목록 요청 {n5}번은 모두 성공했어요. knock.py가 요청하는 GET /products는 사진 서버를 쓰지 않으니 서버를 나눈 것만으로 영향을 받지 않아요. 사진 번호를 함께 보내는 GET /board는 달라요. 사진을 못 받으면 빈 목록을 반환하도록 고쳐 뒀기 때문에 사진만 빠진 채로 열렸어요. 꺼진 컨테이너는 도커의 --restart 옵션으로 다시 시작하게 할 수 있지만, 20장이 다시 오면 또 꺼져요. 원인은 다음 장에서 고쳐요.", part=("p5", "좋아진 점 측정하기"))

o = d.page("cause", P5, "꺼지는 원인은 따로 고쳐야 해요")
pool_ = [l for l in PHOTO.split("\n") if l.startswith("pool = ")][0]
c1 = C(96, 200, 1728, pool_ + "\n" + [l for l in CODE["v/three"].split("\n") if l.startswith("pool = ")][0], "photo-api › main.py, 위는 고치기 전, 아래는 고친 뒤", 25, lh=1.6, lang="py")
o.append(c1.html()); o.append(c1.box(1, 0, "max_size=10", RED)); o.append(c1.box(2, 1, "min_size=1, max_size=3", SRV))
t1 = T(96, c1.top + c1.h + 30, 1728, [*cmd_row("three", 0)] + [("ok", l) for l in out("three").split("\n")] + [*cmd_row("three", 1)] + [("out", l) for l in out("three", 1).split("\n")], 25, "고친 코드로, 같은 700MB에서", fade(2), lh=1.6)
o.append(t1.html()); o.append(t1.box(3, 2, re.search(r"\d+장 실패", out("three"))[0], SRV))
yy = t1.top + t1.h + 46
o.append(note_box(96, yy, 830, "사진 한 장을 처리하는 동안 연결을 하나 써요. 연결이 열 개라 " + b("열 장을 동시에", RED) + " 펼쳤어요.", RED, 1, 35))
o.append(note_box(990, yy, 834, "연결을 세 개로 줄이면 " + b("세 장씩 처리해요", SRV) + ". 같은 메모리로 스무 장을 모두 받았어요.", SRV, 3, 35))
o.append(caption(yy + 180, "장애가 번지는 문제와 장애의 원인은 따로 해결해요", 4, size=42))
d.save("cause", o, "사진 서버가 꺼진 원인은 큰 사진을 한꺼번에 너무 많이 펼친 거예요. 사진 하나를 처리하는 동안 데이터베이스 연결을 하나 쓰니까, 연결 수만큼 사진을 동시에 처리해요. 연결을 열 개에서 세 개로 줄이자 같은 메모리로 20장을 모두 받았어요. 나머지 사진은 연결이 빌 때까지 기다려요. min_size는 처음부터 열어 두는 연결 수예요. 적지 않으면 기본값 4가 max_size 3보다 커서 오류가 나기 때문에 함께 적었어요. 서버가 하나였다면 이 숫자를 줄일 때 상품 목록이 쓸 연결도 같이 줄어요. 서버를 나누면 사진 서버의 숫자만 바꿀 수 있어요. 나누지 않는다면 22강처럼 작업자가 한 장씩 처리하게 하면 돼요.")

o = d.page("deploy", P5, "사진만 배포하면 상품 목록은 멈추지 않아요")
a1, z1 = fails("deploy_one"); a2, z2 = fails("deploy_apart")
t1 = T(96, 196, 1728, [("dim", "서버 하나: 요청을 보내는 동안 docker restart shop"), *cmd_row("deploy_one", 0), ("err", out("deploy_one")), ("dim", "분리 후: 요청을 보내는 동안 docker restart photo"), *cmd_row("deploy_apart", 0), ("ok", out("deploy_apart"))], 28, "10초 동안 상품 목록 요청하기", lh=1.75)
o.append(t1.html())
o += [t1.box(1, 2, f"{z1}번 실패", RED), t1.box(2, 5, f"{z2}번 실패", SRV)]
yy = t1.top + t1.h + 56
o.append(note_box(96, yy, 830, "서버가 하나면 사진 코드만 고쳐도 " + b("전체를 다시 시작해요", RED) + ". 1초쯤 응답하지 못했어요.", RED, 1, 36))
o.append(note_box(990, yy, 834, "서버를 나누면 사진 팀은 " + b("사진 서버만 배포해요", SRV) + ". 주문 팀과 배포 시간을 맞추지 않아도 돼요.", SRV, 2, 36))
o.append(caption(yy + 230, "규모가 큰 회사는 주로 팀마다 따로 배포하려고 서버를 나눠요", 3, size=42))
d.save("deploy", o, f"새 이미지로 배포하는 순간을 컨테이너 재시작으로 재현했어요. 0.1초마다 상품 목록을 요청하면서 중간에 컨테이너를 다시 시작했어요. 서버가 하나일 때는 {a1}번 가운데 {z1}번이 실패했고, 나눈 뒤에는 사진 서버를 다시 시작하는 동안에도 상품 목록이 한 번도 실패하지 않았어요. 서버가 하나여도 새 서버를 먼저 실행하고 이전 서버를 종료하면 끊기지 않게 배포할 수 있어요. 그래서 큰 회사에서는 끊김보다 배포 순서를 기다리는 시간이 더 큰 문제예요. 개발자 백 명이 서버 하나를 고치면, 배포할 때마다 다른 팀의 코드가 준비됐는지 확인해야 해요. 서버를 나누면 팀마다 필요할 때 배포해요.")

o = d.page("cafeoff", P5, "shop-api가 꺼지면 사진 조회만 돼요")
o.append(app(96, 220, 520, 160, "shop-api", CLI, "종료됨", off=True)); o.append(app(1304, 220, 520, 160, "photo-api", SRV, "실행 중"))
o.append(arrow(1290, 300, 630, 300, RED, 2, 7, 22, dash=True)); o.append(say(630, 236, "GET /users/me 요청 실패", RED, 30, 660, 2, align="center"))
t1 = T(96, 430, 1728, [*cmd_row("shop_off", 0), ("ok", out("shop_off")[:92] + " …"), *cmd_row("shop_off", 1), ("err", out("shop_off", 1))], 26, "shop-api를 종료하고", fade(1), lh=1.75)
o.append(t1.html()); o.append(t1.box(2, 3, "쇼핑몰 서버에 물어볼 수 없어요", RED))
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, b("사진 조회", SRV) + "는 다른 서버가 필요 없어서 계속 돼요.", SRV, 1, 36))
o.append(note_box(990, yy, 834, b("사진 업로드", RED) + "는 shop-api에서 확인해야 해서 함께 멈춰요.", RED, 2, 36))
o.append(caption(yy + 170, "서로 보내는 요청이 적은 기능을 분리해야 해요", 3, size=42))
d.save("cafeoff", o, "반대로 shop-api를 종료했어요. 사진 목록은 그대로 나오지만 사진 업로드는 503이에요. 관리자인지, 있는 상품인지 확인할 서버가 꺼졌기 때문이에요. 서버를 나눠도 요청을 주고받는 기능은 서로 영향을 받아요. 그래서 어디서 나눌지 정할 때는 기능의 크기보다 요청이 얼마나 오가는지를 봐요. 주문과 상품을 나누면 주문을 받을 때마다 가격을 요청해야 해요. 사진은 올릴 때만 확인 요청을 보내니 비교적 나누기 좋은 기능이에요.")

o = d.page("paths", P5, "고친 앱만 테스트하고 배포하기")
c1 = C(96, 200, 1000, CODE["v/paths"].rstrip(), ".github/workflows/photo-api.yml 앞부분", 28, lh=1.6, lang="yml")
o.append(c1.html()); o.append(c1.box(1, 4, '"apps/photo-api/**"', SRV)); o.append(c1.box(2, 5, '"uv.lock"', PUR))
o.append(note_box(1150, 220, 674, b("사진 폴더", SRV) + "가 바뀐 PR에서만 실행돼요. shop-api의 테스트 59개는 기다리지 않아요.", SRV, 1, 34))
o.append(note_box(1150, 420, 674, "패키지 버전은 함께 쓰니 " + m("uv.lock", PUR) + "이 바뀌면 두 앱을 모두 테스트해요.", PUR, 2, 34))
yy = max(c1.top + c1.h, 640) + 50
o.append(note_box(96, yy, 830, "대신 워크플로와 이미지가 " + b("앱마다 하나씩", OR) + " 있어야 해서 관리할 파일이 두 배예요.", OR, 3, 36))
o.append(note_box(990, yy, 834, "두 앱을 " + b("함께 실행하는 테스트", RED) + "는 아직 없어요. 따로 만들어야 해요.", RED, 3, 36))
o.append(caption(yy + 210, "각 앱의 테스트를 통과해도 함께 실행하면 오류가 날 수 있어요", 4, size=42))
d.save("paths", o, "23강의 워크플로를 앱마다 하나씩 만들어요. paths에는 어떤 파일이 바뀐 PR에서 실행할지 적어요. 사진 서버만 고치면 사진 테스트 일곱 개만 실행해서 금방 끝나요. 주의할 점이 하나 있어요. main 규칙에서 이 확인을 필수로 지정하면, 워크플로를 건너뛴 PR은 확인을 계속 기다리느라 병합할 수 없어요. 이럴 때는 paths로 건너뛰지 말고, 항상 실행하되 할 일이 없으면 바로 끝나게 해요. 그리고 두 앱의 테스트는 상대 서버를 가짜로 바꿔서 실행해요. photo-api가 productId의 이름을 바꿔도 shop-api의 테스트는 통과해요. 두 서버를 실제로 함께 실행하는 테스트가 필요하면 25강에서 배우는 방법을 써요.")

# ================================================================ part 6
o = d.page("ledger", P6, "분리 전과 후의 측정 결과")
o.append(table(96, 192, 1728, [("", 560), ("서버 하나", 520), ("사진 서버 분리", 648)],
               [["사진 20장을 올릴 때 상품 목록", f"{n_}번 가운데 {bad_}번 실패", f"{b5}번 실패"], ["사진 코드를 배포할 때 상품 목록", f"{a1}번 가운데 {z1}번 실패", f"{z2}번 실패"], ["사진 번호까지 보여 주는 화면", f"{MS['join']}ms", f"{MS['once']}ms (모으기 전에는 {MS['each']:.0f}ms)"], ["상품을 삭제할 때 사진", "함께 삭제돼요", "남아요. 찾는 프로그램이 필요해요"], ["있는 상품인지, 관리자인지 확인", "테이블을 한 번 조회해요", "다른 서버에 요청해요. 꺼지면 503"], ["관리할 대상", "서버 1개, DB 1개", "서버 2개, DB 2개, nginx"]], 31, 104, attrs=STAGGER(1, 90),
               colors={(0, 1): RED, (0, 2): SRV, (1, 1): RED, (1, 2): SRV, (2, 1): SRV, (2, 2): RED, (3, 1): SRV, (3, 2): RED, (4, 1): SRV, (4, 2): RED, (5, 1): SRV, (5, 2): RED}))
o.append(caption(926, "두 가지는 좋아지고 네 가지는 나빠졌어요. 우리에게 급한 문제가 어느 쪽인지 따져 봐요", 2, size=38))
d.save("ledger", o, "위의 두 줄이 좋아진 점이에요. 사진 서버의 장애가 상품 목록으로 번지지 않고, 사진만 따로 배포할 수 있어요. 아래 네 줄은 나빠진 점이에요. 조회가 느려졌고, 두 데이터베이스의 내용이 어긋날 수 있고, 다른 서버에 확인할 일이 생겼고, 관리할 서버가 늘었어요. 우리 문구에서는 첫 번째 문제를 22강의 작업자로 이미 해결했어요. 개발자가 한두 명이라 배포를 기다릴 일도 거의 없어요. 그래서 지금 서버를 나누면 나빠지는 점만 남아요. 반대로 팀이 여럿이고 하루에 수십 번 배포하는 회사라면 배포가 자유로워지는 장점이 네 가지 단점보다 클 수 있어요.", part=("p6", "서버를 나눌지 판단하기"))

o = d.page("when", P6, "분리를 검토할 때와 미룰 때")
YES = [("팀이 여럿이라 서로 기다릴 때", "배포 날짜를 맞추려고 회의를 해요"), ("기능마다 필요한 컴퓨터가 다를 때", "사진은 메모리, 모델은 GPU가 필요해요"), ("한 기능에만 요청이 몰릴 때", "그 기능의 서버만 늘리면 돼요"), ("꺼지면 안 되는 기능이 있을 때", "메모리를 많이 쓰는 작업을 결제와 분리해요")]
NO = [("혼자 또는 작은 팀이 개발할 때", "기다릴 팀은 없고 관리할 서버만 늘어요"), ("어디서 나눌지 아직 모를 때", "잘못 나누면 매번 두 서버를 함께 고쳐요"), ("항상 함께 저장해야 할 때", "주문과 재고가 그런 데이터예요"), ("응답이 느려서 나누려고 할 때", "나눠 보내기, 인덱스, 작업자를 먼저 써요")]
for k, (h_, c_, rs) in enumerate((("분리를 검토해요", SRV, YES), ("아직 분리하지 않아요", RED, NO))):
    x = 96 + k * 884
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x}px;top:196px;width:844px;height:680px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF"></div>')
    o.append(say(x + 36, 218, h_, c_, 38, order=1 + k, weight=900))
    for j, (a, z) in enumerate(rs):
        o.append(say(x + 36, 300 + j * 140, a, INK, 35, 780, 1 + k)); o.append(say(x + 36, 354 + j * 140, z, SUB, 30, 780, 1 + k, 400))
o.append(caption(912, "큰 회사가 쓴다는 것만으로는 이유가 되지 않아요", 3, size=42))
d.save("when", o, "왼쪽에 하나라도 뚜렷하게 해당하면 분리를 검토해요. 지난달에 실제로 그 문제를 겪었는지로 판단하면 돼요. 오른쪽에 해당하면 아직 나누지 않는 편이 나아요. 특히 어디서 나눌지 모르는 상태로 나누면 되돌리기 어려워요. 서버 하나 안에서 파일을 잘못 나눴다면 코드만 옮기면 되지만, 서버를 잘못 나눴다면 데이터까지 다시 옮겨야 해요. 느려서 나누는 것도 대부분 효과가 없어요. 20강에서는 주문을 스무 건씩 나눠 보내서 2.9초를 15밀리초로 줄였고, 서버는 하나 그대로였어요. 서버를 나누면 요청을 주고받는 시간이 오히려 더해져요.")

o = d.page("stairs", P6, "한 단계씩 나누기")
ST = [("서버 하나", "main.py 하나로 시작해요", "3강", CLI), ("파일 나누기", "기능별로 파일을 나눠요", "11강", CLI), ("작업자 분리", "무거운 작업만 맡겨요", "18, 22강", PUR), ("서버 분리", "이유가 있는 기능만 나눠요", "24강", SRV)]
for k, (h_, t_, w_, c_) in enumerate(ST):
    x, y = 96 + k * 438, 560 - k * 104
    o.append(f'<div{rise(1 + k // 2)} style="position:absolute;left:{x}px;top:{y}px;width:414px;height:{800 - y}px;box-sizing:border-box;border:4px solid {c_};border-radius:16px;background:#FFFFFF"></div>')
    o.append(say(x + 26, y + 26, h_, c_, 37, 370, 1 + k // 2, 900)); o.append(say(x + 26, y + 88, t_, INK, 29, 370, 1 + k // 2, 400)); o.append(say(x + 26, 742, w_, SUB, 27, 370, 1 + k // 2, 400))
o.append(note_box(96, 220, 1180, "우리 문구는 " + b("세 번째 단계", PUR) + "로 충분해요. shop-msa는 연습용이고, 25강부터는 다시 " + m("~/shop-api", CLI) + "를 이어서 써요.", PUR, 3, 36))
o.append(caption(850, "기능별로 나눠 둔 코드는 나중에 서버로 분리하기도 쉬워요", 4, size=42))
d.save("stairs", o, "처음부터 네 번째 단계로 시작하면 어려움을 많이 겪어요. 서비스가 어떻게 바뀔지 모르는 상태에서 어디서 나눌지부터 정해야 하니까요. 서버 하나로 시작해서 파일을 나누고, 무거운 작업을 작업자로 옮기고, 그래도 분리할 이유가 있는 기능만 서버로 만들어요. 이때도 한꺼번에 나누지 않고 하나씩 분리해요. 사진 기능을 비교적 쉽게 분리한 것도 21강에서 코드를 photos.py에 따로 모아 뒀기 때문이에요. 한 서버 안에서 서로 얽혀 있는 코드는 서버를 나눠도 얽혀 있어요. 25강부터는 다시 shop-api를 이어서 써요.")

o = d.page("real", P6, "이미 다른 서버에 맡기고 있는 일")
for k, (h_, t_, w_, c_) in enumerate((("배송비 서버", "택배사 서버에 배송비를 요청했어요", "15강", OR), ("메일 발송", "영수증 메일은 메일 회사의 서버가 보내요", "18강", OR), ("Redis", "캐시와 작업 큐를 저장해요", "17, 18강", RED), ("모델 서버", "Ollama는 GPU를 쓰는 모델 서버예요. 뒤의 과목에서 사용해요", "로컬 LLM", PUR))):
    y = 200 + k * 124
    o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:{y}px;width:10px;height:94px;border-radius:5px;background:{c_}"></div>')
    o.append(say(140, y + 22, h_, c_, 38, order=1, weight=900)); o.append(say(480, y + 26, t_, INK, 33, 1100, 1, 400)); o.append(say(1600, y + 28, w_, SUB, 29, 224, 1, 400, "right"))
o.append(note_box(96, 730, 1728, "이미 있는 서버나 서비스를 쓰면 " + b("직접 만들고 고치는 일", SRV) + "이 줄어요. 새 서버를 만들기 전에 먼저 찾아봐요.", SRV, 2, 37))
o.append(say(96, 850, "뜻만 알아 두면 되는 용어", SUB, 30, order=3)); o.append(say(96, 900, "쿠버네티스: 많은 서버를 실행하고 관리하기   ·   Kafka: 서버끼리 메시지 주고받기   ·   사가: 끝난 작업 취소하기", INK, 32, 1728, 3, 400))
d.save("real", o, "이번에 사진 서버를 처음 나눴지만, 다른 서버에 일을 맡기는 것은 처음이 아니에요. 배송비, 메일, Redis, 데이터베이스는 모두 따로 실행하는 서버이고, API나 접속 주소로 요청했어요. 15강에서 쓴 timeout과 요청이 실패했을 때의 응답도 이번에 그대로 썼어요. 뒤에서 배울 로컬 LLM도 모델을 실행하는 서버에 요청해요. GPU가 필요하고 시작하는 데 오래 걸려서 따로 분리할 이유가 분명해요. 아래 용어는 서버가 수십 개인 회사가 쓰는 도구와 방법이에요. 지금 배우지 않아도 되고, 어떤 문제를 해결하는지만 알아 두면 돼요.")

d.trouble([("Connection refused, 8001", "photo-api가 실행되지 않았어요", "apps/photo-api에서 --port 8001로 실행하기"), ("address already in use", "두 앱이 같은 포트를 써요", "사진 서버에 --port 8001 적기"), ("401 다시 로그인해 주세요 (올릴 때)", "토큰이 없거나 만료됐어요", "다시 로그인하고 BOSS 바꾸기"), ("503 쇼핑몰 서버에 물어볼 수 없어요", "shop-api가 꺼졌어요", "SHOP_URL과 8000번 확인하기"),
           ("/board의 photoIds가 늘 비어 있어요", "사진을 못 받아 빈 목록을 반환했어요", "서버 기록의 WARNING 확인하기"), ("502 Bad Gateway", "nginx가 연결할 서버가 꺼졌어요", "8000번과 8001번에 직접 요청하기"), ('relation "photos" does not exist', "photo_demo에 테이블이 없어요", "photos.sql 실행하기")],
          "서버가 둘이면 어느 쪽 문제인지부터 찾아야 해요. nginx에서 502가 나오면 nginx를 거치지 말고 8000번과 8001번에 직접 요청해서 꺼진 서버를 찾아요. 상품 목록의 사진이 늘 비어 있다면 사진 서버에 보낸 요청이 실패해서 빈 목록을 반환한 거예요. 고객 화면에는 오류가 보이지 않으니 개발자는 서버 기록으로 알아야 해요. 그래서 WARNING을 남겼어요.")
d.recap([("서버를 나눌지 정할 때", "이유 확인하기", "따로 배포, 장애 분리, 다른 컴퓨터", SRV),
         ("다른 서버에서 목록을 받을 때", "모아서 한 번에", "GET /photos?productId=1&productId=2", CLI),
         ("상대 서버가 꺼질 수 있을 때", "timeout과 빈 목록", "timeout=0.5, except httpx2.HTTPError", OR),
         ("외래 키를 쓸 수 없을 때", "요청으로 확인하고 비교하기", "GET /products/1, orphans.py", RED),
         ("함께 저장해야 할 때", "한 서버에 두기", "트랜잭션은 데이터베이스 하나에만 적용", DB)],
        "25강에서는 화면과 API를 함께 실행하고, 브라우저로 주문까지 해 보는 테스트를 만들어요.",
        "배운 내용을 언제 쓰는지 표로 모았어요. 마지막 실습에서는 사진 말고 주문을 분리했다면 어떤 요청이 필요할지 적어 봐요. 상품의 가격, 품절 여부, 주문한 사용자, 작업 큐, 출고 알림이 모두 필요해요. 요청이 이렇게 많이 오가는 기능은 분리하기에 알맞지 않아요. 실습이 끝나면 ~/shop-msa는 그대로 두고, 다음 강의는 ~/shop-api에서 이어서 해요.")
d.cheatsheet("서버를 나눌지 정하기", ("용어", SRV, [("모놀리스", "모든 기능을 프로그램 하나로 실행하는 백엔드"), ("MSA", "백엔드를 기능별 작은 서버로 나누는 방식"), ("모노레포", "여러 프로젝트의 코드를 레포 하나에 두기"), ("API 게이트웨이", "요청을 알맞은 서버로 나눠 보내는 서버"), ("작업 공간", "uv.lock 하나를 함께 쓰는 앱들"), ("사가", "이미 끝난 작업을 거꾸로 취소하는 방법")]),
             ("코드와 명령", CLI, [("uv sync --all-packages", "모든 앱의 패키지 설치하기"), ("fastapi run --port 8001", "사진 서버를 8001번으로 실행하기"), ("product_id = ANY(%s)", "목록에 있는 번호의 행 찾기"), ("httpx2.Client(timeout=0.5)", "0.5초까지만 기다리기"), ("pg_dump -t photos", "테이블 하나를 텍스트로 출력하기"), ('paths: ["apps/…/**"]', "그 폴더가 바뀔 때만 실행하기")]),
             "왼쪽은 이번에 나온 용어이고 오른쪽은 코드와 명령이에요. 모놀리스와 MSA의 뜻, 그리고 서버 하나로 시작해서 이유가 있는 기능만 분리한다는 순서를 기억하세요. 회사에서 MSA로 바꾸자는 의견이 나오면, 최근에 어떤 문제를 겪었고 서버를 나눠야만 해결되는지부터 확인해요.", kw=(300, 420))
ORDER = ["cover", "toc", "crash", "one", "solved", "ways", "def", "rules", "mono", "tree", "photoapi", "move", "menu", "who", "nginx", "join", "each", "once", "off", "safe", "orphan", "both",
         "apart", "cause", "deploy", "cafeoff", "paths", "ledger", "when", "stairs", "real", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, "사진 업로드로 함께 멈춘 상품 목록", "crash", "ways"), ("Lightbulb", SRV, "MSA의 뜻과 규칙", "def", "tree"), ("Code", CLI, "사진 서버 분리하기", "photoapi", "nginx"),
                 ("Clock", RED, "나빠진 점 측정하기", "join", "both"), ("CheckCircle", SRV, "좋아진 점 측정하기", "apart", "paths"), ("Users", PUR, "서버를 나눌지 판단하기", "ledger", "real")],
         "1파트에서는 사진을 올리다가 상품 목록까지 멈추는 장면을 확인해요. 2파트에서 MSA의 뜻과 규칙을 배우고, 3파트에서 사진 기능을 별도 서버로 분리해요. 4파트에서는 나빠진 점을, 5파트에서는 좋아진 점을 측정해요. 6파트에서는 측정 결과로 서버를 나눌 때와 나누지 않을 때를 정해요. 마지막에 오류 해결 표와 한 장 요약이 있어요.")
