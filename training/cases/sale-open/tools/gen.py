"""특강용 슬라이드를 만들어요. 측정 결과는 README.md에서, 코드는 start와 solution에서 읽어요.

숫자와 출력은 4코어 2.1GHz Linux 컴퓨터에서 실행한 결과이고 README의 표와 같아요.
색은 고객 파랑, 서버 초록, 데이터베이스 갈색, 느린 곳 빨강, 눈여겨볼 곳 주황으로 나눠요.
사용법(사례 폴더에서): python3 tools/gen.py slides && node ../../tools/build_player.js slides sale-open-slides.html
"""
import base64, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
from apideck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "10시에 할인 판매를 시작하자 상품 화면까지 느려졌어요", subject="백엔드", n=1, course="문제 해결 사례", created="2027-01-02T09:00:00Z")
README = open(os.path.join(CASE, "README.md"), encoding="utf-8").read()
P = ["1. 상황", "2. 증상", "3. 추측", "4. 원인", "5. 고치기", "6. 다시 만든다면"]


def read(*name):
    return open(os.path.join(CASE, *name), encoding="utf-8").read()


def output(nth):
    """README에 적은 load.py 출력을 가져와요. 슬라이드와 글의 숫자가 항상 같아요."""
    found = [body for lang, body in re.findall(r"^```(\w*)\n(.*?)^```$", README, re.M | re.S) if not lang and body.startswith("고객 ")]
    return found[nth].rstrip("\n").split("\n")


def load_rows(nth, slow):
    return [("cmd", "uv run load.py 200")] + [("dim" if k == 0 else "err" if slow and k in (1, 2) else "ok" if k in (1, 2) else "out", l) for k, l in enumerate(output(nth))]


def picture(name, x, y, w, order=None):
    data = base64.b64encode(open(os.path.join(CASE, "img", name), "rb").read()).decode()
    return f'<img{rise(order) if order else ""} src="data:image/png;base64,{data}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;border-radius:12px;border:3px solid {LINE};box-sizing:border-box">'


def task(o, minutes, text):
    """장 아래의 할 일 한 줄"""
    o.append(f'<div style="position:absolute;left:96px;top:930px;width:1500px;display:flex;align-items:center;gap:24px"><p style="flex:none;padding:8px 20px;border-radius:10px;background:{OR};color:#FFFFFF;font-size:28px;font-weight:700">{minutes}</p>'
             + p(f"font-size:34px;font-weight:700;color:{INK};word-break:keep-all", text) + "</div>")


# ------------------------------------------------------------- 표지
art = []
for k, (t, s_, c_) in enumerate((("평소", "몇 ms", lt(SRV)), ("10시 직후", "0.5초", lt(RED)))):
    art.append(f'<div{rise(1 + k)} style="position:absolute;left:1120px;top:{330 + k * 210}px;width:620px;height:166px;box-sizing:border-box;border-radius:16px;background:#2A3342;border:3px solid {c_ if k else "#475164"};display:flex;align-items:center;justify-content:space-between;padding:0 44px">'
               + p("font-size:38px;font-weight:700;color:#F6F5F1", t) + p(f"font-size:56px;font-weight:900;color:{c_}", s_) + "</div>")
d.cover(["10시에 할인 판매를", "시작하자 상품 화면까지", "느려졌어요"], ["같은 상황을 내 컴퓨터에서 재현해", "원인을 찾고, 고치고, 다시 설계해요"], art,
        "평소에는 몇 밀리초면 끝나던 상품 조회가 할인 판매를 시작한 직후에는 0.5초쯤 걸려요. 오늘은 각자 컴퓨터에서 이 쇼핑몰을 켜고 원인을 찾아봐요. 원인은 중간에 직접 확인할 거라서 미리 말하지 않을게요. 진행하면서 관찰한 것을 적어 두세요. 모두 90분이에요.")
f = os.path.join(sys.argv[1], "cover.html")
s = open(f, encoding="utf-8").read()
assert "백엔드 1강" in s
open(f, "w", encoding="utf-8").write(s.replace("백엔드 1강", "백엔드"))

