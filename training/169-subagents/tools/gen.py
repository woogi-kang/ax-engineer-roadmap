"""Generates every slide of "서브에이전트와 멀티 에이전트" (AI 에이전트와 하네스 5강) and slides/deck.json.

Story: the product page says 5,000원 and the order says 4500. Checking many files fills the main agent's context window.
A subagent reads in a window of its own and hands back only its report. Part 1 draws that and sets today's job (main.py
against products.md). Part 2 writes .claude/agents/price-checker.md (tools: Read, model: inherit), the environment that
makes the main agent wait and keeps every model name local, and the "(서브)" mark in show_run.py. Part 3 runs the job
directly and delegated: both find the note, the delegated main never saw the files, but its input total was larger (8,419
against 5,404 tokens) because the files were small. Part 4 asks the read-only checker to edit and the main agent does it
itself. Part 5 defines the same agent in code (AgentDefinition): the answer gives both prices, lists a product whose price
is the same, and leaves one product out (six runs: three right, two "the prices match", one without a product name). Part 6 is when to split and the shapes of many agents, ending the subject.

Every terminal line is real: tools/gen_responses.py (169-01..04) ran Claude Code 2.1.353 and claude-agent-sdk 0.2.200
against Ollama 0.40.25 with qwen3-4b-32k on a 4-CPU Linux runner (2027-01-02), an empty HOME, no account and no API key,
with CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1. The first failed trial (background start, no Read, sonnet) comes from the
README's notes.

Colors (the same role on all five decks of AI 에이전트와 하네스): the user's request orange OR, the agent or model teal
TEAL (the main agent) with slate SLATE for the subagent's own window, tool calls purple PUR, rules and agent files blue
BL, permissions and limits magenta MAG, results green GR, errors and blocks red RED.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the agent file or one diagram
2. terms sit on the thing as leader tags, bands and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. what lives in which window is drawn, never only told (two windows side by side)
5. a comparison changes one thing (the same job alone and delegated, the same agent in a file and in code)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "서브에이전트와 멀티 에이전트", subject="AI 에이전트와 하네스", n=5)
O = lambda k: read_out(HERE, k).replace("\t", "    ")  # noqa: E731
USER, AG, TOOL, RULE, LIM, RES, ERR, SUB_ = OR, TEAL, PUR, BL, MAG, GR, RED, SLATE
RUNN = " 강의에 나오는 출력은 Claude Code 2.1.353과 로컬 모델 qwen3-4b-32k로 실제로 받은 결과예요. 에이전트는 실행할 때마다 다르게 움직일 수 있어서 여러분의 화면은 다를 수 있어요."
PJ = os.path.join(HERE, "..", "project")
rd = lambda *a: open(os.path.join(HERE, "..", *a), encoding="utf-8").read().rstrip("\n")  # noqa: E731
ASK_SOLO = "main.py와 products.md의 가격이 같은지 확인하고, 결과를 알려 주세요."
ASK_DEL = "price-checker 에이전트에게 main.py와 products.md의 가격이 같은지 확인하게 하고, 결과를 알려 주세요."
ASK_FIX = "price-checker 에이전트에게 products.md의 스프링노트 가격을 4,500원으로 고치게 해 주세요."


def cmd(question, opts):
    return [("cmd", f'claude -p "{question}" \\'), ("cmd2", f"  --model qwen3-4b-32k {opts} \\"), ("cmd2", "  --output-format stream-json --verbose | uv run ../src/show_run.py")]


def run_rows(text):
    rows = []
    for l in text.split("\n"):
        if l.startswith("$ "):
            rows.append(("cmd", l[2:]))
        elif l.startswith("… ("):
            rows.append(("dim", l))
        elif l.startswith("  (서브)"):
            rows.append(("hdr", l))
        else:
            rows += out_rows(l, "ai")
    return rows


def soft(rows, fs, room=1676):
    """Break long rows between words, so no word is cut in the middle (the terminal itself only knows the width)."""
    out = []
    for kind, text in rows:
        while kind not in ("cmd", "cmd2"):
            parts = wrap_mono(text, fs, room)
            if len(parts) < 2:
                break
            cut = len(parts[0])
            if text[cut - 1] != " " and text[cut] != " " and " " in text[:cut].strip():
                cut = text.rindex(" ", 0, cut) + 1
            out.append((kind, text[:cut]))
            text = text[cut:].lstrip(" ")
        out.append((kind, text))
    return out


def window(x, y, w, h, title, color, items, order, note_=None):
    """A context window drawn as a column of colored strips: items = [(text, color, height)]."""
    out = (f'<div{rise(order)} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-sizing:border-box;border-radius:16px;border:4px solid {color};'
           f'background:#FFFFFF;display:flex;flex-direction:column;gap:10px;padding:20px">'
           + p(f"font-size:26px;font-weight:900;color:{color}", e(title)))
    for t, c, hh in items:
        out += (f'<div style="height:{hh}px;flex:none;border-radius:8px;background:{c};display:flex;align-items:center;padding:0 16px">'
                + p(f"font-size:26px;font-weight:700;color:{INK if c == '#C9CED8' else '#FFFFFF'};white-space:nowrap", e(t)) + '</div>')
    return out + '</div>'


# =====================================================================================================================
# cover
# =====================================================================================================================
DK = "#252C3A"
art = [chip(1120, 300, "메인", lt(AG), rise(1), fs=30, bg=DK)]
art.append(arrow(1226, 330, 1380, 330, "#BFC6D4", 2, 4, 14))
art.append(chip(1392, 300, "price-checker", lt(SUB_), rise(2), fs=30, bg=DK))
for k, f_ in enumerate(("main.py", "products.md")):
    art.append(chip(1378 + k * 170, 400, f_, "#BFC6D4", rise(2) + DELAY(120 + k * 80), fs=22, bg=DK))
art.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{lt(RES)}" stroke-width="4" stroke-linecap="round"><path d="M1528,464 C1528,560 1166,560 1166,372"/><path d="M1153,390 L1166,372 L1179,390"/></g></svg>')
art.append(p(f"position:absolute;left:1220px;top:560px;font-size:26px;color:#BFC6D4;white-space:nowrap", "보고만 전달해요", fade(3)))
d.cover(["서브에이전트와", "멀티 에이전트"], ["파일은 따로 읽게 하고", "보고만 받아요"], art,
        "AI 에이전트와 하네스 과목의 마지막 강의예요. 에이전트에게 파일을 많이 읽게 하면 읽은 내용이 대화에 계속 쌓여요. 서브에이전트에게 맡기면 파일은 서브에이전트의 컨텍스트 창에만 쌓이고, 메인은 보고만 받아요. 오른쪽처럼 메인 에이전트가 price-checker에게 일을 맡기면, price-checker가 파일 두 개를 읽고 결과를 알려 줘요. 오늘은 이 서브에이전트를 만들어서 직접 할 때와 맡길 때의 토큰을 비교하고, 권한을 줄이는 방법과 보고가 맞는지 확인하는 방법을 살펴볼게요.")

# =====================================================================================================================
# part 1: 서브에이전트가 필요한 상황
# =====================================================================================================================
P1 = "1. 서브에이전트가 필요한 상황"
o = d.page("fill", P1, "파일을 읽을수록 컨텍스트 창이 차요")
o.append(window(96, 210, 1728, 560, "메인 에이전트의 컨텍스트 창", AG,
                [("시스템 프롬프트 + 도구 설명 + CLAUDE.md", GRAY, 66), ("부탁한 일", USER, 56), ("상품 파일 1", TOOL, 66), ("상품 파일 2", TOOL, 66),
                 ("상품 파일 3 … 주문 로그 300줄", TOOL, 110), ("앞으로 쓸 수 있는 자리", "#C9CED8", 56)], 1))
o.append(tag(1300, 722, "점점 줄어요", ERR, 2, 28))
o.append(caption(820, "쌓인 내용을 모델을 호출할 때마다 다시 보내니, 느려지고 토큰도 늘어요.", 3))
d.save("fill", o, "상품 화면에는 스프링노트가 5,000원으로 나오는데 주문은 4,500원으로 계산된 일이 있었어요. 이런 상품이 더 있는지 찾으려고 에이전트에게 모든 상품 파일을 읽게 하면, 읽은 파일과 로그가 컨텍스트 창에 쌓여요. 2강에서 본 것처럼 쌓인 내용은 모델을 호출할 때마다 모두 다시 보내고요. 창이 차면 Claude Code가 앞의 대화를 요약하는데, 이때 처음에 적은 지시의 일부가 빠질 수 있어요. 그림의 높이는 실제 토큰 비율이 아니에요.", part=("p1", "서브에이전트가 필요한 상황"))

o = d.page("picture", P1, "서브에이전트는 따로 읽고 보고만 전달해요")
o.append(window(96, 210, 760, 560, "메인의 컨텍스트 창", AG, [("시스템 + 도구 설명", GRAY, 80), ("부탁한 일", USER, 70), ("Agent 도구 호출", TOOL, 80), ("보고", RES, 80)], 1))
o.append(window(1064, 210, 760, 560, "price-checker의 컨텍스트 창", SUB_, [("price-checker의 지시", RULE, 80), ("메인이 맡긴 일", USER, 70), ("main.py 내용", TOOL, 92), ("products.md 내용", TOOL, 92), ("보고 쓰기", RES, 80)], 2))
o.append(arrow(864, 490, 1056, 405, TOOL, 2, 5, 18))
o.append(label(960, 380, "일 맡기기", TOOL, 2, size=24, mono=False))
o.append(arrow(1056, 694, 864, 580, RES, 3, 5, 18))
o.append(label(960, 570, "보고만", RES, 3, size=24, mono=False))
o.append(caption(820, "파일 내용은 서브에이전트의 창에만 들어가고, 메인에는 보고가 남아요.", 4))
d.save("picture", o, "메인 에이전트는 Agent라는 도구로 서브에이전트를 실행해요. 서브에이전트는 메인과 별도의 컨텍스트 창에서 파일을 읽고, 마지막에 쓴 보고만 메인에 전달해요. 그래서 메인의 창에는 일을 맡긴 기록과 보고만 남아요. 대신 서브에이전트는 메인이 앞에서 나눈 대화를 모르니, 맡길 때 필요한 내용을 모두 적어 줘야 해요. 1강의 워크플로에서는 일을 나누는 순서를 코드로 정했지만, 여기에서는 메인 에이전트의 모델이 정해요.")

MAIN = rd("project", "main.py")
PRODUCT = rd("project", "products.md")
o = d.page("job", P1, "화면은 5,000원, 계산은 4,500원")
c1 = Code(96, 210, 840, MAIN.split("\n")[0].replace(", ", ",\n          ").replace("{", "{\n          ", 1), title="main.py (주문 금액 계산)", lang="py", fs=38, sid="job")
o.append(c1.html())
o.append(c1.mark(1, c1.find('"스프링노트"'), '"스프링노트": 4500', ERR))
c2 = Code(984, 210, 840, PRODUCT, title="products.md (쇼핑몰 화면의 가격)", lang="md", fs=38, sid="job")
o.append(c2.html())
o.append(c2.mark(1, c2.find("스프링노트"), "5,000원", ERR))
o.append(caption(210 + max(c1.h, c2.h) + 50, "스프링노트만 가격이 달라요. 에이전트도 스프링노트를 찾아내는지 확인해요.", 2))
d.save("job", o, "실습에서는 파일 두 개로 줄였어요. 왼쪽은 주문 금액을 계산하는 main.py이고, 오른쪽은 쇼핑몰 화면에 쓰는 products.md예요. 스프링노트만 4,500원과 5,000원으로 다르고, 형광펜과 볼펜은 같아요. 정답은 스프링노트 하나예요. 뒤에서 서브에이전트의 보고가 맞는지 확인할 때 쓸 테니 기억해 두세요. 왼쪽 코드는 원래 한 줄인데 화면에서 줄을 나눴어요.")

# =====================================================================================================================
# part 2: 서브에이전트 만들기
# =====================================================================================================================
AGENT_MD = rd("project", ".claude", "agents", "price-checker.md")
o = d.page("agent_md", "2. 서브에이전트 만들기", "마크다운 파일 하나가 서브에이전트 하나예요")
c = Code(96, 200, 1728, AGENT_MD, title=".claude/agents/price-checker.md", lang="md", fs=25, sid="agent_md")
o.append(c.html())
o.append(c.mark(1, c.find("description:"), "description:", RULE))
o.append(c.mark(2, c.find("tools:"), "tools: Read", LIM))
o.append(c.tag(2, c.find("tools:"), "읽기만 해요. 비워 두면 메인의 도구를 이어받아요", LIM))
o.append(c.mark(3, c.find("model:"), "model: inherit", AG))
o.append(c.tag(3, c.find("model:"), "메인과 같은 모델", AG))
o.append(c.band(4, c.find("당신은"), c.find("3."), SUB_, 0.30))
o.append(c.tag(4, c.find("당신은"), "서브에이전트가 따를 지시", SUB_))
o.append(caption(200 + c.h + 40, "메인은 description을 읽고 언제 맡길지 정해요.", 5))
d.save("agent_md", o, "프로젝트의 .claude/agents 폴더에 마크다운 파일을 하나 만들면 서브에이전트 하나가 생겨요. 맨 위에는 설정을 적고, 아래에는 서브에이전트가 따를 지시를 적어요. 메인은 description을 읽고 이 일을 맡길지 판단해요. tools에는 Read만 적었어요. 이 줄을 빼면 메인의 도구를 모두 이어받아서 파일도 고칠 수 있으니, 읽기만 하는 서브에이전트라면 꼭 적으세요. model의 inherit는 메인과 같은 모델을 쓴다는 뜻이에요. 그런데 메인이 맡기면서 sonnet처럼 모델을 따로 고르면 그 모델을 먼저 쓰기 때문에, 다음 쪽의 설정도 필요해요. 셋째 지시에 적은 보고 형식은 5파트에서 다시 볼게요.", part=("p2", "서브에이전트 만들기"))

o = d.page("env", "2. 서브에이전트 만들기", "보고를 기다리고, 로컬 모델만 쓰게 해요")
c = Code(96, 200, 1728, "export CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1\nexport ANTHROPIC_DEFAULT_SONNET_MODEL=qwen3-4b-32k\nexport ANTHROPIC_DEFAULT_OPUS_MODEL=qwen3-4b-32k\nexport ANTHROPIC_DEFAULT_HAIKU_MODEL=qwen3-4b-32k",
         title="2강의 환경 변수 세 개에 추가", lang="sh", fs=30, sid="env", lh=1.7)
o.append(c.html())
o.append(c.band(1, 0, 0, LIM))
o.append(c.tag(1, 0, "보고를 받은 다음에 답해요", LIM))
o.append(c.band(2, 1, 3, AG))
o.append(c.tag(2, 2, "어떤 이름을 골라도 로컬 모델로 실행", AG))
c0 = Code(96, 200 + c.h + 24, 1728, "mkdir -p ~/subagents && cp -r src ~/subagents/src && cp -r project ~/subagents/shop-app\ncd ~/subagents/src && uv init --bare && uv add claude-agent-sdk", title="이 강의 폴더에서 실행", lang="sh", fs=26, sid="env", lh=1.7)
o.append(c0.html())
sy = c0.top + c0.h + 24
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{sy}px;width:1728px;height:190px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:3px solid {ERR};display:flex;flex-direction:column;justify-content:center;gap:10px">'
         + p(f"font-size:26px;font-weight:700;color:{ERR}", "이 설정 없이 실행했을 때")
         + p(f"font-size:28px;line-height:1.45;font-weight:700;color:{INK};word-break:keep-all", "서브에이전트가 백그라운드에서 시작돼 메인이 보고 없이 먼저 답했어요.<br>메인이 sonnet을 골랐는데, 내 컴퓨터에는 그 모델이 없었어요.") + '</div>')
o.append(why("서브에이전트는 기본으로 백그라운드에서 실행돼서, 답이 두 번 나와요", 4))
d.save("env", o, "실행하기 전에 환경 변수 네 개를 더 설정해요. 서브에이전트는 기본으로 백그라운드에서 실행돼요. 메인이 먼저 답하고, claude -p는 서브에이전트를 최대 10분 기다린 다음 메인을 한 번 더 호출해요. 답이 두 번 나오면 기록을 읽기 어려우니 첫 줄을 1로 설정해서 보고를 받은 다음에만 답하게 해요. 나머지 세 줄을 설정하면 메인이 sonnet, opus, haiku 가운데 무엇을 골라도 로컬 모델로 실행돼요. 둘째 상자의 명령으로 실습 파일을 저장소 밖에 복사하세요. 빨간 상자는 수업을 준비하면서 이 설정 없이 실행했을 때 실제로 겪은 일이에요.")

SR = rd("src", "show_run.py")
o = d.page("mark", "2. 서브에이전트 만들기", "서브에이전트가 한 일에는 (서브)를 붙여 출력해요")
lines_ = SR.split("\n")
a_ = next(i for i, l in enumerate(lines_) if l.startswith("def mark"))
ex = "\n".join(lines_[a_:a_ + 3]) + "\n\n# …\n" + "\n".join(l.strip() for l in lines_ if "print(f\"{mark(event)}" in l)
c = Code(96, 200, 1728, ex, title="src/show_run.py (추가한 부분)", lang="py", fs=34, sid="mark", lh=1.7)
o.append(c.html())
o.append(c.mark(1, c.find("parent_tool_use_id"), 'event.get("parent_tool_use_id")', SUB_))
for k, needle in enumerate(("[도구]", "[결과]")):
    i = c.find(needle)
    o.append(c.mark(2, i, "{mark(event)}", SUB_))
o.append(caption(200 + c.h + 50, "parent_tool_use_id에는 서브에이전트를 실행한 Agent 호출의 번호가 들어 있어요.", 3))
d.save("mark", o, "실행 기록에는 메인이 한 일과 서브에이전트가 한 일이 섞여 나오는데, 둘은 parent_tool_use_id로 구분해요. 서브에이전트가 한 일에는 자기를 실행한 Agent 도구 호출의 번호가 들어 있고, 메인이 한 일에는 비어 있어요. 2강의 show_run.py에 mark 함수를 추가해서, 이 값이 있으면 줄 앞에 (서브)를 붙였어요. 파일을 메인이 읽었는지 서브에이전트가 읽었는지 이 표시를 보고 구분해요. 나머지 코드는 2강과 같아요.")

# =====================================================================================================================
# part 3: 직접 하기와 맡기기
# =====================================================================================================================
P3 = "3. 직접 하기와 맡기기"
total = lambda k: int(re.search(r"입력 합계 ([\d,]+)토큰", O(k))[1].replace(",", ""))  # noqa: E731
N1, N2 = total("169-01"), total("169-02")
assert (N1, N2) == (5404, 8419)   # the notes, the README, quiz.json and the experiment say these numbers
o = d.page("solo", P3, "메인이 직접 하면 두 파일의 내용이 메인에 들어와요")
t = Term(96, 200, 1728, cmd(ASK_SOLO, "--tools Read") + soft(run_rows(O("169-01")), 23.4), fs=23.4, lh=1.6, title="터미널 · ~/subagents/shop-app", sid="solo")
o.append(t.html())
o.append(t.rows_band(1, t.find("[도구] Read"), t.find("[도구] Read", 1), TOOL, 0.22))
o.append(t.rows_band(2, t.find("[결과]"), t.find("[답]") - 1, TOOL, 0.12))
o.append(t.mark(3, t.find('"스프링노트"가 5,000원'), '"스프링노트"가 5,000원', RES))
o.append(t.mark(4, t.find("[기록]"), "5,404토큰", LIM))
o.append(caption(200 + t.h + 36, "답은 맞았어요. 읽은 내용은 다음 요청부터 계속 다시 보내요.", 4))
d.save("solo", o, "먼저 메인에 Read만 주고 직접 비교하게 했어요. 메인이 두 파일을 읽었고, [결과] 두 줄의 내용이 메인의 컨텍스트 창에 들어왔어요. 스프링노트가 4,500원과 5,000원으로 다르다고 맞게 답했어요. 모델은 두 번 호출했고, 두 번 보낸 입력을 더하면 5,404토큰이에요. 기록의 주고받기 3번은 도구를 두 번 쓴 횟수에 1을 더한 값이라 모델을 호출한 횟수와 달라요. CLAUDE.md에 해요체로 답하라고 적었는데 답은 합니다체로 왔어요. 2강에서 본 것처럼 모델이 규칙을 놓칠 때가 있어요." + RUNN, part=("p3", "직접 하기와 맡기기"))

o = d.page("delegate", P3, "맡기면 파일은 서브에이전트가 읽고, 메인은 보고를 받아요")
t = Term(96, 200, 1728, cmd(ASK_DEL, "--tools Agent,Read") + soft(run_rows(O("169-02")), 20), fs=20, lh=1.5, title="터미널 · ~/subagents/shop-app", sid="delegate")
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Agent"), "[도구] Agent", TOOL))
o.append(t.mark(1, t.find('"price-checker"}'), '"price-checker"}', SUB_))
s0 = t.find("(서브)")
s1 = max(i for i, r in enumerate(t.rows) if "(서브)" in r[1] or (r[0] == "hdr"))
o.append(t.rows_band(2, s0, s1, SUB_, 0.30))
o.append(t.mark(3, t.find("Subagent hand-back"), "[Subagent hand-back]", RES))
o.append(t.mark(4, t.find("스프링노트의 가격이 불일치합니다"), "스프링노트의 가격이 불일치합니다.", RES))
o.append(t.mark(4, t.find("[기록]"), "8,419토큰", LIM))
d.save("delegate", o, "이번에는 메인에 Agent와 Read를 주고 price-checker에게 맡겨 달라고 했어요. 서브에이전트는 메인이 가진 도구 가운데 자기 tools에 적힌 것만 쓰기 때문에 메인에도 Read가 있어야 해요. 메인은 Agent를 한 번 호출했고, 파일을 읽은 줄에는 모두 (서브)가 붙었어요. Subagent hand-back이라고 적힌 줄이 메인이 받은 보고예요. 답은 이번에도 맞았어요. 모델은 똑같이 두 번 호출했는데 입력 합계는 8,419토큰으로 늘었어요. 여러분 화면에 [도구] Agent 줄이 없으면 메인이 직접 읽은 거예요. M1 Max에서는 세 번 모두 그랬는데, 'Agent 도구로 price-checker를 불러'라고 도구 이름까지 적으니 세 번 모두 맡겼어요.")

o = d.page("windows", P3, "두 실행에서 컨텍스트 창마다 들어간 내용")
o.append(window(96, 210, 540, 560, "직접 하기 · 메인", AG, [("시스템 + Read 설명", GRAY, 80), ("부탁한 일", USER, 70), ("main.py 내용", TOOL, 92), ("products.md 내용", TOOL, 92), ("답", RES, 70)], 1))
o.append(window(690, 210, 540, 560, "맡기기 · 메인", AG, [("시스템 + Read, Agent 설명", GRAY, 110), ("부탁한 일", USER, 70), ("Agent 호출", TOOL, 70), ("보고 + 안내 글", RES, 92), ("답", RES, 70)], 2))
o.append(window(1284, 210, 540, 560, "맡기기 · price-checker", SUB_, [("서브에이전트의 지시", RULE, 80), ("맡은 일", USER, 70), ("main.py 내용", TOOL, 92), ("products.md 내용", TOOL, 92), ("보고", RES, 70)], 3))
o.append(caption(820, "맡긴 쪽 메인에는 파일 대신 Agent 도구의 설명과 보고에 붙는 안내 글이 들어갔어요.", 4))
d.save("windows", o, "앞의 두 실행에서 무엇이 어느 창에 들어갔는지 그렸어요. 직접 했을 때는 두 파일의 내용이 메인의 창에 들어왔어요. 맡겼을 때는 오른쪽 price-checker의 창에만 들어갔어요. 대신 가운데 창에는 Agent 도구의 설명과 보고가 새로 들어갔어요. Claude Code는 보고 앞에 안내 글도 붙여요. 앞 장의 출력에서 본 tools-used-before-summary와 Subagent hand-back이 그 글의 일부예요. 상자의 높이는 실제 토큰 비율이 아니에요.")

o = d.page("tokens", P3, "작은 일을 맡기니 메인의 입력이 더 늘었어요")
SC = 1200 / N2
for k, (lab, n, col) in enumerate((("직접 하기 · 메인의 입력 합계 (모델 호출 2번)", N1, AG), ("맡기기 · 메인의 입력 합계 (모델 호출 2번)", N2, SUB_))):
    y = 250 + k * 190
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:30px;font-weight:700;color:{INK}", e(lab), fade(1 + k)))
    o.append(f'<div{WIPE(1 + k)} style="position:absolute;left:96px;top:{y + 56}px;width:{n * SC:.0f}px;height:64px;border-radius:10px;background:{col}"></div>')
    o.append(p(f"position:absolute;left:{96 + n * SC + 24:.0f}px;top:{y + 64}px;font-family:{MONO};font-size:36px;font-weight:700;color:{col}", f"{n:,}", COUNT(1 + k)))
o.append(p(f"position:absolute;left:96px;top:700px;width:1728px;font-size:30px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all",
           "Agent 도구의 설명과 보고에 붙는 안내 글이 몇 줄짜리 파일 두 개보다 길었어요. 서브에이전트가 쓴 토큰은 이 숫자에 들어 있지 않아요.", rise(3)))
o.append(caption(860, "읽을 내용이 이 추가 비용보다 훨씬 많을 때 맡겨요.", 4, color=SUB_))
d.save("tokens", o, "메인의 입력 합계를 비교하면 직접 할 때 5,404토큰, 맡길 때 8,419토큰이에요. 파일을 읽지 않았는데 3,000토큰쯤 늘었어요. 오늘 읽은 파일은 몇 줄밖에 안 돼서 메인이 아낀 토큰이 적었는데, 새로 들어간 Agent 도구의 설명과 안내 글은 그보다 길었거든요. 서브에이전트가 자기 창에서 쓴 토큰은 이 숫자에 들어 있지 않아요. 클라우드 모델이라면 그 요금도 내야 해요. 파일 수십 개를 찾아보거나 긴 로그를 읽을 때처럼, 메인에 쌓일 내용이 훨씬 많아야 맡기는 효과가 있어요.")

o = d.page("when", P3, "맡길 일과 메인이 직접 할 일")
rows_ = [["파일 수십 개나 긴 로그에서 몇 줄만 필요할 때", "파일 두세 개로 끝날 때"],
         ["결과를 기다릴 필요 없는 조사가 여러 개일 때", "앞 결과를 보고 바로 다음 수정을 정해야 할 때"],
         ["일마다 쓸 수 있는 도구를 다르게 정해야 할 때", "메인이 자세한 내용까지 봐야 판단할 수 있을 때"]]
o.append(table(96, 220, 1728, [("맡기기", 864), ("메인이 직접 하기", 864)], rows_, fs=30, rowh=130,
               colors={(i, 0): RES for i in range(3)} | {(0, 1): ERR}, attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 130) + 50, "오늘의 가격 비교는 오른쪽에 들어가요. 맡기는 과정을 보려고 나눴어요.", 2))
d.save("when", o, "왼쪽은 맡기기 좋은 일이에요. 파일 수십 개를 읽어도 메인에는 몇 줄만 필요하거나, 따로 진행할 수 있는 조사가 여러 개일 때예요. 오른쪽은 메인이 직접 하는 편이 나은 일이에요. 오류를 고치고 테스트를 다시 실행하는 일은 앞 결과를 바로 봐야 하니까 나누면 오히려 불편해요. 오늘의 가격 비교도 파일 두 개라서 사실 오른쪽 첫 줄에 들어가는데, 맡기는 과정을 보려고 일부러 나눴어요. 왼쪽 셋째 줄처럼 도구를 다르게 정했을 때 무엇이 막히고 무엇이 막히지 않는지는 다음 파트에서 확인해요.")

# =====================================================================================================================
# part 4: 권한 줄이기
# =====================================================================================================================
o = d.page("fix", "4. 권한 줄이기", "맡겨 달라고 했는데 메인이 직접 파일을 고쳤어요")
FIX = "\n".join(l.split(" (file state")[0] + " …" if "(file state" in l else l for l in O("169-03").split("\n"))
t = Term(96, 200, 1728, [("cmd", "cp products.md ../products.before.md")] + cmd(ASK_FIX, "--tools Agent,Read,Edit --allowedTools Edit") + soft(run_rows(FIX), 20), fs=20, title="터미널 · ~/subagents/shop-app", sid="fix")
o.append(t.html())
o.append(t.mark(1, t.find("--tools Agent,Read,Edit"), "--tools Agent,Read,Edit", LIM))
o.append(t.mark(2, t.find("[도구] Edit"), "[도구] Edit", ERR))
o.append(t.tag(2, t.find("[도구] Read"), "(서브) 줄이 없어요", ERR))
o.append(t.mark(3, t.find("| 스프링노트 | 4,500원 |"), "4,500원", ERR))
o.append(t.tag(3, t.find("| 스프링노트 | 4,500원 |"), "메인이 고친 결과", ERR))
d.save("fix", o, "읽기만 할 수 있는 price-checker에게 가격을 고치게 해 달라고 부탁했어요. 메인에는 Edit도 줬어요. 기록을 보면 Agent를 호출한 줄도, (서브)가 붙은 줄도 없어요. 메인이 일을 맡기지 않고 products.md를 직접 읽어서 Edit로 고쳤어요. 마지막에 cat으로 열어 보니 스프링노트가 4,500원으로 바뀌어 있어요. 맨 위에서 cp로 복사해 둔 원래 파일은 5파트에서 되돌릴 때 써요. Edit 결과 줄의 끝은 화면에서 줄였어요.", part=("p4", "권한 줄이기"))

o = d.page("fix_why", "4. 권한 줄이기", "서브에이전트의 tools는 메인을 막지 못해요")
o.append(nbox(96, 300, 560, 170, "메인", AG, "Agent, Read, Edit", order=1, fs=40, mono=False))
o.append(nbox(1264, 300, 560, 170, "price-checker", SUB_, "tools: Read", order=1, fs=36))
o.append(arrow(664, 385, 1256, 385, GRAY, 2, 5, 18, dash=True))
o.append(label(960, 350, "맡기지 않음", GRAY, 2, size=24, mono=False))
o.append(f'<svg{fade(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{ERR}" stroke-width="5" stroke-linecap="round"><path d="M376,478 L376,600"/><path d="M362,582 L376,600 L390,582"/></g></svg>')
o.append(nbox(96, 610, 560, 170, "products.md 수정", ERR, "메인이 Edit로 직접", order=2, fs=40, mono=False))
rows_ = [["메인의 도구에서 빼기", "--tools Agent,Read"], ["deny로 막기 (3강)", '"deny": ["Edit(products.md)"]'], ["훅으로 막기 (3·4강)", "PreToolUse에서 Edit 거절"]]
o.append(table(760, 560, 1064, [("막는 방법", 440), ("예", 624)], rows_, fs=26, rowh=80, colors={(i, 0): LIM for i in range(3)}, mono_cols=(1,), attrs=STAGGER(3, 100)))
o.append(caption(900, "고치면 안 되는 파일은 메인에서도 막아요.", 4))
d.save("fix_why", o, "price-checker의 tools: Read는 price-checker에만 적용돼요. 메인에 Edit가 있으면 읽기 전용 서브에이전트를 만들어 둬도 메인이 파일을 고칠 수 있어요. 그래서 메인의 도구에서 Edit를 빼거나, 3강의 deny로 파일을 지정해서 막거나, 훅에서 거절해요. 특정 파일만 막고 싶으면 deny를 쓰고, 조사만 하는 작업이면 Edit를 아예 빼는 편이 간단해요. 오른쪽의 deny와 훅은 쓰는 모양을 보여 주는 예시이고 오늘 실행하지는 않았어요.")

# =====================================================================================================================
# part 5: 코드로 정의하기
# =====================================================================================================================
P5 = "5. 코드로 정의하기"
SDK = rd("src", "sdk_agents.py")
o = d.page("agent_def", P5, "AgentDefinition으로 같은 서브에이전트를 만들어요")
c = Code(96, 200, 1728, SDK[SDK.index("price_checker = "):SDK.index("async def main")].rstrip(), title="src/sdk_agents.py", lang="py", fs=21, sid="agent_def", lh=1.8)
o.append(c.html())
o.append(c.band(1, c.find("price_checker = "), c.find('model="inherit"') + 1, SUB_, 0.20))
o.append(c.mark(2, c.find("prompt="), "가격이 다른 상품만 한 줄씩 적어요.", RULE))
o.append(c.mark(3, c.find("setting_sources=[]"), "setting_sources=[]", RULE))
o.append(c.mark(4, c.find("agents="), 'agents={"price-checker": price_checker}', SUB_))
o.append(caption(200 + c.h + 40, "이 prompt에는 두 파일의 가격을 함께 적으라는 말이 없어요.", 5))
d.save("agent_def", o, "프로그램 안에서 에이전트를 실행할 때는 4강의 SDK로 서브에이전트를 만들어요. 파일에 적었던 description, tools, model이 AgentDefinition의 인자가 되고, 지시는 prompt에 들어가요. 만든 서브에이전트는 옵션의 agents에 이름과 함께 넣어요. setting_sources를 빈 리스트로 두면 폴더의 .claude/agents는 읽지 않아요. 지시는 파일에 적은 것과 조금 달라요. 파일에는 다른 상품마다 두 가격을 함께 적으라고 했는데, 이 prompt에는 가격이 다른 상품만 한 줄씩 적으라고 했어요. 답이 어떻게 나오는지 다음 장에서 볼게요.", part=("p5", "코드로 정의하기"))

OUT4 = O("169-04")
assert "형광펜" not in OUT4.split("[답]")[1] and "두 파일 모두 5000 (동일)" in OUT4
o = d.page("sdk_run", P5, "결론이 맞은 답에도 이상한 곳이 있어요")
t = Term(96, 200, 1728, [("cmd", "cp ../products.before.md ../shop-app/products.md"), ("cmd", "uv run sdk_agents.py")] + soft(run_rows(OUT4), 21), fs=21, lh=1.5, title="터미널 · ~/subagents/src", sid="sdk_run")
o.append(t.html())
o.append(t.rows_band(1, t.find("(서브)"), max(i for i, r in enumerate(t.rows) if r[0] == "hdr"), SUB_, 0.30))
o.append(t.mark(2, t.find("**스프링노트**: main.py"), "4500, products.md에선 5000", RES))
o.append(t.mark(3, t.find("**볼펜**"), "두 파일 모두 5000 (동일)", LIM))
o.append(t.tag(3, t.find("**볼펜**"), "차이가 있다는 목록에 들어 있어요", LIM))
o.append(caption(200 + t.h + 36, "형광펜은 빠졌어요. 여섯 번 실행했을 때 두 번은 가격이 모두 같다고 답했어요.", 4))
d.save("sdk_run", o, "먼저 14쪽에서 바뀐 파일을 되돌리고 실행해요. 서브에이전트가 두 파일을 읽었고, 스프링노트가 다르다는 결론도 맞아요. 그런데 차이가 있다는 목록에 볼펜도 들어 있어요. 다행히 두 파일 모두 5000이라고 값이 적혀 있어서 같은 가격이라는 것을 바로 알 수 있어요. 형광펜은 아예 없어요. 가격이 같아서 뺐는지, 비교를 빠뜨렸는지는 이 답만으로 알 수 없어요. 같은 코드를 모두 여섯 번 실행했더니 스프링노트를 맞힌 것은 세 번이었어요. 두 번은 두 파일의 가격이 일치한다고 틀리게 답했고, 한 번은 일치하지 않는다고만 하고 상품 이름을 적지 않았어요. 틀린 답이 나와도 프로그램은 오류 없이 끝나요.")

o = d.page("evidence", P5, "보고에는 비교한 값과 상품 수를 적게 해요")
L3 = AGENT_MD.split("\n")[-1]
c1 = Code(96, 210, 840, L3[:L3.index(" 모양으로")] + "\n   모양으로 한 줄씩 적어요.\n   " + L3[L3.index("모두 같으면"):], title="price-checker.md의 셋째 지시", lang="md", fs=26, sid="evidence", lh=1.8)
PR = SDK[SDK.index('prompt="') + 8:SDK.index('",', SDK.index('prompt="'))]
c2 = Code(984, 210, 840, PR[:PR.index(" main.py")] + "\n" + PR[PR.index("main.py"):PR.index(", ") + 1] + "\n" + PR[PR.index(", ") + 2:], title="sdk_agents.py의 prompt", lang="md", fs=26, sid="evidence", lh=1.8)
o += [c1.html(), f'<div{rise(1)}>' + c2.html() + '</div>']
o.append(c1.mark(1, 0, '"상품: main.py 가격 / products.md 가격"', RES))
o.append(tag(984, 210 + c2.h + 34, "비교한 값을 적으라는 말이 없어요", ERR, 1, 26, lead=False))
by = 210 + max(c1.h, c2.h) + 90
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{by}px;width:1728px;height:180px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:3px dashed {RES};display:flex;flex-direction:column;justify-content:center;gap:8px">'
         + p(f"font-size:26px;font-weight:700;color:{RES}", "확인하기 쉬운 보고 (설명용 예시)")
         + p(f"font-family:{MONO};font-size:38px;font-weight:700;color:{INK};white-space:nowrap", "스프링노트: 4500 / 5,000원 · 비교한 상품 3개") + '</div>')
o.append(caption(by + 220, "금액처럼 틀리면 안 되는 값은 코드나 사람이 원본과 다시 비교해요.", 3))
d.save("evidence", o, "메인은 파일을 보지 않고 보고만 받으니, 보고만 읽고도 이상한 곳을 찾을 수 있게 형식을 정해요. 상품마다 두 가격을 적게 하면 값이 같은데 다르다고 한 상품이 바로 보여요. 비교한 상품 수도 적게 하면 빠진 상품이 있는지 알 수 있어요. 맡길 때는 목표, 보고 형식, 쓸 도구와 자료, 하지 말아야 할 일을 적어 줘요. Anthropic도 조사 기능을 만든 경험을 정리한 글에서 이 네 가지를 알려 주라고 해요. 형식을 정해도 틀린 보고는 나올 수 있으니, 금액처럼 중요한 값은 코드로 비교하거나 사람이 원본을 열어 보세요. 오늘처럼 숫자 두 개가 같은지만 보면 되는 일은 처음부터 코드로 비교하는 편이 나아요. 아래 점선 상자는 설명하려고 만든 예시예요.")

# =====================================================================================================================
# part 6: 에이전트 나누기
# =====================================================================================================================
P6 = "6. 에이전트 나누기"
o = d.page("shapes", P6, "여러 에이전트에게 일을 나누는 세 가지 방식")
rows_ = [["나눠 맡기기", "메인이 일을 나눠 맡기고 결과를 모아요", "이 강의"],
         ["검토 맡기기", "한 에이전트가 만든 것을 다른 에이전트가 검사해요", "1강 평가하고 고치기"],
         ["차례로 넘기기", "에이전트마다 단계 하나를 맡고 다음에 넘겨요", "1강 이어 붙이기"]]
o.append(table(96, 220, 1728, [("방식", 340), ("하는 일", 820), ("관련 강의", 568)], rows_, fs=30, rowh=140,
               colors={(0, 0): SUB_, (1, 0): RES, (2, 0): AG}, attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 140) + 50, "파일을 고치는 일을 나눌 때는 두 에이전트에게 같은 파일을 맡기지 않아요.", 2))
d.save("shapes", o, "여러 에이전트에게 일을 나누는 방식은 크게 세 가지예요. 오늘 한 것은 나눠 맡기기이고 orchestrator-workers라고도 해요. 검토 맡기기에서는 만드는 에이전트와 검사하는 에이전트를 따로 두고, 차례로 넘기기에서는 단계마다 다른 에이전트를 써요. 에이전트가 늘어나면 토큰과 시간이 더 들고, 확인할 보고도 많아져요. 파일을 고치는 일을 나눌 때는 맡을 파일이 겹치지 않게 하세요. 둘이 같은 파일을 고치면 한쪽의 수정이 사라질 수 있어요. Claude Code에는 에이전트마다 저장소의 복사본에서 일하게 하는 isolation: worktree 설정도 있는데, 오늘은 실행하지 않아요.", part=("p6", "에이전트 나누기"))

o = d.page("path", P6, "에이전트 하나로 먼저 해 보고, 부족하면 나눠요")
PATH_ = [("1강", "워크플로로 되는지", RULE), ("2강", "규칙 파일", RULE), ("3강", "권한, 훅, 스킬, MCP", LIM), ("4강", "코드로 실행", AG), ("5강", "창이 모자라면 나누기", SUB_)]
for k, (n_, t_, cc) in enumerate(PATH_):
    x = 96 + k * 357
    o.append(nbox(x, 340, 300, 170, n_, cc, t_, order=1 + (k == 4), fs=40, mono=False, attrs=DELAY(k * 90)))
    if k < 4:
        o.append(arrow(x + 306, 425, x + (340 if k == 3 else 351), 425, GRAY, 1, 4, 10))
o.append(outline(2, 1514, 330, 320, 190, SUB_, 5, 22))
o.append(caption(620, "나눈 다음에는 maxTurns로 반복 횟수를 제한하고, 서브에이전트가 쓴 토큰까지 기록해요.", 3))
o.append(note(96, 740, 1728, "다음 과목 LLM 운영에서는 이렇게 만든 기능의 비용, 기록, 평가, 보안, 배포를 배워요.", SUB, 28, rise(4)))
d.save("path", o, "이 과목에서 배운 것을 일에 적용하는 순서대로 놓았어요. 먼저 워크플로로 되는지 확인해요. 에이전트가 필요하면 규칙 파일과 권한, 훅을 추가하고, 프로그램에 넣을 때는 코드로 실행해요. 그래도 컨텍스트 창이 모자라거나 일마다 도구를 다르게 제한해야 하면 에이전트를 나눠요. 나눈 다음에는 서브에이전트가 끝없이 찾지 않게 maxTurns로 횟수를 제한하고, 메인뿐 아니라 서브에이전트가 쓴 토큰도 기록해요. Anthropic이 공개한 값으로는 여러 에이전트를 쓰는 시스템이 채팅보다 토큰을 약 15배 써요. 다음 과목에서는 이런 비용을 계산하고 관리하는 방법을 배워요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Async agent launched successfully.가 나오고 보고 없이 먼저 답해요", "서브에이전트가 백그라운드에서 실행됐어요", "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1"],
           ["Read 도구가 없다는 이유로 서브에이전트가 실패해요", "메인의 --tools에 Read가 없어요", "서브에이전트가 쓸 도구도 메인의 --tools에 넣어요"],
           ["서브에이전트가 모델 오류로 멈춰요", "메인이 고른 sonnet이 내 컴퓨터에 없어요", "ANTHROPIC_DEFAULT_*_MODEL 세 줄을 실행해요"],
           ["맡겨 달라고 했는데 메인이 직접 해요", "메인에도 그 일을 할 도구가 있어요", "메인의 도구를 빼거나 deny, 훅으로 막아요"],
           ["보고가 맞는지 모르겠어요", "보고에 결론만 적혀 있어요", "비교한 값과 개수를 함께 적게 해요"]],
          "첫 세 줄은 수업을 준비하며 실제로 겪은 일이에요. Async agent launched successfully는 서브에이전트가 백그라운드에서 시작됐다는 안내예요. 아래 두 줄은 오류 메시지 없이 생기는 문제예요. 메인이 맡기지 않고 직접 고쳐도, 보고가 틀려도 프로그램은 정상으로 끝나요. 그래서 실행 기록에서 [도구] Agent 줄과 (서브) 표시를 확인하고, 보고에 적힌 값을 원본과 비교해야 해요.",
          cols=(("메시지·증상", 690), ("원인", 512), ("해결", 526)), fs=22, rowh=112)
d.recap([("서브에이전트를 만들 때", ".claude/agents/", "name, description, tools: Read, model: inherit", RULE),
         ("메인이 맡기게 할 때", "--tools Agent,Read", "서브에이전트가 쓸 도구도 메인에", TOOL),
         ("보고를 받고 답하게 할 때", "환경 변수", "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1", LIM),
         ("프로그램에서 쓸 때", "AgentDefinition", 'agents={"price-checker": price_checker}', SUB_),
         ("고치면 안 될 때", "메인의 권한", "--tools Agent,Read 또는 deny, 훅", LIM),
         ("보고를 확인할 때", "보고 형식", "상품: 두 파일의 가격, 비교한 상품 수", RES)],
        "다음 과목 LLM 운영 1강에서는 호출마다 토큰과 시간을 기록하고 하루 비용을 계산해요.",
        "상황별로 무엇을 쓰는지 모았어요. 서브에이전트는 .claude/agents 폴더에 파일로 만들고, 쓸 수 있는 도구는 tools에 적어서 제한해요. 메인에는 Agent와 함께 서브에이전트가 쓸 도구도 줘야 해요. 프로그램 안에서는 AgentDefinition을 써요. 고치면 안 되는 파일은 메인에서도 막고, 보고에는 비교한 값과 개수를 적게 해요. 다음 과목인 LLM 운영에서는 오늘 본 토큰 수를 비용으로 계산하는 것부터 시작할게요.")
d.cheatsheet("서브에이전트",
             ("만들고 실행하기", SUB_, [(".claude/agents/이름.md", "서브에이전트 파일"), ("tools: Read", "이 서브에이전트가 쓸 도구"), ("model: inherit", "메인과 같은 모델"),
                                  ("--tools Agent,Read", "메인이 맡길 수 있게 하기"), ("AgentDefinition", "코드에서 만들기"), ("parent_tool_use_id", "서브에이전트가 한 일인지 확인")]),
             ("확인한 결과", LIM, [("5,404 / 8,419", "직접 하기 / 맡기기, 메인의 입력 합계"), ("(서브) 표시", "파일은 서브에이전트가 읽었어요"), ("Edit", "메인에 있으면 메인이 고칠 수 있어요"),
                                ("형광펜", "답에 없어서 비교했는지 몰라요"), ("보고 6번", "3번 맞고, 2번은 모두 같다고 답했어요"), ("나누는 기준", "읽을 양이 많거나 권한이 다를 때")]),
             "왼쪽은 서브에이전트를 만들고 실행하는 방법이고, 오른쪽은 오늘 실행해서 확인한 결과예요. 오른쪽 맨 위의 두 숫자처럼, 파일 두 개를 비교하는 작은 일은 맡기면 토큰이 더 들어요. 그러니 에이전트 하나로 먼저 해 보고, 읽을 양이 많거나 권한을 다르게 줘야 할 때 나누세요.", kw=(370, 330))

PARTS = [("Lightbulb", USER, "서브에이전트가 필요한 상황", "fill", "job"), ("Code", RULE, "서브에이전트 만들기", "agent_md", "mark"), ("Activity", SUB_, "직접 하기와 맡기기", "solo", "when"),
         ("Lock", LIM, "권한 줄이기", "fix", "fix_why"), ("Settings", AG, "코드로 정의하기", "agent_def", "evidence"), ("Star", RES, "에이전트 나누기", "shapes", "path")]
WANT = ["cover", "toc", "fill", "picture", "job", "agent_md", "env", "mark", "solo", "delegate", "windows", "tokens", "when", "fix", "fix_why", "agent_def", "sdk_run", "evidence",
        "shapes", "path", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 서브에이전트가 필요한 상황을 보고, 가격을 비교하는 price-checker를 만들어요. 3파트에서는 같은 일을 메인이 직접 할 때와 맡길 때를 비교해요. 4파트에서는 읽기만 하는 서브에이전트에게 부탁했는데도 파일이 바뀐 이유를 확인하고, 5파트에서는 서브에이전트를 코드로 만들어 보고가 맞는지 살펴봐요. 마지막에는 에이전트를 언제 나눌지 정리해요.")
