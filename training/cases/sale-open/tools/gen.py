"""특강용 슬라이드 "판매 시작 10시에 상품 화면까지 느려져요"를 만들어요. 글은 README.md, 코드는 start와 solution에서 읽어요.

숫자와 출력은 4코어 2.1GHz Linux 한 대에서 실제로 실행한 결과이고 README의 표와 같아요.
고객은 파랑, 서버는 초록, 데이터베이스는 갈색, 느린 곳은 빨강, 짚어 볼 곳은 주황이에요.
사용법(사례 폴더에서): python3 tools/gen.py slides && node ../../tools/build_player.js slides sale-open-slides.html
"""
import base64, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools"))
from apideck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "판매 시작 10시에 상품 화면까지 느려져요", subject="백엔드", n=1, course="문제 해결 사례", created="2027-01-02T09:00:00Z")
README = open(os.path.join(CASE, "README.md"), encoding="utf-8").read()
P = ["1. 상황", "2. 증상", "3. 추측", "4. 원인", "5. 고치기", "6. 다시 만든다면"]


def read(*name):
    return open(os.path.join(CASE, *name), encoding="utf-8").read()


def output(nth):
    """README에 적은 load.py 출력. 슬라이드와 글의 숫자가 어긋나지 않게 해요."""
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
for k, (t, s_, c_) in enumerate((("혼자 열 때", "몇 ms", lt(SRV)), ("10시 직후", "0.5초", lt(RED)))):
    art.append(f'<div{rise(1 + k)} style="position:absolute;left:1120px;top:{330 + k * 210}px;width:620px;height:166px;box-sizing:border-box;border-radius:16px;background:#2A3342;border:3px solid {c_ if k else "#475164"};display:flex;align-items:center;justify-content:space-between;padding:0 44px">'
               + p("font-size:38px;font-weight:700;color:#F6F5F1", t) + p(f"font-size:56px;font-weight:900;color:{c_}", s_) + "</div>")
d.cover(["판매 시작 10시에", "상품 화면까지", "느려져요"], ["고장 난 쇼핑몰을 내 컴퓨터에서 켜고", "원인을 찾아 고친 다음, 구조를 다시 그려요"], art,
        "상품 하나를 여는 화면이 평소에는 몇 밀리초 만에 뜨는데, 할인 판매가 열리는 10시 직후에는 0.5초쯤 걸려요. 오늘은 이 쇼핑몰을 각자 컴퓨터에서 켜고 원인을 찾아요. 정답을 먼저 알려 주지 않으니, 본 것을 적으면서 따라오세요. 모두 90분이에요.")
f = os.path.join(sys.argv[1], "cover.html")
s = open(f, encoding="utf-8").read()
assert "백엔드 1강" in s
open(f, "w", encoding="utf-8").write(s.replace("백엔드 1강", "백엔드"))

# ------------------------------------------------------------- 1. 상황
o = d.page("shop", P[0], "매주 토요일 10시에 할인 판매를 여는 문구 쇼핑몰이에요")
o.append(nbox(96, 330, 300, 170, "고객", CLI, "10시에 새로 고침", fs=38, mono=False))
o.append(arrow(410, 380, 640, 380, CLI, None, 5, 18)); o.append(say(440, 316, m("/popular", CLI), CLI, 28))
o.append(arrow(410, 460, 640, 460, CLI, None, 5, 18)); o.append(say(420, 480, m("/products/812", CLI), CLI, 26))
o.append(nbox(660, 290, 420, 250, "쇼핑몰 서버", SRV, "데이터베이스 연결 10개", fs=38, mono=False))
o.append(arrow(1096, 350, 1330, 270, RDC, None, 5, 18)); o.append(arrow(1096, 480, 1330, 560, DB, None, 5, 18))
o.append(cyl(1350, 190, 474, 170, "Redis", RDC, "인기 목록을 60초 저장"))
o.append(cyl(1350, 470, 474, 190, "PostgreSQL", DB, "상품 3,000개, 주문 100만 건"))
o.append(note_box(96, 730, 840, "인기 목록은 저장한 값이 없으면 주문 100만 건을 " + "다시 더해요" + ". 혼자 실행하면 100ms쯤이에요.", OR, 1, 34))
o.append(note_box(990, 730, 834, "상품 상세는 번호로 " + b("한 줄만", SRV) + " 읽어요. 몇 ms면 끝나요.", SRV, 1, 34))
task(o, "10분", "zip을 받아 데이터베이스와 서버를 켜요")
d.save("shop", o, "지난 토요일 10시 직후에 상품 화면이 늦게 뜬다는 문의가 들어왔어요. 10시 1분에 담당자가 열어 보니 바로 떴고, 서버에는 오류가 없어요. 두 기능이 연결 10개를 나눠 쓴다는 점을 그림에서 짚어 주세요. 원인은 아직 말하지 않아요. 수강생은 docker compose up -d --wait와 uv run fastapi run main.py를 실행해요.", ("p1", "상황"))

