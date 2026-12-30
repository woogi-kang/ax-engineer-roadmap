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
P1, P2, P3 = "1. 테스트를 안 돌린 병합 하나", "2. 빈 컴퓨터에 시킬 일 적기", "3. 빈 컴퓨터에 없는 것 채우기"
P4, P5, P6 = "4. 실패하면 병합하지 못하게", "5. 통과한 코드만 이미지로", "6. 받아서 켜고, 되돌리기"
REALN = " 화면은 같은 워크플로 파일을 내 컴퓨터에서 돌려 주는 act로 실행한 결과예요. GitHub에서 직접 돌린 것은 아니에요."
DRAWN = " GitHub 화면은 알아보기 쉽게 다시 그린 그림이에요. 버튼 이름과 자리는 조금 다를 수 있어요."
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


NAMES = {"actions/checkout@v7": "코드 받기", "uv --version": "uv 준비", "uv sync --locked": "uv sync", "표 만들기": "표 만들기", "uv run pytest -q": "uv run pytest"}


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
d.cover(["테스트부터", "배포까지 자동으로"], ["PR마다 GitHub이 테스트를 돌리고", "통과한 코드만 이미지로 만들어요"], art,
        "쇼핑몰 API에 테스트가 66개 있어요. 그런데 아무도 안 돌리면 없는 것과 같아요. 오늘은 GitHub에 파일 하나를 넣어서, PR을 올릴 때마다 GitHub이 대신 테스트를 돌리게 해요. 실패하면 병합을 막고, 통과해서 병합되면 어디서나 켤 수 있는 이미지까지 만들어요. 22강 끝의 ~/shop-api에서 이어 해요.")

# ================================================================ part 1
o = d.page("tidy", P1, "동료가 겹치는 코드를 정리해서 PR을 올렸어요")
NEW = part_of(CODE["v/orders_bad"], "def read_orders", "@router").split("\n")
OLDL = ['    if user["isAdmin"]:', '        sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"', "        return conn.execute(sql, (before, limit)).fetchall()",
        '    sql = f"{LINES} WHERE orders.user_id = %s AND orders.id < %s ORDER BY orders.id DESC LIMIT %s"', '    return conn.execute(sql, (user["id"], before, limit)).fetchall()']
NEWL = ['    sql = f"{LINES} WHERE orders.id < %s ORDER BY orders.id DESC LIMIT %s"', "    return conn.execute(sql, (before, limit)).fetchall()"]
assert all(l in part_of(CODE["v/orders_bad"], "def read_orders", "@router") for l in NEWL)
o.append(f'<div style="position:absolute;left:96px;top:196px;width:1728px;height:476px;box-sizing:border-box;border:3px solid {LINE};border-radius:16px;background:#FFFFFF;overflow:hidden"></div>')
o.append(say(130, 216, "주문 목록의 겹치는 코드 정리", GH, 36, weight=900)); o.append(say(700, 222, "orders.py   +2 −5", SUB, 27, mono=True, weight=400))
for k, (l, c_, bg, od) in enumerate([(l, "#82071E", "#FFEBE9", 1) for l in OLDL] + [(l, "#116329", "#DAFBE1", 2) for l in NEWL]):
    o.append(f'<div{fade(od)} style="position:absolute;left:99px;top:{292 + k * 51}px;width:1722px;height:51px;background:{bg};display:flex;align-items:center;padding:0 28px;box-sizing:border-box">' + p(f"font-family:{MONO};font-size:24px;color:{c_};white-space:pre", e(("− " if od == 1 else "+ ") + l)) + "</div>")
o.append(note_box(96, 710, 830, "“관리자 조회와 고객 조회가 비슷해서 하나로 합쳤어요. " + b("돌려 봤어요", CLI) + ".”", CLI, 3, 36))
o.append(note_box(990, 710, 834, "다섯 줄이 두 줄이 됐어요. 짧고 깔끔해서 " + b("바로 병합했어요", SRV) + ".", SRV, 3, 36))
o.append(caption(880, "빠진 것이 하나 있어요. 찾을 수 있나요?", 4, size=42))
d.save("tidy", o, "동료가 올린 PR이에요. 빨간 줄이 지운 것, 초록 줄이 새로 쓴 것이에요. 관리자는 모든 주문을, 고객은 자기 주문만 보던 코드인데, 비슷해 보여서 하나로 합쳤어요. 동료는 관리자로 로그인해서 목록이 잘 나오는 것을 봤어요. 거짓말을 한 게 아니에요. 코드 리뷰를 한 사람도 짧아진 것만 보고 승인했어요. 답은 WHERE orders.user_id가 사라진 것이에요." + DRAWN, part=("p1", "테스트를 안 돌린 병합 하나"))

o = d.page("leak", P1, "고객에게 남의 주문이 보여요")
import json as _j
got = _j.loads(out("leak"))
t1 = T(96, 196, 1728, [("cmd", 'curl localhost:8000/orders -H "Authorization: Bearer $CUSTOMER"')] + [("ok" if g["id"] == 1 else "err", " " + _j.dumps(g, ensure_ascii=False)) for g in got], 29, "고객 haneul이 내 주문 보기", lh=1.8)
o.append(t1.html())
o.append(t1.box(1, 1, f'"id": {got[0]["id"]}', RED)); o.append(t1.box(1, 2, f'"id": {got[1]["id"]}', RED))
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "haneul이 시킨 것은 " + b("1번", SRV) + " 하나예요. 2번과 3번은 " + b("다른 사람", RED) + "의 주문이에요.", RED, 1, 37))
o.append(note_box(990, yy, 834, "오류도 없고 200이에요. 서버 기록만 봐서는 " + b("아무 일도 없어 보여요", OR) + ".", OR, 2, 37))
o.append(caption(yy + 230, "고객이 전화해서 알려 줄 때까지 모르고 지나가요", 3, size=42))
d.save("leak", o, "병합된 코드를 켜고 고객으로 로그인해서 주문 목록을 봤어요. 다른 사람의 주문까지 나와요. 실제 서비스라면 이름과 주소가 새어 나간 사고예요. 서버는 정상으로 답했으니 오류 알림도 안 와요. 이런 문제는 화면을 눈으로 한 번 보는 것으로는 놓치기 쉬워요. 결과는 한 줄에 하나씩 보이게 나눠 적었어요. 로컬에서 실행한 결과예요.")

o = d.page("knew", P1, "테스트는 있었는데 아무도 안 돌렸어요")
fl = [l for l in out("local_bad").split("\n") if l.startswith("FAILED")]
t1 = T(96, 196, 1728, [("cmd", "uv run pytest -q"), ("dim", "… (가운데는 줄였어요)")] + [("err", l) for l in fl] + [("err", re.search(r"\d+ failed.*", out("local_bad"))[0])], 29, "병합한 코드로 돌려 보면", lh=1.75)
o.append(t1.html())
o.append(t1.box(1, 3, "test_pages_hold_only_my_orders", OR))
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "13강과 20강에서 쓴 테스트 두 개가 " + b("바로 잡아요", SRV) + ". 15초면 알 수 있었어요.", SRV, 1, 37))
o.append(note_box(990, yy, 834, "“돌려 봤어요”는 " + b("무엇을 돌렸는지", RED) + " 말해 주지 않아요. 바쁘면 누구나 빼먹어요.", RED, 2, 37))
o.append(caption(yy + 230, "사람이 기억해야 하는 일은 언젠가 빠져요. 기계에게 맡겨요", 3, size=42))
d.save("knew", o, "같은 코드로 테스트를 돌리면 두 개가 실패해요. 12강에서 테스트를 배운 뒤로 내 주문만 보이는지 확인하는 테스트를 계속 써 왔어요. 테스트가 모자란 게 아니라 돌리는 걸 잊은 거예요. 동료를 탓할 일도 아니에요. 규칙을 문서에 적어도 급하면 잊어요. 그래서 PR을 올리면 저절로 돌아쇼핑몰 해요. 로컬에서 실행한 결과예요.")

