"""Generates every slide of "하네스 1: 규칙과 컨텍스트" (AI 에이전트와 하네스 2강) and slides/deck.json.

Story: a coding agent makes us write the same request every time ("run it with uv run", "put a comma in the price").
A rule file says it once. Part 1 sets the problem and the six parts of a harness. Part 2 runs Claude Code on a local
Ollama model with no account (a 32K Modelfile, three environment variables, show_run.py to read the stream). Part 3
asks the same thing with and without CLAUDE.md: uv run and 13,000원 kept, the 해요체 rule missed (the answer came in
English), so a rule file is a request. Part 4 shows the rule file really is in the window (no tools, AGENTS.md alone,
@AGENTS.md). Part 5 counts what the window holds: 1,949, 11,897 and 12,946 tokens for the same greeting, and what is
sent again on every call and after a compact. Part 6 is how to write rules, part 7 a team repo and this repo's file.

Every terminal line is real: tools/gen_responses.py (166-01..08) ran Claude Code 2.1.353 against Ollama 0.40.25 with
qwen3-4b-32k (qwen3:4b-instruct-2507-q4_K_M with num_ctx 32768), an empty HOME, no account and no API key.
tools/gen_slides_extra.py (166-09) measured this repo's rule files with wc. No new agent runs were made for the deck.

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
RUNN = " 출력은 Claude Code 2.1.353과 Ollama 0.40.25의 qwen3-4b-32k로, 계정과 API 키 없이 실제로 받은 결과예요. Claude Code는 실행마다 조금씩 다르게 움직여서 여러분 화면은 다를 수 있어요."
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
art.append(p(f"position:absolute;left:1120px;top:612px;font-size:26px;color:#BFC6D4;white-space:nowrap", "요청마다 대화 창에 들어가요", fade(3)))
d.cover(["규칙 파일과", "대화 창"], ["CLAUDE.md에 적은 약속은", "요청마다 대화 창에 들어가요"], art,
        "오늘은 코딩 에이전트 Claude Code를 계정 없이 내 컴퓨터의 모델로 돌려요. 그리고 규칙 파일 CLAUDE.md에 약속을 적으면 에이전트가 어떻게 달라지는지 봐요. 오른쪽 위가 오늘 쓸 규칙 파일이에요. 아래 띠는 모델이 한 번에 보는 대화 창이에요. 규칙 파일은 이 창의 한 칸을 차지하고, 에이전트가 모델을 부를 때마다 다시 들어가요. 규칙이 답을 얼마나 바꾸는지, 창을 얼마나 차지하는지 실제 숫자로 확인해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("again", "1. 들어가기", "매번 하는 부탁을 CLAUDE.md에 한 번 적어 둬요")
ASK = RUN_ASK + " uv run으로 실행해 주세요. 금액은 쉼표와 원을 붙여 주세요."
b1, h1 = bubble(96, 200, 840, ASK, who="월요일의 부탁", color=USER, order=1, fs=32)
b2, h2 = bubble(984, 200, 840, ASK, who="화요일에 또", color=USER, order=2, fs=32)
o += [b1, b2]
cy = 200 + max(h1, h2) + 40
c = Code(96, cy, 1728, RULES, title="CLAUDE.md", lang="md", fs=36, sid="again")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(3, c.find("uv run"), "`uv run 파일이름`", RULE))
o.append(c.mark(3, c.find("13,000원"), '"13,000원"', RULE))
o.append(tag(96, cy + c.h + 50, "한 번 적으면 시작할 때마다 읽어요", RULE, 3, 28, lead=False))
d.save("again", o, "Claude Code 같은 코딩 에이전트를 쓰다 보면 같은 부탁을 매번 덧붙이게 돼요. 이 프로젝트는 uv run으로 실행해 달라, 금액에는 쉼표와 원을 붙여 달라 같은 말이에요. 위쪽 말풍선은 그런 상황을 그린 예시예요. 이런 약속을 프로젝트 폴더의 CLAUDE.md 파일에 한 번 적어 두면, 에이전트가 시작할 때마다 읽어서 대화 창에 넣어요. 아래가 오늘 실습에서 쓸 실제 규칙 파일이에요. 세 줄짜리예요. 이 세 줄이 정말 지켜지는지가 오늘의 첫 실험이에요.", part=("p1", "들어가기"))

o = d.page("six", "1. 들어가기", "하네스는 모델 둘레에 붙이는 여섯 칸이에요")
o.append(nbox(760, 450, 400, 170, "모델", AG, "qwen3-4b-32k", order=1, fs=40, mono=False))
SIX = [("규칙 파일", RULE, "CLAUDE.md", 96, 230, "오늘"), ("도구", TOOL, "Read, Bash, MCP", 1424, 230, "3강"), ("루프", AG, "될 때까지 다시", 96, 450, "지난 과목"),
       ("권한과 훅", LIM, "settings.json", 1424, 450, "3강"), ("검사", RES, "테스트, 검사 코드", 96, 670, "1강"), ("나눠 맡기기", GRAY, "서브에이전트", 1424, 670, "5강")]
for k, (h_, cc, s_, x, y, when) in enumerate(SIX):
    o.append(nbox(x, y, 400, 170, h_, cc, s_, order=2, fs=34, mono=False, attrs=DELAY(k * 70)))
    x0 = x + 408 if x < 760 else x - 8
    x1 = 752 if x < 760 else 1168
    o.append(arrow(x0, y + 85, x1, 535, LINE, 2, 3, 0))
o.append(outline(3, 84, 218, 424, 194, RULE, 5, 22))
o += [label(x + 200, y - 4, when, cc, 2, size=22, mono=False) for _, cc, _, x, y, when in SIX]  # after the outline, so it does not cross "오늘"
o.append(note(760, 680, 400, "오늘은 규칙 파일과, 그 파일이 들어가는 대화 창이에요.", INK, 28, rise(3)))
d.save("six", o, "번외 AI 에이전트 하네스 만들기에서 본 그림을 다시 가져왔어요. 하네스는 모델을 뺀 나머지예요. 같은 모델이라도 둘레에 무엇을 붙이느냐로 결과가 달라져요. 규칙 파일은 매번 지킬 약속, 도구는 읽고 고치고 실행하는 손이에요. 루프는 될 때까지 다시 하는 반복, 권한과 훅은 묻기, 바로 하기, 막기예요. 검사는 맞았는지 기계가 확인하는 것이고, 나눠 맡기기는 큰 일을 나눠 요약만 받는 거예요. 오늘은 왼쪽 위 규칙 파일과, 그 파일이 들어가는 대화 창을 다뤄요. 도구와 권한과 훅은 3강, 나눠 맡기기는 5강이에요.")

# =====================================================================================================================
# part 2: 준비
# =====================================================================================================================
o = d.page("modelfile", "2. 준비", "대화 창을 32K로 늘린 모델을 하나 만들어요")
c = Code(96, 200, 1000, "FROM qwen3:4b-instruct-2507-q4_K_M\nPARAMETER num_ctx 32768", title="Modelfile", lang="txt", fs=30, sid="modelfile")
o.append(c.html())
o.append(c.mark(1, 1, "num_ctx 32768", LIM))
o.append(c.tag(1, 1, "대화 창 32,768토큰", LIM))
c2 = Code(96, 200 + c.h + 40, 1000, "ollama create qwen3-4b-32k -f Modelfile\nollama list   # qwen3-4b-32k가 보이면 돼요", title="터미널에서", lang="sh", fs=28, sid="modelfile")
o.append(f'<div{rise(2)}>' + c2.html() + '</div>')
o.append(c2.mark(2, 0, "qwen3-4b-32k", AG))
by = 200 + c.h + 40 + c2.h + 60
o.append(f'<div{WIPE(3)} style="position:absolute;left:96px;top:{by}px;width:{4096 * 0.045:.0f}px;height:56px;border-radius:8px;background:{GRAY}"></div>')
o.append(p(f"position:absolute;left:{96 + 4096 * 0.045 + 18:.0f}px;top:{by + 8}px;font-family:{MONO};font-size:26px;font-weight:700;color:{GRAY}", "4,096 (그래픽 메모리가 24GiB보다 적을 때 기본)", fade(3)))
o.append(f'<div{WIPE(3)}{DELAY(150)} style="position:absolute;left:96px;top:{by + 80}px;width:{32768 * 0.045:.0f}px;height:56px;border-radius:8px;background:{LIM}"></div>')
o.append(p(f"position:absolute;left:{96 + 32768 * 0.045 + 18:.0f}px;top:{by + 88}px;font-family:{MONO};font-size:26px;font-weight:700;color:{LIM}", "32,768", fade(3)))
o.append(why("4,096토큰에는 Claude Code의 시스템 프롬프트와 기본 도구 설명이 다 안 들어가요", 4))
d.save("modelfile", o, "Claude Code는 질문 하나에도 시스템 프롬프트와 도구 설명으로 수천에서 만 토큰을 넘게 보내요. 그런데 그래픽 메모리가 24GiB보다 적은 컴퓨터에서 Ollama는 기본으로 4,096토큰만 열어 둬요. 내 창 크기는 ollama ps의 CONTEXT 칸에서 봐요. 시스템 프롬프트와 도구 설명이 창보다 크면 exceeds the available context size 오류가 나요. 처음에는 들어가도 도구 결과가 쌓여 넘치면, Ollama가 시스템 프롬프트와 마지막 말은 남기고 그 사이의 오래된 말부터 빼요. 맨 처음 부탁과 CLAUDE.md 규칙은 첫 말에 있어서 먼저 빠지고, 그래서 엉뚱하게 움직여요. 그래서 빈 폴더에 Modelfile을 만들어요. FROM 줄은 받아 둔 모델, PARAMETER num_ctx 줄은 대화 창 크기예요. ollama create로 qwen3-4b-32k라는 새 이름의 모델을 만들면, 같은 모델 파일에 창만 32K로 연 모델이 생겨요. 아래 막대는 두 창의 크기를 비율대로 그린 그림이에요. 창을 늘리면 메모리를 더 써요.", part=("p2", "준비"))

o = d.page("env", "2. 준비", "환경 변수 셋으로 Claude Code를 내 Ollama에 보내요")
c = Code(96, 200, 1728, 'export ANTHROPIC_BASE_URL=http://localhost:11434\nexport ANTHROPIC_AUTH_TOKEN=ollama\nexport ANTHROPIC_API_KEY=""\n\n# 같은 설정을 Ollama가 대신 해 주는 명령\nollama launch claude --model qwen3-4b-32k',
         title="터미널에서", lang="sh", fs=34, sid="env")
o.append(c.html())
o.append(c.mark(1, 0, "http://localhost:11434", AG))
o.append(c.tag(1, 0, "내 컴퓨터의 Ollama 주소", AG))
o.append(c.tag(2, 1, "키 대신 아무 글자", GRAY))
o.append(c.tag(2, 2, "빈 값, 계정 없이", GRAY))
dy = 200 + c.h + 60
o.append(nbox(96, dy, 340, 130, "claude", USER, "Claude Code", order=3, fs=34))
o.append(arrow(444, dy + 65, 852, dy + 65, AG, 3, 5, 18))
o.append(label(648, dy + 65, "Anthropic API와 같은 모양", AG, 3, size=22, mono=False))
o.append(nbox(860, dy, 420, 130, "Ollama", AG, "localhost:11434", order=3, fs=34, mono=False))
o.append(arrow(1288, dy + 65, 1416, dy + 65, AG, 3, 5, 18))
o.append(nbox(1424, dy, 400, 130, "qwen3-4b-32k", AG, order=3, fs=30))
d.save("env", o, "Claude Code는 원래 Anthropic 서버로 요청을 보내요. ANTHROPIC_BASE_URL을 내 컴퓨터의 Ollama 주소로 바꾸면 그쪽으로 보내요. Ollama가 Anthropic API와 같은 모양의 주소를 열어 줘서 그대로 알아들어요. AUTH_TOKEN에는 아무 글자나 넣고, API_KEY는 빈 값으로 둬요. 계정도 키도 쓰지 않아요. 같은 설정을 ollama launch claude 한 줄로 해 줄 수도 있어요. 이 과목의 실행 결과는 모두 로그인 정보가 없는 빈 HOME 폴더에서 이렇게 받았어요. 아래 그림은 요청이 가는 길을 그린 거예요.")

SR = open(os.path.join(HERE, "..", "src", "show_run.py"), encoding="utf-8").read()
SR = SR[SR.index("for line in sys.stdin:"):].rstrip()
# the optional [요청] line (--include-partial-messages) stays off the slide: the title says five kinds of lines
SR = SR[:SR.index("    elif event.get(\"type\") == \"stream_event\"")] + SR[SR.index("    elif event.get(\"type\") == \"result\""):SR.index("        if requests:")].rstrip()
SR = "\n".join(l for l in SR.split("\n") if "try:" not in l and "except" not in l and "continue" not in l and "json.loads" not in l)
o = d.page("show_run", "2. 준비", "show_run.py는 실행 기록에서 다섯 가지만 골라 찍어요")
c = Code(96, 200, 1728, SR, title="show_run.py", lang="py", fs=18, sid="show_run")
o.append(c.html())
for k, (needle, txt, col) in enumerate((("[시작]", "쓸 수 있는 도구 개수", AG), ("[도구]", "에이전트가 부른 도구와 인자", TOOL), ('"[결과]"', "도구가 돌려준 결과 (120자까지)", TOOL),
                                       ('"[답]"', "마지막 답", RES), ("[기록]", "주고받은 횟수, 입력 토큰 합계", LIM))):
    i = c.find(needle)
    o.append(c.band(1 + k, i, i, col))
    o.append(c.tag(1 + k, i, txt, col, size=24) if c.end(i) + 400 < 1800 else "")
o.append(caption(200 + c.h + 30, "이 강의 폴더에서 cp -r project ~/shop-app, cp src/show_run.py src/add_product.py ~/shop-app/ 를 치고 시작해요.", 5, size=26))
d.save("show_run", o, "claude -p는 한 번 묻고 끝나는 모드예요. 결과를 비교하기 쉬워서 오늘 예제는 모두 이렇게 실행해요. --output-format stream-json --verbose를 붙이면 에이전트가 한 일이 JSON 줄로 하나씩 나와요. 그대로는 너무 길어서 show_run.py로 다섯 가지만 골라 찍어요. 시작할 때 쓸 수 있는 도구 개수, 에이전트가 부른 도구와 인자, 도구 결과, 마지막 답, 그리고 주고받은 횟수와 입력 토큰 합계예요. 합계는 모델을 부를 때마다 보낸 토큰을 모두 더한 값이라, 여러 번 불렀다면 대화 창이 그만큼 찬 것이 아니에요. 주고받기는 도구 결과를 받은 횟수에 1을 더한 값이에요. 요청마다 얼마를 보냈는지는 명령에 --include-partial-messages를 더하면 [요청] 줄로 나와요. 화면에서는 이 줄과, JSON이 아닌 줄을 건너뛰는 try 부분을 뺐어요. 실습 폴더에는 project 폴더와 show_run.py, 5파트에서 쓸 add_product.py를 함께 복사해요.")

# =====================================================================================================================
# part 3: 규칙 없이, 규칙 넣고
# =====================================================================================================================
o = d.page("norule_run", "3. 규칙 없이, 규칙 넣고", "규칙이 없으면 python3로 실행하고 13000이라고 답해요")
t = Term(96, 200, 1728, RUN_CMD + out_rows(O("166-01"), "ai"), fs=28, title="터미널 · ~/shop-app, 규칙 파일 없음", sid="norule_run")
o.append(t.html())
o.append(t.mark(1, t.find('"Bash(uv run *)"'), '"Bash(uv run *)" "Bash(python *)" "Bash(python3 *)"', LIM))
i_py = t.find("python3 main.py")
o.append(t.mark(2, i_py, "python3 main.py", TOOL))
o.append(t.tag(2, i_py, "에이전트가 고른 명령", TOOL))
i_ans = t.find("[답]")
o.append(t.mark(3, i_ans, "**13000**", AG))
o.append(t.tag(3, i_ans, "쉼표 없이", AG))
o.append(caption(200 + t.h + 40, "--allowedTools로 uv run과 python을 둘 다 열어 두고, 에이전트가 무엇을 고르는지 봤어요.", 4))
d.save("norule_run", o, "project 폴더와 show_run.py를 복사해 둔 ~/shop-app에서, 규칙 파일 없이 main.py를 실행해서 합계를 알려 달라고 했어요. --tools Read,Bash는 쓸 수 있는 도구를 둘로 줄이는 옵션이고, --allowedTools는 묻지 않고 실행해도 되는 명령이에요. uv run과 python을 둘 다 열어 둬서 에이전트가 고를 수 있어요. 별표를 붙이면 어떤 파이썬 코드든 묻지 않고 돌아요. 오늘은 연습 폴더라서 넓게 열었고, 내 프로젝트에서는 3강처럼 명령 하나까지 좁혀요. 에이전트는 ls로 파일을 확인하고 python3 main.py를 골랐어요. 답은 쉼표 없는 13000이고 '~입니다'로 끝났어요. 모델을 세 번 불렀고, 세 번 보낸 입력 토큰을 모두 더하면 10,987개예요." + RUNN, part=("p3", "규칙 없이, 규칙 넣고"))

o = d.page("rulefile", "3. 규칙 없이, 규칙 넣고", "규칙 세 줄을 CLAUDE.md로 복사해요")
c = Code(96, 200, 1728, "cp CLAUDE.md.example CLAUDE.md", title="터미널에서", lang="sh", fs=30, sid="rulefile")
o.append(c.html())
c2 = Code(96, 200 + c.h + 40, 1728, RULES, title="CLAUDE.md", lang="md", fs=32, sid="rulefile")
o.append(f'<div{rise(1)}>' + c2.html() + '</div>')
for k, (needle, txt) in enumerate((("uv run", "실행 명령"), ("해요체", "말투"), ("13,000원", "금액 모양"))):
    i = c2.find(needle)
    o.append(badge(c2.x + c2.w - 120, c2.y(i) - 21, k + 1, RULE, 2 + k, 42))
    o.append(p(f"position:absolute;left:{c2.x + c2.w - 300}px;top:{c2.y(i) - 20:.0f}px;width:170px;text-align:right;font-size:26px;font-weight:700;color:{lt(RULE)}", e(txt), fade(2 + k)))
o.append(caption(200 + c.h + 40 + c2.h + 50, "같은 부탁을 그대로 다시 보내고, 세 줄 중 몇 줄이 지켜지는지 봐요.", 4))
d.save("rulefile", o, "project 폴더에 있는 CLAUDE.md.example을 CLAUDE.md로 복사해요. 규칙은 세 줄이에요. 첫째는 파이썬 파일을 uv run으로 실행하고 python으로 실행하지 않는다, 둘째는 답을 해요체로 짧게 쓴다, 셋째는 금액에 쉼표와 원을 붙인다예요. 셋째 줄에는 13,000원이라는 예를 같이 적었어요. 예가 있으면 모델이 덜 흔들려요. 이제 부탁은 한 글자도 바꾸지 않고 같은 명령을 다시 실행해요. 바뀐 건 이 파일 하나예요.")

o = d.page("rule_run", "3. 규칙 없이, 규칙 넣고", "규칙 세 줄 가운데 두 줄을 지켰고, 말투는 놓쳤어요")
t = Term(96, 200, 1728, RUN_CMD + wrap_words(out_rows(O("166-02"), "ai"), 28, 1728), fs=28, title="터미널 · ~/shop-app, CLAUDE.md 있음", sid="rule_run")
o.append(t.html())
i_uv = t.find('"uv run main.py"')
o.append(t.mark(1, i_uv, "uv run main.py", RES))
o.append(t.tag(1, i_uv, "1번 규칙 지킴", RES))
i_ans = t.find("[답]")
o.append(t.mark(2, i_ans, "13,000원", RES))
o.append(t.box(3, i_ans, "The sum of the order is", ERR))
o.append(t.tag(3, i_ans, "3번은 지키고 2번은 놓쳤어요", ERR))
o.append(caption(200 + t.h + 40, "작은 모델일수록 규칙을 놓치는 일이 잦아요. 큰 모델도 대화가 길어지면 잊어요.", 4))
d.save("rule_run", o, "규칙 파일을 넣고 같은 명령을 실행했어요. 이번에는 main.py를 먼저 읽고, uv run main.py로 실행했어요. 1번 규칙을 지켰어요. 금액도 13,000원이라고 써서 3번 규칙대로 나왔어요. 다만 규칙에 적은 예시 금액이 실제 합계와 똑같아서, 규칙을 따른 건지 예시를 베낀 건지는 이 실행만으로 몰라요. 예시를 9,500원으로 바꿔 다시 돌려 보면 알 수 있어요. 그런데 답이 영어로 나왔어요. 해요체로 짧게 쓰라는 2번 규칙은 놓친 거예요. 작은 모델일수록 이런 일이 잦지만, 큰 모델도 대화가 길어지면 규칙을 잊어요. 수업 준비 때는 규칙이 있는데도 main.py를 읽기만 하고 머릿속으로 계산한 적도 있었어요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 세 번 모두 그랬어요. 13,000원이라고 맞게 답했지만 uv run을 부른 줄이 없었어요. 실행했는지는 답이 아니라 도구 줄로 봐요." + RUNN)

o = d.page("score", "3. 규칙 없이, 규칙 넣고", "바뀐 건 규칙 파일 하나, 고른 명령과 금액 모양이 바뀌었어요")
rows_ = [["실행 명령", "python3 main.py", "uv run main.py", "지킴"],
         ["말투", "~입니다", "영어로 답함", "놓침"],
         ["금액", "13000", "13,000원", "지킴"],
         ["입력 토큰 합계", "10,987", "11,584", ""]]
o.append(table(96, 220, 1728, [("", 400), ("규칙 없이", 480), ("CLAUDE.md 넣고", 520), ("", 328)], rows_, fs=32, rowh=120,
               colors={(0, 2): RES, (0, 3): RES, (1, 2): ERR, (1, 3): ERR, (2, 2): RES, (2, 3): RES, (3, 1): LIM, (3, 2): LIM},
               mono_cols=(1, 2), attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rows_, 120) + 50, "요청 세 번에 보낸 토큰을 더한 값이에요. 규칙 줄과 읽은 main.py가 들어간 만큼 늘었어요.", 2))
d.save("score", o, "두 실행을 표로 나란히 놓았어요. 부탁도 모델도 도구도 같고, 바뀐 건 CLAUDE.md 하나예요. 실행 명령은 python3에서 uv run으로, 금액은 13000에서 13,000원으로 바뀌었어요. 말투만 규칙을 놓쳤어요. 마지막 줄은 모델을 세 번 부르며 보낸 입력 토큰을 모두 더한 값이에요. 10,987에서 11,584로 늘었어요. 요청 하나로 나누면 평균 3,861토큰쯤이에요. 규칙 세 줄이 들어갔고, 두 번째 실행은 main.py를 Read로 읽어서 그 내용도 대화에 쌓였거든요. 규칙 파일도 대화 창을 차지한다는 것은 5파트에서 숫자로 자세히 봐요." + RUNN)

o = d.page("request", "3. 규칙 없이, 규칙 넣고", "규칙 파일은 부탁이라서 모델이 놓칠 수 있어요")
o.append(nbox(96, 300, 360, 150, "CLAUDE.md", RULE, "글자로 된 약속", order=1, fs=34))
o.append(arrow(464, 375, 592, 375, RULE, 1, 5, 16))
o.append(nbox(600, 300, 360, 150, "대화 창", GRAY, "다른 글과 함께", order=1, fs=34, mono=False))
o.append(arrow(968, 375, 1096, 375, GRAY, 1, 5, 16))
o.append(nbox(1104, 300, 360, 150, "모델", AG, "읽고 따를지 정해요", order=1, fs=34, mono=False))
o.append(tag(1496, 375, "놓치면 그대로 지나가요", ERR, 2, 28, w=320))
o.append(nbox(96, 640, 360, 150, "settings.json", LIM, "권한 규칙, 훅", order=3, fs=30))
o.append(arrow(464, 715, 1096, 715, LIM, 3, 5, 16))
o.append(label(780, 715, "도구를 쓰기 전에 코드가 막아요", LIM, 3, size=24, mono=False))
o.append(nbox(1104, 640, 360, 150, "도구 실행", TOOL, "Bash, Write …", order=3, fs=34, mono=False))
o.append(tag(1496, 715, "3강", LIM, 3, 28))
o.append(caption(880, "꼭 지켜야 하는 것(지우면 안 되는 파일, 실행하면 안 되는 명령)은 규칙 파일이 아니라 권한과 훅으로 막아요.", 4))
d.save("request", o, "방금 해요체 규칙을 놓친 까닭은 규칙 파일이 그냥 글자이기 때문이에요. CLAUDE.md는 대화 창에 다른 글과 함께 들어가고, 따를지는 모델이 정해요. 모델이 놓치면 아무도 막지 않고 그대로 지나가요. 말투 정도는 놓쳐도 괜찮지만, 지우면 안 되는 파일이나 실행하면 안 되는 명령은 다르죠. 그런 건 아래처럼 settings.json의 권한 규칙과 훅으로 막아요. 이건 모델이 아니라 Claude Code 프로그램이 도구를 쓰기 전에 검사해서, 모델이 규칙을 잊어도 빠지지 않아요. 대신 적어 둔 모양만 막아요. 무엇을 막고 무엇을 못 막는지는 3강에서 직접 해 봐요.")

# =====================================================================================================================
# part 4: 규칙 파일 이름
# =====================================================================================================================
NOTOOL = [("cmd", f'claude -p "{RULE_ASK}" \\'), ("cmd2", '  --model qwen3-4b-32k --tools "" --output-format stream-json --verbose | uv run show_run.py')]
o = d.page("no_tools", "4. 규칙 파일 이름", "도구 없이 물으면 규칙 파일이 있는지 바로 보여요")
t = Term(96, 200, 1728, [("cmd", "rm CLAUDE.md")] + NOTOOL + out_rows(O("166-03"), "ai", keep=(6, 2)), fs=25, title="터미널 · 규칙 파일 없는 폴더", sid="no_tools")
o.append(t.html())
o.append(t.mark(1, t.find('--tools ""'), '--tools ""', LIM))
o.append(t.tag(1, t.find("[시작]"), "파일을 열어 볼 수 없어요", LIM))
o.append(t.box(2, t.find("python filename.py"), "python filename.py", ERR))
i_r = t.find("규칙에 따라")
o.append(t.mark(3, i_r, "규칙에 따라", USER))
o.append(t.mark(4, t.find("[기록]"), "1,812토큰", LIM))
o.append(caption(200 + t.h + 36, "규칙이 없으니 흔한 python 명령을 길게 설명했어요. \"규칙에 따라\"는 질문의 말을 따라 한 거예요.", 5))
d.save("no_tools", o, "규칙 파일이 정말 대화 창에 들어가는지 확인하는 방법이 있어요. 도구를 하나도 주지 않고 물어보는 거예요. --tools에 빈 글자를 주면 모델은 파일을 열어 볼 수 없어요. 그래도 규칙대로 답한다면 규칙 파일이 처음부터 창에 들어 있다는 뜻이에요. 먼저 9쪽에서 만든 CLAUDE.md를 지우고 물었어요. 원본은 CLAUDE.md.example에 남아 있어요. 흔한 python filename.py를 길게 설명했어요. 마지막 줄의 '규칙에 따라'는 질문에 있던 말을 따라 한 것일 뿐이에요. 입력은 1,812토큰이었어요. 가운데 줄은 화면에 맞게 줄였어요." + RUNN, part=("p4", "규칙 파일 이름"))

o = d.page("agents_md", "4. 규칙 파일 이름", "AGENTS.md만 있어도, @AGENTS.md로 불러와도 규칙대로 답해요")
t1 = Term(96, 200, 1728, [("dim", "# 폴더: AGENTS.md (규칙 세 줄), CLAUDE.md 없음"), ("cmd", "cp CLAUDE.md.example AGENTS.md"), ("dim", "# 13쪽의 claude -p 명령을 다시 쳐요")] + out_rows(O("166-04"), "ai"), fs=30, title="터미널 · 같은 질문, 도구 0개", sid="agents_md")
t2 = Term(96, 200 + t1.h + 30, 1728, [("dim", "# 폴더: AGENTS.md (규칙 세 줄), CLAUDE.md에는 @AGENTS.md 한 줄"), ("cmd", 'echo "@AGENTS.md" > CLAUDE.md'), ("dim", "# 13쪽의 claude -p 명령을 다시 쳐요")] + out_rows(O("166-05"), "ai"), fs=30, title="터미널 · 같은 질문, 도구 0개", sid="agents_md")
o += [t1.html(), f'<div{rise(2)}>' + t2.html() + '</div>']
o.append(t1.mark(1, t1.find("[답]"), "`uv run 파일이름`", RES))
o.append(t2.mark(2, t2.find("[답]"), "`uv run 파일이름`", RES))
o.append(t1.mark(3, t1.find("[기록]"), "1,965토큰", LIM))
o.append(t2.mark(3, t2.find("[기록]"), "1,994토큰", LIM))
o.append(t2.tag(3, t2.find("[기록]"), "불러오기 줄만큼 조금 더", LIM))
o.append(caption(200 + t1.h + 30 + t2.h + 44, "Claude Code는 CLAUDE.md가 없으면 AGENTS.md를 읽고, @파일이름은 그 파일을 불러와 함께 넣어요.", 4))
d.save("agents_md", o, "이번에는 같은 규칙을 CLAUDE.md가 아니라 AGENTS.md에만 적었어요. AGENTS.md는 Codex CLI 같은 다른 코딩 에이전트도 읽는 이름이에요. 도구가 없는데도 uv run 파일이름이라고 규칙대로 답했어요. Claude Code는 CLAUDE.md가 없으면 AGENTS.md를 읽어요. 아래는 AGENTS.md를 그대로 두고, CLAUDE.md에 @AGENTS.md 한 줄만 적은 폴더예요. 앞에 @를 붙이면 그 파일을 불러와 함께 넣어요. 답은 같고, 입력이 1,965에서 1,994로 조금 늘었어요. 불러오기 줄 자체도 들어가기 때문이에요. 맨 윗줄의 폴더 설명은 화면에 붙인 메모예요. 파일을 만든 다음 13쪽의 claude -p 명령을 그대로 다시 쳐요." + RUNN)

o = d.page("which_file", "4. 규칙 파일 이름", "여러 도구를 함께 쓰면 공통 규칙은 AGENTS.md에 둬요")
rows_ = [["CLAUDE.md", "Claude Code", "Claude Code만 쓸 때"],
         ["AGENTS.md", "Codex CLI 등 여러 도구, Claude Code는 CLAUDE.md가 없을 때", "여러 도구를 함께 쓸 때 공통 규칙"],
         ["CLAUDE.md 안의 @AGENTS.md", "Claude Code", "공통 규칙은 AGENTS.md에 두고 Claude Code도 읽게 할 때"]]
o.append(table(96, 220, 1728, [("파일", 520), ("누가 읽나요", 640), ("언제 쓰나요", 568)], rows_, fs=28, rowh=130,
               colors={(0, 0): RULE, (1, 0): RULE, (2, 0): RULE}, mono_cols=(0,), attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 130) + 50, "팀에서 Claude Code와 Codex CLI를 같이 쓰면, CLAUDE.md에는 @AGENTS.md와 Claude Code에만 필요한 몇 줄을 둬요.", 2))
d.save("which_file", o, "세 가지를 표로 정리해요. CLAUDE.md는 Claude Code만 읽어요. AGENTS.md는 Codex CLI를 비롯한 여러 코딩 에이전트가 읽는 공통 이름이고, Claude Code는 CLAUDE.md가 없을 때 읽어요. CLAUDE.md 안에 @AGENTS.md를 적으면 Claude Code가 AGENTS.md를 불러와요. 팀원마다 다른 코딩 에이전트를 쓴다면 공통 규칙은 AGENTS.md 한 곳에 적고, CLAUDE.md에는 불러오기 줄과 Claude Code에만 필요한 몇 줄을 둬요. 그러면 규칙을 고칠 때 한 파일만 고치면 돼요.")

# =====================================================================================================================
# part 5: 대화 창
# =====================================================================================================================
def rec(k):
    return [r for r in out_rows(O(k), "ai") if not r[1].startswith("[답]")]


CT = ([("dim", "# 1) 도구 0개, 규칙 3줄"), ("cmd", "rm AGENTS.md && cp CLAUDE.md.example CLAUDE.md"), ("cmd", f'claude -p "{HELLO}" --model qwen3-4b-32k --tools ""')] + rec("166-06")
      + [("dim", ""), ("dim", "# 2) 기본 도구 모두, 규칙 3줄"), ("cmd", f'claude -p "{HELLO}" --model qwen3-4b-32k')] + rec("166-07")
      + [("dim", ""), ("dim", "# 3) 도구 0개, 규칙 3줄 + 상품 설명 300줄"), ("cmd", "uv run add_product.py"), ("cmd", f'claude -p "{HELLO}" --model qwen3-4b-32k --tools ""')] + rec("166-08"))
o = d.page("ctx_runs", "5. 대화 창", "같은 인사에 보낸 토큰이 여섯 배 넘게 차이 나요")
t = Term(96, 200, 1728, CT, fs=24, title="터미널 · 셋 다 같은 인사, 같은 답 (--output-format 줄은 뺐어요)", sid="ctx_runs")
o.append(t.html())
for k, (needle, w, col) in enumerate((("1,949", "1,949토큰", GRAY), ("11,897", "11,897토큰", TOOL), ("12,946", "12,946토큰", RULE))):
    i = t.find(needle)
    o.append(t.mark(1 + k, i, w, col))
o.append(t.mark(2, t.find("22개"), "22개", TOOL))
o.append(caption(200 + t.h + 36, "답은 셋 다 같은 한 줄 인사였어요. 달라진 건 보낸 것뿐이에요.", 4))
d.save("ctx_runs", o, "같은 인사말을 세 가지 설정으로 보내고 기록 줄의 입력 합계를 비교했어요. 셋 다 모델을 한 번만 불러서 합계가 곧 요청 하나의 크기예요. 셋 다 1파트의 세 줄 규칙이 있는 폴더예요. 도구 없이 보내면 1,949토큰이에요. --tools를 빼서 기본 도구 22개를 모두 켜면 11,897토큰이에요. 도구 없이 보내되 add_product.py로 CLAUDE.md 뒤에 상품 설명 300줄을 붙이면 12,946토큰이에요. 다 봤으면 cp CLAUDE.md.example CLAUDE.md로 세 줄만 남겨요. 답은 셋 다 같은 한 줄 인사여서 화면에서는 답 줄을 뺐어요. 명령 뒤의 --output-format 부분도 줄였어요. 기본 도구를 모두 켠 실행은 이 컴퓨터에서 몇 분이 걸렸어요." + RUNN, part=("p5", "대화 창"))

o = d.page("ctx_stack", "5. 대화 창", "도구 설명 22개보다 300줄 규칙 파일이 더 커요")
SCL = 1400 / 13000
rows3 = [("도구 0개, 규칙 3줄", [(1949, GRAY, "")], "1,949"),
         ("도구 22개, 규칙 3줄", [(1949, GRAY, ""), (11897 - 1949, TOOL, "도구 설명 +9,948")], "11,897"),
         ("도구 0개, 규칙 + 300줄", [(1949, GRAY, ""), (12946 - 1949, RULE, "규칙 300줄 +10,997")], "12,946")]
for k, (lab, parts_, tot) in enumerate(rows3):
    y = 240 + k * 190
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:28px;font-weight:700;color:{INK}", e(lab), fade(1 + k)))
    o.append(seg_bar(96, y + 52, 70, parts_, 1 + k, SCL))
    w_ = sum(n for n, _, _ in parts_) * SCL
    o.append(p(f"position:absolute;left:{96 + w_ + 20:.0f}px;top:{y + 64}px;font-family:{MONO};font-size:32px;font-weight:700;color:{INK}", tot, COUNT(1 + k)))
o.append(tag(640, 260, "회색은 시스템 프롬프트, 규칙 3줄, 질문", GRAY, 1, 26, lead=False))
o.append(caption(830, "규칙 파일은 매 요청에 다시 들어가요. 길수록 돈(클라우드)이나 시간(로컬)이 들고, 코드가 들어갈 자리가 줄어요.", 4))
d.save("ctx_stack", o, "앞 장의 세 숫자를 막대로 옮겼어요. 회색은 셋에 공통으로 든 시스템 프롬프트, 규칙 세 줄, 질문이에요. 둘째 막대의 보라색은 도구 22개의 설명이에요. 두 실행의 차이로 어림하면 9,948토큰이에요. 셋째 막대의 파란색은 상품 설명 300줄이에요. 10,997토큰으로 도구 22개보다 더 커요. 규칙 파일은 질문할 때마다 다시 들어가요. 클라우드 모델이라면 매번 돈, 로컬 모델이라면 매번 시간이 들고, 정작 읽어야 할 코드가 들어갈 자리도 줄어요. 칸별 숫자는 실행끼리의 차이로 어림한 값이에요." + RUNN)

o = d.page("ctx_every", "5. 대화 창", "모델을 부를 때마다 규칙과 도구 설명을 다시 보내요")
conv = [("1번째 요청", 120, "부탁"), ("2번째 요청", 360, "부탁 + main.py 읽은 결과"), ("3번째 요청", 520, "부탁 + 읽은 결과 + 실행 결과 13000")]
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
o.append(p(f"position:absolute;left:1600px;top:396px;width:224px;font-size:30px;line-height:1.5;font-weight:700;color:{LIM};word-break:keep-all", "세 요청의 합<br>11,584토큰", fade(3)))
o.append(caption(780, "실제 기록은 \"주고받기 3번, 입력 합계 11,584토큰\"이에요. 회색 칸은 세 번 모두 같은 크기로 다시 들어가요.", 4))
d.save("ctx_every", o, "규칙을 넣은 실행의 기록은 주고받기 3번, 입력 합계 11,584토큰이었어요. 에이전트는 도구를 부를 때마다 모델을 새로 불러요. 모델은 앞 대화를 기억하지 못해서, 부를 때마다 시스템 프롬프트, 도구 설명, CLAUDE.md, 지금까지의 대화와 도구 결과를 모두 다시 보내요. 회색 칸은 세 번 모두 똑같이 들어가고, 주황 칸만 점점 길어져요. 그래서 규칙 파일 한 줄을 늘리면 그 한 줄이 호출 수만큼 다시 들어가요. 11,584는 세 요청의 입력을 모두 더한 값이에요. 대화 창에 한 번에 들어간 양은 요청 하나의 크기라서, 평균 3,861토큰쯤이에요. 숫자 11,584만 실제 기록이고, 칸의 길이는 흐름을 보여 주려고 그린 그림이에요." + RUNN)

o = d.page("compact", "5. 대화 창", "창이 차면 앞 대화를 요약하고, CLAUDE.md는 다시 읽어 넣어요")
o.append(p(f"position:absolute;left:96px;top:220px;font-size:28px;font-weight:700;color:{INK}", "요약 전 (창이 거의 찼어요)", fade(1)))
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:270px;width:1728px;height:90px;box-sizing:border-box;border:4px solid {LIM};border-radius:12px;display:flex;flex-direction:row;overflow:hidden">'
         + "".join(f'<div style="width:{w}px;flex:none;background:{bg};display:flex;align-items:center;justify-content:center"><p style="font-size:24px;font-weight:700;color:#FFFFFF;white-space:nowrap">{e(s)}</p></div>'
                   for s, w, bg in (("시스템 + 도구", 300, GRAY), ("CLAUDE.md", 200, RULE), ("말로 한 부탁", 220, USER), ("앞 대화와 도구 결과", 1000, "#8A6A3A"))) + '</div>')
o.append(arrow(960, 380, 960, 470, LIM, 2, 5, 18))
o.append(label(1120, 425, "자동 요약 (compact)", LIM, 2, size=26, mono=False))
o.append(p(f"position:absolute;left:96px;top:490px;font-size:28px;font-weight:700;color:{INK}", "요약 뒤", fade(3)))
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:540px;width:1728px;height:90px;box-sizing:border-box;border:4px solid {LIM};border-radius:12px;display:flex;flex-direction:row;overflow:hidden">'
         + "".join(f'<div style="width:{w}px;flex:none;background:{bg};display:flex;align-items:center;justify-content:center"><p style="font-size:24px;font-weight:700;color:#FFFFFF;white-space:nowrap">{e(s)}</p></div>'
                   for s, w, bg in (("시스템 + 도구", 300, GRAY), ("CLAUDE.md 다시 읽음", 280, RULE), ("요약", 260, AG))) + '</div>')
o.append(tag(96, 668, "말로 한 부탁은 요약에 묻힐 수 있어요", USER, 3, 28, lead=False))
o.append(chip(96, 750, "/context", RULE, rise(4), fs=30))
o.append(p(f"position:absolute;left:310px;top:756px;font-size:28px;color:{INK}", "무엇이 창을 차지하는지 보기", fade(4)))
o.append(chip(96, 840, "/compact", LIM, rise(4), fs=30))
o.append(p(f"position:absolute;left:310px;top:846px;font-size:28px;color:{INK}", "지금 요약하기 (대화형으로 쓸 때)", fade(4)))
o.append(caption(940, "계속 지킬 약속은 말로 하지 말고 CLAUDE.md에 적어요.", 5))
d.save("compact", o, "대화가 길어져 창이 차면 Claude Code는 앞 대화를 요약해서 줄여요. 이걸 compact라고 해요. Claude Code 공식 문서의 What survives compaction 표에 따르면, 프로젝트 맨 위의 CLAUDE.md는 요약한 뒤에도 파일에서 다시 읽어 넣어요. 반대로 대화 중에 말로 한 부탁은 요약 속에 묻혀서 사라질 수 있어요. 그래서 계속 지킬 약속은 말로 하지 말고 CLAUDE.md에 적어요. 대화형으로 쓸 때는 /context로 무엇이 창을 차지하는지 보고, /compact로 원할 때 요약할 수 있어요. 이 띠는 요약 전후를 보여 주려고 그린 그림이에요. 수업 준비 때 창 크기를 32K로 알려 주고 기본 도구로 돌렸더니 자동 요약이 돌아 17분 넘게 걸렸어요.")

# =====================================================================================================================
# part 6: 좋은 규칙
# =====================================================================================================================
o = d.page("good_rules", "6. 좋은 규칙", "규칙은 명령 그대로, 예를 들어, 기계가 확인할 수 있게 써요")
rows_ = [["uv run 파일이름으로 실행해요", "실행은 알아서 잘 해요", "명령이 그대로 있어야 따라 해요"],
         ["금액은 \"13,000원\"처럼 써요", "금액을 보기 좋게 써요", "예가 있으면 덜 흔들려요"],
         ["커밋 전에 uv run pytest가 통과해야 해요", "테스트를 잘 해요", "기계가 확인할 수 있어요"],
         ["50줄 안팎, 자주 틀리는 것 위주", "팀 문서 전체 붙여 넣기", "매번 대화 창을 차지해요"]]
o.append(table(96, 220, 1728, [("이렇게", 680), ("이렇게는 말고", 480), ("까닭", 568)], rows_, fs=28, rowh=120,
               colors={(i, 0): RES for i in range(4)} | {(i, 1): ERR for i in range(4)}, attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 120) + 50, "\"잘\", \"보기 좋게\"는 모델마다 다르게 읽어요. 따라 칠 수 있는 글자로 써요.", 2))
d.save("good_rules", o, "첫째, 명령은 그대로 적어요. '실행은 알아서 잘 해요'로는 무엇을 칠지 알 수 없어요. 둘째, 예를 들어요. 보기 좋게 쓰라는 말보다 13,000원이라는 예가 분명해요. 대신 예시는 실제 답과 다른 값으로 적어요. 같으면 모델이 베꼈는지 알 수 없어요. 셋째, 기계가 확인할 수 있게 써요. pytest가 통과해야 한다는 규칙은 지켰는지 바로 확인돼요. 넷째, 짧게 써요. 50줄 안팎에서 자주 틀리는 것 위주로 적어요.", part=("p6", "좋은 규칙"))

o = d.page("pointer", "6. 좋은 규칙", "가끔 필요한 긴 자료는 따로 두고 길만 적어요")
c = Code(96, 200, 1728, RULES.rstrip() + "\n- 상품 설명은 `docs/product.md`를 읽어요.", title="CLAUDE.md", lang="md", fs=36, sid="pointer")
o.append(c.html())
i = c.find("docs/product.md")
o.append(c.band(1, i, i, RULE))
o.append(c.tag(1, i, "300줄 대신 한 줄", RULE))
my = 200 + c.h + 60
o.append(nbox(96, my, 420, 150, "docs/product.md", GRAY, "상품 설명 300줄", order=2, fs=30))
o.append(arrow(524, my + 75, 772, my + 75, TOOL, 2, 5, 16, dash=True))
o.append(label(648, my + 40, "필요할 때만 Read", TOOL, 2, size=22, mono=False))
o.append(nbox(780, my, 420, 150, "에이전트", AG, "상품을 물을 때", order=2, fs=30, mono=False))
o.append(tag(1232, my + 75, "3강의 스킬이 이 생각을 더 밀고 가요", AG, 3, 28))
d.save("pointer", o, "그럼 상품 설명 300줄 같은 자료는 어디에 둘까요. 규칙 파일에 붙이지 말고 docs/product.md처럼 따로 두고, 규칙 파일에는 '상품 설명은 docs/product.md를 읽어요' 한 줄만 적어요. 그러면 평소에는 한 줄만 창에 들어가고, 상품을 물을 때만 에이전트가 Read 도구로 그 파일을 열어요. 마지막 줄은 오늘 실행에 쓴 규칙 파일이 아니라 이렇게 쓰면 된다는 예시예요. 3강의 스킬은 이 생각을 더 밀고 가요. 이름과 한 줄 설명만 창에 두고, 필요할 때 절차 전체를 꺼내 써요.")

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("team", "7. 실제 상황", "팀 레포에는 AGENTS.md 하나로 공통 규칙을 둬요")
tree = "team-repo/\n├── AGENTS.md      # 공통 규칙\n├── CLAUDE.md      # @AGENTS.md + Claude Code만의 몇 줄\n├── docs/\n│   └── product.md    # 가끔 읽는 긴 자료\n└── main.py"
c = Code(96, 200, 1340, tree, title="폴더 구조", lang="txt", fs=38, sid="team")
o.append(c.html())
o.append(c.band(1, 1, 1, RULE))
o.append(c.band(2, 2, 2, RULE))
o.append(c.band(3, 4, 4, GRAY))
for k, (who, i, cc) in enumerate((("Codex CLI, 다른 도구", 1, TOOL), ("Claude Code", 2, AG))):
    o.append(chip(1470, c.y(i) - 25, who, cc, rise(1 + k), fs=24, mono=False))
o.append(caption(200 + c.h + 60, "규칙을 고칠 때는 AGENTS.md 한 곳만 고쳐요.", 4))
d.save("team", o, "팀 레포에 적용하면 이런 모양이에요. 공통 규칙은 AGENTS.md에 적어요. Codex CLI처럼 AGENTS.md를 읽는 도구는 그대로 읽어요. CLAUDE.md에는 @AGENTS.md 한 줄과 Claude Code에만 필요한 몇 줄을 둬요. 상품 설명처럼 가끔 읽는 긴 자료는 docs 폴더에 두고 규칙 파일에는 길만 적어요. 이렇게 두면 규칙을 고칠 때 AGENTS.md 한 곳만 고치면 되고, 어떤 도구를 쓰든 같은 규칙을 읽어요. 이 폴더 구조는 설명을 위한 예시예요.", part=("p7", "실제 상황"))

W = O("166-09").split("\n")
o = d.page("this_repo", "7. 실제 상황", "이 수업 레포의 규칙 파일도 같은 방식으로 읽혀요")
t = Term(96, 200, 1728, [("cmd", "wc -l -c AGENTS.md training/CLAUDE.md")] + out_rows("\n".join(W[:3])) + [("cmd", "grep '^## ' training/CLAUDE.md")] + out_rows("\n".join(W[5:])),
         fs=31, title="터미널 · 레포 맨 위", sid="this_repo")
o.append(t.html())
o.append(t.mark(1, 1, "46", RES))
o.append(t.mark(2, 2, "320", ERR))
o.append(t.mark(2, 2, "286860", ERR))
o.append(t.tag(2, 2, "줄이 아주 길어요", ERR))
o.append(caption(200 + t.h + 40, "그래서 이 과목의 실행 결과는 레포 밖 임시 폴더에서 받았어요. 레포 안에서 돌리면 이 파일까지 창에 들어가요.", 3))
d.save("this_repo", o, "이 수업 자료를 만드는 레포에도 규칙 파일이 있어요. 맨 위의 AGENTS.md는 46줄이에요. training 폴더의 CLAUDE.md는 320줄, 28만 바이트가 넘어요. 파이썬으로 세면 글자가 18만 자쯤이에요. Claude Code는 실행한 폴더의 위쪽 폴더에 있는 CLAUDE.md도 읽어서, 이 레포 안에서 실습을 돌리면 이 파일까지 대화 창에 들어가요. 그래서 이 과목의 실행 결과는 레포 밖 임시 폴더에서 받았어요. 이 파일은 큰 클라우드 모델로 자료를 만들 때 쓰는 파일이에요. 여러분 프로젝트는 50줄 안팎에서 시작하고, 길어지면 오늘처럼 따로 떼어 내요. 숫자는 2026년 12월 21일에 잰 값이라 지금은 다를 수 있어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Claude Code doesn't recognize the model <span style=\"white-space:nowrap\">\"qwen3-4b-32k\",</span> so it assumes a context window of 1m tokens.", "Claude Code가 모르는 모델 이름이라 창 크기를 짐작했어요", "실습에는 문제없어요. 맞추면 요약이 자주 일어나 느려져요"],
           ["exceeds the available context size 오류가 나거나, 답이 엉뚱하고 도구를 안 불러요", "대화 창이 작아 요청이 안 들어가거나, 처음 부탁과 규칙이 빠졌어요", "num_ctx를 늘린 모델로 실행해요"],
           ["한 번 묻는 데 몇 분이 걸려요", "기본 도구 설명이 1만 토큰을 넘어요", "--tools로 필요한 도구만 켜요"],
           ["Claude requested permissions to read from … but you haven't granted it yet.", "claude -p에서는 물어볼 사람이 없어 거절돼요", "프로젝트 폴더 안에서 실행하고, 필요하면 <span style=\"white-space:nowrap\">--allowedTools</span>로 열어요"],
           ["규칙을 적었는데 안 지켜요", "규칙 파일은 부탁이에요", "짧고 구체적으로 고치고, 꼭 지킬 것은 3강의 권한과 훅으로 막아요"]],
          "첫 줄과 넷째 줄은 Claude Code가 실제로 낸 메시지예요. 둘째 줄의 영어 글은 요청 하나가 대화 창보다 클 때 Ollama가 돌려주는 메시지예요. 첫 줄은 qwen3-4b-32k라는 이름을 Claude Code가 몰라서 창 크기를 100만 토큰으로 짐작했다는 뜻이에요. 실습에는 문제없어요. CLAUDE_CODE_MAX_CONTEXT_TOKENS로 32768을 알려 주면 맞출 수 있지만, 작은 창이라 자동 요약이 자주 돌아 아주 느려져요. 넷째 줄은 실행한 폴더 밖을 읽으려 할 때 나요. 나머지는 증상이에요. 규칙이 안 지켜지면 먼저 규칙을 짧고 구체적으로 고쳐 보고, 꼭 지켜야 하면 3강의 방법으로 막아요.",
          cols=(("메시지·증상", 760), ("원인", 480), ("해결", 488)), fs=26, rowh=124)
d.recap([("Claude Code를 로컬 모델로", "환경 변수 셋", "ANTHROPIC_BASE_URL=http://localhost:11434", AG),
         ("한 번 묻고 기록 보기", "claude -p", 'claude -p "질문" --output-format stream-json --verbose', USER),
         ("쓸 도구 줄이기", "--tools", '--tools Read,Bash   /   --tools ""', TOOL),
         ("매번 지킬 약속", "CLAUDE.md", "- `uv run 파일이름`으로 실행해요.", RULE),
         ("여러 도구의 공통 규칙", "AGENTS.md", "CLAUDE.md 안에 @AGENTS.md", RULE),
         ("창을 차지하는 것 보기", "/context", "/context   /compact", LIM)],
        "부탁으로 안 되는 것을 권한과 훅으로 강제하고, 스킬과 MCP를 붙여요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. Claude Code를 로컬 모델로 돌릴 때는 환경 변수 셋, 한 번 묻고 기록을 볼 때는 claude -p와 stream-json, 도구를 줄일 때는 --tools예요. 매번 지킬 약속은 CLAUDE.md, 여러 도구가 같이 읽을 공통 규칙은 AGENTS.md에 적고 @AGENTS.md로 불러와요. 대화형으로 쓸 때는 /context로 창을 차지하는 것을 봐요. 다음 강의에서는 오늘 놓친 규칙처럼 부탁으로는 안 되는 것을 권한과 훅으로 막고, 스킬과 MCP를 붙여요.")
d.cheatsheet("규칙 파일과 대화 창",
             ("명령과 파일", RULE, [("ollama create", "num_ctx 32768 모델 만들기"), ("ANTHROPIC_BASE_URL", "localhost:11434로 보내기"), ("claude -p \"질문\"", "한 번 묻고 끝내기"),
                                  ("--tools Read,Bash", "쓸 도구 정하기 (\"\"면 0개)"), ("CLAUDE.md", "Claude Code가 읽는 규칙"), ("@AGENTS.md", "공통 규칙 불러오기")]),
             ("오늘 본 숫자", LIM, [("1,949", "도구 0개, 규칙 3줄"), ("11,897", "기본 도구 22개를 켰을 때"), ("12,946", "규칙 파일에 300줄을 붙였을 때"),
                                  ("3개 중 2개", "작은 모델이 지킨 규칙 수"), ("50줄 안팎", "규칙 파일 길이의 출발점"), ("/compact", "요약 뒤에도 CLAUDE.md는 다시 읽어요")]),
             "왼쪽은 오늘 쓴 명령과 파일, 오른쪽은 오늘 실제로 본 숫자예요. 규칙 파일을 쓸 때 오른쪽 숫자를 떠올리세요. 짧게, 명령 그대로, 예를 들어 써요. 꼭 지켜야 하는 것은 다음 강의에서 강제로 바꿔요.", kw=(330, 260))

PARTS = [("Lightbulb", USER, "들어가기", "again", "six"), ("Settings", AG, "준비", "modelfile", "show_run"), ("Code", RULE, "규칙 없이, 규칙 넣고", "norule_run", "request"),
         ("Search", RULE, "규칙 파일 이름", "no_tools", "which_file"), ("Database", LIM, "대화 창", "ctx_runs", "compact"), ("Star", RES, "좋은 규칙", "good_rules", "pointer"),
         ("Link", TOOL, "실제 상황", "team", "this_repo")]
WANT = ["cover", "toc", "again", "six", "modelfile", "env", "show_run", "norule_run", "rulefile", "rule_run", "score", "request", "no_tools", "agents_md", "which_file",
        "ctx_runs", "ctx_stack", "ctx_every", "compact", "good_rules", "pointer", "team", "this_repo", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 같은 부탁을 매번 하는 문제와 하네스의 여섯 칸이에요. 2파트는 Claude Code를 계정 없이 로컬 모델로 띄워요. 3파트는 규칙 파일이 있을 때와 없을 때를 비교하고, 4파트는 CLAUDE.md와 AGENTS.md 이름을 봐요. 5파트는 규칙 파일과 도구 설명이 대화 창을 얼마나 차지하는지 숫자로 봐요. 6파트는 좋은 규칙 쓰기, 7파트는 팀 레포와 이 레포의 규칙 파일이에요.")