# ------------------------------------------------------------- 2. 증상
o = d.page("measure", P[1], "고객 200명이 10시에 몰리는 상황을 만들어 재요")
t1 = T(96, 200, 1728, load_rows(0, True), 32, "두 번째 터미널", lh=1.65)
o += [t1.html(), t1.rows_band(1, 3, 3, RED), t1.rows_band(2, 4, 4, SRV)]
yy = t1.top + t1.h + 50
o.append(note_box(96, yy, 830, "혼자 열면 몇 ms인 상품 상세가 절반은 0.4초, " + b("느린 5%는 0.5초", RED) + " 넘게 걸려요.", RED, 1, 36))
o.append(note_box(990, yy, 834, "실패는 한 번도 없어요. " + b("오류만 세는 모니터링", SRV) + "으로는 찾지 못해요.", SRV, 2, 36))
task(o, "15분", "각자 재고, 느려진 것과 그대로인 것을 나눠 적어요")
d.save("measure", o, "load.py는 5초 뒤에 판매를 열고, 그 순간 고객 200명이 인기 목록을 한꺼번에 요청하게 해요. 고객마다 1초 안에 상품도 하나씩 열어요. 느린 5%는 요청 100개를 빠른 순서로 세웠을 때 95번째 값이에요. 숫자는 컴퓨터마다 다르니 슬라이드와 같은지 비교하지 말고, 혼자 열 때와 얼마나 차이 나는지 보게 하세요.", ("p2", "증상"))

o = d.page("screen", P[1], "고객은 \"불러오고 있어요\"만 보고 있어요")
o.append(picture("before.png", 96, 190, 720))
o.append(note_box(900, 230, 900, "판매가 열리고 0.35초 지난 화면이에요. 고객이 누른 상품이 아직 안 떴어요.", RED, None, 38))
o.append(note_box(900, 420, 900, "브라우저로 세 번 재니 상품 화면에 " + b("247~493ms", RED) + "가 걸렸어요.", RED, 1, 38))
t2 = T(900, 620, 924, [("cmd", "uv run load.py 200 15")], 32, "판매를 15초 뒤에 열기")
o.append(f'<div{rise(1)} style="position:absolute;left:0;top:0">{t2.html()}</div>')
task(o, "함께", "127.0.0.1:8000을 열어 두고 다시 재요")
d.save("screen", o, "숫자만 보면 0.5초가 얼마나 느린지 짐작하기 어려워요. 브라우저를 열어 두고 판매를 15초 뒤로 정해서 직접 기다려 보게 하세요. 화면은 판매가 열리고 0.2초 뒤에 할인 상품을 자동으로 열어요. 인기 목록 칸에는 직전 목록이 보이고 있어요.")

# ------------------------------------------------------------- 3. 추측
o = d.page("guess", P[2], "원인 후보와 확인하는 방법")
o.append(table(96, 200, 1728, [("후보", 760), ("확인하는 방법", 968)],
               [["서버 한 대로는 부족해요", "프로세스를 늘려서 같은 조건으로 다시 재요"], ["상품 상세 SQL이 느려요", "느린 SQL 기록에서 찾아요"],
                ["데이터베이스 연결이 모자라요", "연결을 쓰고 있는 SQL이 무엇인지 봐요"], ["캐시가 사라졌어요", "인기 목록 집계를 몇 번 실행했는지 세요"]],
               36, 118, attrs=STAGGER(1, 90)))
