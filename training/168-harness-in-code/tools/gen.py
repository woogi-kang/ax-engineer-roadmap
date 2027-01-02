"""Generates every slide of "하네스를 코드로" (AI 에이전트와 하네스 4강) and slides/deck.json.

Story: 2·3강 built the harness out of files (CLAUDE.md, settings.json, a hook script) for a person at a terminal. A
program that runs every morning has nobody to read the log or to answer a permission prompt, so the same things are set
in Python. Part 1 says why, shows that claude-agent-sdk runs the Claude Code it carries (so the three environment
variables still send it to Ollama), and maps every command-line option to ClaudeAgentOptions. Part 2 starts an agent
with query(): the same request under the SDK's one-line system prompt (it read main.py, did not run it and answered
59000원) and under the claude_code preset (no tool call, an answer in English). Part 3 turns get_price into an in-process
tool. Part 4 moves the rm -rf hook into a function that returns permissionDecision deny. Part 5 is can_use_tool:
uv run main.py approved, rm -rf build refused, and read-only commands that never reach the function. Part 6 splits what
to block and what to ask in a team bot.

Every terminal line is real: tools/gen_responses.py (168-01..04) ran claude-agent-sdk 0.2.200 (Claude Code 2.1.353
inside) against Ollama 0.40.25 with qwen3-4b-32k, an empty HOME, no account and no API key. The in-repo greeting, the
re-asked tool question and "20원" come from runs on 2026-12-21 whose example differed only in product names.

Colors (the same role on all five decks of AI 에이전트와 하네스): the user's request orange OR, the agent or model teal
TEAL, tool calls and tools purple PUR, rules and settings files blue BL, hooks, permissions and approval magenta MAG,
results green GR, errors and blocks red RED.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the code, the terminal or one diagram
2. terms sit on the thing as leader tags, tints and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. the code is real and read line by line (line spotlight, bands), never retyped from memory
5. a comparison changes one thing (only the system prompt, a script hook and a function hook)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "하네스를 코드로", subject="AI 에이전트와 하네스", n=4)
O = lambda k: read_out(HERE, k).replace("\t", "    ")  # noqa: E731
USER, AG, TOOL, RULE, LIM, RES, ERR = OR, TEAL, PUR, BL, MAG, GR, RED
RUNN = " 강의에 나오는 출력은 claude-agent-sdk 0.2.200과 로컬 모델 qwen3-4b-32k로 실제로 받은 결과예요. 에이전트는 실행할 때마다 다르게 움직여서 여러분의 화면에는 다른 답이 나올 수 있어요."
SRC = os.path.join(HERE, "..", "src")
rd = lambda n: open(os.path.join(SRC, n), encoding="utf-8").read().rstrip("\n")  # noqa: E731


def block(text, start, end=None):
    """Lines of text from the first line holding start up to the line holding end (both kept)."""
    L = text.split("\n")
    a = next(i for i, l in enumerate(L) if start in l)
    b = next(i for i, l in enumerate(L) if end in l and i >= a) if end else len(L) - 1
    return "\n".join(L[a:b + 1])


def run_rows(k):
    rows = []
    for l in O(k).split("\n"):
        if l.startswith("$ "):
            rows.append(("cmd", l[2:]))
        elif l.startswith("== "):
            rows.append(("hdr", l))
        elif l.startswith("  ("):
            rows.append(("warn", l))
        else:
            rows += out_rows(l.rstrip(), "ai")
    return rows


def soft(rows, fs, room=1676):
    """Break long rows between words, so no word is cut in the middle."""
    out = []
    for kind, text in rows:
        while kind != "cmd":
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


# =====================================================================================================================
# cover
# =====================================================================================================================
DK = "#252C3A"
lines = [("ClaudeAgentOptions(", "#DCE6FF"), ('  model="qwen3-4b-32k",', lt(AG)), ('  tools=["Bash"],', lt(TOOL)), ("  hooks={…},", lt(LIM)), ("  can_use_tool=ask_admin,", lt(LIM)), (")", "#DCE6FF")]
art = [f'<div{rise(1)} style="position:absolute;left:1100px;top:240px;width:660px;height:{len(lines) * 45 + 40}px;border-radius:14px;background:{DK}"></div>']
art += [p(f"position:absolute;left:1130px;top:{260 + k * 45}px;font-family:{MONO};font-size:28px;line-height:1.6;color:{c};white-space:pre", e(t), (fade(2) if 2 <= k <= 4 else rise(1)))
        for k, (t, c) in enumerate(lines)]
d.cover(["하네스를", "코드로"], ["도구, 훅, 사람 승인을", "파이썬 코드로 정해요"], art,
        "2강과 3강에서는 터미널에서 Claude Code를 실행했고, 규칙과 훅은 파일로 만들었어요. 오늘은 같은 일을 파이썬 프로그램에서 실행해요. Claude Agent SDK라는 라이브러리로 에이전트를 실행하고, 내 함수를 도구로 연결하고, 위험한 명령을 막는 훅과 사람의 승인을 함수로 만들어요. 오른쪽은 오늘 채울 옵션이에요. Anthropic 계정은 필요 없고, 2강에서 만든 로컬 모델을 그대로 써요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("why_code", "1. 터미널에서 프로그램으로", "정해진 시간에 실행하면 지켜볼 사람이 없어요")
o.append(p(f"position:absolute;left:96px;top:226px;font-size:28px;font-weight:900;color:{RULE}", "2강과 3강: 개발자가 터미널에서 실행", fade(1)))
o.append(nbox(96, 290, 380, 140, "개발자", USER, "claude -p …", order=1, fs=32, mono=False))
o.append(arrow(484, 360, 592, 360, GRAY, 1, 5, 16))
o.append(nbox(600, 290, 420, 140, "Claude Code", AG, "명령줄 프로그램", order=1, fs=32, mono=False))
o.append(arrow(1028, 360, 1136, 360, RULE, 1, 5, 16))
o.append(nbox(1144, 290, 680, 140, "CLAUDE.md, settings.json", RULE, "훅 스크립트, .mcp.json", order=1, fs=30))
o.append(p(f"position:absolute;left:96px;top:536px;font-size:28px;font-weight:900;color:{LIM}", "4강: 파이썬 프로그램에서 실행", fade(2)))
o.append(nbox(96, 600, 380, 140, "예약 실행, 직원", USER, "매일 아침, 사내 메신저", order=2, fs=32, mono=False))
o.append(arrow(484, 670, 592, 670, GRAY, 2, 5, 16))
o.append(nbox(600, 600, 420, 140, "파이썬 프로그램", AG, "query(…)", order=2, fs=32, mono=False))
o.append(arrow(1028, 670, 1136, 670, LIM, 2, 5, 16))
o.append(nbox(1144, 600, 680, 140, "ClaudeAgentOptions", LIM, "도구 함수, 훅 함수, 승인 함수", order=2, fs=30))
o.append(caption(820, "권한을 물어볼 화면이 없으니, 막을 명령과 승인받을 방법을 코드에 적어 둬요.", 3))
d.save("why_code", o, "개발자가 아침마다 터미널에서 Claude Code에 주문 합계를 물어보고, 답을 사내 메신저에 옮겨 적는다고 해 볼게요. 매일 하는 일이라 정해진 시간에 저절로 실행되게 바꾸고 싶어요. 터미널에서는 사람이 도구 기록을 보고 이상한 답을 알아차리고, 위험한 명령이 나오면 권한을 묻는 창에서 거절해요. 프로그램으로 옮기면 그렇게 확인해 줄 사람이 없어요. 그래서 쓸 도구, 막을 명령, 승인받을 방법을 모두 코드로 정해요. 오늘 쓰는 라이브러리는 Claude Agent SDK이고, 설정은 ClaudeAgentOptions에 모아요.", part=("p1", "터미널에서 프로그램으로"))

o = d.page("sdk_inside", "1. 터미널에서 프로그램으로", "SDK는 안에 들어 있는 Claude Code를 실행해요")
NODES = [("hello_sdk.py", USER, "query(…)", 96, 320), ("claude-agent-sdk", AG, "0.2.200", 556, 320), ("Claude Code", AG, "2.1.353, SDK에 포함", 1016, 320)]
for k, (h_, cc, s_, x, w) in enumerate(NODES):
    o.append(nbox(x, 300, 400, 150, h_, cc, s_, order=1, fs=32, mono=k < 2, attrs=DELAY(k * 100)))
    if k < 2:
        o.append(arrow(x + 408, 375, x + 452, 375, GRAY, 1, 5, 14))
o.append(arrow(1424, 375, 1468, 375, AG, 2, 5, 14))
o.append(nbox(1476, 300, 348, 150, "Ollama", AG, "qwen3-4b-32k", order=2, fs=32, mono=False))
c = Code(96, 560, 1728, "export ANTHROPIC_BASE_URL=http://localhost:11434\nexport ANTHROPIC_AUTH_TOKEN=ollama\nexport ANTHROPIC_API_KEY=\"\"", title="2강에서 쓴 환경 변수 세 개", lang="sh", fs=36, sid="sdk_inside")
o.append(f'<div{rise(2)}>' + c.html() + '</div>')
o.append(c.mark(3, 0, "http://localhost:11434", AG))
o.append(c.tag(3, 0, "SDK도 API 키 없이 Ollama를 써요", AG))
d.save("sdk_inside", o, "Claude Agent SDK는 Claude Code를 파이썬에서 실행하는 라이브러리예요. 0.2.200 버전에는 Claude Code 2.1.353이 함께 들어 있어요. query를 호출하면 이 Claude Code가 실행되고, 우리는 오가는 메시지를 파이썬 객체로 받아요. 그래서 2강에서 설정한 환경 변수 세 개도 그대로 적용돼요. ANTHROPIC_BASE_URL이 Ollama 주소로 되어 있으면 API 키 없이 내 컴퓨터의 모델을 써요. 새 터미널을 열었다면 이 세 줄부터 다시 실행하세요.")

rows_ = [["--model qwen3-4b-32k", 'model="qwen3-4b-32k"'], ["--tools Read,Bash", 'tools=["Read", "Bash"]'], ['--allowedTools "Bash(uv run main.py)"', 'allowed_tools=["Bash(uv run main.py)"]'],
         ["프로젝트 폴더에서 실행", 'cwd="../project"'], ["CLAUDE.md와 .claude/ 읽기", 'setting_sources=["project"]'], [".mcp.json", "mcp_servers={...}"],
         ["settings.json의 hooks + 스크립트", 'hooks={"PreToolUse": [HookMatcher(...)]}'], ["권한을 묻는 창", "can_use_tool=함수"]]
o = d.page("map", "1. 터미널에서 프로그램으로", "명령줄 옵션과 설정 파일을 ClaudeAgentOptions로 옮겨요")
o.append(table(96, 200, 1728, [("2강과 3강의 명령줄, 파일", 720), ("4강의 ClaudeAgentOptions", 1008)], rows_, fs=26, rowh=80,
               colors={(i, 1): (LIM if i >= 6 else TOOL if i in (1, 2, 5) else RULE if i in (3, 4) else AG) for i in range(8)}, mono_cols=(0, 1), attrs=STAGGER(1, 70)))
o.append(caption(200 + table_h(rows_, 80) + 36, "예제 네 개를 만들면서 이 옵션을 하나씩 써요.", 2))
d.save("map", o, "앞의 두 강의에서 쓴 설정이 어느 옵션이 되는지 나란히 적었어요. 위의 세 줄은 이름만 조금 바뀌어요. --allowedTools가 allowed_tools로 바뀌고, 도구 이름은 리스트로 적어요. 터미널에서는 프로젝트 폴더로 이동해서 실행했지만, 코드에서는 cwd에 작업 폴더를 적어요. CLAUDE.md와 .claude 폴더를 읽을지는 setting_sources로 정해요. 아래의 두 줄이 오늘 가장 많이 다룰 내용이에요. 훅 스크립트는 파이썬 함수로 바꾸고, 권한을 묻던 창 대신 승인 함수를 만들어요.")

# =====================================================================================================================
# part 2: 에이전트 실행하기
# =====================================================================================================================
o = d.page("setup", "2. 에이전트 실행하기", "예제와 작업 폴더를 저장소 밖에 나란히 둬요")
c = Code(96, 200, 1728, "mkdir -p ~/harness && cp -r src project ~/harness/\ncd ~/harness/project && mkdir build && echo \"임시 파일\" > build/out.txt\ncd ~/harness/src\nuv init --bare && uv add claude-agent-sdk",
         title="터미널에서", lang="sh", fs=30, sid="setup")
o.append(c.html())
o.append(c.mark(1, 3, "uv add claude-agent-sdk", AG))
tr = Code(96, 200 + c.h + 24, 1728, "harness/\n├── src/         예제를 실행하는 폴더\n│   └── show.py\n└── project/     에이전트가 일하는 폴더\n    ├── CLAUDE.md\n    ├── main.py\n    └── build/", title="폴더", lang="txt", fs=25, sid="setup")
o.append(f'<div{rise(2)}>' + tr.html() + '</div>')
o.append(tr.band(2, 3, 3, RULE))
o.append(caption(200 + c.h + 24 + tr.h + 28, "예제는 src에서 실행하고, 에이전트는 cwd에 적은 project에서 일해요.", 3))
o.append(why("저장소 안에서 실행하면 위쪽 폴더의 긴 CLAUDE.md까지 읽어요", 4))
d.save("setup", o, "강의 폴더의 src와 project를 홈 폴더의 harness 아래에 나란히 복사해요. project에는 나중에 지워 달라고 부탁할 build 폴더를 만들어요. 안에 임시 파일 하나만 있으니 지워져도 괜찮아요. 그다음 src에서 claude-agent-sdk를 설치해요. 저장소 밖에 복사하는 이유는 Claude Code가 위쪽 폴더의 CLAUDE.md도 찾아서 읽기 때문이에요. 저장소 안에서 실행하면 수업 규칙을 적은 긴 파일까지 읽고 엉뚱한 답을 하기도 해요. 어떤 답이 나왔는지는 11쪽에서 볼게요.", part=("p2", "에이전트 실행하기"))

HELLO = rd("hello_sdk.py")
o = d.page("hello_code", "2. 에이전트 실행하기", "query()에 부탁과 옵션을 넘기고 메시지를 받아요")
c = Code(96, 200, 1728, block(HELLO, "async def main", "show(message)"), title="hello_sdk.py", lang="py", fs=27, sid="hello_code")
o.append(c.html())
for k, (needle, col) in enumerate((("system_prompt=", AG), ("cwd=", RULE), ("setting_sources=", RULE), ("tools=", TOOL), ("allowed_tools=", LIM))):
    i = c.find(needle)
    o.append(c.band(1 if k < 1 else 2 if k < 3 else 3, i, i, col))
o.append(c.lsp(4, c.find("async for message"), 2))
o.append(c.tag(4, c.find("show(message)"), "메시지가 올 때마다 실행돼요", AG))
o.append(lspot_off(5))
d.save("hello_code", o, "hello_sdk.py는 2강에서 처음 한 부탁을 SDK로 실행해요. main.py를 실행하고 합계를 알려 달라는 부탁이에요. 쓸 수 있는 도구는 Read와 Bash 두 개이고, uv run main.py는 묻지 않고 실행하게 허용했어요. query를 호출하면 에이전트가 일하는 동안 메시지가 하나씩 와요. async for는 다음 메시지가 올 때까지 기다렸다가 받은 메시지로 아래 줄을 실행해요. 에이전트 없이 이 문법만 보려면 README 1번의 stream.py를 먼저 실행해요. 시스템 프롬프트만 바꿔서 같은 부탁을 두 번 하고, 결과를 비교할게요.")

SHOW = rd("show.py")
o = d.page("show_py", "2. 에이전트 실행하기", "메시지 종류를 확인해서 도구 호출과 답을 출력해요")
c = Code(96, 200, 1728, block(SHOW, "def show", None), title="show.py", lang="py", fs=22, sid="show_py")
o.append(c.html())
for k, (needle, txt, col) in enumerate((("isinstance(message, AssistantMessage)", "모델이 보낸 메시지", AG), ("isinstance(block, ToolUseBlock)", "모델이 요청한 도구", TOOL),
                                       ("isinstance(message, UserMessage)", "도구를 실행한 결과", TOOL), ("isinstance(message, ResultMessage)", "마지막 답과 횟수", RES))):
    i = c.find(needle)
    o.append(c.mark(1 + k, i, needle.split("(")[1].split(",")[1].strip(" )") if "," in needle else needle, col))
    o.append(c.tag(1 + k, i, txt, col))
o.append(caption(200 + c.h + 40, "도구를 정말 썼는지는 AssistantMessage 안의 ToolUseBlock에서 확인해요.", 5))
d.save("show_py", o, "show 함수는 메시지를 2강의 실행 기록과 같은 모양으로 출력해요. SDK가 보내는 메시지는 파이썬 객체라서 isinstance로 종류를 구분해요. 모델이 보낸 메시지는 AssistantMessage이고, 모델이 도구를 써 달라고 요청하면 그 안에 ToolUseBlock이 들어 있어요. 도구를 실행한 결과는 UserMessage로 와요. 마지막에 오는 ResultMessage에는 최종 답과 주고받은 횟수가 들어 있어요. 답만 저장하고 싶다면 이 메시지의 result를 쓰면 돼요. 하지만 답만 봐서는 에이전트가 무엇을 했는지 알 수 없어요. 다음 쪽에서 그런 결과를 볼게요.")

o = d.page("hello_run", "2. 에이전트 실행하기", "파일만 읽고 합계를 59000원이라고 답했어요")
t = Term(96, 200, 1728, [("cmd", "uv run hello_sdk.py")] + soft(run_rows("168-01"), 22), fs=22, title="터미널 · ~/harness/src", sid="hello_run", lh=1.9)
o.append(t.html())
o.append(t.rows_band(1, 1, t.find("주고받기 2번"), AG, 0.14))
o.append(t.mark(1, t.find("[도구] Read"), "Read", TOOL))
o.append(t.tag(1, t.find("[도구] Read"), "읽기만 하고 실행하지 않았어요", TOOL))
o.append(t.box(2, t.find("59000원"), "59000원", ERR, width=4))
o.append(t.tag(2, t.find("59000원"), "main.py가 출력하는 값은 13000", ERR))
i = t.find("I don't have access")
o.append(t.rows_band(3, t.find("Claude Code와 같게"), t.find("주고받기 1번"), ERR, 0.14))
o.append(t.box(3, i, "I don't have access", ERR, width=4))
o.append(t.tag(3, t.find("주고받기 1번"), "도구를 쓰지 않았어요", ERR))
o.append(caption(200 + t.h + 36, "두 번 모두 오류 없이 끝났어요. 답만 저장했다면 틀린 줄 몰랐을 거예요.", 4))
d.save("hello_run", o, "위쪽은 SDK의 기본 시스템 프롬프트로 실행한 결과예요. 에이전트가 main.py를 읽었지만 실행하지는 않았고, 합계를 59000원이라고 답했어요. main.py를 실행하면 13000이 나와요. 아래쪽은 Claude Code와 같은 시스템 프롬프트를 쓴 결과예요. 이번에는 도구를 하나도 쓰지 않고, 파일을 볼 수 없다고 영어로 답했어요. 파일은 그 폴더에 있어요. 두 번 모두 프로그램은 오류 없이 끝났어요. 매일 아침 이 답을 메신저에 올리는 프로그램이었다면 틀린 금액이 그대로 올라갔을 거예요. 그래서 답을 쓰기 전에 필요한 명령을 실제로 실행했는지 코드로 확인해요." + RUNN)

o = d.page("sys_prompt", "2. 에이전트 실행하기", "한 번 실행한 결과로 설정을 고르지 않아요")
c = Code(96, 200, 1728, 'system_prompt=None\n# 모델에 보낸 글: "You are a Claude agent, built on Anthropic\'s Claude Agent SDK."\n\nsystem_prompt={"type": "preset", "preset": "claude_code"}\n# 명령줄 Claude Code와 같은 긴 시스템 프롬프트',
         title="hello_sdk.py의 두 설정", lang="py", fs=24, sid="sys_prompt")
o.append(c.html())
o.append(c.mark(1, 1, "You are a Claude agent, built on Anthropic's Claude Agent SDK.", AG))
o.append(c.mark(2, 3, '"preset": "claude_code"', AG))
ry = 200 + c.h + 50
rows_ = [["9쪽의 결과", "59000원이라고 틀리게 답했어요", "파일을 볼 수 없다고 답했어요"], ["여러 번 더 실행", "맞힐 때도, 13,500원이라고 할 때도 있어요", "맞힐 때도, 파일이 없다고 할 때도 있어요"]]
o.append(table(96, ry, 1728, [("", 380), ("SDK 기본", 680), ("claude_code", 668)], rows_, fs=28, rowh=90,
               colors={(0, 1): ERR, (0, 2): ERR, (1, 1): AG, (1, 2): AG}, attrs=STAGGER(3, 120)))
o.append(caption(ry + table_h(rows_, 90) + 40, "설정을 비교할 때는 정답을 아는 질문을 여러 개 실행해요(LangChain과 LangGraph 7강).", 4))
d.save("sys_prompt", o, "system_prompt를 정하지 않으면 SDK는 자신이 Claude 에이전트라고 소개하는 한 줄만 보내요. 요청을 기록하는 프로그램을 Ollama 앞에 두고 실제로 보낸 글을 확인했어요. claude_code라는 프리셋을 쓰면 터미널의 Claude Code와 같은 긴 시스템 프롬프트를 보내요. 9쪽에서는 둘 다 틀렸어요. 그런데 여러 번 더 실행하면 양쪽 모두 맞힐 때도 있고 틀릴 때도 있어요. 그래서 한 번의 결과로 어느 설정이 낫다고 정하면 다음 날 반대 결과가 나올 수 있어요. LangChain과 LangGraph 7강에서 한 것처럼 정답을 아는 질문을 여러 개 실행해서 맞힌 비율로 비교해요.")

o = d.page("setting_sources", "2. 에이전트 실행하기", "setting_sources로 읽을 설정 파일을 정해요")
rows_ = [["None (정하지 않음)", "사용자, 프로젝트, 로컬 설정 모두", "서버에 있는 다른 설정까지 읽어요"],
         ['["project"]', "작업 폴더와 위쪽 폴더의 CLAUDE.md, 작업 폴더의 .claude/", "팀 규칙 파일을 함께 쓸 때 골라요"],
         ["[]", "위의 설정을 읽지 않아요. 관리자 정책과 자동 기억은 그래도 읽어요", "규칙을 모두 코드에 적을 때 골라요"]]
o.append(table(96, 220, 1728, [("setting_sources", 440), ("읽는 것", 760), ("알아 둘 것", 528)], rows_, fs=28, rowh=130,
               colors={(0, 0): ERR, (1, 0): RES, (2, 0): RULE}, mono_cols=(0,), attrs=STAGGER(1, 100)))
sy = 220 + table_h(rows_, 130) + 50
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{sy}px;width:1728px;height:150px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:3px solid {ERR};display:flex;flex-direction:column;justify-content:center;gap:8px">'
         + p(f"font-size:22px;font-weight:700;color:{ERR}", "저장소 안에서 실행했을 때")
         + p(f"font-size:28px;font-weight:700;color:{INK};word-break:keep-all", "가격을 물었는데 위쪽 폴더의 training/CLAUDE.md까지 읽고, 상관없는 인사만 하기도 해요.") + '</div>')
d.save("setting_sources", o, "setting_sources에는 에이전트가 읽을 설정 파일의 범위를 적어요. 정하지 않으면 터미널의 Claude Code처럼 모두 읽어요. 내 컴퓨터에서는 편하지만, 서버에서는 다른 사람이 만들어 둔 설정까지 읽게 돼요. project라고 적으면 작업 폴더와 그 위쪽 폴더의 CLAUDE.md를 읽어요. cwd만 정해서는 위쪽 폴더의 파일을 막지 못해요. 빈 리스트로 적으면 이 설정들을 읽지 않아요. 그래도 회사 관리자가 배포한 정책과, 에이전트가 이전 작업에서 스스로 저장한 자동 기억은 읽어요. 서버에서는 CLAUDE_CODE_DISABLE_AUTO_MEMORY를 1로 정해 자동 기억도 꺼요. 아래 상자는 저장소 안에서 custom_tool.py를 실행했을 때 나온 답이에요. 가격을 물었는데 긴 수업 규칙을 읽고 인사만 했어요.")

# =====================================================================================================================
# part 3: 내 도구
# =====================================================================================================================
CT = rd("custom_tool.py")
o = d.page("tool_code", "3. 내 함수를 도구로", "내 파이썬 함수를 에이전트의 도구로 연결해요")
c = Code(96, 200, 1728, block(CT, "@tool(", 'system_prompt="'), title="custom_tool.py (PRODUCT_SCHEMA는 생략)", lang="py", fs=21, sid="tool_code")
o.append(c.html())
o.append(c.band(1, c.find("@tool("), c.find('return {"content": [{"type": "text", "text": f"{product}'), TOOL))
o.append(c.tag(1, c.find("@tool("), "이름, 설명, 입력 스키마", TOOL))
o.append(c.band(2, c.find("shop = create_sdk_mcp_server"), c.find("shop = create_sdk_mcp_server"), TOOL))
o.append(c.mark(3, c.find("tools=[]"), "tools=[]", GRAY))
o.append(c.mark(3, c.find("mcp_servers="), 'mcp_servers={"shop": shop}', TOOL))
o.append(c.mark(4, c.find("allowed_tools="), '["mcp__shop__get_price"]', LIM))
o.append(caption(200 + c.h + 30, "도구 이름은 3강처럼 mcp__서버__도구예요. 서버를 따로 실행하지 않아도 돼요.", 5, size=28))
d.save("tool_code", o, "상품 가격을 알려 주는 get_price 함수를 도구로 만들어요. 함수 위에 @tool을 붙이고 도구 이름, 설명, 입력 형식을 적어요. 결과는 content 리스트에 넣어 반환하고, 상품이 없으면 is_error를 True로 적어 실패했다고 알려요. 그다음 create_sdk_mcp_server로 도구를 묶어요. MCP 과목에서는 서버를 따로 실행했는데, 여기에서는 같은 파이썬 프로그램 안에서 함수를 호출해요. 그래서 이미 연결해 둔 데이터베이스도 함수에서 바로 쓸 수 있어요. tools를 빈 리스트로 적어 파일을 읽거나 명령을 실행하는 기본 도구는 모두 뺐어요. 가격만 알려 주는 일에는 필요 없기 때문이에요.", part=("p3", "내 함수를 도구로"))

o = d.page("tool_run", "3. 내 함수를 도구로", "두 상품의 가격을 도구로 확인하고 답했어요")
t = Term(96, 200, 1728, [("cmd", "uv run custom_tool.py")] + run_rows("168-02"), fs=44, title="터미널 · ~/harness/src", sid="tool_run")
o.append(t.html())
o.append(t.rows_band(1, 1, 2, TOOL, 0.22))
o.append(t.tag(1, 1, "두 번을 함께 요청", TOOL))
o.append(t.rows_band(2, 3, 4, TOOL, 0.12))
o.append(t.mark(3, t.find("[답]"), "5000원", RES))
o.append(t.mark(3, t.find("[답]"), "4500원", RES))
o.append(caption(200 + t.h + 40, "금액은 도구 결과와 같아요. 문장에는 \"과\"라는 글자가 잘못 들어갔어요.", 4))
d.save("tool_run", o, "모델이 볼펜과 스프링노트의 가격을 한꺼번에 요청했어요. SDK가 get_price 함수를 두 번 호출했고, 모델은 결과를 읽고 답했어요. 두 금액은 도구 결과와 같아요. 그런데 스프링노트 뒤에 과라는 글자가 잘못 들어갔어요. 작은 모델은 숫자를 맞게 쓰고도 이렇게 글자를 틀릴 때가 있어요. 고객에게 보여 줄 가격이라면 도구가 반환한 값을 화면에 직접 표시하는 편이 안전해요. 주고받기 3번은 도구 결과 두 개에 1을 더한 값이에요. 모델은 도구를 고를 때와 답을 쓸 때, 모두 두 번 호출됐어요." + RUNN)

o = d.page("tool_ask", "3. 내 함수를 도구로", "작은 모델에는 쓸 도구를 분명히 적어요")
tall = lambda b: b.replace("box-sizing:border-box;", "box-sizing:border-box;min-height:214px;", 1)  # noqa: E731  same height, so the two columns line up
items = [bubble_flow("상품 두 개의 이름만 적고 가격을 알려 달라고 했어요.", who="도구 이름이 없는 질문", color=USER, order=1, fs=38),
         bubble_flow("도구를 쓰지 않고 어떤 상품인지 되물었어요.", who="모델의 답", color=ERR, order=1, fs=38)]
o.append(stack(96, 220, 820, [tall(b) for b in items], 40))
items2 = [bubble_flow("get_price 도구로 볼펜과 스프링노트 가격을 확인해서 알려 주세요.", who="도구 이름을 적은 질문", color=USER, order=2, fs=38),
          bubble_flow(O("168-02").split("\n")[-2].split("] ", 1)[1], who="모델의 답 · get_price를 두 번 사용", color=RES, order=2, fs=38)]
o.append(stack(1004, 220, 820, [tall(b) for b in items2], 40))
o.append(caption(740, "도구 이름과 할 일을 질문이나 시스템 프롬프트에 적어요.", 3))
d.save("tool_ask", o, "왼쪽에서는 상품 두 개의 가격을 알려 달라고만 했어요. 상품 이름을 분명히 적었는데도 모델이 도구를 쓰지 않고 어떤 상품을 원하는지 되물었어요. 오른쪽처럼 get_price 도구로 확인해 달라고 적었더니 도구를 두 번 쓰고 답했어요. 고객에게 도구 이름까지 적어 달라고 할 수는 없으니, 서비스에서는 시스템 프롬프트에 가격은 get_price로 확인한다고 적어요. 왼쪽 말풍선은 실제 대화를 짧게 요약한 글이에요.")

# =====================================================================================================================
# part 4: 코드 훅
# =====================================================================================================================
CH = rd("code_hook.py")
o = d.page("hook_fn", "4. 함수 훅", "막을 명령이면 훅 함수가 deny를 반환해요")
FN = "\n".join(l for l in block(CH, "async def block_rm", "return {}").split("\n") if '"""' not in l)
OPT = "options = ClaudeAgentOptions(\n    ...,\n" + "\n".join(l for l in block(CH, "options = ClaudeAgentOptions(", "hooks=").split("\n") if l.strip().startswith(("tools=", "allowed_tools=", "hooks="))) + "\n)"
c = Code(96, 200, 1728, FN + "\n\n" + OPT, title="code_hook.py", lang="py", fs=22, sid="hook_fn")
o.append(c.html())
o.append(c.lsp(1, c.find('command = input_data'), 2))
o.append(c.lsp(2, c.find('"permissionDecision"'), 2, LIM))
o.append(c.lsp(3, c.find("hooks="), 1, LIM))
o.append(lspot_off(4))
o.append(c.mark(4, c.find('"permissionDecision"'), '"deny"', ERR))
o.append(c.mark(4, c.find("allowed_tools="), '["Bash(rm *)"]', LIM))
o.append(c.tag(4, c.find("allowed_tools="), "rm은 묻지 않고 실행하게 허용", LIM))
d.save("hook_fn", o, "3강에서 만든 block_rm.py를 함수로 옮겼어요. 스크립트는 표준 입력으로 JSON을 받았는데, 함수는 같은 내용을 input_data라는 딕셔너리로 받아요. 명령에 rm -rf가 있으면 permissionDecision에 deny를 적은 딕셔너리를 반환해요. 이유에 적은 글은 모델에게 전달돼요. 막을 명령이 아니면 빈 딕셔너리를 반환해요. 딕셔너리의 모양이 다르면 막지 못해요. 3강의 스크립트처럼 숫자 2를 반환하거나, hookSpecificOutput 없이 permissionDecision만 반환하면 명령이 그대로 실행돼요. 아래의 allowed_tools에는 일부러 rm을 허용해 뒀어요. 허용한 명령도 훅에서 막히는지 보려는 거예요. 화면에서는 함수 설명과 옵션 일부를 뺐어요.", part=("p4", "함수 훅"))