# ------------------------------------------------------------- 1. 상황
o = d.page("shop", P[0], "매주 토요일 10시에 할인 판매를 시작하는 문구 쇼핑몰")
o.append(nbox(96, 330, 300, 170, "고객", CLI, "10시에 몰려요", fs=38, mono=False))
o.append(arrow(410, 380, 640, 380, CLI, None, 5, 18)); o.append(say(440, 316, m("/popular", CLI), CLI, 28))
o.append(arrow(410, 460, 640, 460, CLI, None, 5, 18)); o.append(say(420, 480, m("/products/812", CLI), CLI, 26))
o.append(nbox(660, 290, 420, 250, "쇼핑몰 서버", SRV, "데이터베이스 연결 10개", fs=38, mono=False))
o.append(arrow(1096, 350, 1330, 270, RDC, None, 5, 18)); o.append(arrow(1096, 480, 1330, 560, DB, None, 5, 18))
o.append(cyl(1350, 190, 474, 170, "Redis", RDC, "인기 목록을 60초 캐시"))
o.append(cyl(1350, 470, 474, 190, "PostgreSQL", DB, "상품 3,000개, 주문 100만 건"))
o.append(note_box(96, 730, 840, "인기 목록은 캐시가 없으면 " + b("주문 100만 건을 집계", OR) + "해요. 하나만 실행하면 100ms쯤 걸려요.", OR, 1, 34))
o.append(note_box(990, 730, 834, "상품 상세는 상품 번호로 " + b("한 행만 조회", SRV) + "해서 몇 ms면 끝나요.", SRV, 1, 34))
task(o, "10분", "시작 코드를 받아 데이터베이스와 서버를 켜요")
d.save("shop", o, "지난 토요일 10시 직후에 상품 화면이 늦게 뜬다는 문의가 들어왔어요. 담당자가 10시 1분에 열어 봤을 때는 바로 떴고, 서버 로그에 오류도 없었어요. 그림에서는 두 API가 데이터베이스 연결 10개를 함께 쓴다는 점을 설명해 주세요. 원인은 아직 말하지 않아요. 수강생은 docker compose up -d --wait와 uv run fastapi run main.py를 차례로 실행해요.", ("p1", "상황"))

# ------------------------------------------------------------- 2. 증상
o = d.page("measure", P[1], "고객 200명이 몰릴 때의 응답 시간 재기")
t1 = T(96, 200, 1728, load_rows(0, True), 32, "두 번째 터미널", lh=1.65)
o += [t1.html(), t1.rows_band(1, 3, 3, RED), t1.rows_band(2, 4, 4, SRV)]
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "평소 몇 ms인 상품 상세의 중앙값이 0.3초, " + b("p95가 0.5초", RED) + "를 넘었어요.", RED, 1, 36))
o.append(note_box(990, yy, 834, "실패한 요청은 없어요. " + b("오류 수만 보는 모니터링", SRV) + "으로는 알 수 없어요.", SRV, 2, 36))
task(o, "15분", "각자 측정하고, 느려진 것과 그대로인 것을 적어요")
d.save("measure", o, "load.py를 실행하면 5초 뒤에 판매를 시작하고, 그 순간 고객 200명이 인기 목록을 한꺼번에 요청해요. 이어서 1초 안에 고객마다 상품을 하나씩 열어요. p95는 요청 100개를 빠른 순서로 세웠을 때 95번째 요청이 걸린 시간이고, 부하 테스트 강의에서는 느린 5%라고 불렀어요. 컴퓨터마다 숫자가 다르니 슬라이드의 값과 맞추려 하지 말고, 요청이 하나일 때와 얼마나 차이 나는지 비교하게 하세요.", ("p2", "증상"))

o = d.page("screen", P[1], "고객 화면에는 \"불러오는 중이에요\"만 보여요")
o.append(picture("before.png", 96, 190, 720))
o.append(note_box(900, 230, 900, "판매를 시작하고 0.35초 지난 화면이에요. 할인 상품이 아직 뜨지 않았어요.", RED, None, 38))
o.append(note_box(900, 420, 900, "브라우저에서 세 번 쟀을 때 상품이 뜨기까지 " + b("247~493ms", RED) + " 걸렸어요.", RED, 1, 38))
t2 = T(900, 620, 924, [("cmd", "uv run load.py 200 15")], 32, "15초 뒤에 판매 시작하기")
o.append(f'<div{rise(1)} style="position:absolute;left:0;top:0">{t2.html()}</div>')
task(o, "함께", "브라우저로 127.0.0.1:8000을 열어 두고 다시 실행해요")
d.save("screen", o, "0.5초라는 숫자만으로는 얼마나 느린지 짐작하기 어려워요. 브라우저를 열어 두고 15초 뒤에 판매가 시작되게 해서, 고객이 보는 화면을 직접 확인하게 하세요. 할인 상품은 고객이 누른 것처럼 판매를 시작하고 0.2초 뒤에 자동으로 열려요. 인기 상품 칸에는 새 목록이 올 때까지 기존 목록이 보여요.")