o = d.page("map", P1, "PR을 올리면 GitHub이 이 순서로 일해요")
BX = [("PR 올리기", CLI, "사람"), ("테스트", SRV, "GitHub"), ("병합", CLI, "사람"), ("이미지 만들기", SRV, "GitHub"), ("받아서 켜기", PUR, "사람")]
for k, (n, c_, who) in enumerate(BX):
    x = 96 + k * 356
    o.append(f'<div{rise(1 + (k > 1) + (k > 3))} style="position:absolute;left:{x}px;top:300px;width:300px;height:190px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">'
             + p(f"font-size:37px;font-weight:900;color:{c_}", n) + p(f"font-size:27px;color:{SUB}", who) + "</div>")
    if k < 4:
        o.append(arrow(x + 304, 395, x + 350, 395, SUB, 1 + (k > 0) + (k > 2), 6, 18))
o.append(f'<div{fade(2)} style="position:absolute;left:452px;top:520px;width:300px;text-align:center"></div>')
o.append(note_box(452, 540, 640, "실패하면 " + b("여기서 멈춰요", RED) + ". 병합 버튼이 안 눌려요.", RED, 2, 34))
o.append(note_box(96, 720, 830, b("CI", SRV) + "는 코드를 합칠 때마다 저절로 확인하는 일이에요. 오늘의 1~4파트예요.", SRV, 3, 36))
o.append(note_box(990, 720, 834, b("CD", PUR) + "는 통과한 코드를 켤 수 있는 데까지 저절로 가져가는 일이에요. 5~6파트예요.", PUR, 3, 36))
d.save("map", o, "오늘 만들 흐름이에요. 사람은 PR을 올리고 병합 버튼을 눌러요. 테스트와 이미지 만들기는 GitHub이 해요. CI는 Continuous Integration의 줄임말로, 여러 사람의 코드를 자주 합치면서 그때마다 저절로 확인한다는 뜻이에요. CD는 Continuous Delivery로, 통과한 코드를 언제든 내보낼 수 있게 준비해 둔다는 뜻이에요. GitHub에서 이 일을 해 주는 기능의 이름이 GitHub Actions예요. 공개 레포에서는 기본 컴퓨터를 무료로 써요.")

# ================================================================ part 2
o = d.page("file", P2, "파일 하나를 넣으면 GitHub이 읽고 따라 해요")
FIRST = CODE["v/first.yml"].rstrip()
c1 = C(96, 190, 900, FIRST, ".github/workflows/test.yml", 27, lh=1.52, lang="yml")
o.append(c1.html())
sp, last_ = lspots(c1, [("on:", 4, CLI), ("jobs:", 3, SRV), ("    steps:", 5, PUR)])
o += sp
o.append(note_box(1060, 250, 764, b("언제", CLI) + " 할지. PR을 올리거나 고칠 때마다, 그리고 main에 병합될 때", CLI, 1, 33))
o.append(note_box(1060, 430, 764, b("어디서", SRV) + " 할지. GitHub이 새로 켜 주는 빈 리눅스 컴퓨터", SRV, 2, 33))
o.append(note_box(1060, 600, 764, b("무엇을", PUR) + " 할지. 위에서부터 하나씩. 하나라도 실패하면 멈춰요", PUR, 3, 33))
o.append(caption(c1.top + c1.h + 34, "폴더 이름이 정해져 있어요. 다른 곳에 두면 GitHub이 못 찾아요", last_, size=38))
d.save("file", o, "레포의 .github/workflows 폴더에 yml 파일을 넣으면 GitHub이 읽어요. 이런 파일을 워크플로라고 불러요. 띄어쓰기로 안과 밖을 나누는 모양은 Docker 과목 2강의 compose.yml과 같아요. on은 언제 돌릴지예요. pull_request는 PR을 열 때와 그 뒤에 커밋을 더 올릴 때마다예요. permissions는 이 워크플로가 레포를 읽기만 하게 해요. jobs 아래에 할 일을 적고, runs-on은 어떤 컴퓨터를 쓸지예요. 이 컴퓨터는 일이 끝나면 사라져요. 매번 아무것도 없는 데서 시작해요. 아직 다 쓴 파일은 아니에요. 부족한 것을 하나씩 채워요.", part=("p2", "빈 컴퓨터에 시킬 일 적기"))

o = d.page("steps", P2, "남이 만든 것은 uses, 내 명령은 run이에요")
c1 = C(96, 200, 1000, "\n".join(FIRST.split("\n")[-4:]), "test.yml의 steps 아래", 32, lh=1.9, lang="yml")
o.append(c1.html())
o += [c1.box(1, 0, "actions/checkout@v7", CLI), c1.box(2, 1, "astral-sh/setup-uv@v10.4.0", OR), c1.box(3, 2, "--locked", SRV)]
o.append(note_box(1160, 214, 664, "빈 컴퓨터에는 " + b("우리 코드도 없어요", CLI) + ". 맨 먼저 받아 와요.", CLI, 1, 33))
o.append(note_box(1160, 350, 664, "@ 뒤는 " + b("버전", OR) + "이에요. 적어 두면 어느 날 갑자기 크게 바뀌지 않아요.", OR, 2, 33))
yy = c1.top + c1.h + 60
o.append(note_box(96, yy, 830, m("uv.lock", SRV) + "에 적힌 버전 그대로 깔아요. 내 컴퓨터와 다르면 테스트의 뜻이 없어요.", SRV, 3, 35))
o.append(note_box(990, yy, 834, "남이 만든 코드가 내 레포에서 돌아요. " + b("잘 알려진 것만", RED) + " 써요.", RED, 4, 35))
o.append(caption(yy + 220, "마지막 두 줄은 내가 터미널에서 늘 치던 명령이에요", 5, size=40))
d.save("steps", o, "steps에는 할 일을 차례로 적어요. uses는 다른 사람이 만들어 둔 묶음을 가져다 쓰는 것이고, 액션이라고 불러요. checkout은 이 레포의 코드를 받아 오고, setup-uv는 uv를 깔아 줘요. run은 터미널에 치는 명령 그대로예요. 골뱅이 뒤의 버전은 꼭 적어요. checkout은 v7처럼 큰 번호만 적어도 되는데, setup-uv는 v10처럼 큰 번호만 적은 이름이 없어서 끝 번호까지 적어요. --locked는 uv.lock과 pyproject.toml이 안 맞으면 고치지 않고 멈춰요.")

o = d.page("first", P2, "첫 실행은 빨간 X예요")
os_, yy = jobsteps("first", 130, 300, 560)
o.append(window(96, 196, 660, 440, "PR › Checks › test")); o += os_
fl_ = log("first")
t1 = T(800, 196, 1024, [("cmd", "uv run pytest -q"), ("dim", "… (줄였어요)"), ("err", [l for l in fl_ if "ValidationError" in l][0].replace("E   pydantic_core._pydantic_core.", "")), ("err", "dsn"), ("err", "  Field required"), ("err", "secret_key"), ("err", "  Field required")], 29, "실패한 단계의 기록", fade(1), lh=1.7)
o.append(t1.html())
o += [t1.box(2, 3, "dsn", OR), t1.box(2, 5, "secret_key", OR)]
o.append(note_box(96, 690, 1728, "내 컴퓨터에서는 되는데 여기서는 안 돼요. " + b(".env", OR) + "는 레포에 없으니 빈 컴퓨터에도 없어요. 11강에서 일부러 뺐지요.", OR, 2, 37))
o.append(caption(850, "빨간 X는 나쁜 소식이 아니에요. 무엇이 빠졌는지 알려 줘요", 3, size=42))
d.save("first", o, "왼쪽은 PR에서 볼 수 있는 단계 목록이고, 오른쪽은 실패한 단계를 눌렀을 때 나오는 기록이에요. 코드를 받고 패키지를 까는 데까지는 됐어요. pytest를 켜자마자 설정이 없다고 멈췄어요. settings.py가 dsn과 secret_key를 꼭 있어야 하는 값으로 정해 뒀거든요. 오류 줄에서 앞의 긴 이름과 가운데는 줄였어요. 내 컴퓨터에만 있던 것이 무엇인지 하나씩 드러나는 과정이에요." + REALN + DRAWN)