o = d.page("hook_run", "4. 함수 훅", "rm을 허용했는데도 훅이 먼저 막았어요")
t = Term(96, 200, 1728, [("cmd", "uv run code_hook.py")] + soft(run_rows("168-03"), 27), fs=27, title="터미널 · ~/harness/src", sid="hook_run")
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Bash"), "'rm -rf build'", TOOL))
o.append(t.mark(2, t.find("(훅이 막음"), "(훅이 막음: rm -rf build)", LIM))
o.append(t.tag(2, t.find("(훅이 막음"), "훅 함수의 print", LIM))
o.append(t.box(3, t.find("hook error"), "rm -rf는 쓰지 않아요.", ERR))
i_e = t.find("탐색해 보겠습니다")
o.append(t.mark(3, i_e, "탐색해 보겠습니다.", AG))
o.append(t.tag(3, i_e, "말만 하고 여기서 끝났어요", AG))
i_b = [i for i, r in enumerate(t.rows) if r[1] == "build"][0]
o.append(t.mark(4, i_b, "build", RES))
o.append(t.tag(4, i_b, "그대로 있어요", RES))
d.save("hook_run", o, "모델이 rm -rf build를 요청했고 훅 함수가 막았어요. 들여 쓴 줄은 훅 함수 안의 print가 출력한 글이에요. rm은 묻지 않고 실행하게 허용했지만, 훅이 먼저 확인하기 때문에 실행되지 않았어요. 마지막 ls를 보면 build가 그대로 있어요. 모델의 답도 읽어 볼게요. build 폴더 안을 확인해서 알려 주겠다고 쓰고는 아무것도 하지 않고 끝났어요. 하겠다고 쓴 일을 정말 했는지는 도구 기록과 파일을 봐야 알 수 있어요.")