# ------------------------------------------------------------- 3. 추측
o = d.page("guess", P[2], "의심되는 원인과 확인 방법")
o.append(table(96, 200, 1728, [("의심되는 원인", 760), ("확인 방법", 968)],
               [["서버 프로세스가 부족해요", "프로세스를 늘리고 같은 조건으로 다시 재요"], ["상품 상세 SQL이 느려요", "데이터베이스의 느린 SQL 로그에서 찾아요"],
                ["데이터베이스 연결이 부족해요", "어떤 SQL이 연결을 오래 쓰는지 봐요"], ["인기 목록 캐시가 만료돼요", "집계 SQL을 몇 번 실행했는지 세요"]],
               36, 118, attrs=STAGGER(1, 90)))
task(o, "10분", "조마다 세 개 이상 적은 다음 표와 비교해요")
d.save("guess", o, "표가 나오기 전에 조마다 의심되는 원인을 적게 하세요. 한 번 누르면 예시 네 개가 나와요. 확인할 방법이 떠오르지 않는 것은 뒤로 미루게 해요. 서버부터 늘려 보자는 의견이 자주 나오니 다음 장에서 바로 확인해요.", ("p3", "추측"))

o = d.page("workers", P[2], "프로세스를 네 개로 늘리고 다시 재기")
t1 = T(96, 200, 1728, [("cmd", "uv run fastapi run main.py --workers 4")], 30, "첫 번째 터미널")
o.append(t1.html())
yy = t1.top + t1.h + 60
o.append(say(96, yy, "상품 상세 p95", SUB, 32))
for k, (t_, v_, c_) in enumerate((("프로세스 한 개", 537, SRV), ("프로세스 네 개", 864, RED))):
    y = yy + 76 + k * 130
    o.append(say(96, y + 18, t_, INK, 36))
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:420px;top:{y}px;width:{v_ * 1.2:.0f}px;height:88px;background:{c_};border-radius:10px"></div>')
    o.append(say(440 + v_ * 1.2, y + 14, f"{v_}ms", c_, 44, None, k + 1, 900))
o.append(note_box(96, yy + 370, 1728, "프로세스 부족이 원인이었다면 줄었어야 하는 값이에요. " + b("원인은 다른 곳에 있어요", RED) + ".", RED, 3, 38))
task(o, "5분", "서버를 프로세스 한 개로 다시 켜요")
d.save("workers", o, "프로세스를 네 배로 늘렸는데 오히려 더 느려졌어요. 숫자는 다섯 번 잰 p95의 중앙값이에요. 인기 목록의 p95는 494밀리초에서 1,965밀리초로 네 배 가까이 늘었어요. 왜 더 느려졌는지는 원인을 찾은 뒤에 다시 물어보세요. 서버를 프로세스 한 개로 다시 켰는지 확인하고 다음 장으로 넘어가요.")

# ------------------------------------------------------------- 4. 원인
o = d.page("slowlog", P[3], "판매를 시작한 뒤 남은 느린 SQL 로그")
log = [l.rstrip() for l in re.search(r"^```\n(db-1.*?)^```$", README, re.M | re.S)[1].rstrip("\n").split("\n")]
short = [re.sub(r"^db-1  \| 2027-01-02 (\S+) UTC \[\d+\] LOG:  duration: ([\d.]+) ms.*", lambda g: f"{g[1]}   {g[2]:>7} ms", l) for l in log]
t1 = T(96, 200, 900, [("cmd", "docker compose logs db --since 20s | grep duration")] + [("ok" if k == 0 else "err", l) for k, l in enumerate(short)], 28, "느린 SQL 로그 · 시각과 걸린 시간", lh=1.55)
o.append(t1.html())
o.append(note_box(1060, 250, 764, "첫 줄은 판매 전에 하나만 실행한 집계예요. " + b("85ms", SRV) + " 걸렸어요.", SRV, 1, 36))
o.append(note_box(1060, 430, 764, "나머지는 판매를 시작한 뒤 동시에 실행한 열 개예요. " + b("400~700ms", RED) + "씩 걸렸어요.", RED, 2, 36))
o.append(note_box(1060, 610, 764, "모두 인기 목록을 집계하는 SQL이에요. " + b("상품 상세 SQL은 없어요", OR) + ".", OR, 3, 36))
task(o, "15분", "로그를 읽고 원인을 한 문장으로 적어요")
d.save("slowlog", o, "이 데이터베이스는 0.05초 넘게 걸린 SQL을 로그에 남겨요. 슬라이드에는 시각과 걸린 시간만 옮겼어요. grep duration 대신 grep -A 5 duration을 쓰면 실행한 SQL도 볼 수 있어요. 상품 상세 SQL을 의심한 조가 있다면 여기서 후보에서 빼게 하세요.", ("p4", "원인"))