task(o, "10분", "조마다 세 개 이상 적은 다음에 표를 열어요")
d.save("guess", o, "처음에는 표를 가리고 조마다 후보를 적게 하세요. 한 번 누르면 자주 나오는 후보 네 개가 나와요. 확인할 방법이 없는 후보는 뒤로 미루게 해요. 가장 많이 나오는 답은 서버를 늘리자는 것이라서 다음 장에서 바로 해 봐요.", ("p3", "추측"))

o = d.page("workers", P[2], "프로세스를 네 개로 늘려서 다시 재기")
t1 = T(96, 200, 1728, [("cmd", "uv run fastapi run main.py --workers 4")], 30, "첫 번째 터미널")
o.append(t1.html())
yy = t1.top + t1.h + 60
o.append(say(96, yy, "상품 상세의 느린 5%", SUB, 32))
for k, (t_, v_, c_) in enumerate((("프로세스 한 개", 537, SRV), ("프로세스 네 개", 864, RED))):
    y = yy + 76 + k * 130
    o.append(say(96, y + 18, t_, INK, 36))
    o.append(f'<div{WIPE(k + 1)} style="position:absolute;left:420px;top:{y}px;width:{v_ * 1.2:.0f}px;height:88px;background:{c_};border-radius:10px"></div>')
    o.append(say(440 + v_ * 1.2, y + 14, f"{v_}ms", c_, 44, None, k + 1, 900))
o.append(note_box(96, yy + 370, 1728, "서버 프로세스가 모자라서 느렸다면 빨라졌어야 해요. " + b("요청은 다른 곳에서 기다리고 있어요", RED) + ".", RED, 3, 38))
task(o, "5분", "서버를 프로세스 한 개로 되돌려요")
d.save("workers", o, "프로세스를 네 배로 늘렸는데 상품 상세는 더 느려졌어요. 다섯 번씩 재서 가운데 값을 적었어요. 인기 목록은 494밀리초에서 1,965밀리초로 네 배 가까이 느려졌어요. 왜 더 느려졌는지는 원인을 찾은 다음에 다시 물어보세요. 다음 장으로 가기 전에 서버를 프로세스 한 개로 되돌려야 해요.")

# ------------------------------------------------------------- 4. 원인
o = d.page("slowlog", P[3], "판매가 열린 뒤 1초 동안의 느린 SQL 기록")
log = [l.rstrip() for l in re.search(r"^```\n(db-1.*?)^```$", README, re.M | re.S)[1].rstrip("\n").split("\n")]
short = [re.sub(r"^db-1  \| 2027-01-02 (\S+) UTC \[\d+\] LOG:  duration: ([\d.]+) ms.*", lambda g: f"{g[1]}   {g[2]:>7} ms", l) for l in log]
t1 = T(96, 200, 900, [("cmd", "docker compose logs db --since 20s | grep duration")] + [("ok" if k == 0 else "err", l) for k, l in enumerate(short)], 28, "느린 SQL 기록 · 시각과 걸린 시간", lh=1.55)
o.append(t1.html())
o.append(note_box(1060, 250, 764, "첫 줄은 준비할 때 한 번 실행한 집계예요. 혼자 실행하면 " + b("99ms", SRV) + " 걸려요.", SRV, 1, 36))
o.append(note_box(1060, 430, 764, "나머지 열 줄은 판매가 열린 뒤예요. 하나에 " + b("400~750ms", RED) + "씩 걸렸어요.", RED, 2, 36))
o.append(note_box(1060, 610, 764, "모두 인기 목록 집계예요. " + b("상품 상세 SQL은 한 줄도 없어요", OR) + ".", OR, 3, 36))
task(o, "15분", "기록을 읽고 원인을 한 문장으로 적어요")
d.save("slowlog", o, "이 데이터베이스는 0.05초 넘게 걸린 SQL을 기록해요. 슬라이드에는 시각과 걸린 시간만 남겼어요. grep duration을 grep -A 5 duration으로 바꾸면 어떤 SQL인지도 나와요. 상품 상세 SQL이 느릴 거라고 적은 조가 있으면 여기서 지울 수 있어요.", ("p4", "원인"))