o = d.page("hook_compare", "4. 함수 훅", "스크립트 훅과 함수 훅 비교")
rows_ = [["적는 곳", "settings.json과 스크립트 파일", "ClaudeAgentOptions의 hooks와 함수"],
         ["입력", "표준 입력으로 받는 JSON", "input_data 딕셔너리"],
         ["막는 방법", "종료 코드 2와 표준 오류에 적은 이유", '"permissionDecision": "deny"와 이유'],
         ["알맞은 일", "팀원 모두가 지킬 규칙", "요청한 직원의 권한 확인, 막은 기록 저장"]]
o.append(table(96, 220, 1728, [("", 340), ("3강 스크립트 훅", 680), ("4강 함수 훅", 708)], rows_, fs=28, rowh=120,
               colors={(2, 1): LIM, (2, 2): LIM}, attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 120) + 50, "둘 다 도구를 실행하기 직전에 확인해요. 모델이 규칙을 따르지 않아도 막아요.", 2))
d.save("hook_compare", o, "두 방법 모두 도구를 실행하기 직전에 확인해요. 스크립트 훅은 settings.json에 적어서, 이 폴더에서 Claude Code를 쓰는 팀원 모두에게 적용돼요. 팀의 공통 규칙에 알맞아요. 함수 훅은 내 프로그램 안에서 실행되니 데이터베이스를 조회해 요청한 직원의 권한을 확인하거나, 막은 명령을 로그에 남기기 쉬워요. 대신 이 프로그램으로 실행한 에이전트에만 적용돼요. 팀원이 터미널에서 실행하는 Claude Code까지 막으려면 스크립트 훅도 함께 둬요.")