o = d.page("missing", P2, "내 컴퓨터에만 있던 것이 네 가지예요")
o.append(table(96, 196, 1728, [("테스트에 필요한 것", 460), ("내 컴퓨터", 560), ("빈 컴퓨터", 330), ("채우는 방법", 378)],
               [["접속 주소, 비밀 키", ".env 파일", "없어요", "env와 명령 한 줄"], ["PostgreSQL", "my-pg 컨테이너", "없어요", "services"], ["Redis", "my-redis 컨테이너", "없어요", "services"], ["표와 상품 네 개", "강의마다 넣은 SQL 파일", "없어요", "psql 명령"]], 35, 124, attrs=STAGGER(1, 110),
               colors={**{(k, 2): RED for k in range(4)}, **{(k, 3): SRV for k in range(4)}}))
o.append(note_box(96, 850, 1728, "이 목록은 새 동료가 처음 온 날 물어볼 것과 같아요. 파일에 적어 두면 " + b("사람도 컴퓨터도", SRV) + " 그대로 따라 해요.", SRV, 2, 37))
d.save("missing", o, "강의를 따라오며 하나씩 켜고 넣어 둔 것들이에요. 내 컴퓨터에는 늘 있어서 필요하다는 것을 잊고 있었어요. 3파트에서 위에서부터가 아니라 급한 것부터 채워요. PostgreSQL과 Redis를 켜고, 표를 만들고, 마지막에 비밀 키를 만들어요. 다 채운 워크플로 파일은 우리 앱을 켜는 방법을 적은 설명서이기도 해요. 게다가 PR마다 돌려 보니 틀린 채로 남아 있을 수가 없어요.")

# ================================================================ part 3
o = d.page("services", P3, "services에 적으면 데이터베이스를 옆에 켜 줘요")
c1 = C(96, 190, 1130, re.sub(r"options: .*", "options: …", seg("    services:", "    env:")), "test.yml, runs-on 아래", 28, lh=1.55, lang="yml")
o.append(c1.html())
sp, last_ = lspots(c1, [("        image: postgres:18", 5, DB), ("      redis:", 3, RED)])
o += sp
o.append(note_box(1280, 220, 544, "8강의 " + m("docker run", DB) + "을 옮겨 적은 거예요. 이미지, 환경 변수, 포트가 같은 뜻이에요.", DB, 1, 32))
o.append(note_box(1280, 470, 544, "17강의 " + b("my-redis", RED) + "예요. 비밀번호가 없어서 짧아요.", RED, 2, 32))
c2 = C(96, c1.top + c1.h + 30, 1728, seg("    env:\n".rstrip("\n"), "    steps:"), "그 아래", 27, lh=1.65, lang="yml", attrs=fade(3))
o.append(c2.html())
o.append(c2.box(4, 1, "dbname=shop_test", OR))
d.save("services", o, "services는 테스트하는 동안만 옆에 켜 두는 컨테이너예요. POSTGRES_DB를 적으면 그 이름의 데이터베이스를 처음부터 만들어 줘요. ports는 이 컴퓨터의 localhost로 닿게 해 줘요. options 줄은 길어서 점 세 개로 줄였고, 다음 장에서 봐요. env에는 앱이 .env에서 읽던 접속 주소를 적어요. 비밀번호가 그대로 보이지만, 이 데이터베이스는 테스트가 끝나면 사라지고 밖에서 닿을 수도 없어요. PGPASSWORD는 psql이 비밀번호를 묻지 않게 해요. dbname을 shop_test로 적었으니 테스트가 다른 데이터베이스를 건드릴 일도 없어요.", part=("p3", "빈 컴퓨터에 없는 것 채우기"))

o = d.page("ready", P3, "켜졌다고 바로 받을 준비가 된 건 아니에요")
t1 = T(96, 196, 1728, [("cmd", "docker run -d … postgres:18; sleep 0.5; docker exec … psql -h localhost … -c 'SELECT 1'")] + [("err", l.strip()) for l in out("early").split("\n")], 28, "켜고 0.5초 뒤에 물어보면", lh=1.75)
o.append(t1.html())
o.append(t1.box(1, 1, "Connection refused", RED))
yy = t1.top + t1.h + 40
opt = [l for l in YML.split("\n") if "options:" in l][0]
c1 = C(96, yy, 1728, opt.strip(), "test.yml, postgres 아래", 27, lang="yml", attrs=fade(2))
o.append(c1.html())
yy = c1.top + c1.h + 60
o.append(note_box(96, yy, 830, "2초마다 " + m("pg_isready", SRV) + "로 물어보고, 괜찮다고 할 때까지 " + b("다음 단계로 안 가요", SRV) + ".", SRV, 2, 35))
o.append(note_box(990, yy, 834, "이 줄이 없으면 " + b("될 때도 있고 안 될 때도", RED) + " 있어요. 가장 찾기 힘든 실패예요.", RED, 3, 35))
o.append(caption(yy + 220, "가끔만 실패하는 테스트는 사람들이 X를 무시하게 만들어요", 4, size=40))
d.save("ready", o, "PostgreSQL 컨테이너를 켜고 0.5초 뒤에 물어봤어요. 컨테이너는 떴지만 안의 프로그램이 아직 준비 중이라 거절당했어요. 처음 켤 때는 데이터 폴더를 만드느라 몇 초가 걸려요. 어떤 날은 앞 단계가 오래 걸려서 그사이 준비가 끝나고, 어떤 날은 안 끝나요. 코드는 그대로인데 어제는 초록, 오늘은 빨강이면 사람들은 다시 돌리기 버튼만 눌러요. 그러다 진짜 실패도 지나쳐요. health로 시작하는 옵션은 docker run에 쓰는 것과 같아요. 19강의 /health와도 같은 생각이에요. 명령의 점 세 개 자리에는 이름과 비밀번호 옵션이 있어요.")

o = d.page("sql", P3, "표가 없으면 테스트가 한꺼번에 무너져요")
ns = log("no_sql")
t1 = T(96, 196, 1728, [("cmd", "uv run pytest -q"), ("err", next(l for l in ns if "UndefinedTable" in l)), ("dim", "… (줄였어요)"), ("err", ns[-1])], 29, "SQL 파일을 안 넣은 채로", lh=1.7)
o.append(t1.html())
o.append(t1.box(1, 1, 'relation "users" does not exist', RED))
c1 = C(96, t1.top + t1.h + 36, 1130, seg("      - name: 표 만들기", "      - run: echo"), "test.yml, uv sync 다음", 27, lh=1.65, lang="yml", attrs=fade(2))
o.append(c1.html())
o.append(c1.box(3, 3, "ON_ERROR_STOP=1", OR))
o.append(note_box(1280, c1.top + 10, 544, "지금까지 넣은 파일 넷을 " + b("배운 차례대로", DB) + " 넣어요. photos는 products 다음이에요.", DB, 2, 32))
o.append(note_box(1280, c1.top + 220, 544, "psql은 오류가 나도 계속 가요. 이 옵션이 있어야 " + b("거기서 멈춰요", OR) + ".", OR, 3, 32))
o.append(caption(960, "실패가 쏟아지면 맨 처음 오류부터 봐요. 나머지는 대개 따라 넘어진 거예요", 4, size=36))
d.save("sql", o, "데이터베이스는 켜졌는데 안이 비어 있어요. users 표가 없어서 회원 가입이 안 되고, 로그인이 안 되니 거의 모든 테스트가 오류가 났어요. 까닭은 하나예요. for로 파일 네 개를 차례로 넣어요. 20강의 인덱스, 21강과 22강의 사진 표까지예요. 이 컴퓨터에는 psql이 이미 깔려 있어서 docker exec 없이 바로 써요. psql은 기본으로 오류가 나도 다음 줄을 이어 가고 성공했다고 말해요. ON_ERROR_STOP을 켜야 실패한 자리에서 빨간 X가 떠요. SQL 파일을 새로 만들면 여기에도 한 줄 더해요. 14강의 Alembic을 쓰는 팀은 이 자리에 alembic upgrade head를 적어요." + REALN)

