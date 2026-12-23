"""Generates every slide of "실행 도구 고르기" (로컬 LLM 시작하기 4강) and slides/deck.json.

Story: the model answers "월요일에 가도 되나요?" without knowing the store. Part 1 pastes the store's facts into every
question and feels the bother. Part 2 bundles the facts into a Modelfile and makes a name, cafe-guide. Part 3 asks the
same name over HTTP at the OpenAI-compatible address and reads the answer. Part 4 compares the tools that open the same
kind of address. Part 5 is the traps (port, name, typo, an edited file nobody rebuilt, an unknown fact). Part 6 is jobs.

Every terminal line is real: tools/gen_responses.py, Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M. The other tools
were not run: ports, addresses and commands come from their official docs, read on 2026-12-23.

Layout rules (Stageshow, github.com/benjitaylor/skills): one focal object a slide; words sit on the object as tags; one
caption line, the notes explain; one color a role: the store's facts orange, the made name teal, the address purple,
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
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 컴퓨터가 다르면 답 글자는 조금 달라질 수 있어요."
DOCN = " 이 도구들은 수업 컴퓨터에서 돌려 보지 않고, 2026년 12월 23일에 공식 문서를 읽고 옮겼어요."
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
       for n, y, t, c in ((1, 250, "Modelfile", "#F2B66D"), (2, 450, "cafe-guide", "#5FD3D9"), (3, 650, "/v1/chat/completions", "#C4B2FF"))]
art += [arrow(1430, 338, 1430, 440, "#8A93A6", 2, 5, 18), arrow(1430, 538, 1430, 640, "#8A93A6", 3, 5, 18)]
d.cover(["실행 도구", "고르기"], ["우리 가게용 모델 이름을 만들고", "주소 하나로 물어봐요"], art,
        "1강부터 3강까지 Ollama로 모델을 받고, 고르고, 메모리에 맞췄어요. 오늘은 가게 정보와 설정을 파일 하나에 묶어 우리 가게용 이름을 만들어요. 그 이름에 터미널 명령 대신 주소로도 물어봐요. 이 주소는 다른 실행 도구들도 거의 같은 모양으로 열어 줘요. 그래서 마지막에는 LM Studio, llama.cpp 같은 도구를 언제 쓰는지 골라요.")

# ===== part 1
o = d.page("dontknow", "1. 들어가기", "모델은 우리 가게가 언제 쉬는지 몰라요")
rows = [("cmd", f"ollama run {M} '월요일에 가도 되나요?'")] + ai("\n".join(O("183-01").split("\n")[:2])) + [("dim", "… (8줄 줄였어요)")]
t = Term(96, 200, 1728, rows, fs=30, lh=1.8, sid="dontknow")
o += [t.html(), t.mark(1, 0, "'월요일에 가도 되나요?'", INFO), t.box(2, 1, "월요일에 가도 되요.", ERR)]
o.append(caption(200 + t.h + 50, "우리 가게는 월요일에 쉬어요. 이대로 답하면 손님이 헛걸음해요.", 3, size=34))
d.save("dontknow", o, "손님이 월요일에 가도 되냐고 물었어요. 모델은 가도 된다고 자신 있게 답하고, 여행이냐 회사냐 영화 관람이냐를 되물어요. 뒷부분 여덟 줄은 화면에서 줄였어요. 모델은 우리 가게를 몰라요. 월요일이 쉬는 날이라는 것도 몰라요. 질문만 보고 그럴듯한 답을 이어 쓴 거예요." + RUNN, part=("p1", "들어가기"))

o = d.page("paste", "1. 들어가기", "가게 정보를 붙이면 맞지만, 물을 때마다 다시 붙여야 해요")
IN = "우리 카페는 화요일부터 일요일까지 오전 10시부터 오후 8시까지 열고 월요일은 쉬어요. 주차는 가게 앞 두 대예요."
rows = [("cmd", f"ollama run {M} '{IN} 월요일에 가도 되나요? 한 문장으로 답해 주세요.'")] + ai(O("183-11"))
t = Term(96, 200, 1728, rows, fs=30, lh=1.7, sid="paste")
o += [t.html(), t.mark(1, 0, "우리 카페는 화요일부터 일요일까지 오전 10시부터 오후 8시까지", INFO), t.mark(1, 1, "열고 월요일은 쉬어요. 주차는 가게 앞 두 대예요.", INFO), t.mark(2, len(t.rows) - 1, O("183-11"), OK)]
y = 200 + t.h + 54
for k, q in enumerate(("주차할 수 있나요?", "몇 시까지 해요?", "일요일에도 열어요?")):
    x = 96 + k * 588
    o.append(rs(3 + k, p(f"position:absolute;left:{x}px;top:{y}px;width:552px;height:150px;box-sizing:border-box;padding:18px 24px;border-radius:14px;background:#FFF6E8;border:3px dashed {INFO};font-size:26px;line-height:1.5;color:{SUB}", "가게 정보 전체를 또 붙이고") + p(f"position:absolute;left:{x + 24}px;top:{y + 76}px;font-size:34px;font-weight:700;color:{INK};white-space:nowrap", q)))
o.append(caption(y + 190, "정보가 바뀌면 붙여 둔 곳을 모두 고쳐야 하고, 한 곳을 빠뜨리면 틀린 답이 나가요.", 6))
d.save("paste", o, "질문 앞에 영업시간과 쉬는 날을 함께 적었더니 이번에는 맞게 답해요. 모델이 읽는 글 안에 답이 있으니까요. 그런데 다음 질문에도, 그다음 질문에도 같은 정보를 또 붙여야 해요. 쉬는 날이 바뀌면 붙여 둔 곳을 모두 찾아 고쳐야 하고요. 가게 정보를 한 곳에 적어 두고 늘 먼저 읽히면 이 일이 없어져요." + RUNN)

o = d.page("big", "1. 들어가기", "정보를 이름 하나로 묶고, 그 이름에 주소로 물어요")
B = [("Modelfile", "가게 정보와 설정을 적은 파일", INFO), ("cafe-guide", "ollama create로 만든 이름", NAME), ("서버 주소", "localhost:11434/v1", URL)]
for k, (h_, s_, c) in enumerate(B):
    x = 96 + k * 620
    o.append(nbox(x, 300, 488, 220, h_, c, s_, order=k + 1, fs=42, mono=k < 2))
    if k:
        o.append(arrow(x - 118, 410, x - 14, 410, GRAY, k + 1, 6, 20, wipe=True))
for k, (h_, s_) in enumerate((("터미널", "ollama run cafe-guide"), ("curl", "오늘 해요"), ("내가 만든 프로그램", "다음 과목에서 해요"))):
    x = 716 + k * 380
    o.append(nbox(x, 690, 348, 150, h_, INK, s_, order=4, fs=30, mono=False, attrs=DELAY(k * 90)))
    o.append(arrow(x + 174, 680, 960 if k == 0 else 1580, 534, GRAY, 4, 3, 14))
o.append(caption(900, "주소의 모양이 같으면 실행 도구를 바꿔도 묻는 쪽은 거의 그대로예요.", 5))
d.save("big", o, "오늘의 큰 그림이에요. 가게 정보와 설정을 Modelfile이라는 파일에 적어요. ollama create로 그 파일을 cafe-guide라는 이름으로 만들어요. 그러면 터미널에서는 그 이름을 부르면 되고, 다른 프로그램은 Ollama 서버의 주소로 물으면 돼요. 이 주소의 모양을 여러 실행 도구가 함께 써요. 그래서 도구를 바꿔도 묻는 쪽 코드는 거의 그대로 둘 수 있어요.")

# ===== part 2
o = d.page("modelfile", "2. 가게용 이름 만들기", "Modelfile에 바탕 모델, 설정, 늘 읽힐 글을 적어요")
c = Code(96, 200, 1728, src("Modelfile"), title="Modelfile", lang="text", fs=fit_fs([("out", l) for l in src("Modelfile").split("\n")], 1728, 32), path="~/cafe-guide", sid="modelfile", lh=1.75)
o.append(c.html())
o += [c.mark(1, 0, "FROM", NAME), c.tag(1, 0, "바탕 모델", NAME), c.mark(2, 1, "PARAMETER", URL), c.tag(2, 1, "3강의 num_ctx", URL), c.mark(3, 2, "PARAMETER", URL), c.tag(3, 2, "낮을수록 답이 덜 흔들려요", URL),
      c.mark(4, 3, "SYSTEM", INFO), c.band(4, 4, 5, INFO), c.tag(4, 5, "질문보다 먼저 읽는 글", INFO)]
o.append(why("가게 정보를 한 곳에만 적으면, 바뀔 때도 한 곳만 고쳐요", 5))
d.save("modelfile", o, "연습 폴더에 Modelfile이라는 파일을 만들어요. 확장자는 없어요. Docker의 Dockerfile처럼 첫 줄이 FROM이에요. FROM에는 바탕이 될 모델 이름을 적어요. PARAMETER에는 설정을 적어요. num_ctx는 3강에서 대화 화면에 쳤던 그 설정이에요. temperature는 답을 고를 때 얼마나 흔들지인데, 자세한 뜻은 다음 과목에서 봐요. 여기서는 안내 답이 매번 달라지지 않게 낮춰 둔다고만 알아 두세요. SYSTEM에는 모델이 질문보다 먼저 읽을 글을 적어요. 여러 줄이라 큰따옴표 세 개로 감싸요.", part=("p2", "가게용 이름 만들기"))

o = d.page("create", "2. 가게용 이름 만들기", "ollama create로 이름을 붙여요")
rows = [("cmd", "ollama create cafe-guide -f Modelfile")] + [("ok" if l == "success" else "out", l) for l in O("183-02").split("\n")]
t = term("create", rows, fs=38, lh=1.8)
o += [t.html(), t.mark(1, 0, "cafe-guide", NAME), t.under(2, 0, "-f Modelfile", INFO), t.box(3, len(rows) - 1, "success", OK)]
y = 200 + t.h + 40
t2 = term("create", [("cmd", "ollama ls")] + [("out", l) for l in O("183-05").split("\n")], y=y, fs=30, lh=1.7)
o += [rs(4, t2.html()), t2.mark(5, 2, "cafe-guide:latest", NAME)]
o.append(caption(y + t2.h + 36, "두 이름이 같은 2.5GB 파일을 함께 써요. 디스크가 두 배로 차지는 않아요.", 5))
d.save("create", o, "ollama create 뒤에 새 이름을 적고, -f 뒤에 방금 만든 파일을 적어요. success가 나오면 됐어요. ollama ls를 보면 cafe-guide가 생겼어요. 태그를 안 적어서 뒤에 latest가 붙었는데, 부를 때는 cafe-guide까지만 적어도 돼요. 크기가 둘 다 2.5GB로 나오지만, 두 이름이 같은 모델 파일을 가리켜요. 새로 저장된 것은 가게 글과 설정뿐이에요. 모델을 새로 학습시킨 게 아니라, 먼저 읽힐 글과 설정을 이름에 묶은 거예요." + RUNN)

o = d.page("ask", "2. 가게용 이름 만들기", "이제 질문만 적어도 가게 사정에 맞게 답해요")
rows = [("cmd", "ollama run cafe-guide '월요일에 가도 되나요?'")] + ai(O("183-03")) + [("out", ""), ("cmd", "ollama run cafe-guide '주차할 수 있나요?'")] + ai(O("183-12"))
t = term("ask", rows, fs=40, lh=1.9)
o += [t.html(), t.mark(1, 1, "월요일은 쉬어요.", OK), t.mark(2, 4, O("183-12"), OK)]
o.append(caption(200 + t.h + 60, "앞에 붙이던 가게 정보가 명령에서 사라졌어요. 모델이 SYSTEM의 글을 먼저 읽어요.", 3, size=34))
d.save("ask", o, "이름만 바꿔서 처음 그 질문을 다시 했어요. 월요일은 쉰다고 답해요. 주차도 가게 앞 두 대까지라고 답해요. 두 답 모두 SYSTEM에 적은 글에서 나왔어요. 월요일 답의 뒷문장, 가도 안 됩니다는 뜻은 알겠는데 손님에게 하기엔 어색하죠. 작은 모델의 말투까지 Modelfile이 고쳐 주지는 않아요. 이건 5파트에서 다시 봐요." + RUNN)

SHOW = O("183-04").split("\n")
o = d.page("show", "2. 가게용 이름 만들기", "ollama show로 이름 안에 무엇이 묶였는지 봐요")
i0, i1 = [k for k, l in enumerate(SHOW) if l.strip() == "Parameters"][0], [k for k, l in enumerate(SHOW) if l.strip() == "License"][0]
rows = [("cmd", "ollama show cafe-guide"), ("dim", "… (모델 크기와 할 수 있는 일을 줄였어요)")] + [("out", l) for l in SHOW[i0:i1 - 1]]
t = term("show", rows, fs=28, lh=1.55)
o += [t.html(), t.mark(1, t.find("temperature"), "0.2", URL), t.mark(1, t.find("num_ctx"), "4096", URL), t.rows_band(2, t.find("System") + 1, len(t.rows) - 1, INFO)]
o.append(caption(200 + t.h + 34, "동료에게 받은 이름도 무슨 글을 먼저 읽는지 여기서 확인해요.", 3))
d.save("show", o, "2강에서 모델 카드를 볼 때 쓴 ollama show예요. Parameters에 우리가 적은 temperature 0.2와 num_ctx 4096이 들어갔어요. 나머지 줄은 바탕 모델이 갖고 있던 설정이에요. System에는 가게 정보가 보여요. 두 줄 뒤는 점 세 개로 줄여서 보여 줘요. 남이 만들어 준 이름을 쓸 때도 먼저 이걸로 봐요. 어떤 글을 먼저 읽히는지 모르고 쓰면 답이 왜 그런지 알 수 없어요." + RUNN)

# ===== part 3
o = d.page("askjson", "3. 주소로 묻기", "물어볼 말을 JSON 파일에 적어요")
c = Code(96, 210, 1728, src("ask.json"), title="ask.json", lang="json", fs=36, path="~/cafe-guide", sid="askjson", lh=1.8)
o.append(c.html())
o += [c.mark(1, 1, '"cafe-guide"', NAME), c.tag(1, 1, "만든 이름", NAME), c.mark(2, 2, '"role": "user"', URL), c.mark(3, 2, "월요일에 가도 되나요?", INFO)]
y = 210 + c.h + 50
o.append(rs(2, p(f"position:absolute;left:96px;top:{y}px;width:1728px;font-size:32px;font-weight:700;color:{URL}", "role은 누가 한 말인지예요. user는 묻는 사람이에요.")))
o.append(rs(3, p(f"position:absolute;left:96px;top:{y + 62}px;width:1728px;font-size:32px;font-weight:700;color:{INFO}", "content가 질문이에요. 앞 대화까지 넣을 수 있어서 messages는 목록이에요.")))
o.append(why("한글이 든 긴 JSON을 명령에 직접 적으면 따옴표에서 자주 막혀요", 4))
d.save("askjson", o, "이번에는 주소로 물어볼 거예요. 보낼 내용을 파일에 먼저 적어요. model에는 방금 만든 이름을 적어요. messages는 대화를 담는 목록이에요. 지금은 한 마디뿐이에요. role이 user면 묻는 사람의 말이고, content가 말한 내용이에요. 앞에 나눈 대화를 쌓아 보내는 법은 LLM API와 프롬프팅 3강에서 배워요. 파일로 적으면 윈도우와 맥에서 따옴표가 달라 막히는 일이 줄어요.", part=("p3", "주소로 묻기"))

R = O("183-06").split("\n")
o = d.page("curl", "3. 주소로 묻기", "curl로 보내면 답이 JSON으로 와요")
rows = [("cmd", CURL + " \\"), ("cmd2", "    | uv run python -m json.tool --no-ensure-ascii")]
body = [("json", l) for l in R[:17]] + [("dim", f"… (조각 수를 적은 usage {len(R) - 18}줄을 줄였어요)"), ("json", "}")]
t = Term(96, 196, 1728, rows + body, fs=24, lh=1.45, sid="curl")
o += [t.html(), t.mark(1, t.find("http://localhost"), "http://localhost:11434/v1/chat/completions", URL), t.under(2, t.find("@ask.json"), "@ask.json", INFO), t.mark(3, t.find('"content"'), "월요일은 쉬어요. 가도 안 됩니다.", OK)]
d.save("curl", o, "FastAPI 과목에서 쓰던 curl이에요. 주소는 Ollama 서버의 /v1/chat/completions예요. H로 JSON을 보낸다고 알리고, d 뒤에 골뱅이와 파일 이름을 적으면 그 파일의 내용을 보내요. 첫 줄 끝의 역슬래시는 명령이 다음 줄로 이어진다는 표시예요. 한 줄로 붙여 쳐도 돼요. 뒤에 붙인 json.tool은 받은 JSON을 줄을 나눠 보기 좋게 찍어요. 답은 content 칸에 들어 있어요. 터미널에서 물었을 때와 같은 답이에요. usage는 읽고 쓴 조각 수를 적은 칸이라 화면에서 줄였어요. 전체는 해설 교안에 있어요." + RUNN)

o = d.page("read", "3. 주소로 묻기", "답은 choices 안의 첫 번째 message에 있어요")
c = Code(96, 200, 1000, "\n".join(l[4:] for l in R[6:16]), title="받은 JSON의 가운데 부분", lang="json", fs=30, sid="read", lh=1.6)
o.append(c.html())
o += [c.mark(1, c.find('"content"'), "월요일은 쉬어요. 가도 안 됩니다.", OK), c.mark(2, c.find('"finish_reason"'), '"finish_reason": "stop"', URL)]
for n, y, h_, s_, col in ((1, 230, "choices[0].message.content", "손님에게 보일 답 글자예요", OK), (2, 420, 'finish_reason이 "stop"', "답을 끝까지 썼다는 뜻이에요. \"length\"면 길이 제한에서 잘렸어요", URL), (3, 640, "usage", "읽은 조각 95개, 쓴 조각 15개예요", GRAY)):
    o.append(rs(n, p(f"position:absolute;left:1150px;top:{y}px;width:674px;font-family:{MONO};font-size:29px;font-weight:700;color:{col};white-space:nowrap", h_) + p(f"position:absolute;left:1150px;top:{y + 54}px;width:674px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", s_)))
o.append(caption(200 + c.h + 60, "실행 도구가 달라도 이 자리는 같아요. 그래서 꺼내는 코드도 그대로예요.", 4))
d.save("read", o, "받은 JSON에서 볼 곳은 세 군데예요. 답 글자는 choices 목록의 첫 번째, 그 안의 message, 그 안의 content에 있어요. finish_reason이 stop이면 답을 끝까지 쓴 거예요. length라고 나오면 길이 제한 때문에 중간에 끊긴 답이에요. usage에는 읽고 쓴 조각 수가 나와요. 우리 질문은 짧지만 SYSTEM의 가게 정보도 함께 읽어서 95개예요. 이 모양은 OpenAI의 Chat Completions라는 형식이에요. 여러 실행 도구가 이 형식을 따라 해요.")

o = d.page("base", "3. 주소로 묻기", "도구를 바꾸면 주소와 모델 이름만 바꿔요")
c = Code(96, 200, 1728, src("ask.py"), title="ask.py · 읽기만 해요", fs=30, sid="base", lh=1.6)
o.append(c.html())
o += [c.mark(1, c.find("BASE_URL ="), "http://localhost:11434/v1", URL), c.mark(2, c.find("MODEL ="), "cafe-guide", NAME)]
y = 200 + c.h + 34
o.append(rs(3, p(f"position:absolute;left:96px;top:{y}px;font-size:30px;font-weight:700;color:{INK};white-space:nowrap", f'LM Studio라면 <span style="font-family:{MONO};color:{URL}">http://localhost:1234/v1</span>과 거기서 받은 모델 이름')))
o.append(caption(y + 62, "파이썬으로 부르는 법은 LLM API와 프롬프팅 2강에서 직접 해요.", 4, color=GRAY, size=28))
d.save("base", o, "지금은 읽기만 하는 코드예요. 파이썬에서 같은 주소로 물어요. 맨 위 두 줄만 보세요. BASE_URL이 Ollama의 주소, MODEL이 우리가 만든 이름이에요. 실행 도구를 LM Studio로 바꾸면 주소를 1234번 포트로, 모델 이름을 거기 있는 이름으로 바꿔요. 아래 코드는 손대지 않아요. api_key 자리에는 아무 글자나 적었어요. Ollama는 이 값을 확인하지 않지만 openai 패키지가 빈칸을 받지 않아서요. 이 코드는 openai 패키지 3.76.1로 돌려서 같은 답이 나오는 것을 확인했어요. 직접 쳐 보는 건 다음 과목 2강이에요. 거기서는 ollama 패키지를 써요. LM Studio 주소는 공식 문서에서 옮겼어요.")

# ===== part 4
o = d.page("tools", "4. 도구 비교", "도구마다 어울리는 사람이 달라요")
TT = [["Ollama", "명령과 코드로 바로 쓰고 싶어요", "이 과정의 기본 도구"], ["LM Studio", "화면에서 모델을 고르고 대화하고 싶어요", "GGUF와 MLX 모델을 받아요"], ["llama.cpp", "설정을 세밀하게 조절하고 싶어요", "GGUF 형식을 만든 프로젝트"],
      ["MLX LM", "Apple Silicon Mac에서 파이썬으로 써요", "Windows에서는 읽기만 해요"], ["Docker Model Runner", "이미 Docker로 개발하고 있어요", "포트를 밖에 열지 않아요"], ["vLLM", "여러 사람이 쓰는 서버를 만들어요", "노트북용이 아니에요"]]
o.append(table(96, 196, 1728, [("도구", 440), ("이럴 때", 740), ("알아 둘 것", 548)], TT, fs=31, rowh=100, attrs=STAGGER(1, 90), colors={(k, 0): NAME if k == 0 else INK for k in range(6)}))
o.append(caption(926, "모두 배울 필요는 없어요. 이 과정은 Ollama 하나로 해요.", 2, color=NAME))
d.save("tools", o, "로컬 모델을 돌리는 도구는 여럿이에요. Ollama는 명령과 코드로 쓰기 좋아요. LM Studio는 화면에서 모델을 찾고 받고 대화해요. 명령이 낯선 동료에게 권하기 좋아요. llama.cpp는 2강에서 본 GGUF 형식을 만든 프로젝트예요. 설정을 하나하나 정하고 싶을 때 써요. MLX LM은 애플 실리콘 맥에서 파이썬으로 쓰는 도구예요. Docker Model Runner는 이미 Docker Desktop을 쓰는 팀에 맞아요. vLLM은 GPU 서버에서 여러 사람의 요청을 받는 도구라, AX 실무의 로컬 LLM 서빙 자료에서 다뤄요." + DOCN, part=("p4", "도구 비교"))

o = d.page("ports", "4. 도구 비교", "도구마다 여는 주소가 달라요")
PT = [["Ollama", "1강에서 켜 뒀어요", "http://localhost:11434/v1"], ["LM Studio", "lms server start", "http://localhost:1234/v1"], ["llama.cpp", "llama-server -hf 저장소", "http://localhost:8080/v1"], ["MLX LM", "mlx_lm.server --model 이름", "http://localhost:8080/v1"], ["Docker Model Runner", "설정에서 켜기", "http://localhost:12434/engines/v1"]]
o.append(table(96, 200, 1728, [("도구", 440), ("서버 켜기", 588), ("기본 주소", 700)], PT, fs=28, rowh=102, mono_cols=(1, 2), attrs=STAGGER(1, 90), colors={(k, 2): URL for k in range(5)} | {(0, 0): NAME}))
o.append(caption(850, "뒤에 /chat/completions를 붙이면 오늘 쓴 질문 주소가 돼요.", 2))
o.append(caption(912, "llama.cpp와 MLX LM은 기본 포트가 같아서 함께 켜려면 하나를 바꿔요.", 3, color=GRAY, size=28))
d.save("ports", o, "도구마다 서버를 켜는 방법과 포트가 달라요. 하지만 /v1 아래의 모양은 비슷해서, 뒤에 /chat/completions를 붙이면 오늘 쓴 것과 같은 자리예요. llama.cpp의 hf 옵션은 2강에서 본 Hugging Face 저장소 이름을 받아요. Docker Model Runner는 Docker Desktop 설정에서 켜고, 내 컴퓨터의 프로그램에서 부르려면 TCP도 켜요. 표의 주소는 기본값이라 설정에서 바꿀 수 있어요." + DOCN)

o = d.page("differ", "4. 도구 비교", "주소가 같아도 다시 확인할 것이 남아요")
DF = [["질문과 답의 자리", "messages, choices", "거의 같아요", OK], ["모델 이름", "cafe-guide", "도구마다 달라요", ERR], ["가게 정보(SYSTEM)", "Modelfile", "Ollama에서만 써요. 요청에 직접 넣어요", ERR], ["정해진 모양으로 답받기", "다음 과목 5강", "되는지, 잘 지키는지 다시 봐요", INFO], ["도구 부르기", "도구 호출과 MCP 과목", "되는지, 잘 지키는지 다시 봐요", INFO]]
o.append(table(96, 200, 1728, [("무엇", 500), ("Ollama에서는", 520), ("도구를 바꾸면", 708)], [r[:3] for r in DF], fs=32, rowh=112, attrs=STAGGER(1, 90), colors={(k, 2): r[3] for k, r in enumerate(DF)}))
o.append(caption(910, "바꾼 뒤에는 자주 받는 질문 몇 개를 그대로 다시 물어봐요.", 2))
d.save("differ", o, "주소 모양이 같다고 모든 게 같지는 않아요. 질문을 넣고 답을 꺼내는 자리는 거의 같아요. 모델 이름은 도구마다 달라요. Modelfile은 Ollama의 파일이라 다른 도구는 읽지 못해요. 가게 정보는 messages 맨 앞에 role이 system인 말로 직접 넣어 보내요. 정해진 모양으로 답을 받거나 도구를 부르게 하는 기능은 아직 안 배웠어요. 나중에 쓰게 되면 도구를 바꿀 때마다 되는지 다시 확인해요. 도구를 바꾸기 전에 자주 받는 질문 몇 개를 적어 두고, 바꾼 뒤 똑같이 물어보면 달라진 곳이 보여요.")

# ===== part 5
o = d.page("stale", "5. 오류와 함정", "Modelfile만 고치면 답은 그대로예요")
o.append(p(f"position:absolute;left:96px;top:196px;font-size:32px;font-weight:700;color:{INFO}", "쉬는 날을 화요일로 바꾸고 파일을 저장했어요"))
t = term("stale", [("cmd", "ollama run cafe-guide '화요일에 가도 되나요?'")] + ai(O("183-14")), y=262, fs=34, lh=1.8, title="고친 직후")
y = 262 + t.h + 40
t2 = term("stale", [("cmd", "ollama create cafe-guide -f Modelfile"), ("cmd", "ollama run cafe-guide '화요일에 가도 되나요?'")] + ai(O("183-15")), y=y, fs=34, lh=1.8, title="create를 다시 한 뒤")
o += [t.html(), t.box(1, 1, "네, 화요일에 가도 되요.", ERR), rs(2, t2.html()), t2.mark(3, 0, "ollama create", NAME), t2.mark(4, 2, O("183-15"), OK)]
o.append(caption(y + t2.h + 36, "이름에는 만들 때의 글이 담겨요. 파일을 고칠 때마다 create를 다시 쳐요.", 4))
d.save("stale", o, "가장 자주 겪는 함정이에요. 쉬는 날이 화요일로 바뀌어서 Modelfile을 고치고 저장했어요. 그런데 화요일에 와도 된다고 답해요. 오류도 안 나서 알아차리기 어려워요. cafe-guide라는 이름에는 create를 쳤을 때의 글이 담겨 있어요. 파일을 고친 다음에는 create를 다시 쳐야 새 글이 들어가요. 다시 만들고 물으니 화요일은 쉰다고 답해요. ollama show의 System으로도 확인할 수 있어요." + RUNN, part=("p5", "오류와 함정"))

o = d.page("e_port", "5. 오류와 함정", "Failed to connect는 그 주소에 켜진 서버가 없다는 말이에요")
t = term("e_port", [("cmd", "curl -sS http://localhost:1234/v1/models"), ("err", O("183-08"))], fs=32, lh=1.9)
o += [t.html(), t.box(1, 0, "1234", ERR), t.mark(2, 1, "Failed to connect to localhost port 1234", ERR)]
y = 200 + t.h + 40
t2 = term("e_port", [("cmd", "curl -s http://localhost:11434/v1/models"), ("dim", "… (JSON에서 모델 이름만 골라 옮겼어요)")] + [("out", l) for l in O("183-07").split("\n")], y=y, fs=32, lh=1.8)
o += [rs(3, t2.html()), t2.mark(4, 0, "11434", URL), t2.mark(4, 2, "cafe-guide:latest", NAME)]
o.append(caption(y + t2.h + 36, "/v1/models로 물으면 서버가 켜졌는지와 쓸 수 있는 모델 이름을 함께 봐요.", 4))
d.save("e_port", o, "LM Studio를 켜지 않은 채 1234번 포트로 물었어요. 연결하지 못했다는 오류가 나요. 그 포트에서 듣고 있는 서버가 없다는 말이에요. 포트 번호를 잘못 적었거나 그 도구의 서버를 켜지 않은 거예요. 질문을 보내기 전에 /v1/models로 먼저 물어보면 좋아요. 서버가 켜져 있으면 모델 목록이 와요. 여기서는 JSON에서 이름만 골라 옮겼어요. 이 목록의 이름을 model 칸에 그대로 적으면 돼요." + RUNN)

o = d.page("e_name", "5. 오류와 함정", "오타는 오류 글이 어디를 볼지 알려 줘요")
E1 = O("183-10")
t = term("e_name", [("cmd2", '"model": "cafe-giude"'), ("err", E1)], fs=30, lh=1.9, title="ask.json의 이름을 틀렸을 때")
o += [t.html(), t.box(1, 0, "giude", ERR), t.mark(2, 1, "model 'cafe-giude' not found", ERR)]
y = 200 + t.h + 40
rows = [("cmd2", "FORM qwen3:4b"), ("err", O("183-09"))]
t2 = Term(96, y, 1728, rows, fs=30, lh=1.8, title="Modelfile의 FROM을 틀리고 create 했을 때", sid="e_name")
o += [rs(3, t2.html()), t2.box(4, 0, "FORM", ERR), t2.mark(5, t2.find("(line 1)"), "(line 1)", ERR)]
o.append(caption(y + t2.h + 40, "이름은 /v1/models에서 복사하고, Modelfile은 알려 준 줄 번호부터 봐요.", 6))
d.save("e_name", o, "오타 두 가지예요. 위는 ask.json에 모델 이름을 틀리게 적었을 때예요. 서버는 켜져 있지만 그런 모델이 없다고 답해요. 아래는 Modelfile의 FROM을 FORM으로 적었을 때예요. line 1, 첫 줄의 명령이 아는 단어가 아니라고 하고, 쓸 수 있는 단어를 늘어놓아요. 줄 번호를 먼저 보고 그 줄의 첫 단어를 확인해요." + RUNN)

o = d.page("limits", "5. 오류와 함정", "쉬는 날을 맞혀도 손님에게 할 말로는 어색할 수 있어요")
rows = [("you", "월요일에 가도 되나요?"), ("ai", O("183-03")), ("out", ""), ("you", "와이파이 비밀번호가 뭐예요?"), ("ai", O("183-13"))]
t = term("limits", rows, fs=40, lh=1.8, title="cafe-guide의 답")
o += [t.html(), t.box(1, 1, "가도 안 됩니다.", ERR), t.box(2, 4, "안내해드릴 수 없어요.", INFO)]
y = 200 + t.h + 50
o.append(caption(y, "위: 쉬는 날은 맞혔는데 손님에게 하기엔 이상한 말이에요.", 1, color=ERR))
o.append(caption(y + 62, "아래: 비밀번호를 지어내지 않았어요. 다만 적어 두지 않아서 모르는 거예요.", 2, color=INFO))
o.append(caption(y + 140, "손님이 볼 문장이라면 자주 묻는 질문을 미리 물어보고 답을 읽어 봐요.", 3))
d.save("limits", o, "Modelfile이 모든 걸 해결하지는 않아요. 위 답은 쉬는 날은 맞혔어요. 그런데 가도 안 됩니다라는 말은 손님에게 하기에 이상해요. 아래는 가게 정보에 없는 와이파이 비밀번호를 물었어요. 이번에는 지어내지 않고 안내할 수 없다고 했어요. 다행이지만, 늘 이렇게 답한다는 보장은 없어요. 말로 적은 규칙은 부탁이라 가끔 어겨요. 그래서 손님이 볼 곳에 붙이기 전에 자주 묻는 질문을 적어 놓고 하나씩 물어서 답을 읽어 봐요. 이 일을 정답과 함께 세는 방법은 LLM API와 프롬프팅 6강에서 배워요." + RUNN)

# ===== part 6
o = d.page("j_change", "6. 실제 상황", "쉬는 날이 바뀐 날, 고칠 곳은 한 군데예요")
ST = [("Modelfile의 SYSTEM을 고쳐요", "영업시간과 쉬는 날을 함께 봐요"), ("ollama create cafe-guide -f Modelfile", "같은 이름으로 다시 만들면 새 글로 바뀌어요"), ("바뀐 질문과 안 바뀐 질문을 물어봐요", "화요일, 월요일, 주차"), ("Modelfile을 Git에 커밋해요", "누가 언제 바꿨는지 남아요")]
for k, (a_, b_) in enumerate(ST):
    y = 210 + k * 176
    o.append(rs(k + 1, badge(96, y + 20, k + 1, NAME, None, 84) + p(f"position:absolute;left:230px;top:{y + 6}px;font-size:42px;font-weight:700;color:{INK};white-space:nowrap", a_) + p(f"position:absolute;left:230px;top:{y + 74}px;font-size:30px;color:{SUB};white-space:nowrap", b_)))
d.save("j_change", o, "첫 번째 일이에요. 다음 달부터 쉬는 날이 화요일로 바뀌어요. Modelfile 한 곳만 고치면 돼요. 영업시간 줄에 요일이 두 번 나오니 둘 다 고쳐요. 같은 이름으로 create를 다시 치면 그 이름의 내용이 새 글로 바뀌어요. cafe-guide를 부르던 프로그램은 고치지 않아요. 바뀐 것만 묻지 말고 안 바뀐 주차 질문도 물어서 그대로인지 봐요. 마지막으로 Modelfile을 Git에 커밋해 두면 예전 글로 되돌릴 수도 있어요.", part=("p6", "실제 상황"))

o = d.page("j_pick", "6. 실제 상황", "세 사람에게 다른 도구를 권해요")
JB = [["명령이 낯선 점장", "화면에서 문구 초안을 받아 보고 싶어요", "LM Studio", "창에서 고르고 대화해요"], ["Docker로 개발하는 동료", "서비스들과 함께 켜고 싶어요", "Docker Model Runner", "이미 쓰는 도구에 붙여요"], ["이 과정을 듣는 나", "파이썬 코드에서 부를 거예요", "Ollama", "다음 과목이 이걸로 이어져요"]]
o.append(table(96, 210, 1728, [("누가", 400), ("무엇을", 520), ("권할 도구", 400), ("까닭", 408)], JB, fs=30, rowh=156, attrs=STAGGER(1, 120), colors={(0, 2): INK, (1, 2): INK, (2, 2): NAME}))
o.append(caption(880, "모델보다 쓰는 사람과 이미 쓰는 도구를 먼저 봐요.", 2))
d.save("j_pick", o, "두 번째 일은 도구를 권하는 일이에요. 명령이 낯선 점장에게 터미널부터 가르칠 필요는 없어요. 화면에서 고르고 대화하는 LM Studio가 맞아요. 이미 Docker로 여러 서비스를 켜 두고 개발하는 동료라면 Docker Model Runner를 붙이면 돼요. 우리는 다음 과목에서 파이썬 코드로 부를 거라 Ollama를 계속 써요. 같은 모델이라도 쓰는 사람에 따라 도구가 달라져요. 세 사람은 도구 고르기를 연습하려고 지은 예예요.")

o = d.page("j_open", "6. 실제 상황", "동료와 나눌 때는 서버 대신 Modelfile을 건네요")
for x, col, h_, s_, cap in ((96, OK, "Modelfile을 건네요", "동료 컴퓨터에서 create", "각자 자기 컴퓨터에서 물어요"), (984, ERR, "내 서버를 밖에 열어요", "누구나 주소만 알면 접속", "비밀번호 없이 물을 수 있고, 내 컴퓨터가 느려져요")):
    n = 1 if x == 96 else 2
    o.append(nbox(x, 230, 840, 260, h_, col, s_, order=n, fs=44, mono=False))
    o.append(rs(n, p(f"position:absolute;left:{x}px;top:520px;width:840px;font-size:32px;line-height:1.5;font-weight:700;color:{col};text-align:center;word-break:keep-all", cap)))
o.append(caption(700, "Ollama는 처음에 내 컴퓨터에서만 접속돼요. 그 설정을 그대로 둬요.", 3))
o.append(caption(766, "여러 사람이 함께 쓸 서버가 필요해지면 axroadmap.com/ax/local 자료를 봐요.", 3, color=GRAY, size=28))
d.save("j_open", o, "세 번째 일이에요. 동료도 cafe-guide를 쓰고 싶어 해요. 내 컴퓨터의 서버를 밖에 열어 주고 싶어질 수 있어요. 하지만 이 서버에는 비밀번호가 없어서, 주소를 아는 사람은 누구나 물을 수 있어요. 동료가 물을 때마다 내 컴퓨터가 일하고요. 그래서 글 몇 줄짜리 Modelfile을 건네요. 동료가 바탕 모델을 받고 create를 치면 같은 이름이 생겨요. SYSTEM에 적은 글은 건네받은 사람이 다 볼 수 있으니 비밀번호 같은 것은 적지 않아요. 정말 여러 사람이 함께 쓸 서버가 필요하면 AX 실무의 로컬 LLM 서빙 자료에서 접속 확인과 GPU 서버를 다뤄요.")

d.trouble([["Failed to connect to localhost port 1234", "그 포트에 켜진 서버가 없어요", "도구의 서버를 켜고 포트를 확인해요"],
           ["model 'cafe-giude' not found", "model 칸의 이름이 틀렸어요", "/v1/models의 이름을 복사해요"],
           ["(line 1): command must be one of", "Modelfile 첫 줄의 명령에 오타가 있어요", "알려 준 줄의 첫 단어를 고쳐요"],
           ["Expecting value: line 1 column 1", "서버가 꺼져 json.tool이 빈 답을 받았어요", "Ollama를 켜고 다시 보내요"],
           ["고쳤는데 답이 그대로예요", "Modelfile만 고치고 다시 만들지 않았어요", "ollama create를 다시 쳐요"],
           ["가게와 상관없는 답이 나와요", "바탕 모델 이름으로 물었어요", "cafe-guide로 물어요"]],
          "오늘 만난 문제를 모은 표예요. 네 번째 줄은 curl과 json.tool을 이어 쓸 때 나와요. 서버가 꺼져 있으면 curl이 아무것도 못 받고, 뒤의 json.tool이 읽을 것이 없다고 해요. 뒤쪽 오류 대신 앞의 서버부터 봐요. 다섯 번째 줄은 오류 글이 없어서 더 찾기 어려워요. Modelfile을 고치면 create까지가 한 묶음이라고 기억해요.", cols=(("메시지·증상", 680), ("원인", 560), ("해결", 488)), fs=26, rowh=106)
d.recap([("정보와 설정을 묶을 때", "Modelfile", "FROM, PARAMETER, SYSTEM", INFO), ("이름을 만들거나 고칠 때", "ollama create", "ollama create cafe-guide -f Modelfile", NAME), ("묶인 내용을 볼 때", "ollama show", "ollama show cafe-guide", NAME),
         ("프로그램에서 물을 때", "/v1/chat/completions", "http://localhost:11434", URL), ("서버와 이름을 확인할 때", "/v1/models", "curl -s http://localhost:11434/v1/models", URL), ("이름을 지울 때", "ollama rm", "ollama rm cafe-guide", ERR)],
        "LLM API와 프롬프팅 과목으로 넘어가요. 모델이 답을 만드는 원리를 보고, 파이썬 코드에서 물어요.",
        "로컬 LLM 시작하기의 마지막 강의예요. 오늘 만든 cafe-guide는 연습이 끝나면 ollama rm으로 지워도 돼요. 같은 파일을 함께 쓰는 바탕 모델은 지워지지 않아요. 다음 과목에서는 이 바탕 모델을 계속 써요. 모델이 왜 같은 질문에 다른 답을 하는지부터 보고, 오늘 읽기만 한 파이썬 호출을 직접 해 봐요.", head="다음 과목")
d.cheatsheet("실행 도구와 주소", ("Modelfile과 명령", NAME, [("FROM 모델", "바탕 모델. 첫 줄에 적어요"), ("PARAMETER 이름 값", "num_ctx, temperature 같은 설정"), ('SYSTEM """글"""', "질문보다 먼저 읽는 글"), ("ollama create", "이름을 만들어요. 고칠 때마다 다시"), ("ollama show", "묶인 설정과 글을 봐요"), ("ollama rm", "만든 이름을 지워요")]),
             ("주소와 도구", URL, [("/v1/models", "켜졌는지, 어떤 이름이 있는지"), ("/v1/chat/completions", "질문을 보내는 자리"), ("choices[0]", "그 안의 message.content가 답이에요"), ("11434", "Ollama"), ("1234", "LM Studio"), ("8080", "llama.cpp, MLX LM"), ("12434/engines", "Docker Model Runner")]),
             "한 장 요약이에요. 왼쪽은 우리 가게용 이름을 만드는 파일과 명령이고, 오른쪽은 주소와 도구별 기본 포트예요. 포트는 설정에서 바꿀 수 있으니 안 되면 그 도구의 화면이나 문서에서 확인해요.", kw=(330, 330))

ORDER = ["cover", "toc", "dontknow", "paste", "big", "modelfile", "create", "ask", "show", "askjson", "curl", "read", "base", "tools", "ports", "differ", "stale", "e_port", "e_name", "limits", "j_change", "j_pick", "j_open", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", OR, "들어가기", "dontknow", "big"), ("Tool", TEAL, "가게용 이름 만들기", "modelfile", "show"), ("Link", PUR, "주소로 묻기", "askjson", "base"), ("Search", BL, "도구 비교", "tools", "differ"), ("Warning", RED, "오류와 함정", "stale", "limits"), ("Settings", GR, "실제 상황", "j_change", "j_open")],
         "여섯 파트예요. 가게를 모르는 답에서 시작해서, 가게 정보를 묶은 이름을 만들어요. 그 이름에 주소로 물어보고, 같은 주소 모양을 쓰는 다른 도구들과 비교해요. 그다음 자주 막히는 자리와 실제 일 세 가지를 봐요.")