# =====================================================================================================================
# part 5: 사람 승인
# =====================================================================================================================
AP = rd("approve.py")
o = d.page("approve_code", "5. 사람 승인", "허용하지 않은 도구를 쓸지 승인 함수에서 정해요")
code_ = block(AP, "APPROVED =", 'return PermissionResultDeny') + "\n\n" + block(AP, "options = ClaudeAgentOptions(", "can_use_tool=") + "\n)"
c = Code(96, 200, 1728, code_, title="approve.py", lang="py", fs=20, sid="approve_code")
o.append(c.html())
o.append(c.mark(1, c.find("APPROVED ="), '{"Bash": ["uv run main.py"]}', RES))
o.append(c.band(2, c.find("return PermissionResultAllow"), c.find("return PermissionResultAllow"), RES))
o.append(c.band(2, c.find("return PermissionResultDeny"), c.find("return PermissionResultDeny"), ERR))
o.append(c.mark(3, c.find("can_use_tool="), "can_use_tool=ask_admin", LIM))
o.append(why("훅은 정해 둔 명령만 막으니, 그때그때 판단할 일은 사람에게 물어요", 4))
d.save("approve_code", o, "can_use_tool에는 도구를 쓰게 할지 결정하는 함수를 넣어요. 모델이 미리 허용하지 않은 도구를 쓰려고 하면 SDK가 이 함수를 호출해요. PermissionResultAllow를 반환하면 도구가 실행되고, PermissionResultDeny를 반환하면 실행하지 않고 message를 모델에게 전달해요. 실제 서비스라면 이 함수에서 관리자에게 승인 버튼을 보내고 답을 기다려요. 연습에서는 사람 대신 APPROVED 목록을 확인해요. 명령 전체가 목록의 글과 똑같을 때만 승인하니, 뒤에 다른 명령을 붙이면 거절돼요. 질문을 보내는 방법도 조금 달라요. 문자열로 넘기지 않고 메시지를 내보내는 함수를 넘기는데, 화면에서는 뺐어요. 실습 4번에서 볼게요.", part=("p5", "사람 승인"))

