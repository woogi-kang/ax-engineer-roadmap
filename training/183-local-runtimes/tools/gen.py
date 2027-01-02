"""Generates every slide of "실행 도구 고르기" (로컬 LLM 시작하기 4강) and slides/deck.json.

Story: the model answers "월요일에 가도 되나요?" without knowing the pickup desk's hours. Part 1 pastes the facts in front of
every question. Part 2 puts them in a Modelfile and builds a model, shop-guide. Part 3 asks it over HTTP at the
OpenAI-compatible address and reads the answer. Part 4 compares the tools that open the same kind of address. Part 5 is
what goes wrong (a model nobody rebuilt, a closed port, typos, an invented answer about a fact nobody gave). Part 6 is jobs.

Every terminal line is real: tools/gen_responses.py, Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M on a 4-CPU Linux
server, 2027-01-02. The other tools were not run: ports, addresses and commands come from their official docs, read on
2026-12-23.

Layout rules (Stageshow, github.com/benjitaylor/skills): one focal object a slide; words sit on the object as tags; one
caption line, the notes explain; one color a role: the shop's facts orange, the made name teal, the address purple,
errors red, right green. Highlights come from tools/HIGHLIGHT.md. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "실행 도구 고르기", subject="로컬 LLM 시작하기", n=4, created="2026-12-23T06:00:00Z")
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
INFO, NAME, URL, ERR, OK = OR, TEAL, PUR, RED, GR
M = "qwen3:4b-instruct-2507-q4_K_M"
RUNN = " 오늘 화면의 터미널 출력은 리눅스 서버의 Ollama 0.40.25에서 받았어요. 같은 질문을 해도 답은 실행할 때마다 조금 달라요."
DOCN = " Ollama가 아닌 도구는 직접 실행하지 않고 공식 문서를 읽고 정리했어요."
CURL = "curl -s http://localhost:11434/v1/chat/completions -H 'Content-Type: application/json' -d @ask.json"


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


def term(sid, rows, y=200, fs=30, title="터미널", lh=1.6, x=96, w=1728):
    return Term(x, y, w, rows, fs=fit_fs(rows, w, fs), title=title, sid=sid, lh=lh)


def ai(text):
    return [("ai", l) for l in text.split("\n")]


def rs(n, html_):
    return f'<div{rise(n)}>' + html_ + '</div>'


# ===== cover
art = [p(f"position:absolute;left:1130px;top:{y}px;width:600px;box-sizing:border-box;padding:22px 30px;border-radius:16px;background:#252C3A;border:3px solid {c};font-family:{MONO};font-size:28px;font-weight:700;color:{c};white-space:pre", e(t), rise(n))
       for n, y, t, c in ((1, 250, "Modelfile", "#F2B66D"), (2, 450, "shop-guide", "#5FD3D9"), (3, 650, "/v1/chat/completions", "#C4B2FF"))]
art += [arrow(1430, 338, 1430, 440, "#8A93A6", 2, 5, 18), arrow(1430, 538, 1430, 640, "#8A93A6", 3, 5, 18)]
d.cover(["실행 도구", "고르기"], ["운영 안내를 넣은 모델을 만들고", "API로 질문해요"], art,
        "앞의 세 강의에서는 모델을 골라서 받고, 메모리에 맞는 크기를 정했어요. 오늘은 수령 창구의 운영 안내와 설정을 파일 하나에 적어 우리 쇼핑몰용 모델을 만들어요. 만든 모델에는 터미널에서도 질문하고, 다른 프로그램처럼 API 주소로 요청을 보내서도 질문해요. LM Studio나 llama.cpp도 같은 형식의 API를 지원하는데, 어떤 상황에서 이런 도구를 쓰면 좋은지도 비교해요.")

# ===== part 1
o = d.page("dontknow", "1. 들어가기", "모델은 수령 창구가 언제 쉬는지 몰라요")
A1 = O("183-01").split("\n")
rows = [("cmd", f"ollama run {M} '월요일에 가도 되나요?'")] + ai("\n".join(A1[:2])) + [("dim", f"… ({len(A1) - 2}줄 줄였어요)")]
t = Term(96, 200, 1728, rows, fs=30, lh=1.8, sid="dontknow")
o += [t.html(), t.mark(1, 0, "'월요일에 가도 되나요?'", INFO), t.box(2, 1, "월요일에 가도 되요.", ERR)]
o.append(caption(200 + t.h + 50, "수령 창구는 월요일에 쉬어요. 이 답을 그대로 보내면 고객이 헛걸음해요.", 3, size=34))
d.save("dontknow", o, "문구 쇼핑몰 우리 문구에는 주문한 상품을 찾아가는 수령 창구가 있어요. 고객이 월요일에 가도 되는지 물었고, 상담원이 이 질문을 모델에 그대로 넣었어요. 모델은 가도 된다고 답했지만, 수령 창구는 월요일에 쉬어요. 우리 쇼핑몰의 운영 시간을 모르면서 질문에 어울리는 문장을 만든 거예요. 뒤에 이어진 세 줄은 화면에서 줄였어요." + RUNN, part=("p1", "들어가기"))

o = d.page("paste", "1. 들어가기", "안내를 붙이면 맞지만, 질문할 때마다 붙여야 해요")
IN = "수령 창구는 화요일부터 일요일까지 오전 10시부터 오후 8시까지 열고 월요일은 쉬어요. 주차는 창구 앞 두 대예요."
rows = [("cmd", f"ollama run {M} '{IN} 월요일에 가도 되나요? 한 문장으로 답해 주세요.'")] + ai(O("183-11"))
t = Term(96, 200, 1728, rows, fs=30, lh=1.7, sid="paste")
k0, k1 = t.find("수령 창구는"), t.find("주차는")
o += [t.html()]
if k0 == k1:
    o.append(t.mark(1, k0, IN, INFO))
else:
    o += [t.mark(1, k0, t.rows[k0][1][t.rows[k0][1].index("수령 창구는"):], INFO), t.mark(1, k1, t.rows[k1][1][:t.rows[k1][1].index("대예요.") + 4], INFO)]
o.append(t.mark(2, len(t.rows) - 1, O("183-11"), OK))
y = 200 + t.h + 54
for k, q in enumerate(("주차할 수 있나요?", "몇 시까지 해요?", "일요일에도 열어요?")):
    x = 96 + k * 588
    o.append(rs(3 + k, p(f"position:absolute;left:{x}px;top:{y}px;width:552px;height:150px;box-sizing:border-box;padding:18px 24px;border-radius:14px;background:#FFF6E8;border:3px dashed {INFO};font-size:26px;line-height:1.5;color:{SUB}", "운영 안내 전체를 다시 붙이고") + p(f"position:absolute;left:{x + 24}px;top:{y + 76}px;font-size:34px;font-weight:700;color:{INK};white-space:nowrap", q)))
o.append(caption(y + 190, "상담원마다 저장해 둔 안내가 달라지면, 같은 질문에 서로 다른 답을 보내게 돼요.", 6))
d.save("paste", o, "질문 앞에 운영 시간과 쉬는 날을 붙였더니 이번에는 맞게 답했어요. 모델이 읽는 글 안에 필요한 정보가 있었기 때문이에요. 그런데 질문할 때마다 같은 안내를 붙여야 해요. 상담원마다 안내를 메모장에 저장해 두면, 쉬는 날이 바뀌었을 때 모두가 각자 고쳐야 하고요. 한 명이 빠뜨리면 그 사람만 틀린 답을 보내게 돼요. 안내를 파일 하나에 적고 모델이 항상 먼저 읽게 하면, 고칠 곳이 하나로 줄어요.")

o = d.page("big", "1. 들어가기", "안내를 넣은 모델을 만들고 API 주소로 질문해요")
B = [("Modelfile", "모델, 설정, 안내를 적은 파일", INFO), ("shop-guide", "ollama create로 만든 모델", NAME), ("API 주소", "localhost:11434/v1", URL)]
for k, (h_, s_, c) in enumerate(B):
    x = 96 + k * 620
    o.append(nbox(x, 300, 488, 220, h_, c, s_, order=k + 1, fs=42, mono=k < 2))
    if k:
        o.append(arrow(x - 118, 410, x - 14, 410, GRAY, k + 1, 6, 20, wipe=True))
for k, (h_, s_) in enumerate((("터미널", "ollama run shop-guide"), ("curl", "오늘 해요"), ("파이썬 프로그램", "다음 과목에서 해요"))):
    x = 716 + k * 380
    o.append(nbox(x, 690, 348, 150, h_, INK, s_, order=4, fs=30, mono=False, attrs=DELAY(k * 90)))
    o.append(arrow(x + 174, 680, 960 if k == 0 else 1580, 534, GRAY, 4, 3, 14))
o.append(caption(900, "요청 형식이 같아서 실행 도구를 바꿔도 질문하는 코드는 거의 그대로예요.", 5))
d.save("big", o, "오늘 만들 구조예요. 운영 안내와 설정을 Modelfile이라는 파일에 적고, ollama create로 shop-guide라는 모델을 만들어요. 터미널에서는 ollama run 뒤에 이 이름을 적고, 다른 프로그램은 Ollama 서버의 API 주소로 질문을 보내요. 오늘은 curl로 요청을 보내 보고, 파이썬 프로그램은 다음 과목에서 만들어요. 여러 실행 도구가 같은 요청 형식을 지원해서, 도구를 바꿔도 질문하는 코드는 거의 그대로 써요.")

# ===== part 2
o = d.page("modelfile", "2. 쇼핑몰용 모델 만들기", "Modelfile에 바탕 모델, 설정, 안내를 적어요")
c = Code(96, 200, 1728, src("Modelfile"), title="Modelfile", lang="text", fs=fit_fs([("out", l) for l in src("Modelfile").split("\n")], 1728, 32), path="~/shop-guide", sid="modelfile", lh=1.75)
o.append(c.html())
o += [c.mark(1, 0, "FROM", NAME), c.tag(1, 0, "바탕 모델", NAME), c.mark(2, 1, "PARAMETER", URL), c.tag(2, 1, "3강의 num_ctx", URL), c.mark(3, 2, "PARAMETER", URL), c.tag(3, 2, "낮으면 비슷한 답이 나와요", URL),
      c.mark(4, 3, "SYSTEM", INFO), c.band(4, 4, 5, INFO), c.tag(4, 5, "질문보다 먼저 읽는 글", INFO)]
o.append(why("안내를 파일 하나에만 적어 두면, 바뀌었을 때 한 곳만 고쳐요", 5))
d.save("modelfile", o, "연습 폴더에 확장자 없이 Modelfile이라는 파일을 만들어요. FROM에는 바탕이 될 모델의 이름을 적어요. Dockerfile의 첫 줄과 비슷해요. PARAMETER에는 설정을 적어요. num_ctx는 3강에서 바꿔 본 설정이고, temperature는 답에 쓸 낱말을 얼마나 다양하게 고를지 정하는 값이에요. 운영 안내는 물을 때마다 크게 달라지면 곤란해서 0.2로 낮췄어요. 낱말을 고르는 원리는 다음 과목에서 배워요. SYSTEM에는 모델이 질문보다 먼저 읽을 글을 적어요. 글이 여러 줄이라서 큰따옴표 세 개로 감쌌어요.", part=("p2", "쇼핑몰용 모델 만들기"))

o = d.page("create", "2. 쇼핑몰용 모델 만들기", "ollama create로 모델 만들기")
rows = [("cmd", "ollama create shop-guide -f Modelfile")] + [("ok" if l == "success" else "out", l) for l in O("183-02").split("\n")]
t = term("create", rows, fs=38, lh=1.8)
o += [t.html(), t.mark(1, 0, "shop-guide", NAME), t.under(2, 0, "-f Modelfile", INFO), t.box(3, len(rows) - 1, "success", OK)]
y = 200 + t.h + 40
LS = [l for l in O("183-05").split("\n")]
t2 = term("create", [("cmd", "ollama ls")] + [("out", l) for l in LS], y=y, fs=30, lh=1.7)
o += [rs(4, t2.html()), t2.mark(5, t2.find("shop-guide"), "shop-guide:latest", NAME)]
o.append(caption(y + t2.h + 36, "두 모델이 2.5GB 파일 하나를 함께 써서 디스크 사용량은 거의 늘지 않아요.", 5))
d.save("create", o, "ollama create 뒤에 새 모델의 이름을 적고, -f 뒤에 방금 만든 파일을 적어요. success가 나오면 모델이 만들어졌어요. ollama ls를 보면 shop-guide가 있어요. 태그를 적지 않아서 뒤에 latest가 붙었는데, 질문할 때는 shop-guide까지만 적어도 돼요. 크기는 둘 다 2.5GB로 나오지만 모델 파일 하나를 함께 써요. 모델을 다시 학습시킨 것이 아니라 안내와 설정만 새로 저장했기 때문이에요.")

o = d.page("ask", "2. 쇼핑몰용 모델 만들기", "질문만 적어도 운영 안내에 맞게 답해요")
rows = [("cmd", "ollama run shop-guide '월요일에 가도 되나요?'")] + ai(O("183-03")) + [("out", ""), ("cmd", "ollama run shop-guide '주차할 수 있나요?'")] + ai(O("183-12"))
t = term("ask", rows, fs=40, lh=1.9)
o += [t.html(), t.mark(1, 1, "월요일은 쉬어요.", OK), t.mark(2, 4, O("183-12"), OK)]
o.append(caption(200 + t.h + 60, "질문에 안내를 붙이지 않았어요. 모델이 SYSTEM의 글을 먼저 읽고 답해요.", 3, size=34))
d.save("ask", o, "처음에 했던 질문을 shop-guide에 다시 했어요. 명령에는 질문만 있는데도 월요일은 쉰다고 답했고, 주차는 창구 앞에 두 대까지 된다고 답했어요. 둘 다 SYSTEM에 적은 안내에 있는 내용이에요. 안내에 없는 내용을 물었을 때 어떻게 답하는지는 5파트에서 확인해요.")

SHOW = O("183-04").split("\n")
o = d.page("show", "2. 쇼핑몰용 모델 만들기", "ollama show로 저장된 설정과 안내 보기")
i0, i1 = [k for k, l in enumerate(SHOW) if l.strip() == "Parameters"][0], [k for k, l in enumerate(SHOW) if l.strip() == "License"][0]
rows = [("cmd", "ollama show shop-guide"), ("dim", "… (모델 정보와 기능은 줄였어요)")] + [("out", l) for l in SHOW[i0:i1 - 1]]
t = term("show", rows, fs=28, lh=1.55)
o += [t.html(), t.mark(1, t.find("temperature"), "0.2", URL), t.mark(1, t.find("num_ctx"), "4096", URL), t.rows_band(2, t.find("System") + 1, len(t.rows) - 1, INFO)]
o.append(caption(200 + t.h + 34, "동료에게 받은 모델에 어떤 안내가 들어 있는지도 이 명령으로 확인해요.", 3))
d.save("show", o, "2강에서 모델 정보를 볼 때 쓴 ollama show를 우리가 만든 모델에도 써요. Parameters를 보면 우리가 적은 temperature 0.2와 num_ctx 4096이 있어요. 나머지 설정은 바탕 모델에 원래 들어 있었어요. System에는 운영 안내가 나오는데, 두 줄이 넘으면 뒤를 점 세 개로 줄여서 보여 줘요. 다른 사람이 만든 모델을 쓸 때도 이 명령부터 실행해 봐요. 답이 이상할 때 모델에 들어 있는 안내가 원인인지 확인할 수 있어요.")

# ===== part 3
o = d.page("askjson", "3. API로 질문하기", "보낼 질문을 JSON 파일에 적어요")
c = Code(96, 210, 1728, src("ask.json"), title="ask.json", lang="json", fs=36, path="~/shop-guide", sid="askjson", lh=1.8)
o.append(c.html())
o += [c.mark(1, 1, '"shop-guide"', NAME), c.tag(1, 1, "만든 모델", NAME), c.mark(2, 2, '"role": "user"', URL), c.mark(3, 2, "월요일에 가도 되나요?", INFO)]
y = 210 + c.h + 50
o.append(rs(2, p(f"position:absolute;left:96px;top:{y}px;width:1728px;font-size:32px;font-weight:700;color:{URL}", "role에는 누가 한 말인지 적어요. user는 질문한 사람이에요.")))
o.append(rs(3, p(f"position:absolute;left:96px;top:{y + 62}px;width:1728px;font-size:32px;font-weight:700;color:{INFO}", "content에는 질문을 적어요. messages는 배열이라 앞의 대화도 함께 보낼 수 있어요.")))
o.append(why("JSON을 명령에 직접 적으면 따옴표 때문에 오류가 나기 쉬워서 파일에 적어요", 4))
d.save("askjson", o, "이번에는 API로 질문을 보내요. 보낼 내용을 먼저 파일에 적어요. model에는 방금 만든 모델의 이름을 적어요. messages는 대화를 순서대로 적는 배열인데, 지금은 메시지가 하나예요. role에는 누가 한 말인지 적고, content에는 말한 내용을 적어요. 여기서 user는 질문한 사람이에요. 앞의 대화를 함께 보내는 방법은 LLM API와 프롬프팅 3강에서 배워요. 이 내용을 명령에 직접 적으면, 셸마다 따옴표를 다르게 처리해서 오류가 나기 쉬워요. 그래서 파일로 만들었어요.", part=("p3", "API로 질문하기"))

R = O("183-06").split("\n")
ANS = O("183-03")
assert any(ANS in l for l in R)
o = d.page("curl", "3. API로 질문하기", "curl로 보내고 JSON으로 답 받기")
rows = [("cmd", CURL + " \\"), ("cmd2", "    | uv run python -m json.tool --no-ensure-ascii")]
body = [("json", l) for l in R[:17]] + [("dim", f"… (토큰 수를 적은 usage {len(R) - 18}줄을 줄였어요)"), ("json", "}")]
t = Term(96, 196, 1728, rows + body, fs=24, lh=1.45, sid="curl")
o += [t.html(), t.mark(1, t.find("http://localhost"), "http://localhost:11434/v1/chat/completions", URL), t.under(2, t.find("@ask.json"), "@ask.json", INFO), t.mark(3, t.find('"content"'), ANS, OK)]
d.save("curl", o, "FastAPI 과목에서 쓴 curl로 요청을 보내요. 주소는 Ollama 서버의 /v1/chat/completions예요. H 옵션으로 JSON을 보낸다고 알리고, d 옵션 뒤에 골뱅이와 파일 이름을 적으면 파일의 내용을 보내요. 첫 줄 끝의 역슬래시는 명령이 다음 줄로 이어진다는 표시라서, 한 줄로 입력해도 돼요. 받은 JSON은 한 줄이라 읽기 어려워서, 뒤에 json.tool을 이어 여러 줄로 나눴어요. content에 터미널에서 질문했을 때와 같은 답이 들어 있어요. usage 부분은 화면에서 줄였고, 전체는 해설 교안에 있어요.")

U = {k: v for k, v in ((l.split('"')[1], l.split(": ")[1].strip(",")) for l in R if "_tokens\"" in l and "{" not in l)}
o = d.page("read", "3. API로 질문하기", "받은 JSON에서 확인할 세 곳")
c = Code(96, 200, 1000, "\n".join(l[4:] for l in R[6:16]), title="받은 JSON의 가운데 부분", lang="json", fs=30, sid="read", lh=1.6)
o.append(c.html())
o += [c.mark(1, c.find('"content"'), ANS, OK), c.mark(2, c.find('"finish_reason"'), '"finish_reason": "stop"', URL)]
for n, y, h_, s_, col in ((1, 230, "choices[0].message.content", "고객에게 보여 줄 답이에요", OK), (2, 420, 'finish_reason이 "stop"', "답을 끝까지 만들었어요. \"length\"이면 길이 제한에 걸려 잘렸어요", URL), (3, 640, "usage", f"읽은 토큰 {U['prompt_tokens']}개, 만든 토큰 {U['completion_tokens']}개예요", GRAY)):
    o.append(rs(n, p(f"position:absolute;left:1150px;top:{y}px;width:674px;font-family:{MONO};font-size:29px;font-weight:700;color:{col};white-space:nowrap", h_) + p(f"position:absolute;left:1150px;top:{y + 54}px;width:674px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", s_)))
o.append(caption(200 + c.h + 60, "OpenAI 형식을 지원하는 도구라면 답을 꺼내는 코드도 그대로 써요.", 4))
d.save("read", o, f"받은 JSON에서는 세 곳을 확인해요. 답은 choices 배열의 첫 번째 항목에서 message 안의 content에 있어요. finish_reason이 stop이면 답을 끝까지 만들었고, length이면 길이 제한에 걸려 중간에 잘렸어요. usage에는 읽은 토큰과 만든 토큰의 수가 나와요. 우리 질문은 짧지만 SYSTEM의 안내도 함께 읽어서 {U['prompt_tokens']}개예요. 이 모양은 OpenAI가 만든 Chat Completions API에서 정한 형식이에요. 여러 실행 도구가 이 형식을 지원해서, 도구를 바꿔도 같은 곳에서 답을 꺼내요.")

o = d.page("base", "3. API로 질문하기", "도구를 바꾸면 주소와 모델 이름만 고쳐요")
c = Code(96, 200, 1728, src("ask.py"), title="ask.py · 읽기만 해요", fs=30, sid="base", lh=1.6)
o.append(c.html())
o += [c.mark(1, c.find("BASE_URL ="), "http://localhost:11434/v1", URL), c.mark(2, c.find("MODEL ="), "shop-guide", NAME)]
y = 200 + c.h + 34
o.append(rs(3, p(f"position:absolute;left:96px;top:{y}px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", f'LM Studio라면 <span style="font-family:{MONO};color:{URL}">http://localhost:1234/v1</span>과 거기서 받은 모델 이름')))
o.append(caption(y + 62, "파이썬으로 요청하는 코드는 LLM API와 프롬프팅 2강에서 직접 만들어요.", 4, color=GRAY, size=28))
d.save("base", o, "파이썬에서 같은 API로 질문하는 코드예요. 오늘은 실행하지 않고 읽기만 해요. 도구를 바꿀 때 고치는 곳은 BASE_URL과 MODEL 두 줄이에요. BASE_URL은 Ollama의 주소이고, MODEL은 우리가 만든 모델이에요. LM Studio로 바꾸면 주소의 포트를 1234로 고치고, 모델 이름을 LM Studio에 있는 이름으로 바꿔요. 그 아래 코드는 고치지 않아요. Ollama는 api_key를 확인하지 않지만, 비워 두면 openai 패키지에서 오류가 나서 아무 글자나 적었어요. 이 코드를 openai 패키지 3.76.1로 실행해 보니 같은 답이 나왔어요. 회사에서는 주소와 모델 이름을 코드에 적지 않고 환경 변수에서 읽어요. 그러면 서버를 옮길 때 코드를 고치지 않아도 돼요.")

# ===== part 4
o = d.page("tools", "4. 도구 비교", "상황에 따라 알맞은 실행 도구가 달라요")
TT = [["Ollama", "명령과 코드로 바로 쓸 때", "이 과정에서 계속 쓰는 도구"], ["LM Studio", "화면에서 모델을 고르고 대화할 때", "GGUF와 MLX 형식을 실행해요"], ["llama.cpp", "실행 설정을 세밀하게 바꿀 때", "GGUF 형식을 만든 프로젝트"],
      ["MLX LM", "Apple Silicon Mac에서 파이썬으로 쓸 때", "Mac이 아니면 건너뛰어요"], ["Docker Model Runner", "이미 Docker로 개발하고 있을 때", "API에 인증이 없어요"], ["vLLM", "여러 사람이 쓰는 GPU 서버를 만들 때", "노트북에는 맞지 않아요"]]
o.append(table(96, 196, 1728, [("도구", 440), ("알맞은 상황", 740), ("참고할 점", 548)], TT, fs=31, rowh=100, attrs=STAGGER(1, 90), colors={(k, 0): NAME if k == 0 else INK for k in range(6)}))
o.append(caption(926, "지금 모두 배우지 않아도 돼요. 이 과정의 실습은 Ollama 하나로 해요.", 2, color=NAME))
d.save("tools", o, "로컬 모델을 실행하는 도구 여섯 가지를 상황별로 정리했어요. 명령이나 코드로 모델을 쓸 때는 Ollama가 편해요. 터미널이 낯선 동료라면 화면에서 모델을 받고 바로 대화하는 LM Studio를 권해요. llama.cpp는 2강에서 본 GGUF 형식을 만든 프로젝트이고, 실행 설정을 세밀하게 바꿀 때 써요. Apple Silicon Mac에서 파이썬으로 모델을 쓴다면 MLX LM도 있어요. Docker Model Runner는 이미 Docker Desktop을 쓰는 팀에 맞아요. vLLM은 GPU 서버에서 여러 사람의 요청을 처리하는 도구예요. axroadmap.com의 로컬 LLM 서빙 자료에서 따로 다뤄요." + DOCN, part=("p4", "도구 비교"))

o = d.page("ports", "4. 도구 비교", "도구마다 다른 기본 주소")
PT = [["Ollama", "1강에서 켰어요", "http://localhost:11434/v1"], ["LM Studio", "lms server start", "http://localhost:1234/v1"], ["llama.cpp", "llama-server -hf 저장소", "http://localhost:8080/v1"], ["MLX LM", "mlx_lm.server --model 이름", "http://localhost:8080/v1"], ["Docker Model Runner", "설정에서 켜기", "http://localhost:12434/engines/v1"]]
o.append(table(96, 200, 1728, [("도구", 440), ("서버 켜기", 588), ("기본 주소", 700)], PT, fs=28, rowh=102, mono_cols=(1, 2), attrs=STAGGER(1, 90), colors={(k, 2): URL for k in range(5)} | {(0, 0): NAME}))
o.append(caption(850, "질문을 보낼 때는 이 주소 뒤에 /chat/completions를 붙여요.", 2))
o.append(caption(912, "llama.cpp와 MLX LM은 기본 포트가 같아요. 함께 켜려면 하나를 바꿔요.", 3, color=GRAY, size=28))
d.save("ports", o, "도구마다 서버를 켜는 방법과 포트가 달라요. 하지만 요청 형식은 같아서, 표의 주소 뒤에 /chat/completions를 붙이면 오늘 쓴 ask.json과 같은 모양으로 질문을 보낼 수 있어요. llama.cpp의 hf 옵션에는 2강에서 본 Hugging Face 저장소 이름을 적어요. Docker Model Runner는 Docker Desktop 설정에서 켜고, 내 컴퓨터의 프로그램에서 접속하려면 TCP 접속도 허용해야 해요. 표의 주소는 기본값이라서 설정에서 바꿀 수 있어요.")

o = d.page("differ", "4. 도구 비교", "도구를 바꾼 뒤에 다시 확인할 것")
DF = [["질문과 답의 위치", "messages, choices", "거의 그대로예요", OK], ["모델 이름", "shop-guide", "도구마다 달라요", ERR], ["운영 안내(SYSTEM)", "Modelfile에 적어요", "요청의 첫 메시지에 넣어요", ERR], ["정해진 형식으로 답받기", "다음 과목 5강에서 배워요", "지원하는지 시험해요", INFO], ["도구 호출", "도구 호출과 MCP 과목에서", "지원하는지 시험해요", INFO]]
o.append(table(96, 200, 1728, [("확인할 것", 500), ("Ollama에서는", 520), ("도구를 바꾸면", 708)], [r[:3] for r in DF], fs=32, rowh=112, attrs=STAGGER(1, 90), colors={(k, 2): r[3] for k, r in enumerate(DF)}))
o.append(caption(910, "자주 받는 질문을 적어 두고, 도구를 바꾸기 전과 후에 똑같이 물어봐요.", 2))
d.save("differ", o, "API 형식이 같아도 모든 기능이 똑같지는 않아요. 질문을 넣고 답을 꺼내는 위치는 거의 같지만, 모델 이름은 도구마다 달라요. Modelfile은 Ollama에서만 쓰는 파일이라서, 다른 도구를 쓸 때는 운영 안내를 messages의 첫 메시지에 넣고 role을 system으로 적어요. 정해진 형식으로 답을 받는 기능과 모델이 함수를 골라 쓰는 도구 호출은 뒤 과목에서 배워요. 이 두 기능은 도구마다 지원하는 범위가 달라서 바꿀 때마다 시험해야 해요. 자주 받는 질문을 적어 두었다가, 도구를 바꾸기 전과 후에 똑같이 물어보고 달라진 답을 찾아요.")

# ===== part 5
o = d.page("stale", "5. 오류와 틀린 답", "Modelfile만 고쳐서는 답이 바뀌지 않아요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:32px;font-weight:700;color:{INFO}", "쉬는 날을 화요일로 고치고 파일을 저장했어요"))
t = term("stale", [("cmd", "ollama run shop-guide '화요일에 가도 되나요?'")] + ai(O("183-14")), y=262, fs=34, lh=1.8, title="모델을 다시 만들기 전")
y = 262 + t.h + 40
t2 = term("stale", [("cmd", "ollama create shop-guide -f Modelfile"), ("cmd", "ollama run shop-guide '화요일에 가도 되나요?'")] + ai(O("183-15")), y=y, fs=34, lh=1.8, title="모델을 다시 만든 뒤")
o += [t.html(), t.box(1, 1, "네, 화요일에 가도 되요.", ERR), rs(2, t2.html()), t2.mark(3, 0, "ollama create", NAME), t2.mark(4, 2, O("183-15"), OK)]
o.append(caption(y + t2.h + 36, "모델에는 만들 때의 안내가 저장돼 있어요. 파일을 고치면 create를 다시 실행해요.", 4))
d.save("stale", o, "쉬는 날이 화요일로 바뀌어서 Modelfile을 고치고 저장했어요. 그런데 shop-guide는 여전히 화요일에 가도 된다고 답했어요. 모델에는 create를 실행했을 때의 안내가 저장돼 있어서, 파일을 고친 다음 create를 다시 실행해야 새 안내로 바뀌어요. 아래에서 모델을 다시 만들고 물으니 화요일에 쉰다고 답했어요. 지금 모델에 어떤 안내가 들어 있는지는 ollama show의 System에서도 확인해요. 중간에 나온 create의 출력은 화면에서 줄였어요.", part=("p5", "오류와 틀린 답"))

o = d.page("e_port", "5. 오류와 틀린 답", "Failed to connect가 나오면 서버가 켜져 있는지 봐요")
t = term("e_port", [("cmd", "curl -sS http://localhost:1234/v1/models"), ("err", O("183-08"))], fs=32, lh=1.9)
o += [t.html(), t.box(1, 0, "1234", ERR), t.mark(2, 1, "Failed to connect to localhost port 1234", ERR)]
y = 200 + t.h + 40
t2 = term("e_port", [("cmd", "curl -s http://localhost:11434/v1/models"), ("dim", "… (JSON에서 모델 이름만 옮겼어요)")] + [("out", l) for l in O("183-07").split("\n")], y=y, fs=32, lh=1.8)
o += [rs(3, t2.html()), t2.mark(4, 0, "11434", URL), t2.mark(4, 2, "shop-guide:latest", NAME)]
o.append(caption(y + t2.h + 36, "/v1/models로 요청해서 서버가 켜져 있는지, 어떤 모델이 있는지 확인해요.", 4))
d.save("e_port", o, "LM Studio를 켜지 않고 1234번 포트로 요청을 보냈더니 연결하지 못했다는 오류가 나왔어요. 그 포트에서 실행 중인 서버가 없다는 뜻이에요. 도구의 서버를 켰는지, 포트 번호를 맞게 적었는지 확인해요. 질문을 보내기 전에 /v1/models로 먼저 요청해 보면, 서버가 켜져 있을 때 모델 목록이 와요. 화면에는 받은 JSON에서 모델 이름만 옮겼어요. 여기에 나온 이름을 요청의 model에 그대로 적으면 돼요.")

o = d.page("e_name", "5. 오류와 틀린 답", "오타를 찾을 때는 오류에 나온 이름과 줄 번호를 봐요")
E1 = O("183-10")
t = term("e_name", [("cmd2", '"model": "shop-giude"'), ("err", E1)], fs=30, lh=1.9, title="ask.json에 모델 이름을 틀리게 적었을 때")
o += [t.html(), t.box(1, 0, "giude", ERR), t.mark(2, 1, "model 'shop-giude' not found", ERR)]
y = 200 + t.h + 40
rows = [("cmd2", "FORM qwen3:4b"), ("err", O("183-09"))]
t2 = Term(96, y, 1728, rows, fs=30, lh=1.8, title="Modelfile의 FROM을 틀리게 적고 create를 실행했을 때", sid="e_name")
o += [rs(3, t2.html()), t2.box(4, 0, "FORM", ERR), t2.mark(5, t2.find("(line 1)"), "(line 1)", ERR)]
o.append(caption(y + t2.h + 40, "모델 이름은 /v1/models에서 복사하고, Modelfile은 나온 번호의 줄을 고쳐요.", 6))
d.save("e_name", o, "오타가 있을 때 나오는 오류 두 가지예요. 위는 ask.json에 모델 이름을 틀리게 적었을 때예요. 이번에는 서버가 켜져 있어서 응답이 왔는데, 그런 이름의 모델이 없다고 나와요. 아래는 Modelfile의 FROM을 FORM으로 적었을 때예요. line 1은 첫 번째 줄이라는 뜻이고, 그 뒤에는 쓸 수 있는 명령어가 모두 나와요. 줄 번호를 먼저 보고, 그 줄의 첫 단어를 명령어 목록과 비교해요.")

o = d.page("limits", "5. 오류와 틀린 답", "안내에 없는 송장 번호를 물으니 답을 지어냈어요")
L13 = O("183-13")
FAKE = "송장 번호는 창구에서 확인해드릴 수 있어요."
assert FAKE in L13
rows = [("you", "월요일에 가도 되나요?")] + ai(O("183-03")) + [("out", ""), ("you", "제 송장 번호가 뭐예요?")] + ai(L13)
t = Term(96, 200, 1728, rows, fs=34, lh=1.7, title="shop-guide의 답", sid="limits")
o += [t.html(), t.mark(1, 1, "월요일은 쉬어요.", OK), t.box(2, t.find(FAKE), FAKE, ERR)]
y = 200 + t.h + 44
o.append(caption(y, "쉬는 날은 안내에 있어서 맞게 답했어요.", 1, color=OK))
o.append(caption(y + 62, "송장 번호는 안내에 없어요. 실제로는 출고할 때 보내는 문자에 있어요.", 2, color=ERR))
o.append(caption(y + 140, "고객에게 보여 주기 전에 안내에 있는 내용과 없는 내용을 모두 질문해 봐요.", 3))
d.save("limits", o, "Modelfile에 안내를 적어도 틀린 답이 나올 수 있어요. 쉬는 날은 안내에 있어서 맞게 답했어요. 이어서 안내에 없는 송장 번호를 물었더니, 모른다고 하지 않고 창구에서 확인해 줄 수 있다고 답했어요. 우리 문구의 송장 번호는 상품을 출고할 때 보내는 문자에 적혀 있으니, 이 답을 믿은 고객은 창구까지 헛걸음할 수 있어요. 아래 정보로만 두 문장 안에서 답하라고 SYSTEM에 적었는데도, 안내에 없는 내용을 넣고 네 문장으로 답했어요. 모델은 글로 적은 규칙을 따르지 않을 때가 있어요. 그래서 고객에게 보여 주기 전에 안내에 있는 내용과 없는 내용을 모두 질문하고 답을 읽어 봐요. 정답을 정해 두고 맞힌 개수를 세는 방법은 LLM API와 프롬프팅 6강에서 배워요.")

# ===== part 6
o = d.page("j_change", "6. 업무에 적용하기", "쉬는 날이 바뀌었을 때 할 일")
ST = [("Modelfile의 SYSTEM을 고쳐요", "운영하는 요일과 쉬는 요일을 모두 바꿔요"), ("ollama create shop-guide -f Modelfile", "같은 이름으로 다시 만들면 새 안내로 바뀌어요"), ("바뀐 내용과 안 바뀐 내용을 모두 물어봐요", "화요일과 월요일에 가도 되는지, 주차가 되는지 질문해요"), ("Modelfile을 Git에 커밋해요", "누가 언제 바꿨는지 기록이 남고, 예전 안내로 되돌릴 수 있어요")]
for k, (a_, b_) in enumerate(ST):
    y = 210 + k * 176
    o.append(rs(k + 1, badge(96, y + 20, k + 1, NAME, None, 84) + p(f"position:absolute;left:230px;top:{y + 6}px;font-size:42px;font-weight:700;color:{INK};white-space:nowrap", a_) + p(f"position:absolute;left:230px;top:{y + 74}px;font-size:30px;color:{SUB};white-space:nowrap", b_)))
d.save("j_change", o, "다음 달부터 수령 창구가 월요일 대신 화요일에 쉰다고 해 볼게요. 고칠 파일은 Modelfile 하나예요. 운영하는 요일과 쉬는 요일이 따로 적혀 있으니 둘 다 바꿔요. 같은 이름으로 create를 다시 실행하면 새 안내로 바뀌고, shop-guide로 질문하던 프로그램은 고치지 않아도 돼요. 이제 화요일에 가도 되는지 묻고, 고치지 않은 주차 안내도 그대로인지 함께 확인해요. 마지막으로 Modelfile을 Git에 커밋해요. 회사에서는 안내를 바꿀 때마다 다른 사람이 검토하고, 문제가 생기면 예전 커밋으로 되돌려요.", part=("p6", "업무에 적용하기"))

o = d.page("j_pick", "6. 업무에 적용하기", "세 사람에게 권할 실행 도구")
JB = [["터미널이 낯선 상담원", "화면에서 답장 초안을 받고 싶어요", "LM Studio", "화면에서 고르고 대화해요"], ["Docker로 개발하는 동료", "다른 서비스와 함께 켜고 싶어요", "Docker Model Runner", "쓰던 Docker에서 켜요"], ["이 과정을 듣는 나", "파이썬 코드에서 쓸 거예요", "Ollama", "다음 과목에서도 이어서 써요"]]
o.append(table(96, 210, 1728, [("누가", 400), ("원하는 것", 520), ("권할 도구", 400), ("이유", 408)], JB, fs=30, rowh=156, attrs=STAGGER(1, 120), colors={(0, 2): INK, (1, 2): INK, (2, 2): NAME}))
o.append(caption(880, "누가 쓰는지, 이미 어떤 도구를 쓰고 있는지 먼저 확인하고 골라요.", 2))
d.save("j_pick", o, "세 사람에게 실행 도구를 권해 볼게요. 상담원은 터미널이 낯서니 명령을 배우지 않아도 되는 LM Studio가 맞아요. 화면에서 모델을 고르고 바로 대화해요. 이미 Docker로 여러 서비스를 켜고 개발하는 동료에게는 Docker Model Runner를 권해요. 우리는 다음 과목에서 파이썬 코드로 모델에 요청할 거라서 Ollama를 계속 써요. 여기 나온 상담원과 동료는 지어낸 예예요.")

o = d.page("j_open", "6. 업무에 적용하기", "동료와 함께 쓸 때는 Modelfile을 전달해요")
for x, col, h_, s_, cap in ((96, OK, "Modelfile 전달하기", "동료 컴퓨터에서 ollama create", "각자 자기 컴퓨터에서 질문해요"), (984, ERR, "내 서버 공개하기", "주소를 알면 누구나 접속", "인증이 없고, 모든 요청을 내 컴퓨터가 처리해요")):
    n = 1 if x == 96 else 2
    o.append(nbox(x, 230, 840, 260, h_, col, s_, order=n, fs=44, mono=False))
    o.append(rs(n, p(f"position:absolute;left:{x}px;top:520px;width:840px;font-size:32px;line-height:1.5;font-weight:700;color:{col};text-align:center;word-break:keep-all", cap)))
o.append(caption(700, "Ollama는 원래 내 컴퓨터에서만 접속돼요. 이 설정을 바꾸지 마세요.", 3))
o.append(caption(766, "서버를 함께 써야 하면 앞에 프록시를 두고 로그인이나 토큰을 확인해요.", 3, color=GRAY, size=28))
d.save("j_open", o, "동료도 shop-guide를 쓰고 싶다고 하면 Modelfile을 보내요. 동료가 바탕 모델을 받고 create를 실행하면 같은 모델이 생겨요. 받은 사람은 SYSTEM에 적은 글을 모두 읽을 수 있으니 비밀번호나 고객 정보는 적지 마세요. 내 컴퓨터의 서버를 공개하는 방법은 권하지 않아요. Ollama의 로컬 API에는 인증이 없어서, 주소를 아는 사람은 누구나 질문을 보내고 모델을 지울 수도 있어요. 회사에서 서버 하나를 함께 써야 한다면 Nginx 같은 프록시를 앞에 두고 로그인이나 토큰을 확인해요. Ollama는 따로 설정하지 않으면 모델 하나로 요청을 한 번에 하나씩 처리해요. 쓰는 사람이 많아지면 GPU 서버용 도구도 검토해야 하는데, 이 내용은 axroadmap.com의 로컬 LLM 서빙 자료에서 다뤄요.")

d.trouble([["Failed to connect to localhost port 1234", "그 포트에 켜진 서버가 없어요", "서버를 켜고 포트를 확인해요"],
           ["model 'shop-giude' not found", "그 이름의 모델이 없어요", "/v1/models의 이름을 복사해요"],
           ["(line 1): command must be one of", "Modelfile 첫 줄의 명령어가 틀렸어요", "나온 번호의 줄에서 첫 단어를 고쳐요"],
           ["Expecting value: line 1 column 1", "서버가 꺼져서 json.tool의 입력이 비었어요", "Ollama를 켜고 다시 보내요"],
           ["안내를 고쳤는데 답이 그대로예요", "모델을 다시 만들지 않았어요", "ollama create를 다시 실행해요"],
           ["운영 시간과 관계없는 답이 나와요", "바탕 모델에 질문했어요", "모델 이름을 shop-guide로 바꿔요"]],
          "오늘 나온 오류와 증상을 모았어요. 네 번째 오류는 curl과 json.tool을 이어 쓸 때 나와요. 서버가 꺼져 있으면 curl이 받은 내용이 없어서, 그 뒤의 json.tool이 읽을 JSON이 없다는 오류를 내요. 이때는 Ollama 서버가 켜져 있는지부터 확인해요. 다섯 번째는 오류 메시지 없이 예전 답만 나와요. Modelfile을 고쳤다면 create를 다시 실행했는지 먼저 확인해요.", cols=(("메시지·증상", 680), ("원인", 560), ("해결", 488)), fs=26, rowh=106)
d.recap([("설정과 안내를 함께 둘 때", "Modelfile", "FROM, PARAMETER, SYSTEM", INFO), ("모델을 만들거나 안내를 고칠 때", "ollama create", "ollama create shop-guide -f Modelfile", NAME), ("저장된 안내를 확인할 때", "ollama show", "ollama show shop-guide", NAME),
         ("프로그램에서 질문할 때", "/v1/chat/completions", "http://localhost:11434", URL), ("서버와 모델 이름을 확인할 때", "/v1/models", "curl -s http://localhost:11434/v1/models", URL), ("만든 모델을 지울 때", "ollama rm", "ollama rm shop-guide", ERR)],
        "LLM API와 프롬프팅 과목에서 모델이 답을 만드는 원리를 배우고, 파이썬 코드로 질문해요.",
        "로컬 LLM 시작하기의 마지막 강의였어요. 연습이 끝나면 shop-guide는 ollama rm으로 지워도 돼요. 바탕 모델은 함께 지워지지 않으니 다음 과목에서 이어서 써요. 다음 과목에서는 같은 질문에 답이 달라지는 이유부터 배우고, 오늘 읽기만 한 파이썬 호출 코드를 직접 만들어요.", head="다음 과목")
d.cheatsheet("실행 도구와 주소", ("Modelfile과 명령", NAME, [("FROM 모델", "바탕 모델. 첫 줄에 적어요"), ("PARAMETER 이름 값", "num_ctx, temperature 같은 설정"), ('SYSTEM """글"""', "질문보다 먼저 읽는 글"), ("ollama create", "모델 만들기. 고칠 때마다 다시 실행"), ("ollama show", "저장된 설정과 안내 보기"), ("ollama rm", "만든 모델 지우기")]),
             ("주소와 도구", URL, [("/v1/models", "서버가 켜져 있는지, 어떤 모델이 있는지"), ("/v1/chat/completions", "질문을 보내는 주소"), ("choices[0]", "그 안의 message.content가 답이에요"), ("11434", "Ollama"), ("1234", "LM Studio"), ("8080", "llama.cpp, MLX LM"), ("12434/engines", "Docker Model Runner")]),
             "한 장 요약이에요. 왼쪽은 우리 쇼핑몰용 모델을 만드는 파일과 명령이고, 오른쪽은 API 주소와 도구별 기본 포트예요. 포트는 바꿀 수 있는 값이라, 연결되지 않으면 그 도구의 설정 화면이나 문서에서 확인해요.", kw=(330, 330))

ORDER = ["cover", "toc", "dontknow", "paste", "big", "modelfile", "create", "ask", "show", "askjson", "curl", "read", "base", "tools", "ports", "differ", "stale", "e_port", "e_name", "limits", "j_change", "j_pick", "j_open", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", OR, "들어가기", "dontknow", "big"), ("Tool", TEAL, "쇼핑몰용 모델 만들기", "modelfile", "show"), ("Link", PUR, "API로 질문하기", "askjson", "base"), ("Search", BL, "도구 비교", "tools", "differ"), ("Warning", RED, "오류와 틀린 답", "stale", "limits"), ("Settings", GR, "업무에 적용하기", "j_change", "j_open")],
         "여섯 파트로 진행해요. 운영 시간을 모르는 모델의 답을 먼저 보고, 안내를 넣은 모델을 만들어요. 그 모델에 API로 질문한 다음, 같은 API 형식을 지원하는 다른 도구와 비교해요. 이어서 자주 나오는 오류와 틀린 답을 살펴봐요. 마지막에는 쉬는 날이 바뀌었을 때, 도구를 권할 때, 동료와 함께 쓸 때 어떻게 할지 정해요.")