o = d.page("key", P3, "비밀 키는 그 자리에서 만들어 쓰고 버려요")
c1 = C(96, 200, 1728, seg("      - run: echo", "      - run: uv run"), "test.yml, pytest 앞", 30, lang="yml")
o.append(c1.html())
o += [c1.box(1, 0, "openssl rand -hex 32", SRV), c1.box(2, 0, '"$GITHUB_ENV"', CLI)]
yy = c1.top + c1.h + 50
o.append(table(96, yy, 1728, [("값", 420), ("파일에 적어도 되나요", 420), ("까닭", 888)],
               [["테스트용 DB 비밀번호", "괜찮아요", "잠깐 켰다 사라지고, 밖에서 못 들어가요"], ["테스트용 비밀 키", "만들어 써요", "매번 새로 만들어도 테스트에는 차이가 없어요"], ["실제 서비스의 비밀번호", "절대 안 돼요", "레포에 한 번 올라가면 지워도 기록에 남아요"], ["외부 서비스의 API 키", "절대 안 돼요", "Settings의 Secrets에 넣고 이름으로만 불러요"]], 32, 108, attrs=STAGGER(3, 110), colors={(0, 1): SRV, (1, 1): SRV, (2, 1): RED, (3, 1): RED}))
o.append(caption(950, "테스트에 진짜 비밀 값이 필요 없게 만들어 두면 샐 것도 없어요", 4, size=38))
d.save("key", o, "토큰을 만들 때 쓰는 SECRET_KEY가 필요해요. 13강에서 치던 openssl로 매번 새로 만들어요. GITHUB_ENV는 다음 단계에 넘겨줄 환경 변수를 적는 파일이에요. 단계마다 터미널을 새로 여는 셈이라, 그냥 export 하면 다음 단계에서는 사라져요. 아래 표는 무엇을 적어도 되는지예요. 우리 테스트는 배송 회사와 메일 회사를 가짜로 바꿔 두어서 진짜 키가 하나도 필요 없어요. 정말 필요하면 GitHub 설정의 Secrets에 넣고 secrets.이름으로 불러요. 그 값은 기록에 별표로 가려져요.")

o = d.page("green", P3, "다 채우면 초록 체크가 떠요")
o.append(window(96, 196, 900, 620, "PR › Checks › test"))
os_, yy = jobsteps("green", 140, 300, 810, lh=76)
o += os_
t1 = T(1040, 196, 784, [("cmd", "uv run pytest -q"), ("ok", log("green")[-1])], 30, "마지막 단계의 기록", fade(2))
o.append(t1.html())
o.append(note_box(1040, 400, 784, "내 컴퓨터의 " + b("66 passed", SRV) + "와 같아요. 이제 누가 올려도 똑같이 돌아가요.", SRV, 2, 36))
o.append(note_box(1040, 590, 784, "앞의 단계는 " + b("준비", CLI) + ", 마지막 한 줄이 " + b("확인", SRV) + "이에요. 다른 프로젝트도 이 모양이에요.", CLI, 3, 36))
o.append(caption(870, "아무것도 없는 컴퓨터에서 켜졌으니, 새 동료의 컴퓨터에서도 켜져요", 4, size=40))
d.save("green", o, "네 가지를 다 채우니 모든 단계가 초록이에요. 옆의 시간은 내 컴퓨터에서 act로 돌린 시간이라 GitHub에서는 더 걸려요. 컴퓨터를 새로 켜고 이미지를 내려받는 시간이 붙거든요. 이 초록 체크는 두 가지를 말해 줘요. 테스트가 통과했다는 것과, 레포에 있는 것만으로 앱을 켤 수 있다는 것이에요. 누군가 파일 하나를 커밋하지 않았다면 내 컴퓨터에서는 되고 여기서는 실패해요." + REALN + DRAWN)

# ================================================================ part 4
o = d.page("red", P4, "같은 PR을 다시 올리면 X가 떠요")
o.append(window(96, 196, 1000, 640, "github.com/haneul/shop-api/pull/12"))
o.append(say(140, 286, "주문 목록의 겹치는 코드 정리", GH, 38, weight=900)); o.append(say(140, 346, "minsu가 main에 병합하려고 해요", SUB, 27, weight=400))
o.append(f'<div style="position:absolute;left:140px;top:410px;width:912px;height:380px;border:2px solid {LINE};border-radius:12px;box-sizing:border-box"></div>')
o += [dot(172, 442, False, 1, 24), say(240, 444, "Some checks were not successful", RED, 32, order=1), say(240, 494, "1 failing check", SUB, 26, order=1, weight=400),
      dot(182, 566, False, 1), say(240, 566, "테스트와 이미지 / test", INK, 28, order=1), say(840, 568, "Details", CLI, 26, order=1), f'<div style="position:absolute;left:142px;top:640px;width:908px;height:2px;background:{LINE}"></div>', btn(172, 688, 300, "Merge pull request", "#B8C7BB")]
o.append(note_box(1150, 210, 674, "테스트를 돌리라고 말한 사람이 없는데도 " + b("병합하기 전에", RED) + " 알려 줘요.", RED, 1, 35))
o.append(note_box(1150, 400, 674, b("Details", CLI) + "를 누르면 어느 테스트가 왜 실패했는지 나와요.", CLI, 2, 35))
o.append(note_box(1150, 590, 674, "동료도 리뷰하는 사람도 " + b("같은 화면", SRV) + "을 봐요. “돌려 봤어요”라고 말할 필요가 없어요.", SRV, 3, 35))
d.save("red", o, "처음의 그 PR을 다시 올렸다고 해 봐요. 이번에는 GitHub이 테스트를 돌리고 PR 화면 아래에 빨간 X를 띄워요. 이름의 앞은 워크플로 이름, 뒤는 job 이름이에요. 병합 버튼이 흐린 까닭은 다음다음 장에서 봐요. 처음에는 X가 있어도 병합할 수 있어요." + DRAWN, part=("p4", "실패하면 병합하지 못하게"))

o = d.page("read", P4, "기록에서는 FAILED 줄부터 찾아요")
rl = log("red")
f2 = [l for l in rl if l.startswith("FAILED")]
t1 = T(96, 196, 1728, [("cmd", "uv run pytest -q"), ("dim", "… (앞은 줄였어요)")] + [("err", f2[0]), ("err", f2[1]), ("dim", "…"), ("err", rl[-1])], 29, "Details › uv run pytest -q", lh=1.75)
o.append(t1.html())
o += [t1.box(1, 3, "test_pages_hold_only_my_orders", OR), t1.box(2, 3, "[15, 14, 13] == [14]", RED)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, b("이름", OR) + "이 무엇이 깨졌는지 말해 줘요. “목록에는 내 주문만”이 깨졌어요.", OR, 1, 36))
o.append(note_box(990, yy, 834, "내 주문은 14번뿐인데 " + b("15번과 13번", RED) + "이 섞였어요. user_id 조건이 빠진 거예요.", RED, 2, 36))
c1 = T(96, yy + 190, 1728, [("cmd", "uv run pytest -q test_order_pages.py")], 28, "고칠 때는 내 컴퓨터에서 그 파일만", fade(3))
o.append(c1.html())
d.save("read", o, "실패한 단계의 기록은 아주 길어요. 맨 아래의 요약에서 FAILED로 시작하는 줄을 먼저 봐요. 파일 이름, 테스트 이름, 무엇이 달랐는지가 한 줄에 있어요. 테스트 이름을 문장처럼 지어 둔 것이 여기서 도움이 돼요. 고칠 때는 GitHub에 올렸다 기다리기를 되풀이하지 말고, 내 컴퓨터에서 그 테스트만 돌리며 고쳐요. 초록이 되면 커밋해서 같은 브랜치에 올려요. PR이 저절로 다시 돌아가요. 터미널에서는 gh pr checks로 결과를, gh run view --log-failed로 실패한 기록만 볼 수도 있어요." + REALN)

