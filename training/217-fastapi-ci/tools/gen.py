"""Generates every slide of the deck "테스트부터 배포까지 자동으로" (FastAPI 23강) and slides/deck.json.

Story: a tidy-looking merge shows customers each other's orders. The tests knew, nobody ran them. Part 1: the merge. Part 2: tell an empty computer
what to do. Part 3: what that computer lacks, one failure at a time. Part 4: a red X that blocks the merge. Part 5: an image only after green.
Part 6: pull it here, go back one version, and what cannot go back.

Terminal lines, step times and messages are real: tools/demo.py ran the workflow file in act and saved tools/out/res.json. GitHub pages are drawings.
Usage: python3 tools/gen.py slides
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from apideck import *

use(__file__)
d = Deck(sys.argv[1], "테스트부터 배포까지 자동으로", subject="FastAPI", n=23, created="2026-12-30T10:00:00Z")
GH = "#24292F"
YML = CODE["s217/.github/workflows/test.yml"]
CI = FACTS["ci"]
P1, P2, P3 = "1. 테스트 없이 병합한 PR", "2. 워크플로 파일 작성하기", "3. 러너에 테스트 환경 만들기"
P4, P5, P6 = "4. 실패한 PR의 병합 막기", "5. 통과한 코드로 이미지 만들기", "6. 이미지 실행하고 되돌리기"
REALN = " 워크플로를 실행한 화면은 모두 같은 파일을 내 컴퓨터에서 act로 실행한 결과이고, GitHub에서 직접 실행한 것은 아니에요. act는 GitHub Actions 워크플로를 내 컴퓨터에서 실행하는 프로그램이에요."
DRAWN = " GitHub 화면은 알아보기 쉽게 다시 그린 그림이라 버튼 이름과 위치가 실제와 조금 달라요."
SHA = FACTS["sha"][0]
S7 = SHA[:7]


def log(name, job="test", k=-1):
    return [s for s in CI[name]["steps"] if s["job"] == job][k]["log"]


def seg(start, end=None):
    ls = YML.split("\n")
    a = next(k for k, l in enumerate(ls) if l.startswith(start))
    z = next((k for k, l in enumerate(ls) if k > a and end and l.startswith(end)), len(ls))
    return "\n".join(ls[a:z]).rstrip()


def window(x, y, w, h, url, order=None):
    return (f'<div{rise(order) if order else ""} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border:3px solid {LINE};border-radius:18px;background:#FFFFFF;overflow:hidden">'
            f'<div style="height:56px;background:#E8E5DC;display:flex;align-items:center;padding:0 24px;font-family:{MONO};font-size:22px;color:{INK}">{e(url)}</div></div>')


def dot(x, y, ok, order=None, r=17):
    c_, t = (GR, "✓") if ok else (RED, "✕")
    return (f'<div{fade(order) if order else ""} style="position:absolute;left:{x}px;top:{y}px;width:{r * 2}px;height:{r * 2}px;border-radius:50%;background:{c_};display:flex;align-items:center;justify-content:center">'
            + p(f"font-size:{r * 1.1:.0f}px;font-weight:900;color:#FFFFFF", t) + "</div>")


def btn(x, y, w, t, color, fg="#FFFFFF", order=None, h=64):
    return f'<div{fade(order) if order else ""} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:10px;background:{color};display:flex;align-items:center;justify-content:center">' + p(f"font-size:27px;font-weight:700;color:{fg}", t) + "</div>"


NAMES = {"actions/checkout@v7": "코드 받기", "uv --version": "uv 준비", "uv sync --locked": "uv sync", "테이블 만들기": "테이블 만들기", "uv run pytest -q": "uv run pytest"}


def jobsteps(name, x, y, w, lh=62, order=1, job="test"):
    """The steps of a run with their results, as GitHub lists them."""
    o, k = [], 0
    for s in CI[name]["steps"]:
        if s["job"] != job or s["ok"] is None:
            continue
        n = NAMES.get(s["name"], "비밀 키 만들기" if "SECRET_KEY" in s["name"] else s["name"])
        o.append(dot(x, y + k * lh, s["ok"], order)); o.append(say(x + 54, y + k * lh - 1, n, INK if s["ok"] else RED, 28, order=order))
        o.append(p(f"position:absolute;left:{x + w - 120}px;top:{y + k * lh}px;width:120px;text-align:right;font-size:26px;color:{SUB}", f"{s['sec']:.0f}초" if s["sec"] >= 1 else "1초 안", fade(order)))
        k += 1
    return o, y + k * lh


# ---------------------------------------------------------------- cover
art = []
for k, (t, c_, ok) in enumerate((("테스트", GR, True), ("이미지", GR, True), ("배포", GR, True))):
    art.append(f'<div{rise(2 + k)} style="position:absolute;left:1040px;top:{300 + k * 170}px;width:640px;height:130px;box-sizing:border-box;border-radius:16px;background:#2A3342;border:2px solid #475164"></div>')
    art.append(dot(1076, 300 + k * 170 + 38, ok, 2 + k, 27)); art.append(say(1160, 300 + k * 170 + 40, t, "#F6F5F1", 40, order=2 + k))
d.cover(["테스트부터", "배포까지 자동으로"], ["PR마다 GitHub가 테스트를 실행하고", "통과한 코드만 이미지로 만들어요"], art,
        "쇼핑몰 API에 테스트가 66개 있어도 실행하지 않고 병합하면 오류를 찾지 못해요. 오늘은 레포에 파일 하나를 추가해서 PR을 올릴 때마다 GitHub가 테스트를 실행하게 해요. 실패한 PR은 병합하지 못하게 막고, 통과해서 병합된 코드는 Docker 이미지로 만들어요. 마지막에는 그 이미지를 받아 실행하고, 문제가 생겼을 때 이전 이미지로 되돌려요. 22강 끝의 ~/shop-api에서 이어서 해요.")

# ================================================================ part 1
o = d.page("tidy", P1, "비슷한 조회 코드를 하나로 합친 PR이 올라왔어요")
NEW = part_of(CODE["v/orders_bad"], "def read_orders", "@router").split("\n")
OLDL = ['    if user["isAdmin"]:', '        sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"', "        return conn.execute(sql, (before, limit)).fetchall()",
        '    sql = f"{LINES} WHERE orders.user_id = %s AND orders.id < %s ORDER BY orders.id DESC LIMIT %s"', '    return conn.execute(sql, (user["id"], before, limit)).fetchall()']
NEWL = ['    sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"', "    return conn.execute(sql, (before, limit)).fetchall()"]
assert all(l in part_of(CODE["v/orders_bad"], "def read_orders", "@router") for l in NEWL)
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:476px;box-sizing:border-box;border:3px solid {LINE};border-radius:16px;background:#FFFFFF;overflow:hidden"></div>')
o.append(say(130, 216, "중복된 주문 조회 코드 정리", GH, 36, weight=900)); o.append(say(700, 222, "orders.py   +2 −5", SUB, 27, mono=True, weight=400))
for k, (l, c_, bg, od) in enumerate([(l, "#82071E", "#FFEBE9", 1) for l in OLDL] + [(l, "#116329", "#DAFBE1", 2) for l in NEWL]):
    o.append(f'<div{fade(od)} style="position:absolute;left:99px;top:{292 + k * 51}px;width:1722px;height:51px;background:{bg};display:flex;align-items:center;padding:0 28px;box-sizing:border-box">' + p(f"font-family:{MONO};font-size:24px;color:{c_};white-space:pre", e(("− " if od == 1 else "+ ") + l)) + "</div>")
o.append(note_box(96, 710, 830, "“관리자 조회와 고객 조회가 비슷해서 하나로 합쳤어요. " + b("실행해 봤어요", CLI) + ".”", CLI, 3, 36))
o.append(note_box(990, 710, 834, "다섯 줄이 두 줄로 줄었어요. 리뷰한 사람도 " + b("바로 승인했어요", SRV) + ".", SRV, 3, 36))
o.append(caption(880, "지운 다섯 줄에서 꼭 필요한 조건 하나를 찾아보세요", 4, size=42))
d.save("tidy", o, "동료가 올린 PR이에요. 빨간 줄은 지운 코드이고 초록 줄은 새로 쓴 코드예요. 원래는 관리자에게 모든 주문을, 고객에게는 자기 주문만 보여 줬는데, 두 코드가 비슷해 보여서 하나로 합쳤어요. 동료는 관리자로 로그인해서 목록이 나오는 것만 확인했어요. 리뷰한 사람은 짧아진 코드만 보고 승인했고, 테스트는 둘 다 실행하지 않았어요. 찾아야 할 조건은 WHERE의 orders.user_id예요. 이 조건이 사라져서 고객에게도 모든 주문이 나와요." + DRAWN, part=("p1", "테스트 없이 병합한 PR"))

o = d.page("leak", P1, "한 건만 주문한 고객에게 세 건이 보여요")
import json as _j
got = _j.loads(out("leak"))
t1 = T(96, 196, 1728, [("cmd", 'curl localhost:8000/orders -H "Authorization: Bearer $CUSTOMER"')] + [("ok" if g["id"] == 1 else "err", " " + _j.dumps(g, ensure_ascii=False)) for g in got], 29, "고객 haneul의 주문 목록", lh=1.8)
o.append(t1.html())
o.append(t1.box(1, 1, f'"id": {got[0]["id"]}', RED)); o.append(t1.box(1, 2, f'"id": {got[1]["id"]}', RED))
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "haneul이 주문한 것은 " + b("1번", SRV) + " 하나예요. 2번과 3번은 " + b("다른 사람", RED) + "의 주문이에요.", RED, 1, 37))
o.append(note_box(990, yy, 834, "오류 없이 200으로 응답했어요. 서버 로그만 봐서는 " + b("문제를 알 수 없어요", OR) + ".", OR, 2, 37))
o.append(caption(yy + 230, "고객이 문의하기 전까지는 발견하기 어려워요", 3, size=42))
d.save("leak", o, "병합된 코드로 서버를 실행하고, 고객으로 로그인해서 주문 목록을 조회했어요. 다른 사람의 주문까지 나와요. 목록에 이름이나 주소까지 있었다면 개인정보 유출 사고가 됐을 거예요. 서버는 200으로 응답했기 때문에 오류 알림도 오지 않아요. 동료가 이 문제를 몰랐던 이유는 관리자로 확인했기 때문이에요. 관리자에게는 모든 주문이 나오는 것이 정상이에요. 화면에는 응답을 주문마다 한 줄씩 나눠 적었어요. 이 덱의 출력은 모두 실제로 실행한 결과예요.")

o = d.page("knew", P1, "이 오류를 찾는 테스트가 이미 있었어요")
fl = [l for l in out("local_bad").split("\n") if l.startswith("FAILED")]
t1 = T(96, 196, 1728, [("cmd", "uv run pytest -q"), ("dim", "… (가운데 생략)")] + [("err", l) for l in fl] + [("err", re.search(r"\d+ failed.*", out("local_bad"))[0])], 30, "병합한 코드에서 테스트 실행하기", lh=1.75)
o.append(t1.html())
o.append(t1.box(1, 3, "test_pages_hold_only_my_orders", OR))
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "13강과 20강에서 만든 테스트 두 개가 " + b("실패해요", SRV) + ". 15초 안에 찾을 수 있던 오류예요.", SRV, 1, 37))
o.append(note_box(990, yy, 834, "“실행해 봤어요”만으로는 " + b("무엇을 확인했는지", RED) + " 알 수 없어요. 급하면 테스트를 빠뜨리기도 해요.", RED, 2, 37))
o.append(caption(yy + 230, "PR을 올리면 GitHub가 테스트를 자동으로 실행하게 해요", 3, size=42))
d.save("knew", o, "같은 코드로 테스트를 실행하면 두 개가 실패해요. 12강에서 테스트를 배운 뒤로 고객에게 자기 주문만 보이는지 확인하는 테스트를 만들어 뒀어요. 필요한 테스트는 있었지만 병합하기 전에 실행한 사람이 없었어요. 테스트를 실행하자고 문서에 적어 둬도 급할 때는 잊기 쉬우니, PR을 올리면 자동으로 실행되게 만들어요.")

o = d.page("map", P1, "PR을 올린 뒤 배포할 때까지의 순서")
BX = [("PR 올리기", CLI, "사람"), ("테스트", SRV, "GitHub"), ("병합", CLI, "사람"), ("이미지 만들기", SRV, "GitHub"), ("받아서 실행", PUR, "사람")]
for k, (n, c_, who) in enumerate(BX):
    x = 96 + k * 356
    o.append(f'<div{rise(1 + (k > 1) + (k > 3))} style="position:absolute;left:{x}px;top:300px;width:300px;height:190px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">'
             + p(f"font-size:37px;font-weight:900;color:{c_}", n) + p(f"font-size:27px;color:{SUB}", who) + "</div>")
    if k < 4:
        o.append(arrow(x + 304, 395, x + 350, 395, SUB, 1 + (k > 0) + (k > 2), 6, 18))
o.append(f'<div{fade(2)} style="position:absolute;left:452px;top:520px;width:300px;text-align:center"></div>')
o.append(note_box(452, 540, 640, "테스트가 실패하면 " + b("병합할 수 없어요", RED) + ".", RED, 2, 34))
o.append(note_box(96, 720, 830, b("CI", SRV) + "는 코드를 합칠 때마다 자동으로 테스트하는 방식이에요. 2~4파트에서 만들어요.", SRV, 3, 36))
o.append(note_box(990, 720, 834, b("CD", PUR) + "는 통과한 코드를 언제든 배포할 수 있게 자동으로 준비하는 방식이에요. 5~6파트에서 만들어요.", PUR, 3, 36))
d.save("map", o, "오늘 만들 흐름이에요. 사람은 PR을 올리고 병합 버튼을 누르고, 테스트와 이미지 만들기는 GitHub가 해요. CI는 Continuous Integration(지속적 통합)의 줄임말로, 여러 사람의 코드를 자주 합치고, 합칠 때마다 자동으로 테스트하는 방식이에요. CD는 Continuous Delivery(지속적 제공)의 줄임말로, 통과한 코드를 언제든 배포할 수 있게 준비해 두는 방식이에요. 테스트와 이미지 만들기를 자동으로 실행하는 GitHub의 기능이 GitHub Actions예요. 공개 레포에서는 GitHub가 제공하는 기본 서버를 무료로 써요.")

# ================================================================ part 2
o = d.page("file", P2, "언제, 어디서, 무엇을 실행할지 파일에 적어요")
FIRST = CODE["v/first.yml"].rstrip()
c1 = C(96, 190, 900, FIRST, ".github/workflows/test.yml", 27, lh=1.52, lang="yml")
o.append(c1.html())
sp, last_ = lspots(c1, [("on:", 4, CLI), ("jobs:", 3, SRV), ("    steps:", 5, PUR)])
o += sp
o.append(note_box(1060, 250, 764, b("on", CLI) + ": 언제 실행할지 정해요. PR에 커밋이 올라올 때와 main에 병합될 때예요", CLI, 1, 33))
o.append(note_box(1060, 430, 764, b("runs-on", SRV) + ": 어디서 실행할지 정해요. GitHub가 새로 만드는 리눅스 서버이고, 러너라고 불러요", SRV, 2, 33))
o.append(note_box(1060, 600, 764, b("steps", PUR) + ": 할 일을 차례로 적어요. 하나라도 실패하면 거기서 멈춰요", PUR, 3, 33))
o.append(caption(c1.top + c1.h + 34, "파일은 .github/workflows 폴더에 둬요. 다른 폴더에 두면 GitHub가 실행하지 않아요", last_, size=38))
d.save("file", o, "레포의 .github/workflows 폴더에 yml 파일을 추가하면 GitHub가 그 내용대로 작업을 실행해요. 이런 파일을 워크플로라고 해요. 들여쓰기로 구조를 나타내는 YAML 형식이고, Docker 과목 2강의 compose.yml도 같은 형식이에요. on의 pull_request는 PR을 열 때와 그 뒤에 커밋을 추가할 때마다 실행하라는 뜻이에요. permissions에는 이 워크플로가 레포를 읽기만 하도록 적었어요. jobs 아래에는 작업을 적고, runs-on으로 작업을 실행할 서버를 골라요. 이 서버를 러너라고 하는데, GitHub가 작업마다 새로 만들고 끝나면 없애요. 그래서 지난번에 설치한 패키지나 만들어 둔 테이블이 남아 있지 않아요. 이 파일에는 아직 빠진 설정이 있어서, 3파트에서 하나씩 추가해요.", part=("p2", "워크플로 파일 작성하기"))

o = d.page("steps", P2, "공개된 액션은 uses로, 내 명령은 run으로 적어요")
c1 = C(96, 200, 1000, "\n".join(FIRST.split("\n")[-4:]), "test.yml의 steps 아래", 32, lh=1.9, lang="yml")
o.append(c1.html())
o += [c1.box(1, 0, "actions/checkout@v7", CLI), c1.box(2, 1, "astral-sh/setup-uv@v10.4.0", OR), c1.box(3, 2, "--locked", SRV)]
o.append(note_box(1160, 214, 664, "러너에는 " + b("우리 코드가 없어요", CLI) + ". 레포의 코드부터 받아요.", CLI, 1, 33))
o.append(note_box(1160, 350, 664, "@ 뒤는 " + b("버전", OR) + "이에요. 적어 두면 새 버전이 나와도 정한 버전을 계속 써요.", OR, 2, 33))
yy = c1.top + c1.h + 60
o.append(note_box(96, yy, 830, m("uv.lock", SRV) + "에 적힌 버전 그대로 설치해요. 그래야 내 컴퓨터와 같은 조건에서 테스트해요.", SRV, 3, 35))
o.append(note_box(990, yy, 834, "액션은 다른 사람이 만든 코드예요. 내 레포에서 실행되니 " + b("널리 쓰는 것만", RED) + " 골라 써요.", RED, 4, 35))
o.append(caption(yy + 220, "run에는 내 컴퓨터의 터미널에서 실행하던 명령을 그대로 적어요", 5, size=40))
d.save("steps", o, "steps에는 할 일을 차례로 적어요. uses에는 액션을 적어요. 액션은 누구나 가져다 쓰도록 공개한 작업이에요. checkout은 이 레포의 코드를 받아 오고, setup-uv는 uv를 설치해요. run에는 터미널에서 실행하는 명령을 그대로 적어요. @ 뒤의 버전은 꼭 적으세요. 적지 않으면 사용법이 바뀐 새 버전이 갑자기 실행돼서 어제까지 되던 워크플로가 실패하기도 해요. checkout은 v7처럼 앞 번호만 적어도 되지만, setup-uv에는 v10이라는 이름이 없어서 v10.4.0까지 적어야 해요. --locked는 uv.lock과 pyproject.toml이 맞지 않을 때 uv.lock을 고치지 않고 오류를 내는 옵션이에요.")

o = d.page("first", P2, "첫 실행은 설정 값이 없어서 실패해요")
os_, yy = jobsteps("first", 130, 300, 560)
o.append(window(96, 196, 660, 440, "PR › Checks › test")); o += os_
fl_ = log("first")
t1 = T(800, 196, 1024, [("cmd", "uv run pytest -q"), ("dim", "… (생략)"), ("err", [l for l in fl_ if "ValidationError" in l][0].replace("E   pydantic_core._pydantic_core.", "")), ("err", "dsn"), ("err", "  Field required"), ("err", "secret_key"), ("err", "  Field required")], 29, "실패한 단계의 로그", fade(1), lh=1.7)
o.append(t1.html())
o += [t1.box(2, 3, "dsn", OR), t1.box(2, 5, "secret_key", OR)]
o.append(note_box(96, 690, 1728, "내 컴퓨터에서 통과한 테스트가 러너에서는 실패했어요. " + b(".env", OR) + "는 11강에서 레포에 올리지 않기로 한 파일이라 러너에도 없어요.", OR, 2, 37))
o.append(caption(850, "로그에 나온 dsn과 secret_key가 러너에 추가할 설정 값이에요", 3, size=42))
d.save("first", o, "왼쪽은 PR에서 볼 수 있는 단계 목록이고, 오른쪽은 실패한 단계를 눌렀을 때 나오는 로그예요. 코드를 받고 패키지를 설치하는 단계는 성공했지만, pytest는 시작하자마자 설정 값이 없다는 오류를 내고 멈췄어요. settings.py에서 dsn과 secret_key를 꼭 있어야 하는 값으로 정해 뒀기 때문이에요. 오류 줄에서 앞의 긴 모듈 이름과 가운데는 생략했어요." + REALN)

o = d.page("missing", P2, "내 컴퓨터에는 있고 러너에는 없는 네 가지")
o.append(table(96, 196, 1728, [("테스트에 필요한 것", 460), ("내 컴퓨터", 560), ("러너", 330), ("추가하는 방법", 378)],
               [["접속 주소, 비밀 키", ".env 파일", "없어요", "env와 명령 한 줄"], ["PostgreSQL", "my-pg 컨테이너", "없어요", "services"], ["Redis", "my-redis 컨테이너", "없어요", "services"], ["테이블과 상품 네 개", "강의마다 실행한 SQL 파일", "없어요", "psql 명령"]], 35, 124, attrs=STAGGER(1, 110),
               colors={**{(k, 2): RED for k in range(4)}, **{(k, 3): SRV for k in range(4)}}))
o.append(note_box(96, 850, 1728, "새 동료의 컴퓨터에서 앱을 처음 실행할 때도 이 네 가지가 필요해요. 워크플로 파일에 적어 두면 " + b("파일만 보고", SRV) + " 준비할 수 있어요.", SRV, 2, 37))
d.save("missing", o, "강의를 따라오면서 내 컴퓨터에 하나씩 준비해 둔 것들이에요. 러너는 레포에 있는 파일만 받으니 이 네 가지가 없어요. 3파트에서 PostgreSQL과 Redis를 실행하고, 테이블을 만들고, 마지막에 비밀 키를 만들어요. 워크플로를 완성하면 우리 앱에 필요한 설정이 파일 하나에 모여요. 나중에 필요한 설정이 늘었는데 이 파일을 고치지 않으면, 다음 PR의 테스트가 실패해서 바로 알게 돼요.")

# ================================================================ part 3
o = d.page("services", P3, "services에 PostgreSQL과 Redis를 적어요")
c1 = C(96, 190, 1130, re.sub(r"options: .*", "options: …", seg("    services:", "    env:")), "test.yml, runs-on 아래", 28, lh=1.55, lang="yml")
o.append(c1.html())
sp, last_ = lspots(c1, [("        image: postgres:18", 5, DB), ("      redis:", 3, RED)])
o += sp
o.append(note_box(1280, 220, 544, "8강의 " + m("docker run", DB) + "과 같은 설정이에요. 이미지, 환경 변수, 포트를 적어요.", DB, 1, 32))
o.append(note_box(1280, 470, 544, "17강의 " + b("my-redis", RED) + "와 같아요. 비밀번호를 정하지 않아서 짧아요.", RED, 2, 32))
c2 = C(96, c1.top + c1.h + 30, 1728, seg("    env:\n".rstrip("\n"), "    steps:"), "test.yml, services 아래", 27, lh=1.65, lang="yml", attrs=fade(3))
o.append(c2.html())
o.append(c2.box(4, 1, "dbname=shop_test", OR))
d.save("services", o, "services에 적은 컨테이너는 테스트하는 동안 러너에서 함께 실행돼요. POSTGRES_DB를 적으면 컨테이너가 처음 시작할 때 그 이름의 데이터베이스를 만들어요. ports를 적어야 러너의 localhost로 접속할 수 있어요. options 줄은 길어서 생략했고 다음 장에서 봐요. env에는 앱이 .env에서 읽던 접속 주소를 적어요. 비밀번호가 그대로 보이지만, 이 데이터베이스는 테스트가 끝나면 사라지고 러너 밖에서 접속할 수도 없어요. PGPASSWORD는 psql이 비밀번호를 묻지 않게 하는 환경 변수예요. dbname에 shop_test를 적었으니 테스트가 다른 데이터베이스를 건드리지 않아요.", part=("p3", "러너에 테스트 환경 만들기"))

o = d.page("ready", P3, "컨테이너가 시작돼도 바로 접속되지는 않아요")
t1 = T(96, 196, 1728, [("cmd", "docker run -d … postgres:18; sleep 0.5; docker exec … psql -h localhost … -c 'SELECT 1'")] + [("err", l.strip()) for l in out("early").split("\n")], 85 / 3, "컨테이너를 시작하고 0.5초 뒤에 접속하기", lh=1.75)
o.append(t1.html())
o.append(t1.box(1, 1, "Connection refused", RED))
yy = t1.top + t1.h + 40
opt = [l for l in YML.split("\n") if "options:" in l][0]
c1 = C(96, yy, 1728, opt.strip(), "test.yml, postgres 아래", 27, lang="yml", attrs=fade(2))
o.append(c1.html())
yy = c1.top + c1.h + 60
o.append(note_box(96, yy, 830, "2초마다 " + m("pg_isready", SRV) + "로 확인하고, 접속할 수 있게 된 다음에 " + b("첫 단계를 시작해요", SRV) + ".", SRV, 2, 35))
o.append(note_box(990, yy, 834, "이 줄이 없으면 " + b("어떤 날은 통과하고 어떤 날은 실패해요", RED) + ". 코드만 봐서는 원인을 찾기 어려워요.", RED, 3, 35))
o.append(caption(yy + 220, "이유 없이 실패하는 날이 잦으면 진짜 오류도 그냥 넘기기 쉬워요", 4, size=40))
d.save("ready", o, "PostgreSQL 컨테이너를 시작하고 0.5초 뒤에 접속했더니 거절당했어요. 컨테이너는 시작됐지만 PostgreSQL은 아직 준비하는 중이었어요. 처음 실행할 때는 데이터 폴더를 만드느라 몇 초가 걸려요. 앞 단계가 오래 걸린 날은 그사이에 준비가 끝나고, 빨리 끝난 날은 접속이 거절돼요. 코드는 그대로인데 결과가 날마다 다르면 다시 실행 버튼만 누르게 되고, 그러다 진짜 오류까지 놓쳐요. health로 시작하는 옵션은 docker run에서 쓰는 것과 같아요. 요청을 받을 수 있는지 따로 확인한다는 점은 19강의 /health와 같아요. 명령에서 점 세 개로 줄인 자리에는 컨테이너 이름과 비밀번호 옵션이 있어요.")

o = d.page("sql", P3, "테이블이 없으면 66개 중 7개만 통과해요")
ns = log("no_sql")
t1 = T(96, 196, 1728, [("cmd", "uv run pytest -q"), ("err", next(l for l in ns if "UndefinedTable" in l)), ("dim", "… (생략)"), ("err", ns[-1])], 30, "SQL 파일을 실행하지 않았을 때", lh=1.7)
o.append(t1.html())
o.append(t1.box(1, 1, 'relation "users" does not exist', RED))
c1 = C(96, t1.top + t1.h + 36, 1130, seg("      - name: 테이블 만들기", "      - run: echo"), "test.yml, uv sync 다음", 20, lh=1.73, lang="yml", attrs=fade(2))
o.append(c1.html())
o.append(c1.box(3, 3, "ON_ERROR_STOP=1", OR))
o.append(note_box(1280, c1.top + 10, 544, "지금까지 쓴 SQL 파일 네 개를 " + b("배운 순서대로", DB) + " 실행해요. photos는 products가 있어야 만들어져요.", DB, 2, 32))
o.append(note_box(1280, c1.top + 230, 544, "psql은 오류가 나도 다음 줄을 실행해요. 이 옵션을 켜면 " + b("오류에서 멈춰요", OR) + ".", OR, 3, 32))
o.append(caption(960, "오류가 여러 개면 첫 오류부터 봐요. 나머지는 첫 오류 때문에 함께 날 때가 많아요", 4, size=36))
d.save("sql", o, "PostgreSQL은 실행됐지만 테이블이 하나도 없어요. users 테이블이 없어서 가입과 로그인이 실패했고, 로그인이 필요한 테스트도 모두 오류가 났어요. 오류는 많아도 원인은 테이블이 없다는 것 하나예요. for로 SQL 파일 네 개를 차례로 실행해서 테이블을 만들어요. 20강의 인덱스, 21강과 22강의 사진 테이블까지 들어 있어요. 러너에는 psql이 이미 설치돼 있어서 docker exec 없이 바로 써요. psql은 기본 설정에서 오류가 나도 다음 줄을 계속 실행하고 성공한 것으로 끝나요. ON_ERROR_STOP을 켜야 오류가 난 파일에서 이 단계가 실패해요. 앞으로 SQL 파일을 새로 만들면 이 목록에도 이름을 추가해요. 14강의 Alembic을 쓰는 팀은 이 자리에 alembic upgrade head를 적어요.")

o = d.page("key", P3, "테스트용 비밀 키는 실행할 때마다 새로 만들어요")
c1 = C(96, 200, 1728, seg("      - run: echo", "      - run: uv run"), "test.yml, pytest 앞", 30, lang="yml")
o.append(c1.html())
o += [c1.box(1, 0, "openssl rand -hex 32", SRV), c1.box(2, 0, '"$GITHUB_ENV"', CLI)]
yy = c1.top + c1.h + 50
o.append(table(96, yy, 1728, [("값", 420), ("파일에 적어도 되나요", 420), ("이유", 888)],
               [["테스트용 DB 비밀번호", "적어도 돼요", "테스트하는 동안만 쓰고, 러너 밖에서는 접속할 수 없어요"], ["테스트용 비밀 키", "새로 만들어 써요", "매번 값이 달라도 테스트 결과는 같아요"], ["실제 서비스의 비밀번호", "적지 마세요", "레포에 한 번 올리면 지워도 커밋 기록에 남아요"], ["외부 서비스의 API 키", "적지 마세요", "Settings의 Secrets에 저장하고 이름으로 불러와요"]], 32, 108, attrs=STAGGER(3, 110), colors={(0, 1): SRV, (1, 1): SRV, (2, 1): RED, (3, 1): RED}))
o.append(caption(950, "우리 테스트는 외부 서비스를 가짜로 바꿔 두어서 실제 키가 필요 없어요", 4, size=38))
d.save("key", o, "로그인 토큰에 서명할 SECRET_KEY는 13강에서 쓴 openssl 명령으로 매번 새로 만들어요. GITHUB_ENV는 다음 단계에서 쓸 환경 변수를 적는 파일이에요. 단계마다 셸이 새로 시작되기 때문에 export로 만든 변수는 다음 단계에 남지 않아요. 아래 표에는 워크플로 파일에 적어도 되는 값과 적으면 안 되는 값을 나눴어요. 우리 테스트는 택배사와 메일 회사를 가짜로 바꿔 두어서 실제 키를 하나도 쓰지 않아요. 실제 키가 필요한 작업이라면 레포 설정의 Secrets에 저장하고 secrets.이름으로 불러와요. 이 값은 로그에 별표로 가려져요.")

o = d.page("green", P3, "네 가지를 추가하니 모든 단계가 통과했어요")
o.append(window(96, 196, 900, 620, "PR › Checks › test"))
os_, yy = jobsteps("green", 140, 300, 810, lh=76)
o += os_
t1 = T(1040, 196, 784, [("cmd", "uv run pytest -q"), ("ok", log("green")[-1])], 30, "마지막 단계의 로그", fade(2))
o.append(t1.html())
o.append(note_box(1040, 400, 784, "내 컴퓨터에서와 똑같이 " + b("66 passed", SRV) + "예요. 누가 PR을 올려도 같은 조건에서 실행돼요.", SRV, 2, 36))
o.append(note_box(1040, 590, 784, "앞의 단계들은 " + b("준비", CLI) + "이고, 마지막 줄만 " + b("테스트", SRV) + "예요. 다른 프로젝트도 순서는 비슷해요.", CLI, 3, 36))
o.append(caption(870, "레포에 있는 파일만으로 앱을 실행할 수 있다는 것도 확인했어요", 4, size=40))
d.save("green", o, "네 가지를 모두 추가하니 모든 단계가 통과했어요. 단계 옆의 시간은 내 컴퓨터에서 act로 실행한 시간이에요. GitHub에서는 러너를 새로 만들고 이미지를 내려받는 시간이 더 걸려요. 테스트가 통과했으니 레포에 있는 파일만으로 앱을 실행할 수 있다는 것도 확인한 셈이에요. 누군가 새로 만든 파일을 커밋하지 않았다면 그 사람의 컴퓨터에서는 통과해도 러너에서는 실패해요.")

# ================================================================ part 4
o = d.page("red", P4, "같은 PR을 다시 올리면 실패했다고 표시돼요")
o.append(window(96, 196, 1000, 640, "github.com/haneul/shop-api/pull/12"))
o.append(say(140, 286, "중복된 주문 조회 코드 정리", GH, 38, weight=900)); o.append(say(140, 346, "minsu가 main에 병합하려고 해요", SUB, 27, weight=400))
o.append(f'<div style="position:absolute;left:140px;top:410px;width:912px;height:380px;border:2px solid {LINE};border-radius:12px;box-sizing:border-box"></div>')
o += [dot(172, 442, False, 1, 24), say(240, 444, "Some checks were not successful", RED, 32, order=1), say(240, 494, "1 failing check", SUB, 26, order=1, weight=400),
      dot(182, 566, False, 1), say(240, 566, "테스트와 이미지 / test", INK, 28, order=1), say(840, 568, "Details", CLI, 26, order=1), f'<div style="position:absolute;left:142px;top:640px;width:908px;height:2px;background:{LINE}"></div>', btn(172, 688, 300, "Merge pull request", "#B8C7BB")]
o.append(note_box(1150, 210, 674, "아무도 테스트를 실행하지 않았는데 " + b("병합하기 전에", RED) + " 결과가 나와요.", RED, 1, 35))
o.append(note_box(1150, 400, 674, b("Details", CLI) + "를 누르면 어떤 테스트가 왜 실패했는지 볼 수 있어요.", CLI, 2, 35))
o.append(note_box(1150, 590, 674, "PR을 올린 사람과 리뷰하는 사람이 " + b("같은 결과", SRV) + "를 보니, 테스트했는지 물어보지 않아도 돼요.", SRV, 3, 35))
d.save("red", o, "3쪽의 PR을 다시 올린 상황이에요. 이번에는 GitHub가 테스트를 실행하고 PR 화면 아래에 실패했다고 표시해요. “테스트와 이미지 / test”에서 앞은 워크플로 이름이고 뒤는 job 이름이에요. 그림에서는 병합 버튼이 흐리지만, 처음에는 테스트가 실패해도 이 버튼을 누를 수 있어요. 버튼을 막는 규칙은 18쪽에서 추가해요.", part=("p4", "실패한 PR의 병합 막기"))

o = d.page("read", P4, "로그에서는 FAILED로 시작하는 줄부터 찾아요")
rl = log("red")
f2 = [l for l in rl if l.startswith("FAILED")]
t1 = T(96, 196, 1728, [("cmd", "uv run pytest -q"), ("dim", "… (앞부분 생략)")] + [("err", f2[0]), ("err", f2[1]), ("dim", "…"), ("err", rl[-1])], 30, "Details › uv run pytest -q", lh=1.75)
o.append(t1.html())
o += [t1.box(1, 3, "test_pages_hold_only_my_orders", OR), t1.box(2, 3, "[15, 14, 13] == [14]", RED)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, b("테스트 이름", OR) + "에 깨진 규칙이 나와요. 목록에 내 주문만 있어야 한다는 규칙이에요.", OR, 1, 36))
o.append(note_box(990, yy, 834, "내 주문은 14번뿐인데 " + b("15번과 13번", RED) + "도 나왔어요. user_id 조건이 빠졌기 때문이에요.", RED, 2, 36))
c1 = T(96, yy + 190, 1728, [("cmd", "uv run pytest -q test_order_pages.py")], 28, "고칠 때는 내 컴퓨터에서 이 파일만 실행하기", fade(3))
o.append(c1.html())
d.save("read", o, "실패한 단계의 로그는 아주 길어요. 맨 아래 요약에서 FAILED로 시작하는 줄을 먼저 봐요. 한 줄에 파일 이름, 테스트 이름, 실제 값과 기대한 값이 모두 있어요. 테스트 이름을 문장처럼 지어 두면 이 줄만 봐도 어떤 규칙이 깨졌는지 알 수 있어요. 고칠 때는 GitHub에 올리고 기다리기를 반복하지 말고, 내 컴퓨터에서 실패한 테스트 파일만 실행하면서 고쳐요. 통과하면 커밋해서 같은 브랜치에 올려요. 그러면 PR에서 테스트가 다시 실행돼요. 터미널에서는 gh pr checks로 결과를, gh run view --log-failed로 실패한 단계의 로그를 봐요.")

o = d.page("block", P4, "테스트를 통과해야 병합할 수 있게 규칙을 켜요")
o.append(window(96, 196, 1040, 640, "Settings › Branches › main"))
RW = [("Require a pull request before merging", "main에 바로 올리지 못하게 막아요", True, 1), ("Require status checks to pass before merging", "고른 작업이 통과해야 병합할 수 있어요", True, 1), ("test", "통과해야 하는 작업", None, 2), ("Do not allow bypassing the above settings", "레포 관리자에게도 똑같이 적용해요", True, 3)]
yy = 286
for k, (t, s_, ck, od) in enumerate(RW):
    x = 140 if ck is not None else 220
    if ck is not None:
        o.append(f'<div{fade(od)} style="position:absolute;left:{x}px;top:{yy + 4}px;width:36px;height:36px;border-radius:8px;background:{CLI};display:flex;align-items:center;justify-content:center">' + p("font-size:24px;font-weight:900;color:#FFFFFF", "✓") + "</div>")
        o.append(say(x + 60, yy, t, INK, 29, order=od)); o.append(say(x + 60, yy + 44, s_, SUB, 26, order=od, weight=400)); yy += 128
    else:
        o.append(f'<div{fade(od)} style="position:absolute;left:{x}px;top:{yy - 8}px;width:560px;height:76px;border:3px solid {OR};border-radius:10px;box-sizing:border-box"></div>')
        o.append(say(x + 28, yy + 8, "test", INK, 30, order=od, mono=True)); o.append(say(x + 170, yy + 11, s_, SUB, 26, order=od, weight=400)); yy += 104
o.append(note_box(1190, 210, 634, "터미널과 Git 13강에서 만든 " + b("main 보호 규칙", CLI) + "에 항목을 추가해요.", CLI, 1, 34))
o.append(note_box(1190, 380, 634, "목록에는 " + b("최근 7일 안에 통과한", OR) + " 작업만 나와요. 그래서 test를 먼저 한 번 통과시켜요.", OR, 2, 34))
o.append(note_box(1190, 600, 634, "무료 계정에서는 " + b("공개 레포", RED) + "에서만 켤 수 있어요.", RED, 3, 34))
o.append(caption(880, "이 규칙을 켜기 전에는 테스트가 실패해도 병합할 수 있어요", 4, size=40))
d.save("block", o, "지금까지는 테스트가 실패해도 병합 버튼을 누를 수 있었어요. 레포의 Settings에서 main 브랜치 규칙을 열고, 상태 확인(status check)을 통과해야 병합한다는 항목을 켜요. 상태 확인은 PR에 표시되는 작업의 결과를 말해요. 그다음 통과해야 하는 작업을 고르는데, 우리는 job 이름인 test를 골라요. GitHub 문서에 따르면 최근 7일 안에 통과한 적이 있는 것만 고를 수 있어서, 워크플로를 먼저 올려 한 번 통과시킨 다음에 규칙을 켜요. 비공개 레포에서 이 규칙을 쓰려면 유료 요금제가 필요해요. 2026년 12월에 GitHub 문서에서 확인했어요. 나중에 job 이름을 바꾸면 규칙이 예전 이름의 결과를 계속 기다려서 병합할 수 없으니, 여기서 고른 이름도 함께 바꿔요." + DRAWN)

o = d.page("loop", P4, "코드를 고쳐 같은 브랜치에 올리면 다시 테스트해요")
ST = [("PR 올리기", "커밋 a1f3", None, CLI), ("테스트", "2 failed", False, RED), ("고치기", "WHERE에 user_id 추가하기", None, CLI), ("같은 브랜치에 push", "커밋 7c20", None, CLI), ("테스트", "66 passed", True, SRV), ("병합", "버튼을 누를 수 있어요", None, SRV)]
for k, (n, s_, ok, c_) in enumerate(ST):
    x, y = 96 + (k % 3) * 596, 220 + (k // 3) * 270
    od = 1 + (k > 1) + (k > 3)
    o.append(f'<div{rise(od)} style="position:absolute;left:{x}px;top:{y}px;width:536px;height:190px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF"></div>')
    o.append(say(x + 36, y + 40, n, c_, 38, order=od, weight=900)); o.append(say(x + 36, y + 108, s_, INK, 30, order=od, weight=400))
    if ok is not None:
        o.append(dot(x + 440, y + 40, ok, od, 28))
    if k % 3 < 2:
        o.append(arrow(x + 540, y + 95, x + 592, y + 95, SUB, od, 6, 18))
o.append(note_box(96, 790, 830, "PR을 새로 만들지 않아도 돼요. " + b("같은 브랜치", CLI) + "에 올리면 새 커밋까지 합쳐서 다시 테스트해요.", CLI, 3, 36))
o.append(note_box(990, 790, 834, "코딩 에이전트가 올린 PR에도 " + b("같은 규칙", SRV) + "이 적용돼요. 실패하면 병합할 수 없어요.", SRV, 3, 36))
d.save("loop", o, "테스트가 실패하면 코드를 고쳐 같은 브랜치에 커밋을 추가해요. on에 pull_request를 적었기 때문에 커밋이 올라올 때마다 테스트가 다시 실행돼요. 모두 통과하면 병합 버튼을 누를 수 있어요. 코딩 에이전트에게 일을 맡길 때도 이 규칙이 필요해요. 에이전트가 다 했다고 해도 틀린 코드가 섞여 있을 때가 있어요. PR을 올리고 테스트가 통과할 때까지 고치라고 시키면, 사람은 테스트를 통과한 코드만 리뷰하면 돼요. 그림의 커밋 번호는 설명하려고 지은 값이에요.")

# ================================================================ part 5
o = d.page("job", P5, "병합된 코드로 이미지를 만드는 작업을 추가해요")
c1 = C(96, 190, 1130, seg("  image:"), "test.yml 맨 아래", 24, lh=1.52, lang="yml")
o.append(c1.html())
sp, last_ = lspots(c1, [("    needs: test", 1, SRV), ("    if:", 1, OR), ("      - uses: docker/login", 5, CLI), ("      - uses: docker/build", 6, PUR)])
o += sp
o.append(note_box(1280, 220, 544, m("test", SRV) + "가 통과해야 시작해요", SRV, 1, 32))
o.append(note_box(1280, 340, 544, "PR에서는 건너뛰고 " + b("main에 병합", OR) + "됐을 때만 실행해요", OR, 2, 32))
o.append(note_box(1280, 500, 544, "이미지 저장소에 로그인해요. " + b("ghcr.io", CLI) + "는 GitHub가 운영하는 저장소예요", CLI, 3, 32))
o.append(note_box(1280, 680, 544, "Dockerfile로 이미지를 만들어 올려요", PUR, 4, 32))
d.save("job", o, "jobs 아래에 image라는 작업을 추가해요. job은 따로 정하지 않으면 동시에 실행돼요. needs를 적으면 test가 끝날 때까지 기다리고, test가 실패하면 시작하지 않아요. if에는 실행할 조건을 적어요. PR에서는 이미지를 만들지 않고, main에 새 코드가 들어왔을 때만 만들어요. image는 test와 다른 러너에서 실행되기 때문에 코드를 다시 받아요. 이미지 저장소는 Docker Hub처럼 이미지를 올려 두고 어디서나 받는 곳이에요. 달러 기호와 중괄호 두 개로 감싼 값은 GitHub가 실행할 때 채워요.", part=("p5", "통과한 코드로 이미지 만들기"))

o = d.page("dockerfile", P5, "Dockerfile: 앱과 파이썬을 이미지 하나로 묶기")
c1 = C(96, 196, 1130, CODE["s217/Dockerfile"].strip(), "Dockerfile", 30, lh=1.75, lang="docker")
o.append(c1.html())
o += [c1.box(1, 0, "astral/uv:python3.15-trixie-slim", CLI), c1.box(2, 3, "uv sync --locked --no-dev", SRV), c1.box(3, 5, '["uv", "run", "--no-dev", "fastapi", "run", "main.py"]', PUR)]
o.append(note_box(1280, 210, 544, "uv와 파이썬이 설치된 이미지에서 " + b("시작", CLI) + "해요.", CLI, 1, 33))
o.append(note_box(1280, 350, 544, "패키지를 설치해요. pytest는 " + b("빼요", SRV) + ".", SRV, 2, 33))
o.append(note_box(1280, 490, 544, "컨테이너가 시작할 때 실행할 명령이에요.", PUR, 3, 33))
yy = c1.top + c1.h + 40
c2 = C(96, yy, 560, CODE["s217/.dockerignore"].strip(), ".dockerignore", 26, lh=1.4, attrs=fade(4))
o.append(c2.html())
o.append(c2.box(5, 3, ".env", RED))
o.append(note_box(720, yy + 20, 1104, "이미지에 넣지 않을 파일을 적어요. " + b(".env가 들어가면", RED) + " 이미지를 받은 사람이 비밀번호를 볼 수 있어요.", RED, 5, 35))
o.append(note_box(720, yy + 190, 1104, "두 파일은 나눠 드려요. 직접 작성하는 방법은 " + b("AWS와 GCP 5강", CLI) + "에서 배워요.", CLI, 6, 35))
d.save("dockerfile", o, "Docker 과목에서는 다른 사람이 만든 이미지를 받아 썼어요. 이번에는 우리 앱이 들어 있는 이미지를 만들어요. 앱 코드, 파이썬, 패키지가 이미지에 모두 들어 있어서, 받는 쪽은 Docker만 있으면 앱을 실행할 수 있어요. 이미지를 만드는 순서는 Dockerfile에 적어요. 여섯 줄짜리 파일을 나눠 드리니 오늘은 줄마다 무슨 일을 하는지만 읽어요. .dockerignore에는 이미지에 넣지 않을 파일을 적어요. .env, 업로드한 사진, 내 컴퓨터에 설치한 .venv를 빼요. 러너에는 처음부터 .env가 없지만, 내 컴퓨터에서 이미지를 만들 때도 있으니 적어 둬요.")

o = d.page("tags", P5, "이미지에 latest와 커밋 번호, 태그 두 개를 붙여요")
yy = 210
for k, (t, n, c_, s_) in enumerate(((f"shop-api:latest", "가장 최근 이미지", SRV, "병합할 때마다 새 이미지를 가리켜요"), (f"shop-api:{S7}…", "그 커밋으로 만든 이미지", PUR, "새 이미지가 나와도 바뀌지 않아요"))):
    x = 96 + k * 894
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x}px;top:{yy}px;width:834px;height:230px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF"></div>')
    o += [say(x + 40, yy + 30, t, INK, 42, order=1 + k, mono=True), say(x + 40, yy + 104, n, c_, 34, order=1 + k), say(x + 40, yy + 162, s_, SUB, 27, order=1 + k, weight=400)]
for k, (n, s_) in enumerate((("버전 1", S7), ("버전 2", FACTS["sha"][1][:7]))):
    o.append(cyl(300 + k * 560, 520, 300, 190, n, PUR, s_, fade(3)))
o.append(arrow(1160, 480, 1040, 520, SRV, 3, 6, 20)); o.append(say(1180, 458, "latest", SRV, 32, order=3, mono=True))
o.append(note_box(1240, 560, 584, "새 이미지에 문제가 있으면 " + b("이전 커밋 번호", PUR) + "로 실행해요. 6파트에서 해 봐요.", PUR, 4, 34))
o.append(note_box(96, 780, 1728, "latest만 붙이면 이전 이미지를 골라 실행할 수 없어요. 커밋 번호가 있으면 " + b("어떤 코드로 만들었는지", CLI) + "도 git log로 확인해요.", CLI, 4, 37))
d.save("tags", o, "이미지 하나에 태그를 두 개 붙여요. latest는 가장 최근에 만든 이미지를 가리켜요. 다른 하나는 40글자 커밋 번호예요. github.sha에 들어 있는 값이고, 화면에는 앞의 일곱 글자만 적었어요. 새 이미지를 올리면 latest는 새 이미지를 가리키지만 커밋 번호 태그는 그대로예요. 저장소에는 이전 이미지도 남아 있어서 커밋 번호만 알면 다시 받을 수 있어요. 레포 이름이 ghcr.io 뒤에 그대로 들어가는데, 이미지 이름에는 대문자를 쓸 수 없어요. GitHub 아이디에 대문자가 있으면 소문자로 직접 적어요.")

o = d.page("perm", P5, "토큰에는 작업에 필요한 권한만 줘요")
c1 = C(96, 196, 830, "permissions:\n  contents: read", "맨 위: 모든 작업에", 32, lh=1.8, lang="yml"); c2 = C(990, 196, 834, "    permissions:\n      contents: read\n      packages: write", "image 작업에만", 32, lh=1.8, lang="yml", attrs=fade(1))
o += [c1.html(), c2.html(), c1.box(1, 1, "read", SRV), c2.box(2, 2, "packages: write", OR)]
yy = c2.top + c2.h + 56
o.append(note_box(96, yy, 830, b("GITHUB_TOKEN", CLI) + "은 GitHub가 작업마다 새로 발급하는 토큰이에요. 작업이 끝나면 쓸 수 없어서 따로 보관할 비밀 값이 없어요.", CLI, 3, 34))
o.append(note_box(990, yy, 834, "테스트할 때는 PR에 올라온 코드를 실행해요. 토큰에 읽기 권한만 있으면 " + b("악성 코드가 실행돼도", RED) + " 이미지를 바꾸지 못해요.", RED, 4, 34))
o.append(table(96, yy + 230, 1728, [("모든 작업에 쓰기 권한을 줬을 때", 864), ("image 작업에만 줬을 때", 864)], [["테스트 도구가 해킹되면 이미지도 바뀔 수 있어요", "이미지를 바꿀 수 있는 작업은 image 하나예요"]], 33, 110, attrs=fade(5), colors={(0, 0): RED, (0, 1): SRV}))
d.save("perm", o, "워크플로를 실행하면 GitHub가 GITHUB_TOKEN이라는 토큰을 자동으로 발급해요. permissions에는 이 토큰으로 할 수 있는 일을 적어요. 맨 위에는 레포 읽기만 적고, 이미지를 올리는 작업에만 packages 쓰기를 추가해요. packages는 이미지를 저장하는 GitHub Packages예요. job 안에 permissions를 적으면 맨 위에 적은 것을 대신하기 때문에 contents 읽기도 다시 적어요. 13강에서 고객과 관리자의 권한을 나눈 것처럼, 작업마다 필요한 권한만 줘요. uses로 가져온 액션도 이 토큰을 쓸 수 있으니 필요 없는 권한은 처음부터 주지 않아요.")

o = d.page("public", P5, "처음 올린 이미지는 비공개예요")
o.append(window(96, 196, 1000, 560, "내 프로필 › Packages › shop-api › Package settings"))
o += [say(140, 292, "shop-api", GH, 40, weight=900, mono=True), btn(400, 296, 130, "Private", "#E8E5DC", INK, None, 48),
      f'<div style="position:absolute;left:140px;top:400px;width:912px;height:300px;border:3px solid {RED};border-radius:12px;box-sizing:border-box"></div>', say(176, 430, "Danger Zone", RED, 32), say(176, 500, "Change package visibility", INK, 30, order=1), say(176, 546, "누구나 받을 수 있게 공개해요", SUB, 26, order=1, weight=400), btn(720, 510, 290, "Change visibility", "#F6F8FA", RED, 1)]
o.append(note_box(1150, 210, 674, "레포가 공개여도 이미지는 " + b("비공개로 시작", OR) + "해요. 로그인하지 않으면 받을 수 없어요.", OR, 1, 34))
o.append(note_box(1150, 400, 674, "공개로 바꾸면 " + b("로그인 없이", SRV) + " 받을 수 있어요. 안에 든 코드는 이미 레포에 공개돼 있어요.", SRV, 2, 34))
o.append(note_box(1150, 610, 674, "한번 공개하면 " + b("비공개로 되돌릴 수 없어요", RED) + ". 비밀 값이 들어 있지 않은지 먼저 확인해요.", RED, 3, 34))
o.append(caption(830, "회사 이미지는 비공개로 두고, 이미지를 받는 서버에서 로그인해요", 4, size=40))
d.save("public", o, "첫 이미지를 올리면 프로필의 Packages에 나타나요. GitHub 문서에 따르면 처음 올린 패키지는 비공개예요. Package settings의 맨 아래에서 공개로 바꿔요. 이때 이름을 한 번 더 입력하라고 나와요. 한번 공개하면 비공개로 되돌릴 수 없으니, 이미지에 .env가 들어 있지 않은지 먼저 확인해요. 비공개로 두려면 이미지를 받을 컴퓨터에서 docker login ghcr.io를 실행해요. 비밀번호를 물으면 read:packages 권한만 있는 토큰(classic)을 입력해요." + DRAWN)

# ================================================================ part 6
o = d.page("compose", P6, "서버와 작업자의 실행 설정은 compose.yml에 적어요")
c1 = C(96, 190, 1130, CODE["s217/compose.yml"].strip(), "compose.yml", 26, lh=1.62, lang="yml")
o.append(c1.html())
sp, last_ = lspots(c1, [("    image:", 1, PUR), ("    env_file:", 1, RED), ("    environment:", 4, DB), ("  app:", 4, SRV)])
o += sp
o.append(note_box(1280, 200, 544, "저장소의 이미지예요. TAG가 없으면 " + b("latest", PUR) + "를 써요", PUR, 1, 31))
o.append(note_box(1280, 330, 544, "비밀 값은 " + b("실행할 때", RED) + " 내 .env에서 읽어요", RED, 2, 31))
o.append(note_box(1280, 460, 544, "컨테이너에서 localhost는 컨테이너 자신이라, " + b("내 컴퓨터", DB) + "를 가리키는 이름으로 바꿔요", DB, 3, 31))
o.append(note_box(1280, 680, 544, "같은 이미지로 작업자와 서버를 " + b("둘 다", SRV) + " 실행해요", SRV, 4, 31))
d.save("compose", o, "Docker 과목 2강에서 배운 compose.yml이에요. worker를 먼저 적었고, app은 extends로 worker의 설정을 그대로 가져와 명령과 포트만 바꿔요. TAG 옆의 :-latest는 TAG가 없으면 latest를 쓰라는 뜻이에요. platform 줄은 M 칩 Mac에서도 이미지를 받게 하려고 적었어요. GitHub의 러너는 인텔 방식 CPU를 쓰기 때문에 이미지도 그 방식으로 만들어져요. DSN에는 .env의 값 뒤에 host를 한 번 더 적었어요. 같은 이름이 두 번 나오면 뒤의 값을 써요. host.docker.internal은 컨테이너에서 내 컴퓨터를 가리키는 이름이고 21강의 nginx에서도 썼어요. my-pg와 my-redis는 지금처럼 따로 실행해 둬요. 업로드한 사진은 내 폴더에 연결해 둬서 컨테이너를 바꿔도 남아요.", part=("p6", "이미지 실행하고 되돌리기"))

o = d.page("up", P6, "명령 두 개로 새 버전을 실행해요")
t1 = T(96, 196, 1728, [("cmd", "docker compose pull"), ("dim", "… (받는 과정 생략)"), ("ok", out("pull").split("\n")[-1].strip()), ("cmd", "docker compose up -d"), ("dim", "… (생략)")]
       + [("ok", l.strip()) for l in out("up", 0).split("\n") if l.endswith("Started")] + [("cmd", "curl localhost:8000/health"), ("ok", out("up", 2)), ("cmd", "curl localhost:8000/"), ("ok", out("up", 3))], 28, "내 컴퓨터에서", lh=1.6)
o.append(t1.html())
o.append(t1.box(2, [i for i, r in enumerate(t1.rows) if "버전 2" in r[1]][0], "우리 문구 API 버전 2예요", PUR))
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "git pull과 uv sync를 하지 않았어요. " + b("테스트를 통과한 코드", SRV) + "로 만든 이미지를 받아 실행했어요.", SRV, 1, 36))
o.append(note_box(990, yy, 834, "실제 서버에서도 " + b("같은 명령 두 개", PUR) + "를 실행해요. 서버를 빌리는 방법은 AWS와 GCP 과목에서 배워요.", PUR, 2, 36))
d.save("up", o, "pull은 저장소에서 새 이미지를 받고, up은 바뀐 것이 있으면 컨테이너를 새로 만들어요. -d는 컨테이너를 백그라운드에서 실행하는 옵션이에요. 서버가 응답하기까지 5초쯤 걸려서 잠깐 기다렸다가 curl을 실행했어요. 19강에서 만든 /health로 데이터베이스까지 연결됐는지 확인해요. 첫 화면 문구를 버전 2로 바꾼 커밋이 병합된 뒤라서 바뀐 문구가 나와요. 서버에서 이 명령 두 개까지 자동으로 실행하는 방법은 클라우드 서비스마다 달라서 AWS와 GCP 과목에서 다뤄요. 화면은 이미지 저장소를 내 컴퓨터에 만들어 실행한 결과이고, 주소만 ghcr.io로 바꿔 적었어요.")

o = d.page("back", P6, "문제가 생기면 이전 이미지로 되돌려요")
t1 = T(96, 196, 1728, [("cmd", f"TAG={SHA} docker compose up -d"), ("dim", "… (생략)"), ("cmd", "curl localhost:8000/"), ("ok", out("back", 1))], 28, "이전 커밋의 이미지로 실행하기", lh=1.8)
o.append(t1.html())
o += [t1.box(1, 0, "TAG=" + SHA, PUR), t1.box(2, 3, FACTS["root_old"], SRV)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "코드를 고쳐 이미지를 다시 만들 때까지 기다리지 않고, " + b("만들어 둔 이미지", PUR) + "를 실행해요.", PUR, 1, 36))
o.append(note_box(990, yy, 834, "커밋 번호는 " + m("git log", CLI) + "나 저장소의 이미지 목록에서 확인해요. 40글자를 모두 적어요.", CLI, 2, 36))
yy += 210
for k, (n, c_) in enumerate((("되돌리기", PUR), ("원인 찾기", OR), ("고친 PR", CLI), ("새 이미지", SRV))):
    o.append(nbox(96 + k * 446, yy, 380, 110, n, c_, None, 3, fs=36, mono=False))
    if k < 3:
        o.append(arrow(96 + k * 446 + 384, yy + 55, 96 + k * 446 + 442, yy + 55, SUB, 3, 6, 18))
o.append(caption(yy + 170, "고객이 쓰는 서버부터 이전 버전으로 되돌리고, 원인은 그다음에 찾아요", 4, size=40))
d.save("back", o, "새 버전에 문제가 있을 때는 이전 이미지를 실행하는 것이 가장 빨라요. TAG에 커밋 번호를 적으면 compose.yml이 그 번호의 이미지를 써요. 명령 앞에 이름=값을 적으면 그 명령에만 적용되는 환경 변수가 돼요. 5초쯤 기다렸다가 요청하니 버전 1의 문구가 다시 나왔어요. 이전 버전으로 되돌리는 일을 롤백이라고 해요. main에는 문제가 있는 코드가 그대로 남아 있어서, 고치지 않으면 다음에 만드는 이미지에도 같은 문제가 들어가요. 코드를 고친 PR을 올리거나, git revert로 그 커밋을 되돌리는 PR을 올려요.")

o = d.page("tables", P6, "이미지를 되돌려도 테이블은 되돌아가지 않아요")
o.append(table(96, 196, 1728, [("새 버전에서 바꾼 테이블", 700), ("이전 이미지로 되돌렸을 때", 1028)],
               [["기본값이 있는 열을 추가", "이전 코드는 이 열을 쓰지 않아서 그대로 동작해요"], ["열 이름을 변경", "이전 코드가 예전 이름을 찾다가 오류가 나요"], ["열을 삭제", "저장된 값도 사라져서 되돌릴 수 없어요"]], 35, 126, attrs=STAGGER(1, 120), colors={(0, 1): SRV, (1, 1): RED, (2, 1): RED}))
yy = 700
o.append(note_box(96, yy, 830, "22강의 " + m("photos_status.sql", DB) + "은 기본값이 있는 열을 추가해요. 이전 코드와 새 코드가 모두 동작해요.", SRV, 2, 35))
o.append(note_box(990, yy, 834, "열은 " + b("두 번에 나눠", OR) + " 지워요. 그 열을 쓰지 않는 코드를 먼저 배포하고, 며칠 뒤에 열을 지워요.", OR, 3, 35))
o.append(caption(yy + 190, "테이블을 바꾸는 SQL은 새 이미지를 실행하기 전에 직접 실행해요", 4, size=38))
d.save("tables", o, "이미지는 태그만 바꾸면 이전 버전으로 돌아가지만, 데이터베이스는 하나라서 바뀐 상태 그대로예요. 그래서 테이블은 이전 코드와 새 코드가 모두 동작하도록 바꿔요. 기본값이 있는 열을 추가하면 이전 코드에 영향이 없지만, 열의 이름을 바꾸거나 지우면 이전 코드에서 오류가 나요. 배포하는 동안에는 이전 서버와 새 서버가 잠깐 함께 실행되기도 하니, 되돌릴 일이 없어도 이 규칙을 지켜요. 오늘 만든 흐름에서는 실제 데이터베이스에 SQL을 자동으로 실행하지 않아요. compose도 대신해 주지 않으니 새 이미지를 실행하기 전에 직접 실행해요. 테스트용 데이터베이스에서는 워크플로의 테이블 만들기 단계가 SQL을 실행해요. 14강의 Alembic을 쓰면 어디까지 적용했는지 데이터베이스에 기록돼서 관리하기 쉬워요.")

o = d.page("more", P6, "팀이 커지면 추가하는 자동 작업")
MORE = [("코드 검사", "ruff로 안 쓰는 import와 정의하지 않은 이름을 테스트보다 먼저 찾아요", CLI), ("패키지 캐시", "setup-uv가 받은 패키지를 저장해 둬서 다음 실행은 더 빨라요", SRV), ("버전 올리기", "Dependabot이 새 버전으로 바꾸는 PR을 올리면 우리 테스트로 확인해요", PUR), ("화면 테스트", "브라우저를 조작하는 테스트도 PR마다 실행해요. 25강에서 만들어요", OR), ("알림", "main에서 테스트가 실패하면 팀 채팅에 알리고 가장 먼저 고쳐요", RED)]
for k, (n, s_, c_) in enumerate(MORE):
    y = 206 + k * 134
    o.append(f'<div{rise(1 + (k > 1) + (k > 3))} style="position:absolute;left:96px;top:{y}px;width:10px;height:100px;border-radius:5px;background:{c_}"></div>')
    o.append(say(136, y + 24, n, c_, 38, order=1 + (k > 1) + (k > 3), weight=900)); o.append(say(500, y + 28, s_, INK, 33, order=1 + (k > 1) + (k > 3), weight=400))
o.append(caption(910, "PR마다 테스트를 실행하는 것부터 시작하고, 나머지는 필요할 때 추가해요", 4, size=38))
d.save("more", o, "오늘 만든 워크플로에 이런 작업을 하나씩 더해요. 코드 검사는 몇 초면 끝나니 맨 앞에서 실행해요. setup-uv에는 받은 패키지를 저장해 두고 다시 쓰는 기능이 처음부터 켜져 있어요. Dependabot은 GitHub의 기능이고, 우리가 쓰는 패키지에 새 버전이 나오면 PR을 올려요. 이 PR에서도 테스트가 실행되니 결과를 보고 병합해요. 결과가 나오는 데 10분이 넘으면 기다리지 않는 사람이 늘어서, 오래 걸리는 테스트는 병합한 뒤에 따로 실행하기도 해요.")

d.trouble([("Actions 탭에 아무것도 안 나와요", "폴더 이름이 달라요", ".github/workflows/ 안에 두기"), ("Field required (dsn, secret_key)", "러너에는 .env가 없어요", "env와 비밀 키 만드는 줄 추가하기"), ("Connection refused, 5432", "services나 --health 줄이 없어요", "postgres의 options 확인하기"), ('relation "photos" does not exist', "목록에 SQL 파일이 빠졌어요", "테이블 만들기 단계에 파일 이름 추가하기"),
           ("repository name must be lowercase", "아이디나 레포 이름에 대문자가 있어요", "tags에 소문자로 직접 적기"), ("denied (docker compose pull)", "이미지가 비공개예요", "Change visibility 또는 docker login"), ("병합 규칙 목록에 test가 없어요", "최근 7일 안에 통과한 적이 없어요", "워크플로를 먼저 한 번 통과시키기")],
          "오늘 실습에서 자주 나는 오류예요. Actions 탭에 아무것도 없으면 파일 위치부터 확인해요. 폴더 이름은 점으로 시작하는 .github이고, workflows에는 끝에 s가 있어요. yml의 들여쓰기가 틀리면 Actions 탭에 워크플로 파일이 잘못됐다는 오류가 나와요. 이미지 이름에 대문자가 있으면 이미지를 만드는 단계에서 실패해요. 이때는 github.repository 자리에 소문자로 아이디/shop-api를 직접 적어요. pull에서 denied가 나오면 이미지가 아직 비공개이거나 이름이 틀린 거예요.")
d.recap([("PR마다 자동으로 테스트할 때", "on: pull_request", ".github/workflows/test.yml", CLI),
         ("테스트에 데이터베이스가 필요할 때", "services", "postgres:18 + --health-cmd pg_isready", DB),
         ("실패한 PR의 병합을 막을 때", "main 보호 규칙", "Require status checks → test", RED),
         ("통과한 뒤에만 다음 작업을 할 때", "needs", "needs: test, if: push", SRV),
         ("이전 버전으로 되돌릴 때", "커밋 번호 태그", "TAG=커밋_번호 docker compose up -d", PUR)],
        "24강 “서버를 나눌지 정하기”에서는 사진 기능을 별도 서버로 분리하고, 전과 후의 실패 횟수와 응답 시간을 비교해요.",
        "상황마다 쓰는 설정을 한 표로 정리했어요. 해 보기에서는 코드 검사 도구 ruff를 추가해요. uv add --dev ruff로 설치하고, uv run ruff check --select F --fix .으로 지금 있는 문제부터 고쳐요. 그다음 pytest 앞에 uv run ruff check --select F . 한 줄을 추가해요. 안 쓰는 import를 일부러 하나 넣고 PR을 올려 test가 실패하는지 보고, 지운 다음 다시 올려 병합해요.")
d.cheatsheet("테스트부터 배포까지", ("워크플로 파일", CLI, [("on: pull_request", "PR에 커밋이 올라올 때마다"), ("push: branches: [main]", "main에 병합될 때"), ("uses: 이름@버전", "공개된 액션 쓰기"), ("run: 명령", "터미널 명령 실행하기"), ('>> "$GITHUB_ENV"', "다음 단계에서 쓸 환경 변수 적기"), ("needs: test", "test가 통과한 뒤에만")]),
             ("터미널", PUR, [("gh pr checks", "PR의 테스트 결과 보기"), ("gh run view --log-failed", "실패한 단계의 로그 보기"), ("docker compose pull", "새 이미지 받기"), ("docker compose up -d", "백그라운드에서 실행하기"), ("TAG=번호 docker compose up -d", "그 커밋의 이미지로 실행하기"), ("docker compose down", "모두 종료하기")]),
             "왼쪽은 워크플로 파일에 적는 설정이고, 오른쪽은 터미널에서 실행하는 명령이에요. gh로 시작하는 명령은 레포 폴더에서, docker compose 명령은 compose.yml이 있는 폴더에서 실행해요. 우리 프로젝트에서는 둘 다 ~/shop-api예요.", kw=(430, 440))

ORDER = ["cover", "toc", "tidy", "leak", "knew", "map", "file", "steps", "first", "missing", "services", "ready", "sql", "key", "green", "red", "read", "block", "loop", "job", "dockerfile", "tags", "perm", "public",
         "compose", "up", "back", "tables", "more", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, "테스트 없이 병합한 PR", "tidy", "map"), ("Code", CLI, "워크플로 파일 작성하기", "file", "missing"), ("Archive", DB, "러너에 테스트 환경 만들기", "services", "green"),
                 ("Lock", RED, "실패한 PR의 병합 막기", "red", "loop"), ("Link", SRV, "통과한 코드로 이미지 만들기", "job", "public"), ("Clock", PUR, "이미지 실행하고 되돌리기", "compose", "more")],
         "1파트에서는 테스트를 실행하지 않고 병합한 PR 때문에 고객에게 다른 사람의 주문이 보이는 문제를 확인해요. 2파트와 3파트에서는 GitHub가 만든 러너에서 우리 테스트를 실행하고, 빠진 설정을 하나씩 추가해요. 4파트에서는 테스트가 실패한 PR을 병합하지 못하게 막아요. 5파트에서는 통과한 코드로 이미지를 만들고, 6파트에서는 그 이미지를 받아 실행한 뒤 이전 버전으로 되돌려요. 마지막에는 오류 해결 표와 한 장 요약이 있어요.")
