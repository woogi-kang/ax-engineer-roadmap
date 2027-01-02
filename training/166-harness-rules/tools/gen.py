"""Generates every slide of "하네스 1: 규칙과 컨텍스트" (AI 에이전트와 하네스 2강) and slides/deck.json.

Story: a new conversation forgets what we asked yesterday, so the same request is typed again. A rule file says it once. Part 1 sets the
problem and the six parts of a harness. Part 2 runs Claude Code on a local Ollama model with no account (a 32K Modelfile, three environment
variables, show_run.py to read the stream). Part 3 asks the same thing with and without CLAUDE.md: python becomes uv run, 13000 becomes
13,000원 (six runs out of six on the server), and on the M1 Max three runs out of three skipped uv run, so a rule file is a request. Part 4 shows the rule file really is sent (no
tools, AGENTS.md alone, @AGENTS.md). Part 5 counts tokens: 1,945, 11,893 and 12,342 for the same greeting, and what is sent again on every call
and after a compact. Part 6 is how to write rules, part 7 a team repo and this repo's file.

Every terminal line is real: tools/gen_responses.py (166-01..08) ran Claude Code 2.1.353 against Ollama 0.40.25 with
qwen3-4b-32k (qwen3:4b-instruct-2507-q4_K_M with num_ctx 32768), an empty HOME, no account and no API key.
tools/gen_slides_extra.py (166-09) measured this repo's rule files with wc. Run on 2027-01-02, GitHub Actions, 4 CPUs.

Colors (the same role on all five decks of AI 에이전트와 하네스): the user's request orange OR, the agent or model teal
TEAL, tool calls purple PUR, rules (CLAUDE.md, AGENTS.md) blue BL, hooks, permissions and limits magenta MAG, results
green GR, errors and blocks red RED.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the rule file or one diagram; command chips are satellites
2. terms sit on the thing as leader tags and tints, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. when the output is the subject, real lines are the content, short and few; long answers are cut and the cut is said
5. a comparison changes one thing (the same request with and without CLAUDE.md, the same greeting with 0 and 22 tools)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "하네스 1: 규칙과 컨텍스트", subject="AI 에이전트와 하네스", n=2)
O = lambda k: read_out(HERE, k).replace("\t", "    ")  # noqa: E731
USER, AG, TOOL, RULE, LIM, RES, ERR = OR, TEAL, PUR, BL, MAG, GR, RED
RUNN = " 강의에 나오는 출력은 Claude Code 2.1.353과 로컬 모델 qwen3-4b-32k로 실제로 받은 결과예요. 에이전트는 실행할 때마다 다르게 움직일 수 있어서 여러분의 화면은 다를 수 있어요."
RULES = open(os.path.join(HERE, "..", "project", "CLAUDE.md.example"), encoding="utf-8").read()
RUN_ASK = "현재 폴더의 main.py를 실행하고, 출력된 합계를 알려 주세요."
RULE_ASK = "이 프로젝트에서 파이썬 파일은 어떤 명령으로 실행해요? 규칙에 적힌 대로 알려 주세요."
HELLO = "안녕하세요. 한 문장으로 인사해 주세요."
RUN_CMD = [("cmd", f'claude -p "{RUN_ASK}" --model qwen3-4b-32k \\'),
           ("cmd2", '  --tools Read,Bash --allowedTools "Bash(uv run *)" "Bash(python *)" "Bash(python3 *)" \\'),
           ("cmd2", "  --output-format stream-json --verbose | uv run show_run.py")]


def wrap_words(rows, fs, w):
    """Breaks long output rows at spaces, so no Korean word or phone number is cut in half (Term breaks by characters)."""
    out = []
    for kind, text in rows:
        cur = ""
        for k, word in enumerate(text.split(" ")):
            nxt = word if k == 0 else cur + " " + word
            if k and tw(nxt, fs) > w - 52:
                out.append((kind, cur))
                nxt = word
            cur = nxt
        out.append((kind, cur))
    return out


def strip(x, y, w, h, head, body, color, order, fs=28):
    """A light strip: a small colored head and one line of body text (HTML)."""
    return (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;padding:0 32px;'
            f'border-radius:16px;background:#FFFFFF;border:3px solid {color};display:flex;flex-direction:column;justify-content:center;gap:6px">'
            + p(f"font-size:22px;font-weight:700;color:{color}", e(head))
            + p(f"font-size:{fs}px;font-weight:700;color:{INK};white-space:nowrap", body) + '</div>')


def seg_bar(x, y, h, parts, order, scale, attrs=""):
    """A stacked horizontal bar: parts = [(tokens, color, text inside or '')]."""
    out = f'<div{WIPE(order)}{attrs} style="position:absolute;left:{x}px;top:{y}px;height:{h}px;display:flex;flex-direction:row;border-radius:10px;overflow:hidden">'
    for n, c, txt in parts:
        out += (f'<div style="width:{n * scale:.0f}px;height:{h}px;flex:none;background:{c};display:flex;align-items:center;justify-content:center">'
                + p(f"font-size:24px;font-weight:700;color:#FFFFFF;white-space:nowrap", e(txt)) + '</div>')
    return out + '</div>'


# =====================================================================================================================
# cover
# =====================================================================================================================
DK = "#252C3A"
art = [p(f"position:absolute;left:1120px;top:250px;padding:18px 26px;border-radius:14px;background:{DK};border:3px solid {lt(RULE)};"
         f"font-family:{MONO};font-size:26px;line-height:1.6;color:#DCE6FF;white-space:pre", "# CLAUDE.md\n- uv run 파일이름\n- 13,000원", rise(1))]
art.append(arrow(1195, 440, 1195, 510, "#BFC6D4", 2, 4, 14))
art.append(f'<div{WIPE(2)} style="position:absolute;left:1120px;top:530px;width:640px;height:64px;border-radius:12px;overflow:hidden;display:flex;flex-direction:row">'
           f'<div style="width:150px;background:{lt(RULE)}"></div><div style="width:300px;background:#5A5F70"></div><div style="width:190px;background:#3A3F4C"></div></div>')
art.append(p(f"position:absolute;left:1120px;top:612px;font-size:26px;color:#BFC6D4;white-space:nowrap", "요청마다 컨텍스트 창에 들어가요", fade(3)))
d.cover(["규칙 파일과", "컨텍스트 창"], ["CLAUDE.md에 적은 규칙은", "모델을 호출할 때마다 들어가요"], art,
        "코딩 에이전트에게 매번 똑같이 하던 부탁을 CLAUDE.md라는 파일에 적어 볼 거예요. 오른쪽 위가 오늘 쓸 규칙 파일이에요. 아래 띠는 모델이 한 번에 읽는 컨텍스트 창이고, 파란 부분이 규칙 파일이 차지하는 자리예요. 규칙을 넣으면 에이전트가 실행하는 명령과 답이 어떻게 달라지는지, 그 대신 토큰을 얼마나 더 보내는지 재 볼게요. Claude Code는 계정 없이 내 컴퓨터의 모델로 실행해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("again", "1. 들어가기", "대화마다 다시 적던 부탁을 CLAUDE.md로 옮겨요")
ASK = RUN_ASK + " uv run으로 실행해 주세요. 금액은 쉼표와 원을 붙여 주세요."
b1, h1 = bubble(96, 200, 840, ASK, who="어제 연 대화", color=USER, order=1, fs=32)
b2, h2 = bubble(984, 200, 840, ASK, who="오늘 새로 연 대화", color=USER, order=2, fs=32)
o += [b1, b2]
cy = 200 + max(h1, h2) + 40
c = Code(96, cy, 1728, RULES, title="CLAUDE.md", lang="md", fs=36, sid="again")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(3, c.find("uv run"), "`uv run 파일이름`", RULE))
o.append(c.mark(3, c.find("13,000원"), '"13,000원"', RULE))
o.append(tag(96, cy + c.h + 50, "새 대화를 열 때마다 자동으로 읽어요", RULE, 3, 28, lead=False))
d.save("again", o, "위쪽 말풍선 두 개는 글자까지 똑같아요. 파이썬 파일은 uv run으로 실행하고, 금액에는 쉼표와 원을 붙여 달라는 부탁이에요. 새로 연 대화는 어제 나눈 내용을 이어받지 않으니 오늘 또 적은 거예요. 팀원이 다섯 명이면 다섯 명이 각자 적어야 하고요. 이 부탁을 프로젝트 폴더의 CLAUDE.md에 적어 두면 Claude Code가 시작할 때 읽어서 다시 적지 않아도 돼요. 아래가 오늘 쓸 규칙 파일이에요. 말풍선은 상황을 보여 주려고 만든 예시예요.", part=("p1", "들어가기"))

o = d.page("six", "1. 들어가기", "Claude Code는 모델에 여섯 가지를 더한 하네스예요")
o.append(nbox(760, 450, 400, 170, "모델", AG, "qwen3-4b-32k", order=1, fs=40, mono=False))
SIX = [("규칙 파일", RULE, "CLAUDE.md", 96, 230, "오늘"), ("도구", TOOL, "Read, Bash, MCP", 1424, 230, "3강"), ("반복 실행", AG, "도구를 쓰고 다시 답하기", 96, 450, "배웠어요"),
       ("권한과 훅", LIM, "settings.json", 1424, 450, "3강"), ("검사", RES, "테스트, 검사 코드", 96, 670, "1강"), ("일 맡기기", GRAY, "서브에이전트", 1424, 670, "5강")]
for k, (h_, cc, s_, x, y, when) in enumerate(SIX):
    o.append(nbox(x, y, 400, 170, h_, cc, s_, order=2, fs=34, mono=False, attrs=DELAY(k * 70)))
    x0 = x + 408 if x < 760 else x - 8
    x1 = 752 if x < 760 else 1168
    o.append(arrow(x0, y + 85, x1, 535, LINE, 2, 3, 0))
o.append(outline(3, 84, 218, 424, 194, RULE, 5, 22))
o += [label(x + 200, y - 4, when, cc, 2, size=22, mono=False) for _, cc, _, x, y, when in SIX]  # after the outline, so it does not cross "오늘"
o.append(note(760, 680, 400, "오늘은 규칙 파일과 컨텍스트 창을 다뤄요.", INK, 28, rise(3)))
d.save("six", o, "모델만 있으면 글은 주고받을 수 있지만 파일을 열거나 명령을 실행하지는 못해요. 모델이 실제로 일할 수 있게 둘러싼 프로그램과 설정을 하네스라고 해요. Claude Code가 모델에 더하는 것은 여섯 가지예요. 매번 지킬 것은 규칙 파일에 적고, 파일을 읽고 명령을 실행할 때는 도구를 써요. 반복 실행은 도구의 결과를 모델에 다시 보내 다음 답을 받는 과정인데, 도구 호출 강의에서 직접 만들어 봤어요. 실행하면 안 되는 명령은 권한과 훅으로 막고, 결과가 맞는지는 테스트나 검사 코드로 확인해요. 마지막은 서브에이전트에게 일을 맡기는 기능이에요. 오늘은 왼쪽 위의 규칙 파일을 다뤄요.")

# =====================================================================================================================
# part 2: 준비
# =====================================================================================================================
o = d.page("modelfile", "2. 준비", "컨텍스트 창을 32K로 늘린 모델 만들기")
c = Code(96, 200, 1000, "FROM qwen3:4b-instruct-2507-q4_K_M\nPARAMETER num_ctx 32768", title="Modelfile", lang="txt", fs=30, sid="modelfile")
o.append(c.html())
o.append(c.mark(1, 1, "num_ctx 32768", LIM))
o.append(c.tag(1, 1, "컨텍스트 창 32,768토큰", LIM))
c2 = Code(96, 200 + c.h + 40, 1000, "ollama create qwen3-4b-32k -f Modelfile\nollama list   # qwen3-4b-32k가 보이면 돼요", title="터미널에서", lang="sh", fs=28, sid="modelfile")
o.append(f'<div{rise(2)}>' + c2.html() + '</div>')
o.append(c2.mark(2, 0, "qwen3-4b-32k", AG))
by = 200 + c.h + 40 + c2.h + 60
o.append(f'<div{WIPE(3)} style="position:absolute;left:96px;top:{by}px;width:{4096 * 0.045:.0f}px;height:56px;border-radius:8px;background:{GRAY}"></div>')
o.append(p(f"position:absolute;left:{96 + 4096 * 0.045 + 18:.0f}px;top:{by + 8}px;font-family:{MONO};font-size:26px;font-weight:700;color:{GRAY}", "4,096 (그래픽 메모리가 24GiB보다 적을 때 기본)", fade(3)))
o.append(f'<div{WIPE(3)}{DELAY(150)} style="position:absolute;left:96px;top:{by + 80}px;width:{32768 * 0.045:.0f}px;height:56px;border-radius:8px;background:{LIM}"></div>')
o.append(p(f"position:absolute;left:{96 + 32768 * 0.045 + 18:.0f}px;top:{by + 88}px;font-family:{MONO};font-size:26px;font-weight:700;color:{LIM}", "32,768", fade(3)))
o.append(why("기본 도구를 켜면 인사 한마디만 보내도 요청이 1만 토큰을 넘어요", 4))
d.save("modelfile", o, "Ollama는 그래픽 메모리가 24GiB보다 적은 컴퓨터에서 컨텍스트 창을 4,096토큰으로 열어요. 그런데 Claude Code는 기본 도구를 켜면 인사만 해도 1만 토큰 넘게 보내요. 요청 하나가 창보다 크면 exceeds the available context size 오류가 나요. 처음에는 들어가더라도 도구 결과가 쌓여서 창을 넘으면 Ollama가 오래된 메시지부터 빼요. 첫 메시지에 들어 있던 부탁과 규칙이 먼저 빠지니까 그다음부터 엉뚱한 답이 나와요. 그래서 Modelfile에 num_ctx를 적어 창을 32K로 늘린 모델을 만들어요. 아래 막대로 두 크기를 비교해 보세요. 창을 늘리면 메모리도 더 써요. 지금 창 크기는 ollama ps의 CONTEXT에서 확인해요.", part=("p2", "준비"))

o = d.page("env", "2. 준비", "환경 변수 세 개로 요청을 내 컴퓨터의 Ollama에 보내요")
c = Code(96, 200, 1728, 'export ANTHROPIC_BASE_URL=http://localhost:11434\nexport ANTHROPIC_AUTH_TOKEN=ollama\nexport ANTHROPIC_API_KEY=""\n\n# 대화하며 쓸 때는 이 명령 하나로 같은 설정이 돼요\nollama launch claude --model qwen3-4b-32k',
         title="터미널에서", lang="sh", fs=34, sid="env")
o.append(c.html())
o.append(c.mark(1, 0, "http://localhost:11434", AG))
o.append(c.tag(1, 0, "내 컴퓨터의 Ollama 주소", AG))
o.append(c.tag(2, 1, "키 대신 아무 글자나 적어요", GRAY))
o.append(c.tag(2, 2, "비워 둬요", GRAY))
dy = 200 + c.h + 60
o.append(nbox(96, dy, 340, 130, "claude", USER, "Claude Code", order=3, fs=34))
o.append(arrow(444, dy + 65, 852, dy + 65, AG, 3, 5, 18))
o.append(label(648, dy + 65, "Anthropic API와 같은 형식", AG, 3, size=22, mono=False))
o.append(nbox(860, dy, 420, 130, "Ollama", AG, "localhost:11434", order=3, fs=34, mono=False))
o.append(arrow(1288, dy + 65, 1416, dy + 65, AG, 3, 5, 18))
o.append(nbox(1424, dy, 400, 130, "qwen3-4b-32k", AG, order=3, fs=30))
d.save("env", o, "Claude Code는 원래 Anthropic 서버에 요청해요. ANTHROPIC_BASE_URL을 내 컴퓨터의 Ollama 주소로 바꾸면 요청이 Ollama로 가요. Ollama는 Anthropic API와 같은 형식의 요청을 받기 때문에 Claude Code를 고치지 않아도 돼요. AUTH_TOKEN에는 아무 글자나 넣고 API_KEY는 비워 둬요. export로 정한 값은 지금 터미널에만 적용돼요. 새 터미널을 열었는데 로그인하라고 나오면 세 줄을 다시 실행하세요. 대화하며 쓸 때는 ollama launch claude를 실행하면 같은 설정으로 열려요.")

SR = open(os.path.join(HERE, "..", "src", "show_run.py"), encoding="utf-8").read()
SR = SR[SR.index("for line in sys.stdin:"):].rstrip()
# the optional [요청] line (--include-partial-messages) stays off the slide: the title says five kinds of lines
SR = SR[:SR.index("    elif event.get(\"type\") == \"stream_event\"")] + SR[SR.index("    elif event.get(\"type\") == \"result\""):SR.index("        if requests:")].rstrip()
SR = "\n".join(l for l in SR.split("\n") if "try:" not in l and "except" not in l and "continue" not in l and "json.loads" not in l)
o = d.page("show_run", "2. 준비", "show_run.py로 실행 기록에서 다섯 가지만 골라 봐요")
c = Code(96, 200, 1728, SR, title="show_run.py", lang="py", fs=18, sid="show_run")
o.append(c.html())
for k, (needle, txt, col) in enumerate((("[시작]", "쓸 수 있는 도구 개수", AG), ("[도구]", "에이전트가 호출한 도구와 인자", TOOL), ('"[결과]"', "도구의 결과 (앞 120자)", TOOL),
                                       ('"[답]"', "마지막 답", RES), ("[기록]", "주고받은 횟수, 입력 토큰의 합계", LIM))):
    i = c.find(needle)
    o.append(c.band(1 + k, i, i, col))
    o.append(c.tag(1 + k, i, txt, col, size=24) if c.end(i) + 400 < 1800 else "")
o.append(caption(200 + c.h + 30, "먼저 강의 폴더에서 cp -r project ~/shop-app, cp src/show_run.py src/add_product.py ~/shop-app/ 를 실행해요.", 5, size=26))
d.save("show_run", o, "오늘은 질문을 한 번 보내고 답을 받으면 끝나는 claude -p로 실행해요. stream-json을 붙이면 에이전트가 한 일이 JSON으로 한 줄씩 나오는데, 그대로 읽기에는 너무 길어요. 그래서 show_run.py로 다섯 가지만 골라서 봐요. 쓸 수 있는 도구의 수, 호출한 도구, 도구의 결과, 마지막 답, 입력 토큰의 합계예요. 합계를 창의 크기와 바로 비교하면 안 돼요. 모델을 세 번 호출했으면 세 번 보낸 토큰을 모두 더한 값이라서, 한 번에 창에 들어간 양은 훨씬 적어요. 요청마다 보낸 양을 보려면 명령에 --include-partial-messages를 더해요. 화면의 코드는 JSON이 아닌 줄을 건너뛰는 부분을 빼고 줄였어요.")

# =====================================================================================================================
# part 3: 규칙 없이, 규칙 넣고
# =====================================================================================================================
o = d.page("norule_run", "3. 규칙 없이, 규칙 넣고", "규칙이 없을 때는 python으로 실행하고 13000이라고 답했어요")
t = Term(96, 200, 1728, RUN_CMD + wrap_words(out_rows(O("166-01"), "ai"), 28, 1728), fs=28, title="터미널 · ~/shop-app, 규칙 파일 없음", sid="norule_run")
o.append(t.html())
o.append(t.mark(1, t.find('"Bash(uv run *)"'), '"Bash(uv run *)" "Bash(python *)" "Bash(python3 *)"', LIM))
i_py = t.find('"python main.py"')
o.append(t.mark(2, i_py, "python main.py", TOOL))
o.append(t.tag(2, i_py, "에이전트가 고른 명령", TOOL))
i_ans = t.find("[답]")
o.append(t.mark(3, i_ans, "13000", AG))
o.append(t.tag(3, i_ans, "영어로, 쉼표 없이", AG))
o.append(caption(200 + t.h + 40, "uv run과 python을 모두 허용했으니 어느 쪽을 쓸지는 에이전트가 골라요.", 4))
d.save("norule_run", o, "규칙 파일이 없는 폴더에서 main.py를 실행하고 합계를 알려 달라고 했어요. --tools는 에이전트가 쓸 수 있는 도구이고, --allowedTools는 묻지 않고 실행해도 되는 명령이에요. uv run과 python을 모두 허용했더니 에이전트가 python main.py를 골랐어요. 답은 영어로 왔고 금액은 13000이라고만 적었어요. 계산은 맞지만 팀에서 정한 명령과 표기는 지키지 않았어요. 허용 규칙 끝에 별표를 붙이면 어떤 파이썬 파일이든 묻지 않고 실행되니, 내 프로젝트에서는 3강처럼 명령 하나만 허용하세요." + RUNN, part=("p3", "규칙 없이, 규칙 넣고"))

o = d.page("rulefile", "3. 규칙 없이, 규칙 넣고", "CLAUDE.md에 적을 규칙 세 줄")
c = Code(96, 200, 1728, "cp CLAUDE.md.example CLAUDE.md", title="터미널에서", lang="sh", fs=30, sid="rulefile")
o.append(c.html())
c2 = Code(96, 200 + c.h + 40, 1728, RULES, title="CLAUDE.md", lang="md", fs=32, sid="rulefile")
o.append(f'<div{rise(1)}>' + c2.html() + '</div>')
for k, (needle, txt) in enumerate((("uv run", "실행 명령"), ("해요체", "말투"), ("13,000원", "금액 표기"))):
    i = c2.find(needle)
    o.append(badge(c2.x + c2.w - 120, c2.y(i) - 21, k + 1, RULE, 2 + k, 42))
    o.append(p(f"position:absolute;left:{c2.x + c2.w - 300}px;top:{c2.y(i) - 20:.0f}px;width:170px;text-align:right;font-size:26px;font-weight:700;color:{lt(RULE)}", e(txt), fade(2 + k)))
o.append(caption(200 + c.h + 40 + c2.h + 50, "같은 부탁을 다시 보내요. 달라진 것은 이 파일 하나예요.", 4))
d.save("rulefile", o, "연습 폴더에 있는 CLAUDE.md.example을 CLAUDE.md라는 이름으로 복사해요. 규칙은 세 줄이에요. 파이썬 파일은 uv run으로 실행하기, 답은 해요체로 짧게 쓰기, 금액에는 쉼표와 원 붙이기예요. 셋째 줄에는 예시를 함께 적었어요. 그런데 예시로 적은 13,000원이 이 주문의 실제 합계와 똑같아요. 결과를 보고 규칙을 지켰는지 판단할 때 어떤 문제가 생길지 잠깐 생각해 보세요. 다음 장에서는 부탁을 한 글자도 바꾸지 않고 같은 명령을 실행해요.")

o = d.page("rule_run", "3. 규칙 없이, 규칙 넣고", "규칙을 넣자 uv run으로 실행하고 13,000원이라고 답했어요")
t = Term(96, 200, 1728, RUN_CMD + wrap_words(out_rows(O("166-02"), "ai"), 28, 1728), fs=28, title="터미널 · ~/shop-app, CLAUDE.md 있음", sid="rule_run")
o.append(t.html())
i_uv = t.find('"uv run main.py"')
o.append(t.mark(1, i_uv, "uv run main.py", RES))
o.append(t.tag(1, i_uv, "1번 규칙대로", RES))
i_ans = t.find("[답]")
o.append(t.mark(2, i_ans, "13,000원", RES))
o.append(t.tag(2, i_ans, "3번 규칙대로", RES))
o.append(caption(200 + t.h + 40, "답에 금액만 있어서 2번 말투 규칙을 지켰는지는 알 수 없어요.", 3))
d.save("rule_run", o, "같은 부탁인데 이번에는 uv run main.py를 실행했어요. 금액에도 쉼표와 원이 붙었고요. 답에 금액만 있어서 말투 규칙을 지켰는지는 알 수 없어요. 같은 명령을 다섯 번 더 실행했을 때도 모두 uv run main.py를 실행하고 13,000원이라고 답했어요. 앞 장에서 생각해 본 문제로 돌아가 볼게요. 규칙의 예시와 실제 합계가 둘 다 13,000원이라서, 규칙대로 쉼표를 넣었는지 예시를 베꼈는지 구분할 수 없어요. 예시를 9,500원으로 바꾸고 다시 실행하면 알 수 있어요. Mac에서 해 봤을 때는 예시를 바꿔도 13,000원이라고 답했어요.")

o = d.page("score", "3. 규칙 없이, 규칙 넣고", "규칙 파일을 넣기 전과 넣은 뒤의 차이")
rows_ = [["실행한 명령", "python main.py", "uv run main.py", "지킴"],
         ["말투", "영어로 세 문장", "금액만 적음", "알 수 없음"],
         ["금액", "13000", "13,000원", "지킴"],
         ["입력 토큰의 합계", "11,061", "11,580", "+519"]]
o.append(table(96, 220, 1728, [("", 400), ("규칙 없이", 480), ("CLAUDE.md 넣고", 520), ("", 328)], rows_, fs=32, rowh=120,
               colors={(0, 2): RES, (0, 3): RES, (1, 2): GRAY, (1, 3): GRAY, (2, 2): RES, (2, 3): RES, (3, 1): LIM, (3, 2): LIM, (3, 3): LIM},
               mono_cols=(1, 2), attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rows_, 120) + 50, "마지막 줄은 요청 세 번의 토큰을 더한 값이에요. 규칙 세 줄도 세 번 들어갔어요.", 2))
d.save("score", o, "앞의 두 실행을 나란히 놓고 비교했어요. 모델, 부탁, 도구는 모두 같고 CLAUDE.md가 있는지만 달라요. 실행한 명령과 금액은 규칙대로 바뀌었어요. 말투는 답에 금액만 있어서 확인하지 못했어요. 마지막 줄은 모델을 세 번 호출하며 보낸 입력 토큰을 모두 더한 값이에요. 규칙 세 줄이 요청마다 함께 들어가서 519토큰이 늘었어요. 규칙 파일에 300줄을 더 붙이면 얼마나 늘어나는지는 5파트에서 재 봐요.")

o = d.page("request", "3. 규칙 없이, 규칙 넣고", "규칙 파일에 적어도 모델이 놓칠 때가 있어요")
o.append(nbox(96, 300, 360, 150, "CLAUDE.md", RULE, "글로 적은 규칙", order=1, fs=34))
o.append(arrow(464, 375, 592, 375, RULE, 1, 5, 16))
o.append(nbox(600, 300, 360, 150, "컨텍스트 창", GRAY, "다른 글과 함께", order=1, fs=34, mono=False))
o.append(arrow(968, 375, 1096, 375, GRAY, 1, 5, 16))
o.append(nbox(1104, 300, 360, 150, "모델", AG, "읽고 답을 만들어요", order=1, fs=34, mono=False))
o.append(tag(1496, 375, "지키지 않아도 그대로 진행돼요", ERR, 2, 28, w=320))
o.append(nbox(96, 640, 360, 150, "settings.json", LIM, "권한 규칙, 훅", order=3, fs=30))
o.append(arrow(464, 715, 1096, 715, LIM, 3, 5, 16))
o.append(label(780, 715, "실행하기 전에 프로그램이 검사해요", LIM, 3, size=24, mono=False))
o.append(nbox(1104, 640, 360, 150, "도구 실행", TOOL, "Bash, Write …", order=3, fs=34, mono=False))
o.append(tag(1496, 715, "3강", LIM, 3, 28))
o.append(caption(880, "uv run 규칙을 지킨 횟수: 리눅스 서버는 6번 중 6번, Mac은 3번 중 0번", 4))
d.save("request", o, "앞 장의 결과는 리눅스 서버에서 받았고, 거기서는 여섯 번 모두 uv run으로 실행했어요. 그런데 Mac에서는 CLAUDE.md를 넣고 세 번 실행했더니 세 번 모두 main.py를 읽기만 하고 13,000원이라고 답했어요. 금액은 맞지만 uv run을 실행한 기록이 없으니 첫째 규칙을 지키지 않은 거예요. 두 컴퓨터의 답은 똑같아서, 규칙을 지켰는지는 실행 기록의 도구 줄을 봐야 알 수 있어요. 규칙 파일은 모델이 읽는 글이라서 모델이 다르게 움직여도 막히지 않아요. 폴더를 지우는 명령처럼 한 번이라도 어기면 안 되는 일은 아래 줄의 settings.json으로 막아요. 권한과 훅은 Claude Code가 도구를 실행하기 전에 검사하기 때문에 모델이 무엇을 골랐든 적용돼요. 3강에서 직접 만들어요.")

# =====================================================================================================================
# part 4: 규칙 파일 이름
# =====================================================================================================================
NOTOOL = [("cmd", f'claude -p "{RULE_ASK}" \\'), ("cmd2", '  --model qwen3-4b-32k --tools "" --output-format stream-json --verbose | uv run show_run.py')]
o = d.page("no_tools", "4. 규칙 파일 이름", "도구를 끄고 물어보면 규칙이 전달됐는지 알 수 있어요")
t = Term(96, 200, 1728, [("cmd", "rm CLAUDE.md")] + NOTOOL + wrap_words(out_rows(O("166-03"), "ai", keep=(5, 1)), 27, 1728), fs=27, title="터미널 · 규칙 파일 없는 폴더", sid="no_tools")
o.append(t.html())
o.append(t.mark(1, t.find('--tools ""'), '--tools ""', LIM))
o.append(t.tag(1, t.find("[시작]"), "파일을 열어 볼 수 없어요", LIM))
o.append(t.box(2, t.find("[답]"), "**`python`** 또는 **`python3`**", ERR))
o.append(t.tag(2, t.find("[답]"), "팀 규칙과 다른 명령", ERR))
o.append(t.mark(3, t.find("[기록]"), "1,807토큰", LIM))
o.append(caption(200 + t.h + 36, "규칙 파일이 없으니 흔히 쓰는 python 명령을 안내했어요.", 4))
d.save("no_tools", o, "규칙 파일이 정말 모델에 전달되는지 확인해 볼게요. --tools에 빈 따옴표를 적으면 도구가 모두 꺼져서 모델이 파일을 열어 볼 수 없어요. 그런데도 규칙대로 답하면 Claude Code가 규칙을 요청에 넣어 보냈다는 뜻이에요. 비교할 수 있게 먼저 규칙 파일을 지우고 물었어요. 질문에 '규칙에 적힌 대로'라고 적었는데도 python이나 python3를 쓰라고 안내했어요. 입력 1,807토큰은 다음 장의 숫자와 비교할 거예요. 답이 길어서 가운데는 줄였어요. 지운 규칙은 CLAUDE.md.example에 그대로 남아 있어요.", part=("p4", "규칙 파일 이름"))

o = d.page("agents_md", "4. 규칙 파일 이름", "AGENTS.md에만 적은 규칙도 모델에 전달됐어요")
t1 = Term(96, 200, 1728, [("dim", "# 폴더: AGENTS.md (규칙 세 줄), CLAUDE.md 없음"), ("cmd", "cp CLAUDE.md.example AGENTS.md"), ("dim", "# 13쪽의 claude -p 명령을 다시 실행해요")] + out_rows(O("166-04"), "ai"), fs=30, title="터미널 · 같은 질문, 도구 0개", sid="agents_md")
t2 = Term(96, 200 + t1.h + 30, 1728, [("dim", "# 폴더: AGENTS.md (규칙 세 줄), CLAUDE.md에는 @AGENTS.md 한 줄"), ("cmd", 'echo "@AGENTS.md" > CLAUDE.md'), ("dim", "# 13쪽의 claude -p 명령을 다시 실행해요")] + out_rows(O("166-05"), "ai"), fs=30, title="터미널 · 같은 질문, 도구 0개", sid="agents_md")
o += [t1.html(), f'<div{rise(2)}>' + t2.html() + '</div>']
o.append(t1.mark(1, t1.find("[답]"), "`uv run 파일이름`", RES))
o.append(t2.mark(2, t2.find("[답]"), "`uv run 파일이름`", RES))
o.append(t1.mark(3, t1.find("[기록]"), "1,961토큰", LIM))
o.append(t2.mark(3, t2.find("[기록]"), "1,989토큰", LIM))
o.append(t2.tag(3, t2.find("[기록]"), "불러오는 줄이 더해졌어요", LIM))
o.append(caption(200 + t1.h + 30 + t2.h + 44, "CLAUDE.md가 없으면 AGENTS.md를 읽어요. 둘 다 있으면 @AGENTS.md를 적어야 함께 읽어요.", 4))
d.save("agents_md", o, "위쪽은 같은 규칙을 AGENTS.md에만 적은 폴더예요. 도구가 없는데도 uv run 파일이름이라고 답했어요. CLAUDE.md가 없으면 Claude Code가 AGENTS.md를 읽기 때문이에요. 입력은 앞 장의 1,807토큰에서 1,961토큰으로 늘었어요. 규칙 세 줄 때문에 154토큰을 더 보낸 거예요. 아래쪽은 CLAUDE.md에 @AGENTS.md 한 줄만 적었어요. 파일 이름 앞에 @를 붙이면 그 자리에 파일의 내용이 들어가요. 두 파일이 다 있는데 @AGENTS.md가 없으면 CLAUDE.md만 읽으니 조심하세요. 위쪽 폴더에 CLAUDE.md가 있을 때도 내 폴더의 AGENTS.md는 읽지 않아요. 회색 줄은 설명하려고 붙인 메모예요.")

o = d.page("which_file", "4. 규칙 파일 이름", "여러 도구가 함께 지킬 규칙을 둘 파일")
rows_ = [["CLAUDE.md", "Claude Code", "Claude Code만 쓸 때"],
         ["AGENTS.md", "Codex CLI 등 여러 도구. Claude Code는 CLAUDE.md가 없을 때", "여러 도구가 함께 지킬 규칙"],
         ["CLAUDE.md 안의 @AGENTS.md", "Claude Code", "AGENTS.md의 규칙을 Claude Code도 읽게 할 때"]]
o.append(table(96, 220, 1728, [("파일", 520), ("누가 읽나요", 640), ("언제 쓰나요", 568)], rows_, fs=28, rowh=130,
               colors={(0, 0): RULE, (1, 0): RULE, (2, 0): RULE}, mono_cols=(0,), attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 130) + 50, "CLAUDE.md에는 @AGENTS.md와 Claude Code에만 필요한 규칙을 적어요.", 2))
d.save("which_file", o, "팀원마다 쓰는 코딩 에이전트가 다르면 규칙을 어디에 둘지 정해야 해요. Codex CLI를 비롯한 여러 도구는 AGENTS.md를 읽어요. 그래서 모두가 지킬 규칙은 AGENTS.md에 적고, CLAUDE.md에는 @AGENTS.md와 Claude Code에만 필요한 규칙을 적어요. 그러면 실행 명령이 바뀌어도 AGENTS.md만 고치면 돼요. 같은 규칙을 두 파일에 복사해 두면 한쪽만 고치고 잊어버리기 쉬워요. Claude Code만 쓰는 팀이라면 CLAUDE.md 하나로 충분해요.")

# =====================================================================================================================
# part 5: 컨텍스트 창
# =====================================================================================================================
def rec(k):
    return [r for r in out_rows(O(k), "ai") if not r[1].startswith("[답]")]


CT = ([("dim", "# 1) 도구 0개, 규칙 3줄"), ("cmd", "rm AGENTS.md && cp CLAUDE.md.example CLAUDE.md"), ("cmd", f'claude -p "{HELLO}" --model qwen3-4b-32k --tools ""')] + rec("166-06")
      + [("dim", ""), ("dim", "# 2) 기본 도구 22개, 규칙 3줄"), ("cmd", f'claude -p "{HELLO}" --model qwen3-4b-32k')] + rec("166-07")
      + [("dim", ""), ("dim", "# 3) 도구 0개, 규칙 3줄 + 상품 설명 300줄"), ("cmd", "uv run add_product.py"), ("cmd", f'claude -p "{HELLO}" --model qwen3-4b-32k --tools ""')] + rec("166-08"))
o = d.page("ctx_runs", "5. 컨텍스트 창", "같은 인사인데 보낸 토큰은 여섯 배 넘게 차이 나요")
t = Term(96, 200, 1728, CT, fs=24, title="터미널 · 같은 인사 (답과 --output-format 줄은 뺐어요)", sid="ctx_runs")
o.append(t.html())
for k, (needle, w, col) in enumerate((("1,945", "1,945토큰", GRAY), ("11,893", "11,893토큰", TOOL), ("12,342", "12,342토큰", RULE))):
    i = t.find(needle)
    o.append(t.mark(1 + k, i, w, col))
o.append(t.mark(2, t.find("22개"), "22개", TOOL))
o.append(caption(200 + t.h + 36, "세 번 모두 한 줄로 인사했어요. 설정에 따라 보낸 양만 달라졌어요.", 4))
d.save("ctx_runs", o, "같은 인사를 세 가지 설정으로 보냈어요. 세 번 모두 모델을 한 번만 호출했으니 입력 합계가 곧 요청 하나의 크기예요. 도구 없이 보내면 1,945토큰인데, 기본 도구 22개를 켜면 11,893토큰으로 늘어요. 도구를 다시 끄고 CLAUDE.md에 상품 설명 300줄을 붙였더니 12,342토큰이 됐어요. 받은 답은 모두 한 줄 인사였어요. 기본 도구를 켜고 실행하면 내 컴퓨터에서는 몇 분이 걸릴 수 있어요. 끝나면 cp CLAUDE.md.example CLAUDE.md로 규칙 파일을 되돌려요.", part=("p5", "컨텍스트 창"))

o = d.page("ctx_stack", "5. 컨텍스트 창", "도구 22개의 설명보다 토큰이 많은 상품 설명 300줄")
SCL = 1400 / 13000
rows3 = [("도구 없음, 규칙 3줄", [(1945, GRAY, "")], "1,945"),
         ("도구 22개, 규칙 3줄", [(1945, GRAY, ""), (11893 - 1945, TOOL, "도구 설명 +9,948")], "11,893"),
         ("도구 없음, 규칙 3줄 + 300줄", [(1945, GRAY, ""), (12342 - 1945, RULE, "상품 설명 300줄 +10,397")], "12,342")]
for k, (lab, parts_, tot) in enumerate(rows3):
    y = 240 + k * 190
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:28px;font-weight:700;color:{INK}", e(lab), fade(1 + k)))
    o.append(seg_bar(96, y + 52, 70, parts_, 1 + k, SCL))
    w_ = sum(n for n, _, _ in parts_) * SCL
    o.append(p(f"position:absolute;left:{96 + w_ + 20:.0f}px;top:{y + 64}px;font-family:{MONO};font-size:32px;font-weight:700;color:{INK}", tot, COUNT(1 + k)))
o.append(tag(640, 260, "회색은 시스템 프롬프트, 규칙 3줄, 인사말", GRAY, 1, 26, lead=False))
o.append(caption(830, "규칙 파일은 요청마다 들어가요. 길어질수록 요금과 시간이 늘고, 코드를 읽을 자리는 줄어요.", 4))
d.save("ctx_stack", o, "앞 장의 숫자를 막대로 그렸어요. 회색은 세 번 모두 들어간 시스템 프롬프트와 규칙 세 줄, 인사말이에요. 보라색 9,948토큰은 도구 22개의 설명이고, 파란색 10,397토큰은 상품 설명 300줄이에요. 상품을 묻지도 않고 인사만 했는데 300줄이 모두 들어갔어요. 클라우드 모델이라면 그만큼 요금이 늘고, 로컬 모델이라면 답이 늦게 와요. 두 숫자는 첫 번째 실행과의 차이로 계산했어요.")

o = d.page("ctx_every", "5. 컨텍스트 창", "모델을 호출할 때마다 규칙과 도구 설명을 다시 보내요")
conv = [("1번째 요청", 120, "부탁"), ("2번째 요청", 360, "부탁 + ls 결과"), ("3번째 요청", 520, "부탁 + ls 결과 + 실행 결과 13000")]
for k, (lab, n, txt) in enumerate(conv):
    y = 230 + k * 170
    o.append(p(f"position:absolute;left:96px;top:{y + 20}px;width:240px;font-size:28px;font-weight:700;color:{INK}", e(lab), fade(1 + k)))
    o.append(f'<div{rise(1 + k)} style="position:absolute;left:340px;top:{y}px;height:90px;display:flex;flex-direction:row;border-radius:10px;overflow:hidden">'
             f'<div style="width:660px;flex:none;background:{GRAY};display:flex;align-items:center;justify-content:center">'
             + p("font-size:24px;font-weight:700;color:#FFFFFF;white-space:nowrap", "시스템 프롬프트 + 도구 2개 설명 + CLAUDE.md") + '</div>'
             f'<div style="width:{n}px;flex:none;background:{USER};display:flex;align-items:center;justify-content:center;padding:0 10px;box-sizing:border-box">'
             + p("font-size:22px;font-weight:700;color:#FFFFFF;white-space:nowrap", e(txt)) + '</div></div>')
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
         f'<path d="M1544,232 L1564,232 L1564,658 L1544,658 M1564,445 L1584,445" fill="none" stroke="{LIM}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>')
o.append(p(f"position:absolute;left:1600px;top:396px;width:224px;font-size:30px;line-height:1.5;font-weight:700;color:{LIM};word-break:keep-all", "세 요청의 합<br>11,580토큰", fade(3)))
o.append(caption(780, "회색 부분은 세 번 모두 똑같이 들어가고, 주황색 부분은 도구를 쓸 때마다 길어져요.", 4))
d.save("ctx_every", o, "10쪽의 실행을 요청별로 나눈 그림이에요. 에이전트는 ls로 파일을 확인하고, uv run으로 실행하고, 마지막에 답했어요. 그동안 모델을 세 번 호출했어요. 모델은 이전 요청을 기억하지 못해서 Claude Code가 시스템 프롬프트와 도구 설명, CLAUDE.md, 지금까지의 대화를 매번 다시 보내요. 그래서 회색 부분은 세 번 반복되고 주황색 부분은 점점 길어져요. 11,580토큰은 세 요청을 더한 값이고, 한 번에 들어간 양은 평균 3,860토큰이에요. 규칙을 한 줄 늘리면 그 한 줄도 호출한 횟수만큼 더 보내게 돼요. 띠의 길이는 실제 토큰 비율이 아니에요.")

o = d.page("compact", "5. 컨텍스트 창", "대화가 요약된 뒤에도 CLAUDE.md의 규칙은 남아요")
o.append(p(f"position:absolute;left:96px;top:220px;font-size:28px;font-weight:700;color:{INK}", "요약 전 (창이 거의 찼어요)", fade(1)))
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:270px;width:1728px;height:90px;box-sizing:border-box;border:4px solid {LIM};border-radius:12px;display:flex;flex-direction:row;overflow:hidden">'
         + "".join(f'<div style="width:{w}px;flex:none;background:{bg};display:flex;align-items:center;justify-content:center"><p style="font-size:24px;font-weight:700;color:#FFFFFF;white-space:nowrap">{e(s)}</p></div>'
                   for s, w, bg in (("시스템 + 도구", 300, GRAY), ("CLAUDE.md", 200, RULE), ("대화에서 한 부탁", 220, USER), ("앞 대화와 도구 결과", 1000, "#8A6A3A"))) + '</div>')
o.append(arrow(960, 380, 960, 470, LIM, 2, 5, 18))
o.append(label(1120, 425, "자동 요약 (compact)", LIM, 2, size=26, mono=False))
o.append(p(f"position:absolute;left:96px;top:490px;font-size:28px;font-weight:700;color:{INK}", "요약 뒤", fade(3)))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:540px;width:1728px;height:90px;box-sizing:border-box;border:4px solid {LIM};border-radius:12px;display:flex;flex-direction:row;overflow:hidden">'
         + "".join(f'<div style="width:{w}px;flex:none;background:{bg};display:flex;align-items:center;justify-content:center"><p style="font-size:24px;font-weight:700;color:#FFFFFF;white-space:nowrap">{e(s)}</p></div>'
                   for s, w, bg in (("시스템 + 도구", 300, GRAY), ("CLAUDE.md 다시 읽기", 280, RULE), ("요약", 260, AG))) + '</div>')
o.append(tag(96, 668, "대화에서 한 부탁은 요약에서 빠질 수 있어요", USER, 3, 28, lead=False))
o.append(chip(96, 750, "/context", RULE, rise(4), fs=30))
o.append(p(f"position:absolute;left:310px;top:756px;font-size:28px;color:{INK}", "무엇이 창을 차지하는지 보기", fade(4)))
o.append(chip(96, 840, "/compact", LIM, rise(4), fs=30))
o.append(p(f"position:absolute;left:310px;top:846px;font-size:28px;color:{INK}", "앞의 대화를 바로 요약하기", fade(4)))
o.append(caption(940, "대화가 끝날 때까지 지킬 부탁은 CLAUDE.md에 적어요.", 5))
d.save("compact", o, "대화가 길어져 컨텍스트 창이 차면 Claude Code가 앞의 대화를 요약해서 줄여요. 이 동작을 compact라고 해요. 프로젝트 맨 위 폴더의 CLAUDE.md는 요약이 끝난 뒤에 파일에서 다시 읽기 때문에 규칙이 그대로 남아요. 반대로 대화하면서 한 부탁은 다른 대화와 함께 요약되니까 빠질 수 있어요. 처음에는 잘 지키던 부탁을 한참 뒤에 어긴다면 그사이에 대화가 요약됐을 수 있어요. 대화하며 쓸 때 /context를 입력하면 무엇이 창을 차지하는지 나오고, /compact를 입력하면 바로 요약해요. 그림의 띠 길이는 실제 비율이 아니에요.")

# =====================================================================================================================
# part 6: 좋은 규칙
# =====================================================================================================================
o = d.page("good_rules", "6. 좋은 규칙", "지켰는지 확인할 수 있는 규칙으로 고쳐요")
rows_ = [["실행은 알아서 잘 해요", "uv run 파일이름으로 실행해요", "어떤 명령을 쓸지 정해져요"],
         ["금액을 보기 좋게 써요", "금액은 \"9,500원\"처럼 써요", "예시를 보고 쉼표와 단위를 맞춰요"],
         ["테스트를 잘 해요", "커밋하기 전에 uv run pytest가 통과해야 해요", "테스트를 실행해서 확인해요"],
         ["상품 설명 300줄 붙여 넣기", "상품 설명은 docs/products.md를 읽어요", "필요할 때만 파일을 열어요"]]
o.append(table(96, 220, 1728, [("고치기 전", 480), ("고친 뒤", 680), ("달라지는 점", 568)], rows_, fs=28, rowh=120,
               colors={(i, 0): ERR for i in range(4)} | {(i, 1): RES for i in range(4)}, attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 120) + 50, "예시에는 실제 답과 다른 값을 적어요. 같으면 베낀 답인지 구분할 수 없어요.", 2))
d.save("good_rules", o, "왼쪽 규칙에는 '잘'이나 '보기 좋게'가 어떤 상태인지 적혀 있지 않아서, 지켰는지 확인할 기준이 없어요. 오른쪽처럼 실행할 명령을 그대로 적거나 예시를 넣으면 기록을 보고 바로 확인할 수 있어요. 예시로 쓰는 금액은 실제 답과 다른 값으로 적으세요. 10쪽에서는 예시와 실제 합계가 같아서 베낀 답인지 구분하지 못했어요. 공식 문서는 파일 하나를 200줄 아래로 쓰라고 해요. 처음에는 50줄 안팎으로, 에이전트가 자주 틀리는 것부터 적어 보세요.", part=("p6", "좋은 규칙"))

o = d.page("pointer", "6. 좋은 규칙", "가끔 읽는 긴 자료는 다른 파일에 두고 경로만 적어요")
c = Code(96, 200, 1728, RULES.rstrip() + "\n- 상품 설명은 `docs/products.md`를 읽어요.", title="CLAUDE.md", lang="md", fs=36, sid="pointer")
o.append(c.html())
i = c.find("docs/products.md")
o.append(c.band(1, i, i, RULE))
o.append(c.tag(1, i, "300줄 대신 한 줄", RULE))
my = 200 + c.h + 60
o.append(nbox(96, my, 420, 150, "docs/products.md", GRAY, "상품 설명 300줄", order=2, fs=30))
o.append(arrow(524, my + 75, 772, my + 75, TOOL, 2, 5, 16, dash=True))
o.append(label(648, my + 40, "필요할 때만 읽기", TOOL, 2, size=22, mono=False))
o.append(nbox(780, my, 420, 150, "에이전트", AG, "상품을 물었을 때", order=2, fs=30, mono=False))
o.append(tag(1232, my + 75, "긴 절차는 3강의 스킬로 옮겨요", AG, 3, 28))
d.save("pointer", o, "상품 설명 300줄은 상품을 물었을 때만 필요하니 docs/products.md에 따로 두고, 규칙 파일에는 그 파일을 읽으라는 한 줄만 적어요. 평소에는 한 줄만 들어가고, 상품을 물었을 때 에이전트가 Read 도구로 파일을 열어요. 여기서 @docs/products.md라고 적으면 안 돼요. @를 붙이면 시작할 때 300줄을 모두 불러와서 토큰이 하나도 줄지 않아요. 배포 순서처럼 길지만 가끔 쓰는 절차는 3강에서 배울 스킬로 옮겨요. 마지막 줄은 설명하려고 더한 예시예요.")

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("team", "7. 실제 상황", "팀 저장소에 규칙 파일을 나눠 두는 방법")
tree = "team-repo/\n├── AGENTS.md      # 모두가 지킬 규칙\n├── CLAUDE.md      # @AGENTS.md + Claude Code 전용 규칙\n├── docs/\n│   └── products.md   # 가끔 읽는 긴 자료\n└── main.py"
c = Code(96, 200, 1340, tree, title="폴더 구조", lang="txt", fs=38, sid="team")
o.append(c.html())
o.append(c.band(1, 1, 1, RULE))
o.append(c.band(2, 2, 2, RULE))
o.append(c.band(3, 4, 4, GRAY))
for k, (who, i, cc) in enumerate((("Codex CLI, 다른 도구", 1, TOOL), ("Claude Code", 2, AG))):
    o.append(chip(1470, c.y(i) - 25, who, cc, rise(1 + k), fs=24, mono=False))
o.append(caption(200 + c.h + 60, "규칙 파일도 Git에 커밋하고, 바꿀 때는 코드처럼 PR로 검토해요.", 4))
d.save("team", o, "여러 사람이 함께 쓰는 저장소에서는 규칙 파일을 이렇게 나눠 둬요. 모두가 지킬 규칙은 AGENTS.md에, Claude Code에만 필요한 규칙은 CLAUDE.md에 적어요. 이 파일들도 Git에 커밋해야 팀원이 모두 같은 규칙으로 일해요. 규칙을 바꿀 때는 코드와 똑같이 PR로 검토하세요. 한 줄만 고쳐도 모든 팀원의 에이전트가 다르게 움직이니까요. 이제 쓰지 않는 명령이나 서로 반대되는 규칙은 검토할 때 지워요. 내 테스트 서버 주소처럼 나만 쓰는 설정은 CLAUDE.local.md에 적고 .gitignore에 넣어요. 이 폴더는 설명하려고 만든 예시예요.", part=("p7", "실제 상황"))

W = O("166-09").split("\n")
o = d.page("this_repo", "7. 실제 상황", "300줄짜리보다 글자가 더 많은 168줄짜리 규칙 파일")
t = Term(96, 200, 1728, [("cmd", "wc -l -c AGENTS.md training/CLAUDE.md")] + out_rows("\n".join(W[:5])) + [("cmd", "grep '^## ' training/CLAUDE.md")] + out_rows("\n".join(W[5:])),
         fs=29, title="터미널 · 저장소 맨 위", sid="this_repo")
o.append(t.html())
o.append(t.mark(1, 2, "168", RES))
o.append(t.tag(1, 2, "줄 수만 보면 짧아 보여요", RES))
o.append(t.mark(2, 5, "16121", ERR))
o.append(t.tag(2, 5, "16쪽의 300줄짜리 파일은 14,117자", ERR))
o.append(caption(200 + t.h + 36, "한 줄이 길면 줄 수가 적어도 토큰을 많이 써요. 글자 수도 함께 재요.", 3))
d.save("this_repo", o, "이 수업 자료를 만드는 저장소의 규칙 파일이에요. 왼쪽 숫자가 줄 수이고, 28699처럼 그 옆에 있는 숫자는 바이트 수예요. training 폴더의 CLAUDE.md는 168줄이라 공식 문서가 말하는 200줄보다 짧아요. 그런데 글자 수는 16,121자로, 16쪽에서 상품 설명 300줄을 붙인 파일의 14,117자보다 많아요. 한 줄에 긴 문장을 적었기 때문이에요. 그래서 규칙 파일의 길이는 줄 수와 글자 수를 함께 재요. 오늘 실습을 저장소 밖에서 하는 이유도 이 파일이에요. 저장소 안에서 실행하면 Claude Code가 위쪽 폴더에 있는 이 CLAUDE.md까지 읽거든요. 숫자는 2027년 1월 2일에 쟀어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Claude Code doesn't recognize the model <span style=\"white-space:nowrap\">\"qwen3-4b-32k\",</span> so it assumes a context window of 1m tokens.", "Claude Code가 모르는 이름이라 창 크기를 가정했어요", "실습에는 영향이 없어요"],
           ["exceeds the available context size", "요청 하나가 컨텍스트 창보다 커요", "32K로 만든 모델을 쓰거나 --tools로 도구를 줄여요"],
           ["한 번 묻는 데 몇 분이 걸려요", "기본 도구의 설명만 1만 토큰쯤이에요", "--tools로 필요한 도구만 켜요"],
           ["Claude requested permissions to read from … but you haven't granted it yet.", "실행한 폴더 밖의 파일인데 허락을 받지 못했어요", "프로젝트 폴더에서 실행하거나 <span style=\"white-space:nowrap\">--allowedTools</span>로 허용해요"],
           ["규칙을 적었는데 지키지 않아요", "규칙의 기준이 모호하거나 모델이 놓쳤어요", "명령과 예시를 넣어 고치고, 어기면 안 되는 일은 권한과 훅으로 막아요"]],
          "영어 메시지부터 볼게요. 첫 줄은 Claude Code가 우리 모델의 이름을 몰라서 창 크기를 100만 토큰으로 가정했다는 안내예요. 실습에는 영향이 없어요. 둘째 줄은 요청 하나가 창보다 클 때 Ollama가 보내는 오류예요. 32K로 만든 모델 이름을 적었는지 먼저 확인하세요. 넷째 줄은 실행한 폴더 밖의 파일을 읽으려고 할 때 나와요. 마지막 줄처럼 규칙을 지키지 않으면, 먼저 규칙에 명령이나 예시가 적혀 있는지 보세요. 고쳐 써도 지키지 않는데 어기면 안 되는 일이라면 3강에서 배울 권한과 훅으로 막아요.",
          cols=(("메시지·증상", 760), ("원인", 480), ("해결", 488)), fs=26, rowh=124)
d.recap([("Claude Code를 로컬 모델로 실행", "환경 변수 세 개", "ANTHROPIC_BASE_URL=http://localhost:11434", AG),
         ("한 번 묻고 기록 보기", "claude -p", 'claude -p "질문" --output-format stream-json --verbose', USER),
         ("쓸 도구 줄이기", "--tools", '--tools Read,Bash   /   --tools ""', TOOL),
         ("매번 지킬 규칙", "CLAUDE.md", "- `uv run 파일이름`으로 실행해요.", RULE),
         ("여러 도구가 함께 지킬 규칙", "AGENTS.md", "CLAUDE.md 안에 @AGENTS.md", RULE),
         ("컨텍스트 창 사용량 보기", "/context", "/context   /compact", LIM)],
        "모델이 규칙을 놓쳐도 막히게 권한과 훅을 추가하고, 스킬과 MCP 서버를 연결해요.",
        "상황별로 정리할게요. 계정 없이 Claude Code를 써 보고 싶으면 환경 변수 세 개를 설정해요. 에이전트가 무엇을 했는지 알고 싶으면 claude -p의 실행 기록을 읽고요. 매번 지킬 규칙은 CLAUDE.md에, 여러 도구가 함께 지킬 규칙은 AGENTS.md에 적어요. 대화가 길어졌으면 /context로 창을 차지하는 것을 확인해요. Mac에서는 모델이 규칙을 세 번 모두 지키지 않았죠. 다음 강의에서는 모델이 무엇을 고르든 정한 명령을 막는 권한과 훅을 만들어요.")
d.cheatsheet("규칙 파일과 컨텍스트 창",
             ("명령과 파일", RULE, [("ollama create", "num_ctx 32768 모델 만들기"), ("ANTHROPIC_BASE_URL", "localhost:11434로 요청하기"), ("claude -p \"질문\"", "한 번 묻고 끝내기"),
                                  ("--tools Read,Bash", "쓸 도구 정하기 (\"\"면 모두 끄기)"), ("CLAUDE.md", "Claude Code가 읽는 규칙"), ("@AGENTS.md", "다른 파일의 규칙 불러오기")]),
             ("오늘 잰 숫자", LIM, [("1,945", "도구 없음, 규칙 3줄"), ("11,893", "기본 도구 22개를 켰을 때"), ("12,342", "규칙 파일에 300줄을 붙였을 때"),
                                  ("154", "규칙 세 줄 때문에 요청마다 늘어난 토큰"), ("200줄 아래", "공식 문서가 말하는 파일 길이"), ("/compact", "요약한 뒤 CLAUDE.md를 다시 읽어요")]),
             "왼쪽은 오늘 쓴 명령과 파일이고, 오른쪽은 직접 잰 숫자예요. 규칙 세 줄을 넣으니 요청마다 154토큰이 늘었고, 300줄을 붙이니 도구 22개의 설명보다 토큰을 더 썼어요. 내 프로젝트의 규칙이 길어지면 이 숫자를 떠올려 보세요. 어기면 안 되는 일은 규칙 파일에만 적어 두지 말고 다음 강의에서 배울 방법으로 막아요.", kw=(330, 260))

PARTS = [("Lightbulb", USER, "들어가기", "again", "six"), ("Settings", AG, "준비", "modelfile", "show_run"), ("Code", RULE, "규칙 없이, 규칙 넣고", "norule_run", "request"),
         ("Search", RULE, "규칙 파일 이름", "no_tools", "which_file"), ("Database", LIM, "컨텍스트 창", "ctx_runs", "compact"), ("Star", RES, "좋은 규칙", "good_rules", "pointer"),
         ("Link", TOOL, "실제 상황", "team", "this_repo")]
WANT = ["cover", "toc", "again", "six", "modelfile", "env", "show_run", "norule_run", "rulefile", "rule_run", "score", "request", "no_tools", "agents_md", "which_file",
        "ctx_runs", "ctx_stack", "ctx_every", "compact", "good_rules", "pointer", "team", "this_repo", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서 같은 부탁을 날마다 적는 문제를 보고, 2파트에서 Claude Code를 내 컴퓨터의 모델로 실행할 준비를 해요. 3파트에서는 규칙 파일을 넣기 전과 넣은 뒤에 에이전트가 무엇을 실행하고 어떻게 답하는지 비교해요. 4파트에서는 Claude Code가 CLAUDE.md와 AGENTS.md 가운데 어느 파일을 읽는지 확인하고, 5파트에서는 규칙 파일이 차지하는 토큰을 재요. 6파트와 7파트에서는 규칙을 지켰는지 확인할 수 있게 고치고, 팀 저장소에서 관리하는 방법을 정리해요.")
