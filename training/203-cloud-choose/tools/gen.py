"""Generates every slide of "어느 클라우드를 고를까요" (AWS와 GCP 12강) and slides/deck.json.

Story: one service, two quotes, $108.59 and $33.65. Part 1 asks whether that means GCP is cheaper. Part 2 chooses by the
situation first. Part 3 reads one price with its unit, source and date. Part 4 makes two quotes, finds the lines that make
the difference, and shows when the difference turns around. Part 5 compares an agent that invents prices with an agent that
only runs quote.py, and gives the order in which a person checks a quote.

Real output: tools/demo.sh (tools/out/203-server.txt, 203-managed.txt); every amount on the slides is computed here from
project/prices.json and the plan files. 203-agent.txt is the third of three runs and 203-agent-free.txt the only finished
run of Claude Code 2.1.358 with qwen3-4b-32k, all on 2026-12-28. Prices: Seoul regions, read on 2026-12-28.

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: one table, one chart or one terminal
2. labels sit on the thing (the unit in the price, the amount at the end of its bar)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks: AWS orange, GCP blue, correct green, wrong red, agent magenta, neutral slate
5. a comparison changes one thing (the same service on two clouds, the same request with and without a script)
Usage: python3 tools/gen.py slides
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "어느 클라우드를 고를까요", 12)
O = lambda k: read_out(HERE, "203-" + k)  # noqa: E731
J = lambda n: json.loads(src(HERE, "project", n))  # noqa: E731
P = {r["key"]: r for r in J("prices.json")["rows"]}
PLAN = J("plan-managed.json")
DATE = " 단가는 2026년 12월 28일에 공식 가격표에서 읽은 서울 리전 값이고, 모델 토큰 값만 전역 처리 값이에요. 수업 전에 다시 확인해요."


def cost(cloud, *keys):
    """Dollars a month of these lines of plan-managed.json."""
    return sum(P[k][cloud]["usd"] * a for k, a in PLAN[cloud] if k in keys)


TOT = {c_: cost(c_, *P) for c_ in ("aws", "gcp")}
assert f"합계 ${TOT['aws']:.2f}" in O("managed") and f"합계 ${TOT['gcp']:.2f}" in O("managed")


def term(rows, y=200, max_h=660, hi=50, keep=(), title="터미널", sid="", w=1728, x=96):
    """The biggest terminal that fits max_h. Font sizes are multiples of 5, so marks stay on their words."""
    for fs in range(hi, 19, -5):
        out = flow(rows, w, fs, keep)
        if 86 + len(out) * fs * 1.5 <= max_h or fs == 20:
            return Term(x, y, w, out, fs=fs, title=title, sid=sid)


def big(x, y, text, col=INK, order=None, fs=44, attrs=""):
    return p(f"position:absolute;left:{x}px;top:{y}px;white-space:nowrap;font-size:{fs}px;font-weight:900;line-height:1.35;color:{col}", text, (rise(order) if order else "") + attrs)


def hbar(x, y, w, h, col, order, value, name=None, fs=38, nx=96):
    o_ = [f'<div{WIPE(order)} style="position:absolute;left:{x}px;top:{y}px;width:{max(w, 6):.0f}px;height:{h}px;border-radius:8px;background:{col}"></div>',
          p(f"position:absolute;left:{x + max(w, 6) + 22:.0f}px;top:{y + h / 2 - fs * 0.72:.0f}px;font-size:{fs}px;font-weight:900;line-height:1.45;color:{col};white-space:nowrap", value, fade(order))]
    if name:
        o_.append(p(f"position:absolute;left:{nx}px;top:{y + h / 2 - fs * 0.72:.0f}px;font-size:{fs}px;font-weight:700;line-height:1.45;color:{INK};white-space:nowrap", name))
    return o_


# cover ---------------------------------------------------------------------------------------------------------------
art = []
for k, (n_, c_) in enumerate((("이미 쓰는 곳", "#5FD3D9"), ("손님이 오는 모양", "#7EE787"), ("그다음이 값", "#F2B66D"))):
    y = 300 + k * 150
    art.append(f'<div{rise(1 + (k == 2))}{DELAY(k * 90)} style="position:absolute;left:1150px;top:{y}px;width:600px;height:116px;box-sizing:border-box;border-radius:16px;border:3px solid {c_};background:#252C3A;'
               f'display:flex;align-items:center;gap:28px;padding:0 34px"><p style="font-size:46px;font-weight:900;color:{c_}">{k + 1}</p><p style="font-size:42px;font-weight:700;color:#F6F5F1">{n_}</p></div>')
d.cover(["어느 클라우드를", "고를까요"], ["상황으로 먼저 고르고,", "값은 조건을 맞춰 견줘요"], art,
        "마지막 강의예요. 열한 강 동안 같은 일을 AWS 이름과 GCP 이름으로 나란히 배웠어요. 오늘은 하나를 골라요. 어디가 더 좋은가를 묻지 않고, 지금 내 상황에서 무엇이 먼저인가를 물어요. 순서는 오른쪽과 같아요. 이미 쓰는 곳이 있는지, 손님이 어떻게 오는지, 그다음이 값이에요. 값은 같은 서비스를 두 클라우드의 단가로 셈해서 견줘 봐요. 계정은 필요 없고 파이썬만 있으면 돼요.")

# part 1 --------------------------------------------------------------------------------------------------------------
o = d.page("hook", "1. 들어가기", "같은 서비스인데 한 달 견적이 세 배 넘게 달라요")
for k, (c_, col, n_) in enumerate((("aws", AWS, "AWS"), ("gcp", GCP, "GCP"))):
    o += hbar(300, 260 + k * 190, 1180 * TOT[c_] / TOT["aws"], 130, col, 1, f"${TOT[c_]:.2f}", n_, 56)
o.append(caption(690, "동아리 모집 신청 서비스. 컨테이너, 데이터베이스, 파일, 모델까지 똑같이 맡겼어요.", 2, size=38))
o.append(big(96, 790, "그럼 GCP가 싼 걸까요?", ERR, 3, 60))
d.save("hook", o, f"동아리 모집 신청 서비스를 두 클라우드에 맡긴다고 치고 한 달 견적을 냈어요. 앱은 컨테이너로, 데이터베이스는 관리형으로, 파일 보관과 질문에 답하는 모델까지 붙였어요. AWS는 {TOT['aws']:.2f}달러, GCP는 {TOT['gcp']:.2f}달러예요. 세 배 넘게 차이가 나요. 이 그림을 보고 GCP가 싸다고 결론 내리면 될까요? 블로그에는 이런 비교가 많아요. 오늘 이 두 막대가 어디서 갈라졌는지 한 줄씩 뜯어 보고, 언제 결론이 뒤집히는지도 셈해 봐요." + DATE, part=("p1", "들어가기"))

o = d.page("question", "1. 들어가기", "\"어디가 더 좋아요?\"에는 답이 없어요")
o.append(big(96, 240, "어디가 더 좋은가요?", GRAY, None, 60))
o.append(f'<div{WIPE(1)} style="position:absolute;left:90px;top:280px;width:520px;height:8px;border-radius:4px;background:{ERR}"></div>')
o.append(big(96, 390, "지금 내 상황에서 무엇이 먼저인가요?", OK, 1, 72))
for k, (h_, s_) in enumerate((("하는 일은 같아요", "열한 강 내내 이름만 바꿔 읽었어요"), ("상황이 달라요", "회사가 쓰는 곳, 손님이 오는 모양, 쓸 수 있는 돈"), ("나중에 옮길 수 있어요", "이미지로 묶고, 바뀌는 값을 코드 밖에 뒀어요"))):
    y = 580 + k * 104
    o.append(big(96, y, h_, INK, k + 2, 42))
    o.append(p(f"position:absolute;left:640px;top:{y + 6}px;font-size:36px;color:{SUB};white-space:nowrap", s_, rise(k + 2)))
d.save("question", o, "어디가 더 좋으냐는 질문에는 답이 없어요. 두 회사가 하는 일은 거의 같으니까요. 컴퓨터를 빌려주고, 컨테이너를 켜 주고, 파일을 맡아 줘요. 다른 것은 내 상황이에요. 회사가 이미 쓰는 곳이 있는지, 손님이 가끔 오는지, 돈을 얼마나 쓸 수 있는지에 따라 답이 달라져요. 그리고 한 번 골랐다고 평생 묶이는 것도 아니에요. 5강에서 앱을 이미지로 묶었고, 9강에서 모델의 주소와 이름을 코드 밖으로 뺐어요. 그 덕분에 나중에 옮기는 일이 훨씬 쉬워요. 그래서 완벽한 답을 찾느라 멈춰 있지 않아도 돼요.")

# part 2 --------------------------------------------------------------------------------------------------------------
S1 = [("회사나 팀이 이미 쓰는 곳이 있어요", "그곳", "권한, 네트워크, 청구가 이미 갖춰져 있어요", INK), ("Next.js 화면만 올려요", "Vercel", "Next.js 과목에서 배운 방법으로 충분해요", INK),
      ("로그인과 데이터베이스가 급해요", "Supabase, Firebase", "서버를 따로 안 띄워도 돼요", INK), ("FastAPI 하나, 손님이 가끔 와요", "GCP Cloud Run", "요청이 없으면 0개로 줄어요", GCP)]
S2 = [("Firebase나 BigQuery를 이미 써요", "GCP", "같은 프로젝트 안에서 이어 써요", GCP), ("카드 없이 진짜 계정을 써 보고 싶어요", "AWS 무료 플랜", "새 고객은 대부분 결제 수단 없이 가입해요", AWS),
      ("프로젝트 전체의 지출을 멈추고 싶어요", "AWS 유료 플랜의 지출 한도", "GCP 상한은 일부만 막아요. AWS 한도는 서울에서 못 써요", AWS), ("취업 준비로 하나만 먼저 익혀요", "가고 싶은 회사의 공고에 나온 곳", "하나를 알면 다른 쪽은 이름만 바꿔 읽어요", INK)]


def ladder(o_, S, start):
    for k, (a_, b_, s_, c_) in enumerate(S):
        y = 210 + k * 168
        if k:
            o_.append(f'<div style="position:absolute;left:96px;top:{y - 20}px;width:1728px;height:2px;background:{LINE}"></div>')
        o_.append(badge(96, y + 24, start + k, c_ if c_ != INK else SLATE, k + 1, 68))
        o_.append(big(196, y + 26, a_, INK, k + 1, 40, attrs=DIM("ld")))
        o_.append(big(980, y + 2, b_, c_, k + 1, 46, attrs=DIM("ld")))
        o_.append(p(f"position:absolute;left:980px;top:{y + 72}px;font-size:34px;color:{SUB};white-space:nowrap", s_, rise(k + 1) + DIM("ld")))


o = d.page("ladder1", "2. 상황으로 고르기", "위에서부터 읽다가 처음 맞는 줄에서 멈춰요")
ladder(o, S1, 1)
o.append(caption(910, "맞는 줄이 두 개면 위의 것을 골라요. 순서가 중요해요.", 5, size=38))
d.save("ladder1", o, "고르는 표예요. 위에서부터 읽다가 처음 맞는 줄에서 멈춰요. 첫 줄은 회사나 팀이 이미 쓰는 곳이에요. 이 줄이 맞으면 아래는 볼 필요가 없어요. 권한, 네트워크, 청구서가 이미 거기 있고 물어볼 사람도 있으니까요. 둘째, 셋째 줄은 AWS도 GCP도 아니에요. 화면만 올린다면 Vercel, 로그인과 데이터베이스가 급하면 Supabase나 Firebase예요. 이 과목을 배웠다고 꼭 AWS나 GCP를 써야 하는 건 아니에요. 넷째 줄은 FastAPI 하나를 올리고 손님이 가끔 오는 경우예요. 요청이 없으면 0개로 줄어드는 Cloud Run이 맞아요.", part=("p2", "상황으로 고르기"))

o = d.page("ladder2", "2. 상황으로 고르기", "그래도 못 골랐다면 네 줄을 더 읽어요")
ladder(o, S2, 5)
o.append(caption(910, "고른 뒤에는 까닭을 한 문장으로 적어요. 상황이 바뀌면 그 문장부터 다시 봐요.", 5, size=38))
d.save("ladder2", o, "다섯째 줄부터예요. Firebase나 BigQuery를 이미 쓴다면 GCP가 편해요. 같은 프로젝트 안에서 이어 쓰니까요. 카드 없이 진짜 계정을 써 보고 싶다면 AWS의 무료 플랜이에요. 2강에서 본 것처럼 새 고객은 대부분 결제 수단 없이 가입해요. 지출을 통째로 멈추는 장치가 필요하면 AWS 유료 플랜의 지출 한도예요. 대신 한도를 거는 계정은 서울 리전을 못 골라요. 이것도 2강에서 봤죠. 마지막은 취업 준비예요. 가고 싶은 회사의 공고 열 개를 열어서 더 많이 나온 쪽을 먼저 익혀요. 하나를 제대로 알면 다른 쪽은 이름만 바꿔 읽으면 돼요. 고른 까닭은 꼭 한 문장으로 적어 둬요.")

o = d.page("mix", "2. 상황으로 고르기", "서버와 모델은 따로 골라요")
for k, (h_, n_, s_, c_) in enumerate((("서버", "GCP Cloud Run", "손님이 가끔 와요", GCP), ("모델", "Amazon Bedrock", "쓰려는 모델이 서울에서 처리돼요", AWS))):
    x = 96 + k * 1010
    o.append(p(f"position:absolute;left:{x}px;top:250px;font-size:40px;font-weight:700;color:{SUB}", h_))
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:320px;width:718px;height:230px;box-sizing:border-box;border-radius:18px;background:#FFFFFF;border:5px solid {c_};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px">'
             + p(f"font-size:56px;font-weight:900;color:{c_}", n_) + p(f"font-size:34px;color:{SUB}", s_) + '</div>')
o.append(arrow(830, 435, 1090, 435, ME, 2, 7, 22, wipe=True))
o.append(label(960, 375, "https", ME, 2, 34))
o.append(caption(640, "9강에서 주소, 키, 모델 이름을 코드 밖에 뒀으니 서로 다른 회사여도 돼요.", 3, size=40))
o.append(caption(730, "대신 청구서가 두 장이고, 키나 권한도 두 곳에서 챙겨요.", 4, color=ERR, size=40))
d.save("mix", o, "하나 더 알아 둘 것은, 서버와 모델을 같은 회사에서 고를 필요가 없다는 거예요. 그림처럼 서버는 Cloud Run에 두고 모델은 Bedrock에서 불러도 돼요. 9강에서 주소와 키와 모델 이름을 환경 변수로 뺐으니 코드는 그대로예요. 서버는 손님이 오는 모양으로, 모델은 목록과 처리하는 나라로 골라요. 그림의 짝은 예시예요. 대신 치르는 것도 있어요. 청구서가 두 장이 되고, 한쪽 서버가 다른 쪽 모델을 부르려면 키나 권한을 따로 챙겨야 해요. 처음 만들 때는 한 곳에서 시작하는 편이 편해요.")

# part 3 --------------------------------------------------------------------------------------------------------------
o = d.page("price", "3. 단가표 읽기", "단가 옆에는 단위, 출처, 확인한 날짜가 있어야 해요")
V = P["vm"]
code = "\n".join(['{', f' "key": "vm",', f' "name": "{V["name"]}",', f' "unit": "{V["unit"]}",', ' "aws": {', f'  "name": "{V["aws"]["name"]}",', f'  "usd": {V["aws"]["usd"]},', '  "source": "https://pricing.us-east-1.amazonaws.com/offers/…"', ' },', ' …'])
c = Code(96, 200, 1728, code, title="prices.json의 한 줄 (주소와 설명은 줄였어요)", lang="json", fs=35, sid="price", lh=1.45)
o.append(c.html())
o.append(c.mark(1, 3, '"unit": "시간"', OR))
o.append(c.tag(1, 3, "가장 먼저 볼 것", OR, size=32))
o.append(c.mark(2, 6, str(V["aws"]["usd"]), OK))
o.append(c.tag(2, 6, "한 시간에 1.3센트", OK, size=32))
o.append(c.mark(3, 7, '"source"', DATA))
o.append(caption(200 + c.h + 40, "파일 맨 위의 checked가 확인한 날짜예요. 출처와 날짜가 없는 단가는 쓰지 않아요.", 4, size=38))
d.save("price", o, "이제 값을 봐요. 단가는 prices.json 한 파일에 모았어요. 한 줄을 읽어 봐요. 가장 먼저 볼 것은 숫자가 아니라 단위예요. 시간이라고 적혀 있으니 한 시간에 0.013달러라는 뜻이에요. source는 이 값을 어디서 봤는지, 파일 맨 위의 checked는 언제 봤는지예요. 클라우드 가격은 자주 바뀌어요. 출처와 날짜가 없는 단가는 맞는지 확인할 방법이 없으니 쓰지 않아요. 파일에는 GCP 쪽도 같은 모양으로 들어 있어요." + DATE, part=("p3", "단가표 읽기"))

o = d.page("unit", "3. 단가표 읽기", "단위에 따라 곱하는 수가 달라요")
U = [("vm", 730, "한 달 내내 켜면 730시간"), ("disk", 10, "용량만 곱해요. 이미 한 달 값이에요"), ("tok_in", 4, "4백만 토큰이면 4를 곱해요")]
for k, (key, a_, s_) in enumerate(U):
    y = 225 + k * 200
    r_ = P[key]
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:36px;font-weight:700;color:{SUB};white-space:nowrap", f'{e(r_["aws"]["name"])}', rise(k + 1)))
    o.append(p(f"position:absolute;left:96px;top:{y + 56}px;font-family:{MONO};font-size:50px;font-weight:700;color:{INK};white-space:nowrap",
               f'${r_["aws"]["usd"]} <span style="color:{OR}">/ {r_["unit"]}</span> x {a_:,}', rise(k + 1)))
    o.append(p(f"position:absolute;left:1070px;top:{y + 56}px;font-family:{MONO};font-size:50px;font-weight:900;color:{OK};white-space:nowrap", f'${r_["aws"]["usd"] * a_:.2f}', fade(k + 1)))
    o.append(p(f"position:absolute;left:1290px;top:{y + 66}px;width:534px;font-size:32px;line-height:1.35;color:{SUB};word-break:keep-all", s_, fade(k + 1)))
o.append(caption(850, "시간 단가에 1을 곱하면 그 줄이 730배 작게 나와요. 가장 흔한 실수예요.", 4, color=ERR, size=40))
d.save("unit", o, "단위마다 곱하는 수가 달라요. 시간 단가면 켜 둔 시간을 곱해요. 한 달은 730시간으로 셈해요. 365일을 12로 나누고 24를 곱한 수예요. GB·월은 1기가바이트를 한 달 두는 값이라 용량만 곱해요. 여기에 또 730을 곱하면 안 돼요. 토큰은 100만 개가 한 단위예요. 4백만 토큰이면 4를 곱해요. 4백만을 그대로 곱하면 800만 달러가 나와요. 견적이 이상하게 크거나 작으면 단위부터 다시 봐요." + DATE)

# part 4 --------------------------------------------------------------------------------------------------------------
SV = O("server").split("\n")
o = d.page("server", "4. 견적 내기", "서버 한 대로 직접 돌리면 두 곳이 거의 같아요")
t = term([("cmd", SV[0][2:])] + [("out", l) for l in SV[1:] if l and not l.startswith("단가")], max_h=690, hi=30, sid="server")
o.append(t.html())
o.append(t.mark(1, None, "합계 $14.55", AWS))
o.append(t.mark(1, None, "합계 $13.25", GCP))
x = 1190
o.append(p(f"position:absolute;left:{x}px;top:330px;font-size:40px;font-weight:700;color:#F6F5F1;white-space:nowrap", "차이는 $1.30", fade(2)))
o.append(p(f"position:absolute;left:{x}px;top:420px;width:580px;font-size:34px;line-height:1.5;color:#C9D1D9;word-break:keep-all", "공인 IP 값은 같고, 서버와 디스크 값이 조금씩 엇갈려요.", fade(2)))
o.append(caption(200 + t.h + 36, "백업, 보안 업데이트, 밤에 멈췄을 때 다시 켜는 일은 견적에 없는 내 시간이에요.", 3, color=ERR, size=38))
d.save("server", o, "첫 견적은 작은 서버 한 대에 모두 올리는 방법이에요. 데이터베이스도 그 서버 안에 켜요. quote.py에 계획 파일을 주면 두 클라우드의 견적이 나와요. AWS는 14.55달러, GCP는 13.25달러예요. 2강 청구서에서 서비스에 실제로 쓰던 금액이 14.55달러였죠. 같은 계산이에요. 차이는 1.30달러예요. 이 정도로 클라우드를 고르지 않아요. 대신 견적에 안 나오는 것이 있어요. 데이터베이스 백업, 운영체제 업데이트, 새벽에 서버가 멈추면 일어나서 켜는 일. 모두 내 시간이에요." + DATE, part=("p4", "견적 내기"))

MG = O("managed").split("\n")
ia, ig = MG.index("[AWS]"), MG.index("[GCP]")
o = d.page("managed", "4. 견적 내기", "맡겨서 돌리면 줄이 늘고 차이가 벌어져요")
short = lambda l: l.replace("Gemini platform Claude Sonnet 5.6", "Claude Sonnet 5.6").replace("Bedrock Claude Sonnet 5.6", "Claude Sonnet 5.6")  # noqa: E731
for k, (a_, b_, col, n_) in enumerate(((ia, ig - 1, AWS, "AWS · 토큰은 Bedrock"), (ig, next(i for i, l in enumerate(MG) if l.startswith("단가")) - 1, GCP, "GCP · 토큰은 Gemini platform"))):
    t = Term(96 + k * 876, 200, 852, [("out", short(l)) for l in MG[a_ + 1:b_]], fs=25, lh=1.9, title=n_, sid="managed")
    o.append(t.html())
    o.append(t.mark(2, None, "합계", col))
    o.append(t.mark(2, None, MG[b_ - 1][3:] if MG[b_ - 1].startswith("합계") else "합계", col))
o.append(caption(835, "요청은 한 달 10만 건, 질문은 2천 번으로 봤어요. 모델은 입력 4백만, 출력 1백만 토큰이에요.", 1, size=34))
o.append(caption(905, "넘기기 전에, 값을 가장 크게 가른 줄을 세 개만 짚어 봐요.", 3, color=ERR, size=40))
d.save("managed", o, "둘째 견적은 맡기는 방법이에요. 앱은 컨테이너로, 데이터베이스는 관리형으로 맡기고 모델을 붙였어요. 왼쪽이 AWS, 오른쪽이 GCP예요. 화면이 좁아서 모델 이름 앞의 서비스 이름은 제목으로 옮겼어요. 첫 장에서 본 108.59달러와 33.65달러가 여기서 나왔어요. 컨테이너 하나는 Cloud Run이 1 vCPU와 0.5기가, ECS는 기본값인 1 vCPU와 2기가예요. 요청은 한 달에 10만 건이고 한 건에 0.2초로 봤어요. 다 더하면 5.6시간이에요. 질문은 2천 번, 한 번에 입력 2천 토큰, 출력 500토큰이에요. 표에서 값을 가장 크게 가른 줄을 세 개만 찾아봐요. 답은 다음 장에 있어요." + DATE)

GP = [("컨테이너", ("cpu", "mem", "lb", "ip")), ("데이터베이스", ("db", "db_disk")), ("모델", ("tok_in", "tok_out")), ("파일과 비밀 값", ("file", "secret"))]
o = d.page("split", "4. 견적 내기", "차이의 거의 전부가 컨테이너 줄에서 나왔어요")
mx = max(cost("aws", *k_) for _, k_ in GP)
for i, (n_, k_) in enumerate(GP):
    y = 215 + i * 152
    for j, (c_, col) in enumerate((("aws", AWS), ("gcp", GCP))):
        v_ = cost(c_, *k_)
        o += hbar(460, y + j * 58, 1000 * v_ / mx, 50, col, i + 1, f"${v_:.2f}", None, 32)
    o.append(p(f"position:absolute;left:96px;top:{y + 24}px;font-size:40px;font-weight:700;color:{INK};white-space:nowrap", n_))
gap, box_ = TOT["aws"] - TOT["gcp"], cost("aws", *GP[0][1]) - cost("gcp", *GP[0][1])
o.append(caption(850, f"${gap:.2f} 차이 가운데 ${box_:.2f}예요. AWS는 한 대, 로드 밸런서, 공인 IP를 늘 켜 두고, GCP는 요청이 온 시간만 내요.", 5, size=36))
d.save("split", o, f"줄을 네 묶음으로 나눠서 견줬어요. 주황이 AWS, 파랑이 GCP예요. 컨테이너 묶음이 {cost('aws', *GP[0][1]):.2f}달러와 {cost('gcp', *GP[0][1]):.2f}달러예요. 전체 차이 {gap:.2f}달러 가운데 {box_:.2f}달러가 여기서 나왔어요. 6강에서 본 그 차이예요. ECS Express Mode는 손님이 없어도 한 대가 켜져 있고, 로드 밸런서와 공인 IP 세 개도 있어요. Cloud Run은 요청을 처리한 5.6시간만 내요. 데이터베이스는 조금 차이가 나고, 모델은 아예 같아요. 그러니 이 견적이 말하는 것은 GCP가 싸다가 아니에요. 손님이 가끔 오면 0개로 줄어드는 쪽이 싸다예요." + DATE)

RATE = P["cpu"]["gcp"]["usd"] + 0.5 * P["mem"]["gcp"]["usd"]
FIX = cost("aws", "cpu", "mem", "lb", "ip")
HOURS = FIX / RATE
o = d.page("flip", "4. 견적 내기", "쉬지 않고 바쁜 서비스라면 결론이 뒤집혀요")
X0, Y0, XW, YH, YM = 260, 780, 1300, 520, 100
px = lambda h_: X0 + XW * h_ / 730  # noqa: E731
py = lambda v_: Y0 - YH * v_ / YM  # noqa: E731
line = lambda pts, col, order: (f'<svg{WIPE(order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M' + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts)  # noqa: E731
                                + f'" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round"/></svg>')
o.append(f'<div style="position:absolute;left:{X0}px;top:{Y0}px;width:{XW}px;height:3px;background:{INK}"></div>')
o.append(f'<div style="position:absolute;left:{X0}px;top:{Y0 - YH}px;width:3px;height:{YH}px;background:{INK}"></div>')
for v_ in (0, 50, 100):
    o.append(p(f"position:absolute;left:96px;top:{py(v_) - 24:.0f}px;width:140px;text-align:right;font-size:32px;color:{SUB}", f"${v_}"))
for h_, l_ in ((5.6, "5.6시간, 우리 견적"), (HOURS, f"약 {HOURS:.0f}시간"), (730, "730시간")):
    o.append(p(f"position:absolute;left:{px(h_) - (130 if h_ > 100 else 8):.0f}px;top:{Y0 + 18}px;width:{260 if h_ > 100 else 340}px;text-align:{"center" if h_ > 100 else "left"};font-size:32px;font-weight:700;color:{INK}", l_))
o.append(line([(px(0), py(FIX)), (px(730), py(FIX))], AWS, 1))
o.append(line([(px(0), py(0)), (px(730), py(730 * RATE))], GCP, 2))
o.append(p(f"position:absolute;left:{px(20):.0f}px;top:{py(FIX) - 62:.0f}px;font-size:36px;font-weight:900;color:{AWS};white-space:nowrap", f"AWS 늘 켜 둔 한 대, 로드 밸런서, 공인 IP ${FIX:.2f}", fade(1)))
o.append(p(f"position:absolute;left:{px(730) + 24:.0f}px;top:{py(730 * RATE) - 30:.0f}px;font-size:36px;font-weight:900;line-height:1.35;color:{GCP};white-space:nowrap", f"Cloud Run<br>${730 * RATE:.2f}", fade(2)))
o.append(f'<div{fade(3)} style="position:absolute;left:{px(HOURS) - 17:.0f}px;top:{py(FIX) - 17:.0f}px;width:34px;height:34px;border-radius:50%;background:{ERR}"></div>')
o.append(p(f"position:absolute;left:{px(HOURS) + 40:.0f}px;top:{py(FIX) + 26:.0f}px;font-size:36px;font-weight:900;color:{ERR};white-space:nowrap", f"하루 {HOURS / 730 * 24:.0f}시간쯤", fade(3)))
o.append(caption(870, "가로는 한 달 동안 요청을 처리한 시간이에요. 요청 시간으로 내는 단가로 셈했어요.", 4, size=36))
d.save("flip", o, f"정말 그런지 손님을 늘려 봐요. 가로는 한 달 동안 요청을 처리한 시간, 세로는 컨테이너 값이에요. AWS 쪽은 늘 켜 두니까 손님이 많든 적든 {FIX:.2f}달러로 평평해요. Cloud Run은 일한 만큼 올라가요. 우리 견적은 5.6시간이라 맨 왼쪽 바닥이에요. 그런데 한 달에 {HOURS:.0f}시간쯤, 하루로 치면 {HOURS / 730 * 24:.0f}시간쯤 쉬지 않고 일하면 두 값이 같아져요. 한 달 내내 바쁘면 Cloud Run이 {730 * RATE:.2f}달러로 더 비싸요. 한 대가 감당하는 양으로 셈한 거예요. Cloud Run에는 늘 켜 두는 서비스에 맞춘 다른 단가도 있으니, 바쁜 서비스라면 그 단가로 다시 셈해요. 그래서 견적에는 손님이 얼마나 오는지가 꼭 들어가야 해요." + DATE)

o = d.page("cond", "4. 견적 내기", "조건이 다르면 값만 견주지 않아요")
CD = [["메모리", "1GiB", "0.6GiB"], ["한 달 값", f"${P['db']['aws']['usd'] * 730:.2f}", f"${P['db']['gcp']['usd'] * 730:.2f}"]]
o.append(p(f"position:absolute;left:96px;top:205px;font-size:42px;font-weight:900;color:{INK}", "데이터베이스"))
o.append(table(96, 270, 1728, [("", 480), ("AWS db.t4g.micro", 624), ("GCP db-f1-micro", 624)], CD, fs=40, rowh=100, attrs=STAGGER(1, 90), colors={(0, 1): AWS, (0, 2): GCP, (1, 1): AWS, (1, 2): GCP}))
o.append(caption(580, "db-f1-micro는 가동 시간을 보장하지 않는 사양이기도 해요. 연습용이에요.", 1, color=ERR, size=38))
o.append(p(f"position:absolute;left:96px;top:700px;font-size:42px;font-weight:900;color:{INK}", "모델", rise(2)))
o.append(p(f"position:absolute;left:576px;top:700px;font-size:42px;font-weight:700;color:{OK};white-space:nowrap", f"두 곳 모두 ${cost('aws', 'tok_in', 'tok_out'):.2f}", rise(2)))
o.append(p(f"position:absolute;left:576px;top:766px;font-size:36px;color:{SUB};white-space:nowrap", "값이 같으니 모델 목록과 처리하는 나라로 골라요", rise(2)))
o.append(caption(870, "싼 줄을 보면 \"무엇이 빠져서 싼가\"부터 물어봐요.", 3, size=42))
d.save("cond", o, "데이터베이스 줄은 GCP가 싸 보여요. 그런데 옆의 조건을 봐요. 메모리가 1기가와 0.6기가로 다르고, db-f1-micro는 가동 시간을 보장하지 않는 사양이에요. 연습용으로는 괜찮지만 손님이 쓰는 서비스에는 한 단계 위를 골라야 해요. 그러면 값도 올라가요. 조건이 다른 것을 값만 놓고 견주면 안 돼요. 모델은 거꾸로예요. 확인한 모델은 두 곳의 토큰 값이 같았어요. 그러니 값으로 고를 수가 없고, 9강에서 본 것처럼 어떤 모델이 있는지, 어느 나라에서 처리되는지로 골라요. 싼 줄을 만나면 무엇이 빠져서 싼지부터 물어보는 버릇을 들여요." + DATE)

o = d.page("missing", "4. 견적 내기", "견적에 없는 줄이 청구서에는 나와요")
MS = [["인터넷으로 내보내는 데이터", "사진과 영상이 많으면 서버 값보다 커져요"], ["NAT 게이트웨이", "사설 네트워크를 만들면 따라와요. 켜 두기만 해도 나가요"], ["로그 저장", "앱이 말을 많이 하면 쌓여요"], ["무료 제공", "셈에서 빼지 않았어요. 실제로는 더 적게 나와요"], ["약정 할인", "1년 넘게 쓸 것이 확실할 때만 봐요"]]
o.append(table(96, 200, 1728, [("빠진 것", 640), ("얼마나 달라지나요", 1088)], MS, fs=38, rowh=118, attrs=STAGGER(1, 80), colors={(0, 0): ERR, (1, 0): ERR, (2, 0): ERR, (3, 0): OK, (4, 0): OK}))
o.append(caption(930, "빨간 세 줄은 청구서를 키우고, 초록 두 줄은 줄여요.", 2, size=38))
d.save("missing", o, "이 견적에서 뺀 것도 적어 둬요. 견적에 없다고 요금이 없는 건 아니에요. 첫째는 인터넷으로 내보내는 데이터예요. 손님이 사진을 볼 때마다 나가요. 영상이 많은 서비스라면 서버 값보다 커질 수 있어요. 둘째는 2강 청구서에서 가장 큰 줄이었던 NAT 게이트웨이예요. 셋째는 로그예요. 앱이 요청마다 긴 글을 남기면 쌓여요. 아래 두 줄은 반대예요. 두 회사 모두 매달 무료로 주는 양이 있어서 실제로는 더 적게 나와요. 1년 넘게 쓸 것이 확실하면 약정 할인도 있어요. 처음에는 보지 않아도 돼요.")

# part 5 --------------------------------------------------------------------------------------------------------------
F = O("agent-free").replace('\\"', '"')
fake = json.loads(re.search(r"prices = (\{.*?\})", F)[1])
o = d.page("free", "5. 에이전트에게 견적 맡기기", "직접 셈하게 했더니 단가를 지어냈어요")
FR = []
for k_, key, unit, mul in (("virtual_machine", "vm", "시간", 1), ("disk", "disk", "GB·월", 1), ("public_ip", "ip", "시간", 1), ("file_storage", "file", "GB·월", 1), ("model_input", "tok_in", "100만 토큰", 1e6), ("model_output", "tok_out", "100만 토큰", 1e6)):
    FR.append([k_, f"${fake[k_] * mul:g}", f"${P[key]['aws']['usd']:g}", f"${P[key]['gcp']['usd']:.4g}", unit])
o.append(table(96, 200, 1728, [("에이전트가 쓴 이름", 500), ("에이전트의 단가", 380), ("파일의 AWS", 300), ("파일의 GCP", 300), ("단위", 248)], FR, fs=36, rowh=90, mono_cols=(0, 1, 2, 3), attrs=STAGGER(1, 70),
               colors={(r, 1): ERR for r in range(6)} | {(r, 2): AWS for r in range(6)} | {(r, 3): GCP for r in range(6)}))
o.append(caption(830, "같은 폴더에 prices.json이 있었는데 열어 보지도 않았어요. 맞는 단가가 하나도 없어요.", 2, color=ERR, size=38))
o.append(caption(905, "명령은 안전 검사에 걸려 실행되지 않았고, 답에는 금액이 하나도 없었어요.", 3, size=36))
d.save("free", o, "에이전트에게 단가표가 있는 폴더를 주고, 이 단가로 견적을 내 달라고 부탁했어요. 셈은 파이썬으로 해 달라고 했어요. 에이전트는 prices.json을 열지도 않고 단가를 지어내서 명령을 만들었어요. 표의 빨간 칸이 에이전트가 쓴 단가예요. 실제 단가와 맞는 것이 하나도 없어요. 모델 출력은 100만 토큰에 10달러인데 5센트라고 적었어요. 200배 싸요. 명령은 따옴표가 뒤섞여 Claude Code의 안전 검사에 걸렸고 실행되지 않았어요. 답에는 이 명령이 한 달 비용을 안전하게 계산한다고 적혀 있었어요. 이 시험은 한 번만 끝까지 돌렸어요. 두 번째는 10분 안에 끝나지 않아 멈췄어요. 토큰 단가는 보기 쉽게 100만 토큰 값으로 바꿔 적었어요.", part=("p5", "에이전트에게 견적 맡기기"))

A = [l.rstrip() for l in O("agent").split("\n")]
o = d.page("script", "5. 에이전트에게 견적 맡기기", "명령을 정해 줬더니 세 번 모두 금액이 맞았어요")
rows = [("cmd", 'claude -p "…" --tools Bash --allowedTools "Bash(python3 quote.py *)"'), ("out", '[도구] Bash {"command": "python3 quote.py plan-server.json"}')]
rows += [("out", l) for l in A[A.index(next(l for l in A if l.startswith("[답]"))):] if l]
t = term(rows, max_h=620, hi=40, title="CLAUDE.md에 \"셈은 직접 하지 않아요\"라고 적고 quote.py만 열었어요", sid="script")
o.append(t.html())
o.append(t.mark(1, None, "Bash(python3 quote.py *)", AGENT))
o.append(t.mark(2, None, "$14.55", OK))
o.append(t.mark(2, None, "$13.25", OK))
o.append(t.box(3, None, "$27.80", ERR))
o.append(t.tag(3, t.find("$27.80"), "뜻이 없는 숫자예요", ERR, size=30))
o.append(caption(200 + t.h + 36, "하나만 고를 거라서 둘을 더할 까닭이 없어요. 시키지 않은 줄이 끼어들었어요.", 4, size=38))
d.save("script", o, "이번에는 방법을 바꿨어요. CLAUDE.md에 셈은 직접 하지 않고 명령이 돌려준 금액만 옮긴다고 적고, 쓸 명령으로 quote.py를 적어 줬어요. 도구도 그 명령만 열었어요. 세 번 돌려 세 번 모두 금액이 맞았어요. 도구 줄의 설명 글은 길어서 뺐어요. 그래도 한 줄은 버려야 해요. AWS와 GCP의 합계를 더한 27.80달러예요. 둘 가운데 하나만 고를 거라서 둘을 더하면 아무 뜻이 없어요. 부탁하지도 않은 줄이에요. 셈은 스크립트가 하고, 에이전트가 고른 줄과 뜻은 사람이 봐요.")

o = d.page("verify", "5. 에이전트에게 견적 맡기기", "견적을 받으면 다섯 가지를 차례로 확인해요")
VF = [("단위", "시간 단가에 730을 곱했나요? 2천만 토큰을 20으로 바꿨나요?", OR), ("빠진 줄", "부탁한 항목 수와 답의 줄 수가 같나요?", DATA), ("합계", "줄을 직접 더해 봐요", OK), ("고른 줄", "가장 비싼 항목을 에이전트가 골랐다면 직접 찾아봐요", AGENT), ("출처", "prices.json의 값인가요, 모델이 기억에서 꺼낸 값인가요?", ERR)]
for k, (h_, s_, c_) in enumerate(VF):
    y = 210 + k * 140
    o.append(badge(96, y, k + 1, c_, k + 1, 80))
    o.append(big(215, y + 4, h_, c_, k + 1, 50, attrs=DIM("vf")))
    o.append(p(f"position:absolute;left:520px;top:{y + 12}px;font-size:40px;color:{INK};white-space:nowrap", s_, rise(k + 1) + DIM("vf")))
o.append(why("모델은 예전 값을 자신 있게 말해요. 가격은 배운 뒤에도 계속 바뀌어요", 6))
d.save("verify", o, "에이전트든 사람이든, 견적을 받으면 이 순서로 확인해요. 단위가 먼저예요. 시간 단가에 730을 곱했는지, 2천만 토큰을 20으로 바꿨는지 봐요. 둘째는 빠진 줄이에요. 여섯 항목을 부탁했으면 답도 여섯 줄이어야 해요. 셋째는 합계예요. 계산기로 더해 봐요. 넷째는 고른 줄이에요. 한 번 더 돌린 실행에서 합계는 맞았는데 가장 비싼 항목을 공인 IP라고 골랐어요. 9.49달러짜리 서버가 바로 위에 있었는데도요. 다섯째는 출처예요. 단가가 파일에 있는 값인지, 모델이 기억에서 꺼낸 값인지 봐요. 에이전트가 웹에서 단가를 찾아왔다면 다섯째가 가장 중요해요. 실제 계정이 있다면 AWS Pricing Calculator와 Google Cloud 가격 계산기로 한 번 더 확인해요.")

# wrap ----------------------------------------------------------------------------------------------------------------
d.trouble([["서버 줄이 1센트예요", "시간 단가에 1을 곱했어요", "한 달 내내 켜면 730을 넣어요"], ["KeyError", "계획 파일의 이름이 단가표에 없어요", "prices.json의 key를 봐요"], ["확인한 지 …일이 지났어요", "단가를 본 지 90일이 넘었어요", "출처를 다시 읽고 값과 checked를 고쳐요"],
           ["두 견적의 차이가 너무 커요", "켜 두는 시간이나 사양이 달라요", "묶음별로 나눠 조건부터 맞춰요"]],
          "견적을 내다 막히면 이 표를 봐요. 총액이 이상하게 작으면 단위예요. KeyError는 계획 파일에 적은 이름이 prices.json에 없다는 뜻이에요. 셋째 줄은 quote.py가 알려 줘요. 단가를 확인한 지 90일이 넘으면 다시 읽으라고 해요. 넷째 줄은 오늘 배운 거예요. 차이가 크면 결론을 내리기 전에 묶음별로 나눠서 어디서 갈렸는지 봐요.",
          cols=(("메시지·증상", 560), ("원인", 560), ("해결", 608)), fs=30, rowh=140)
d.recap([("클라우드를 고를 때", "처음 맞는 줄", "이미 쓰는 곳, 손님이 오는 모양, 값", ME), ("한 달 값을 셈할 때", "단위부터", "시간 x 730 · GB·월 x 용량", OR), ("두 견적이 다를 때", "묶음별로", "컨테이너, 데이터베이스, 모델, 파일", DATA),
         ("손님이 늘어날 때", "다시 셈하기", "python3 quote.py 계획파일", GCP), ("에이전트에게 맡길 때", "셈은 스크립트", "Bash(python3 quote.py *)", AGENT)],
        "미니 프로젝트에서 동아리 모집 신청 서비스를 두 클라우드로 설계하고, 견적을 낸 뒤 한쪽을 골라요.",
        "오늘 배운 것을 언제 쓰는지로 모았어요. 클라우드는 위에서부터 읽다가 처음 맞는 줄에서 멈춰서 골라요. 값은 단위부터 보고, 두 견적이 다르면 묶음별로 나눠요. 손님이 늘면 다시 셈해요. 에이전트에게는 셈을 맡기지 않고 스크립트를 돌리게 해요. AWS와 GCP 과목은 여기서 끝나요. 새 서비스 이름을 만나면 1강처럼 무슨 일을 맡기는지부터 한 문장으로 적어 봐요. 이제 미니 프로젝트로 처음부터 끝까지 한 번 해 봐요.",
        head="과목을 마치며")
d.cheatsheet("어느 클라우드를 고를까요 한 장", ("고르기", ME, [("회사가 쓰는 곳", "있으면 그곳이에요"), ("화면만", "Vercel"), ("로그인과 DB", "Supabase, Firebase"), ("손님이 가끔", "GCP Cloud Run"), ("카드 없이", "AWS 무료 플랜"), ("모델", "서버와 따로 골라요")]),
             ("견적 내기", OR, [("시간", "한 달 내내 켜면 730을 곱해요"), ("GB·월", "용량만 곱해요"), ("100만 토큰", "2천만이면 20을 곱해요"), ("source, checked", "없으면 쓰지 않는 단가예요"), ("조건", "메모리, 보장, 켜 두는 시간을 맞춰요"), ("빠진 것", "나가는 데이터, NAT, 로그")]),
             "왼쪽은 고르는 순서, 오른쪽은 견적을 읽는 법이에요. 금액은 일부러 적지 않았어요. 바뀌니까요. 필요할 때 prices.json을 다시 확인하고 quote.py를 돌려요. 이 과목을 마친 뒤에도 두고 쓸 수 있는 한 장이에요.", kw=(300, 300))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "question"), ("Search", ME, "상황으로 고르기", "ladder1", "mix"), ("Database", DATA, "단가표 읽기", "price", "unit"), ("Activity", GCP, "견적 내기", "server", "missing"), ("Chat", AGENT, "에이전트에게 견적 맡기기", "free", "verify")]
d.finish(["cover", "toc", "hook", "question", "ladder1", "ladder2", "mix", "price", "unit", "server", "managed", "split", "flip", "cond", "missing", "free", "script", "verify", "trouble", "recap", "cheatsheet"], PARTS,
         "1파트에서 세 배 넘게 다른 두 견적을 봐요. 2파트에서 상황으로 먼저 고르고, 3파트에서 단가 한 줄을 읽는 법을 익혀요. 4파트에서 견적을 두 번 내고, 어느 줄이 값을 갈랐는지, 언제 결론이 뒤집히는지 봐요. 5파트는 에이전트에게 견적을 맡겼을 때 생긴 일과 사람이 확인하는 순서예요.")