o = d.page("why", P[3], "집계 10개가 연결을 모두 쓰고, 상품은 차례를 기다려요")
o.append(say(96, 196, "데이터베이스 연결 10개", DB, 32))
for k in range(10):
    o.append(block(96 + k * 174, 256, 156, 130, "집계", RED, 1, 34, DELAY(k * 50)))
o.append(say(96, 440, "차례를 기다리는 요청", CLI, 32))
for k in range(10):
    hot = k % 3 == 2
    o.append(block(96 + k * 174, 500, 156, 100, "상품" if hot else "목록", CLI if hot else GRAY, 2, 30, DELAY(k * 50)))
o.append(note_box(96, 660, 830, "저장한 목록이 사라진 순간, 먼저 온 10개가 " + b("모두 목록을 찾지 못해요", RED) + ".", RED, 3, 35))
o.append(note_box(990, 660, 834, "상품은 몇 ms면 되지만 " + b("연결이 비어야", CLI) + " 읽을 수 있어요.", CLI, 3, 35))
o.append(say(96, 820, "이 현상을 캐시 스탬피드(cache stampede), 캐시 쇄도라고 해요", INK, 38, None, 4, 700))
d.save("why", o, "위 줄은 데이터베이스 연결 10개이고, 아래 줄은 차례를 기다리는 요청이에요. 첫 집계가 끝나 값을 저장할 때까지는 어느 요청이 확인해도 저장한 목록이 없어서, 연결을 얻은 10개가 똑같은 집계를 시작해요. 프로세스를 네 개로 늘리면 연결도 프로세스마다 10개씩 생겨서 같은 집계가 40개까지 늘어요. 그래서 앞에서 더 느려졌어요.")

# ------------------------------------------------------------- 5. 고치기
o = d.page("one", P[4], "첫 번째, 한 요청만 집계하고 나머지는 직전 목록을 받아요")
fixed = read("solution", "fix", "popular.py")
c1 = C(96, 196, 1120, fixed[fixed.index('@router.get'):].rstrip("\n"), "popular.py", 27, path="sale-open")
i_lock = c1.find("nx=True")
o += [c1.html(), c1.band(1, i_lock, i_lock + 1, SRV), c1.under(2, i_lock, "ex=10", OR)]
o.append(note_box(1270, 230, 554, m("nx=True", SRV) + "는 표시가 없을 때만 저장해요. " + b("한 요청만", SRV) + " 성공해서 집계해요.", SRV, 1, 33))
o.append(note_box(1270, 430, 554, m("ex=10", OR) + "은 집계하던 서버가 꺼져도 10초 뒤에 표시가 사라지게 해요.", OR, 2, 33))
o.append(note_box(1270, 610, 554, "상품 상세의 느린 5%가 " + b("537ms에서 211ms", SRV) + "로 줄었어요.", SRV, 3, 33))
task(o, "10분", "이것만 바꾸고 다시 재요")
d.save("one", o, "목록이 사라졌을 때 집계는 한 요청만 해요. 나머지는 직전 목록을 받아요. 직전 목록은 1분 전, 접속이 뜸했다면 길게는 10분 전 순위예요. 인기 순위는 그만큼 늦어도 괜찮아서 쓸 수 있는 방법이에요. 집계는 10번에서 1~3번으로 줄었어요. 아직 0.2초가 남은 것은 요청 200개가 같은 순간에 도착하고, 직전 목록을 받는 요청도 차례를 하나씩 쓰기 때문이에요.", ("p5", "고치기"))