o = d.page("approve_run", "5. 사람 승인", "합계 계산은 승인하고 폴더 삭제는 거절했어요")
t = Term(96, 200, 1728, [("cmd", "uv run approve.py")] + run_rows("168-04"), fs=25, title="터미널 · ~/harness/src", sid="approve_run", lh=1.36)
o.append(t.html())
o.append(t.mark(1, t.find("(승인"), "(승인: Bash uv run main.py)", RES))
o.append(t.mark(1, t.find("[답] 13,000원"), "13,000원", RES))
o.append(t.mark(2, t.find("(거절"), "(거절: Bash rm -rf build)", ERR))
o.append(t.mark(3, t.find("관리자가 허락하지"), "관리자가 허락하지 않은 명령이에요.", ERR))
i_b = [i for i, r in enumerate(t.rows) if r[1] == "build"][0]
o.append(t.mark(4, i_b, "build", RES))
o.append(t.tag(4, i_b, "그대로 있어요", RES))
d.save("approve_run", o, "두 가지를 차례로 부탁했어요. 첫 번째 부탁에서는 모델이 uv run main.py를 요청했고, 목록에 있는 명령이라 승인됐어요. 명령을 실제로 실행했으니 합계도 13,000원으로 맞아요. 9쪽에서는 같은 파일을 읽기만 하고 틀렸어요. 두 번째 부탁에서는 rm -rf build를 요청했다가 거절됐어요. 모델은 거절한 이유를 받아 관리자의 허락이 필요하다고 답했고, 마지막 ls에 build가 그대로 있어요. 도구 줄의 description은 모델이 명령과 함께 적은 설명이에요.")