o = d.page("block", P4, "X가 있으면 병합 버튼이 안 눌리게 해요")
o.append(window(96, 196, 1040, 640, "Settings › Branches › main"))
RW = [("Require a pull request before merging", "main에 바로 올리지 못하게", True, 1), ("Require status checks to pass before merging", "정한 확인이 초록이어야 병합", True, 1), ("test", "골라 둔 확인", None, 2), ("Do not allow bypassing the above settings", "관리자도 똑같이", True, 3)]
yy = 286
for k, (t, s_, ck, od) in enumerate(RW):
    x = 140 if ck is not None else 220
    if ck is not None:
        o.append(f'<div{fade(od)} style="position:absolute;left:{x}px;top:{yy + 4}px;width:36px;height:36px;border-radius:8px;background:{CLI};display:flex;align-items:center;justify-content:center">' + p("font-size:24px;font-weight:900;color:#FFFFFF", "✓") + "</div>")
        o.append(say(x + 60, yy, t, INK, 29, order=od)); o.append(say(x + 60, yy + 44, s_, SUB, 26, order=od, weight=400)); yy += 128
    else:
        o.append(f'<div{fade(od)} style="position:absolute;left:{x}px;top:{yy - 8}px;width:560px;height:76px;border:3px solid {OR};border-radius:10px;box-sizing:border-box"></div>')
        o.append(say(x + 28, yy + 8, "test", INK, 30, order=od, mono=True)); o.append(say(x + 170, yy + 11, s_, SUB, 26, order=od, weight=400)); yy += 104
o.append(note_box(1190, 210, 634, "터미널과 Git 13강의 " + b("main 보호", CLI) + "에 한 칸을 더 켜는 거예요.", CLI, 1, 34))
o.append(note_box(1190, 380, 634, "목록에는 " + b("지난 7일 안에 초록이었던", OR) + " 확인만 나와요. 그래서 먼저 한 번 통과시켜요.", OR, 2, 34))
o.append(note_box(1190, 600, 634, "무료 계정에서는 " + b("공개 레포", RED) + "에서만 켤 수 있어요.", RED, 3, 34))
o.append(caption(880, "규칙은 사람을 못 믿어서가 아니라, 급한 날의 나를 위해서예요", 4, size=40))
d.save("block", o, "지금까지는 X가 있어도 병합 버튼을 누를 수 있었어요. 레포의 Settings에서 main 브랜치 규칙을 열고, 상태 확인이 통과해야 병합한다는 칸을 켜요. 그리고 어떤 확인을 볼지 골라요. 우리 job 이름인 test예요. GitHub 문서에는 최근 7일 안에 성공한 적이 있는 확인이어야 한다고 적혀 있어요. 그래서 워크플로를 먼저 올려 초록을 한 번 본 다음에 켜요. 비공개 레포에서 이 규칙을 쓰려면 유료 요금제가 필요해요. 2026년 12월에 GitHub 문서에서 확인했어요. job 이름을 나중에 바꾸면 기다리는 이름이 안 와서 병합이 영영 막히니 여기서도 바꿔요." + DRAWN)