o = d.page("spread", P[4], "두 번째, 화면마다 0~3초를 골라 나눠 요청해요")
html = read("solution", "fix", "sale.html")
part = html[html.index("    setTimeout(() => {"):html.index("* sale.spread * 1000);") + len("* sale.spread * 1000);")]
c1 = C(96, 196, 1728, re.sub(r"(?m)^    ", "", part), "sale.html", 30, lang="js", path="sale-open")
o += [c1.html(), c1.under(1, c1.find("sale.spread"), "Math.random() * sale.spread * 1000", SRV)]
yy = c1.top + c1.h + 50
o.append(note_box(96, yy, 830, "순위는 정각에 바뀌지 않아도 괜찮아요. 새 목록이 오기 전에는 " + b("직전 목록", SRV) + "이 보여요.", SRV, 2, 35))
o.append(note_box(990, yy, 834, "몇 초 동안 나눌지는 " + b("서버가 정해서", OR) + " 보내요. 화면을 다시 배포하지 않아도 바꿀 수 있어요.", OR, 2, 35))
task(o, "10분", "이것까지 바꾸고 다시 재요")
d.save("spread", o, "화면마다 0초에서 3초 사이를 무작위로 골라 그만큼 늦게 요청해요. 상품은 고객이 직접 누른 것이니 늦추지 않아요. sale.py의 응답에도 spread를 3으로 더해야 해요. 나눠서 요청해도 괜찮은 기능과 안 되는 기능을 수강생에게 물어보세요. 결제는 화면에서 무작위로 늦추면 안 돼요. 먼저 누른 고객이 나중에 처리될 수 있어요.")

o = d.page("result", P[4], "하나씩 바꾸며 잰 결과")
o.append(table(96, 200, 1728, [("바꾼 것", 728), ("집계", 260), ("인기 목록", 360), ("상품 상세", 380)],
               [["그대로", "10번", "494ms", "537ms"], ["프로세스 네 개", "27~40번", "1,965ms", "864ms"], ["한 요청만 집계", "1~3번", "189ms", "211ms"], ["한 요청만 집계 + 3초에 나누기", "1~2번", "8ms", "20ms"]],
               38, 124, attrs=STAGGER(1, 90), colors={(0, 3): RED, (1, 2): RED, (1, 3): RED, (3, 2): SRV, (3, 3): SRV}))
o.append(say(96, 850, "느린 5%예요. 4코어 컴퓨터 한 대에서 고객 200명으로 다섯 번 재서 가운데 값을 적었어요", SUB, 30, None, None, 400))
task(o, "함께", "내 숫자로 표를 채우고 어디서 많이 줄었는지 비교해요")
d.save("result", o, "두 가지를 함께 바꾸면 무엇 때문에 빨라졌는지 알 수 없어요. 그래서 하나씩 바꾸고 같은 조건으로 쟀어요. 브라우저의 상품 화면도 386밀리초에서 10밀리초가 됐어요. 컴퓨터마다 숫자가 다르니 바꿀 때마다 얼마나 줄었는지 비교하게 하세요.")

# ------------------------------------------------------------- 6. 다시 만든다면
o = d.page("design", P[5], "처음부터 새로 만든다면 어떤 구조로 할까요?")
o.append(card(96, 200, 834, 250, CLI, "작은 쇼핑몰", "개발자 두 명, 판매 시작에 고객 200명, 서버 한 대예요.", None, 42, 36))
o.append(card(990, 200, 834, 250, OR, "큰 쇼핑몰", "판매 시작에 고객 2만 명, 서버 여러 대, 한정 수량 상품이 있어요.", None, 42, 36))
for k, t_ in enumerate(("인기 목록은 누가, 언제 집계하나요?", "집계가 멈추면 고객은 무엇을 보나요?", "인기 목록 때문에 상품 상세가 느려지는 경우가 아직 있나요?", "목록에 할인 가격을 넣어야 한다면 무엇이 달라지나요?")):
    o.append(badge(96, 510 + k * 96, k + 1, INK)); o.append(say(176, 508 + k * 96, t_, INK, 38))
task(o, "15분", "조마다 하나를 골라 그리고, 포기한 것도 적어요")
d.save("design", o, "조를 둘로 나눠 서로 다른 쇼핑몰을 그리게 하세요. 정답은 하나가 아니에요. 그림을 다 그리면 네 질문에 답하게 하고, 다른 조가 약한 곳을 하나씩 물어보게 해요. 할인 가격 질문이 어려우면, 10시가 지났는데 할인 전 가격이 보이면 어떻게 되는지부터 물어보세요.", ("p6", "다시 만든다면"))