o = d.page("why", P[3], "집계 10개가 연결을 모두 쓰는 동안 상품 상세는 기다려요")
o.append(say(96, 196, "데이터베이스 연결 10개", DB, 32))
for k in range(10):
    o.append(block(96 + k * 174, 256, 156, 130, "집계", RED, 1, 34, DELAY(k * 50)))
o.append(say(96, 440, "세마포어에서 기다리는 요청", CLI, 32))
for k in range(10):
    hot = k % 3 == 2
    o.append(block(96 + k * 174, 500, 156, 100, "상품" if hot else "목록", CLI if hot else GRAY, 2, 30, DELAY(k * 50)))
o.append(note_box(96, 660, 830, "캐시가 없을 때 먼저 통과한 요청 10개가 " + b("같은 집계를 각자 실행해요", RED) + ".", RED, 3, 35))
o.append(note_box(990, 660, 834, "상품 조회는 몇 ms면 되지만, " + b("앞의 집계가 끝나야", CLI) + " 시작해요.", CLI, 3, 35))
o.append(say(96, 820, "캐시 스탬피드(cache stampede), 우리말로 캐시 쇄도", INK, 38, None, 4, 700))
d.save("why", o, "윗줄은 데이터베이스 연결 10개, 아랫줄은 세마포어에서 기다리는 요청이에요. 첫 집계가 끝나 목록을 저장하기 전까지는 어느 요청이 확인해도 캐시가 없어요. 그래서 먼저 통과한 10개가 똑같은 집계를 시작해요. 프로세스가 네 개면 연결도 프로세스마다 10개씩 생겨 같은 집계를 40개까지 동시에 실행해요. 앞에서 프로세스를 늘렸을 때 더 느려진 이유예요. 이 현상을 캐시 스탬피드라고 해요.")

# ------------------------------------------------------------- 5. 고치기
o = d.page("one", P[4], "한 요청만 집계하고 나머지에는 직전 목록 보내기")
fixed = read("solution", "fix", "popular.py")
c1 = C(96, 196, 1120, fixed[fixed.index('@router.get'):].rstrip("\n"), "popular.py", 27, path="sale-open")
i_lock = c1.find("nx=True")
o += [c1.html(), c1.band(1, i_lock, i_lock + 1, SRV), c1.under(2, i_lock, "ex=10", OR)]
o.append(note_box(1270, 230, 554, m("nx=True", SRV) + "면 잠금이 없을 때만 저장해요. 성공한 " + b("한 요청만", SRV) + " 집계를 실행해요.", SRV, 1, 33))
o.append(note_box(1270, 430, 554, m("ex=10", OR) + "이면 잠금이 10초 뒤에 지워져서, 서버가 꺼져도 다른 요청이 이어받아요.", OR, 2, 33))
o.append(note_box(1270, 610, 554, "상품 상세 p95가 " + b("537ms에서 211ms", SRV) + "로 줄었어요.", SRV, 3, 33))
task(o, "10분", "popular.py만 바꾸고 다시 재요")
d.save("one", o, "캐시가 없으면 요청 하나만 집계를 실행하고, 나머지에는 직전 목록을 보내요. 직전 목록은 보통 1분 전 순위이고, 접속이 뜸했다면 길게는 10분 전 순위예요. 인기 순위는 이 정도 늦어도 괜찮아서 쓸 수 있는 방법이에요. 집계는 10번에서 1~3번으로 줄었어요. 상품 상세의 p95가 아직 0.2초인 것은 요청 200개가 여전히 같은 순간에 도착하고, 직전 목록을 받는 요청도 세마포어를 거치기 때문이에요.", ("p5", "고치기"))

