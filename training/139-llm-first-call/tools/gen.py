"""Generates every slide of "파이썬에서 모델 부르기" (LLM API와 프롬프팅 2강) and slides/deck.json.

Story: in 1강 every question was one command typed by hand. Part 1 shows the goal (one script asks about three menus and
prints a token receipt for each), the big picture (code, the ollama package, the server at localhost:11434, the model)
and the five-line first call. Part 2 sets up the project (uv add ollama) and checks the server address. Part 3 reads
messages (a list of dicts with role and content). Part 4 prints the whole response, takes out the answer, the token
counts and the time, and shows the AttributeError of response.content. Part 5 is options (temperature, num_predict).
Part 6 wraps the call in ask() and catches the errors (wrong model, server off, no package). Part 7 compares with the
curl of 1강, adds up a token receipt and reads (only reads) how a cloud API differs.

Every terminal line is real: tools/gen_responses.py (README answers, 139-01..06) and tools/gen_slides_extra.py
(139-07..14) ran ollama (Python) 0.6.5 against Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, framing, annotations, motion,
teaching, verify, review read for this deck):
1. one focal object a slide: the editor, the terminal or one diagram; the rest is a satellite
2. terms sit on the code as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide, the same as 1강: the question orange, the model's answer teal, token counts blue,
   settings (temperature, num_predict) magenta, errors red; time is slate
5. a comparison changes one thing (one line of the code: the model name, the server address, response.content)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "파이썬에서 모델 부르기", subject="LLM API와 프롬프팅", n=2)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
M = "qwen3:4b-instruct-2507-q4_K_M"
Q, A, TOK, CH, ERR, SET, TIME = OR, TEAL, BL, PUR, RED, MAG, SLATE
RUNN = " 출력은 ollama 파이썬 패키지 0.6.5와 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 같은 모델이라도 컴퓨터에 따라 답 글자는 조금 달라요."


def wordwrap(line, fs, width):
    """Breaks one long output line at spaces so that no key=value is cut in two (a terminal would cut anywhere)."""
    out, cur = [], ""
    for w in line.split(" "):
        if cur and tw(cur + " " + w, fs) > width - 52:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    return out + [cur]


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


MAIN = src("main.py")
ASK = src("ask.py")

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
art.append(p(f"position:absolute;left:1120px;top:250px;padding:14px 24px;border-radius:14px;background:#252C3A;border:3px solid #5FD3D9;"
             f"font-family:{MONO};font-size:34px;font-weight:700;color:#DCE6FF;white-space:pre", e("ollama.chat(...)"), rise(1)))
art.append(arrow(1260, 350, 1260, 440, "#5FD3D9", 2, 5, 18))
art.append(p(f"position:absolute;left:1120px;top:470px;width:600px;box-sizing:border-box;padding:18px 26px;border-radius:18px;background:#252C3A;border:3px solid #5FD3D9;"
             f"font-size:30px;line-height:1.45;font-weight:700;color:#F6F5F1;word-break:keep-all", e("라떼는 우유와 풍미를 지닌 커피를 담은…"), rise(2)))
for k, (t, x) in enumerate((("읽은 토큰 20", 1120), ("쓴 토큰 44", 1400))):
    art.append(p(f"position:absolute;left:{x}px;top:640px;padding:8px 18px;border-radius:12px;background:#252C3A;border:3px solid #8FB3FF;"
                 f"font-family:{SANS};font-size:28px;font-weight:700;color:#DCE6FF;white-space:nowrap", e(t), rise(3) + DELAY(k * 120)))
d.cover(["파이썬에서", "모델 부르기"], ["터미널에서 치던 질문을", "프로그램이 보내요"], art,
        "1강에서는 터미널에 ollama run을 치고 답을 눈으로 읽었어요. 오늘은 그 일을 파이썬 프로그램이 해요. 오른쪽 위가 오늘 쓸 함수 ollama.chat이에요. 이 함수가 돌려준 답에서 글자를 꺼내고, 아래 파란 칸처럼 읽은 토큰 수와 쓴 토큰 수도 꺼내요. 숫자 20과 44는 오늘 첫 예제를 실제로 돌려 받은 값이에요. 프로그램이 답을 받을 수 있어야 메뉴 30개 소개도, 리뷰 정리도 자동으로 할 수 있어요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("goal", "1. 들어가기", "파이썬 파일 하나가 메뉴 세 개의 소개를 받아 와요")
rows = [("cmd", "uv run ask.py")] + out_rows(O("139-04"), "ai")
t = Term(96, 200, 1728, rows, fs=32, title="터미널", sid="goal")
o.append(t.html())
for k, menu in enumerate(("아메리카노", "바닐라 라떼", "레몬 에이드")):
    i = [j for j, (_, s) in enumerate(t.rows) if s == menu][0]
    o.append(t.mark(1, i, menu, Q))
    o.append(t.rows_band(2, i + 2, i + 2, A, 0.22))
    o.append(t.mark(3, i + 1, t.rows[i + 1][1], TOK, alpha=0.30))
o.append(caption(200 + t.h + 40, "1강에서는 질문마다 명령을 한 줄씩 쳤어요. 메뉴가 30개면 30번이에요. 오늘은 반복문이 대신 물어요.", 4))
d.save("goal", o, "오늘 끝에 만들 프로그램을 먼저 돌려 봤어요. 명령 한 줄에 메뉴 세 개의 한 줄 소개가 나왔어요. 주황색이 우리가 넣은 메뉴 이름, 청록색 줄이 모델이 쓴 소개예요. 파란 줄은 질문마다 읽은 토큰, 쓴 토큰, 걸린 시간이에요. 1강에서 터미널로 하던 일을 프로그램이 하니까, 메뉴가 30개여도 목록만 늘리면 돼요. 이 파일 ask.py는 6파트에서 한 줄씩 읽어요." + RUNN, part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "코드가 패키지를 부르면 패키지가 서버에 요청을 보내요")
NODES = [("ask.py", "우리가 쓰는 코드", Q, 96), ("ollama 패키지", "uv add ollama", GRAY, 552), ("Ollama 서버", "localhost:11434", TOK, 1008), ("모델", M[:8] + "…", A, 1464)]
for k, (h, s_, c, x) in enumerate(NODES):
    o.append(nbox(x, 290, 360, 220, h, c, s_, order=1, fs=38, mono=False, attrs=DELAY(k * 120)))
    if k < 3:
        o.append(arrow(x + 368, 365, x + 448, 365, Q, 2, 5, 16))
        o.append(arrow(x + 448, 435, x + 368, 435, A, 3, 5, 16))
o.append(label(552 - 48, 250, "messages", Q, 2, size=28))
o.append(label(1008 - 48, 250, "HTTP", Q, 2, size=28))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:590px;width:1728px;height:170px;box-sizing:border-box;border-radius:16px;border:4px solid {A};background:#FFFFFF;'
         f'display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 36px">'
         + p(f"flex:none;font-family:{MONO};font-size:40px;font-weight:700;color:{A}", "ChatResponse")
         + p(f"font-size:36px;color:{INK};white-space:nowrap", f'답 글자 · <span style="color:{TOK};font-weight:700">읽은 토큰 · 쓴 토큰</span> · <span style="color:{TIME};font-weight:700">걸린 시간</span>') + '</div>')
o.append(caption(830, "서버와 모델은 1강에서 켜고 받은 그대로예요. 오늘 새로 넣는 것은 가운데 패키지 하나예요.", 4))
d.save("big", o, "오늘의 큰 그림이에요. 우리가 쓰는 코드 ask.py가 ollama 패키지의 함수를 불러요. 패키지는 질문을 1강에서 curl로 보냈던 것과 같은 HTTP 요청으로 바꿔서 Ollama 서버에 보내요. 서버는 모델에게 답을 쓰게 하고, 패키지는 돌아온 JSON을 ChatResponse라는 파이썬 객체로 바꿔 돌려줘요. 그 객체 안에 답 글자, 토큰 수, 시간이 들어 있어요. 주황 화살표가 가는 길, 청록 화살표가 돌아오는 길이에요. 서버와 모델은 1강 그대로라서 오늘 설치할 것은 패키지 하나뿐이에요.")

o = d.page("first", "1. 들어가기", "ollama.chat()에 모델 이름과 질문을 넘겨요")
c = Code(96, 200, 1728, MAIN, title="main.py", fs=28, sid="first", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(1, c.find("ollama.chat("), "ollama.chat", A))
o.append(c.under(2, c.find("model=MODEL"), "model=MODEL", TOK))
o.append(c.mark(2, c.find('"content"'), "라떼를 한 문장으로 소개해 주세요.", Q))
o.append(c.under(3, c.find("print("), "response.message.content", A))
ty = 200 + c.h + 30
t = Term(96, ty, 1728, [("cmd", "uv run main.py")] + out_rows(O("139-02"), "ai"), fs=26, title="터미널", sid="first")
o.append(f'<div{rise(4)}>' + t.html() + '</div>')
d.save("first", o, "첫 예제는 열 줄이에요. import ollama로 패키지를 불러오고, ollama.chat에 model과 messages를 넘겨요. model은 1강에서 받은 모델 이름 그대로예요. messages 안의 content가 질문이에요. 돌려받은 response에서 답 글자는 response.message.content에 있어요. uv run main.py로 실행하면 4초쯤 뒤에 라떼 소개 한 문장이 찍혀요. 터미널에 ollama run을 치던 것과 같은 일을 프로그램이 한 거예요. 오늘은 이 열 줄을 한 칸씩 뜯어봐요." + RUNN)

# =====================================================================================================================
# part 2: 준비
# =====================================================================================================================
inst = O("139-01").split("\n")
rows = [("cmd", "uv init --no-package llm-cafe"), ("out", inst[0]), ("cmd", "cd llm-cafe"), ("cmd", "uv add ollama")] + out_rows("\n".join(inst[1:]), keep=(1, 13))
o = d.page("install", "2. 준비", "uv add ollama로 프로젝트에 패키지를 넣어요")
fs = fit_fs(rows, 1728, 22)
t = Term(96, 200, 1728, rows, fs=fs, title="터미널", sid="install")
o.append(t.html())
o.append(t.mark(1, t.find("uv add"), "uv add ollama", Q))
o.append(t.mark(2, t.find("+ ollama=="), "+ ollama==0.6.5", A))
o.append(t.tag(2, t.find("+ ollama=="), "오늘 쓰는 패키지", A, size=22))
o.append(t.mark(3, t.find("+ pydantic=="), "+ pydantic==2.14.4", GRAY))
o.append(t.tag(3, t.find("+ pydantic=="), "같이 들어온 패키지, 5강에서 직접 써요", GRAY, size=22))
o.append(why("uv add로 넣으면 pyproject.toml에 적혀서 다른 컴퓨터에서도 같은 판을 받아요", 4))
d.save("install", o, "터미널과 Git 10강에서 배운 uv로 연습 프로젝트를 만들어요. uv init --no-package로 llm-cafe 폴더를 만들고 들어가서 uv add ollama를 쳐요. 12개가 설치되는데, 우리가 부탁한 건 ollama 하나예요. 나머지는 ollama가 쓰는 패키지예요. httpx는 HTTP 요청을 보내고, pydantic은 받은 JSON을 파이썬 객체로 바꿔요. pydantic은 5강에서 우리가 직접 써요. 이 버전 번호들은 pyproject.toml과 uv.lock에 적혀서 친구 컴퓨터에서도 같은 판이 깔려요. 가운데 다섯 줄은 줄여서 보여 줬어요." + RUNN.replace("ollama 파이썬 패키지 0.6.5와 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M으로 실제로 받은 결과예요. 같은 모델이라도 컴퓨터에 따라 답 글자는 조금 달라요.", "uv로 실제로 설치한 결과예요. 받는 시간과 버전은 그날그날 조금 달라요."), part=("p2", "준비"))

o = d.page("server", "2. 준비", "패키지는 localhost:11434의 서버에 요청을 보내요")
t = Term(96, 200, 1000, [("cmd", "curl http://localhost:11434"), ("ok", O("139-07"))], fs=40, title="터미널", sid="server")
o.append(t.html())
o.append(t.mark(1, 0, "11434", TOK))
o.append(t.box(2, 1, "Ollama is running", GR))
o.append(tag(1136, t.y(1), "이 줄이 나오면 서버가 켜져 있어요", GR, 2))
gy = 200 + t.h + 80
o.append(nbox(96, gy, 680, 170, "1강 curl", GRAY, "curl -s http://localhost:11434/api/chat", order=3, fs=38, mono=False))
o.append(nbox(96, gy + 210, 680, 170, "2강 ollama.chat()", Q, "주소를 안 적으면 localhost:11434", order=4, fs=38, mono=False))
o.append(arrow(784, gy + 85, 1136, gy + 175, GRAY, 3, 5, 16))
o.append(arrow(784, gy + 295, 1136, gy + 205, Q, 4, 5, 16))
o.append(nbox(1144, gy + 105, 680, 170, "Ollama 서버", TOK, "POST /api/chat", order=3, fs=38, mono=False))
d.save("server", o, "ollama 패키지는 따로 주소를 적지 않으면 내 컴퓨터의 11434번 포트로 요청을 보내요. 1강에서 curl로 보낸 바로 그 서버예요. 서버가 켜져 있는지는 curl로 주소만 열어 보면 알 수 있어요. Ollama is running 한 줄이 오면 켜진 거예요. 아래 그림처럼 1강의 curl과 오늘의 ollama.chat은 같은 주소 /api/chat에 요청을 보내요. 사람이 JSON을 쓰던 일을 패키지가 대신할 뿐이에요. 서버가 꺼졌을 때 파이썬에서 무슨 일이 생기는지는 6파트에서 봐요. 아래 그림은 흐름을 보여 주려고 그렸어요." + " 출력은 Ollama 0.40.25 서버에 실제로 보내 받은 결과예요.")

# =====================================================================================================================
# part 3: messages
# =====================================================================================================================
CALL = 'response = ollama.chat(\n    model=MODEL,\n    messages=[\n        {"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."},\n    ],\n)'
o = d.page("messages", "3. messages", "messages는 역할과 내용을 담은 딕셔너리의 리스트예요")
c = Code(96, 230, 1728, CALL, title="main.py (줄을 나눠 적었어요)", fs=40, sid="messages")
o.append(c.html())
ln = c.find('"role"')
o.append(c.box(1, c.find("messages=["), "[", lt(Q), pad=4))
o.append(c.tag(1, c.find("messages=["), "[ ] 리스트: 말을 여러 개 담아요", Q, size=30))
o.append(c.box(2, ln, '{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}', lt(TOK), pad=4))
o.append(c.mark(3, ln, '"role": "user"', SET))
o.append(c.mark(4, ln, '"content": "라떼를 한 문장으로 소개해 주세요."', Q))
ly = 230 + c.h + 50
o.append(p(f"position:absolute;left:96px;top:{ly}px;width:1728px;font-size:34px;font-weight:700;line-height:1.5;color:{INK};white-space:nowrap",
           f'<span style="color:{TOK}">{{ }} 딕셔너리 하나</span>가 말 하나예요.  '
           f'<span style="color:{SET}">role</span>은 누가 한 말인지,  <span style="color:{Q}">content</span>는 그 말의 글자예요.', rise(5)))
d.save("messages", o, "첫 예제의 messages를 줄을 나눠 다시 적었어요. 뜻은 같아요. 바깥의 대괄호는 리스트예요. 파이썬 프로그래밍 4강에서 본 딕셔너리 리스트와 같은 모양이에요. 리스트 안의 중괄호 하나가 말 하나예요. role은 누가 한 말인지, content는 그 말의 글자예요. 지금은 사람이 한 말 하나뿐이라 role이 user예요. 말이 하나인데 왜 굳이 리스트일까요? 다음 장에서 그 까닭을 봐요.", part=("p3", "messages"))

o = d.page("roles", "3. messages", "리스트라서 3강에서 모델의 답과 규칙을 더 담아요")
CARDS = [("system", "규칙: 우리 카페 메뉴로만 답해요", GRAY, "3강"), ("user", "라떼 두 잔 주세요.", Q, "오늘"), ("assistant", "라떼 두 잔이에요. 9,000원이에요.", A, "3강"),
         ("user", "제 이름이 뭐였죠?", Q, "3강")]
for k, (role, txt, col, when) in enumerate(CARDS):
    y = 210 + k * 165
    od = 1 if when == "오늘" else 2 + (0 if k == 0 else k - 1)
    o.append(f'<div{rise(od)} style="position:absolute;left:300px;top:{y}px;width:1524px;height:138px;box-sizing:border-box;border-radius:16px;'
             f'background:#FFFFFF;border:{4 if when == "오늘" else 2}px solid {col};display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 {34 if when == "오늘" else 36}px">'
             + p(f"width:240px;flex:none;font-family:{MONO};font-size:36px;font-weight:700;color:{col}", e(role))
             + p(f"font-size:36px;color:{INK};white-space:nowrap", e(txt)) + '</div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 46}px;width:170px;font-size:32px;font-weight:700;color:{Q if when == '오늘' else GRAY};white-space:nowrap", when, fade(od)))
o.append(caption(890, "서버는 이 리스트를 통째로 읽고 다음 말을 써요. 리스트가 길어지면 읽는 토큰도 늘어요.", 5))
d.save("roles", o, "messages가 리스트인 까닭이에요. 오늘은 user 한 칸만 보내지만, 3강에서는 이 리스트에 칸을 더 쌓아요. system은 대화 내내 지킬 규칙, assistant는 모델이 앞에서 한 답이에요. 서버는 리스트 전체를 한 번에 읽고 그다음 말을 써요. 그래서 앞의 대화를 기억하는 것처럼 보이게 하려면 우리 코드가 앞의 말을 리스트에 넣어 다시 보내야 해요. 3강이라고 적힌 칸의 문장은 3강 예제를 미리 보여 주려고 옮긴 그림이에요. 오늘은 두 번째에 있는 굵은 주황 칸 하나만 써요.")

# =====================================================================================================================
# part 4: 응답 꺼내기
# =====================================================================================================================
o = d.page("whole", "4. 응답 꺼내기", "print(response)로 찍으면 답 말고도 많은 값이 와요")
t = Term(96, 200, 1728, [("cmd", "uv run main.py")] + out_rows("\n".join(wordwrap(O("139-08"), 36, 1728))), fs=36, title="터미널 · main.py의 마지막 줄을 print(response)로 바꿈", sid="whole")
o.append(t.html())
o.append(t.mark(1, None, "content='라떼는", A))
o.append(t.mark(2, None, "prompt_eval_count=20", TOK))
o.append(t.mark(2, None, "eval_count=53", TOK))
o.append(t.mark(3, None, "total_duration=23362810980", TIME))
o.append(t.mark(4, None, "done_reason='stop'", SET))
o.append(caption(200 + t.h + 50, "한 줄로 길게 찍혀요. 필요한 값은 점(.)과 이름으로 하나씩 꺼내요.", 5))
o.append(p(f"position:absolute;left:96px;top:{200 + t.h + 120}px;width:1728px;font-size:28px;color:{GRAY}", "다 봤으면 마지막 줄을 print(response.message.content)로 되돌려요."))
d.save("whole", o, "마지막 줄을 print(response)로 바꿔서 돌려받은 객체를 통째로 찍었어요. 청록색 content가 답 글자이고, message라는 칸 안에 들어 있어요. 파란색 prompt_eval_count는 읽은 토큰, eval_count는 쓴 토큰이에요. total_duration은 걸린 시간이에요. 23362810980은 23초를 나노초로 적은 거예요. 이 실행은 다른 작업과 서버를 같이 써서 평소보다 오래 걸렸어요. done_reason의 stop은 모델이 스스로 답을 끝냈다는 뜻이고, 5파트에서 다른 값을 봐요. 1강의 curl에서 받은 JSON과 같은 칸들이에요. 실제로는 한 줄인데 읽기 좋게 칸 사이에서 줄을 나눴어요." + RUNN, part=("p4", "응답 꺼내기"))

PEEK = MAIN.replace("print(response.message.content)", 'print(response.prompt_eval_count, response.eval_count)\nprint(response.total_duration / 1_000_000_000, "초")')
o = d.page("fields", "4. 응답 꺼내기", "읽은 토큰, 쓴 토큰, 걸린 시간을 이름으로 꺼내요")
c = Code(96, 200, 1728, PEEK, title="peek.py · 새 파일", fs=26, sid="fields", path="~/llm-cafe")
o.append(c.html())
i1, i2 = c.find("prompt_eval_count"), c.find("total_duration")
o.append(c.under(1, i1, "response.prompt_eval_count", TOK))
o.append(c.under(1, i1, "response.eval_count", TOK))
o.append(c.mark(2, i2, "/ 1_000_000_000", TIME))
ty = 200 + c.h + 30
t = Term(96, ty, 720, [("cmd", "uv run peek.py")] + out_rows(O("139-03")), fs=30, title="터미널", sid="fields")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.mark(1, 1, "20", TOK))
o.append(t.mark(1, 1, "44", TOK))
o.append(tag(856, t.y(1), "읽은 토큰 20, 쓴 토큰 44", TOK, 1))
o.append(t.mark(2, 2, "4.497061318", TIME))
o.append(tag(856, t.y(2), "나노초를 10억으로 나누면 초예요", TIME, 2))
d.save("fields", o, "main.py를 복사해 새 파일 peek.py를 만들고 마지막 줄만 두 줄로 바꿨어요. 응답 객체의 칸은 response 뒤에 점을 찍고 이름을 적어서 꺼내요. prompt_eval_count는 읽은 토큰 20개, eval_count는 쓴 토큰 44개예요. 1강의 --verbose가 보여 준 숫자와 같은 값이에요. total_duration은 나노초 단위라 10억으로 나누면 초가 돼요. 1_000_000_000의 밑줄은 파이썬이 무시하는 자리 표시라 0의 개수를 세기 쉬워요. 이 질문은 4.5초 걸렸어요. 같은 색끼리 코드와 출력이 짝이에요." + RUNN)

o = d.page("attr", "4. 응답 꺼내기", "답 글자는 response 바로 아래가 아니라 message 안에 있어요")
ATT = "print(response.content)"
c = Code(96, 200, 1728, MAIN.replace("print(response.message.content)", ATT), title="attr.py · 새 파일", fs=22, sid="attr", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(1, c.find(ATT), "response.content", ERR))
ty = 200 + c.h + 30
tb = O("139-14").split("\n")
rows = [("cmd", "uv run attr.py")] + out_rows("\n".join(tb[:4] + [f"… (pydantic 안의 {len(tb) - 5}줄 줄였어요)"] + tb[-1:]))
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 22), title="터미널", sid="attr")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.box(2, len(t.rows) - 1, "has no attribute 'content'", ERR))
o.append(c.tag(3, c.find(ATT), "고치기: response.message.content", A))
d.save("attr", o, "처음 쓰면 자주 하는 실수예요. 답 글자를 response.content로 꺼내면 AttributeError가 나요. ChatResponse 객체에 content라는 칸이 없다는 뜻이에요. 앞 장에서 본 것처럼 content는 message라는 칸 안에 있어요. 그래서 response.message.content로 두 번 들어가야 해요. 토큰 수와 시간은 response 바로 아래에 있고, 답 글자만 message 안에 있다고 기억해 두면 돼요. attr.py는 main.py를 복사해 마지막 줄만 바꾼 새 파일이에요. 가운데 pydantic 안의 두 줄은 줄였어요." + RUNN)

# =====================================================================================================================
# part 5: options
# =====================================================================================================================
TEMPS = ('import ollama\n\nMODEL = "qwen3:4b-instruct-2507-q4_K_M"\n\nfor temperature in (0, 1):\n    for i in range(3):\n        response = ollama.chat(\n'
         '            model=MODEL,\n            messages=[{"role": "user", "content": "새 메뉴 이름을 하나만 지어 주세요. 이름만 답하세요."}],\n'
         '            options={"temperature": temperature},\n        )\n        print(temperature, response.message.content)')
o = d.page("temps", "5. options", "options 딕셔너리에 temperature를 적어요")
c = Code(96, 200, 1330, TEMPS, title="temps.py · 새 파일", fs=22, sid="temps", path="~/llm-cafe", lh=1.8)
o.append(c.html())
o.append(c.mark(1, c.find("options="), 'options={"temperature": temperature}', SET))
o.append(c.under(1, c.find("for temperature"), "(0, 1)", SET))
t = Term(1454, 200, 370, [("cmd", "uv run temps.py")] + out_rows(O("139-10"), "ai"), fs=26, title="터미널", sid="temps", lh=(c.h - 86) / 7 / 26)
o.append(t.html())
o.append(t.rows_band(2, 1, 3, A, 0.22))
o.append(t.tag(2, 2, "같아요", A))
o.append(t.rows_band(3, 4, 6, SET, 0.25))
o.append(t.tag(3, 5, "달라요", SET))
o.append(caption(200 + c.h + 40, "1강에서 curl의 \"options\"에 적던 값을 파이썬 딕셔너리로 그대로 넘겨요.", 4))
d.save("temps", o, "1강에서 curl로 보낼 때 options 안에 temperature를 적었어요. 파이썬에서는 ollama.chat에 options라는 딕셔너리로 넘겨요. 새 파일 temps.py를 만들어 이렇게 적어요. 이 코드는 같은 질문을 temperature 0으로 세 번, 1로 세 번 보내요. 0으로는 세 번 다 바람의 향기예요. 늘 제일 높은 후보만 고르니까요. 1로는 바이트소스, 바람의 조각, 바람의 빛으로 매번 달라요. seed도 같은 딕셔너리에 \"seed\": 7처럼 적어요. 3강부터 예제는 temperature 0과 seed 7로 고정해서, 다시 돌려도 같은 답이 나오게 해요." + RUNN, part=("p5", "options"))

SHORT = MAIN.replace('    messages=[{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}],\n',
                     '    messages=[{"role": "user", "content": "라떼를 한 문장으로 소개해 주세요."}],\n    options={"temperature": 0, "num_predict": 10},\n')
SHORT = SHORT.replace("print(response.message.content)", "print(response.message.content)\nprint(response.eval_count, response.done_reason)")
o = d.page("num_predict", "5. options", "num_predict는 쓸 토큰 수의 끝을 정해요")
c = Code(96, 200, 1728, SHORT, title="short.py · 새 파일", fs=26, sid="num_predict", path="~/llm-cafe")
o.append(c.html())
o.append(c.mark(1, c.find("num_predict"), '"num_predict": 10', SET))
ty = 200 + c.h + 30
t = Term(96, ty, 900, [("cmd", "uv run short.py")] + out_rows(O("139-09"), "ai"), fs=30, title="터미널", sid="num_predict")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.ring(3, 1, "우유와", ERR))
o.append(t.mark(4, 2, "10", TOK))
o.append(t.mark(4, 2, "length", SET))
o.append(tag(1036, t.y(2), "길이 제한에 걸려 멈췄어요 (끝까지 쓰면 stop)", SET, 4))
d.save("num_predict", o, "options에는 num_predict도 적을 수 있어요. 모델이 쓸 토큰 수의 끝이에요. 새 파일 short.py에 main.py를 복사하고 options 줄을 더했어요. 10으로 두면 라떼는 따뜻한 우유와에서 문장 중간에 끊겨요. eval_count는 딱 10이고, done_reason이 length예요. 길이 제한 때문에 멈췄다는 뜻이에요. 앞 장에서 제한 없이 받은 답은 stop이었어요. 답이 끝없이 길어지는 것을 막을 때 쓰는데, 너무 작게 두면 이렇게 답이 잘려요. done_reason이 length면 값을 늘리거나 질문에서 짧게 써 달라고 해요." + RUNN)

# =====================================================================================================================
# part 6: 함수와 오류
# =====================================================================================================================
fn = ASK.split("\n\n\n")[1]
o = d.page("askfn", "6. 함수와 오류", "ask()는 묻고, 오류를 잡고, 답 글자만 돌려줘요")
c = Code(96, 200, 1728, fn, title="ask.py · 가운데 함수", fs=24, sid="askfn", path="~/llm-cafe")
o.append(c.html())
o.append(c.lsp(1, c.find("def ask"), 1))
o.append(c.lsp(2, c.find("try:"), 6))
o.append(c.lsp(3, c.find("except ConnectionError"), 4))
o.append(c.lsp(4, c.find("seconds ="), 3))
o.append(lspot_off(5))
o.append(c.tag(5, c.find("except ConnectionError"), "서버가 꺼졌을 때", ERR))
o.append(c.tag(5, c.find("except ollama.ResponseError"), "모델 이름이 틀렸을 때", ERR))
o.append(p(f"position:absolute;left:96px;top:{c.top + c.h + 20}px;width:1728px;font-size:28px;color:{GRAY}", "함수 위의 import와 MODEL, 아래의 반복문까지 담은 전체 코드는 README 실습 4에 있어요."))
o.append(why("함수로 묶으면 메뉴가 30개여도 반복문 안에서 ask() 한 줄로 물어요", 5))
d.save("askfn", o, "들어가기에서 본 ask.py의 함수예요. 한 줄씩 짚어 갈게요. 질문과 temperature를 받고 글자를 돌려준다고 타입 힌트로 적었어요. try 안에서 ollama.chat을 불러요. 서버가 꺼져 있으면 ConnectionError, 모델 이름이 틀리면 ollama.ResponseError가 나요. FastAPI 1강의 try except로 둘을 잡아 안내 문장을 돌려줘요. 그래서 프로그램이 멈추지 않고 다음 메뉴로 넘어가요. 잘 받았으면 토큰 수와 초를 한 줄 찍고 답 글자만 돌려줘요. 다음 장부터 두 except가 실제로 일하는 모습을 봐요.", part=("p6", "함수와 오류"))

o = d.page("e_model", "6. 함수와 오류", "모델 이름이 틀리면 ResponseError를 잡아 안내해요")
c = Code(96, 200, 1728, 'MODEL = "qwen9:4b"', title="ask.py · 3번째 줄만 바꿈", fs=30, sid="e_model")
o.append(c.html())
o.append(c.mark(1, 0, "qwen9:4b", ERR))
ty = 200 + c.h + 30
t = Term(96, ty, 1728, [("cmd", "uv run ask.py")] + out_rows(O("139-05"), "out", err_words=()), fs=24, title="터미널", sid="e_model")
o.append(t.html())
o.append(t.mark(2, 2, "model 'qwen9:4b' not found", ERR))
ry = ty + t.h + 30
raw = O("139-06").strip("`")
t2 = Term(96, ry, 1728, [("cmd", "uv run main.py")] + out_rows(raw), fs=fit_fs([("out", raw)], 1728, 22), title="터미널 · try가 없는 main.py도 이름을 바꿔 실행", sid="e_model")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.box(4, 1, "(status code: 404)", ERR))
d.save("e_model", o, "MODEL을 qwen9:4b처럼 없는 이름으로 바꿔 돌렸어요. 서버는 켜져 있으니 요청은 갔고, 서버가 그런 모델이 없다고 404로 답했어요. ollama 패키지는 이 답을 ollama.ResponseError로 바꿔서 던지고, ask가 except로 잡아 error.error의 문장을 안내에 붙였어요. 세 메뉴 모두 같은 안내가 나오고 프로그램은 끝까지 돌아요. 아래는 try가 없는 main.py의 이름도 바꿔 실행했을 때 마지막 줄이에요. ResponseError의 전체 이름과 404가 보여요. 1강의 file does not exist와 같은 원인이니 ollama list로 이름을 확인해요. 확인했으면 ask.py와 main.py의 MODEL을 원래 이름으로 되돌리고 다음 장으로 가요." + RUNN)

o = d.page("e_server", "6. 함수와 오류", "서버가 꺼져 있으면 ConnectionError가 나요")
r1 = [("cmd", "uv run main.py   # try가 없는 첫 예제")] + out_rows(O("139-12"))
r1 = [(("dim" if s == "…" else k), s) for k, s in r1]
fs = fit_fs(r1, 1728, 24)
t1 = Term(96, 200, 1728, r1, fs=fs, title="터미널 · 서버를 끈 뒤", sid="e_server")
o.append(t1.html())
o.append(t1.box(1, t1.find("ConnectionError"), "ConnectionError", ERR))
r2 = [("cmd", "uv run ask.py")] + out_rows(O("139-11"), "out", err_words=())
t2 = Term(96, 200 + t1.h + 30, 1728, r2, fs=30, title="터미널 · 서버를 끈 뒤", sid="e_server")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, 2, t2.rows[2][1], A))
o.append(t2.tag(3, 2, "except가 잡아 안내", A))
d.save("e_server", o, "이번에는 서버가 꺼졌을 때예요. 위는 try가 없는 첫 예제예요. Failed to connect to Ollama라는 ConnectionError로 프로그램이 멈춰요. 가운데 줄임표는 파이썬이 찍은 긴 호출 경로를 줄인 거예요. 아래는 ask.py예요. 같은 상황인데 except ConnectionError가 잡아서 안내 문장을 찍고, 세 메뉴를 모두 돌고 끝나요. 고치는 방법은 1강과 같아요. macOS는 brew services start ollama, Windows는 시작 메뉴에서 Ollama를 켜요. 이 화면은 서버를 끄는 대신 아무도 없는 주소 localhost:11999로 보내게 해서 받은 실제 메시지예요." + RUNN)

o = d.page("e_module", "6. 함수와 오류", "python3로 실행하면 ollama 패키지를 못 찾아요")
t = Term(96, 200, 1728, [("cmd", "python3 main.py")] + out_rows(O("139-13")), fs=38, title="터미널 · ~/llm-cafe", sid="e_module")
o.append(t.html())
o.append(t.box(1, t.find("ModuleNotFoundError"), "No module named 'ollama'", ERR))
t2 = Term(96, 200 + t.h + 50, 1728, [("cmd", "uv run main.py"), ("ai", O("139-02"))], fs=31, title="터미널 · 고친 뒤", sid="e_module")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, 0, "uv run", GR))
o.append(t2.tag(3, 0, ".venv의 파이썬과 패키지로 실행해요", GR))
d.save("e_module", o, "패키지를 넣었는데 ModuleNotFoundError가 나는 일이 있어요. python3 main.py로 실행하면 컴퓨터에 원래 깔린 파이썬이 돌아요. uv add ollama는 프로젝트 폴더의 .venv에만 패키지를 넣었으니 그 파이썬은 ollama를 몰라요. uv run main.py로 실행하면 .venv의 파이썬으로 돌아서 바로 답이 나와요. 다른 폴더에서 uv run을 쳐도 같은 오류가 나니, 터미널 위치가 llm-cafe인지도 확인해요. 터미널과 Git 10강에서 본 것과 같은 상황이에요." + RUNN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
CURL = '''curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "새 메뉴 이름을 하나만 지어 주세요."}],
  "stream": false,
  "options": {"temperature": 0, "seed": 7}
}\''''
PYEQ = '''ollama.chat(
    model="qwen3:4b-instruct-2507-q4_K_M",
    messages=[{"role": "user", "content": "새 메뉴 이름을 하나만 지어 주세요."}],

    options={"temperature": 0, "seed": 7},
)'''
o = d.page("curl_py", "7. 실제 상황", "1강의 curl 요청과 ollama.chat()은 칸이 하나하나 맞아요")
c1 = Code(96, 200, 1728, CURL, title="1강 · curl", lang="sh", fs=28, sid="curl_py")
c2 = Code(96, 200 + c1.h + 40, 1728, PYEQ, title="2강 · 파이썬", fs=28, sid="curl_py")
o += [c1.html(), f'<div{rise(1)}>' + c2.html() + '</div>']
for k, (a_, b_, col) in enumerate((('"model"', "model=", TOK), ('"messages"', "messages=", Q), ('"options"', "options=", SET))):
    o.append(c1.mark(2 + k, c1.find(a_), a_, col))
    o.append(c2.mark(2 + k, c2.find(b_), b_, col))
o.append(c1.mark(5, c1.find('"stream"'), '"stream": false', GRAY))
o.append(c2.tag(5, 3, '"stream": false는 패키지가 기본으로 넣어요', GRAY, gap=tw("    ", 28)))
d.save("curl_py", o, "1강에서 curl로 보낸 요청과 오늘의 파이썬 코드를 위아래로 놓았어요. 같은 색끼리 짝이에요. JSON의 \"model\"은 model=, \"messages\"는 messages=, \"options\"는 options=가 돼요. 값은 글자 하나 다르지 않아요. stream false는 답을 한 번에 받겠다는 뜻인데, ollama.chat은 따로 적지 않으면 한 번에 받아요. 따옴표와 중괄호를 손으로 맞추던 일을 패키지가 해 주니 오타가 줄어요. 파이썬 쪽 빈 줄은 짝을 맞추려고 띄운 거예요. 실행은 하지 않은 비교 그림이에요.", part=("p7", "실제 상황"))

rec = O("139-04").split("\n\n")
RR = []
for blk in rec:
    ls_ = blk.strip().split("\n")
    nums = ls_[1].strip("[]").replace("읽은 토큰 ", "").replace("쓴 토큰 ", "").replace("초", "").split(" · ")
    RR.append([ls_[0], nums[0], nums[1], nums[2]])
tot = [sum(int(r[1]) for r in RR), sum(int(r[2]) for r in RR), round(sum(float(r[3]) for r in RR), 1)]
o = d.page("receipt", "7. 실제 상황", "메뉴 세 개에 읽은 토큰 121개, 쓴 토큰 58개를 썼어요")
cols_ = {(i, 1): TOK for i in range(3)} | {(i, 2): TOK for i in range(3)}
o.append(table(96, 210, 1728, [("메뉴", 640), ("읽은 토큰", 360), ("쓴 토큰", 360), ("걸린 시간 (초)", 368)], RR, fs=36, rowh=118, colors=cols_, mono_cols=(1, 2, 3), attrs=STAGGER(1, 90)))
ty = 210 + table_h(RR, 118)
o.append(f'<div style="position:absolute;left:96px;top:{ty}px;width:1728px;height:110px;display:flex;flex-direction:row;align-items:center;border-top:4px solid {INK}">'
         + p(f"width:640px;flex:none;font-size:34px;font-weight:900;color:{INK}", "합계")
         + p(f"width:360px;flex:none;font-family:{MONO};font-size:40px;font-weight:700;color:{TOK}", str(tot[0]), COUNT(2))
         + p(f"width:360px;flex:none;font-family:{MONO};font-size:40px;font-weight:700;color:{TOK}", str(tot[1]), COUNT(2))
         + p(f"flex:1;font-family:{MONO};font-size:40px;font-weight:700;color:{TIME}", str(tot[2]), fade(2)) + '</div>')
o.append(caption(ty + 165, "클라우드 API는 이 두 숫자에 값을 매겨 돈을 받아요. ask()가 찍는 한 줄이 그대로 영수증이 돼요.", 3))
d.save("receipt", o, "ask.py가 메뉴마다 찍은 숫자를 표로 옮기고 더했어요. 세 번 물으면서 모델은 121토큰을 읽고 58토큰을 썼어요. 7.3초가 걸렸어요. 1강에서 본 것처럼 질문 앞뒤에 대화 표시가 붙어서, 짧은 질문도 40토큰쯤 읽어요. 메뉴가 30개면 대략 열 배예요. 지금은 내 컴퓨터라 돈이 들지 않지만, 클라우드 모델은 읽은 토큰과 쓴 토큰 수로 요금을 매겨요. 그래서 실제 서비스에서는 이 숫자를 질문마다 모아 둬요. 표의 숫자는 들어가기 장과 같은 실행에서 옮겼어요." + RUNN)

o = d.page("cloud", "7. 실제 상황", "클라우드 API는 칸 이름이 조금 다르고 키가 하나 더 필요해요")
rows_ = [["패키지", "uv add ollama", "회사마다 공식 SDK"], ["주소", "localhost:11434", "회사 서버"], ["키", "필요 없어요", "환경 변수(.env)에 두고 Git에 올리지 않아요"],
         ["돈", "전기와 내 컴퓨터", "읽은 토큰과 쓴 토큰 수만큼"], ["질문 모양", 'messages=[{"role": …, "content": …}]', "생각은 같고, 칸 이름은 회사마다 달라요"]]
o.append(table(96, 210, 1728, [("", 300), ("Ollama (이 과목)", 640), ("클라우드 API (읽기만)", 788)], rows_, fs=30, rowh=110, colors={(2, 2): ERR, (4, 2): A}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 110) + 40, "키는 비밀번호와 같아서 코드에 적지 않아요. 이 과목은 키 없이 Ollama로 실습해요.", 2))
d.save("cloud", o, "회사에서는 Claude나 GPT 같은 클라우드 모델을 API로 많이 불러요. 표는 읽기만 하는 참고예요. 패키지는 회사마다 공식 SDK를 쓰고 주소는 그 회사 서버예요. 가장 큰 차이는 API 키예요. 누가 부르는지 알아보는 비밀번호라서, 코드에 적으면 Git에 올라가 남이 쓸 수 있어요. 그래서 .env 파일이나 환경 변수에 두고 .gitignore로 막아요. 돈은 앞 장의 토큰 수만큼 나가요. 누가 한 말인지와 내용을 담아 보내는 생각은 같아요. 다만 칸 이름과 꼭 넣을 값은 회사마다 달라요. OpenAI의 Responses API는 messages 대신 input에 넣고, Claude는 max_tokens를 꼭 넣고 규칙은 system 칸에 따로 적어요. 그 회사 문서의 첫 예제부터 보고 옮겨요. 2026년 12월 22일에 문서로 확인한 내용이에요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ConnectionError: Failed to connect to Ollama.", "Ollama 서버가 꺼져 있어요", "1강처럼 서버를 켜고 curl localhost:11434로 확인"],
           ["ollama._types.ResponseError: model 'qwen9:4b' not found (status code: 404)", "받지 않은 모델 이름이에요", "ollama list로 이름을 보고 MODEL을 고쳐요"],
           ["ModuleNotFoundError: No module named 'ollama'", "uv add를 안 했거나 python3로 실행했어요", "uv add ollama 뒤 uv run main.py"],
           ["AttributeError: 'ChatResponse' object has no attribute 'content'", "response.content로 꺼냈어요", "response.message.content"],
           ["답이 문장 중간에 끊겨요", "num_predict가 작아서 done_reason이 length예요", "num_predict를 늘리거나 빼요"]],
          "오늘 만난 오류를 한 표에 모았어요. 위 네 줄은 실제 오류 메시지라 터미널의 마지막 줄을 보고 찾으면 돼요. 마지막 줄은 오류가 아니라 증상이에요. done_reason을 찍어 보면 원인을 바로 알 수 있어요.",
          cols=(("메시지·증상", 760), ("원인", 480), ("해결", 488)), fs=22, rowh=104)
d.recap([("질문 하나를 보내요", "ollama.chat()", 'ollama.chat(model=MODEL, messages=[...])', A),
         ("말 하나를 담아요", "messages", '{"role": "user", "content": "질문"}', Q),
         ("답 글자를 꺼내요", ".message.content", "response.message.content", A),
         ("토큰 수를 봐요", "eval_count", "response.prompt_eval_count, response.eval_count", TOK),
         ("고르는 방법, 길이", "options", '{"temperature": 0, "seed": 7, "num_predict": 100}', SET),
         ("오류를 잡아요", "except", "except ConnectionError / ollama.ResponseError", ERR)],
        "다음 강의에서는 messages에 assistant와 system을 쌓아서 앞의 대화를 이어 가요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 질문은 ollama.chat에 model과 messages를 넘겨 보내요. messages의 한 칸은 role과 content를 담은 딕셔너리예요. 답 글자는 response.message.content, 토큰 수는 prompt_eval_count와 eval_count예요. temperature, seed, num_predict는 options 딕셔너리에 적어요. 서버가 꺼졌거나 모델 이름이 틀렸을 때는 except로 잡아 안내해요. 다음 강의에서는 이 messages 리스트에 말을 쌓아서 대화를 이어 가요.")
d.cheatsheet("파이썬에서 모델을 부르는 코드",
             ("코드", A, [("ollama.chat()", "질문을 보내고 응답을 받아요"), ("messages", "role과 content 딕셔너리의 리스트"), (".message.content", "답 글자"),
                         (".prompt_eval_count", "읽은 토큰 수"), (".eval_count", "쓴 토큰 수"), (".total_duration", "걸린 시간, 나노초")]),
             ("options와 오류", SET, [("temperature", "0이면 늘 1등 후보"), ("seed", "같은 seed면 같은 순서로 골라요"), ("num_predict", "쓸 토큰 수의 끝, 넘으면 length"),
                                   ("ConnectionError", "서버가 꺼져 있어요"), ("ResponseError", "모델 이름이 틀렸어요"), ("uv run 파일", ".venv의 패키지로 실행")]),
             "왼쪽은 응답을 받고 꺼내는 코드, 오른쪽은 options의 값과 오늘 잡은 오류예요. 다음 강의부터 모든 예제가 이 코드 위에 쌓여요.", kw=(330, 330))

PARTS = [("Lightbulb", Q, "들어가기", "goal", "first"), ("Code", GR, "준비", "install", "server"), ("Chat", Q, "messages", "messages", "roles"),
         ("Search", TOK, "응답 꺼내기", "whole", "attr"), ("Settings", SET, "options", "temps", "num_predict"), ("Warning", ERR, "함수와 오류", "askfn", "e_module"),
         ("Star", A, "실제 상황", "curl_py", "cloud")]
WANT = ["cover", "toc", "goal", "big", "first", "install", "server", "messages", "roles", "whole", "fields", "attr", "temps", "num_predict",
        "askfn", "e_model", "e_server", "e_module", "curl_py", "receipt", "cloud", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 오늘 만들 프로그램과 큰 그림, 열 줄짜리 첫 예제예요. 2파트는 uv로 패키지를 넣고 서버 주소를 확인해요. 3파트는 messages의 모양, 4파트는 응답에서 답 글자와 토큰 수, 시간을 꺼내요. 5파트는 options로 temperature와 길이를 정해요. 6파트는 ask 함수와 세 가지 오류예요. 7파트는 1강의 curl과 비교하고, 토큰 영수증을 만들고, 클라우드 API와 무엇이 다른지 봐요.")