o = d.page("approve_skip", "5. 사람 승인", "읽기 명령은 승인 함수를 거치지 않아요")
LANES = [("allowed_tools에 적은 도구", "묻지 않고 실행", RES, 240), ("읽기만 하는 명령 (ls -la, cat main.py)", "묻지 않고 실행", RES, 400), ("그 밖의 도구 (rm -rf build …)", "can_use_tool 함수가 결정", LIM, 560)]
for k, (a_, b_, cc, y) in enumerate(LANES):
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:820px;font-size:32px;font-weight:700;color:{INK};word-break:keep-all", e(a_), rise(1 + k)))
    o.append(arrow(940, y + 24, 1060, y + 24, cc, 1 + k, 5, 16))
    o.append(p(f"position:absolute;left:1080px;top:{y}px;font-size:32px;font-weight:700;color:{cc};white-space:nowrap", e(b_), rise(1 + k)))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:720px;width:1728px;height:150px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:3px solid {ERR};display:flex;flex-direction:column;justify-content:center;gap:8px">'
         + p(f"font-size:22px;font-weight:700;color:{ERR}", "승인 없이 실행된 예")
         + p(f"font-size:28px;font-weight:700;color:{INK};word-break:keep-all", "ls -la와 cat main.py가 승인 없이 실행됐어요. 모델은 ls -la의 \"total 20\"을 읽고 합계가 20원이라고 답했어요.") + '</div>')