o = d.page("sample", P[5], "작은 쇼핑몰의 예시 답, 집계를 따로 실행하기")
o.append(nbox(96, 250, 400, 190, "refresh.py", DB, "5초마다 집계", fs=36)); o.append(arrow(510, 345, 690, 345, DB, 1, 5, 18))
o.append(cyl(710, 240, 400, 210, "Redis", RDC, "저장한 목록")); o.append(arrow(1300, 345, 1126, 345, SRV, 1, 5, 18))
o.append(nbox(1316, 250, 508, 190, "/popular", SRV, "읽기만 해요", fs=36))
o.append(note_box(96, 540, 830, "얻은 것: 고객이 몇 명이든 집계는 5초에 한 번이에요. " + b("상품 상세가 기다리지 않아요", SRV) + ".", SRV, 2, 36))
o.append(note_box(990, 540, 834, "포기한 것: 지켜볼 프로그램이 하나 늘어요. 이 프로그램이 멈추면 " + b("순위가 바뀌지 않아요", RED) + ".", RED, 2, 36))
o.append(note_box(96, 740, 1728, "3초에 나눠 요청하는 것과 함께 쓰면 느린 5%가 인기 목록 6ms, 상품 상세 19ms예요.", OR, 3, 36))
d.save("sample", o, "조별 발표가 끝난 뒤에 보여 주세요. 속도는 앞에서 고친 앱과 비슷해요. 대신 고객이 늘어도 집계 횟수가 그대로예요. 프로그램이 멈추면 저장한 목록이 10분 뒤에 사라지니, 마지막으로 저장한 시각을 남기고 오래 바뀌지 않으면 알림을 보내야 해요. 큰 쇼핑몰의 예시 답은 글에 있고, 실제로 켜서 재지는 않았어요.")

o = d.page("mine", "마무리", "내 프로젝트에서도 찾아봐요")
for k, (t_, c_) in enumerate((("캐시에 저장한 값 가운데 만드는 데 0.1초 넘게 걸리는 것이 있나요?", RDC), ("그 값이 사라진 순간에 요청 100개가 오면 몇 번 다시 만드나요?", RED),
                              ("느린 기능과 빠른 기능이 같은 연결을 나눠 쓰나요?", DB), ("정해진 시각에 모든 화면이 한꺼번에 요청하는 곳이 있나요?", CLI))):
    o.append(badge(96, 230 + k * 140, k + 1, c_, k + 1, 64)); o.append(say(196, 234 + k * 140, t_, INK, 42, None, k + 1))
o.append(say(96, 830, "끝나면 " + m("docker compose down -v", DB) + "로 데이터를 지워요. 이 사례의 데이터만 지워져요.", SUB, 34, None, None, 400))
d.save("mine", o, "질문마다 잠깐 멈추고 각자 만든 프로젝트를 떠올리게 하세요. 하나라도 해당하면 그 기능부터 고객 200명으로 재 보면 돼요. 토스, 구글, Shopify가 같은 문제를 다룬 글은 사례 글 아래쪽에 링크해 두었어요.")

ORDER = ["cover", "toc", "shop", "measure", "screen", "guess", "workers", "slowlog", "why", "one", "spread", "result", "design", "sample", "mine"]
d.finish(ORDER, [("Home", CLI, "상황 · 10분", "shop", "shop"), ("Search", RED, "증상 · 15분", "measure", "screen"), ("Lightbulb", OR, "추측 · 15분", "guess", "workers"),
                 ("Warning", RED, "원인 · 15분", "slowlog", "why"), ("Tool", SRV, "고치기 · 20분", "one", "result"), ("Code", DB, "다시 만든다면 · 15분", "design", "sample")],
         "여섯 단계로 나눠 90분 동안 진행해요. 앞의 네 단계에서는 원인을 찾고, 뒤의 두 단계에서는 고친 다음 구조를 다시 그려요. 원인을 미리 말하지 말고, 수강생이 본 것을 먼저 적게 하세요.", wrap=None)
