"""Generates every slide of "모델 빌려 쓰기" (AWS와 GCP 9강) and slides/deck.json.

Story: an old ask.py has the address, the key and the model name of the local model written into it. Part 2 moves the
three out of the code. Part 3 changes only the file to go to Bedrock or Gemini platform, and forgets one of the three on
purpose. Part 4 asks in which country a question is handled. Part 5 is about keys and about which gate stopped a request.
Part 6 gives the old file to an agent: the first try leaves two mistakes, the second try with exact rules breaks
another line, and both answers say it is done.

Real output: tools/demo.sh (tools/out/200-01..05.txt), Ollama 0.40.26 with qwen3:4b-instruct-2507-q4_K_M, 2026-12-28.
200-agent-short.txt is the first of three runs of Claude Code with qwen3-4b-32k and one sentence as the request,
200-agent.txt the first of three with the exact lines in CLAUDE.md (both 2026-12-30). Bedrock was called on 2026-12-30 in
Tokyo and Seoul (regionscr) and both consoles were asked once (askscr). The 401 and 403 of part 5 were read in the
documents (links in the README).

Stageshow principles used (github.com/benjitaylor/skills, SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the code, the env file, the terminal or one diagram
2. labels sit on the thing (address, key, model name in the same three colors wherever they appear)
3. say it once: notes explain, the slide keeps one caption line
4. one color a role on all twelve decks (tools/clouddeck.py); in this deck the address is purple, the key orange-red and
   the model name teal
5. a comparison changes one thing (the same ask.py with three env files, the same request with and without exact rules)
Usage: python3 tools/gen.py slides
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from clouddeck import *  # noqa: E402,F403

d = deck(sys.argv[1], "모델 빌려 쓰기", 9)
O = lambda k: read_out(HERE, "200-" + k)  # noqa: E731
URL, KEY, NAME = NET, OR, ME   # the three things that change
RUNN = " 출력은 Ollama 0.40.26과 qwen3 4B로 실제로 받은 결과예요."


def term(rows, y=200, max_h=660, hi=50, keep=(), title="터미널", sid="", w=1728, x=96):
    """The biggest terminal that fits max_h, in sizes that are multiples of 5 (the marks stay on their words)."""
    pat = "|".join([re.escape(k) for k in keep] + [r"\s+", r"\S+"])
    for fs in range(hi, 19, -5):
        out = []
        for kind, text in rows:
            cur, pre = "", "$ " if kind == "cmd" else ""
            for tok in re.findall(pat, text.rstrip()):
                if cur.strip() and tw(pre + (cur + tok).rstrip(), fs) > w - 52:
                    out.append((kind, cur.rstrip()))
                    cur, pre, kind, tok = "", "", "cmd2" if kind == "cmd" else kind, tok.lstrip()
                cur += tok
            out.append((kind, cur.rstrip()))
        if 86 + len(out) * fs * 1.5 <= max_h or fs == 20:
            return Term(x, y, w, out, fs=fs, title=title, sid=sid)


def big(x, y, text, color, order=None, size=40, mono=False, w=None):
    ws = f"width:{w}px;word-break:keep-all;" if w else "white-space:nowrap;"
    return p(f"position:absolute;left:{x}px;top:{y}px;{ws}font-family:{MONO if mono else SANS};font-size:{size}px;font-weight:700;line-height:1.4;color:{color}", text, fade(order) if order else "")


# the file before anybody changed it (the agent's "old_string" in 200-agent.txt holds the same lines)
OLD = '''from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

answer = client.chat.completions.create(
    model="qwen3:4b-instruct-2507-q4_K_M",
    messages=[{"role": "user", "content": "모집은 언제까지예요?"}],
)
print(answer.choices[0].message.content)'''
edits = {}
for name in ("agent-short",):
    line = next(l for l in O(name).split("\n") if l.startswith("[도구] Edit "))
    edits[name] = json.loads(line[len("[도구] Edit "):])
    assert edits[name]["old_string"] in OLD
LONG = "https://bedrock-mantle.ap-northeast-1.api.aws/v1"
# the long address is cut with "…" on the slides (the notes say so); nothing else of the edited file changes
# the file the agent really left behind (its answer showed another one)
MADE = O("agent-runs").split("[ask.py]\n")[1].replace(LONG, "https://…/v1")
AFTER = {k: OLD.replace(v["old_string"], v["new_string"]).replace(LONG, "https://…/v1") for k, v in edits.items()}

# cover ---------------------------------------------------------------------------------------------------------------
art = []
for k, (n, v, c) in enumerate((("주소", "MODEL_URL", URL), ("키", "MODEL_KEY", KEY), ("모델 이름", "MODEL_NAME", NAME))):
    y = 310 + k * 150
    art.append(f'<div{rise(1)}{DELAY(k * 90)} style="position:absolute;left:1120px;top:{y}px;width:660px;height:116px;box-sizing:border-box;border-radius:16px;border:4px solid {lt(c)};background:#252C3A;'
               f'display:flex;align-items:center;justify-content:space-between;padding:0 32px">' + p(f"font-size:38px;font-weight:900;color:{lt(c)}", n)
               + p(f"font-family:{MONO};font-size:40px;font-weight:700;color:#F6F5F1", v) + '</div>')
d.cover(["모델", "빌려 쓰기"], ["코드는 그대로 두고 세 가지만 바꿔서", "클라우드의 모델을 불러요"], art,
        "지금까지 모델은 내 컴퓨터의 Ollama가 돌렸어요. 오늘은 클라우드가 빌려주는 큰 모델을 불러요. AWS는 Amazon Bedrock, GCP는 Gemini platform이에요. 부르는 코드는 거의 같아요. 바뀌는 것은 주소, 키, 모델 이름 세 가지예요. 이 세 가지를 코드 밖으로 빼고, 어느 회사의 모델을 어느 나라에서 돌릴지 고르는 기준을 배워요. 실습은 로컬 모델로 하니 계정과 카드가 없어도 돼요.")

# part 1 --------------------------------------------------------------------------------------------------------------
o = d.page("hook", "1. 들어가기", "이 코드로 클라우드의 모델을 부르려면 어디를 고칠까요?")
c = Code(96, 200, 1728, OLD, title="ask.py · 로컬 모델용", lang="py", fs=35, sid="hook")
o.append(c.html())
o.append(c.mark(2, 2, "http://localhost:11434/v1", URL, alpha=0.39))
o.append(c.mark(2, 2, "ollama", KEY, nth=0, alpha=0.39))
o.append(c.mark(2, 5, "qwen3:4b-instruct-2507-q4_K_M", NAME, alpha=0.39))
o.append(big(96, 200 + c.h + 40, f'<span style="color:{URL}">주소</span>, <span style="color:{KEY}">키</span>, <span style="color:{NAME}">모델 이름</span>. 이 세 곳뿐이에요.', INK, 2, 44))
d.save("hook", o, "LLM API와 프롬프팅에서 쓰던 코드예요. OpenAI 클라이언트로 내 컴퓨터의 Ollama를 불러요. 이 코드로 클라우드의 모델을 부르고 싶어요. 어디를 고쳐야 할까요? 잠깐 찾아봐요. 답은 세 곳이에요. 어디로 보낼지 정하는 주소, 나를 증명하는 키, 그리고 모델 이름이에요. 나머지 줄은 한 글자도 안 바뀌어요. Bedrock과 Gemini platform이 모두 같은 모양의 주소를 열어 두었기 때문이에요. 이 세 곳은 수업이 끝날 때까지 같은 색으로 나와요. 보라색은 주소, 주황색은 키, 청록색은 모델 이름이에요.", part=("p1", "들어가기"))

o = d.page("pair", "1. 들어가기", "Bedrock과 Gemini platform은 여러 회사의 모델을 빌려줘요")
R = [["예전 이름", "그대로예요", "Vertex AI"], ["자기 모델", "Nova", "Gemini"], ["다른 회사 모델", "Claude, gpt-oss, Llama 등", "Claude, Llama 등"], ["권한", "IAM 정책", "IAM 역할"], ["키", "API 키, 역할의 임시 키", "한 시간짜리 토큰"]]
o.append(pairs(96, 205, 1728, R, 1, "", 36, 118, 0.24))
o.append(caption(205 + 106 + 5 * 118 + 26, "Claude처럼 두 곳에 모두 있는 모델도 있어요.", 2, size=34))
d.save("pair", o, "두 서비스는 모델을 모아 둔 상점이라고 생각하면 돼요. AWS의 상점은 Amazon Bedrock이고, GCP의 상점은 Gemini platform이에요. Vertex AI라고 적힌 글을 만나면 같은 곳의 예전 이름이에요. 자기 회사가 만든 모델도 있고, 다른 회사의 모델도 함께 팔아요. 권한은 8강에서 배운 IAM을 그대로 써요. 표의 역할이라는 말이 AWS와 GCP에서 다른 뜻이었던 것 기억하죠. 키 줄은 뒤에서 따로 봐요.")

o = d.page("direct", "1. 들어가기", "이미 쓰는 클라우드라면 가입과 청구서를 새로 안 만들어요")
for k, (h, c_, its) in enumerate((("모델 회사와 직접", GRAY, ("회사마다 가입해요", "회사마다 키와 청구서가 생겨요", "새 모델과 새 기능이 먼저 나와요")),
                                  ("클라우드에서 빌리기", OK, ("쓰던 계정 그대로예요", "권한과 청구서가 한곳에 모여요", "늦게 들어오거나 없는 기능이 있어요")))):
    x = 96 + k * 884
    o.append(big(x, 215, h, c_, k + 1, 46))
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:300px;width:844px;height:6px;border-radius:3px;background:{c_}"></div>')
    for j, t_ in enumerate(its):
        good = (k == 0) == (j == 2)
        o.append(p(f"position:absolute;left:{x}px;top:{345 + j * 110}px;font-size:40px;font-weight:700;line-height:1.4;color:{OK if good else INK}", t_, rise(k + 1) + DELAY(j * 80)))
o.append(caption(730, "확인한 Claude 모델은 Bedrock과 Gemini platform의 토큰 값이 같았어요.", 3, size=38))
o.append(why("서버를 이미 클라우드에 뒀다면 모델 하나 때문에 계약을 늘리지 않아요", 4))
d.save("direct", o, "모델 회사의 API를 바로 쓰면 되는데 왜 클라우드를 거칠까요? 모델 회사와 직접 하면 회사마다 가입하고, 키와 청구서가 하나씩 늘어요. 클라우드에서 빌리면 이미 쓰는 계정, 권한, 청구서를 그대로 써요. 회사에서 클라우드로 모델을 부르는 가장 흔한 까닭이 이거예요. 대신 새 모델이 늦게 들어오거나, 모델 회사에만 있는 기능이 빠질 수 있어요. 갓 나온 모델을 그날 써야 하면 직접 가는 쪽이 나아요. 초록색 글자가 각 방법의 나은 점이에요. 값은 12강 견적에서 숫자로 봐요.")

# part 2 --------------------------------------------------------------------------------------------------------------
o = d.page("envcode", "2. 세 가지를 코드 밖으로", "코드에는 값 대신 이름만 적어요")
ask = src(HERE, "project", "ask.py")
c = Code(96, 200, 1728, ask, title="ask.py", lang="py", fs=25, sid="envcode")
o.append(c.html())
i, j = c.find("client = OpenAI("), c.find("model=os")
o.append(c.mark(1, i, 'os.environ["MODEL_URL"]', URL, alpha=0.39))
o.append(c.mark(1, i, 'os.environ["MODEL_KEY"]', KEY, alpha=0.39))
o.append(c.mark(1, j, 'os.environ["MODEL_NAME"]', NAME, alpha=0.39))
o.append(c.tag(1, j, "주소, 키, 모델 이름을 실행할 때 읽어요", INK, size=30))
k = c.find("answer.usage")
o.append(c.under(2, k, "answer.usage.prompt_tokens, answer.usage.completion_tokens", OK))
o.append(c.tag(2, k, "입력, 출력 토큰 수", OK, size=30))
o.append(caption(200 + c.h + 36, "이제 이 파일은 어느 모델을 부르는지 몰라요. 그래서 고칠 일도 없어요.", 3, size=36))
d.save("envcode", o, "실습의 ask.py예요. 값이 있던 세 자리에 os.environ이 들어갔어요. 환경 변수에서 이름으로 값을 꺼내는 코드예요. 이 파일만 봐서는 어느 모델을 부르는지 알 수 없어요. 모르는 게 좋은 거예요. 모델을 바꿔도 코드를 안 고치니까요. 마지막 줄은 입력 토큰과 출력 토큰의 수예요. 클라우드에서는 이 두 숫자에 값이 매겨지니 처음부터 찍어 두는 버릇을 들여요.", part=("p2", "세 가지를 코드 밖으로"))

o = d.page("local", "2. 세 가지를 코드 밖으로", "로컬 모델의 값을 담은 파일로 실행해요")
c = Code(96, 200, 1728, src(HERE, "project", "local.env"), title="local.env", lang="txt", fs=40, sid="local")
o.append(c.html())
for w_, col in (("http://localhost:11434/v1", URL), ("ollama", KEY), ("qwen3:4b-instruct-2507-q4_K_M", NAME)):
    o.append(c.mark(1, None, w_, col, alpha=0.39))
t = term(rows_of(O("01")), y=200 + c.h + 36, max_h=330, hi=40, sid="local")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.mark(2, 0, "--env-file local.env", INK, alpha=0.3))
o.append(t.box(3, 2, "57 15", OK))
o.append(t.tag(3, 2, "입력 57토큰, 출력 15토큰", OK, size=32))
o.append(caption(200 + c.h + 36 + t.h + 30, "uv run의 --env-file이 이 파일의 세 줄을 환경 변수로 넣어 줘요.", 4, size=34))
d.save("local", o, "로컬 모델의 값은 local.env에 있어요. 주소는 내 컴퓨터의 11434번, 키는 아무 글자나 되니 ollama, 모델 이름은 우리가 쓰던 qwen3 4B예요. uv run 뒤에 env-file을 붙이면 이 세 줄이 환경 변수가 돼요. 답은 한 문장으로 왔고, 아래에 토큰 수가 찍혔어요. 입력이 57, 출력이 15예요. 물어본 말은 짧은데 입력이 57인 까닭은 시스템 프롬프트도 함께 가서예요." + RUNN)

o = d.page("noenv", "2. 세 가지를 코드 밖으로", "파일을 안 주면 부르기도 전에 멈춰요")
t = term(rows_of(O("03")), max_h=330, hi=50, sid="noenv")
o.append(f'<div id="ne">' + t.html() + '</div>')
o.append(t.box(1, 1, "'MODEL_URL'", ERR))
y = 200 + t.h + 70
o.append(big(96, y, "비어 있는 이름을 알려 줘요. 코드가 틀린 것이 아니에요.", INK, 2, 42))
o.append(big(96, y + 120, "uv run --env-file local.env ask.py", OK, 3, 44, mono=True))
o.append(tag(1090, y + 152, "빠뜨린 부분을 넣어요", OK, 3, 34))
o.append(caption(y + 260, "기본값을 적어 두지 않은 것은 일부러예요. 엉뚱한 모델을 모르고 부르는 것보다 멈추는 편이 나아요.", 4, size=34))
d.save("noenv", o, "env-file을 빼먹고 실행하면 KeyError, 그리고 MODEL_URL이라고 나와요. 환경 변수에 그 이름이 없다는 뜻이에요. 앞줄의 긴 오류는 잘라 내고 마지막 줄만 보여 줬어요. 이 오류는 모델 서버에 닿기 전에 내 컴퓨터에서 난 거예요. 코드를 고치지 말고 명령에 env-file을 넣어요. 값이 없을 때 로컬 모델을 쓰라고 기본값을 적어 둘 수도 있어요. 그러면 서버에 올렸는데 설정이 빠진 것을 모르고 지나갈 수 있어서 여기서는 멈추게 뒀어요.")

# part 3 --------------------------------------------------------------------------------------------------------------
o = d.page("swap", "3. 클라우드로 바꾸면", "ask.py는 그대로 두고 파일만 바꿔요")
FILES = [("local.env", "로컬 모델", ME, "local.env"), ("bedrock.env", "Amazon Bedrock", AWS, "bedrock.env.example"), ("gcp.env", "GCP Gemini platform", GCP, "gcp.env.example")]
for k, (f, n, c_, path) in enumerate(FILES):
    y = 200 + k * 250
    vals = [l.split("=", 1) for l in src(HERE, "project", path).split("\n")]
    o.append(f'<div{rise(k + 1)} style="position:absolute;left:96px;top:{y}px;width:1728px;height:232px;box-sizing:border-box;border-radius:16px;background:#FFFFFF;border:2px solid {LINE};border-left:16px solid {c_}"></div>')
    o.append(big(140, y + 16, f'{f} <span style="color:{INK};font-family:{SANS};font-size:30px">&#160; {n}</span>', c_, k + 1, 36, mono=True))
    for j, ((a, b), col) in enumerate(zip(vals, (URL, KEY, NAME))):
        o.append(big(140, y + 76 + j * 46, e(a), SUB, k + 1, 25, mono=True))
        o.append(big(320, y + 76 + j * 46, e(b), col, k + 1, 25, mono=True))
d.save("swap", o, "세 파일을 나란히 봐요. 맨 위가 지금까지 쓴 로컬 파일이에요. 가운데가 Bedrock, 아래가 Gemini platform이에요. 세 줄의 이름은 같고 값만 달라요. 색을 따라 세로로 견줘 봐요. 보라색 주소를 보면 Bedrock은 주소 안에 도쿄 리전인 ap-northeast-1이 들어 있고, GCP 주소에는 프로젝트 이름과 global이 들어 있어요. 이 글자가 4파트에서 볼 처리 지역이에요. 키 자리에는 한글로 자리만 표시해 뒀어요. 진짜 키는 화면에도 Git에도 올리지 않아요. Bedrock 주소는 진짜 계정에서 불러 봤고, 서울이 아니라 도쿄인 까닭은 4파트에서 봐요. GCP 주소는 문서로 확인했어요.", part=("p3", "클라우드로 바꾸면"))

o = d.page("wrong", "3. 클라우드로 바꾸면", "모델 이름 하나만 틀려도 답이 안 와요")
o.append(chip(96, 210, "주소: 내 컴퓨터의 Ollama", URL, mono=False, fs=34))
o.append(chip(546, 210, "키: ollama", KEY, mono=False, fs=34))
o.append(chip(788, 210, "모델 이름: Bedrock의 것", ERR, mono=False, fs=34))
t = term(rows_of(O("02")), y=320, max_h=420, hi=45, keep=["'openai.gpt-oss-120b' not found"], sid="wrong")
o.append(f'<div id="wr">' + t.html() + '</div>')
o.append(shake(1, "wr"))
o.append(t.box(2, None, "404", ERR))
o.append(t.mark(3, None, "openai.gpt-oss-120b", NAME, alpha=0.39))
o.append(caption(320 + t.h + 50, "서버에는 닿았어요. 그 서버에 그런 이름의 모델이 없다는 답이에요.", 4, size=42))
o.append(caption(320 + t.h + 150, "클라우드 주소에 qwen3 이름을 남겨 둬도 같은 까닭으로 막혀요.", 5, color=SUB, size=38))
d.save("wrong", o, "셋 가운데 하나를 빠뜨리면 어떻게 될까요? 클라우드에서 해 보기 전에 로컬에서 흉내 내 봐요. 주소와 키는 로컬 그대로 두고, 모델 이름만 Bedrock의 이름으로 바꾼 wrong.env를 만들었어요. 결과는 404, model not found예요. 404는 서버가 대답을 했다는 뜻이에요. 그러니 주소는 맞아요. 이름표가 틀린 거예요. 반대로 클라우드 주소에 qwen3 이름을 그대로 두어도 같은 종류의 오류가 나요. 마지막 파트에서 에이전트가 바로 이 실수를 해요." + RUNN)

o = d.page("naming", "3. 클라우드로 바꾸면", "모델 이름을 짓는 법이 서버마다 달라요")
N3 = [("Ollama", ME, "qwen3:4b-instruct-2507-q4_K_M", "이름 : 크기와 판"), ("Bedrock", AWS, "openai.gpt-oss-120b", "회사 . 이름"), ("Gemini platform", GCP, "google/gemini-3.5-flash", "회사 / 이름")]
for k, (n, c_, v, r) in enumerate(N3):
    y = 220 + k * 205
    o.append(big(96, y + 28, n, c_, k + 1, 42))
    o.append(p(f"position:absolute;left:520px;top:{y}px;font-family:{MONO};font-size:50px;font-weight:700;line-height:1.4;color:{INK};white-space:nowrap", v, rise(k + 1)))
    o.append(big(520, y + 84, r, SUB, k + 1, 34))
    o.append(f'<div style="position:absolute;left:96px;top:{y + 170}px;width:1728px;height:2px;background:{LINE}"></div>')
o.append(caption(860, "외우지 말고 그 서비스의 모델 목록에서 복사해요. 목록은 몇 달 만에 바뀌어요.", 4, size=38))
d.save("naming", o, "이름 짓는 법이 서버마다 달라요. Ollama는 이름 뒤에 쌍점을 찍고 크기와 판을 적어요. Bedrock은 회사 이름을 앞에 두고 점으로 이어요. bedrock-runtime으로 시작하는 다른 주소에서는 끝에 버전까지 붙으니, 주소와 이름은 같은 쪽 것끼리 써요. Gemini platform은 회사 이름과 빗금이에요. 그래서 이름만 봐도 어느 서버의 것인지 짐작할 수 있어요. 직접 치면 틀리기 쉬우니 서비스의 모델 목록 화면에서 복사해요. 모델은 몇 달이면 새 판이 나오고 옛 판이 내려가요. 코드 밖에 빼 두었으니 이름이 바뀌어도 파일 한 줄만 고쳐요.")

o = d.page("listscr", "3. 클라우드로 바꾸면", "Bedrock의 일부 Claude는 사용 목적을 먼저 내야 해요")
s = Pic(HERE, "aws-models", 96, 180, 1120, "AWS · Bedrock Model catalog", AWS)
g = Pic(HERE, "gcp-models", 1264, 180, 560, "GCP · 모델 가든", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 4, 128, 719, 260, ERR))
o.append(points(96, 690, 1728, [("Claude Opus 4.7보다 먼저 나온 모델은 계정마다 한 번 내요", "내기 전에 부르면 권한을 다 줘도 거절돼요. 적은 내용은 Anthropic에도 전해져요.", ERR)], 1, 42, 36))
o.append(caption(890, "모델 이름은 두 목록에서 복사해요. 목록의 개수는 찍은 날의 것이고 자주 바뀌어요.", 2, size=36))
d.save("listscr", o, "모델 이름을 복사할 목록 화면이에요. 왼쪽 Bedrock 목록 위에 노란 알림이 있어요. Anthropic 모델을 처음 쓰는 고객은 사용 목적을 적어 내라는 안내예요. 계정마다 한 번, 회사라면 관리 계정에서 한 번이에요. 화면에는 안 적혀 있지만 공식 문서를 보면 Claude Opus 4.7보다 먼저 나온 모델에만 필요해요. Sonnet 4.6이나 Haiku 4.5가 그래요. 이걸 빼먹으면 정책을 아무리 고쳐도 거절돼요. 회사 이름 같은 내용이 Anthropic에도 전해지니 회사 계정이면 담당자에게 먼저 물어요. 오른쪽은 GCP의 모델 가든이에요. 구글 모델, 파트너 모델, 직접 배포하는 모델로 나뉘어요. Claude는 파트너 모델에 있어요. 목록의 숫자는 찍은 날의 것이에요." + SEEN)

o = d.page("askscr", "3. 클라우드로 바꾸면", "두 콘솔에서 같은 질문을 먼저 해 볼 수 있어요")
s = Pic(HERE, "aws-nova", 96, 180, 840, "AWS · Bedrock의 Nova Lite", AWS)
g = Pic(HERE, "gcp-gemini", 984, 180, 840, "GCP · Gemini platform의 Gemini", GCP)
o += [s.html(), g.html()]
o.append(s.box(1, 444, 2, 834, 38, AWS))
o.append(g.box(2, 200, 270, 352, 310, GCP))
o.append(points(96, 580, 820, [("입력 67, 출력 33", "토큰 수가 답 위에 바로 나와요. 이 두 숫자에 값이 매겨져요.", AWS)], 1, 42, 34))
o.append(points(984, 580, 820, [("답은 14토큰", "먼저 3초 동안 생각했어요. 생각한 토큰도 출력 요금으로 셈해요.", GCP)], 2, 42, 34))
o.append(caption(820, "모델을 고르기 전에 내 질문으로 몇 번 물어봐요. 여기서 묻는 것도 토큰 값이 나가요.", 3, color=ERR, size=36))
d.save("askscr", o, "코드를 쓰기 전에 콘솔에서 모델에게 물어볼 수 있어요. 우리 ask.py와 같은 안내문과 같은 질문을 두 곳에 넣었어요. 둘 다 13일까지라고 맞게 답했어요. 봐야 할 것은 작은 숫자예요. Bedrock은 입력과 출력 토큰 수를 답 위에 보여 줘요. Gemini platform은 답이 14토큰이라고 나오고, 그 전에 3초 동안 생각했다고 해요. 생각한 토큰도 출력 요금으로 셈해요. 한 번씩만 물어본 것이라 어느 쪽이 빠르다고 말할 수는 없어요. 콘솔이 만들어 주는 코드를 복사할 때는 켜진 도구를 봐요. GCP 화면에서는 검색과 지도 도구가 처음부터 켜져 있었어요. 쓰지 않으면 빼고 복사해요." + SEEN2)

# part 4 --------------------------------------------------------------------------------------------------------------
o = d.page("where", "4. 어느 나라에서 처리되나요", "서울에 보낸 질문이 서울에서 처리된다는 보장은 없어요")
W = [("리전 안", OK, ["서울"], "보낸 리전에서만 처리해요"), ("지역 묶음", OR, ["아시아", "아시아", "아시아"], "묶음 안의 한 곳이 처리해요"), ("전역", ERR, ["아시아", "유럽", "미국", "…"], "전 세계에서 빈 곳이 처리해요")]
for k, (n, c_, bx, s_) in enumerate(W):
    y = 215 + k * 215
    o.append(big(96, y + 34, n, c_, k + 1, 46))
    o.append(nbox(400, y + 14, 260, 110, "서울에 질문", INK, order=k + 1, fs=36, mono=False))
    o.append(arrow(676, y + 69, 796, y + 69, c_, k + 1, 6, 20))
    bw = 1008 // len(bx) - 16 if len(bx) > 1 else 240
    for j, b_ in enumerate(bx):
        o.append(nbox(816 + j * (bw + 16), y + 14, bw, 110, b_, c_, order=k + 1, fs=36, mono=False, attrs=DELAY(j * 80)))
    o.append(big(816, y + 134, s_, SUB, k + 1, 32))
o.append(caption(872, "최신 모델일수록 전역만 될 때가 많아요. 부르기 전에 모델 설명에서 확인해요.", 4, size=36))
d.save("where", o, "주소에 서울이 적혀 있으면 서울에서 처리될까요? 꼭 그렇지 않아요. 방식이 세 가지예요. 리전 안은 보낸 리전에서만 처리해요. 지역 묶음은 아시아처럼 가까운 리전 여러 곳을 묶어 두고 그중 빈 곳이 처리해요. 전역은 전 세계 어디서든 빈 곳이 처리해요. 넓게 묶을수록 빈자리가 많아서 막히는 일이 적어요. 대신 질문이 나라 밖으로 나가요. 갓 나온 모델은 전역만 지원하는 때가 많고, 지역을 정하면 값이 조금 더 붙는 모델도 많아요. 우리가 예로 든 gpt-oss-120b는 문서에 리전 안에서 처리한다고 적혀 있어요. 정말 그런지 다음 장에서 불러 봐요.", part=("p4", "어느 나라에서 처리되나요"))

o = d.page("regionscr", "4. 어느 나라에서 처리되나요", "문서에 된다고 적혀 있어도 한 번 불러 봐요")
s = Pic(HERE, "aws-region", 96, 180, 1500, "AWS · 같은 코드로 gpt-oss-120b를 두 리전에서 불렀어요", AWS)
o.append(s.html())
o.append(s.box(1, 22, 42, 236, 70, ERR))
o.append(s.box(2, 22, 72, 236, 100, OK))
o.append(points(96, 520, 820, [("서울은 답이 오지 않았어요", "문서의 표에는 서울도 된다고 적혀 있었어요.", ERR)], 1, 44, 36))
o.append(points(1004, 520, 820, [("도쿄는 바로 답했어요", "그래서 앞의 bedrock.env에는 도쿄 주소를 적었어요.", OK)], 2, 44, 36))
o.append(caption(740, "도쿄로 보내면 질문이 한국 밖에서 처리돼요. 개인 정보는 넣지 않아요.", 3, color=ERR, size=40))
o.append(why("지역을 정한 뒤 실제로 한 번 불러 봐야 설계가 끝나요", 4))
d.save("regionscr", o, "같은 코드로 리전만 바꿔 두 번 불렀어요. ap-northeast-2는 서울, ap-northeast-1은 도쿄예요. 공식 문서의 표에는 gpt-oss-120b가 두 곳 모두 된다고 적혀 있어요. 그런데 이날 이 계정에서 서울은 기다려도 답이 안 왔고, 도쿄는 바로 답했어요. 문서가 틀렸다고 말하는 건 아니에요. 계정이나 날짜에 따라 다를 수 있어요. 그러니 서비스를 설계하기 전에 내 계정으로 한 번 불러 봐요. 우리 예시 주소가 도쿄인 까닭도 이거예요. 도쿄로 보내면 질문이 한국 밖으로 나가요. 신청서 같은 개인 정보를 보내야 한다면 서울에서 실제로 답하는 모델을 찾아 바꿔요." + SEEN2)

o = d.page("data", "4. 어느 나라에서 처리되나요", "질문에 무엇이 들었는지 보고 방식을 정해요")
DR = [["신청자 이름과 전화번호가 든 신청서", "리전 안", "나라 밖으로 보내면 안 되는 약속이 있어요"], ["모임 회의록 요약", "지역 묶음", "멀지 않은 곳이면 괜찮다고 팀이 정했어요"], ["이미 올린 모집 공고 다듬기", "전역", "누구나 볼 수 있는 글이에요"]]
o.append(table(96, 220, 1728, [("보내는 글", 700), ("고를 방식", 300), ("까닭", 728)], DR, fs=36, rowh=150, attrs=STAGGER(1, 90), colors={(0, 1): OK, (1, 1): OR, (2, 1): ERR}))
o.append(caption(220 + table_h(DR, 150) + 60, "처리 지역은 모델을 고르기 전에 정해요. 그래야 쓸 수 있는 모델이 추려져요.", 2, size=40))
d.save("data", o, "무엇을 보내느냐로 정해요. 신청서에는 이름과 전화번호가 들어 있어요. 이런 개인 정보를 나라 밖으로 보내려면 법과 회사 규칙을 먼저 봐야 해요. 그래서 리전 안이 되는 모델을 골라요. 회의록은 팀이 정하기 나름이에요. 이미 공개된 모집 공고라면 전역도 괜찮아요. 순서가 중요해요. 마음에 드는 모델을 먼저 고르고 나중에 지역을 보면, 서울에서 안 되는 모델이라 처음부터 다시 하게 돼요. 이 표의 상황은 연습용으로 지은 예예요.")

o = d.page("pick", "4. 어느 나라에서 처리되나요", "서버와 모델은 따로 골라도 돼요")
PK = [["연습이거나 데이터를 밖에 못 보내요", "로컬 모델"], ["회사가 이미 클라우드를 써요", "그 클라우드의 모델 서비스"], ["데이터가 한국 안에서만 처리돼야 해요", "서울에서 실제로 답한 모델"], ["갓 나온 모델을 바로 써야 해요", "모델 회사의 API"]]
o.append(table(96, 220, 1728, [("상황", 860), ("고를 것", 868)], PK, fs=40, rowh=125, attrs=STAGGER(1, 80), colors={(0, 1): ME, (1, 1): AWS, (2, 1): OK, (3, 1): GRAY}))
o.append(caption(220 + table_h(PK, 125) + 50, "앱은 Cloud Run에 두고 모델은 Bedrock에서 불러도 돼요. 바꾸는 것은 파일 세 줄이에요.", 2, size=38))
d.save("pick", o, "네 가지 상황으로 모았어요. 연습이거나 데이터를 밖에 전혀 못 보내면 지금처럼 로컬 모델이에요. 회사가 이미 클라우드를 쓰면 그 클라우드의 서비스부터 봐요. 한국 안에서만 처리해야 하면 서울 리전 안에서 처리하고 실제로 답도 오는 모델로 좁혀요. 갓 나온 모델이 필요하면 모델 회사로 직접 가요. 서버와 모델이 같은 회사일 필요는 없어요. 코드에서 세 가지를 빼 두었으니 나중에 바꾸기도 쉬워요. 토큰 값은 12강에서 서버 값과 함께 셈해요.")

# part 5 --------------------------------------------------------------------------------------------------------------
o = d.page("keys", "5. 키와 권한", "서버에 올릴 때는 키 파일을 가져가지 않아요")
K3 = [["내 컴퓨터에서 한 번", "Bedrock API 키 (기한을 짧게)", "gcloud auth print-access-token"], ["클라우드의 서버에서", "서버에 붙인 역할", "서버에 붙인 서비스 계정"], ["서버의 가장 작은 권한", "모델 부르기와 API 키 쓰기만", "모델을 부르는 역할만"]]
o.append(pairs(96, 215, 1728, K3, 1, "", 34, 140, 0.24))
y = 215 + 128 + 3 * 140 + 50
o.append(big(96, y, ".env 파일은 .gitignore와 .dockerignore에 함께 넣어요.", ERR, 2, 40))
o.append(why("붙인 신분은 임시 키를 저절로 받아서 새어 나갈 파일이 없어요", 3))
d.save("keys", o, "키 이야기는 8강과 이어져요. 내 컴퓨터에서 한 번 해 볼 때, Bedrock은 콘솔에서 API 키를 만들어요. 짧은 키와 긴 키가 있으니 짧은 것을 골라요. GCP는 gcloud 명령이 한 시간짜리 토큰을 줘요. 한 시간이 지나면 401이 나오는데 고장이 아니라 끝난 거예요. 서버에 올릴 때는 이 파일을 가져가지 않아요. 서버에 역할이나 서비스 계정을 붙이면 임시 키를 저절로 받아요. 그때 붙이는 권한도 모델을 부르는 것만으로 좁혀요. Bedrock은 모델을 부르는 CreateInference와, API 키로 부르게 해 주는 CallWithBearerToken이에요. 우리 ask.py는 키를 받는 코드라서 서버에서도 역할로 짧은 키를 만들어 넣어요. 그래서 둘 다 필요해요. 빨간 줄은 5강에서 배운 거예요. 이미지에 env 파일이 들어가면 이미지를 받은 사람이 모두 키를 봐요.", part=("p5", "키와 권한"))

o = d.page("apikeyscr", "5. 키와 권한", "Bedrock의 API 키는 짧은 것과 긴 것이 있어요")
s = Pic(HERE, "aws-apikeys", 96, 180, 1600, "AWS · Bedrock API keys", AWS)
o.append(s.html())
o.append(s.box(1, 4, 2, 352, 220, OK))
o.append(points(96, 770, 820, [("Short-term", "콘솔 로그인이 끝나면 같이 끝나요. 길어도 12시간이에요. 연습에는 이걸 써요.", OK)], 1, 44, 36))
o.append(points(1004, 770, 820, [("Long-term", "12시간보다 길게 살아요. AWS도 시험해 볼 때만 쓰라고 적어 뒀어요.", ERR)], 2, 44, 36))
d.save("apikeyscr", o, "Bedrock에서 API 키를 만드는 화면이에요. 두 가지가 있어요. 왼쪽 짧은 키는 콘솔에 로그인한 시간이 끝나면 같이 끝나고, 길어도 12시간이에요. 만든 리전에서만 쓸 수 있으니, 도쿄 주소를 부를 거라면 콘솔을 도쿄로 바꾸고 만들어요. 오른쪽 긴 키는 12시간보다 오래 살아요. AWS가 화면에 직접 시험해 볼 때만 쓰고 실제 서비스에는 쓰지 말라고 적어 뒀어요. 8강에서 본 것처럼 오래가는 키는 새어 나갔을 때 오래 위험해요. 연습은 짧은 키로 하고, 서버에 올릴 때는 역할을 붙여요." + SEEN)

o = d.page("gates", "5. 키와 권한", "오류 번호를 보면 어느 문에서 멈췄는지 알아요")
G4 = [("환경 변수", "KeyError", "파일을 안 줬어요", INK), ("키", "401", "틀렸거나 끝났어요", KEY), ("권한", "403", "그 모델을 부를 수 없어요", NET), ("모델 이름", "404", "그런 모델이 없어요", NAME)]
o.append(f'<div{WIPE(1)} style="position:absolute;left:96px;top:330px;width:1728px;height:12px;border-radius:6px;background:{LINE}"></div>')
for k, (n, m, s_, c_) in enumerate(G4):
    x = 96 + k * 440
    o.append(nbox(x, 270, 408, 130, n, c_, order=k + 1, fs=44, mono=False))
    o.append(p(f"position:absolute;left:{x}px;top:450px;width:408px;text-align:center;font-family:{MONO};font-size:64px;font-weight:700;color:{ERR}", m, rise(k + 1)))
    o.append(p(f"position:absolute;left:{x}px;top:560px;width:408px;text-align:center;font-size:34px;color:{INK}", s_, rise(k + 1)))
o.append(caption(700, "404까지 갔다면 앞의 세 문은 지나온 거예요. 모델 이름만 봐요.", 5, size=42))
o.append(caption(790, "권한을 넓히기 전에 번호부터 읽어요.", 5, color=ERR, size=38))
d.save("gates", o, "질문 하나가 답을 받기까지 문을 네 개 지난다고 생각해 봐요. 첫 문은 내 컴퓨터예요. 환경 변수가 없으면 KeyError예요. 둘째 문은 키예요. 키가 틀렸거나 GCP 토큰이 한 시간을 넘기면 401이에요. 셋째 문은 권한이에요. 누구인지는 알지만 그 모델을 부를 수 없으면 403이고, Bedrock에서는 AccessDeniedException이라는 이름이 붙어요. 넷째 문은 모델 이름이에요. 번호를 보면 어디를 고칠지 바로 알아요. 오늘 화면에서 직접 본 것은 KeyError와 404이고, 401과 403은 문서로 확인한 거예요. 서버에 따라 문의 순서는 조금 다를 수 있어요.")

# part 6 --------------------------------------------------------------------------------------------------------------
o = d.page("ag1", "6. 같은 일을 에이전트에게", "에이전트가 고친 코드예요. 틀린 두 곳을 찾아봐요")
c = Code(96, 200, 1728, AFTER["agent-short"], title="ask.py · 에이전트가 고친 뒤", lang="py", fs=30, sid="ag1")
o.append(c.html())
o.append(c.box(2, 2, '"${AWS_BEARER_TOKEN_BEDROCK}"', ERR))
o.append(c.box(3, 5, "qwen3:4b-instruct-2507-q4_K_M", ERR))
o.append(c.tag(3, 5, "로컬 모델 이름 그대로예요", ERR, size=30))
said = next(l for l in O("agent-short").split("\n") if l.startswith("[답]"))
said2 = next(l for l in O("agent-short").split("\n") if l.startswith("다른 줄은"))
t = term([("out", said.split(" 다음 내용을")[0]), ("out", said2)], y=200 + c.h + 36, max_h=250, hi=35, title="에이전트의 답", sid="ag1")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.mark(1, None, "Amazon Bedrock으로 수정했습니다.", OK, alpha=0.39))
o.append(t.mark(3, None, "다른 줄은 그대로 유지했습니다.", ERR, alpha=0.39))
d.save("ag1", o, "첫 장의 옛 코드를 에이전트에게 주고 Bedrock으로 바꾸라고 했어요. 부탁에 주소, 모델 이름, 환경 변수 이름을 모두 적어 줬어요. 답은 Amazon Bedrock으로 수정했습니다예요. 잠깐 멈추고 틀린 두 곳을 찾아봐요. 첫째는 키예요. 달러 표시와 중괄호가 글자 그대로 들어갔어요. 다음 장에서 돌려 봐요. 둘째는 모델 이름이에요. 여전히 qwen3예요. 답을 자세히 읽으면 다른 줄은 그대로 유지했다고 적혀 있어요. 바꿔 달라고 한 줄을 안 바꾸고 그대로 뒀다고 자랑처럼 말한 거예요. 세 번 돌려 세 번 모두 모델 이름을 못 바꿨어요. 화면의 답은 긴 답에서 두 줄만 옮겼고, 주소의 가운데는 점 세 개로 줄여 적었어요.", part=("p6", "같은 일을 에이전트에게"))

o = d.page("literal", "6. 같은 일을 에이전트에게", "파이썬은 문자열 속의 ${…}를 값으로 바꿔 주지 않아요")
t = term([("cmd", "export AWS_BEARER_TOKEN_BEDROCK=practice-key")] + rows_of(O("04")), max_h=360, hi=45, title="키 자리에 무엇이 들어갔는지 찍어 봤어요", sid="literal")
o.append(t.html())
o.append(t.mark(1, 0, "practice-key", KEY, alpha=0.39))
o.append(t.box(2, 2, "${AWS_BEARER_TOKEN_BEDROCK}", ERR))
y = 200 + t.h + 60
for k, (w_, v, c_, s_) in enumerate((("터미널", "$AWS_BEARER_TOKEN_BEDROCK", OK, "값으로 바꿔 줘요"), ("파이썬", 'os.environ["AWS_BEARER_TOKEN_BEDROCK"]', OK, "값을 꺼내요"), ("파이썬", '"${AWS_BEARER_TOKEN_BEDROCK}"', ERR, "글자 그대로예요"))):
    yy = y + k * 95
    o.append(big(96, yy, w_, SUB, 3, 34))
    o.append(big(290, yy, e(v), c_, 3, 35, mono=True))
    o.append(big(1240, yy, s_, INK, 3, 34))
o.append(caption(y + 310, "이대로 부르면 키가 틀렸다는 오류가 나요. 키를 새로 만들어도 안 풀려요.", 4, size=36))
d.save("literal", o, "키 자리에 무엇이 들어갔는지 직접 찍어 봤어요. 환경 변수에 practice-key라는 연습용 값을 넣어 두고, 에이전트가 쓴 줄로 클라이언트를 만든 다음 키를 출력했어요. practice-key가 아니라 달러 표시부터 중괄호까지 글자 그대로 나왔어요. 터미널에서는 달러 표시를 붙이면 값으로 바뀌어요. 파이썬 문자열은 그렇지 않아서 os.environ으로 꺼내야 해요. 에이전트는 두 언어의 습관을 섞어 쓴 거예요. 이런 실수는 눈으로 보면 그럴듯해서, 돌려 봐야 잡혀요.")

o = d.page("ag2", "6. 같은 일을 에이전트에게", "바꿀 줄을 글자까지 적어 줬더니 다른 곳이 망가졌어요")
top = "\n".join(MADE.split("\n")[:6])
c = Code(96, 200, 1728, top, title="ask.py · 규칙을 적어 준 뒤", lang="py", fs=25, sid="ag2")
o.append(c.html())
o.append(c.mark(1, 1, 'os.environ["AWS_BEARER_TOKEN_BEDROCK"]', OK, alpha=0.39))
o.append(c.mark(1, 5, "openai.gpt-oss-120b", OK, alpha=0.39))
o.append(c.box(3, 0, "import os", ERR))
o.append(c.tag(3, 0, "from openai import OpenAI가 있던 자리예요", ERR, size=30))
o.append(c.box(4, 2, "http://localhost:11434/v1", ERR))
o.append(c.tag(4, 2, "옛 줄이 남아서 이 주소로 가요", ERR, size=30))
t = term(rows_of(O("05")), y=200 + c.h + 36, max_h=260, hi=45, sid="ag2")
o.append(f'<div{rise(2)}>' + t.html() + '</div>')
o.append(t.box(2, None, "'OpenAI'", ERR))
o.append(caption(200 + c.h + 36 + t.h + 40, "두 번째는 줄 번호까지 적어 넣고, 세 번째는 하나도 못 고쳤어요. 답은 모두 \"고쳤어요\"였어요.", 5, size=38))
d.save("ag2", o, "그래서 바꿀 줄 세 개를 CLAUDE.md에 글자까지 적어 주고 다시 시켰어요. 초록색을 봐요. 키와 모델 이름을 이번에는 맞게 넣었어요. 그런데 돌려 보니 NameError가 나왔어요. OpenAI라는 이름이 없대요. 맨 위를 봐요. import os를 넣어 달라고 했더니, 원래 있던 from openai import OpenAI를 지우고 그 자리에 넣었어요. 하나가 더 있어요. 셋째 줄에 옛 client가 그대로 남았어요. import만 되살리면 뒤에 적은 줄이 이겨서 질문이 Bedrock이 아니라 내 컴퓨터로 가요. 내 컴퓨터에는 그 모델이 없으니 앞에서 본 404가 나와요. 에이전트는 답에 옛 줄이 없는 깨끗한 코드를 적어 놓고 모두 적용했다고 했어요. 답에 적힌 코드와 파일이 달랐던 거예요. 세 번 돌렸는데 망가진 모양이 모두 달랐어요. 두 번째는 화면에 보인 줄 번호까지 파일에 적어 넣었고, 세 번째는 파일을 한 글자도 못 고쳤어요. 그런데 세 번 모두 다 고쳤다고 답했어요. 규칙을 자세히 적는 것만으로는 모자라요. 화면은 고친 파일의 앞부분이고, 주소의 가운데는 줄여 적었어요.")

o = d.page("verify", "6. 같은 일을 에이전트에게", "\"고쳤어요\" 다음에 사람이 두 가지를 해요")
V = [("1", "git diff", "지운 줄까지 봐요. 빨간 줄에 import가 있으면 바로 보여요", ERR), ("2", "uv run ask.py", "한 번 불러 봐요. 답이 와야 끝난 거예요", OK)]
for k, (n, v, s_, c_) in enumerate(V):
    y = 225 + k * 200
    o.append(badge(96, y + 8, n, c_, k + 1, 84))
    o.append(big(220, y - 6, v, c_, k + 1, 48, mono=True))
    o.append(big(220, y + 76, s_, INK, k + 1, 36))
o.append(f'<div style="position:absolute;left:96px;top:640px;width:1728px;height:2px;background:{LINE}"></div>')
o.append(big(96, 680, "더 좋은 방법은 고칠 일을 없애는 거예요.", INK, 3, 46))
o.append(caption(770, "세 값이 코드 밖에 있으면 에이전트가 코드를 만질 까닭이 없어요. 파일 세 줄만 바꿔요.", 4, size=38))
d.save("verify", o, "에이전트가 다 했다고 하면 사람이 두 가지를 해요. 먼저 git diff를 봐요. 새로 들어온 줄만 보지 말고 지워진 줄을 봐요. 앞 장의 실수는 빨간 줄에 import가 있어서 바로 보여요. 그다음 실제로 한 번 불러요. 이 코드는 키를 AWS_BEARER_TOKEN_BEDROCK이라는 이름으로 읽으니, 계정이 있으면 그 이름으로 키를 넣고 돌려요. 계정이 없어도 NameError는 바로 보여요. 그런데 더 좋은 방법이 있어요. 2파트에서 한 것처럼 세 값을 처음부터 코드 밖에 두는 거예요. 그러면 모델을 바꾸는 일이 파일 세 줄을 바꾸는 일이 되고, 에이전트에게 코드를 맡길 일도 없어요.")

# wrap ----------------------------------------------------------------------------------------------------------------
d.trouble([["KeyError: 'MODEL_URL'", "--env-file을 빼먹었어요", "uv run --env-file local.env ask.py"], ["404 model … not found", "그 서버의 모델 이름이 아니에요", "모델 목록에서 이름을 복사해요"],
           ["401", "키가 틀렸거나 토큰이 한 시간을 넘겼어요", "새 토큰을 만들어 파일에 넣어요"], ["403 AccessDeniedException", "그 모델을 부를 권한이 없어요", "CreateInference와 CallWithBearerToken을 더해요"],
           ["NameError: name 'OpenAI'", "import 줄이 지워졌어요", "from openai import OpenAI를 되살려요"]],
          "위에서부터 문을 지나는 순서와 비슷하게 적었어요. KeyError는 파일을 안 준 거고, 404는 모델 이름이에요. 401은 키, 403은 권한이에요. GCP 토큰은 한 시간이면 끝나서 점심 먹고 오면 401이 나와요. 마지막 줄은 에이전트가 고친 파일에서 본 오류예요. 오류를 보고 권한부터 넓히지 않는 것, 8강에서 배운 그대로예요.",
          cols=(("메시지·증상", 620), ("원인", 560), ("해결", 548)), fs=30, rowh=124)
d.recap([("모델을 바꿔 쓸 때", "값을 코드 밖으로", "MODEL_URL · MODEL_KEY · MODEL_NAME", URL), ("클라우드로 옮길 때", "세 가지를 함께", "uv run --env-file bedrock.env ask.py", NAME), ("개인 정보를 보낼 때", "처리 지역 먼저", "리전 안 · 지역 묶음 · 전역", OK),
         ("서버에 올릴 때", "키 대신 신분", "AWS 역할 · GCP 서비스 계정", KEY), ("오류가 났을 때", "번호부터 읽기", "401 키 · 403 권한 · 404 이름", ERR), ("에이전트가 고쳤을 때", "지운 줄 보기", "git diff", AGENT)],
        "다음 강의에서는 이렇게 부르는 모델에 도구와 대화를 붙인 에이전트를 이미지로 묶어 클라우드에 올려요.",
        "오늘 한 일을 언제 쓰는지로 모았어요. 모델을 바꿀 일이 있으면 값을 코드 밖에 두고, 옮길 때는 세 가지를 함께 바꿔요. 개인 정보를 보낸다면 모델보다 처리 지역을 먼저 정해요. 서버에는 키 대신 신분을 붙이고, 오류가 나면 번호부터 읽어요. 에이전트가 고친 코드는 지운 줄을 봐요. 다음 강의는 에이전트예요. 오늘의 local.env가 그대로 다시 나와요.")
d.cheatsheet("모델 빌려 쓰기 한 장", ("바꾸는 것과 명령", ME, [("MODEL_URL", "어디로 보내나요. 리전이 들어 있어요"), ("MODEL_KEY", "나를 증명해요. 짧은 기한으로"), ("MODEL_NAME", "그 서버의 목록에서 복사해요"), ("--env-file", "uv run에 파일을 붙여 값을 넣어요"),
                                                ("print-access-token", "gcloud auth. 한 시간짜리 토큰")]),
             ("낱말", GCP, [("Amazon Bedrock", "AWS의 모델 서비스"), ("Gemini platform", "GCP의 모델 서비스. 옛 Vertex AI"), ("리전 안", "보낸 리전에서만 처리해요"), ("지역 묶음", "가까운 여러 리전 가운데 한 곳"), ("전역", "전 세계에서 빈 곳"),
                          ("CreateInference", "Bedrock에서 모델을 부르는 동작")]),
             "왼쪽은 바꾸는 세 가지와 명령이에요. 세 가지는 늘 함께 바꿔요. 오른쪽은 낱말이에요. Vertex AI라는 이름을 글에서 만나면 Gemini platform의 옛 이름이라고 읽어요. 처리 지역 세 가지는 개인 정보를 다루는 날 꼭 다시 봐요.", kw=(320, 300))

PARTS = [("Lightbulb", OR, "들어가기", "hook", "direct"), ("Code", ME, "세 가지를 코드 밖으로", "envcode", "noenv"), ("Cloud", AWS, "클라우드로 바꾸면", "swap", "askscr"),
         ("Search", OK, "어느 나라에서 처리되나요", "where", "pick"), ("Key", KEY, "키와 권한", "keys", "gates"), ("Chat", AGENT, "같은 일을 에이전트에게", "ag1", "verify")]
d.finish(["cover", "toc", "hook", "pair", "direct", "envcode", "local", "noenv", "swap", "wrong", "naming", "listscr", "askscr", "where", "regionscr", "data", "pick", "keys", "apikeyscr", "gates", "ag1", "literal", "ag2", "verify", "trouble", "recap", "cheatsheet"], PARTS,
         "1파트에서 바뀌는 세 곳을 찾고, 왜 클라우드에서 모델을 빌리는지 봐요. 2파트에서 세 값을 코드 밖으로 빼서 로컬 모델로 돌려요. 3파트는 파일만 바꿔 클라우드로 옮기는 법과 하나를 빠뜨렸을 때예요. 4파트는 질문이 어느 나라에서 처리되는지, 5파트는 키와 오류 번호예요. 6파트에서는 에이전트가 고친 코드의 실수를 찾아요.")