o = d.page("loop", P4, "고쳐서 다시 올리면 저절로 다시 돌아요")
ST = [("PR 올리기", "커밋 a1f3", None, CLI), ("테스트", "2 failed", False, RED), ("고치기", "WHERE에 user_id 되살리기", None, CLI), ("같은 브랜치에 push", "커밋 7c20", None, CLI), ("테스트", "66 passed", True, SRV), ("병합", "버튼이 켜져요", None, SRV)]
for k, (n, s_, ok, c_) in enumerate(ST):
    x, y = 96 + (k % 3) * 596, 220 + (k // 3) * 270
    od = 1 + (k > 1) + (k > 3)
    o.append(f'<div{rise(od)} style="position:absolute;left:{x}px;top:{y}px;width:536px;height:190px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF"></div>')
    o.append(say(x + 36, y + 40, n, c_, 38, order=od, weight=900)); o.append(say(x + 36, y + 108, s_, INK, 30, order=od, weight=400))
    if ok is not None:
        o.append(dot(x + 440, y + 40, ok, od, 28))
    if k % 3 < 2:
        o.append(arrow(x + 540, y + 95, x + 592, y + 95, SUB, od, 6, 18))
o.append(note_box(96, 790, 830, "PR을 닫고 새로 열지 않아요. " + b("같은 브랜치", CLI) + "에 올리면 마지막 커밋으로 다시 확인해요.", CLI, 3, 36))
o.append(note_box(990, 790, 834, "에이전트가 쓴 코드도 " + b("똑같이", SRV) + " 이 문을 지나요. 누가 썼는지는 상관없어요.", SRV, 3, 36))
d.save("loop", o, "실패하면 고쳐서 같은 브랜치에 커밋을 더 올려요. pull_request라고 적었기 때문에 커밋이 올라올 때마다 다시 돌아요. 전부 초록이면 병합 버튼이 켜져요. 이 흐름은 코딩 에이전트에게 일을 시킬 때 더 큰 힘이 돼요. 에이전트도 다 했다고 말하고 틀릴 때가 있어요. PR을 올리게 하고 초록이 될 때까지 고치라고 시키면, 사람은 초록이 된 코드만 읽으면 돼요. 커밋 번호는 설명을 위해 지은 거예요.")

# ================================================================ part 5
o = d.page("job", P5, "병합된 코드로 이미지 만들 일을 하나 더 적어요")
c1 = C(96, 190, 1130, seg("  image:"), "test.yml 맨 아래", 24, lh=1.52, lang="yml")
o.append(c1.html())
sp, last_ = lspots(c1, [("    needs: test", 1, SRV), ("    if:", 1, OR), ("      - uses: docker/login", 5, CLI), ("      - uses: docker/build", 6, PUR)])
o += sp
o.append(note_box(1280, 220, 544, m("test", SRV) + "가 초록일 때만 시작해요", SRV, 1, 32))
o.append(note_box(1280, 340, 544, "PR에서는 안 해요. " + b("main에 병합", OR) + "됐을 때만 해요", OR, 2, 32))
o.append(note_box(1280, 500, 544, "이미지 창고에 로그인해요. " + b("ghcr.io", CLI) + "는 GitHub이 주는 창고예요", CLI, 3, 32))
o.append(note_box(1280, 680, 544, "Dockerfile대로 만들어 올려요", PUR, 4, 32))
d.save("job", o, "jobs 아래에 image라는 일을 하나 더 적어요. 원래 job은 서로 상관없이 동시에 돌아요. needs를 적어야 test가 끝나기를 기다리고, 실패하면 시작도 안 해요. if는 이 일을 할 조건이에요. PR에서는 이미지를 만들지 않고, main에 새 코드가 들어왔을 때만 만들어요. 이 컴퓨터는 test를 돌린 컴퓨터와 다른 새 컴퓨터라서 코드를 다시 받아요. 창고는 이미지 저장소예요. Docker Hub처럼 이미지를 올려 두고 어디서나 받아요. 달러 표시와 중괄호 두 개는 GitHub이 채워 주는 값이에요.", part=("p5", "통과한 코드만 이미지로"))

o = d.page("dockerfile", P5, "이미지는 앱과 파이썬을 한 덩어리로 묶은 거예요")
c1 = C(96, 196, 1130, CODE["s217/Dockerfile"].strip(), "Dockerfile", 30, lh=1.75, lang="docker")
o.append(c1.html())
o += [c1.box(1, 0, "astral/uv:python3.15-trixie-slim", CLI), c1.box(2, 3, "uv sync --locked --no-dev", SRV), c1.box(3, 5, '["uv", "run", "--no-dev", "fastapi", "run", "main.py"]', PUR)]
o.append(note_box(1280, 210, 544, "uv와 파이썬이 든 이미지에서 " + b("시작", CLI) + "해요.", CLI, 1, 33))
o.append(note_box(1280, 350, 544, "패키지를 깔아요. pytest는 " + b("빼요", SRV) + ".", SRV, 2, 33))
o.append(note_box(1280, 490, 544, "켤 때 할 명령이에요.", PUR, 3, 33))
yy = c1.top + c1.h + 40
c2 = C(96, yy, 560, CODE["s217/.dockerignore"].strip(), ".dockerignore", 26, lh=1.4, attrs=fade(4))
o.append(c2.html())
o.append(c2.box(5, 3, ".env", RED))
o.append(note_box(720, yy + 20, 1104, "이미지에 넣지 않을 것이에요. " + b(".env가 들어가면", RED) + " 이미지를 받은 사람 누구나 비밀번호를 읽어요.", RED, 5, 35))
o.append(note_box(720, yy + 190, 1104, "두 파일은 나눠 드려요. 한 줄씩 왜 그런지는 " + b("AWS와 GCP 5강", CLI) + "에서 배워요.", CLI, 6, 35))
d.save("dockerfile", o, "Docker 과목에서는 남이 만든 이미지를 받아 썼어요. 이번에는 우리 앱이 든 이미지를 만들어요. Dockerfile은 만드는 방법을 적은 파일이에요. 여섯 줄이고 나눠 드려요. 오늘은 읽을 줄만 알면 돼요. 이 이미지에는 앱 코드, 파이썬, 패키지가 다 들어 있어서 받는 쪽은 Docker만 있으면 켤 수 있어요. dockerignore는 이미지에 넣지 않을 것을 적어요. .env, 올린 사진, 내 컴퓨터용 .venv를 빼요. GitHub의 컴퓨터에는 처음부터 .env가 없지만, 내 컴퓨터에서 만들 때도 있으니 적어 둬요.")

o = d.page("tags", P5, "이름표를 두 개 붙여요")
yy = 210
for k, (t, n, c_, s_) in enumerate(((f"shop-api:latest", "가장 새것", SRV, "병합할 때마다 새 이미지로 옮겨 가요"), (f"shop-api:{S7}…", "그 커밋 하나", PUR, "한번 붙으면 옮기지 않아요"))):
    x = 96 + k * 894
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:{x}px;top:{yy}px;width:834px;height:230px;box-sizing:border-box;border:4px solid {c_};border-radius:18px;background:#FFFFFF"></div>')
    o += [say(x + 40, yy + 30, t, INK, 42, order=1 + k, mono=True), say(x + 40, yy + 104, n, c_, 34, order=1 + k), say(x + 40, yy + 162, s_, SUB, 27, order=1 + k, weight=400)]
for k, (n, s_) in enumerate((("1판", S7), ("2판", FACTS["sha"][1][:7]))):
    o.append(cyl(300 + k * 560, 520, 300, 190, n, PUR, s_, fade(3)))
o.append(arrow(1160, 480, 1040, 520, SRV, 3, 6, 20)); o.append(say(1180, 458, "latest", SRV, 32, order=3, mono=True))
o.append(note_box(1240, 560, 584, "새 이미지가 이상하면 " + b("앞의 번호", PUR) + "로 켜면 돼요. 6파트에서 해 봐요.", PUR, 4, 34))
o.append(note_box(96, 780, 1728, "latest만 있으면 “어제 것”을 가리킬 방법이 없어요. 번호가 커밋이니 " + b("어떤 코드인지", CLI) + "도 git log로 바로 알아요.", CLI, 4, 37))
d.save("tags", o, "같은 이미지에 이름표 두 개를 붙여요. latest는 늘 가장 새 이미지를 가리켜요. 또 하나는 커밋 번호예요. github.sha가 채워 주는 마흔 글자이고, 여기서는 앞의 일곱 글자만 적었어요. Git의 브랜치 이름과 커밋 번호의 관계와 같아요. 브랜치는 움직이고 번호는 안 움직여요. 창고에는 옛 이미지도 그대로 남아 있어서 언제든 다시 받을 수 있어요. 레포 이름이 ghcr.io 뒤에 그대로 들어가는데, 이미지 이름에는 대문자를 못 써요. 내 GitHub 아이디에 대문자가 있으면 소문자로 직접 적어요.")

o = d.page("perm", P5, "열쇠는 그 일에 필요한 만큼만 줘요")
c1 = C(96, 196, 830, "permissions:\n  contents: read", "맨 위: 모든 일에", 32, lh=1.8, lang="yml"); c2 = C(990, 196, 834, "    permissions:\n      contents: read\n      packages: write", "image에만", 32, lh=1.8, lang="yml", attrs=fade(1))
o += [c1.html(), c2.html(), c1.box(1, 1, "read", SRV), c2.box(2, 2, "packages: write", OR)]
yy = c2.top + c2.h + 56
o.append(note_box(96, yy, 830, b("GITHUB_TOKEN", CLI) + "은 GitHub이 일마다 만들어 주는 열쇠예요. 일이 끝나면 못 써요. 우리가 넣을 비밀 값은 없어요.", CLI, 3, 34))
o.append(note_box(990, yy, 834, "테스트에는 남의 PR 코드도 들어와요. 읽기만 되는 열쇠라면 " + b("나쁜 코드가 돌아도", RED) + " 우리 창고를 못 바꿔요.", RED, 4, 34))
o.append(table(96, yy + 230, 1728, [("권한을 넓게 주면", 864), ("좁게 주면", 864)], [["테스트 도구 하나가 해킹돼도 이미지가 바뀌어요", "바꿀 수 있는 것은 이미지 만드는 일 하나뿐이에요"]], 33, 110, attrs=fade(5), colors={(0, 0): RED, (0, 1): SRV}))
d.save("perm", o, "워크플로에는 GITHUB_TOKEN이라는 열쇠가 저절로 들어와요. permissions는 이 열쇠로 무엇을 할 수 있는지예요. 맨 위에 읽기만 된다고 적고, 이미지를 올리는 일에만 packages 쓰기를 더해요. packages가 이미지 창고예요. 안쪽에 적으면 위에 적은 것을 대신하니 contents 읽기도 다시 적어요. 13강에서 고객과 관리자의 권한을 나눈 것과 같은 생각이에요. uses로 가져온 액션도 이 열쇠를 볼 수 있으니, 필요 없는 권한은 처음부터 안 줘요.")

o = d.page("public", P5, "처음 올린 이미지는 나만 볼 수 있어요")
o.append(window(96, 196, 1000, 560, "내 프로필 › Packages › shop-api › Package settings"))
o += [say(140, 292, "shop-api", GH, 40, weight=900, mono=True), btn(400, 296, 130, "Private", "#E8E5DC", INK, None, 48),
      f'<div style="position:absolute;left:140px;top:400px;width:912px;height:300px;border:3px solid {RED};border-radius:12px;box-sizing:border-box"></div>', say(176, 430, "Danger Zone", RED, 32), say(176, 500, "Change package visibility", INK, 30, order=1), say(176, 546, "누구나 받을 수 있게 바꿔요", SUB, 26, order=1, weight=400), btn(720, 510, 290, "Change visibility", "#F6F8FA", RED, 1)]
o.append(note_box(1150, 210, 674, "레포가 공개여도 이미지는 " + b("비공개로 시작", OR) + "해요. 그래서 받을 때 거절당해요.", OR, 1, 34))
o.append(note_box(1150, 400, 674, "공개로 바꾸면 " + b("로그인 없이", SRV) + " 받아요. 안에 든 것은 어차피 공개 레포의 코드예요.", SRV, 2, 34))
o.append(note_box(1150, 610, 674, "공개로 바꾼 이미지는 " + b("다시 비공개로 못 바꿔요", RED) + ". 비밀 값이 없는지 먼저 봐요.", RED, 3, 34))
o.append(caption(830, "회사 이미지라면 비공개로 두고, 받는 쪽에서 로그인해요", 4, size=40))
d.save("public", o, "첫 이미지가 올라가면 프로필의 Packages에 나타나요. GitHub 문서에는 처음 올린 패키지는 비공개라고 적혀 있어요. Package settings의 맨 아래에서 공개로 바꿔요. 이름을 한 번 더 적으라고 물어봐요. 한번 공개하면 비공개로 되돌릴 수 없다고 문서에 나와 있으니, 이미지에 .env가 안 들어갔는지 먼저 확인해요. 비공개로 두고 싶다면 받는 컴퓨터에서 docker login ghcr.io를 해요. 이때 비밀번호 자리에는 read:packages 권한만 있는 토큰(classic)을 넣어요." + DRAWN)

# ================================================================ part 6
o = d.page("compose", P6, "받아서 켜는 방법도 파일로 적어요")
c1 = C(96, 190, 1130, CODE["s217/compose.yml"].strip(), "compose.yml", 26, lh=1.62, lang="yml")
o.append(c1.html())
sp, last_ = lspots(c1, [("    image:", 1, PUR), ("    env_file:", 1, RED), ("    environment:", 4, DB), ("  app:", 4, SRV)])
o += sp
o.append(note_box(1280, 200, 544, "창고의 이미지예요. TAG를 안 주면 " + b("latest", PUR) + "예요", PUR, 1, 31))
o.append(note_box(1280, 330, 544, "비밀 값은 " + b("켤 때", RED) + " 내 .env에서 넣어요", RED, 2, 31))
o.append(note_box(1280, 460, 544, "컨테이너 안의 localhost는 자기 자신이에요. " + b("내 컴퓨터", DB) + "를 부르는 이름으로 바꿔요", DB, 3, 31))
o.append(note_box(1280, 680, 544, "같은 이미지로 작업자와 서버를 " + b("둘 다", SRV) + " 켜요", SRV, 4, 31))
d.save("compose", o, "Docker 과목 2강의 compose.yml이에요. worker가 먼저이고, app은 worker의 설정을 그대로 물려받아 명령과 포트만 바꿔요. extends가 물려받는다는 뜻이에요. TAG 옆의 :-latest는 TAG가 없으면 latest를 쓰라는 뜻이에요. platform 줄은 M 칩 Mac에서도 받게 해 줘요. GitHub의 컴퓨터는 인텔 방식이라 이미지도 그 방식으로 만들어지거든요. DSN에는 .env의 값 뒤에 host를 한 번 더 적었어요. 같은 이름이 두 번 나오면 뒤의 것을 써요. host.docker.internal은 21강의 nginx에서 본 이름이에요. my-pg와 my-redis는 지금처럼 따로 켜 둬요. 올린 사진은 내 폴더에 이어 둬서 컨테이너를 바꿔도 남아요.", part=("p6", "받아서 켜고, 되돌리기"))

o = d.page("up", P6, "새 코드가 두 명령으로 켜져요")
t1 = T(96, 196, 1728, [("cmd", "docker compose pull"), ("dim", "… (받는 과정은 줄였어요)"), ("ok", out("pull").split("\n")[-1].strip()), ("cmd", "docker compose up -d"), ("dim", "… (줄였어요)")]
       + [("ok", l.strip()) for l in out("up", 0).split("\n") if l.endswith("Started")] + [("cmd", "curl localhost:8000/health"), ("ok", out("up", 2)), ("cmd", "curl localhost:8000/"), ("ok", out("up", 3))], 28, "내 컴퓨터에서", lh=1.6)
o.append(t1.html())
o.append(t1.box(2, [i for i, r in enumerate(t1.rows) if "2판" in r[1]][0], "쇼핑몰 상품 목록 2판이에요", PUR))
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "git pull도 uv sync도 안 했어요. " + b("테스트를 지난 코드", SRV) + "로 만든 이미지를 켰어요.", SRV, 1, 36))
o.append(note_box(990, yy, 834, "실제 서버에서도 " + b("똑같은 두 줄", PUR) + "이에요. 서버를 빌리는 법은 AWS와 GCP 과목에 있어요.", PUR, 2, 36))
d.save("up", o, "pull은 창고에서 새 이미지를 받고, up은 바뀐 것이 있으면 컨테이너를 새로 만들어요. -d는 뒤에서 켜 두라는 뜻이에요. 19강의 /health로 데이터베이스까지 닿는지 확인해요. 첫 화면 글자를 2판으로 바꾼 커밋이 병합된 뒤라 새 글자가 나와요. 여기서는 내 컴퓨터가 서버 노릇을 했어요. 서버가 이 두 줄을 스스로 치게 만들면 완전히 자동이 돼요. 그 일은 서비스마다 방법이 달라서 AWS와 GCP 과목에 있어요. 켠 다음 서버가 답하기까지 5초쯤 걸려서, 잠깐 기다렸다가 curl을 쳤어요. 결과는 창고를 내 컴퓨터에 하나 만들어 실행한 것이고, 주소만 ghcr.io로 바꿔 적었어요.")