d.save("approve_skip", o, "승인 함수는 일부 도구에만 호출돼요. allowed_tools에 적은 도구는 바로 실행돼요. ls나 cat처럼 읽기만 하는 명령도 Claude Code가 묻지 않고 실행해요. 그 밖의 도구를 쓰려고 할 때만 승인 함수가 호출돼요. 그래서 승인 함수에 기록을 남기는 코드를 넣어도 모든 명령이 기록되지는 않아요. 비밀번호가 적힌 파일처럼 읽으면 안 되는 것은 훅이나 3강의 deny로 막아요. Bash가 필요 없는 일이라면 tools에서 빼요. 아래 상자에서는 모델이 ls가 출력한 디스크 사용량을 주문 합계로 읽었어요. 읽기 명령만 썼으니 승인 함수는 한 번도 호출되지 않았어요.")

# =====================================================================================================================
# part 6: 실제 상황
# =====================================================================================================================
o = d.page("bot", "6. 서비스에 넣기", "바로 막을 일과 사람에게 물을 일을 나눠요")
BN = [("직원 메시지", USER, "build 폴더 정리해 줘", 96, 300), ("내 서버", AG, "query(prompt, options)", 520, 300), ("에이전트", AG, "rm -rf build 요청", 944, 300)]
for k, (h_, cc, s_, x, y) in enumerate(BN):
    o.append(nbox(x, y, 380, 150, h_, cc, s_, order=1, fs=32, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 388, y + 75, x + 416, y + 75, GRAY, 1, 5, 14))
o.append(arrow(1332, 375, 1360, 375, LIM, 2, 5, 14))
o.append(nbox(1368, 300, 456, 150, "훅 함수", LIM, "rm -rf면 막고 기록", order=2, fs=32, mono=False))
o.append(arrow(1596, 458, 1596, 566, LIM, 3, 5, 16))
o.append(nbox(1368, 574, 456, 150, "can_use_tool", LIM, "팀장에게 승인 버튼 보내기", order=3, fs=32))
o.append(arrow(1360, 649, 1332, 649, RES, 4, 5, 14))
o.append(nbox(520, 574, 804, 150, "승인 / 거절", RES, "결정을 모델에게 전달", order=4, fs=32, mono=False))
o.append(caption(820, "정한 시간 안에 팀장이 답하지 않으면 거절해요. 예약 실행은 물어볼 사람이 없으니 바로 거절해요.", 5))
d.save("bot", o, "사내 메신저 봇에 오늘 만든 함수를 넣은 그림이에요. 직원이 build 폴더를 정리해 달라고 하면 서버가 query로 에이전트를 실행해요. 에이전트가 명령을 요청하면 훅 함수가 먼저 확인해요. 절대 실행하면 안 되는 명령은 여기에서 막고 기록해요. 그림의 rm -rf는 여기에서 끝나요. 환불처럼 상황에 따라 판단할 일은 승인 함수로 보내고, 팀장이 버튼을 누를 때까지 기다려요. 팀장이 휴가라면 계속 기다리게 되니, 기다릴 시간을 정하고 넘으면 거절해요. 밤에 예약 실행하는 작업에는 물어볼 사람이 없어요. 이때는 permission_mode를 dontAsk로 정해서, 허용하지 않은 도구를 묻지 않고 거절하게 해요.", part=("p6", "서비스에 넣기"))

o = d.page("checklist", "6. 서비스에 넣기", "서비스에 넣기 전에 정할 옵션 여섯 가지")
rows_ = [["cwd", "에이전트가 일할 폴더", "저장소 안이면 위쪽 폴더의 CLAUDE.md도 읽어요"],
         ["setting_sources", '["project"]나 []', "정하지 않으면 사용자 설정까지 읽어요"],
         ["tools", "필요한 도구만", "도구 설명도 매번 모델에 보내요 (2강)"],
         ["allowed_tools", "묻지 않고 실행할 명령", "Bash(rm *)이면 rm 명령이 모두 실행돼요"],
         ["hooks", "항상 막을 명령, 기록", "allowed_tools보다 먼저 확인해요"],
         ["can_use_tool", "사람이 판단할 일", "읽기 명령에는 호출되지 않아요"]]
o.append(table(96, 210, 1728, [("옵션", 400), ("정할 것", 560), ("이유", 768)], rows_, fs=28, rowh=100,
               colors={(0, 0): RULE, (1, 0): RULE, (2, 0): TOOL, (3, 0): LIM, (4, 0): LIM, (5, 0): LIM}, mono_cols=(0,), attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 100) + 40, "예약 실행에는 max_turns와 max_budget_usd로 한도를 정하고, 실행 기록을 남겨요.", 2))