o = d.page("spread", P[4], "인기 목록 요청을 3초에 걸쳐 나눠 보내기")
html = read("solution", "fix", "sale.html")
part = html[html.index("    setTimeout(() => {"):html.index("* sale.spread * 1000);") + len("* sale.spread * 1000);")]
c1 = C(96, 196, 1728, re.sub(r"(?m)^    ", "", part), "sale.html", 30, lang="js", path="sale-open")
o += [c1.html(), c1.under(1, c1.find("sale.spread"), "Math.random() * sale.spread * 1000", SRV)]
yy = c1.top + c1.h + 50
o.append(note_box(96, yy, 830, "화면마다 0~3초 사이에서 무작위로 골라 늦게 요청해요. 그동안 " + b("기존 목록", SRV) + "을 보여 줘요.", SRV, 2, 35))
o.append(note_box(990, yy, 834, "이 시간은 " + b("서버가 응답에 담아", OR) + " 보내요. 값을 바꿀 때 화면을 다시 배포하지 않아도 돼요.", OR, 2, 35))
task(o, "10분", "sale.py와 sale.html까지 바꾸고 다시 재요")
d.save("spread", o, "화면마다 0초에서 3초 사이에서 무작위로 시간을 골라 그만큼 늦게 요청해요. 할인 상품은 고객이 눌러서 여는 것이니 늦추지 않아요. sale.py의 응답에도 spread를 추가해야 해요. 이렇게 늦춰도 되는 기능과 안 되는 기능을 수강생에게 물어보세요. 결제를 무작위로 늦추면 먼저 누른 고객이 나중에 처리될 수 있어서 안 돼요.")

o = d.page("result", P[4], "단계별 측정 결과")
o.append(table(96, 200, 1728, [("바꾼 것", 728), ("집계 횟수", 260), ("인기 목록 p95", 360), ("상품 상세 p95", 380)],
               [["고치기 전", "10번", "494ms", "537ms"], ["프로세스 네 개", "27~40번", "1,965ms", "864ms"], ["한 요청만 집계", "1~3번", "189ms", "211ms"], ["한 요청만 집계 + 3초에 걸쳐 요청", "1~2번", "8ms", "20ms"]],
               38, 124, attrs=STAGGER(1, 90), colors={(0, 3): RED, (1, 2): RED, (1, 3): RED, (3, 2): SRV, (3, 3): SRV}))
o.append(say(96, 850, "4코어 컴퓨터 한 대에서 고객 200명으로 다섯 번 잰 값의 중앙값", SUB, 30, None, None, 400))
task(o, "함께", "내 측정값으로 표를 채우고, 어느 단계에서 많이 줄었는지 비교해요")
d.save("result", o, "두 곳을 함께 고치면 어느 쪽이 효과가 있었는지 알 수 없어서, 하나씩 바꾸고 같은 조건으로 쟀어요. 브라우저에서 상품이 뜨는 시간도 386밀리초에서 10밀리초로 줄었어요. 컴퓨터마다 숫자가 다르니 값 자체보다 단계마다 얼마나 줄었는지를 비교하게 하세요.")

# ------------------------------------------------------------- 6. 다시 만든다면
o = d.page("design", P[5], "처음부터 다시 설계하기")
o.append(card(96, 200, 834, 250, CLI, "작은 쇼핑몰", "개발자 두 명, 서버 한 대. 판매를 시작하면 고객 200명이 들어와요.", None, 42, 36))
o.append(card(990, 200, 834, 250, OR, "큰 쇼핑몰", "서버 여러 대, 한정 수량 상품. 판매를 시작하면 고객 2만 명이 들어와요.", None, 42, 36))
for k, t_ in enumerate(("인기 목록은 누가, 언제 집계하나요?", "집계가 멈추면 고객에게 무엇을 보여 주나요?", "인기 목록 때문에 상품 상세가 느려질 가능성이 남아 있나요?", "인기 목록에 할인 가격도 넣는다면 무엇을 바꿔야 하나요?")):
    o.append(badge(96, 510 + k * 96, k + 1, INK)); o.append(say(176, 508 + k * 96, t_, INK, 38))