o = d.page("back", P6, "이상하면 앞의 번호로 다시 켜요")
t1 = T(96, 196, 1728, [("cmd", f"TAG={SHA} docker compose up -d"), ("dim", "… (줄였어요)"), ("cmd", "curl localhost:8000/"), ("ok", out("back", 1))], 28, "바로 앞 이미지로", lh=1.8)
o.append(t1.html())
o += [t1.box(1, 0, "TAG=" + SHA, PUR), t1.box(2, 3, FACTS["root_old"], SRV)]
yy = t1.top + t1.h + 60
o.append(note_box(96, yy, 830, "코드를 고치고 다시 만들 때까지 기다리지 않아요. " + b("이미 만들어 둔 것", PUR) + "을 켜요.", PUR, 1, 36))
o.append(note_box(990, yy, 834, "번호는 " + m("git log", CLI) + "나 창고의 이미지 목록에서 봐요. 마흔 글자를 다 적어요.", CLI, 2, 36))
yy += 210
for k, (n, c_) in enumerate((("되돌리기", PUR), ("까닭 찾기", OR), ("고친 PR", CLI), ("새 이미지", SRV))):
    o.append(nbox(96 + k * 446, yy, 380, 110, n, c_, None, 3, fs=36, mono=False))
    if k < 3:
        o.append(arrow(96 + k * 446 + 384, yy + 55, 96 + k * 446 + 442, yy + 55, SUB, 3, 6, 18))
o.append(caption(yy + 170, "먼저 되돌려 고객을 쉬게 하고, 까닭은 그다음에 찾아요", 4, size=40))
d.save("back", o, "새 판이 이상할 때 가장 빠른 방법은 앞의 이미지를 켜는 거예요. TAG에 커밋 번호를 적으면 compose.yml이 그 이미지를 써요. 명령 앞에 이름=값을 적으면 그 명령에만 쓰는 환경 변수가 돼요. 5초쯤 기다렸다가 물어보니 1판의 글자가 다시 나왔어요. 이런 일을 롤백이라고 불러요. 되돌린 다음에 코드를 고쳐 PR을 올리고, 새 이미지가 나오면 그걸로 켜요. main을 그대로 두면 다음 병합 때 문제가 다시 나가니 고치거나 git revert로 되돌리는 PR도 올려요. 결과는 로컬에서 실행한 거예요.")

o = d.page("tables", P6, "코드는 되돌려도 표는 안 돌아가요")
o.append(table(96, 196, 1728, [("새 판에서 표를 이렇게 바꾸면", 700), ("앞의 이미지로 되돌렸을 때", 1028)],
               [["칸을 하나 더해요 (기본값 있음)", "옛 코드는 모르는 칸이라 그냥 지나가요"], ["칸 이름을 바꿔요", "옛 코드가 옛 이름을 찾다 오류가 나요"], ["칸을 지워요", "값도 사라져서 되돌릴 수 없어요"]], 35, 126, attrs=STAGGER(1, 120), colors={(0, 1): SRV, (1, 1): RED, (2, 1): RED}))