d.save("checklist", o, "서비스에 넣기 전에 이 여섯 가지를 정해요. 작업 폴더는 저장소 밖에 두고, 읽을 설정의 범위를 적어요. 도구는 필요한 것만 남겨요. allowed_tools에는 명령을 좁게 적어요. Bash(rm *)라고 적으면 rm으로 시작하는 명령은 모두 묻지 않고 실행돼요. 항상 막을 명령은 훅에, 사람이 판단할 일은 승인 함수에 둬요. 정해진 시간에 실행하는 작업이라면 한도도 필요해요. max_turns는 주고받는 횟수를, max_budget_usd는 예상 비용을 제한해요. 오늘은 실행해 보지 않지만, 정하지 않으면 모델이 끝낼 때까지 계속 실행돼요. 이 강의의 합계처럼 명령 하나로 끝나는 일이라면 에이전트 없이 그 명령만 실행하는 편이 더 정확하고 빨라요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["질문과 상관없는 인사를 해요", "위쪽 폴더의 긴 CLAUDE.md까지 읽었어요", "저장소 밖에 복사해요. 규칙 파일이 필요 없으면 setting_sources=[]로 정해요"],
           ["CLAUDE.md의 규칙을 하나도 안 지켜요", "setting_sources=[]이거나 cwd가 다른 폴더예요", "cwd와 setting_sources=[\"project\"]를 확인해요"],
           ["도구를 쓰지 않고 되물어요", "쓸 도구가 질문에 없거나 값의 설명이 없어요", "값의 설명과 쓸 도구를 분명히 적어요"],
           ["승인 함수가 호출되지 않아요", "읽기 명령이거나 allowed_tools에 있는 도구예요", "모든 호출을 확인하려면 훅을 써요"],
           ["ANTHROPIC_API_KEY가 없다는 오류", "환경 변수를 설정하지 않은 터미널이에요", "2강의 export 세 줄을 다시 실행해요"]],
          "실습하다 막히면 왼쪽에서 증상을 찾아보세요. 첫 줄은 11쪽에서 본 문제예요. cwd만 정해서는 위쪽 폴더의 CLAUDE.md를 막지 못하니 폴더를 저장소 밖으로 옮겨요. 둘째 줄에서 설정을 제대로 읽었더라도 모델이 규칙을 따르지 않을 때가 있으니, 꼭 막을 일은 훅에 둬요. 승인 함수가 호출되지 않는 것은 대부분 정상이에요. 읽기 명령과 미리 허용한 도구는 묻지 않고 실행돼요. 마지막 줄은 새 터미널을 열었을 때 자주 나와요.",
          cols=(("메시지·증상", 480), ("원인", 610), ("해결", 638)), fs=26, rowh=120)
d.recap([("에이전트를 실행할 때", "query()", "async for m in query(prompt=…, options=…)", AG),
         ("작업 폴더와 도구를 정할 때", "ClaudeAgentOptions", "model=, cwd=, setting_sources=, tools=", RULE),
         ("내 함수를 도구로 연결할 때", "@tool", 'create_sdk_mcp_server("shop", tools=[…])', TOOL),
         ("항상 막을 명령이 있을 때", "HookMatcher", '"permissionDecision": "deny"', LIM),
         ("사람이 판단할 일일 때", "can_use_tool", "PermissionResultAllow() / Deny(message=…)", LIM),
         ("터미널과 같은 프롬프트를 쓸 때", "preset", '{"type": "preset", "preset": "claude_code"}', AG)],
        "다음 강의에서는 파일을 많이 읽는 일을 서브에이전트에게 맡기고, 토큰과 권한을 비교해요.",
        "오늘 쓴 코드를 언제 쓰는지 다시 볼게요. 에이전트는 query로 실행하고, 메시지는 async for로 받아요. 작업 폴더와 도구는 ClaudeAgentOptions에 적어요. 항상 막을 명령은 훅 함수에서 deny로 막고, 사람이 판단할 일은 can_use_tool로 보내요. 59000원이라는 틀린 답도 오류 없이 나왔으니, 답만 저장하지 말고 필요한 도구를 실제로 썼는지 확인하세요. 다음 강의에서는 읽을 파일이 많을 때 다른 에이전트에게 일을 맡겨요.")
d.cheatsheet("Claude Agent SDK 옵션과 함수",
             ("옵션", RULE, [("model=", "사용할 모델의 이름"), ("cwd=", "에이전트가 일할 폴더"), ("setting_sources=", 'None, ["project"], []'),
                            ("tools= / allowed_tools=", "쓸 도구, 묻지 않고 실행할 도구"), ("mcp_servers=", '{"shop": shop}'), ("hooks= / can_use_tool=", "훅 함수, 승인 함수")]),
             ("함수와 메시지", LIM, [("@tool(이름, 설명, 스키마)", "함수를 도구로 만들기"), ("create_sdk_mcp_server", "만든 도구 묶기"), ("HookMatcher(matcher=)", "훅으로 확인할 도구"),
                                  ("permissionDecision", '"deny"면 막고 이유를 전달'), ("PermissionResultDeny", "승인 함수에서 거절하기"), ("ResultMessage", "마지막 답과 주고받은 횟수")]),
             "왼쪽은 ClaudeAgentOptions에 적는 옵션이고, 오른쪽은 오늘 쓴 함수와 메시지예요. tools와 allowed_tools를 헷갈리기 쉬워요. tools는 에이전트가 쓸 수 있는 기본 도구이고, allowed_tools는 그중에서 묻지 않고 실행할 도구예요. 오른쪽의 permissionDecision은 훅 함수에서, PermissionResultDeny는 승인 함수에서 거절할 때 써요.", kw=(350, 360))

PARTS = [("Lightbulb", USER, "터미널에서 프로그램으로", "why_code", "map"), ("Code", AG, "에이전트 실행하기", "setup", "setting_sources"), ("Tool", TOOL, "내 함수를 도구로", "tool_code", "tool_ask"),
         ("Lock", LIM, "함수 훅", "hook_fn", "hook_compare"), ("Key", LIM, "사람 승인", "approve_code", "approve_skip"), ("Star", RES, "서비스에 넣기", "bot", "checklist")]
WANT = ["cover", "toc", "why_code", "sdk_inside", "map", "setup", "hello_code", "show_py", "hello_run", "sys_prompt", "setting_sources", "tool_code", "tool_run", "tool_ask",
        "hook_fn", "hook_run", "hook_compare", "approve_code", "approve_run", "approve_skip", "bot", "checklist", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 터미널에서 하던 일을 프로그램으로 옮길 때 무엇을 더 정해야 하는지 봐요. 2파트에서 에이전트를 실행하고, 오류 없이 나온 틀린 답을 확인해요. 3파트에서는 가격을 알려 주는 함수를 도구로 연결해요. 4파트에서는 위험한 명령을 막는 훅 함수를, 5파트에서는 사람의 승인을 받는 함수를 만들어요. 6파트에서 어떤 일을 막고 어떤 일을 물을지 나누고, 서비스에 넣기 전에 정할 옵션을 확인해요.")