task(o, "15분", "맡은 쇼핑몰의 구조를 그리고, 포기한 것도 함께 적어요")
d.save("design", o, "조의 절반은 작은 쇼핑몰을, 절반은 큰 쇼핑몰을 그리게 하세요. 정답이 하나로 정해져 있지 않아요. 다 그리면 네 질문에 답하고, 다른 조의 구조에서 문제가 생길 만한 곳을 하나씩 질문하게 해요. 4번 질문을 어려워하면, 10시가 지났는데 할인 전 가격이 보일 때 어떤 일이 생기는지부터 물어보세요.", ("p6", "다시 만든다면"))

o = d.page("sample", P[5], "작은 쇼핑몰 예시: 집계를 요청에서 분리하기")
o.append(nbox(96, 250, 400, 190, "refresh.py", DB, "5초마다 집계", fs=36)); o.append(arrow(510, 345, 690, 345, DB, 1, 5, 18))
o.append(cyl(710, 240, 400, 210, "Redis", RDC, "목록 저장")); o.append(arrow(1300, 345, 1126, 345, SRV, 1, 5, 18))
o.append(nbox(1316, 250, 508, 190, "/popular", SRV, "읽기만 함", fs=36))
o.append(note_box(96, 540, 830, "고객이 몇 명이든 집계는 5초에 한 번만 실행돼요. " + b("상품 상세가 기다리지 않아요", SRV) + ".", SRV, 2, 36))
o.append(note_box(990, 540, 834, "그 대신 운영할 프로그램이 하나 늘어요. 프로그램이 멈추면 " + b("10분 뒤 목록이 비어요", RED) + ".", RED, 2, 36))
o.append(note_box(96, 740, 1728, "요청도 3초에 걸쳐 나눠 보내면 p95가 인기 목록 6ms, 상품 상세 19ms예요.", OR, 3, 36))
d.save("sample", o, "조별 발표가 끝난 뒤에 보여 주세요. 속도는 앞에서 고친 앱과 비슷하고, 고객이 늘어도 집계 횟수는 늘지 않아요. 프로그램이 멈추면 저장한 목록이 10분 뒤에 만료돼 빈 목록이 보여요. 그래서 마지막으로 저장한 시각을 기록하고, 1분 넘게 바뀌지 않으면 알림을 보내야 해요. 큰 쇼핑몰 예시는 사례 글에 있어요. 구조만 정리한 것이라 측정값은 없어요.")

o = d.page("mine", "마무리", "내 프로젝트에서 찾아보기")
for k, (t_, c_) in enumerate((("캐시에 저장한 값 중에 다시 계산하는 데 0.1초 넘게 걸리는 것이 있나요?", RDC), ("그 캐시가 만료된 순간에 요청 100개가 들어오면 몇 번 계산하나요?", RED),
                              ("느린 기능과 빠른 기능이 같은 연결 풀을 쓰나요?", DB), ("모든 화면이 정해진 시각에 한꺼번에 요청하는 곳이 있나요?", CLI))):
    o.append(badge(96, 230 + k * 140, k + 1, c_, k + 1, 64)); o.append(say(196, 234 + k * 140, t_, INK, 42, None, k + 1))
o.append(say(96, 830, m("docker compose down -v", DB) + "를 실행하면 이 사례에서 만든 데이터만 지워져요.", SUB, 34, None, None, 400))
d.save("mine", o, "질문마다 잠깐 시간을 주고 각자 만든 프로젝트에서 찾아보게 하세요. 해당하는 기능이 있으면 고객 200명으로 응답 시간을 재 보라고 안내해 주세요. 같은 문제를 다룬 토스, 구글, Shopify의 글은 사례 글의 '실무에서 쓰는 방식'에 링크가 있어요.")

ORDER = ["cover", "toc", "shop", "measure", "screen", "guess", "workers", "slowlog", "why", "one", "spread", "result", "design", "sample", "mine"]
d.finish(ORDER, [("Home", CLI, "상황 · 10분", "shop", "shop"), ("Search", RED, "증상 · 15분", "measure", "screen"), ("Lightbulb", OR, "추측 · 15분", "guess", "workers"),
                 ("Warning", RED, "원인 · 15분", "slowlog", "why"), ("Tool", SRV, "고치기 · 20분", "one", "result"), ("Code", DB, "다시 만든다면 · 15분", "design", "sample")],
         "90분 동안 여섯 단계로 진행해요. 네 번째 단계까지 원인을 찾고, 다섯 번째 단계에서 고친 뒤, 마지막에는 처음부터 다시 설계해요. 원인은 미리 말하지 말고, 수강생이 관찰한 사실을 먼저 적게 하세요.", wrap=None)
