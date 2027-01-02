"""Generates every slide of "파이썬에서 모델 호출하기" (LLM API와 프롬프팅 2강) and slides/deck.json.

Story: in 1강 every question was one command typed by hand. Part 1 shows the goal (one script asks about three products and
prints the tokens of each), the big picture (code, the ollama package, the server at localhost:11434, the model)
and the ten-line first call. Part 2 sets up the project (uv add ollama) and checks the server address. Part 3 reads
messages (a list of dicts with role and content). Part 4 prints the whole response, takes out the answer, the token
counts and the time, and shows the AttributeError of response.content. Part 5 is options (temperature, num_predict).
Part 6 wraps the call in ask() and catches the errors (wrong model, server off, no package). Part 7 compares with the
curl of 1강, adds up the tokens and reads (only reads) how a cloud API differs.

Every terminal line is real: tools/gen_responses.py (README answers, 139-01..06) and tools/gen_slides_extra.py
(139-07..14) ran ollama (Python) 0.6.5 against Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M (Linux, 4 CPUs, 2027-01-02).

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

d = Deck(sys.argv[1], "파이썬에서 모델 호출하기", subject="LLM API와 프롬프팅", n=2)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
M = "qwen3:4b-instruct-2507-q4_K_M"
Q, A, TOK, CH, ERR, SET, TIME = OR, TEAL, BL, PUR, RED, MAG, SLATE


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
N_IN, N_OUT = O("139-03").split("\n")[0].split()
SECONDS = O("139-03").split("\n")[1].split()[0]
assert (N_IN, N_OUT, SECONDS[:3]) == ("23", "34", "2.4")

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
art.append(p(f"position:absolute;left:1120px;top:250px;padding:14px 24px;border-radius:14px;background:#252C3A;border:3px solid #5FD3D9;"
             f"font-family:{MONO};font-size:34px;font-weight:700;color:#DCE6FF;white-space:pre", e("ollama.chat(...)"), rise(1)))
art.append(arrow(1260, 350, 1260, 440, "#5FD3D9", 2, 5, 18))
art.append(p(f"position:absolute;left:1120px;top:470px;width:600px;box-sizing:border-box;padding:18px 26px;border-radius:18px;background:#252C3A;border:3px solid #5FD3D9;"
             f"font-size:30px;line-height:1.45;font-weight:700;color:#F6F5F1;word-break:keep-all", e("스프링노트는 학습, 일기, 노트 등…"), rise(2)))
for k, (t, x) in enumerate(((f"읽은 토큰 {N_IN}", 1120), (f"쓴 토큰 {N_OUT}", 1400))):
    art.append(p(f"position:absolute;left:{x}px;top:640px;padding:8px 18px;border-radius:12px;background:#252C3A;border:3px solid #8FB3FF;"
                 f"font-family:{SANS};font-size:28px;font-weight:700;color:#DCE6FF;white-space:nowrap", e(t), rise(3) + DELAY(k * 120)))
d.cover(["파이썬에서", "모델 호출하기"], ["터미널에 입력하던 질문을", "프로그램에서 보내요"], art,
        f"1강에서는 터미널에 ollama run을 입력하고 답을 눈으로 읽었어요. 오늘은 파이썬 코드에서 질문을 보내고 답을 받아요. 오른쪽 위의 ollama.chat이 그 일을 하는 함수예요. 이 함수가 반환한 객체에서 답을 꺼내고, 읽은 토큰과 쓴 토큰의 수도 꺼내요. 화면의 {N_IN}과 {N_OUT}는 첫 예제를 실제로 실행해서 받은 값이에요. 코드에서 답을 받을 수 있으면 상품 30개의 소개도 반복문으로 물어볼 수 있어요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("goal", "1. 들어가기", "명령 한 번에 상품 세 개의 소개를 받아요")
rows = [("cmd", "uv run ask.py")] + out_rows(O("139-04"), "ai")
t = Term(96, 200, 1728, rows, fs=32, title="터미널", sid="goal")
o.append(t.html())
for k, product in enumerate(("형광펜", "바인더", "볼펜")):
    i = [j for j, (_, s) in enumerate(t.rows) if s == product][0]
    o.append(t.mark(1, i, product, Q))
    o.append(t.rows_band(2, i + 2, i + 2, A, 0.22))
    o.append(t.mark(3, i + 1, t.rows[i + 1][1], TOK, alpha=0.30))
o.append(caption(200 + t.h + 40, "상품이 30개면 질문도 30번 입력해야 했어요. 이제 상품 이름을 리스트에 적고 반복문으로 물어요.", 4))
d.save("goal", o, "오늘 완성할 프로그램을 먼저 실행했어요. 우리 문구 관리자가 상품 목록에 넣을 한 줄 소개를 쓰고 있다고 생각해 보세요. 채팅창에서는 상품 이름을 바꿔 가며 하나씩 묻고 답을 복사해야 해요. 이 프로그램은 명령 한 번에 상품 세 개의 소개를 받아 와요. 주황색이 우리가 넣은 상품 이름, 청록색이 모델이 쓴 소개예요. 파란 줄에는 질문마다 읽은 토큰과 쓴 토큰, 걸린 시간이 나와요. 상품이 30개로 늘면 리스트에 이름만 더 적으면 돼요. 오늘 나오는 출력은 ollama 패키지 0.6.5와 Ollama 0.40.25로 실제로 받은 결과예요. 답과 걸린 시간은 컴퓨터마다 달라요.", part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "패키지가 서버에 요청을 보내고 답을 객체로 바꿔요")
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
         + p(f"font-size:36px;color:{INK};white-space:nowrap", f'답 · <span style="color:{TOK};font-weight:700">읽은 토큰 · 쓴 토큰</span> · <span style="color:{TIME};font-weight:700">걸린 시간</span>') + '</div>')
o.append(caption(830, "서버와 모델은 1강과 같아요. 오늘 새로 설치할 것은 ollama 패키지예요.", 4))
d.save("big", o, "코드와 모델 사이에서 요청이 오가는 순서예요. ask.py가 ollama 패키지의 함수를 호출하면, 패키지가 질문을 HTTP 요청으로 만들어 Ollama 서버에 보내요. 1강에서 curl로 보낸 요청과 같아요. 서버는 모델로 답을 만들어 JSON으로 보내고, 패키지는 그 JSON을 ChatResponse라는 파이썬 객체로 바꿔요. 이 객체에 답과 토큰 수, 걸린 시간이 들어 있어요. 주황색 화살표는 질문이 가는 방향이고 청록색 화살표는 답이 오는 방향이에요. 서버와 모델은 1강에서 준비한 것을 그대로 써요.")

o = d.page("first", "1. 들어가기", "ollama.chat()에 모델 이름과 질문을 넘겨요")
c = Code(96, 200, 1728, MAIN, title="main.py", fs=28, sid="first", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(1, c.find("ollama.chat("), "ollama.chat", A))
o.append(c.under(2, c.find("model=MODEL"), "model=MODEL", TOK))
o.append(c.mark(2, c.find('"content"'), "스프링노트를 한 문장으로 소개해 주세요.", Q))
o.append(c.under(3, c.find("print("), "response.message.content", A))
ty = 200 + c.h + 30
t = Term(96, ty, 1728, [("cmd", "uv run main.py")] + out_rows(O("139-02"), "ai"), fs=26, title="터미널", sid="first")
o.append(f'<div{rise(4)}>' + t.html() + '</div>')
o.append(t.box(5, None, "클라우드 기반 노트 툴", ERR))
d.save("first", o, "첫 예제는 열 줄이에요. import로 ollama 패키지를 가져오고, ollama.chat에 model과 messages를 넘겨요. model에는 1강에서 쓴 모델 이름을 그대로 적고, messages의 content에 질문을 적어요. 답은 response.message.content에 들어 있어요. uv run main.py를 실행하면 몇 초 뒤에 소개 한 문장이 나와요. 그런데 답을 읽어 보면 스프링노트를 클라우드 기반 노트 툴이라고 했어요. 우리가 파는 것은 용수철로 묶은 종이 공책이에요. 질문에 그 정보가 없었어요. 코드가 오류 없이 끝나도 답이 맞는지는 따로 확인해야 해요. 상품 정보를 질문에 함께 적는 방법은 4강에서 배워요.")

# =====================================================================================================================
# part 2: 패키지와 서버 준비
# =====================================================================================================================
P2 = "2. 패키지와 서버 준비"
inst = O("139-01").split("\n")
rows = [("cmd", "uv init --no-package llm-shop"), ("out", inst[0]), ("cmd", "cd llm-shop"), ("cmd", "uv add ollama")] + out_rows("\n".join(inst[1:]))
o = d.page("install", P2, "uv add ollama로 패키지를 설치해요")
fs = fit_fs(rows, 1728, 22)
t = Term(96, 200, 1728, rows, fs=fs, title="터미널", sid="install")
o.append(t.html())
o.append(t.mark(1, t.find("uv add"), "uv add ollama", Q))
o.append(t.mark(2, t.find("+ ollama=="), "+ ollama==0.6.5", A))
o.append(t.tag(2, t.find("+ ollama=="), "오늘 쓰는 패키지", A, size=22))
o.append(t.mark(3, t.find("+ pydantic=="), "+ pydantic==2.14.4", GRAY))
o.append(t.tag(3, t.find("+ pydantic=="), "함께 설치된 패키지, 5강에서 직접 써요", GRAY, size=22))
o.append(why("버전이 uv.lock에 적혀서 다른 컴퓨터에서도 같은 버전을 설치해요", 4))
d.save("install", o, "터미널과 Git 10강에서 배운 uv로 연습 프로젝트를 만들어요. uv init --no-package로 llm-shop 폴더를 만들고, 그 폴더에서 uv add ollama를 실행해요. 설치된 패키지는 12개인데 우리가 지정한 것은 ollama 하나예요. 나머지는 ollama가 사용하는 패키지예요. httpx는 HTTP 요청을 보내고, pydantic은 받은 JSON을 파이썬 객체로 바꿔요. pydantic은 5강에서 직접 써요. 설치한 버전은 uv.lock에 적히기 때문에, 동료가 프로젝트를 받아도 같은 버전을 설치해요. 걸린 시간과 버전은 실행하는 날에 따라 달라요.", part=("p2", "패키지와 서버 준비"))

o = d.page("server", P2, "패키지는 localhost:11434로 요청을 보내요")
t = Term(96, 200, 1000, [("cmd", "curl http://localhost:11434"), ("ok", O("139-07"))], fs=40, title="터미널", sid="server")
o.append(t.html())
o.append(t.mark(1, 0, "11434", TOK))
o.append(t.box(2, 1, "Ollama is running", GR))
o.append(tag(1136, t.y(1), "서버가 켜져 있다는 뜻이에요", GR, 2))
gy = 200 + t.h + 80
o.append(nbox(96, gy, 680, 170, "1강의 curl", GRAY, "curl -s http://localhost:11434/api/chat", order=3, fs=38, mono=False))
o.append(nbox(96, gy + 210, 680, 170, "2강의 ollama.chat()", Q, "주소를 적지 않으면 localhost:11434", order=4, fs=38, mono=False))
o.append(arrow(784, gy + 85, 1136, gy + 175, GRAY, 3, 5, 16))
o.append(arrow(784, gy + 295, 1136, gy + 205, Q, 4, 5, 16))
o.append(nbox(1144, gy + 105, 680, 170, "Ollama 서버", TOK, "POST /api/chat", order=3, fs=38, mono=False))
d.save("server", o, "주소를 따로 정하지 않으면 ollama 패키지는 내 컴퓨터의 11434번 포트로 요청을 보내요. 1강에서 curl로 요청한 서버예요. 서버가 켜져 있는지 확인하려면 curl로 이 주소에 접속해 보세요. Ollama is running이 나오면 켜져 있는 거예요. 아래 그림처럼 1강의 curl과 오늘의 ollama.chat은 같은 /api/chat 주소로 요청해요. 회사에서 서버 주소가 다르다면 환경 변수 OLLAMA_HOST에 적어요. 코드를 고치지 않아도 패키지가 그 주소를 읽어요. 서버가 꺼졌을 때 파이썬에서 나는 오류는 6파트에서 확인해요.")

# =====================================================================================================================
# part 3: messages에 질문 담기
# =====================================================================================================================
P3 = "3. messages에 질문 담기"
CALL = 'response = ollama.chat(\n    model=MODEL,\n    messages=[\n        {"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."},\n    ],\n)'
o = d.page("messages", P3, "말 하나를 딕셔너리로 적어 리스트에 담아요")
c = Code(96, 230, 1728, CALL, title="main.py (읽기 쉽게 줄을 나눴어요)", fs=39, sid="messages")
o.append(c.html())
ln = c.find('"role"')
o.append(c.box(1, c.find("messages=["), "[", lt(Q), pad=4))
o.append(c.tag(1, c.find("messages=["), "[ ] 리스트: 말을 순서대로 담아요", Q, size=30))
o.append(c.box(2, ln, '{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}', lt(TOK), pad=4))
o.append(c.mark(3, ln, '"role": "user"', SET))
o.append(c.mark(4, ln, '"content": "스프링노트를 한 문장으로 소개해 주세요."', Q))
ly = 230 + c.h + 50
o.append(p(f"position:absolute;left:96px;top:{ly}px;width:1728px;font-size:34px;font-weight:700;line-height:1.5;color:{INK};white-space:nowrap",
           f'<span style="color:{TOK}">{{ }} 딕셔너리 하나</span>가 말 하나예요.  '
           f'<span style="color:{SET}">role</span>에는 말한 사람을,  <span style="color:{Q}">content</span>에는 내용을 적어요.', rise(5)))
d.save("messages", o, "첫 예제의 messages를 읽기 쉽게 줄을 나눠 적었어요. 바깥의 대괄호는 리스트이고, 안의 중괄호는 딕셔너리예요. 파이썬 프로그래밍 4강에서 배운 딕셔너리를 담은 리스트예요. 딕셔너리 하나가 말 하나를 나타내요. role에는 누가 한 말인지, content에는 내용을 적어요. 사람이 한 말은 user예요. 말이 하나뿐인데도 리스트로 적는 이유는 다음 장에서 볼게요.", part=("p3", "messages에 질문 담기"))

o = d.page("roles", P3, "대화가 이어지면 규칙과 모델의 답도 담아요")
CARDS = [("system", "규칙: 우리 문구 상품만 안내해요", GRAY, "3강"), ("user", "스프링노트 두 개 주세요.", Q, "오늘"), ("assistant", "스프링노트 두 개예요. 9,000원이에요.", A, "3강"),
         ("user", "제 이름이 뭐였죠?", Q, "3강")]
for k, (role, txt, col, when) in enumerate(CARDS):
    y = 210 + k * 165
    od = 1 if when == "오늘" else 2 + (0 if k == 0 else k - 1)
    o.append(f'<div{rise(od)} style="position:absolute;left:300px;top:{y}px;width:1524px;height:138px;box-sizing:border-box;border-radius:16px;'
             f'background:#FFFFFF;border:{4 if when == "오늘" else 2}px solid {col};display:flex;flex-direction:row;align-items:center;gap:36px;padding:0 {34 if when == "오늘" else 36}px">'
             + p(f"width:240px;flex:none;font-family:{MONO};font-size:36px;font-weight:700;color:{col}", e(role))
             + p(f"font-size:36px;color:{INK};white-space:nowrap", e(txt)) + '</div>')
    o.append(p(f"position:absolute;left:96px;top:{y + 46}px;width:170px;font-size:32px;font-weight:700;color:{Q if when == '오늘' else GRAY};white-space:nowrap", when, fade(od)))
o.append(caption(890, "모델은 리스트 전체를 읽고 답해요. 담은 말이 많아지면 읽는 토큰도 늘어요.", 5))
d.save("roles", o, "messages가 리스트인 이유예요. 오늘은 사람이 한 말 하나만 보내지만, 3강에서는 이 리스트에 말을 더 담아요. system은 대화 내내 지킬 규칙이고 assistant는 모델이 앞에서 한 답이에요. 모델은 리스트에 담긴 말을 모두 읽고 다음 답을 써요. 앞의 대화를 따로 저장해 두지 않기 때문에, 대화를 이어 가려면 우리 코드가 앞의 말까지 다시 보내야 해요. 화면의 문장은 3강에서 만들 대화를 미리 보여 주려고 적은 예예요. 오늘 쓰는 것은 굵은 테두리로 표시한 user 하나예요.")

# =====================================================================================================================
# part 4: 응답에서 값 꺼내기
# =====================================================================================================================
P4 = "4. 응답에서 값 꺼내기"
o = d.page("whole", P4, "응답에는 답과 함께 토큰 수와 시간도 들어 있어요")
t = Term(96, 200, 1728, [("cmd", "uv run main.py")] + out_rows("\n".join(wordwrap(O("139-08"), 36, 1728))), fs=36, title="터미널 · main.py의 마지막 줄을 print(response)로 바꿨을 때", sid="whole")
o.append(t.html())
o.append(t.mark(1, None, "content='스프링노트는", A))
o.append(t.mark(2, None, "prompt_eval_count=23", TOK))
o.append(t.mark(2, None, "eval_count=40", TOK))
o.append(t.mark(3, None, "total_duration=2955840879", TIME))
o.append(t.mark(4, None, "done_reason='stop'", SET))
o.append(caption(200 + t.h + 50, "한 줄로 길게 나와요. 필요한 값은 점(.) 뒤에 이름을 적어 꺼내요.", 5))
o.append(p(f"position:absolute;left:96px;top:{200 + t.h + 120}px;width:1728px;font-size:28px;color:{GRAY}", "확인했으면 마지막 줄을 print(response.message.content)로 되돌려요."))
d.save("whole", o, "main.py의 마지막 줄을 print(response)로 바꿔서 응답 객체를 모두 출력했어요. 청록색으로 표시한 content가 답이고, message 안에 들어 있어요. 파란색 prompt_eval_count는 읽은 토큰, eval_count는 쓴 토큰의 수예요. total_duration은 걸린 시간인데 나노초로 적혀 있어요. 2955840879나노초는 3초쯤이에요. done_reason의 stop은 모델이 답을 끝까지 썼다는 뜻이에요. 5파트에서 다른 값이 나오는 경우를 확인해요. 1강에서 curl로 받은 JSON에도 같은 이름이 있었어요. 실제로는 한 줄인데 화면에서는 읽기 쉽게 줄을 나눴어요.", part=("p4", "응답에서 값 꺼내기"))

PEEK = MAIN.replace("print(response.message.content)", 'print(response.prompt_eval_count, response.eval_count)\nprint(response.total_duration / 1_000_000_000, "초")')
o = d.page("fields", P4, "토큰 수와 걸린 시간을 이름으로 꺼내요")
c = Code(96, 200, 1728, PEEK, title="peek.py · 새 파일", fs=26, sid="fields", path="~/llm-shop")
o.append(c.html())
i1, i2 = c.find("prompt_eval_count"), c.find("total_duration")
o.append(c.under(1, i1, "response.prompt_eval_count", TOK))
o.append(c.under(1, i1, "response.eval_count", TOK))
o.append(c.mark(2, i2, "/ 1_000_000_000", TIME))
ty = 200 + c.h + 30
t = Term(96, ty, 720, [("cmd", "uv run peek.py")] + out_rows(O("139-03")), fs=30, title="터미널", sid="fields")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.mark(1, 1, N_IN, TOK))
o.append(t.mark(1, 1, N_OUT, TOK))
o.append(tag(856, t.y(1), f"읽은 토큰 {N_IN}, 쓴 토큰 {N_OUT}", TOK, 1))
o.append(t.mark(2, 2, SECONDS, TIME))
o.append(tag(856, t.y(2), "나노초를 10억으로 나누면 초예요", TIME, 2))
d.save("fields", o, f"main.py를 복사해 peek.py를 만들고 마지막 줄을 두 줄로 바꿨어요. response 뒤에 점을 찍고 이름을 적으면 값을 꺼내요. prompt_eval_count는 읽은 토큰 {N_IN}개, eval_count는 쓴 토큰 {N_OUT}개예요. 1강에서 --verbose로 본 값과 같은 이름이에요. total_duration은 나노초라서 10억으로 나누면 초가 돼요. 이 질문에는 2.5초쯤 걸렸어요. 1_000_000_000의 밑줄은 숫자를 읽기 쉽게 나누는 표시이고 계산에는 영향을 주지 않아요. 앞 장과 쓴 토큰 수가 다른 이유는 질문을 보낼 때마다 답의 길이가 달라지기 때문이에요.")

o = d.page("attr", P4, "답은 message 안에 들어 있어요")
ATT = "print(response.content)"
c = Code(96, 200, 1728, MAIN.replace("print(response.message.content)", ATT), title="attr.py · 새 파일", fs=22, sid="attr", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(1, c.find(ATT), "response.content", ERR))
ty = 200 + c.h + 30
tb = O("139-14").split("\n")
rows = [("cmd", "uv run attr.py")] + out_rows("\n".join(tb[:4] + [f"… (pydantic 안의 {len(tb) - 5}줄 줄였어요)"] + tb[-1:]))
t = Term(96, ty, 1728, rows, fs=fit_fs(rows, 1728, 22), title="터미널", sid="attr")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.box(2, len(t.rows) - 1, "has no attribute 'content'", ERR))
o.append(c.tag(3, c.find(ATT), "고친 코드: response.message.content", A))
d.save("attr", o, "답을 꺼낼 때 자주 하는 실수예요. response.content라고 적으면 AttributeError가 나요. ChatResponse 객체에 content라는 속성이 없다는 뜻이에요. 앞에서 전체를 출력했을 때 content는 message 안에 있었어요. 그래서 response.message.content라고 적어야 해요. 토큰 수와 시간은 response에서 바로 꺼내고, 답만 message를 한 번 더 거쳐요. attr.py는 main.py를 복사해서 마지막 줄만 바꾼 파일이에요. 오류 메시지 가운데 pydantic 안의 두 줄은 화면에서 줄였어요.")

# =====================================================================================================================
# part 5: options 정하기
# =====================================================================================================================
P5 = "5. options 정하기"
TEMPS = ('import ollama\n\nMODEL = "qwen3:4b-instruct-2507-q4_K_M"\n\nfor temperature in (0, 1):\n    for i in range(3):\n        response = ollama.chat(\n'
         '            model=MODEL,\n            messages=[{"role": "user", "content": "새 상품 이름을 하나만 지어 주세요. 이름만 답하세요."}],\n'
         '            options={"temperature": temperature},\n        )\n        print(temperature, response.message.content)')
NAMES = [l.split(" ", 1) for l in O("139-10").split("\n")]
assert len({n for t_, n in NAMES if t_ == "0"}) == 1 and len({n for t_, n in NAMES if t_ == "1"}) == 2
o = d.page("temps", P5, "options 딕셔너리에 temperature를 적어요")
c = Code(96, 200, 1330, TEMPS, title="temps.py · 새 파일", fs=22, sid="temps", path="~/llm-shop", lh=1.8)
o.append(c.html())
o.append(c.mark(1, c.find("options="), 'options={"temperature": temperature}', SET))
o.append(c.under(1, c.find("for temperature"), "(0, 1)", SET))
t = Term(1454, 200, 370, [("cmd", "uv run temps.py")] + out_rows(O("139-10"), "ai"), fs=26, title="터미널", sid="temps", lh=(c.h - 86) / 7 / 26)
o.append(t.html())
o.append(t.rows_band(2, 1, 3, A, 0.22))
o.append(t.tag(2, 2, "같아요", A))
o.append(t.rows_band(3, 4, 6, SET, 0.25))
o.append(t.tag(3, 5, "두 가지", SET))
o.append(caption(200 + c.h + 40, "1로 올려도 매번 달라지지는 않아요. 세 번 가운데 두 번은 같은 이름이 나왔어요.", 4))
d.save("temps", o, "1강에서 curl의 options에 적던 temperature를 파이썬에서는 딕셔너리로 넘겨요. 새 파일 temps.py는 같은 질문을 temperature 0으로 세 번, 1로 세 번 보내요. 0에서는 확률이 가장 높은 토큰만 골라서 세 번 모두 스마일리우드예요. 1에서는 시원한바람이 두 번, 스프링베리가 한 번 나왔어요. 1강에서는 1.2로 세 번 모두 달랐는데 이번에는 같은 이름이 나왔죠. 확률이 높은 토큰은 여러 번 뽑힐 수 있어서, 값을 올려도 매번 다른 답이 나온다는 보장은 없어요. seed도 같은 딕셔너리에 적어요. 3강부터는 예제의 답이 바뀌지 않도록 temperature 0과 seed 7을 함께 써요.", part=("p5", "options 정하기"))

SHORT = MAIN.replace('    messages=[{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}],\n',
                     '    messages=[{"role": "user", "content": "스프링노트를 한 문장으로 소개해 주세요."}],\n    options={"temperature": 0, "num_predict": 10},\n')
SHORT = SHORT.replace("print(response.message.content)", "print(response.message.content)\nprint(response.eval_count, response.done_reason)")
o = d.page("num_predict", P5, "num_predict로 답의 최대 길이를 정해요")
c = Code(96, 200, 1728, SHORT, title="short.py · 새 파일", fs=26, sid="num_predict", path="~/llm-shop")
o.append(c.html())
o.append(c.mark(1, c.find("num_predict"), '"num_predict": 10', SET))
ty = 200 + c.h + 30
t = Term(96, ty, 900, [("cmd", "uv run short.py")] + out_rows(O("139-09"), "ai"), fs=30, title="터미널", sid="num_predict")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.ring(3, 1, "지식", ERR))
o.append(t.mark(4, 2, "10", TOK))
o.append(t.mark(4, 2, "length", SET))
o.append(tag(1036, t.y(2), "길이 제한에 걸려 잘린 답이에요 (끝까지 쓰면 stop)", SET, 4))
d.save("num_predict", o, "options의 num_predict는 답으로 쓸 토큰 수를 제한해요. main.py를 복사해 short.py를 만들고 options 줄을 넣었어요. 10으로 정하자 스프링노트는 개인의 지식에서 문장이 끊겼어요. eval_count는 10이고 done_reason은 length예요. 길이 제한에 걸려 멈췄다는 뜻이에요. 앞에서 제한 없이 받은 답은 stop이었어요. 답이 끝없이 길어지는 것을 막으려고 쓰는 설정인데, 너무 작게 정하면 이렇게 잘린 답을 받아요. 오류가 나지 않으니 코드에서 done_reason을 확인해야 해요. length가 나오면 값을 늘리거나, 질문에 더 짧게 써 달라고 적어요.")

# =====================================================================================================================
# part 6: 함수와 오류 처리
# =====================================================================================================================
P6 = "6. 함수와 오류 처리"
fn = ASK.split("\n\n\n")[1]
o = d.page("askfn", P6, "질문과 오류 처리를 ask() 함수로 묶어요")
c = Code(96, 200, 1728, fn, title="ask.py · 가운데 함수", fs=24, sid="askfn", path="~/llm-shop")
o.append(c.html())
o.append(c.lsp(1, c.find("def ask"), 1))
o.append(c.lsp(2, c.find("try:"), 6))
o.append(c.lsp(3, c.find("except ConnectionError"), 4))
o.append(c.lsp(4, c.find("seconds ="), 3))
o.append(lspot_off(5))
o.append(c.tag(5, c.find("except ConnectionError"), "서버가 꺼졌을 때", ERR))
o.append(c.tag(5, c.find("except ollama.ResponseError"), "모델 이름이 틀렸을 때", ERR))
o.append(p(f"position:absolute;left:96px;top:{c.top + c.h + 20}px;width:1728px;font-size:28px;color:{GRAY}", "import와 MODEL, 상품마다 물어보는 반복문까지 적은 전체 코드는 README 실습 4번에 있어요."))
o.append(why("모델을 호출하는 코드가 한곳에 모여 있으면 나중에 모델을 바꾸기 쉬워요", 5))
d.save("askfn", o, "처음에 실행한 ask.py의 함수예요. 질문과 temperature를 받고 문자열을 반환한다고 타입 힌트를 적었어요. try 안에서 ollama.chat을 호출해요. 서버가 꺼져 있으면 ConnectionError, 모델 이름이 틀리면 ollama.ResponseError가 나요. FastAPI 1강에서 배운 except로 둘을 나눠 처리하고, 프로그램을 멈추는 대신 안내 문장을 반환해요. 그래서 첫 상품에서 오류가 나도 다음 상품으로 넘어가요. 답을 잘 받았으면 토큰 수와 시간을 출력하고 답만 반환해요. 모델을 호출하는 코드가 이 함수에만 있으니, 나중에 다른 모델이나 클라우드 API로 바꿀 때 여기만 고치면 돼요.", part=("p6", "함수와 오류 처리"))

o = d.page("e_model", P6, "모델 이름이 틀리면 ResponseError가 나요")
c = Code(96, 200, 1728, 'MODEL = "qwen9:4b"', title="ask.py · 세 번째 줄만 바꿨어요", fs=30, sid="e_model")
o.append(c.html())
o.append(c.mark(1, 0, "qwen9:4b", ERR))
ty = 200 + c.h + 30
t = Term(96, ty, 1728, [("cmd", "uv run ask.py")] + out_rows(O("139-05"), "out", err_words=()), fs=24, title="터미널", sid="e_model")
o.append(t.html())
o.append(t.mark(2, 2, "model 'qwen9:4b' not found", ERR))
ry = ty + t.h + 30
raw = O("139-06").strip("`")
t2 = Term(96, ry, 1728, [("cmd", "uv run main.py")] + out_rows(raw), fs=fit_fs([("out", raw)], 1728, 22), title="터미널 · 오류를 처리하지 않는 main.py의 마지막 줄", sid="e_model")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.box(4, 1, "(status code: 404)", ERR))
d.save("e_model", o, "MODEL을 없는 이름인 qwen9:4b로 바꿔 실행했어요. 서버는 켜져 있으니 요청은 도착했고, 서버가 그런 모델은 없다며 404로 응답했어요. ollama 패키지는 이 응답을 ollama.ResponseError로 바꿔요. ask 함수가 오류를 처리해서 상품 세 개에 모두 안내 문장이 나오고 프로그램도 끝까지 실행돼요. 아래는 오류를 처리하지 않는 main.py에 같은 이름을 넣었을 때의 마지막 줄이에요. 오류 이름과 상태 코드 404가 나와요. 해결 방법은 1강과 같아요. ollama list에서 이름을 확인하고 고쳐요. 확인했으면 MODEL을 원래 이름으로 되돌리고 다음 장으로 넘어가요.")

o = d.page("e_server", P6, "서버가 꺼져 있으면 ConnectionError가 나요")
r1 = [("cmd", "uv run main.py   # 오류를 처리하지 않는 첫 예제")] + out_rows(O("139-12"))
r1 = [(("dim" if s == "…" else k), s) for k, s in r1]
fs = fit_fs(r1, 1728, 24)
t1 = Term(96, 200, 1728, r1, fs=fs, title="터미널 · 서버에 연결할 수 없을 때", sid="e_server")
o.append(t1.html())
o.append(t1.box(1, t1.find("ConnectionError"), "ConnectionError", ERR))
r2 = [("cmd", "uv run ask.py")] + out_rows(O("139-11"), "out", err_words=())
t2 = Term(96, 200 + t1.h + 30, 1728, r2, fs=30, title="터미널 · 서버에 연결할 수 없을 때", sid="e_server")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, 2, t2.rows[2][1], A))
o.append(t2.tag(3, 2, "ask()가 반환한 안내", A))
d.save("e_server", o, "이번에는 서버가 꺼져 있을 때예요. 위의 main.py는 오류를 처리하지 않아서 ConnectionError로 멈췄어요. 줄임표 자리에는 어느 코드에서 오류가 났는지 알려 주는 긴 내용이 있었어요. 아래의 ask.py는 같은 상황에서 안내 문장을 반환하고, 상품 세 개를 모두 확인한 다음 끝나요. 해결 방법은 1강과 같아요. macOS는 brew services start ollama를 실행하고, Windows는 시작 메뉴에서 Ollama를 켜요. 이 결과는 서버를 끄는 대신 아무도 쓰지 않는 localhost:11999로 요청해서 받았어요. 서버가 켜져 있는데 응답하지 않는 경우는 다른 문제예요. 패키지는 기본으로 끝없이 기다리기 때문에, 회사에서는 ollama.Client에 timeout을 정해서 써요.")

o = d.page("e_module", P6, "python3로 실행하면 ollama 패키지를 찾지 못해요")
# 139-13을 다시 받기 전까지는 폴더 이름만 예전 것(~/llm-cafe)이라 바꿔서 보여 줘요.
t = Term(96, 200, 1728, [("cmd", "python3 main.py")] + out_rows(O("139-13").replace("llm-cafe", "llm-shop")), fs=38, title="터미널 · ~/llm-shop", sid="e_module")
o.append(t.html())
o.append(t.box(1, t.find("ModuleNotFoundError"), "No module named 'ollama'", ERR))
t2 = Term(96, 200 + t.h + 50, 1728, [("cmd", "uv run main.py"), ("ai", O("139-02"))], fs=31, title="터미널 · 고친 뒤", sid="e_module")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, 0, "uv run", GR))
o.append(t2.tag(3, 0, ".venv의 파이썬과 패키지로 실행해요", GR))
d.save("e_module", o, "패키지를 설치했는데도 ModuleNotFoundError가 날 때가 있어요. python3 main.py로 실행하면 컴퓨터에 원래 있던 파이썬을 써요. uv add ollama는 프로젝트의 .venv에만 패키지를 설치했기 때문에 그 파이썬은 ollama를 찾지 못해요. uv run main.py로 실행하면 .venv의 파이썬과 패키지를 써서 답이 나와요. 다른 폴더에서 실행해도 같은 오류가 날 수 있으니, 터미널이 llm-shop 폴더에 있는지도 확인하세요. 이 오류는 import 줄에서 나기 때문에 ask 함수의 except로는 처리하지 못해요.")

# =====================================================================================================================
# part 7: 업무에 적용하기
# =====================================================================================================================
P7 = "7. 업무에 적용하기"
CURL = '''curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "새 상품 이름을 하나만 지어 주세요."}],
  "stream": false,
  "options": {"temperature": 0, "seed": 7}
}\''''
PYEQ = '''ollama.chat(
    model="qwen3:4b-instruct-2507-q4_K_M",
    messages=[{"role": "user", "content": "새 상품 이름을 하나만 지어 주세요."}],

    options={"temperature": 0, "seed": 7},
)'''
o = d.page("curl_py", P7, "curl 요청과 ollama.chat()은 보내는 값이 같아요")
c1 = Code(96, 200, 1728, CURL, title="1강 · curl", lang="sh", fs=28, sid="curl_py")
c2 = Code(96, 200 + c1.h + 40, 1728, PYEQ, title="2강 · 파이썬", fs=28, sid="curl_py")
o += [c1.html(), f'<div{rise(1)}>' + c2.html() + '</div>']
for k, (a_, b_, col) in enumerate((('"model"', "model=", TOK), ('"messages"', "messages=", Q), ('"options"', "options=", SET))):
    o.append(c1.mark(2 + k, c1.find(a_), a_, col))
    o.append(c2.mark(2 + k, c2.find(b_), b_, col))
o.append(c1.mark(5, c1.find('"stream"'), '"stream": false', GRAY))
o.append(c2.tag(5, 3, '"stream": false는 패키지가 기본으로 넣어요', GRAY, gap=tw("    ", 28)))
d.save("curl_py", o, "1강의 curl 요청과 오늘 쓴 파이썬 코드를 비교했어요. 같은 색으로 표시한 것끼리 짝이에요. JSON의 model, messages, options가 파이썬에서는 함수의 인자가 됐고 값은 똑같아요. stream false는 답을 모두 만든 다음 한 번에 받겠다는 뜻이에요. ollama.chat은 따로 적지 않아도 한 번에 받아요. 파이썬에서는 JSON을 직접 쓰지 않으니 따옴표와 중괄호를 잘못 적을 일이 줄고, 상품 이름을 변수로 넣기도 쉬워요. 질문을 하나만 확인할 때는 설치할 것이 없는 curl이 더 간단해요. 파이썬 코드의 빈 줄은 위아래를 맞추려고 넣었어요.", part=("p7", "업무에 적용하기"))

rec = O("139-04").split("\n\n")
RR = []
for blk in rec:
    ls_ = blk.strip().split("\n")
    nums = ls_[1].strip("[]").replace("읽은 토큰 ", "").replace("쓴 토큰 ", "").replace("초", "").split(" · ")
    RR.append([ls_[0], nums[0], nums[1], nums[2]])
tot = [sum(int(r[1]) for r in RR), sum(int(r[2]) for r in RR), round(sum(float(r[3]) for r in RR), 1)]
assert tot == [114, 47, 5.9], tot
o = d.page("receipt", P7, "상품 세 개에 토큰 161개를 썼어요")
cols_ = {(i, 1): TOK for i in range(3)} | {(i, 2): TOK for i in range(3)}
o.append(table(96, 210, 1728, [("상품", 640), ("읽은 토큰", 360), ("쓴 토큰", 360), ("걸린 시간 (초)", 368)], RR, fs=36, rowh=118, colors=cols_, mono_cols=(1, 2, 3), attrs=STAGGER(1, 90)))
ty = 210 + table_h(RR, 118)
o.append(f'<div style="position:absolute;left:96px;top:{ty}px;width:1728px;height:110px;display:flex;flex-direction:row;align-items:center;border-top:4px solid {INK}">'
         + p(f"width:640px;flex:none;font-size:34px;font-weight:900;color:{INK}", "합계")
         + p(f"width:360px;flex:none;font-family:{MONO};font-size:40px;font-weight:700;color:{TOK}", str(tot[0]), COUNT(2))
         + p(f"width:360px;flex:none;font-family:{MONO};font-size:40px;font-weight:700;color:{TOK}", str(tot[1]), COUNT(2))
         + p(f"flex:1;font-family:{MONO};font-size:40px;font-weight:700;color:{TIME}", str(tot[2]), fade(2)) + '</div>')
o.append(caption(ty + 165, "클라우드 API는 읽은 토큰과 쓴 토큰으로 요금을 계산해요. 질문마다 기록해 두면 비용을 계산할 수 있어요.", 3))
d.save("receipt", o, "ask.py가 상품마다 출력한 숫자를 표로 옮기고 합계를 냈어요. 세 번 질문하면서 114토큰을 읽고 47토큰을 썼고, 5.9초가 걸렸어요. 상품이 30개면 열 배쯤이니 1분 정도 걸린다고 예상할 수 있어요. 지금은 내 컴퓨터에서 실행해서 요금이 없지만, 클라우드 모델은 읽은 토큰과 쓴 토큰에 각각 요금을 매겨요. 그래서 회사에서는 질문마다 이 숫자를 기록해요. 어떤 기능에 비용이 많이 드는지, 어느 날 갑자기 늘었는지 찾을 수 있어요. 처음에 ask.py를 실행했을 때와 같은 결과예요.")

o = d.page("cloud", P7, "클라우드 API에는 키가 필요하고 값의 이름도 달라요")
rows_ = [["패키지", "ollama", "회사마다 제공하는 공식 SDK"], ["요청을 보내는 곳", "내 컴퓨터의 localhost:11434", "모델 회사의 서버"], ["API 키", "필요 없어요", "환경 변수로 넘기고 Git에 올리지 않아요"],
         ["비용", "내 컴퓨터의 전기료", "읽은 토큰과 쓴 토큰에 따른 요금"], ["질문을 담는 이름", "messages", "messages나 input처럼 회사마다 달라요"]]
o.append(table(96, 210, 1728, [("", 340), ("Ollama", 600), ("클라우드 API", 788)], rows_, fs=30, rowh=110, colors={(2, 2): ERR, (4, 2): A}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 110) + 40, "키가 공개되면 다른 사람이 쓴 요금까지 청구돼요. 이 과목은 키 없이 Ollama로 실습해요.", 2))
d.save("cloud", o, "회사에서는 Claude나 GPT 같은 클라우드 모델을 API로 쓰는 일이 많아요. 오늘은 무엇이 다른지만 읽어 볼게요. 가장 조심할 것은 API 키예요. 누가 요청했는지 확인하는 비밀번호라서, 코드에 적어 Git에 올리면 다른 사람이 내 키로 모델을 쓰고 그 요금이 나에게 청구될 수 있어요. 환경 변수로 넘기고, 파일로 둘 때는 .gitignore에 적어 커밋되지 않게 해요. 역할과 내용을 나눠 보내는 방식은 비슷하지만 이름은 회사마다 달라요. OpenAI의 Responses API는 messages 대신 input을 써요. Claude는 답의 최대 길이인 max_tokens를 함께 보내고, 규칙은 system에 따로 적어요. 옮길 때는 그 회사 문서의 첫 예제부터 확인해요. 2027년 1월 3일에 확인한 문서 내용이고, 직접 요청해 보지는 않았어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ConnectionError: Failed to connect to Ollama.", "Ollama 서버가 꺼져 있어요", "서버를 켜고 curl http://localhost:11434로 확인하기"],
           ["ollama._types.ResponseError: model 'qwen9:4b' not found (status code: 404)", "받지 않은 모델 이름이에요", "ollama list에서 이름을 확인하고 MODEL 고치기"],
           ["ModuleNotFoundError: No module named 'ollama'", "패키지를 설치하지 않았거나 python3로 실행했어요", "uv add ollama 다음 uv run main.py"],
           ["AttributeError: 'ChatResponse' object has no attribute 'content'", "response.content로 꺼냈어요", "response.message.content로 고치기"],
           ["답이 문장 중간에서 끊겨요", "num_predict에 걸려 done_reason이 length예요", "값을 늘리거나 더 짧게 써 달라고 적기"]],
          "오늘 나온 오류와 증상을 모았어요. 위의 네 줄은 실제 오류 메시지라서 터미널의 마지막 줄과 비교하면 돼요. 마지막 줄은 오류가 나지 않는 증상이에요. done_reason을 출력하면 길이 제한에 걸렸는지 확인할 수 있어요.",
          cols=(("메시지·증상", 760), ("원인", 480), ("해결", 488)), fs=22, rowh=104)
d.recap([("질문을 보낼 때", "ollama.chat()", 'ollama.chat(model=MODEL, messages=[...])', A),
         ("질문을 담을 때", "messages", '{"role": "user", "content": "질문"}', Q),
         ("답을 꺼낼 때", ".message.content", "response.message.content", A),
         ("토큰 수를 꺼낼 때", "eval_count", "response.prompt_eval_count, response.eval_count", TOK),
         ("답을 고정하거나 줄일 때", "options", '{"temperature": 0, "seed": 7, "num_predict": 100}', SET),
         ("오류를 처리할 때", "except", "except ConnectionError / ollama.ResponseError", ERR)],
        "다음 강의에서는 messages에 system과 assistant도 담아서 앞의 대화를 이어 가요.",
        "오늘 쓴 코드를 언제 쓰는지 정리했어요. 질문은 ollama.chat에 model과 messages를 넘겨서 보내고, messages에는 role과 content를 담은 딕셔너리를 넣어요. 답은 response.message.content, 토큰 수는 prompt_eval_count와 eval_count에서 꺼내요. temperature, seed, num_predict는 options 딕셔너리에 적어요. 서버가 꺼졌을 때와 모델 이름이 틀렸을 때는 except를 나눠서 처리해요. 다음 강의에서는 이 리스트에 앞에서 주고받은 말을 담아 대화를 이어 가요.")
d.cheatsheet("파이썬에서 모델을 호출하는 코드",
             ("코드", A, [("ollama.chat()", "질문을 보내고 응답 객체 받기"), ("messages", "role과 content 딕셔너리를 담은 리스트"), (".message.content", "모델이 쓴 답"),
                         (".prompt_eval_count", "읽은 토큰 수"), (".eval_count", "쓴 토큰 수"), (".total_duration", "걸린 시간 (나노초)")]),
             ("options와 오류", SET, [("temperature", "0이면 확률이 가장 높은 토큰만 골라요"), ("seed", "무작위로 고를 때의 시작 번호"), ("num_predict", "쓸 수 있는 토큰 수, 걸리면 length"),
                                   ("ConnectionError", "서버가 꺼져 있어요"), ("ResponseError", "모델 이름이 틀렸어요"), ("uv run 파일", ".venv의 파이썬과 패키지로 실행")]),
             "왼쪽은 응답을 받고 값을 꺼내는 코드이고, 오른쪽은 options에 적는 값과 오늘 처리한 오류예요. 다음 강의의 예제도 이 코드에서 이어져요.", kw=(330, 330))

PARTS = [("Lightbulb", Q, "들어가기", "goal", "first"), ("Code", GR, "패키지와 서버 준비", "install", "server"), ("Chat", Q, "messages에 질문 담기", "messages", "roles"),
         ("Search", TOK, "응답에서 값 꺼내기", "whole", "attr"), ("Settings", SET, "options 정하기", "temps", "num_predict"), ("Warning", ERR, "함수와 오류 처리", "askfn", "e_module"),
         ("Star", A, "업무에 적용하기", "curl_py", "cloud")]
WANT = ["cover", "toc", "goal", "big", "first", "install", "server", "messages", "roles", "whole", "fields", "attr", "temps", "num_predict",
        "askfn", "e_model", "e_server", "e_module", "curl_py", "receipt", "cloud", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 오늘 만들 프로그램과 첫 예제를 실행해요. 2파트에서 패키지를 설치하고 서버 주소를 확인한 다음, 3파트에서 질문을 messages에 담아요. 4파트에서는 응답에서 답과 토큰 수, 시간을 꺼내고, 5파트에서는 options로 답의 길이와 고르는 방식을 정해요. 6파트에서 ask 함수를 만들고 오류 세 가지를 확인해요. 7파트에서는 curl과 비교하고, 토큰 합계를 내고, 클라우드 API와 다른 점을 읽어요.")
