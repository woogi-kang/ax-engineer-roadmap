"""Generates every slide of "모델 호출이 실패할 때" (LLM API와 프롬프팅 7강) and slides/deck.json.

Story: 300 reviews go out at once, 290 come back with 429 and nothing is saved. Part 2 sorts the failures (fix or send again) and sets
time limits. Part 3 sends again with growing, random waits. Part 4 keeps the traffic under the limit. Part 5 checks answers that came with
a 200 and saves each one, so a stopped job goes on. Part 6 caps a customer's tokens per day and says what a company adds.

Real output: tools/demo.py (tools/out/*.txt). Code is read from start/ and project/.
Roles: send again blue, fix orange, right green, limits purple, failed red.
Usage: python3 tools/gen.py slides
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *  # noqa: E402,F403

HERE = os.path.dirname(os.path.abspath(__file__))
d = Deck(sys.argv[1], "모델 호출이 실패할 때", subject="LLM API와 프롬프팅", n=7, created="2026-12-31T05:00:00Z")
AGAIN, FIX, OK, CAP, BAD = BL, OR, GR, PUR, RED
FOLDER = "review-job"
ORDER = ["cover", "toc", "rush", "limits", "map", "errors", "split", "credit", "slow", "timeout", "loop", "same", "mixed", "after", "ends", "layers",
         "sweep", "sem", "pace", "tokens", "two00", "read", "longer", "store", "resume", "done", "race", "reserve", "settle", "field", "choose",
         "trouble", "recap", "cheatsheet"]


def S(path, start=None, n=None, dedent=0):
    return src(HERE, path, start, n, dedent)


def L(name):
    return out_lines(HERE, name)


def mid(values):
    return sorted(values)[len(values) // 2]


# ---- numbers, taken from the saved runs (three each, the middle one) ----
HERD = [[list(map(float, re.search(r"성공 (\d+)건, 실패 (\d+)건, 429 (\d+)번, ([\d.]+)초", l).groups())) for l in L(f"herd_{k}")[1:]] for k in "123"]
SAME, MIXED = ([mid([run[i][j] for run in HERD]) for j in range(4)] for i in (0, 1))
SWEEP = [[re.search(r"동시에 +(\d+)건, (.+?): +([\d.]+)초, 보낸 요청 (\d+)번, 429 (\d+)번, 실패 (\d+)건", l).groups() for l in L(f"limits_{k}")[1:]] for k in "123"]
SW = [(SWEEP[0][i][0], SWEEP[0][i][1], *(mid([float(run[i][j]) for run in SWEEP]) for j in range(2, 6))) for i in range(len(SWEEP[0]))]
BINS = json.loads(L("herd_bins")[1])
QUOTA = [re.search(r"답 (\d+)건, 거절 (\d+)건, 쓴 토큰 ([\d,]+)개", l).groups() for l in L("quota")[1:]]
STOPPED = int(re.search(r"저장한 결과 (\d+)건", L("stop")[-1])[1])

# =====================================================================================================================
art = [T(1010, 214, "리뷰 300건을 보냈을 때", 34, "#DDE2EC", attrs=rise(1))]
for k, (nm, t_, col) in enumerate((("429", "한도를 넘은 요청", BAD), ("529", "서버가 바쁠 때", FIX), ("시간 초과", "응답이 늦을 때", CAP), ("200", "성공인데 답이 잘렸을 때", OK))):
    art += [plate(1010, 286 + k * 118, 230, 86, col, None, 14, rise(2) + DELAY(k * 70), cell(nm, 34, "#FFFFFF")), T(1270, 306 + k * 118, t_, 33, "#F6F5F1", attrs=rise(2) + DELAY(k * 70))]
d.cover(["모델 호출이", "실패할 때"], ["한도, 늦은 응답, 잘린 답을", "코드에서 처리해요"], art,
        "모델 API를 부르다 보면 실패하는 요청이 꼭 나와요. 한 건씩 물어볼 때는 드물지만 수백 건을 보내면 매번 만나요. 이번 강의에서는 리뷰 300건을 분류하는 프로그램을 만들면서 실패를 하나씩 처리해요. 한도를 넘은 요청은 기다렸다가 다시 보내고, 늦는 응답은 끊고, 200으로 온 잘린 답도 골라내요. 진짜 모델 대신 연습용 서버를 내 컴퓨터에 켜서 쓰니까 API 키와 요금은 필요 없어요.")

# =====================================================================================================================
E1 = "1. 한꺼번에 보낸 300건"
o = d.page("rush", E1, "300건을 보냈는데 저장한 답은 0건이에요")
R = L("rush")
t = Term(96, 200, 1728, [("cmd", "uv run rush.py"), ("out", R[1]), ("err", "Traceback (most recent call last):"), ("dim", "…"), ("err", next(l for l in R if l.startswith("httpx2.HTTPStatusError")))], 28, "터미널 · " + FOLDER, tid="rushterm", sid="rush")
seen = eval(R[1].split(": ", 1)[1])
o += [t.html(), t.box(1, 1, f"429: {seen[429]}", BAD)]
y = 200 + t.h + 60
for k, (h, v, b_, col) in enumerate((("보낸 요청", "300건", "asyncio.gather로 한꺼번에", INK), ("답을 받은 요청", f"{seen[200]}건", "429를 받은 나머지는 처리하지 않았어요", OR), ("저장한 답", "0건", "오류로 멈춰서 받은 답도 사라졌어요", BAD))):
    x = 96 + k * 588
    o += [T(x, y, h, 32, SUB, attrs=rise(2)), T(x, y + 48, v, 76, col, attrs=rise(2)), T(x, y + 160, b_, 30, INK, 540, attrs=rise(2), weight=400)]
o.append(shake(2, "rushterm"))
o.append(caption(900, "답을 만드는 데 쓴 토큰은 요금에 들어가는데, 처음부터 다시 보내야 해요.", 3))
d.save("rush", o, f"리뷰 300건을 한꺼번에 보내면 대부분 거절당해요. 답을 받은 요청은 {seen[200]}건이고, 나머지 {seen[429]}건은 429를 받았어요. 429는 정해진 시간에 보낼 수 있는 양을 넘었다는 상태 코드예요. rush.py는 모든 응답이 온 다음에 파일 하나로 저장하는 코드예요. 그래서 429 하나 때문에 오류로 멈추면, 정상으로 받은 답까지 모두 사라져요. 실제 모델을 썼다면 그 답을 만드는 데 든 요금은 내야 해요. 오류가 길게 나오는 부분은 줄였어요.", part=("p1", "한꺼번에 보낸 300건"))

o = d.page("limits", E1, "모델 서버가 정해 둔 한도 세 가지")
LIM = [("요청 수", "1초에 20건", "짧은 요청도 1건으로 계산해요", next(l for l in L("rush") if "429" in l), CAP), ("토큰 수", "1초에 3,000개", "긴 글을 보내면 요청 수보다 먼저 차요", "", CAP), ("동시에 처리하는 수", "10건", "앞 요청이 끝나야 다음 요청을 받아요", "", CAP)]
for k, (h, v, b_, _, col) in enumerate(LIM):
    x = 96 + k * 588
    o += [T(x, 212, h, 34, SUB, attrs=rise(1 + k) if k else ""), T(x, 262, v, 60, col, attrs=rise(1 + k) if k else ""), T(x, 356, b_, 30, INK, 540, attrs=rise(1 + k) if k else "", weight=400)]
ER = L("errors")
t = Term(96, 452, 1728, [("dim", "한도를 넘었을 때 오는 오류"), ("err", next(l for l in ER if "동시에 10건" in l)), ("err", next(l for l in ER if "토큰 1초" in l))], 30, "터미널 · 연습용 서버", attrs=rise(4), sid="limits")
o += [t.html(), t.box(5, 1, "'retry-after': '1'", OR)]
o.append(sides(96, 452 + t.h + 50, 1728, [("1분 한도를 1초 단위로 나눠 적용하기도 해요", "1분에 1,200건이 한도여도 1초에 20건으로 나눠 적용하는 서버라면, 첫 1초에 300건을 보냈을 때 대부분 거절당해요.", CAP, 5)], 40, 34))
d.save("limits", o, "모델 서버가 세는 한도는 세 가지예요. 요청의 수, 토큰의 수, 동시에 처리하는 수예요. 회사마다 세는 방법과 값이 달라요. 실제 서비스는 보통 1분에 몇 건, 몇 토큰으로 적혀 있는데, 실습에서는 기다리는 시간을 줄이려고 1초로 바꿨어요. Anthropic의 한도는 정해진 시각에 한꺼번에 채워지지 않고 조금씩 다시 차요. 1분에 60건이라는 한도를 1초에 1건으로 나눠 적용할 수 있다고도 문서에 적혀 있어요. 이런 서버에서는 1분 합계가 한도 안이어도 한순간에 몰아 보내면 429를 받아요. 오류에 붙은 retry-after는 몇 초 뒤에 다시 보내라는 헤더예요.")

o = d.page("map", E1, "실패를 처리하는 곳을 파일로 나눠요")
FL = [("pace.py", "보내는 속도 맞추기", CAP, "4파트"), ("call.py", "제한 시간, 다시 보내기", AGAIN, "2, 3파트"), ("verdict.py", "200인 답 확인하기", FIX, "5파트"), ("store.py", "하나씩 저장하기", OK, "5파트")]
for k, (f, s_, col, pt) in enumerate(FL):
    x = 96 + k * 446
    o += [nbox(x, 330, 390, 150, f, col, s_, None if not k else 1, fs=36), T(x, 496, pt, 28, SUB, 390, align="center")]
    if k:
        o.append(arrow(x - 52, 405, x - 8, 405, SUB, 1))
o += [svgpath("flow", "M 120 270 L 1680 270"), dot(1680, 270, "리뷰 1건", INK, PATH(2, "flow", 1800), 26)]
o += [T(96, 600, "classify.py", 34, INK, mono=True, attrs=rise(3)), T(340, 602, "네 파일을 이어서 리뷰 300건을 처리해요. 멈춰도 끝난 리뷰는 건너뛰어요.", 31, INK, attrs=rise(3), weight=400), line(96, 664, 1728),
      T(96, 690, "quota.py", 34, INK, mono=True, attrs=rise(3)), T(340, 692, "고객이 직접 쓰는 문의 챗봇에서, 한 고객이 하루에 쓸 토큰 수를 제한해요. (6파트)", 31, INK, attrs=rise(3), weight=400)]
o.append(caption(830, "요청을 보내는 코드가 한곳에 있으면, 다시 보내는 규칙과 제한 시간을 그 파일에서만 고쳐요.", 4))
d.save("map", o, "오늘 만들 파일이에요. 리뷰 한 건은 왼쪽에서 오른쪽으로 지나가요. pace.py에서 보낼 차례를 기다리고, call.py에서 요청을 보내고, 실패하면 다시 보내요. 답이 오면 verdict.py가 쓸 수 있는 답인지 확인하고 store.py가 저장해요. 화면이나 배치 프로그램마다 요청 코드를 따로 적으면 다시 보내는 규칙도 제각각이 돼요. 한 파일에 모아 두면 나중에 게이트웨이나 다른 모델로 바꿀 때도 그 파일만 고치면 돼요.")

# =====================================================================================================================
E2 = "2. 실패를 나누고 제한 시간 정하기"
o = d.page("errors", E2, "틀린 요청을 하나씩 보내 상태 코드 보기")
rows = [("cmd", "uv run try_errors.py")] + [("ok" if l.startswith("200") else "warn" if l[:3] in ("400", "401", "404", "413") else "err", l) for l in ER[1:]]
t = Term(96, 200, 1728, rows, 30, "터미널 · " + FOLDER, sid="errors")
o += [t.html()]
o += [t.rows_band(1, t.find("400 "), t.find("413 "), FIX), t.rows_band(2, t.find("500 "), t.find("529 "), AGAIN), t.box(3, t.find("남은 금액"), "'x-should-retry': 'false'", OR)]
o.append(caption(200 + t.h + 34, "가운데 네 줄은 요청이 잘못됐고, 500과 529는 서버 쪽 문제예요.", 2))
o.append(sides(96, 200 + t.h + 104, 1728, [("오류 본문도 함께 읽어요", "같은 429라도 이유가 다르고, 이유는 본문의 message와 code에 적혀 있어요.", INK, 3)], 40, 32))
d.save("errors", o, "상태 코드마다 원인이 어디에 있는지 달라요. 연습용 서버에 일부러 틀린 요청을 보냈어요. 400, 401, 404, 413은 우리가 보낸 요청이 잘못된 경우예요. 500과 529는 요청은 맞는데 서버에서 처리하지 못한 경우예요. 529는 Anthropic이 서버가 몰렸을 때 쓰는 코드이고, OpenAI는 같은 상황에 503을 보내요. 마지막 세 줄은 모두 429이지만 이유가 달라요. 남은 금액이 없다는 429는 기다려도 풀리지 않아요. 연습용 서버의 오류 본문은 OpenAI의 모양을 따라 만들었어요.", part=("p2", "실패를 나누고 제한 시간 정하기"))

o = d.page("split", E2, "다시 보낼 오류와 고쳐야 할 오류")
SP = [("요청을 고쳐요", FIX, [("400", "형식이나 값이 틀렸어요"), ("401 402 403", "키, 결제, 권한에 문제가 있어요"), ("404", "모델 이름이나 주소가 틀렸어요"), ("413", "요청이 너무 커요")]),
      ("기다렸다 다시 보내요", AGAIN, [("408 409", "시간이 지났거나 다른 요청과 부딪쳤어요"), ("429", "한도를 넘었어요"), ("500 502 503 504 529", "서버가 처리하지 못했어요"), ("시간 초과", "연결하지 못했거나 응답이 늦어요")])]
for k, (h, col, items) in enumerate(SP):
    x = 96 + k * 884
    o += [T(x, 206, h, 40, col, attrs=rise(1 + k) if k else "")]
    for j, (c_, b_) in enumerate(items):
        y = 290 + j * 128
        o += [line(x, y - 14, 844).replace("1728px", "844px"), T(x, y, c_, 36, col, mono=c_[0].isdigit(), attrs=rise(1 + k) if k else ""), T(x, y + 54, b_, 30, INK, attrs=rise(1 + k) if k else "", weight=400)]
o.append(caption(830, "왼쪽은 네 번 보내도 같은 오류를 네 번 받아요. 401부터 404까지는 나머지 리뷰도 모두 실패하니 작업 전체를 멈춰요.", 3))
d.save("split", o, "왼쪽은 요청을 고쳐야 하는 오류이고, 오른쪽은 기다렸다가 다시 보낼 오류예요. 공식 SDK도 같은 기준을 써요. Anthropic과 OpenAI의 파이썬 SDK는 연결 오류와 시간 초과, 408, 409, 429, 500 이상에서만 다시 보내요. 왼쪽 오류도 두 가지로 처리해요. 400은 그 리뷰 한 건의 문제일 때가 많아서 그 리뷰만 실패로 적어요. 401과 404는 키나 모델 이름이 틀린 것이라 나머지 299건도 똑같이 실패하니, 다음 요청을 보내지 않고 작업 전체를 멈춰요. 402는 결제에 문제가 있을 때 Anthropic이 보내는 코드예요.")

o = d.page("credit", E2, "429인데 기다려도 풀리지 않는 오류")
c = Code(96, 200, 1728, S("project/call.py", "def worth_retry", 6), "call.py", "py", 30, FOLDER)
o += [c.html(), c.lsp(1, 2, 3), c.lsp(2, 5, 1), lspot_off(3)]
y = 200 + c.h + 50
o.append(sides(96, y, 1728, [("서버가 다시 보내지 말라고 알려 줘요", "x-should-retry가 false면 상태 코드가 429여도 멈춰요. 금액을 다 썼거나 정해 둔 지출 한도에 닿았을 때예요.", FIX, 1),
                             ("헤더가 없으면 상태 코드로 정해요", "409는 다른 요청과 부딪쳤다는 뜻이고, 500 이상에는 529도 들어가요.", AGAIN, 2)], 40, 34))
o.append(caption(y + 310, "헤더 없이 오는 요금 오류도 있어요. 쓰는 API의 문서에서 code 값을 찾아 멈출 오류에 추가해요.", 3))
d.save("credit", o, "worth_retry는 받은 응답을 보고 다시 보낼지 정하는 함수예요. 먼저 x-should-retry 헤더를 확인해요. 서버가 다시 보낼지를 직접 알려 주는 헤더예요. Anthropic의 SDK는 상태 코드보다 이 값을 먼저 따르고, OpenAI 문서도 false면 멈추라고 안내해요. 남은 금액이 없어서 온 429는 1초 뒤에도, 한 시간 뒤에도 똑같이 실패해요. 이때는 결제 화면에서 금액이나 한도를 고쳐야 해요. OpenAI 문서는 모든 요금 오류에 이 헤더가 붙는다고 기대하지 말라고 안내해요. 그래서 실제 서비스에서는 credit_balance_exhausted 같은 code 값도 함께 확인해요. Anthropic은 콘솔에서 직접 정한 지출 한도에 닿으면 429 대신 400을 보내기도 하니, 400이 이어질 때도 본문을 읽어요.")

o = d.page("slow", E2, "read만 정하면 전체 시간은 제한되지 않아요")
TL = L("timeouts")[1:]
t = Term(96, 200, 1728, [("cmd", "uv run try_timeout.py"), ("err", TL[0]), ("ok", TL[1]), ("err", TL[2]), ("ok", TL[3])], 30, "터미널 · " + FOLDER, sid="slow")
o += [t.html()]
o += [t.box(1, 1, "10.2초 걸림", BAD) if "10.2초" in TL[0] else t.box(1, 1, TL[0].split(", ")[-1], BAD), t.box(2, 2, "ReadTimeout", OK), t.box(3, 3, TL[2].split(", ")[-1], BAD), t.box(4, 4, "TimeoutError", OK)]
y = 200 + t.h + 72
o.append(T(96, y, "always-drip이 답을 보내는 모습", 28, SUB, attrs=rise(3)))
for k in range(12):
    o.append(plate(96 + k * 100, y + 56, 40, 60, AGAIN if k < 8 else "#C9CCD3", None, 8, rise(3) + DELAY(k * 40)))
o += [T(1320, y + 62, "0.5초마다 한 조각", 30, AGAIN, attrs=rise(3)), f'<div{WIPE(4)} style="position:absolute;left:96px;top:{y + 140}px;width:780px;height:8px;border-radius:4px;background:{OK}"></div>', T(900, y + 122, "전체 4초에서 끊어요", 30, OK, attrs=rise(4))]
o.append(caption(y + 240, "조각이 3초 안에 계속 오면 read 제한 시간에 걸리지 않아요. 요청 전체의 시간은 asyncio.timeout으로 제한해요.", 4))
d.save("slow", o, "제한 시간을 두 가지로 나눠 적어야 해요. 첫 줄은 제한 시간이 없는 요청이라 10초짜리 응답을 끝까지 기다렸어요. 둘째 줄처럼 read를 3초로 적으면 3초 만에 끊어요. 그런데 read는 다음 조각이 올 때까지 기다리는 시간이에요. 0.5초마다 조금씩 보내는 always-drip에서는 조각이 3초 안에 계속 와서, 끊기지 않고 6초 넘게 걸렸어요. 답을 쓰는 대로 조금씩 받는 스트리밍도 이렇게 도착해요. asyncio.timeout은 안에 있는 코드가 모두 끝날 때까지의 시간을 재요. 그래서 넷째 줄은 4초에 끊겼어요.")

o = d.page("timeout", E2, "제한 시간 세 가지를 따로 정해요")
o.append(table(96, 200, 1728, [("재는 시간", 420), ("실습 값", 220), ("적는 곳", 560), ("시간이 지나면", 528)],
               [["서버에 연결하기", "2초", "httpx2.Timeout(…, connect=2)", "ConnectTimeout"], ["다음 조각 기다리기", "3초", "httpx2.Timeout(3, …)", "ReadTimeout"], ["다시 보내기까지 모두", "30초", "asyncio.timeout(30)", "TimeoutError"]],
               fs=31, rowh=92, mono_cols=(2, 3), colors={(0, 1): AGAIN, (1, 1): AGAIN, (2, 1): AGAIN}, attrs=STAGGER(1)))
c = Code(96, 580, 1728, S("project/classify.py", "            async with asyncio.timeout", 2, 12), "classify.py", "py", 30, FOLDER, attrs=rise(2))
o += [c.html(), c.box(2, 0, "asyncio.timeout(JOB_SECONDS)", AGAIN)]
o.append(sides(96, 580 + c.h + 44, 1728, [("평소 걸리는 시간을 재서 정해요", "연습용 서버는 0.2~0.4초에 답해서 3초로 정했어요. 진짜 모델은 수십 초가 걸리기도 하니, 잰 값의 대부분이 통과하게 적어요.", INK, 3)], 40, 32))
d.save("timeout", o, "연결, 응답, 작업 전체의 제한 시간을 따로 정해요. 연결은 서버가 켜져 있으면 금방 되니 짧게 적어요. 응답을 기다리는 시간은 모델이 답을 쓰는 시간이라 훨씬 길어요. 마지막은 다시 보내고 기다리는 시간까지 모두 더한 제한이에요. 2초, 3초, 30초는 연습용 서버에 맞춰 이 강의에서 고른 값이에요. 공식 SDK의 기본값은 10분이라, 고객이 화면 앞에서 기다리는 기능에는 너무 길어요. AWS의 글은 응답 시간을 재서 천 건 중 한 건쯤만 잘못 끊기는 값을 고르는 방법을 소개해요.")

# =====================================================================================================================
E3 = "3. 간격을 늘려 다시 보내기"
o = d.page("loop", E3, "네 번까지 보내고 나면 실패로 끝내요")
LOOP = '''async def send(client, payload, pace=None):
    for n in range(1, TRIES + 1):
        …
        try:
            response = await client.post("/chat/completions", json=payload)
        except httpx2.TransportError as error:
            problem = CallFailed(None, type(error).__name__)
        else:
            if response.status_code == 200:
                return response.json()
            …
            if not retry or after > MAX_AFTER:
                raise problem
        if n < TRIES:
            await asyncio.sleep(wait_time(n, after))
    raise problem'''
c = Code(96, 200, 1180, LOOP, "call.py · 줄인 코드", "py", 24, FOLDER, lh=1.5)
o += [c.html()]
for k, (i, n_) in enumerate(((5, 2), (8, 2), (11, 2), (13, 2))):
    o.append(c.lsp(1 + k, i, n_))
o.append(lspot_off(5))
NT = [("연결 실패와 시간 초과", "상태 코드가 없어서 예외로 잡아요", FIX), ("성공하면 바로 반환", "남은 횟수는 쓰지 않아요", OK), ("고쳐야 할 오류면 멈춤", "한 번만 보내고 끝나요", BAD), ("마지막이 아니면 기다림", "네 번째 뒤에는 기다리지 않아요", AGAIN)]
for k, (h, b_, col) in enumerate(NT):
    s, hh = side(1320, 214 + k * 158, 504, h, b_, col, 1 + k, 30)
    o.append(s)
o.append(caption(200 + c.h + 24, "TRIES = 4는 처음 보낸 것까지 센 횟수예요.", 5))
d.save("loop", o, "send 함수는 요청을 네 번까지 보내요. 제한 시간이 지나거나 연결이 끊기면 상태 코드가 없으니 예외로 잡아요. httpx2의 TransportError는 연결 실패와 시간 초과를 모두 포함하는 부모 예외예요. 200을 받으면 본문을 반환하고, 고쳐야 할 오류면 바로 멈춰요. 나머지는 기다렸다가 반복문의 처음으로 돌아가요. FastAPI 10강의 주문은 두 번 저장되면 안 돼서 멱등 키를 붙였어요. 리뷰 분류는 같은 요청을 두 번 처리해도 데이터가 틀어지지 않아서 멱등 키를 쓰지 않아요. 대신 답을 만든 만큼 요금이 두 번 나올 수 있어요. 화면에서는 몇 줄을 점으로 줄였어요.", part=("p3", "간격을 늘려 다시 보내기"))


def bins_chart(name, color, x0=150, y0=820, w=66, hmax=520):
    out = [f'<div style="position:absolute;left:{x0 - 10}px;top:{y0}px;width:{24 * w + 20}px;height:3px;background:{SUB}"></div>']
    for k, v in enumerate(BINS[name]):
        h = round(v / 100 * hmax)
        if v:
            out.append(f'<div id="b{k}" style="position:absolute;left:{x0 + k * w + 4}px;top:{y0 - h}px;width:{w - 8}px;height:{max(h, 4)}px;border-radius:6px 6px 0 0;background:{color}"></div>')
        if v >= 25:
            out.append(T(x0 + k * w - 20, y0 - h - 46, str(v), 30, color, w + 40, align="center"))
    for s_ in range(0, 13, 2):
        out.append(T(x0 + s_ * 2 * w - 40, y0 + 12, f"{s_}초", 24, SUB, 80, align="center"))
    return out


o = d.page("same", E3, "모두 똑같이 기다리면 같은 순간에 다시 몰려요")
o += [T(96, 190, "리뷰 100건을 한꺼번에 보내고, 실패하면 1초, 2초, 4초를 기다렸다 다시 보냈어요", 30, SUB)] + bins_chart("same", BAD)
o += [T(930, 300, f"실패 {SAME[1]:.0f}건", 64, BAD, attrs=rise(1)), T(930, 392, f"429를 {SAME[2]:.0f}번 받았어요", 34, INK, attrs=rise(1), weight=400)]
o.append(caption(900, "막대는 0.5초 동안 보낸 요청 수예요. 두 번째에도 90건이 한꺼번에 도착해서 10건 남짓만 처리됐어요.", 2))
d.save("same", o, f"기다리는 시간이 모두 같으면 요청이 다시 몰려요. 100건을 한꺼번에 보내면 10건쯤만 통과하고 나머지는 429를 받아요. 모두 똑같은 시간을 기다렸다가 다시 보내니, 2초 뒤에 90건이 또 한꺼번에 도착해요. 기다리는 시간을 두 배로 늘려도 마찬가지예요. 네 번을 다 쓰고도 {SAME[1]:.0f}건이 실패했어요. 막대 그래프는 한 번 실행하면서 0.5초마다 보낸 요청을 센 값이고, 실패한 건수는 같은 실험을 세 번 해서 가운데 값을 적었어요. 기다린 시간에는 서버가 보낸 retry-after 1초도 더했어요.")

o = d.page("mixed", E3, "무작위로 기다리면 요청이 흩어져요", transition="magic")
o += [T(96, 190, "기다리는 시간만 0초부터 1초, 2초, 4초 사이에서 무작위로 골랐어요", 30, SUB)] + bins_chart("mixed", OK)
o += [T(930, 300, f"실패 {MIXED[1]:.0f}건", 64, OK, attrs=rise(1)), T(930, 392, f"429를 {MIXED[2]:.0f}번 받았어요", 34, INK, attrs=rise(1), weight=400)]
o.append(caption(900, "보내는 횟수의 상한은 똑같이 네 번이에요. 몰리지 않으니 같은 한도 안에서 더 많은 요청이 처리돼요.", 2))
d.save("mixed", o, f"기다리는 시간에 무작위 값을 넣는 것을 지터라고 해요. 앞 장과 같은 100건이고, 기다리는 시간만 0초부터 정해진 상한 사이에서 무작위로 골랐어요. 두 번째 요청부터는 여러 순간으로 나뉘어 도착해요. 실패는 {SAME[1]:.0f}건에서 {MIXED[1]:.0f}건으로 줄었고, 429도 {SAME[2]:.0f}번에서 {MIXED[2]:.0f}번으로 줄었어요. 세 번 실행한 가운데 값이에요. 무작위라서 한두 건이 실패할 때도 있어요. FastAPI 10강에서는 계산으로 확인했고, 이번에는 한도가 있는 서버에 직접 보내서 쟀어요.")

o = d.page("after", E3, "서버가 알려 준 시간에 무작위 시간을 더해요")
mstyle = f"position:absolute;left:96px;top:200px;width:1728px;height:218px;box-sizing:border-box;background:{ED_BG};border-radius:16px;padding:44px 48px;font-family:{MONO};font-size:34px;line-height:1.9;color:#D4D4D4;white-space:pre"
sp = lambda key, s_, col: tok(key, e(s_).replace(" ", "&#160;"), f"color:{col}")
head_ = sp("def", "def ", "#569CD6") + sp("nm", "wait_time", "#DCDCAA") + sp("ar", "(n, after=0):", "#D4D4D4") + "<br>" + sp("in", "    ", "#D4D4D4") + sp("ret", "return ", "#C586C0") + sp("af", "after + ", "#9CDCFE")
o.append(f'<div id="wt1"{MORPH_FROM()} style="{mstyle}"><p style="font-family:inherit;font-size:inherit;line-height:inherit">{head_}{sp("pw", "2 ** (n - 1)", "#B5CEA8")}</p></div>')
o.append(f'<div id="wt2"{MORPH(1, "wt1")} style="{mstyle}"><p style="font-family:inherit;font-size:inherit;line-height:inherit">{head_}{sp("ru", "random.uniform(0, ", "#DCDCAA")}{sp("mn", "min(MAX_WAIT, ", "#DCDCAA")}{sp("pw", "2 ** (n - 1)", "#B5CEA8")}{sp("cl", "))", "#D4D4D4")}</p></div>')
o.append(sides(96, 478, 1728, [("after는 retry-after 헤더의 값", "서버가 1초 뒤라고 하면 1초는 꼭 기다려요. 그보다 먼저 보내면 또 거절당해요.", CAP, 2),
                               ("무작위 시간을 더하는 이유", "거절당한 요청이 모두 retry-after: 1을 받았다면, 1초만 기다려서는 또 함께 도착해요.", AGAIN, 3),
                               ("MAX_WAIT은 8초", "두 배씩 늘리면 열 번째에는 512초예요. 8초를 넘지 않게 막아요.", INK, 4)], 36, 34))
o.append(caption(960, "retry-after가 없으면 after는 0이라 무작위 시간만 기다려요.", 4))
d.save("after", o, "retry-after를 먼저 지키고, 그 위에 무작위 시간을 더해요. 서버가 언제 자리가 나는지 알고 보내 준 값이라 우리가 짐작한 시간보다 정확해요. 다만 같은 순간에 거절당한 요청은 모두 같은 값을 받아서, 그대로 지키기만 하면 또 몰려요. 공식 SDK는 이 헤더가 있으면 적힌 만큼 기다려요. 우리는 요청을 수백 건씩 보내는 프로그램이라 무작위 시간을 더했어요. 최대 8초는 Anthropic SDK가 쓰는 상한과 같은 값이에요. retry-after에는 초 대신 날짜가 올 수도 있는데, 실습 코드는 숫자만 읽고 날짜가 오면 0으로 처리해요.")

o = d.page("ends", E3, "다시 보내기를 끝내는 조건 세 가지")
EN = [("횟수", "4번", "TRIES", "네 번을 보내도 안 되면 실패로 적고 다음 리뷰로 넘어가요", AGAIN), ("서버가 알려 준 시간", "20초", "MAX_AFTER", "retry-after가 20초보다 길면 기다리지 않고 바로 실패로 끝내요", CAP), ("전체 시간", "30초", "JOB_SECONDS", "보내고 기다린 시간을 모두 더해 30초가 지나면 끊어요", FIX)]
for k, (h, v, nm, b_, col) in enumerate(EN):
    y = 210 + k * 200
    dim = rise(1 + k) + DIM("ends")
    o += [T(96, y, h, 34, SUB, attrs=dim), T(96, y + 52, v, 70, col, attrs=dim), T(560, y + 14, nm, 36, col, mono=True, attrs=dim), T(560, y + 74, b_, 33, INK, attrs=dim, weight=400), line(96, y + 172, 1728)]
o.append(caption(850, "실패한 리뷰는 저장하지 않아요. 나중에 다시 실행하면 그 리뷰만 또 보내요.", 4))
d.save("ends", o, "언제까지 다시 보낼지를 정해 두지 않으면 프로그램이 끝나지 않아요. 횟수, 서버가 알려 준 시간, 전체 시간 가운데 하나라도 넘으면 멈춰요. retry-after가 몇 분이나 되면 그동안 기다리는 것보다 실패로 끝내고 나중에 다시 실행하는 편이 나아요. 네 번, 20초, 30초는 모두 이 강의에서 고른 값이에요. 밤에 실행하는 작업이면 늘리고, 고객이 화면에서 기다리는 기능이면 줄여요. 실패한 리뷰의 번호와 이유는 마지막에 출력해서 확인해요.")

o = d.page("layers", E3, "SDK와 내 코드가 모두 다시 보내면 12번이 돼요")
t = Term(96, 200, 1728, [("cmd", "uv run try_layers.py"), ("err", L("layers")[1])], 30, "터미널 · 늘 529로 답하는 서버", sid="layers")
o += [t.html(), t.box(1, 1, "12번", BAD)]
y = 200 + t.h + 60
for r in range(4):
    for k in range(3):
        o.append(plate(560 + k * 120, y + r * 78, 104, 60, BAD if k else FIX, None, 10, rise(2) + DELAY((r * 3 + k) * 60), cell(str(r * 3 + k + 1), 28, "#FFFFFF")))
o += [T(96, y + 6, "내 코드가 4번", 34, INK, attrs=rise(2)), T(96, y + 60, "한 번마다 SDK가 3번", 34, INK, attrs=rise(2)), T(96, y + 128, "4 × 3 = 12", 52, BAD, mono=True, attrs=rise(3))]
o.append(sides(1010, y, 814, [("한 곳에서만 다시 보내요", "공식 SDK를 쓰면 max_retries=0으로 끄고 내 코드에 맡기거나, 내 반복문을 지우고 SDK에 맡겨요.", AGAIN, 3), ("두 SDK 모두 기본값이 2번", "따로 적지 않아도 처음 요청까지 세 번 보내요.", INK, 3)], 40, 32))
o.append(caption(880, "바쁜 서버에 요청을 12배로 보내면 서버가 회복하는 데 더 오래 걸려요.", 4))
d.save("layers", o, "공식 SDK에는 다시 보내는 기능이 이미 들어 있어요. Anthropic과 OpenAI의 파이썬 SDK는 실패하면 기본으로 두 번 더 보내서 모두 세 번이에요. 그 위에 내 재시도 네 번을 겹치면 요청 하나가 열두 번으로 늘어나요. try_layers.py는 SDK처럼 안에서 세 번 보내는 코드를 만들어서 실제로 세어 본 거예요. OpenAI 문서도 앱에서 직접 다시 보낼 거면 SDK의 재시도를 먼저 끄라고 안내해요. AWS의 글에는 다섯 단계가 저마다 세 번씩 보내면 맨 뒤의 데이터베이스 부하가 243배가 된다는 예가 나와요. 게이트웨이를 쓰면 거기서도 다시 보내는지 확인해요.")

# =====================================================================================================================
E4 = "4. 한도에 맞춰 보내기"
o = d.page("sweep", E4, "동시에 보내는 수를 바꿔 가며 재기")
rows, colors = [], {}
for i, (n_, sp_, sec, sent, r429, bad_) in enumerate(SW):
    rows.append([f"{n_}건" + (", 1초에 18건씩" if "18" in sp_ else ""), f"{sec:.1f}초", f"{sent:.0f}번", f"{r429:.0f}번", f"{bad_:.0f}건"])
    colors[(i, 3)] = BAD if r429 > 5 else OK
    colors[(i, 4)] = BAD if bad_ else OK
colors[(len(SW) - 1, 0)] = CAP
o.append(table(96, 200, 1728, [("동시에 보낸 수", 620), ("걸린 시간", 270), ("보낸 요청", 280), ("429", 260), ("실패한 리뷰", 298)], rows, fs=36, rowh=96, colors=colors, attrs=STAGGER(1, 90), tid="sweeptab"))
o.append(spot(2, 80, 200 + 84 + 96 * 1, 1760, 96, pad=0, r=14))
o.append(spot_off(3))
o.append(sides(96, 800, 1728, [("많이 보낸다고 그만큼 빨라지지 않아요", f"200건을 한꺼번에 보내면 {SW[3][2]:.1f}초에 끝나지만 429를 {SW[3][4]:.0f}번 받고 {SW[3][5]:.0f}건이 실패해요.", BAD, 3)], 40, 34))
o.append(caption(930, "리뷰 200건을 세 번씩 보내고 가운데 값을 적었어요. 다시 보내는 규칙은 모두 같아요.", 3))
d.save("sweep", o, f"동시에 보내는 수를 바꿔 가며 리뷰 200건을 보냈어요. 세 건씩 보내면 429는 없지만 {SW[0][2]:.0f}초가 걸려요. 여섯 건으로 늘리면 429 없이 {SW[1][2]:.1f}초에 끝나요. 스무 건부터는 429를 받고, 200건을 한꺼번에 보내면 요청을 {SW[3][3]:.0f}번이나 보내고도 {SW[3][5]:.0f}건이 실패해요. 429를 받은 요청도 한도에 넣어 세는 회사가 있어서, 실제로는 차이가 더 벌어질 수 있어요. 마지막 줄은 다음 장에서 만들 두 가지 장치를 함께 쓴 결과예요. 1초에 20건이 한도라서 200건은 아무리 빨라도 9초쯤 걸려요.", part=("p4", "한도에 맞춰 보내기"))

o = d.page("sem", E4, "세마포어로 동시에 처리할 수 정하기")
c = Code(96, 200, 1728, 'slots = asyncio.Semaphore(AT_ONCE)\n…\nasync def work(client, review):\n    async with slots:\n        …\n                status, answer, tokens = await judge(client, review["text"])', "classify.py · 줄인 코드", "py", 28, FOLDER)
o += [c.html(), c.box(1, 0, "asyncio.Semaphore(AT_ONCE)", CAP), c.box(1, c.find("async with"), "async with slots", CAP)]
y = 200 + c.h + 44
EQ = [("한도", "1초에 20건", CAP), ("×", "", SUB), ("답 하나", "0.3초", AGAIN), ("=", "", SUB), ("동시에", "6건", OK)]
xs_ = [96, 500, 610, 900, 1010]
for (h, v, col), x in zip(EQ, xs_):
    o += ([T(x, y, h, 30, SUB, attrs=rise(2)), T(x, y + 44, v, 60, col, attrs=rise(2))] if v else [T(x, y + 44, h, 60, col, attrs=rise(2))])
o.append(sides(96, y + 160, 1728, [("이 계산으로 시작하고, 재면서 고쳐요", "한도를 답 하나에 걸리는 시간과 곱하면 처음 정할 값이 나와요. 다시 보내는 요청을 생각해서 조금 작게 잡아도 돼요.", INK, 3),
                                   ("다시 보내려고 기다리는 리뷰도 자리를 차지해요", "서버가 바빠서 기다리는 리뷰가 늘면, 새로 보내는 요청이 그만큼 줄어요.", CAP, 4)], 36, 34))
d.save("sem", o, "세마포어는 동시에 들어갈 수 있는 수를 정하는 도구예요. FastAPI 19강에서 데이터베이스 연결을 지킬 때 썼어요. 여기서는 모델에 동시에 보내는 요청을 막아요. 처음 정할 숫자는 곱셈으로 구해요. 1초에 20건까지 보낼 수 있고 답 하나에 0.3초가 걸리면, 어느 순간이든 처리 중인 요청은 여섯 건쯤이에요. 진짜 모델은 답에 몇 초씩 걸리니 같은 한도라도 이 수가 훨씬 커져요. 재시도로 기다리는 리뷰도 세마포어 안에 있어서, 실패가 늘면 새로 보내는 요청이 줄어요.")

o = d.page("pace", E4, "답이 빨라져도 한도를 넘지 않게 간격 벌리기")
c = Code(96, 200, 960, S("project/pace.py", "class Pace", 12), "pace.py", "py", 25, FOLDER)
o += [c.html(), c.box(1, c.find("self.gap = "), "1 / per_second", CAP), c.box(2, c.find("start = max"), "max(time.monotonic(), self.next)", AGAIN), c.box(3, c.find("self.next = start"), "start + self.gap", AGAIN)]
o.append(sides(1110, 214, 714, [("한 건마다 0.056초", "1초에 18건이면 요청을 시작하는 간격이 1 ÷ 18초예요.", CAP, 1), ("내 차례를 정하고 기다려요", "먼저 온 요청이 다음 시작 시각을 미뤄 두니, 동시에 불러도 간격이 유지돼요.", AGAIN, 3)], 40, 31))
y = 200 + c.h + 40
o.append(table(96, y, 1728, [("답 하나에 걸리는 시간", 560), ("세마포어 8만 쓸 때", 584), ("Pace(18)도 쓸 때", 584)], [["0.4초", "1초에 20건", "1초에 18건"], ["0.1초로 빨라지면", "1초에 80건", "1초에 18건"]], fs=30, rowh=76, colors={(1, 1): BAD, (1, 2): OK, (0, 2): OK}, attrs=rise(4)))
o.append(caption(y + 246, "세마포어는 처리 중인 수를, Pace는 새로 시작하는 속도를 제한해요. 18은 한도 20의 90%로 고른 값이에요.", 5))
d.save("pace", o, "세마포어만 쓰면 답이 빨라졌을 때 한도를 넘어요. 여덟 건씩 보낼 때 답 하나가 0.4초면 1초에 20건이지만, 0.1초로 빨라지면 80건이 돼요. 표의 숫자는 여덟을 시간으로 나눈 계산이에요. Pace는 요청을 시작하는 간격을 벌려요. 다음 요청이 시작해도 되는 시각을 적어 두고, 새 요청이 오면 그 시각까지 기다리게 한 다음 시각을 뒤로 미뤄요. 두 줄 사이에 await가 없어서 다른 요청이 끼어들지 못해요. 이 코드는 프로그램 하나 안에서만 속도를 맞춰요. 서버를 여러 개 켜면 Redis 같은 곳에서 함께 세거나 게이트웨이에 맡겨요.")

o = d.page("tokens", E4, "긴 글이 많으면 토큰 한도에 먼저 걸려요")
o.append(table(96, 200, 1728, [("요청 하나의 입력", 560), ("요청 20건이면", 420), ("먼저 걸리는 한도", 748)], [["100토큰", "2,000토큰", "요청 수 (1초에 20건)"], ["1,000토큰", "20,000토큰", "토큰 수 (1초에 3,000개, 3건이면 다 써요)"]], fs=34, rowh=92, colors={(0, 2): AGAIN, (1, 2): BAD, (1, 1): BAD}, attrs=STAGGER(1)))
o.append(T(96, 510, "남은 양을 알려 주는 응답 헤더", 34, INK, attrs=rise(2)))
o.append(table(96, 570, 1728, [("회사", 300), ("남은 요청", 700), ("남은 토큰", 728)], [["Anthropic", "anthropic-ratelimit-requests-remaining", "anthropic-ratelimit-tokens-remaining"], ["OpenAI", "x-ratelimit-remaining-requests", "x-ratelimit-remaining-tokens"]], fs=27, rowh=80, mono_cols=(1, 2), attrs=rise(2)))
o.append(sides(96, 850, 1728, [("실제로 보내기 전에 두 한도를 모두 계산해요", "리뷰 한 건의 토큰 수를 몇 개 재서 곱해 보면, 어느 한도에 맞춰 속도를 정할지 알 수 있어요.", CAP, 3)], 40, 32))
d.save("tokens", o, "요청 수만 맞추면 토큰 한도를 놓치기 쉬워요. 짧은 리뷰는 요청 수에 먼저 걸리지만, 매뉴얼처럼 긴 글을 함께 보내면 몇 건만으로 토큰 한도가 차요. 이때는 1초에 두세 건으로 속도를 낮춰야 해요. 한도는 회사와 모델, 계약에 따라 다르니 콘솔에서 확인해요. 실제 서비스는 응답 헤더로 남은 양을 알려 줘요. 표의 이름은 2026년 12월 31일에 두 회사의 문서에서 확인했어요. 이 값을 기록해 두면 429가 나기 전에 한도에 얼마나 가까운지 볼 수 있어요. 연습용 서버는 이 헤더를 보내지 않아요.")

# =====================================================================================================================
E5 = "5. 200을 확인하고 하나씩 저장하기"
o = d.page("two00", E5, "상태 코드는 200인데 쓸 수 없는 답")
A = L("answers")[1:]


def cutline(s_, n_):
    return s_ if len(s_) <= n_ else s_[:n_] + "…"


rows = [("cmd", "uv run try_answers.py")]
for i in (3, 6, 9):
    rows += [("hdr", A[i]), ("out", cutline(A[i + 1], 74)), ("out", A[i + 2])]
t = Term(96, 200, 1728, rows, 28, "터미널 · " + FOLDER, sid="two00")
o += [t.html(), t.box(1, 1, "finish_reason=length", BAD), t.box(2, 6, A[8].strip(), BAD), t.box(3, 8, '"보통"', BAD)]
y = 200 + t.h + 40
for k, (h, b_, col) in enumerate((("잘린 답", "max_tokens를 다 써서 중간에 끝났어요", BAD), ("거절한 답", "content 대신 refusal에 이유가 있어요", BAD), ("모양이 틀린 답", "정해 둔 세 가지에 없는 분류예요", BAD))):
    s, hh = side(96 + k * 588, y, 552, h, b_, col, 1 + k, 32)
    o.append(s)
o.append(caption(y + 190, "send는 상태 코드가 200이면 본문을 바로 반환해서, 세 답을 모두 성공으로 처리해요.", 4))
d.save("two00", o, "HTTP로는 성공했지만 내용은 실패한 답이 있어요. 첫 번째는 max_tokens로 정한 길이를 다 써서 중간에 끝난 답이에요. JSON이 닫히지 않아서 읽을 수도 없어요. 두 번째는 모델이 답하기를 거절한 경우예요. content가 비어 있고 refusal에 이유가 있어요. 세 번째는 끝까지 온 답이지만 좋음, 나쁨, 섞임에 없는 보통이라고 답했어요. Anthropic의 API도 거절과 잘림을 200으로 보내고, 이름만 stop_reason으로 달라요. 첫 번째 답은 길어서 화면에서 줄였고, 정상인 1번 답은 뺐어요.", part=("p5", "200을 확인하고 하나씩 저장하기"))

o = d.page("read", E5, "쓸 수 있는 답만 통과시키기")
c = Code(96, 200, 1728, S("project/verdict.py", "def read_answer", 11), "verdict.py", "py", 28, FOLDER)
o += [c.html(), run(1, 104, c.ly(3), 1712, 2 * 28 * 1.55), run(2, 104, c.ly(5), 1712, 2 * 28 * 1.55), run(3, 104, c.ly(7), 1712, 4 * 28 * 1.55), run_off(4)]
o.append(sides(96, 200 + c.h + 44, 1728, [("거절과 잘림을 먼저 확인해요", "잘린 JSON도 모양이 틀린 답이에요. 순서를 바꾸면 길이를 늘려 다시 받을 답까지 “모양이 틀림”으로 적혀요.", FIX, 2)], 40, 33))
o.append(caption(200 + c.h + 200, "마지막은 5강에서 배운 model_validate_json이에요. label이 세 가지가 아니면 ValidationError가 나요.", 3))
d.save("read", o, "read_answer는 응답에서 쓸 수 있는 답만 꺼내고, 나머지는 이유를 적어 BadAnswer를 내요. 먼저 거절했는지 확인해요. OpenAI의 형식에서는 refusal에 글이 있거나 finish_reason이 content_filter예요. 다음으로 답이 잘렸는지 확인해요. 마지막으로 5강에서 배운 Pydantic 모델로 모양을 검사해요. 잘린 답은 JSON이 깨져 있어서, 모양부터 검사하면 길이를 늘려 다시 받을 답인지 구별할 수 없어요. raise 뒤의 from None은 원래 오류를 숨겨서 기록을 짧게 하는 문법이에요.")

o = d.page("longer", E5, "잘린 답은 길이를 늘려 한 번만 더 받아요")
c = Code(96, 200, 1090, S("project/classify.py", "    tokens = 0", 12, 4), "classify.py · judge 함수 안", "py", 25, FOLDER)
o += [c.html(), c.box(1, 1, "(80, 320)", AGAIN), c.box(2, c.find("return \"완료\""), 'return "완료"', OK), c.box(3, c.find('!= "잘림"'), 'reason != "잘림"', FIX)]
TB = [("잘림", "320토큰으로 한 번 더", AGAIN, 1), ("거절", "사람이 확인", FIX, 3), ("모양이 틀림", "사람이 확인", FIX, 3)]
for k, (h, b_, col, od) in enumerate(TB):
    o += [T(1250, 214 + k * 130, h, 36, col, attrs=rise(od)), T(1250, 266 + k * 130, b_, 32, INK, attrs=rise(od), weight=400)]
o.append(sides(96, 200 + c.h + 44, 1728, [("같은 요청을 그대로 보내지 마세요", "temperature가 0이라 같은 답이 또 와요. 길이나 프롬프트처럼 무언가를 바꿔서 보내요.", BAD, 3), ("처음부터 320으로 적지 않은 이유", "리뷰 300건 가운데 6건만 길어요. 짧은 상한이면 모델이 길게 쓸 때도 요금이 늘어나는 것을 막아요.", INK, 4)], 36, 33))
d.save("longer", o, "200으로 온 실패는 종류마다 처리하는 방법이 달라요. 잘린 답은 max_tokens를 80에서 320으로 늘려 한 번만 더 받아요. 그래도 잘리면 사람이 확인하게 남겨요. 거절한 답은 같은 모델에 다시 보내도 결과가 비슷하니 바로 사람에게 넘겨요. 모양이 틀린 답도 이번에는 사람에게 넘겨요. 5강에서처럼 틀린 이유를 알려 주고 다시 묻는 방법을 써도 되지만, 그때도 횟수를 정해 두세요. 80과 320은 이 강의에서 고른 값이에요. 토큰은 두 번 부른 양을 더해서 저장해요.")

o = d.page("store", E5, "답 하나가 끝날 때마다 저장하기")
c = Code(96, 200, 1728, S("project/store.py", "    CREATE TABLE", 4, 4) + "\n\nINSERT OR REPLACE INTO verdicts VALUES (?, ?, ?, ?, ?, ?)\nSELECT review_id FROM verdicts WHERE job = ?", "store.py에서 실행하는 SQL", "sql", 27, FOLDER)
o += [c.html(), c.box(1, 2, "PRIMARY KEY (job, review_id)", OK), c.box(2, 5, "INSERT OR REPLACE", OK), c.box(3, 6, "WHERE job = ?", AGAIN)]
o.append(sides(96, 200 + c.h + 48, 1728, [("리뷰 번호가 기본 키예요", "같은 리뷰를 다시 저장하면 행이 늘지 않고 바뀌어요.", OK, 2), ("다시 시작할 때 끝난 번호를 먼저 읽어요", "이미 있는 번호를 빼고 남은 리뷰만 보내요.", AGAIN, 3), ("job에는 작업 이름과 버전을 적어요", "프롬프트를 고치고 이름을 v2로 바꾸면 300건을 새로 분류해요. 그대로 두면 예전 답이 남아요.", FIX, 4)], 34, 33))
d.save("store", o, "답이 하나 끝날 때마다 바로 저장해요. SQLite는 파일 하나를 데이터베이스로 쓰는 도구예요. 파이썬에 들어 있어서 따로 설치하거나 서버를 켜지 않아도 돼요. 기본 문법은 PostgreSQL과 비슷하고, 값이 들어갈 자리에는 %s 대신 물음표를 써요. INSERT OR REPLACE는 SQLite의 문법이라, PostgreSQL에서는 FastAPI 10강에서 배운 ON CONFLICT DO UPDATE로 적어요. 기본 키를 작업 이름과 리뷰 번호로 정했으니 같은 리뷰가 두 번 저장되지 않아요. 작업 이름에는 프롬프트의 버전과 모델 이름을 함께 적었어요. 프롬프트를 고친 뒤 이름을 바꾸지 않으면, 이미 끝난 것으로 보고 건너뛰어서 예전 답과 새 답이 섞여요.")

o = d.page("resume", E5, "중간에 멈춰도 남은 리뷰부터 이어서 해요")
ST, RS, AG = L("stop")[1:], L("resume")[1:], L("again")[1:]
t = Term(96, 200, 1728, [("cmd", "uv run classify.py"), ("out", ST[0]), ("warn", "^C"), ("warn", ST[-1]), ("cmd", "uv run classify.py"), ("ok", RS[0]), ("out", RS[1]), ("out", RS[2]), ("cmd", "uv run classify.py"), ("ok", AG[0])], 30, "터미널 · " + FOLDER, sid="resume")
o += [t.html(), t.box(1, 3, f"{STOPPED}건", OR), t.box(2, 5, f"보낼 {300 - STOPPED}건", OK), t.box(3, 9, "보낼 0건", OK)]
o.append(sides(96, 200 + t.h + 40, 1728, [("멈춘 순간에 보내던 요청만 다시 보내요", f"Ctrl+C를 눌렀을 때 저장한 {STOPPED}건은 그대로 있어요. 처리 중이던 리뷰는 많아야 여덟 건이에요.", OK, 3)], 40, 33))
d.save("resume", o, f"실행하고 7초 뒤에 Ctrl+C로 멈췄어요. 그때까지 끝난 {STOPPED}건은 파일에 남아 있어요. 다시 실행하면 끝난 번호를 읽고 나머지 {300 - STOPPED}건만 보내요. 셋째 실행에서는 보낼 것이 없으니 바로 끝나요. 컴퓨터가 꺼지거나 오류로 멈춰도 같은 방법으로 이어서 할 수 있어요. 받은 응답을 보면 500과 529, 시간 초과가 섞여 있지만 저장하지 못한 리뷰는 없어요. 숫자는 실행할 때마다 조금씩 달라요. 화면의 ^C는 Ctrl+C를 눌렀다는 표시예요.")

o = d.page("done", E5, "300건의 결과와 진짜 모델로 바꾸기")
t = Term(96, 200, 700, [("ok", l) if "완료" in l else ("warn", l) for l in AG[3:]], 30, "터미널 · 분류 결과", sid="done")
o += [t.html(), t.rows_band(1, 3, 4, FIX)]
OLR = L("ollama_rows")[1:]
env_ = "MODEL_URL=http://127.0.0.1:11434/v1 \\\nMODEL=qwen3:4b-instruct-2507-q4_K_M \\\nMODEL_SECONDS=120 AT_ONCE=1 \\\nuv run classify.py 5"
c = Code(840, 200, 984, env_, "Ollama로 5건 분류하기", "sh", 27, attrs=rise(2))
t2 = Term(96, 200 + max(t.h, c.h) + 34, 1728, [("ok", l) for l in OLR], 27, "results.db · qwen3 4B의 답 (번호, 상태, 분류, 근거, 토큰)", attrs=rise(3), sid="done")
o += [c.html(), t2.html(), c.box(2, 0, "MODEL_URL", AGAIN)]
o.append(caption(200 + max(t.h, c.h) + 34 + t2.h + 28, "주소와 모델 이름만 바꾸고 코드는 그대로 썼어요. 확인 필요로 남은 네 건은 사람이 읽어요.", 4))
d.save("done", o, "300건이 모두 저장됐어요. 296건은 분류가 끝났고 네 건은 사람이 확인할 것으로 남았어요. 긴 리뷰 여섯 건은 길이를 늘려 다시 받아서 완료로 들어갔어요. 이제 연습용 서버 대신 Ollama에 보내 봐요. Ollama도 OpenAI와 같은 주소와 모양을 받아서 MODEL_URL과 모델 이름만 바꾸면 돼요. 내 컴퓨터의 모델은 느리고 한 번에 하나씩 처리하니, 응답을 기다리는 시간은 120초로 늘리고 동시에 보내는 수는 하나로 줄였어요. 클라우드 모델로 바꿀 때는 MODEL_KEY에 키를 넣고, max_tokens처럼 이름이 다른 값이 있는지 그 회사의 문서에서 확인해요. OpenAI의 Chat Completions는 max_completion_tokens를 써요. 키는 코드에 적지 않고 환경 변수로만 넘겨요.")

# =====================================================================================================================
E6 = "6. 고객별 하루 한도와 실무 기준"
o = d.page("race", E6, "답을 받은 뒤에 더하면 한도를 넘어요")
Q = L("quota")[1:]
t = Term(96, 200, 1728, [("cmd", "uv run try_quota.py"), ("err", Q[0]), ("ok", Q[1])], 30, "터미널 · 한 고객이 문의 30건을 동시에, 하루 한도 3,000토큰", sid="race")
o += [t.html(), t.box(1, 1, f"{QUOTA[0][2]}개", BAD), t.box(3, 2, f"{QUOTA[1][2]}개", OK)]
y = 200 + t.h + 56
for k, (h, steps, col) in enumerate((("확인한 뒤 나중에 더하기", ["쓴 양 확인: 0", "모델 부르기", "쓴 만큼 더하기"], BAD), ("먼저 더하고 정산하기", ["예상한 만큼 더하기", "모델 부르기", "실제로 쓴 양으로 바꾸기"], OK))):
    yy = y + k * 180
    o.append(T(96, yy, h, 32, col, attrs=rise(2 + k)))
    for j, s_ in enumerate(steps):
        o.append(plate(96 + j * 588, yy + 54, 500, 78, "#FFFFFF", col, 12, rise(2 + k), cell(s_, 28, INK)))
        if j:
            o.append(arrow(96 + j * 588 - 76, yy + 93, 96 + j * 588 - 12, yy + 93, SUB, 2 + k))
o.append(caption(y + 370, "답이 오는 동안 30건이 모두 0을 확인하고 통과했어요. 먼저 더하면 다음 요청이 그 값을 봐요.", 3))
d.save("race", o, f"고객이 직접 쓰는 챗봇에는 고객마다 하루에 쓸 양을 정해 둬요. 한 고객이 프로그램으로 문의를 계속 보내면 요금이 끝없이 늘어나기 때문이에요. 첫째 줄은 쓴 양을 확인하고, 답을 받은 뒤에 토큰을 더하는 코드예요. 30건이 동시에 오면 모두 0을 보고 통과해서 {QUOTA[0][2]}토큰을 썼어요. 한도의 두 배에 가까워요. 둘째 줄은 부르기 전에 예상한 만큼을 먼저 더해요. {QUOTA[1][0]}건이 통과한 뒤에는 한도가 차서 나머지를 거절했어요. 실제로 쓴 양은 {QUOTA[1][2]}토큰이라, 정산한 뒤에 오는 문의에는 다시 답할 수 있어요.", part=("p6", "고객별 하루 한도와 실무 기준"))

o = d.page("reserve", E6, "확인과 더하기를 SQL 한 문장으로")
c = Code(96, 200, 1728, S("project/quota.py", "        INSERT INTO usage", 4, 8), "quota.py · reserve 함수 안", "sql", 32, FOLDER)
o += [c.html(), c.lsp(1, 0), c.lsp(2, 1), c.lsp(3, 2), c.lsp(4, 3), lspot_off(5)]
o.append(sides(96, 200 + c.h + 48, 1728, [("오늘 처음 온 고객이면 새 행을 저장해요", "값은 날짜, 고객, 예상 토큰, 한도 순서로 넘겨요.", INK, 1), ("이미 있으면 더하되, 한도 안일 때만", "WHERE가 거짓이면 아무것도 바꾸지 않아요.", CAP, 3), ("바뀐 행이 나오면 통과예요", "행이 없으면 한도를 넘은 거라 모델을 부르지 않아요.", OK, 4)], 34, 34))
o.append(caption(960, "확인과 더하기 사이에 다른 요청이 끼어들 틈이 없어요. 고객에게는 429와 안내를 보내요.", 5))
d.save("reserve", o, "한도를 확인하는 일과 더하는 일을 SQL 한 문장에 담아요. FastAPI 10강의 ON CONFLICT를 여기서도 써요. 오늘 처음 온 고객이면 예상한 토큰으로 새 행을 저장해요. 이미 행이 있으면 더하는데, 더한 값이 한도 안일 때만 바꿔요. RETURNING은 저장하거나 바꾼 행을 반환하니, 행이 나오면 통과이고 비어 있으면 한도를 넘은 거예요. 데이터베이스는 한 문장을 실행하는 동안 다른 요청이 같은 행을 바꾸지 못하게 막아요. 처음 저장할 때는 WHERE를 거치지 않아서, 예상 토큰이 한도보다 큰 요청은 함수 앞에서 먼저 거절해요.")

o = d.page("settle", E6, "받은 결과에 따라 쓴 토큰을 정산해요")
o.append(table(96, 200, 1728, [("모델을 부른 결과", 560), ("남기는 토큰", 460), ("이유", 708)], [["답을 받았어요", "usage의 total_tokens", "실제로 쓴 양이에요"], ["400, 429, 500 같은 오류를 받았어요", "0", "답을 만들기 전에 끝났다고 봐요"], ["시간 초과로 끊었어요", "예상한 양 그대로", "서버가 답을 만들었을 수도 있어요"]],
               fs=31, rowh=88, colors={(0, 1): OK, (1, 1): AGAIN, (2, 1): FIX}, attrs=STAGGER(1)))
c = Code(96, 560, 1080, S("project/chat.py", "    need = len(RULES)", 1, 4) + "\n…\n" + S("project/chat.py", "    except call.CallFailed", 6, 4), "chat.py", "py", 25, FOLDER, attrs=rise(2))
o += [c.html(), c.box(2, 0, "MAX_TOKENS", CAP), c.box(3, c.find("finally"), "finally:", OK)]
o.append(sides(1230, 574, 594, [("예상은 넉넉하게", "질문의 글자 수에 답의 최대 길이를 더해요. 66자 질문을 qwen3에 보내 보니 입력이 52토큰이었어요.", CAP, 2), ("어떻게 끝나도 정산해요", "finally에 적으면 오류가 나도 실행돼요.", OK, 3)], 36, 30))
d.save("settle", o, "부르고 나면 먼저 더해 둔 값을 실제로 쓴 값으로 바꿔요. 답을 받았으면 응답의 usage에 적힌 토큰을 써요. 서버가 오류로 답했으면 답을 만들기 전에 끝났다고 보고 0으로 바꿔요. 시간이 지나 우리가 끊은 요청은 서버에서 답을 다 만들었을 수도 있어서, 예상한 양을 그대로 남겨요. 예상은 질문의 글자 수에 max_tokens를 더해서 넉넉하게 잡아요. 한글은 모델마다 토큰 수가 달라서 쓰는 모델로 몇 문장을 재 보는 것이 좋아요. 다시 보낸 요청에서 앞의 시도가 쓴 토큰은 이 코드로 알 수 없어요. 회사에서는 요금 화면의 숫자와 하루에 한 번 비교해요.")

o = d.page("field", E6, "실무에서 쓰는 방식")
o.append(table(96, 196, 1728, [("연습 코드", 400), ("회사에서 더하는 것", 660), ("없으면 생기는 일", 668)],
               [["프로그램 하나에서 속도 맞추기", "여러 서버가 함께 세는 한도 (Redis, 게이트웨이)", "서버를 네 개로 늘리면 요청도 네 배로 나가요"], ["리뷰마다 네 번 다시 보내기", "실패가 이어지면 잠시 모두 멈추기", "장애 때 300건이 모두 네 번씩 실패해요"], ["실패를 마지막에 출력하기", "429 비율과 걸린 시간을 기록하고 알리기", "아침에야 밤 작업이 실패한 것을 알아요"], ["고객별 하루 토큰 한도", "회사 전체의 지출 한도와 알림", "새 계정을 계속 만드는 사람은 막지 못해요"], ["확인 필요로 남기기", "담당자가 처리하는 화면과 기한", "거절당한 리뷰가 계속 쌓여요"]],
               fs=28, rowh=112, attrs=STAGGER(1, 80), colors={(k, 1): CAP for k in range(5)}))
o.append(caption(890, "OWASP의 2026년 LLM 위험 목록에도 “제한 없는 사용”이 있고, 요청 수만 세지 말고 토큰과 금액에도 상한을 두라고 해요.", 2))
d.save("field", o, "오늘 만든 코드에 회사에서 더하는 것들이에요. 프로그램이 하나면 Pace로 충분하지만, 서버가 여러 개면 한도를 함께 세야 해요. 실패가 이어질 때 잠시 모두 멈추는 장치는 서킷 브레이커라고 불러요. 오늘 코드는 401처럼 모두 실패할 오류에서만 멈춰요. 고객별 한도만 있으면 계정을 여러 개 만든 사람을 막지 못하니, 회사 전체의 지출 한도도 콘솔에서 함께 정해요. OWASP는 웹 보안 위험을 정리하는 단체이고, 2026년 목록의 여섯 번째가 제한 없는 사용이에요. 요청의 횟수만 막아서는 부족하고 토큰과 금액에도 상한을 두라고 설명해요.")

o = d.page("choose", E6, "언제 답이 필요한지부터 보고 골라요")
CH = [("고객이 기다려요", "지금 만든 방식, 짧은 제한 시간", "1~2번만 다시 보내고, 안 되면 안내를 보여 줘요", AGAIN), ("오늘 안에 끝나면 돼요", "지금 만든 방식, 저장하고 이어서 하기", "몇백에서 몇천 건을 한도 안에서 천천히 보내요", OK), ("내일 받아도 돼요", "배치 API", "수만 건을 한 번에 맡겨요. 24시간 안에 못 끝낸 요청은 만료돼요", CAP), ("여러 서비스가 함께 써요", "게이트웨이", "키, 한도, 다시 보내기, 기록을 한곳에서 관리해요", FIX)]
for k, (h, v, b_, col) in enumerate(CH):
    y = 206 + k * 152
    dim = rise(1 + k)
    o += [T(96, y, h, 36, INK, attrs=dim), T(640, y, v, 36, col, attrs=dim), T(640, y + 56, b_, 30, INK, attrs=dim, weight=400), line(96, y + 124, 1728)]
o.append(caption(850, "배치 API는 결과의 순서가 달라질 수 있어요. 요청마다 붙인 custom_id로 짝을 맞춰요.", 4))
d.save("choose", o, "답이 언제 필요한지에 따라 방법을 골라요. 고객이 화면 앞에서 기다리면 다시 보내는 횟수를 줄이고, 안 되면 바로 안내를 보여 줘요. 오늘 안에 끝나면 되는 작업에는 지금 만든 프로그램이 맞아요. 내일 받아도 되는 큰 작업은 배치 API에 맡겨요. 파일이나 목록으로 요청을 한꺼번에 보내면 회사가 나눠 처리해 주고, 평소 한도와 따로 계산해요. 24시간 안에 끝나지 않은 요청은 만료되니 그것만 다시 보내야 해요. 배치 API의 요금은 LLM 운영 1강에서 비교했어요. 여러 팀이 모델을 쓰면 게이트웨이를 둬요. 모든 요청이 거쳐 가는 서버라서 한도와 기록을 한곳에서 관리하지만, 이 서버가 멈추면 모두 멈춰요.")

d.trouble([("429가 계속 나와요", "동시에 보내는 수나 속도가 한도보다 커요", "AT_ONCE와 PER_SECOND를 줄여요"), ("429인데 며칠째 풀리지 않아요", "남은 금액이나 지출 한도 때문이에요", "본문의 code를 보고 콘솔에서 고쳐요"), ("ReadTimeout", "답이 READ초 안에 오지 않았어요", "평소 시간을 재서 MODEL_SECONDS를 늘려요"), ("ConnectError", "모델 서버가 꺼져 있어요", "uv run model_server.py로 켜요"),
           ("확인 필요(잘림)", "320토큰으로도 부족해요", "출력을 짧게 하거나 max_tokens를 늘려요"), ("프롬프트를 고쳤는데 결과가 같아요", "끝난 리뷰라 건너뛰었어요", "JOB의 v1을 v2로 바꿔요"), ("database is locked", "다른 프로그램이 SQLite 파일에 쓰고 있어요", "프로그램을 하나만 실행해요")],
          "막힐 때 보는 표예요. 429가 계속 나오면 다시 보내는 횟수를 늘리기 전에 보내는 속도부터 줄여요. 금액 때문에 온 429는 아무리 기다려도 풀리지 않으니 오류 본문을 꼭 읽어요. SQLite는 한 번에 한 프로그램만 쓸 수 있어서, 창 두 개에서 classify.py를 함께 실행하면 잠겼다는 오류가 날 수 있어요.", cols=(("메시지·증상", 600), ("원인", 560), ("해결", 568)))
d.recap([("요청을 고쳐야 할 때", "400~404, 413", "다시 보내지 않아요", FIX), ("잠시 뒤에 풀릴 때", "408 409 429 5xx", "wait_time(n, after)", AGAIN), ("응답이 늦을 때", "Timeout", "연결, read, 전체", INK), ("한도에 맞출 때", "Semaphore, Pace", "한도 × 답 하나의 시간", CAP), ("200을 받았을 때", "finish_reason", "잘림, 거절, 모양 확인", OK)],
        "다음 과목에서는 답할 때 참고할 자료를 찾아 모델에 함께 보내요. 요청이 길어지니 토큰 한도를 먼저 계산해 보세요.",
        "오늘 배운 것을 언제 쓰는지 정리한 표예요. 실패를 만나면 먼저 요청을 고쳐야 하는지, 기다리면 풀리는지 나눠요. 기다리면 풀리는 오류만 간격을 늘려 다시 보내고, 애초에 한도를 넘지 않게 속도를 맞춰요. 200을 받아도 답이 잘렸는지 확인하고, 끝난 것부터 저장해요.", head="이어서")
d.cheatsheet("모델 호출이 실패할 때", ("코드", AGAIN, [("httpx2.Timeout(3, connect=2)", "연결 2초, 다음 조각 3초"), ("asyncio.timeout(30)", "다시 보내는 시간까지 모두"), ("random.uniform(0, 상한)", "기다릴 시간을 흩어 놓기"), ("asyncio.Semaphore(8)", "동시에 처리할 수"), ("Pace(18)", "1초에 시작할 수"), ("INSERT OR REPLACE", "끝난 답을 하나씩 저장")]),
             ("정하는 기준", OK, [("다시 보내기", "한 곳에서만, 네 번까지"), ("retry-after", "먼저 지키고 무작위 시간 더하기"), ("동시에 보낼 수", "한도 × 답 하나의 시간"), ("200을 받은 답", "거절, 잘림, 모양 순서로 확인"), ("고객별 한도", "먼저 더하고 나중에 정산"), ("내일 받아도 되면", "배치 API")]),
             "왼쪽은 오늘 쓴 코드이고, 오른쪽은 값을 정하는 기준이에요. 모델 회사를 바꿔도 이 순서는 같으니, 새 API를 쓸 때는 한도와 오류 코드가 적힌 문서를 먼저 찾아 숫자만 바꿔요.", kw=(420, 330))
d.finish(ORDER, [("Activity", BAD, "한꺼번에 보낸 300건", "rush", "map"), ("Search", FIX, "실패를 나누고 제한 시간 정하기", "errors", "timeout"), ("Clock", AGAIN, "간격을 늘려 다시 보내기", "loop", "layers"),
                 ("Settings", CAP, "한도에 맞춰 보내기", "sweep", "tokens"), ("Database", OK, "200을 확인하고 하나씩 저장하기", "two00", "done"), ("Users", INK, "고객별 하루 한도와 실무 기준", "race", "choose")],
         "여섯 파트로 진행해요. 먼저 300건을 한꺼번에 보내서 실패를 확인해요. 두 번째 파트에서 실패를 종류별로 나누고, 세 번째 파트에서 기다렸다 다시 보내요. 네 번째 파트에서는 처음부터 한도를 넘지 않게 속도를 맞춰요. 다섯 번째 파트에서 200으로 온 답을 확인해 저장하고, 마지막 파트에서 고객마다 쓸 양을 정하고 회사에서 더하는 것을 봐요.")
