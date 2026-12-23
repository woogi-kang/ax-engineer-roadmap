"""Generates every slide of "서브에이전트와 멀티 에이전트" (AI 에이전트와 하네스 5강) and slides/deck.json.

Story: one agent doing a big job piles every file it reads into its own window. A subagent does one job in a window
of its own and hands back only its report. Part 1 draws that and sets today's job: main.py says a latte is 4500,
menu.md says 5,000원. Part 2 writes .claude/agents/price-checker.md (tools: Read, model: inherit), the environment that
makes the main agent wait and keeps every model name local, and the "(서브)" mark in show_run.py. Part 3 runs the job
alone and delegated: both find the latte, the delegated main never saw the files, but its last input was larger (8,442
against 5,418 tokens) because the files were small. Part 4 asks the read-only checker to edit and the main agent does
it itself. Part 5 defines the same agent in code (AgentDefinition) and gets a wrong report (lemonade too) that the main
agent cannot catch. Part 6 is when to split and the shapes of many agents, ending the subject.

Every terminal line is real: tools/gen_responses.py (169-01..04) ran Claude Code 2.1.353 and claude-agent-sdk 0.2.200
against Ollama 0.40.25 with qwen3-4b-32k, an empty HOME, no account and no API key, with
CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1. The first failed trial (background start, no Read, sonnet) comes from the
README's notes. No new agent runs were made for the deck.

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
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "서브에이전트와 멀티 에이전트", subject="AI 에이전트와 하네스", n=5)
O = lambda k: read_out(HERE, k).replace("\t", "    ")  # noqa: E731
USER, AG, TOOL, RULE, LIM, RES, ERR, SUB_ = OR, TEAL, PUR, BL, MAG, GR, RED, SLATE
RUNN = " 출력은 Claude Code 2.1.353과 Ollama 0.40.25의 qwen3-4b-32k로, 계정과 API 키 없이 실제로 받은 결과예요. 작은 모델은 실행마다 다르게 움직여서 여러분 화면은 다를 수 있어요."
PJ = os.path.join(HERE, "..", "project")
rd = lambda *a: open(os.path.join(HERE, "..", *a), encoding="utf-8").read().rstrip("\n")  # noqa: E731
ASK_SOLO = "main.py와 menu.md의 가격이 같은지 확인하고, 결과를 알려 주세요."
ASK_DEL = "price-checker 에이전트에게 main.py와 menu.md의 가격이 같은지 확인하게 하고, 결과를 알려 주세요."
ASK_FIX = "price-checker 에이전트에게 menu.md의 라떼 가격을 4,500원으로 고치게 해 주세요."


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
for k, f_ in enumerate(("main.py", "menu.md")):
    art.append(chip(1378 + k * 170, 400, f_, "#BFC6D4", rise(2) + DELAY(120 + k * 80), fs=22, bg=DK))
art.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{lt(RES)}" stroke-width="4" stroke-linecap="round"><path d="M1528,464 C1528,560 1166,560 1166,372"/><path d="M1153,390 L1166,372 L1179,390"/></g></svg>')
art.append(p(f"position:absolute;left:1220px;top:560px;font-size:26px;color:#BFC6D4;white-space:nowrap", "보고 한 줄만 돌아와요", fade(3)))
d.cover(["서브에이전트로", "나눠 맡겨요"], ["자기 대화 창에서 일하고", "보고만 돌려줘요"], art,
        "AI 에이전트와 하네스 과목의 마지막 강의예요. 큰 일을 에이전트 하나에 맡기면 읽은 파일과 도구 결과가 대화 창에 쌓여서 금방 차요. 서브에이전트는 일 하나를 자기만의 대화 창에서 끝내고 결과만 돌려주는 에이전트예요. 오른쪽처럼 메인이 price-checker에게 일을 넘기면, price-checker가 두 파일을 읽고 보고 한 줄만 돌려줘요. 오늘은 이 담당을 만들어 맡겨 보고, 혼자 할 때와 토큰을 비교하고, 권한을 줄일 때의 한계를 실제 실행으로 봐요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("fill", "1. 들어가기", "큰 일을 혼자 하면 읽은 파일이 대화 창에 쌓여요")
o.append(window(96, 210, 1728, 560, "메인 에이전트의 대화 창", AG,
                [("시스템 프롬프트 + 도구 설명 + CLAUDE.md", GRAY, 66), ("부탁", USER, 56), ("읽은 파일 1", TOOL, 66), ("읽은 파일 2", TOOL, 66),
                 ("읽은 파일 3 … 로그 300줄", TOOL, 110), ("이제 진짜 일을 생각할 자리", "#C9CED8", 56)], 1))
o.append(tag(1300, 722, "점점 좁아져요", ERR, 2, 28))
o.append(caption(820, "2강에서 본 것처럼 대화 창에 든 것은 모델을 부를 때마다 다시 보내요. 쌓인 파일만큼 느려지고 비싸져요.", 3))
d.save("fill", o, "에이전트에게 큰 일을 맡겼다고 생각해 봐요. 수십 개 파일을 훑거나 긴 로그를 읽어야 하는 일이요. 에이전트가 읽은 파일과 도구 결과는 모두 대화 창에 쌓여요. 2강에서 본 것처럼 대화 창에 든 것은 모델을 부를 때마다 다시 보내니, 쌓일수록 느리고 비싸져요. 창이 차면 앞 대화를 요약하면서 중요한 내용을 잃기도 해요. 정작 일을 생각할 자리가 줄어드는 거예요. 이 그림은 쌓이는 모양을 보여 주려고 그린 거예요.", part=("p1", "들어가기"))

o = d.page("picture", "1. 들어가기", "서브에이전트는 자기 대화 창에서 일하고 보고만 돌려줘요")
o.append(window(96, 210, 760, 560, "메인의 대화 창", AG, [("시스템 + 도구 설명", GRAY, 80), ("부탁", USER, 70), ("Agent 도구 부르기", TOOL, 80), ("보고 한 줄", RES, 80)], 1))
o.append(window(1064, 210, 760, 560, "price-checker의 대화 창", SUB_, [("price-checker 프롬프트", RULE, 80), ("메인이 넘긴 일", USER, 70), ("main.py 내용", TOOL, 92), ("menu.md 내용", TOOL, 92), ("보고 쓰기", RES, 80)], 2))
o.append(arrow(864, 490, 1056, 405, TOOL, 2, 5, 18))
o.append(label(960, 380, "일을 넘겨요", TOOL, 2, size=24, mono=False))
o.append(arrow(1056, 694, 864, 580, RES, 3, 5, 18))
o.append(label(960, 570, "보고만", RES, 3, size=24, mono=False))
o.append(caption(820, "메인의 대화 창에는 파일 내용이 들어가지 않아요. 서브에이전트가 읽은 것은 그 창에서 끝나요.", 4))
d.save("picture", o, "서브에이전트를 쓰면 이렇게 나뉘어요. 메인 에이전트가 Agent라는 도구로 서브에이전트를 불러 일을 넘겨요. 서브에이전트는 자기만의 대화 창을 따로 가져요. 거기서 파일을 읽고 도구를 쓰고, 마지막에 보고를 써서 돌려줘요. 메인의 대화 창에는 일을 넘긴 기록과 보고만 들어가요. 서브에이전트가 읽은 파일 내용은 그 창에서 끝나요. 1강에서 일을 쪼개 여러 담당에게 나눠 주는 모양은 5강에서 다룬다고 했는데, 바로 이거예요. 1강 워크플로는 코드가 나눴고, 오늘은 모델이 나눠요.")

MAIN = rd("project", "main.py")
MENU = rd("project", "menu.md")
o = d.page("job", "1. 들어가기", "main.py와 menu.md의 라떼 가격이 일부러 달라요")
c1 = Code(96, 210, 840, MAIN.split("\n")[0].replace(", ", ",\n          ").replace("{", "{\n          ", 1), title="main.py (가격표)", lang="py", fs=38, sid="job")
o.append(c1.html())
o.append(c1.mark(1, c1.find('"라떼"'), '"라떼": 4500', ERR))
c2 = Code(984, 210, 840, MENU, title="menu.md (가게에 붙은 메뉴판)", lang="md", fs=38, sid="job")
o.append(c2.html())
o.append(c2.mark(1, c2.find("라떼"), "5,000원", ERR))
o.append(caption(210 + max(c1.h, c2.h) + 50, "두 파일을 읽고 가격이 다른 메뉴를 찾는 것이 오늘의 일이에요. 정답은 라떼 하나예요.", 2))
d.save("job", o, "오늘의 일은 작아요. 왼쪽 main.py의 가격표에서 라떼는 4500원이에요. 오른쪽 menu.md는 가게에 붙은 메뉴판인데 라떼가 5,000원이에요. 일부러 다르게 해 뒀어요. 아메리카노와 레몬 에이드는 두 파일이 같아요. 두 파일을 읽고 가격이 다른 메뉴를 찾는 거예요. 정답은 라떼 하나예요. 5파트의 틀린 보고와 견주려면 이 정답을 기억해 두세요. 왼쪽 가격표는 한 줄짜리를 화면에서 줄을 나눠 보여 줬어요.")

# =====================================================================================================================
# part 2: 서브에이전트 만들기
# =====================================================================================================================
AGENT_MD = rd("project", ".claude", "agents", "price-checker.md")
o = d.page("agent_md", "2. 서브에이전트 만들기", ".claude/agents/에 파일 하나로 담당을 만들어요")
c = Code(96, 200, 1728, AGENT_MD, title=".claude/agents/price-checker.md", lang="md", fs=26, sid="agent_md")
o.append(c.html())
o.append(c.mark(1, c.find("description:"), "description:", RULE))
o.append(c.mark(2, c.find("tools:"), "tools: Read", LIM))
o.append(c.tag(2, c.find("tools:"), "읽기 도구만, 안 적으면 메인의 도구를 모두 물려받아요", LIM))
o.append(c.mark(3, c.find("model:"), "model: inherit", AG))
o.append(c.tag(3, c.find("model:"), "메인과 같은 모델", AG))
o.append(c.band(4, c.find("당신은"), c.find("3."), SUB_, 0.30))
o.append(c.tag(4, c.find("당신은"), "이 담당의 시스템 프롬프트", SUB_))
o.append(caption(200 + c.h + 40, "description은 메인이 이 담당을 언제 부를지 고를 때 읽어요. 3강 스킬의 설명과 같은 자리예요.", 5))
d.save("agent_md", o, "서브에이전트는 프로젝트의 .claude/agents 폴더에 마크다운 파일 하나로 만들어요. 위쪽 칸에 name과 description을 적어요. description은 메인이 이 담당을 언제 부를지 고를 때 읽어요. tools에는 Read만 줬어요. 적지 않으면 메인의 도구를 모두 물려받아요. model을 inherit로 두면 메인과 같은 모델을 써요. 메인이 모델을 따로 고르지 않았을 때 쓰는 값이에요. 메인이 sonnet을 골라도 로컬 모델로 가게 하려면 다음 쪽의 세 줄이 필요해요. 아래 줄들은 이 담당의 시스템 프롬프트가 돼요. 셋째 줄에 보고 모양을 정해 둔 것을 기억해 두세요.", part=("p2", "서브에이전트 만들기"))

o = d.page("env", "2. 서브에이전트 만들기", "보고를 받고 답하게 하는 설정과 모델 이름 셋을 더 켜요")
c = Code(96, 200, 1728, "export CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1\nexport ANTHROPIC_DEFAULT_SONNET_MODEL=qwen3-4b-32k\nexport ANTHROPIC_DEFAULT_OPUS_MODEL=qwen3-4b-32k\nexport ANTHROPIC_DEFAULT_HAIKU_MODEL=qwen3-4b-32k",
         title="2강 환경 변수 셋에 더해서", lang="sh", fs=30, sid="env", lh=1.7)
o.append(c.html())
o.append(c.band(1, 0, 0, LIM))
o.append(c.tag(1, 0, "보고를 받은 뒤에 한 번만 답해요", LIM))
o.append(c.band(2, 1, 3, AG))
o.append(c.tag(2, 2, "어떤 이름을 골라도 로컬 모델로", AG))
c0 = Code(96, 200 + c.h + 24, 1728, "mkdir -p ~/subagents && cp -r src ~/subagents/src && cp -r project ~/subagents/cafe-app\ncd ~/subagents/src && uv init --bare && uv add claude-agent-sdk", title="준비 · 이 강의 폴더에서", lang="sh", fs=26, sid="env", lh=1.7)
o.append(c0.html())
sy = c0.top + c0.h + 24
o.append(f'<div{rise(3)} style="position:absolute;left:96px;top:{sy}px;width:1728px;height:190px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:3px solid {ERR};display:flex;flex-direction:column;justify-content:center;gap:10px">'
         + p(f"font-size:26px;font-weight:700;color:{ERR}", "처음 시험에서 본 일 (이 설정이 없을 때)")
         + p(f"font-size:28px;line-height:1.45;font-weight:700;color:{INK};word-break:keep-all", "서브에이전트가 뒤에서 시작돼 메인이 먼저 답했고, 서브에이전트는 Read가 없다며 실패했어요.<br>메인은 서브에이전트 모델로 sonnet을 골랐어요.") + '</div>')
o.append(why("서브에이전트는 기본으로 뒤에서 돌아서, 답과 기록이 두 번으로 나뉘어 읽기 어려워요", 4))
d.save("env", o, "2강의 환경 변수 셋에 네 개를 더 켜요. 둘째 칸은 강의 파일을 레포 밖 ~/subagents로 복사하고 SDK를 넣는 준비 명령이에요. 서브에이전트는 기본으로 뒤에서 돌아서, 메인이 먼저 답해요. claude -p는 서브에이전트가 끝나기를 최대 10분 기다렸다가 메인을 한 번 더 불러요. 그러면 답과 기록이 두 번으로 나뉘어 읽기 어려워요. CLAUDE_CODE_DISABLE_BACKGROUND_TASKS를 1로 두면 메인이 보고를 받은 뒤에 한 번만 답해요. 아래 셋은 메인 모델이 sonnet, opus, haiku 중 어떤 이름을 골라도 내 로컬 모델로 가게 해요. 아래 상자는 수업 준비 첫 시험에서 본 일이에요. 문제 해결 표의 첫 세 줄이 그때 본 것이에요. 서브에이전트를 부르는 도구 이름은 예전에 Task였고 지금은 Agent예요.")

SR = rd("src", "show_run.py")
o = d.page("mark", "2. 서브에이전트 만들기", "parent_tool_use_id가 있으면 서브에이전트 안에서 일어난 일이에요")
lines_ = SR.split("\n")
a_ = next(i for i, l in enumerate(lines_) if l.startswith("def mark"))
ex = "\n".join(lines_[a_:a_ + 3]) + "\n\n# …\n" + "\n".join(l.strip() for l in lines_ if "print(f\"{mark(event)}" in l)
c = Code(96, 200, 1728, ex, title="src/show_run.py (2강 것에 더한 부분)", lang="py", fs=34, sid="mark", lh=1.7)
o.append(c.html())
o.append(c.mark(1, c.find("parent_tool_use_id"), 'event.get("parent_tool_use_id")', SUB_))
o.append(c.tag(2, c.find('"  (서브) "'), "줄 앞에 (서브)", SUB_) if c.end(c.find('"  (서브) "')) + 300 < 1800 else "")
for k, needle in enumerate(("[도구]", "[결과]")):
    i = c.find(needle)
    o.append(c.mark(2, i, "{mark(event)}", SUB_))
o.append(caption(200 + c.h + 50, "stream-json의 각 줄에는 어느 도구 호출 안에서 나온 것인지가 적혀 있어요. 서브에이전트 안의 일은 그 칸이 채워져요.", 3))
d.save("mark", o, "실행 기록을 읽을 때 메인이 한 일과 서브에이전트가 한 일을 나눠 봐야 해요. stream-json의 각 줄에는 parent_tool_use_id라는 칸이 있어요. 서브에이전트 안에서 일어난 일이면 이 칸에 자기를 부른 Agent 도구 호출의 번호가 들어 있어요. 메인이 한 일이면 비어 있어요. 그래서 show_run.py에 mark 함수를 더해서, 이 칸이 있으면 줄 앞에 (서브)를 붙여 찍게 했어요. 나머지는 2강의 show_run.py와 같아요.")

# =====================================================================================================================
# part 3: 혼자와 맡기기
# =====================================================================================================================
SOLO = O("169-01").split("\n")
solo_txt = "\n".join(SOLO[:6] + [f"… ([답] 가운데 {len(SOLO) - 8}줄 줄였어요)"] + SOLO[-2:])
o = d.page("solo", "3. 혼자와 맡기기", "혼자 하면 메인이 두 파일을 직접 읽고 라떼를 찾아요")
t = Term(96, 200, 1728, cmd(ASK_SOLO, "--tools Read") + soft(run_rows(solo_txt), 23.4), fs=23.4, lh=1.6, title="터미널 · ~/subagents/cafe-app", sid="solo")
o.append(t.html())
o.append(t.rows_band(1, t.find("[도구] Read"), t.find("[도구] Read", 1), TOOL, 0.22))
o.append(t.rows_band(2, t.find("[결과]"), t.find("[답]") - 1, TOOL, 0.12))
o.append(t.tag(2, t.find("[결과]", 1), "파일 내용이 메인 창에", TOOL) if t.end(t.find("[결과]", 1)) + 340 < 1800 else "")
o.append(t.mark(3, t.find("라떼의 가격이 다릅니다"), "라떼의 가격이 다릅니다.", RES))
o.append(t.mark(4, t.find("[기록]"), "5,418토큰", LIM))
o.append(caption(200 + t.h + 36, "메인이 Read를 두 번 불렀고, 두 파일의 내용이 메인의 대화 창에 들어갔어요.", 4))
d.save("solo", o, "먼저 메인 혼자 해요. 도구는 Read만 줬어요. 메인이 main.py와 menu.md를 Read로 읽었고, 두 결과가 메인의 대화 창에 들어왔어요. 메뉴마다 두 가격을 나란히 놓고, 라떼만 다르다고 맞게 답했어요. 모델은 두 번 불렀고, 보낸 입력을 더하면 5,418토큰이에요. 기록의 주고받기 3은 도구 결과 둘에 1을 더한 값이에요. 답은 메뉴마다 줄을 나눠 길게 써서 가운데를 줄였어요. 아메리카노와 레몬 에이드는 같다고 썼어요." + RUNN, part=("p3", "혼자와 맡기기"))

o = d.page("delegate", "3. 혼자와 맡기기", "맡기면 파일 읽기는 모두 (서브) 줄이고, 메인은 보고만 받아요")
t = Term(96, 200, 1728, cmd(ASK_DEL, "--tools Agent,Read") + soft(run_rows(O("169-02")), 24), fs=24, title="터미널 · ~/subagents/cafe-app", sid="delegate")
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Agent"), "[도구] Agent", TOOL))
o.append(t.mark(1, t.find('"subagent_type"'), '"subagent_type": "price-checker"', SUB_))
s0 = t.find("(서브)")
s1 = max(i for i, r in enumerate(t.rows) if "(서브)" in r[1] or (r[0] == "hdr"))
o.append(t.rows_band(2, s0, s1, SUB_, 0.30))
o.append(t.mark(3, t.find("Subagent hand-back"), "[Subagent hand-back]", RES))
o.append(t.mark(4, t.find("[답]"), "라떼의 가격이 다릅니다.", RES))
o.append(t.mark(4, t.find("[기록]"), "8,442토큰", LIM))
d.save("delegate", o, "이번에는 price-checker에게 맡기라고 했어요. 메인에게는 Agent 도구와 Read를 줬어요. 서브에이전트는 메인의 도구 가운데 자기 tools에 적힌 것만 써서, 메인에도 Read를 남겨 둬야 해요. 메인은 Agent를 한 번 불러 price-checker에게 일을 넘겼어요. 그다음 줄들은 모두 (서브)가 붙은, 서브에이전트 안의 일이에요. 두 파일을 서브에이전트가 읽었어요. 메인에게는 hand-back, 즉 보고가 돌아왔고, 메인은 라떼가 다르다고 답했어요. 화면에 (서브) 줄이 하나도 없으면 메인이 맡기지 않고 직접 읽은 거예요. M1 Max에서 2026년 12월 23일에 돌렸을 때는 세 번 모두 그랬고, 'Agent 도구로 price-checker를 불러'라고 도구 이름까지 적으니 세 번 모두 맡겼어요. 이번에도 메인은 모델을 두 번 불렀고, 입력 합계는 8,442토큰이에요." + RUNN)

o = d.page("windows", "3. 혼자와 맡기기", "맡긴 쪽은 파일 내용이 서브에이전트의 창에만 들어갔어요")
o.append(window(96, 210, 540, 560, "혼자 · 메인의 창", AG, [("시스템 + Read 설명", GRAY, 80), ("부탁", USER, 70), ("main.py 내용", TOOL, 92), ("menu.md 내용", TOOL, 92), ("답", RES, 70)], 1))
o.append(window(690, 210, 540, 560, "맡김 · 메인의 창", AG, [("시스템 + Read, Agent 설명", GRAY, 110), ("부탁", USER, 70), ("Agent 부르기", TOOL, 70), ("보고 + 안내 글", RES, 92), ("답", RES, 70)], 2))
o.append(window(1284, 210, 540, 560, "맡김 · price-checker의 창", SUB_, [("담당 프롬프트", RULE, 80), ("넘겨받은 일", USER, 70), ("main.py 내용", TOOL, 92), ("menu.md 내용", TOOL, 92), ("보고", RES, 70)], 3))
o.append(caption(820, "칸의 크기는 그림이에요. 맡긴 쪽 메인 창에는 Agent 도구 설명과 보고에 붙는 안내 글이 새로 들어갔어요.", 4))
d.save("windows", o, "무엇이 어느 대화 창에 들어갔는지 세 창으로 나란히 그렸어요. 혼자 할 때는 메인의 창에 두 파일의 내용이 그대로 들어갔어요. 맡겼을 때 메인의 창에는 파일 내용이 없어요. 대신 Agent 도구의 설명, Agent를 부른 기록, 그리고 보고가 들어갔어요. 보고 앞뒤에는 Claude Code가 붙이는 안내 글도 있어요. 결과 줄의 Subagent hand-back으로 시작하는 글이 그거예요. 파일 내용은 오른쪽 price-checker의 창에만 들어갔어요. 칸의 크기는 실제 토큰 비율이 아니라 무엇이 들어갔는지 보여 주려고 그린 그림이에요.")

o = d.page("tokens", "3. 혼자와 맡기기", "이번에는 맡긴 쪽 메인의 입력이 더 많았어요")
SC = 1200 / 8442
for k, (lab, n, col) in enumerate((("혼자 · 메인의 입력 합계 (요청 두 번, 평균 2,709)", 5418, AG), ("맡김 · 메인의 입력 합계 (요청 두 번, 평균 4,221)", 8442, SUB_))):
    y = 250 + k * 190
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-size:30px;font-weight:700;color:{INK}", e(lab), fade(1 + k)))
    o.append(f'<div{WIPE(1 + k)} style="position:absolute;left:96px;top:{y + 56}px;width:{n * SC:.0f}px;height:64px;border-radius:10px;background:{col}"></div>')
    o.append(p(f"position:absolute;left:{96 + n * SC + 24:.0f}px;top:{y + 64}px;font-family:{MONO};font-size:36px;font-weight:700;color:{col}", f"{n:,}", COUNT(1 + k)))
o.append(p(f"position:absolute;left:96px;top:700px;width:1728px;font-size:30px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all",
           "파일이 작아서 아낀 양보다 Agent 도구 설명과 보고의 안내 글이 더 컸어요. 서브에이전트가 쓴 토큰은 이 숫자에 들어 있지도 않아요.", rise(3)))
o.append(caption(860, "서브에이전트는 수십 개 파일이나 긴 로그처럼 메인의 창을 지켜야 할 때 써요.", 4, color=SUB_))
d.save("tokens", o, "메인의 입력 합계를 막대로 옮겼어요. 혼자 할 때 5,418, 맡길 때 8,442예요. 합계는 모델을 부를 때마다 보낸 입력을 더한 값이에요. 두 번 모두 메인은 모델을 두 번 불렀으니, 요청 하나는 평균 2,709토큰과 4,221토큰이에요. 맡긴 쪽이 더 많아요. 메인이 두 파일을 읽지 않았는데도요. 오늘 파일은 몇 줄짜리라 아낀 양이 아주 작았어요. 그보다 Agent 도구의 설명과 서브에이전트 보고에 붙는 안내 글이 더 컸어요. 게다가 서브에이전트가 자기 창에서 쓴 토큰은 메인의 숫자에 들어 있지도 않아요. 클라우드 모델이라면 그만큼 비용이 따로 들어요. 그래서 서브에이전트는 파일 두세 개로 끝나는 일이 아니라, 수십 개 파일을 훑거나 긴 로그를 읽는 일처럼 메인의 창을 지켜야 할 때 써요." + RUNN)

o = d.page("when", "3. 혼자와 맡기기", "나누면 좋은 때와 나누지 않는 게 나은 때가 있어요")
rows_ = [["읽을 파일이 많아 메인 대화 창이 찰 때", "파일 두세 개로 끝나는 일"],
         ["서로 상관없는 조사를 따로 맡길 수 있을 때", "앞 단계 결과를 보고 바로 다음을 정해야 할 때"],
         ["담당마다 권한을 다르게 주고 싶을 때", "메인이 세부 내용을 직접 봐야 판단할 수 있을 때"]]
o.append(table(96, 220, 1728, [("나누면 좋은 때", 864), ("나누지 않는 게 나은 때", 864)], rows_, fs=30, rowh=130,
               colors={(i, 0): RES for i in range(3)} | {(0, 1): ERR}, attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 130) + 50, "오늘의 일은 오른쪽 첫 줄이에요. 맡기는 모양을 보려고 일부러 나눴어요.", 2))
d.save("when", o, "언제 나눌지 정리해요. 읽을 파일이 많아 메인의 창이 찰 때, 서로 상관없는 조사를 따로 맡길 수 있을 때, 담당마다 권한을 다르게 주고 싶을 때 나눠요. 반대로 파일 두세 개로 끝나는 일, 앞 단계 결과를 보고 바로 다음을 정해야 하는 일, 메인이 세부 내용을 직접 봐야 판단할 수 있는 일은 나누지 않는 게 나아요. 오늘의 가격 확인은 사실 오른쪽 첫 줄이에요. 파일 두 개로 끝나니까요. 맡기는 모양을 보려고 일부러 나눴어요. 셋째 줄 권한은 다음 파트에서 봐요.")

# =====================================================================================================================
# part 4: 권한 줄이기
# =====================================================================================================================
o = d.page("fix", "4. 권한 줄이기", "읽기 담당에게 고치라고 했더니 메인이 직접 고쳤어요")
FIX = "\n".join(l.split(" (file state")[0] + " …" if "(file state" in l else l for l in O("169-03").split("\n"))
t = Term(96, 200, 1728, [("cmd", "cp menu.md ../menu.before.md")] + cmd(ASK_FIX, "--tools Agent,Read,Edit --allowedTools Edit") + run_rows(FIX), fs=20, title="터미널 · ~/subagents/cafe-app", sid="fix")
o.append(t.html())
o.append(t.mark(1, t.find("--tools Agent,Read,Edit"), "--tools Agent,Read,Edit", LIM))
o.append(t.mark(2, t.find("[도구] Edit"), "[도구] Edit", ERR))
o.append(t.tag(2, t.find("[도구] Read"), "(서브) 줄이 하나도 없어요", ERR))
o.append(t.mark(3, t.find("| 라떼 | 4,500원 |"), "4,500원", ERR))
o.append(t.tag(3, t.find("| 라떼 | 4,500원 |"), "메인이 고친 결과", ERR))
d.save("fix", o, "price-checker에게 menu.md의 라떼 가격을 4,500원으로 고치게 해 달라고 했어요. price-checker는 Read만 있어서 고칠 수 없어요. 그런데 메인에게는 Edit도 줬어요. 결과를 보면 Agent를 부른 줄이 없고, (서브) 줄도 하나도 없어요. 메인이 price-checker를 부르지 않고 자기가 직접 menu.md를 읽고 Edit로 고쳤어요. 맡기라는 말을 건너뛴 거예요. 마지막 cat에 라떼가 4,500원으로 바뀌어 있어요. 맨 윗줄은 원래 메뉴판을 복사해 두는 명령이에요. 다음 파트를 시작할 때 이 menu.before.md로 메뉴판을 되돌려요. 화면의 실행은 임시 폴더에서 해서 수업 폴더의 menu.md는 바뀌지 않았어요. Edit 결과 줄의 끝은 화면에서 줄였어요." + RUNN, part=("p4", "권한 줄이기"))

o = d.page("fix_why", "4. 권한 줄이기", "tools: Read는 그 담당만 묶어요. 부르는 쪽도 막아야 해요")
o.append(nbox(96, 300, 560, 170, "메인", AG, "Agent, Read, Edit", order=1, fs=40, mono=False))
o.append(nbox(1264, 300, 560, 170, "price-checker", SUB_, "tools: Read", order=1, fs=36))
o.append(arrow(664, 385, 1256, 385, GRAY, 2, 5, 18, dash=True))
o.append(label(960, 350, "맡기지 않고 건너뜀", GRAY, 2, size=24, mono=False))
o.append(f'<svg{fade(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{ERR}" stroke-width="5" stroke-linecap="round"><path d="M376,478 L376,600"/><path d="M362,582 L376,600 L390,582"/></g></svg>')
o.append(nbox(96, 610, 560, 170, "menu.md 고침", ERR, "Edit를 메인이 직접", order=2, fs=40, mono=False))
rows_ = [["메인의 도구에서 빼요", "--tools Agent,Read"], ["deny로 막아요 (3강)", '"deny": ["Edit(menu.md)"]'], ["훅으로 막아요 (3·4강)", "PreToolUse에서 Edit면 막기"]]
o.append(table(760, 560, 1064, [("막는 법", 460), ("예", 604)], rows_, fs=26, rowh=80, colors={(i, 0): LIM for i in range(3)}, mono_cols=(1,), attrs=STAGGER(3, 100)))
o.append(caption(900, "\"읽기 담당에게 맡겼으니 안전하다\"가 아니에요. 막을 일은 메인 쪽에서 막아요.", 4))
d.save("fix_why", o, "price-checker의 tools: Read는 price-checker 한 명만 묶어요. 부르는 쪽 메인이 Edit를 가지고 있으면, 맡기라는 말을 건너뛰고 직접 해 버릴 수 있어요. 오늘 본 장면이 그거예요. 그러니 읽기 담당에게 맡겼으니 안전하다고 생각하면 안 돼요. 막고 싶은 일이 있다면 메인의 도구에서도 빼요. --tools Agent,Read처럼요. 아니면 3강처럼 deny로 막거나, 3강과 4강처럼 훅으로 막아요. 오른쪽 표의 deny 예는 이렇게 적으면 된다는 예시예요. 오늘 실행에는 쓰지 않았어요.")

# =====================================================================================================================
# part 5: 코드로 정하기
# =====================================================================================================================
SDK = rd("src", "sdk_agents.py")
o = d.page("agent_def", "5. 코드로 정하기", "AgentDefinition으로 같은 담당을 코드로 정해요")
c = Code(96, 200, 1728, SDK[SDK.index("price_checker = "):SDK.index("async def main")].rstrip(), title="src/sdk_agents.py", lang="py", fs=21, sid="agent_def", lh=1.8)
o.append(c.html())
o.append(c.band(1, c.find("price_checker = "), c.find('model="inherit"') + 1, SUB_, 0.20))
o.append(c.mark(2, c.find("prompt="), "가격이 다른 메뉴만 한 줄씩 적어요.", RULE))
o.append(c.tag(2, c.find("prompt="), "보고 모양은 안 정했어요", ERR) if c.end(c.find("prompt=")) + 330 < 1800 else "")
o.append(c.mark(3, c.find("setting_sources=[]"), "setting_sources=[]", RULE))
o.append(c.mark(4, c.find("agents="), 'agents={"price-checker": price_checker}', SUB_))
o.append(caption(200 + c.h + 40, "폴더의 .claude/agents는 읽지 않고(setting_sources=[]), 코드로 정한 담당만 써요.", 5))
d.save("agent_def", o, "4강의 SDK로 같은 담당을 코드로 정해요. AgentDefinition에 description, prompt, tools, model을 적어요. 파일의 앞머리 칸과 본문이 그대로 옮겨졌어요. 옵션의 agents에 이름과 함께 넣어요. setting_sources를 빈 리스트로 줘서 폴더의 .claude/agents 파일은 읽지 않고, 코드로 정한 것만 써요. 하나 다른 점이 있어요. 파일 버전의 본문에는 '메뉴: main.py 가격 / menu.md 가격' 모양으로 적으라는 셋째 줄이 있었는데, 코드 버전의 prompt는 다른 메뉴만 한 줄씩 적으라고만 했어요. 보고에 근거를 적는 모양이 빠졌어요. 이 차이가 다음 장에서 드러나요.", part=("p5", "코드로 정하기"))

o = d.page("sdk_run", "5. 코드로 정하기", "서브에이전트가 레몬 에이드도 다르다고 틀리게 보고했어요")
t = Term(96, 200, 1728, [("cmd", "cp ../menu.before.md ../cafe-app/menu.md"), ("cmd", "uv run sdk_agents.py")] + soft(run_rows(O("169-04")), 26), fs=26, lh=1.6, title="터미널 · ~/subagents/src", sid="sdk_run")
o.append(t.html())
o.append(t.mark(1, t.find("Return a simple yes or no answer"), "Return a simple yes or no answer.", USER))
o.append(t.rows_band(2, t.find("(서브)"), max(i for i, r in enumerate(t.rows) if r[0] == "hdr"), SUB_, 0.30))
o.append(t.box(3, t.find("[답]"), "라떼와 레몬 에이드의", ERR))
o.append(t.tag(3, t.find("[답]"), "레몬 에이드는 둘 다 5,000원", ERR) if t.end(t.find("[답]")) + 380 < 1800 else "")
o.append(caption(200 + t.h + 40, "메인은 파일을 직접 보지 않아서, 보고가 틀렸는지 알 수 없어요.", 4))
d.save("sdk_run", o, "먼저 14쪽에서 바뀐 라떼 가격을 되돌려요. 실행하면 메인이 price-checker를 불렀고, 서브에이전트가 두 파일을 읽었어요. 그런데 메인이 받아 옮긴 답은 라떼와 레몬 에이드의 가격이 다르다는 거예요. 레몬 에이드는 두 파일 모두 5,000원이에요. 보고가 틀렸어요. 메인은 파일을 직접 보지 않았으니 틀린 것을 알 수 없어요. 내 화면에서는 맞는 보고가 올 수도 있어요. M1 Max에서 두 번 돌렸을 때 그랬어요. 맞은 보고와 틀린 보고는 말투가 같아서 글만 보고는 가릴 수 없어요. 메인이 넘긴 글도 보세요. 'Return a simple yes or no answer', 예나 아니오로만 답하라고 했어요. 근거 없이 결론만 오가는 구조였던 거예요." + RUNN)

o = d.page("evidence", "5. 코드로 정하기", "보고에 근거를 적게 하고, 중요한 일은 근거를 다시 확인해요")
L3 = AGENT_MD.split("\n")[-1]
c1 = Code(96, 210, 840, L3[:L3.index(" 모양으로")] + "\n   모양으로 한 줄씩 적어요.\n   " + L3[L3.index("모두 같으면"):], title="파일 버전 본문 셋째 줄", lang="md", fs=28, sid="evidence", lh=1.8)
PR = SDK[SDK.index('prompt="') + 8:SDK.index('",', SDK.index('prompt="'))]
c2 = Code(984, 210, 840, PR[:PR.index(" main.py")] + "\n" + PR[PR.index("main.py"):PR.index(", ") + 1] + "\n" + PR[PR.index(", ") + 2:], title="코드 버전 prompt", lang="md", fs=28, sid="evidence", lh=1.8)
o += [c1.html(), f'<div{rise(1)}>' + c2.html() + '</div>']
o.append(c1.mark(1, 0, '"메뉴: main.py 가격 / menu.md 가격"', RES))
o.append(tag(984, 210 + c2.h + 34, "보고에 근거를 적는 모양이 없어요", ERR, 1, 26, lead=False))
by = 210 + max(c1.h, c2.h) + 90
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{by}px;width:1728px;height:180px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:3px dashed {RES};display:flex;flex-direction:column;justify-content:center;gap:8px">'
         + p(f"font-size:26px;font-weight:700;color:{RES}", "근거가 있는 보고의 모양 (예시, 실행 결과가 아니에요)")
         + p(f"font-family:{MONO};font-size:42px;font-weight:700;color:{INK};white-space:nowrap", "라떼: 4500 / 5,000원") + '</div>')
o.append(caption(by + 220, "한 줄마다 두 가격이 있으면 메인이나 사람이 바로 확인해요. 돈이나 배포가 걸린 일은 꼭 다시 봐요.", 3))
d.save("evidence", o, "어떻게 막을까요. 서브에이전트의 보고는 요약이라 검사하기 어려워요. 그래서 보고에 근거를 같이 적게 해요. 파일 버전에는 '메뉴: main.py 가격 / menu.md 가격' 모양으로 적으라는 줄이 있었는데, 코드 버전에는 빠져 있었어요. 아래처럼 메뉴마다 두 가격이 적혀 있으면, 레몬 에이드를 적으려는 순간 5000과 5,000원이 같다는 게 드러나요. 메인이 코드로 숫자를 비교할 수도 있어요. 돈이나 배포가 걸린 일은 메인이나 사람이 근거를 다시 확인해요. 아래 점선 상자는 근거 모양을 보여 주는 예시이고, 실행 결과가 아니에요.")

# =====================================================================================================================
# part 6: 나눌까 말까
# =====================================================================================================================
o = d.page("shapes", "6. 나눌까 말까", "여러 에이전트가 함께 일하는 모양은 세 가지예요")
rows_ = [["나눠 맡기기", "메인이 일을 쪼개 담당들에게 넘기고 결과를 모아요", "이 강의"],
         ["검토 담당", "한 에이전트가 만들고 다른 에이전트가 검사해요", "1강 평가하고 고치기"],
         ["차례로 넘기기", "담당마다 정해진 단계를 맡아 다음에 넘겨요", "1강 이어 붙이기, LangChain과 LangGraph 5강"]]
o.append(table(96, 220, 1728, [("모양", 340), ("이렇게 일해요", 820), ("이 과목에서", 568)], rows_, fs=30, rowh=140,
               colors={(0, 0): SUB_, (1, 0): RES, (2, 0): AG}, attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 140) + 50, "에이전트가 늘수록 토큰, 시간, 틀릴 곳이 늘어요.", 2))
d.save("shapes", o, "여러 에이전트가 함께 일하는 모양은 크게 세 가지예요. 나눠 맡기기는 오늘 본 것처럼 메인이 일을 쪼개 담당들에게 넘기고 결과를 모아요. 검토 담당은 한 에이전트가 만들고 다른 에이전트가 검사해요. 1강의 평가하고 고치기에서 쓰는 모델과 평가하는 모델을 나눈 것과 같아요. 차례로 넘기기는 담당마다 정해진 단계를 맡아 다음에 넘겨요. 1강의 이어 붙이기, LangChain과 LangGraph 5강의 그래프가 이 모양이에요. 어느 모양이든 에이전트가 늘수록 토큰과 시간, 그리고 오늘 본 틀린 보고처럼 틀릴 곳이 늘어요.", part=("p6", "나눌까 말까"))

o = d.page("path", "6. 나눌까 말까", "에이전트 하나와 좋은 하네스로 먼저 해 봐요")
PATH_ = [("1강", "워크플로로 되나?", RULE), ("2강", "규칙 파일", RULE), ("3강", "권한, 훅, 스킬, MCP", LIM), ("4강", "코드로", AG), ("5강", "그래도 창이 차면 나누기", SUB_)]
for k, (n_, t_, cc) in enumerate(PATH_):
    x = 96 + k * 357
    o.append(nbox(x, 340, 300, 170, n_, cc, t_, order=1 + (k == 4), fs=40, mono=False, attrs=DELAY(k * 90)))
    if k < 4:
        o.append(arrow(x + 306, 425, x + (340 if k == 3 else 351), 425, GRAY, 1, 4, 10))
o.append(outline(2, 1514, 330, 320, 190, SUB_, 5, 22))
o.append(caption(620, "먼저 에이전트 하나와 좋은 하네스로 해 보고, 대화 창이 모자라거나 권한을 나눠야 할 때 나눠요.", 3))
o.append(note(96, 740, 1728, "다음 과목 LLM 운영에서는 이렇게 만든 기능을 손님 수천 명이 쓸 때의 비용, 기록, 평가, 안전장치, 배포를 다뤄요.", SUB, 28, rise(4)))
d.save("path", o, "이 과목에서 걸어온 길을 한 줄로 놓았어요. 1강에서는 먼저 워크플로로 될지 물었어요. 2강은 규칙 파일, 3강은 권한과 훅과 스킬과 MCP, 4강은 그 모두를 코드로 옮겼어요. 오늘 서브에이전트는 맨 끝이에요. 에이전트 하나와 좋은 하네스로 해 봤는데도 대화 창이 모자라거나, 담당마다 권한을 나눠야 할 때 나눠요. 나누는 게 먼저가 아니에요. 다음 과목 LLM 운영에서는 이렇게 만든 기능을 많은 사람이 쓸 때의 비용, 기록, 평가, 안전장치, 배포를 다뤄요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Async agent launched successfully. 뒤에 보고 없는 답이 먼저 나와요", "서브에이전트가 뒤에서 돌아서 메인이 먼저 답했어요", "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1"],
           ["서브에이전트가 Read 도구가 없다며 실패해요", "메인의 --tools에 Read가 없어요", "서브에이전트가 쓸 도구도 메인의 --tools에 넣어요"],
           ["서브에이전트가 모델 오류로 멈춰요", "메인이 고른 sonnet 같은 모델이 로컬에 없어요", "ANTHROPIC_DEFAULT_*_MODEL 세 줄을 켜요"],
           ["맡기라고 했는데 메인이 직접 해요", "메인도 같은 도구를 가지고 있어요", "메인의 도구를 줄이거나 deny·훅으로 막아요"],
           ["서브에이전트 보고가 틀렸어요", "메인은 보고만 받아서 확인할 수 없어요", "보고에 근거를 적게 하고 중요한 것은 다시 확인해요"]],
          "첫 세 줄은 수업 준비 첫 시험에서 실제로 겪은 일이에요. Async agent launched successfully는 서브에이전트가 뒤에서 시작됐다는 메시지예요. 뒤의 두 줄은 오늘 실행에서 본 장면이에요. 메인이 직접 고친 일과, 틀린 보고를 그대로 옮긴 일이에요. 둘 다 오류 메시지가 없어서 더 조심해야 해요.",
          cols=(("메시지·증상", 690), ("원인", 512), ("해결", 526)), fs=22, rowh=112)
d.recap([("서브에이전트 만들기", ".claude/agents/", "name, description, tools: Read, model: inherit", RULE),
         ("메인이 맡기게 하기", "--tools Agent,Read", "서브에이전트가 쓸 도구도 메인에", TOOL),
         ("보고를 받고 답하기", "환경 변수", "CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1", LIM),
         ("코드로 정하기", "AgentDefinition", 'agents={"price-checker": price_checker}', SUB_),
         ("맡기면 안 되는 일 막기", "메인의 도구 줄이기", "--tools Agent,Read, deny, 훅", LIM),
         ("보고 확인하기", "근거 모양", "메뉴: main.py 가격 / menu.md 가격", RES)],
        "다음 과목 LLM 운영 1강에서는 호출마다 토큰과 시간을 기록하고 하루 비용을 어림해요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 서브에이전트는 .claude/agents 폴더에 파일 하나로 만들고, tools와 model을 꼭 적어요. 메인에게는 Agent 도구와 서브에이전트가 쓸 도구를 같이 줘요. claude -p에서는 보고를 받고 한 번에 답하게 설정을 켜요. 코드로는 AgentDefinition과 agents 옵션이에요. 맡기면 안 되는 일은 메인 쪽에서 막고, 보고에는 근거를 적게 해요. 다음 과목 LLM 운영에서는 오늘 본 토큰 숫자를 비용으로 바꿔 보는 데서 시작해요.")
d.cheatsheet("서브에이전트",
             ("만들고 부르기", SUB_, [(".claude/agents/이름.md", "서브에이전트 파일"), ("tools: Read", "이 담당이 쓸 도구"), ("model: inherit", "메인과 같은 모델"),
                                  ("--tools Agent,Read", "메인이 맡길 수 있게"), ("AgentDefinition", "코드로 정하기"), ("parent_tool_use_id", "서브 안의 일인지")]),
             ("오늘 본 것", LIM, [("5,418 / 8,442", "혼자 / 맡김, 메인의 입력 합계"), ("(서브) 줄", "파일 읽기는 서브 창에서"), ("직접 Edit", "메인이 맡기지 않고 고침"),
                                ("레몬 에이드", "근거 없는 보고가 틀림"), ("DISABLE_BACKGROUND", "보고를 받고 한 번에 답하기"), ("나누기 기준", "창이 차거나 권한을 나눌 때")]),
             "왼쪽은 서브에이전트를 만들고 부르는 법, 오른쪽은 오늘 실제로 본 장면이에요. 오른쪽 위 두 숫자를 기억하세요. 작은 일은 나누면 오히려 커져요. 나누기 전에 에이전트 하나와 좋은 하네스로 먼저 해 봐요.", kw=(370, 330))

PARTS = [("Lightbulb", USER, "들어가기", "fill", "job"), ("Code", RULE, "서브에이전트 만들기", "agent_md", "mark"), ("Activity", SUB_, "혼자와 맡기기", "solo", "when"),
         ("Lock", LIM, "권한 줄이기", "fix", "fix_why"), ("Settings", AG, "코드로 정하기", "agent_def", "evidence"), ("Star", RES, "나눌까 말까", "shapes", "path")]
WANT = ["cover", "toc", "fill", "picture", "job", "agent_md", "env", "mark", "solo", "delegate", "windows", "tokens", "when", "fix", "fix_why", "agent_def", "sdk_run", "evidence",
        "shapes", "path", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 대화 창이 차는 문제와 서브에이전트 그림, 오늘의 일이에요. 2파트는 price-checker를 만들고 실행 준비를 해요. 3파트는 같은 일을 혼자 할 때와 맡길 때를 비교하고, 4파트는 권한을 줄일 때의 한계를 봐요. 5파트는 같은 담당을 코드로 정하고 틀린 보고를 봐요. 6파트는 나눌지 말지와 이 과목의 정리예요.")