yy = 700
o.append(note_box(96, yy, 830, "22강의 " + m("photos_status.sql", DB) + "은 첫째 줄이에요. 기본값 덕분에 앞뒤 코드가 다 돌아요.", SRV, 2, 35))
o.append(note_box(990, yy, 834, "지울 때는 " + b("두 번에 나눠요", OR) + ". 안 쓰는 코드를 먼저 내보내고, 며칠 뒤에 칸을 지워요.", OR, 3, 35))
o.append(caption(yy + 190, "표를 바꾸는 SQL은 새 이미지를 켜기 전에 넣어요. compose가 대신해 주지 않아요", 4, size=38))
d.save("tables", o, "이미지는 번호만 바꾸면 돌아가지만 데이터베이스는 하나예요. 그래서 표를 바꾸는 일은 옛 코드와 새 코드가 모두 돌아가는 모양으로 해요. 더하는 것은 안전하고, 이름을 바꾸거나 지우는 것은 위험해요. 새 판을 켜는 잠깐 동안에도 옛 서버와 새 서버가 함께 돌 수 있어서 같은 규칙이 필요해요. 오늘의 흐름에서 SQL은 저절로 들어가지 않아요. 새 이미지를 켜기 전에 직접 넣어요. 테스트에서는 워크플로의 표 만들기 단계가 넣어 줘요. 14강의 Alembic을 쓰면 어디까지 넣었는지 표에 적어 줘서 이 일이 편해져요.")

o = d.page("more", P6, "팀에서는 여기에 이런 것을 더해요")
MORE = [("글 모양 검사", "ruff 같은 도구로 안 쓰는 import와 오타를 테스트보다 먼저 잡아요", CLI), ("받은 것 다시 쓰기", "setup-uv가 받은 패키지를 담아 둬서 다음에는 더 빨라요", SRV), ("버전 올리기", "Dependabot이 새 버전으로 바꾸는 PR을 올리고, 우리 테스트가 확인해요", PUR), ("화면까지 테스트", "브라우저를 움직이는 테스트도 같은 자리에 들어가요. 25강에서 해요", OR), ("알림", "main이 빨개지면 팀 채팅에 알려요. 빨간 main은 가장 먼저 고쳐요", RED)]
for k, (n, s_, c_) in enumerate(MORE):
    y = 206 + k * 134
    o.append(f'<div{rise(1 + (k > 1) + (k > 3))} style="position:absolute;left:96px;top:{y}px;width:10px;height:100px;border-radius:5px;background:{c_}"></div>')
    o.append(say(136, y + 24, n, c_, 38, order=1 + (k > 1) + (k > 3), weight=900)); o.append(say(500, y + 28, s_, INK, 33, order=1 + (k > 1) + (k > 3), weight=400))
o.append(caption(910, "처음부터 다 넣지 않아요. 테스트 하나를 저절로 돌리는 것이 가장 큰 차이예요", 4, size=38))
d.save("more", o, "오늘 만든 것만으로도 가장 큰 문제는 막았어요. 팀이 커지면 하나씩 더해요. 글 모양 검사는 몇 초면 끝나니 맨 앞에 둬요. setup-uv는 받은 패키지를 담아 두었다가 다시 쓰는 기능이 처음부터 켜져 있어요. Dependabot은 GitHub의 기능으로, 쓰는 패키지에 새 버전이 나오면 PR을 올려 줘요. 테스트가 저절로 도니 안심하고 병합할 수 있어요. 확인이 10분을 넘기기 시작하면 사람들이 안 기다리니, 느린 것은 병합 뒤에 따로 돌려요.")

d.trouble([("Actions 탭에 아무것도 안 떠요", "폴더 이름이 달라요", ".github/workflows/ 안에 두기"), ("Field required (dsn, secret_key)", "빈 컴퓨터에는 .env가 없어요", "env와 비밀 키 만드는 줄 더하기"), ("Connection refused, 5432", "services나 --health 줄이 없어요", "postgres의 options 확인하기"), ('relation "photos" does not exist', "SQL 파일을 빼먹었어요", "표 만들기 단계에 파일 이름 더하기"),
           ("repository name must be lowercase", "아이디나 레포 이름에 대문자가 있어요", "tags에 소문자로 직접 적기"), ("denied (docker compose pull)", "이미지가 비공개예요", "Change visibility 또는 docker login"), ("병합 규칙 목록에 test가 없어요", "아직 초록인 적이 없어요", "워크플로를 먼저 한 번 통과시키기")],
          "오늘 자주 만나는 화면이에요. Actions 탭에 아무것도 없으면 파일 자리부터 봐요. 점으로 시작하는 .github이고, workflows는 끝에 s가 있어요. yml의 띄어쓰기가 틀리면 Actions 탭에 파일이 잘못됐다는 오류가 떠요. 이미지 이름에 대문자가 있으면 만드는 단계에서 멈춰요. 이때는 github.repository 자리에 소문자로 아이디/shop-api를 직접 적어요. pull에서 denied가 나오면 이미지가 아직 비공개이거나 이름이 틀린 거예요.")
d.recap([("PR마다 저절로 확인할 때", "on: pull_request", ".github/workflows/test.yml", CLI),
         ("테스트에 데이터베이스가 필요할 때", "services", "postgres:18 + --health-cmd pg_isready", DB),
         ("실패한 코드를 막을 때", "main 보호", "Require status checks → test", RED),
         ("통과한 것만 다음으로 보낼 때", "needs", "needs: test, if: push", SRV),
         ("앞의 판으로 되돌릴 때", "커밋 번호 이름표", "TAG=커밋_번호 docker compose up -d", PUR)],
        "24강에서는 사진 기능을 다른 서버로 떼어 봐요. 좋아지는 것과 나빠지는 것을 하나씩 재요.",
        "언제 무엇을 쓰는지 한 표에 모았어요. 해 보기는 ruff를 끼워 넣는 거예요. uv add --dev ruff를 하고, uv run ruff check --select F --fix .으로 지금 있는 것부터 고쳐요. 그다음 pytest 앞에 uv run ruff check --select F . 한 줄을 더해요. 일부러 안 쓰는 import를 하나 넣고 PR을 올려서 빨간 X가 뜨는지 봐요. 그다음 지우고 다시 올려요. 끝낸 코드는 커밋해요.")
d.cheatsheet("테스트부터 배포까지", ("워크플로 파일", CLI, [("on: pull_request", "PR에 커밋이 올 때마다"), ("push: branches: [main]", "main에 병합될 때"), ("uses: 이름@버전", "남이 만든 묶음 쓰기"), ("run: 명령", "터미널 명령 치기"), ('>> "$GITHUB_ENV"', "다음 단계에 값 넘기기"), ("needs: test", "test가 초록일 때만")]),
             ("터미널", PUR, [("gh pr checks", "PR의 확인 결과 보기"), ("gh run view --log-failed", "실패한 기록만 보기"), ("docker compose pull", "새 이미지 받기"), ("docker compose up -d", "뒤에서 켜기"), ("TAG=번호 docker compose up -d", "그 번호로 켜기"), ("docker compose down", "모두 끄기")]),
             "오늘 쓴 것만 모았어요. 왼쪽은 워크플로 파일에 적는 말이고 오른쪽은 터미널에서 치는 명령이에요. gh로 시작하는 명령은 레포 폴더에서 쳐요. compose 명령은 compose.yml이 있는 폴더에서 쳐요.", kw=(430, 440))

ORDER = ["cover", "toc", "tidy", "leak", "knew", "map", "file", "steps", "first", "missing", "services", "ready", "sql", "key", "green", "red", "read", "block", "loop", "job", "dockerfile", "tags", "perm", "public",
         "compose", "up", "back", "tables", "more", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Warning", RED, "테스트를 안 돌린 병합 하나", "tidy", "map"), ("Code", CLI, "빈 컴퓨터에 시킬 일 적기", "file", "missing"), ("Archive", DB, "빈 컴퓨터에 없는 것 채우기", "services", "green"),
                 ("Lock", RED, "실패하면 병합하지 못하게", "red", "loop"), ("Link", SRV, "통과한 코드만 이미지로", "job", "public"), ("Clock", PUR, "받아서 켜고, 되돌리기", "compose", "more")],
         "동료의 병합 하나로 고객에게 남의 주문이 보이는 장면에서 시작해요. 2파트와 3파트에서 GitHub의 빈 컴퓨터가 우리 테스트를 돌리게 만들어요. 빠진 것을 하나씩 채워요. 4파트에서 실패한 PR의 병합을 막아요. 5파트는 통과한 코드로 이미지를 만드는 일이고, 6파트에서 그 이미지를 받아 켜고 앞의 판으로 되돌려 봐요. 끝에는 막힐 때 보는 표와 한 장 요약이 있어요.")
