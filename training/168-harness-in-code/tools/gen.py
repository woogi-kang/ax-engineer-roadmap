"""Generates every slide of "하네스를 코드로" (AI 에이전트와 하네스 4강) and slides/deck.json.

Story: 2·3강 built the harness out of files (CLAUDE.md, settings.json, a hook script). To put an agent inside our own
service the same things must be set in Python. Part 1 says why, shows that claude-agent-sdk runs the Claude Code it
carries (so the three environment variables still send it to Ollama), and maps every command-line option to
ClaudeAgentOptions. Part 2 starts an agent with query(): the same request under the SDK's one-line system prompt and
under the claude_code preset (one read main.py and did the sum in its head, the other said the file did not exist),
and setting_sources. Part 3 turns get_price into an in-process tool (@tool, create_sdk_mcp_server). Part 4 moves the
rm -rf hook into a function that returns permissionDecision deny. Part 5 is can_use_tool: uv run main.py approved,
rm -rf build refused, and read-only commands that never reach the function. Part 6 puts it in a team bot.

Every terminal line is real: tools/gen_responses.py (168-01..04) ran claude-agent-sdk 0.2.200 (Claude Code 2.1.353
inside) against Ollama 0.40.25 with qwen3-4b-32k, an empty HOME, no account and no API key. The re-asked tool question,
the in-repo greeting and "합계는 20원" come from the README's notes on the same day's runs. No new agent runs were
made for the deck.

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
RUNN = " 출력은 claude-agent-sdk 0.2.200(안에 든 Claude Code 2.1.353)과 Ollama 0.40.25의 qwen3-4b-32k로, 계정과 API 키 없이 실제로 받은 결과예요. 작은 모델은 실행마다 다르게 움직여서 여러분 화면은 다를 수 있어요."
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
            rows += out_rows(l, "ai")
    return rows


# =====================================================================================================================
# cover
# =====================================================================================================================
DK = "#252C3A"
lines = [("ClaudeAgentOptions(", "#DCE6FF"), ('  model="qwen3-4b-32k",', lt(AG)), ('  tools=["Bash"],', lt(TOOL)), ("  hooks={…},", lt(LIM)), ("  can_use_tool=ask_admin,", lt(LIM)), (")", "#DCE6FF")]
art = [f'<div{rise(1)} style="position:absolute;left:1100px;top:240px;width:660px;height:{len(lines) * 45 + 40}px;border-radius:14px;background:{DK}"></div>']
art += [p(f"position:absolute;left:1130px;top:{260 + k * 45}px;font-family:{MONO};font-size:28px;line-height:1.6;color:{c};white-space:pre", e(t), (fade(2) if 2 <= k <= 4 else rise(1)))
        for k, (t, c) in enumerate(lines)]
d.cover(["하네스를", "코드로"], ["규칙, 도구, 훅, 승인을", "파이썬 옵션 하나에 담아요"], art,
        "2강과 3강에서는 하네스를 파일로 만들었어요. CLAUDE.md, settings.json, 훅 스크립트였죠. 그런데 내 서비스 안에 에이전트를 넣으려면 같은 것을 파이썬 코드로 정해야 해요. 오늘은 Claude Agent SDK로 에이전트를 띄우고, 내 함수를 도구로 붙이고, 훅과 사람 승인을 파이썬 함수로 만들어요. 오른쪽이 오늘 만들 옵션의 모양이에요. 2강처럼 Anthropic 계정 없이 내 컴퓨터의 모델로 돌려요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("why_code", "1. 들어가기", "내 서비스 안에 에이전트를 넣으려면 하네스를 코드로 정해요")
o.append(p(f"position:absolute;left:96px;top:226px;font-size:28px;font-weight:900;color:{RULE}", "2·3강: 사람이 터미널에서", fade(1)))
o.append(nbox(96, 290, 380, 140, "개발자", USER, "claude -p …", order=1, fs=32, mono=False))
o.append(arrow(484, 360, 592, 360, GRAY, 1, 5, 16))
o.append(nbox(600, 290, 420, 140, "Claude Code", AG, "명령줄 프로그램", order=1, fs=32, mono=False))
o.append(arrow(1028, 360, 1136, 360, RULE, 1, 5, 16))
o.append(nbox(1144, 290, 680, 140, "CLAUDE.md, settings.json", RULE, "훅 스크립트, .mcp.json", order=1, fs=30))
o.append(p(f"position:absolute;left:96px;top:536px;font-size:28px;font-weight:900;color:{LIM}", "4강: 내 서비스가 코드로", fade(2)))
o.append(nbox(96, 600, 380, 140, "고객, 직원", USER, "웹, 사내 메신저", order=2, fs=32, mono=False))
o.append(arrow(484, 670, 592, 670, GRAY, 2, 5, 16))
o.append(nbox(600, 600, 420, 140, "내 파이썬 서버", AG, "query(…)", order=2, fs=32, mono=False))
o.append(arrow(1028, 670, 1136, 670, LIM, 2, 5, 16))
o.append(nbox(1144, 600, 680, 140, "ClaudeAgentOptions", LIM, "도구 함수, 훅 함수, 승인 함수", order=2, fs=30))
o.append(caption(820, "터미널을 여는 사람이 없으니, 승인을 물을 자리와 막을 조건을 코드에 둬요.", 3))
d.save("why_code", o, "2강과 3강에서는 개발자가 터미널에서 claude를 실행했어요. 하네스는 폴더 안의 파일이었고요. 이번에는 고객이나 직원이 웹이나 사내 메신저로 부탁하면, 내 파이썬 서버가 에이전트를 실행하는 상황이에요. 터미널을 여는 사람이 없으니 권한을 물어볼 창도 없어요. 그래서 규칙, 도구, 막을 조건, 승인을 물을 자리를 모두 코드로 정해야 해요. 그 도구가 Claude Agent SDK이고, 설정은 ClaudeAgentOptions 한 곳에 모여요.", part=("p1", "들어가기"))

o = d.page("sdk_inside", "1. 들어가기", "SDK는 안에 든 Claude Code를 실행해요")
NODES = [("hello_sdk.py", USER, "query(…)", 96, 320), ("claude-agent-sdk", AG, "0.2.200", 556, 320), ("Claude Code", AG, "2.1.353, SDK 안에 들어 있어요", 1016, 320)]
for k, (h_, cc, s_, x, w) in enumerate(NODES):
    o.append(nbox(x, 300, 400, 150, h_, cc, s_, order=1, fs=32, mono=k < 2, attrs=DELAY(k * 100)))
    if k < 2:
        o.append(arrow(x + 408, 375, x + 452, 375, GRAY, 1, 5, 14))
o.append(arrow(1424, 375, 1468, 375, AG, 2, 5, 14))
o.append(nbox(1476, 300, 348, 150, "Ollama", AG, "qwen3-4b-32k", order=2, fs=32, mono=False))
c = Code(96, 560, 1728, "export ANTHROPIC_BASE_URL=http://localhost:11434\nexport ANTHROPIC_AUTH_TOKEN=ollama\nexport ANTHROPIC_API_KEY=\"\"", title="2강 환경 변수 셋, 켜 둔 터미널에서 실행해요", lang="sh", fs=36, sid="sdk_inside")
o.append(f'<div{rise(2)}>' + c.html() + '</div>')
o.append(c.mark(3, 0, "http://localhost:11434", AG))
o.append(c.tag(3, 0, "그래서 SDK도 키 없이 Ollama로 가요", AG))
d.save("sdk_inside", o, "Claude Agent SDK는 Claude Code를 파이썬에서 부르는 도구예요. 0.2.200 판은 안에 Claude Code 2.1.353을 넣어 두고, 우리가 query를 부르면 그 Claude Code를 실행해요. 그래서 2강에서 정한 환경 변수 셋이 그대로 통해요. ANTHROPIC_BASE_URL을 Ollama 주소로 켜 둔 터미널에서 실행하면 SDK도 키 없이 내 컴퓨터의 모델로 가요. 2·3강의 Claude Code와 같은 프로그램이 돌아서, 오늘 볼 행동도 앞 강의와 많이 닮았어요.")

rows_ = [["--model qwen3-4b-32k", 'model="qwen3-4b-32k"'], ["--tools Read,Bash", 'tools=["Read", "Bash"]'], ['--allowedTools "Bash(uv run main.py)"', 'allowed_tools=["Bash(uv run main.py)"]'],
         ["프로젝트 폴더에서 실행", 'cwd="../project"'], ["CLAUDE.md(위 폴더까지), .claude/ 읽기", 'setting_sources=["project"]'], [".mcp.json", "mcp_servers={...}"],
         ["settings.json의 hooks + 스크립트", 'hooks={"PreToolUse": [HookMatcher(...)]}'], ["권한 묻기 창", "can_use_tool=함수"]]
o = d.page("map", "1. 들어가기", "2·3강의 옵션과 파일이 ClaudeAgentOptions 한 곳에 모여요")
o.append(table(96, 200, 1728, [("2·3강 (파일, 명령줄)", 720), ("4강 (ClaudeAgentOptions)", 1008)], rows_, fs=26, rowh=80,
               colors={(i, 1): (LIM if i >= 6 else TOOL if i in (1, 2, 5) else RULE if i in (3, 4) else AG) for i in range(8)}, mono_cols=(0, 1), attrs=STAGGER(1, 70)))
o.append(caption(200 + table_h(rows_, 80) + 36, "오늘 예제 네 개가 이 표를 차례로 채워요.", 2))
d.save("map", o, "2강과 3강에서 쓴 명령줄 옵션과 파일이 ClaudeAgentOptions의 어느 칸이 되는지 한 표로 모았어요. --model은 model, --tools는 tools, --allowedTools는 allowed_tools예요. 프로젝트 폴더에서 실행하던 것은 cwd, CLAUDE.md와 .claude 폴더를 읽는 것은 setting_sources로 정해요. .mcp.json은 mcp_servers, settings.json의 훅은 hooks에 파이썬 함수로, 권한을 묻던 창은 can_use_tool 함수가 돼요. 오늘 예제 네 개가 이 표를 위에서부터 차례로 채워요.")

# =====================================================================================================================
# part 2: 띄우기
# =====================================================================================================================
o = d.page("setup", "2. 띄우기", "src와 project를 레포 밖에 나란히 두고 SDK를 설치해요")
c = Code(96, 200, 1728, "mkdir -p ~/harness && cp -r src project ~/harness/\ncd ~/harness/project && mkdir build && echo \"임시 파일\" > build/out.txt\ncd ~/harness/src\nuv init --bare && uv add claude-agent-sdk",
         title="터미널에서", lang="sh", fs=30, sid="setup")
o.append(c.html())
o.append(c.mark(1, 3, "uv add claude-agent-sdk", AG))
tr = Code(96, 200 + c.h + 24, 1728, "harness/\n├── src/         예제, 여기서 실행\n│   └── show.py\n└── project/     에이전트가 일하는 폴더\n    ├── CLAUDE.md\n    ├── main.py\n    └── build/", title="폴더", lang="txt", fs=25, sid="setup")
o.append(f'<div{rise(2)}>' + tr.html() + '</div>')
o.append(tr.band(2, 3, 3, RULE))
o.append(caption(200 + c.h + 24 + tr.h + 28, "예제는 src에서 실행하고, 에이전트는 cwd=\"../project\"에서 일해요.", 3))
o.append(why("레포 안에서 돌리면 위 폴더의 긴 CLAUDE.md까지 대화 창에 들어가요", 4))
d.save("setup", o, "이 강의 폴더의 src와 project를 레포 밖, 예를 들어 홈 폴더의 harness 아래에 나란히 복사해요. project에는 지워도 되는 build 폴더를 만들어요. 그리고 src에서 uv로 claude-agent-sdk를 설치해요. 예제는 src에서 실행하고, 에이전트는 옵션의 cwd로 옆의 project 폴더에서 일해요. 레포 밖으로 꺼내는 데는 까닭이 있어요. 2강 마지막에 본 것처럼 Claude Code는 위쪽 폴더의 CLAUDE.md도 읽어서, 레포 안에서 돌리면 아주 긴 수업 규칙 파일까지 대화 창에 들어가요. project의 CLAUDE.md는 3강과 같은 세 줄인데 금액 예시 숫자는 뺐어요.", part=("p2", "띄우기"))

HELLO = rd("hello_sdk.py")
o = d.page("hello_code", "2. 띄우기", "query()에 질문과 ClaudeAgentOptions를 넘기면 메시지가 흘러나와요")
c = Code(96, 200, 1728, block(HELLO, "async def main", "show(message)"), title="hello_sdk.py", lang="py", fs=27, sid="hello_code")
o.append(c.html())
for k, (needle, col) in enumerate((("system_prompt=", AG), ("cwd=", RULE), ("setting_sources=", RULE), ("tools=", TOOL), ("allowed_tools=", LIM))):
    i = c.find(needle)
    o.append(c.band(1 if k < 1 else 2 if k < 3 else 3, i, i, col))
o.append(c.lsp(4, c.find("async for message"), 2))
o.append(c.tag(4, c.find("show(message)"), "메시지가 올 때마다 한 번씩 돌아요", AG))
o.append(lspot_off(5))
d.save("hello_code", o, "hello_sdk.py는 2강 첫 실습의 부탁을 SDK로 해요. ClaudeAgentOptions에 모델 이름, 시스템 프롬프트, 일할 폴더 cwd, 읽을 설정 setting_sources, 쓸 도구 tools, 묻지 않고 실행할 명령 allowed_tools를 적어요. 주석이 각 줄의 뜻이에요. 그리고 query에 질문과 옵션을 넘기면, 에이전트가 일하는 동안 메시지가 하나씩 흘러나와요. async for는 메시지가 올 때마다 한 번씩 도는 for예요. 다음 메시지가 올 때까지 기다렸다가 이어서 돌아요. README 1절의 stream.py로 에이전트 없이 먼저 볼 수 있어요. 받은 메시지는 show 함수로 찍어요. 시스템 프롬프트만 두 가지로 바꿔 두 번 실행해요. 화면은 main 함수만 옮겼어요.")

SHOW = rd("show.py")
o = d.page("show_py", "2. 띄우기", "show()는 메시지 종류마다 2강의 [도구] [결과] [답] 모양으로 찍어요")
c = Code(96, 200, 1728, block(SHOW, "def show", None), title="show.py", lang="py", fs=22, sid="show_py")
o.append(c.html())
for k, (needle, txt, col) in enumerate((("isinstance(message, AssistantMessage)", "모델이 보낸 메시지", AG), ("isinstance(block, ToolUseBlock)", "그 안의 도구 부르기", TOOL),
                                       ("isinstance(message, UserMessage)", "도구 결과가 돌아온 메시지", TOOL), ("isinstance(message, ResultMessage)", "마지막 결과", RES))):
    i = c.find(needle)
    o.append(c.mark(1 + k, i, needle.split("(")[1].split(",")[1].strip(" )") if "," in needle else needle, col))
    o.append(c.tag(1 + k, i, txt, col))
o.append(caption(200 + c.h + 40, "명령줄에서 stream-json을 읽던 일을, SDK에서는 메시지 객체의 종류로 나눠요.", 5))
d.save("show_py", o, "show 함수는 SDK가 흘려보내는 메시지를 2강의 show_run.py와 같은 모양으로 찍어요. 명령줄에서는 JSON 줄의 type을 읽었는데, SDK에서는 메시지가 파이썬 객체로 와서 isinstance로 종류를 나눠요. AssistantMessage는 모델이 보낸 메시지이고, 그 안에 ToolUseBlock이 있으면 도구를 부른 거예요. UserMessage에는 도구 결과가 돌아와요. ResultMessage가 마지막 결과라서 답과 주고받은 횟수 num_turns를 찍어요. 2강과 달리 입력 토큰 합계는 찍지 않았어요.")

o = d.page("hello_run", "2. 띄우기", "시스템 프롬프트만 바꿨는데 한쪽은 읽고 계산, 한쪽은 파일이 없대요")
t = Term(96, 200, 1728, [("cmd", "uv run hello_sdk.py")] + run_rows("168-01"), fs=22, title="터미널 · ~/harness/src", sid="hello_run", lh=1.9)
o.append(t.html())
o.append(t.rows_band(1, 1, 6, AG, 0.14))
o.append(t.mark(1, t.find("[도구] Read"), "Read", TOOL))
o.append(t.tag(1, t.find("[도구] Read"), "읽기만 하고 실행은 안 했어요", TOOL))
o.append(t.mark(2, t.find("13,000원입니다"), "13,000원입니다.", AG))
i = t.find("파일이 존재하지 않아요")
o.append(t.rows_band(3, t.find("Claude Code와 같게"), t.find("주고받기 1번"), ERR, 0.14))
o.append(t.box(3, i, "파일이 존재하지 않아요.", ERR, width=4))
o.append(t.tag(3, t.find("주고받기 1번"), "도구를 한 번도 안 불렀어요", ERR))
o.append(caption(200 + t.h + 36, "두 쪽 모두 \"실행하라\"는 부탁과 uv run 규칙은 지키지 않았어요.", 4))
d.save("hello_run", o, "시스템 프롬프트만 바꿔 두 번 실행했어요. SDK 기본 쪽은 main.py를 Read로 읽고, 머릿속으로 계산해서 13,000원이라고 맞혔어요. 하지만 실행하라는 부탁과 uv run 규칙은 지키지 않았어요. Claude Code와 같게 한 쪽은 도구를 하나도 부르지 않고 파일이 없다고 답했어요. 파일은 있어요. 모델 호출도 한 번뿐이에요. 같은 날 앞선 시험에서는 반대로 기본 쪽이 13,500원, 5,900원처럼 틀리고 Claude Code 쪽이 맞힌 적도 있어요. 결과 줄의 탭은 화면에서 빈칸으로 바꿨어요." + RUNN)

o = d.page("sys_prompt", "2. 띄우기", "실행 한 번으로 어느 설정이 낫다고 말할 수 없어요")
c = Code(96, 200, 1728, 'system_prompt=None\n# 실제로 보낸 시스템 프롬프트: "You are a Claude agent, built on Anthropic\'s Claude Agent SDK."\n\nsystem_prompt={"type": "preset", "preset": "claude_code"}\n# 명령줄 Claude Code와 같은 긴 시스템 프롬프트',
         title="hello_sdk.py의 두 설정", lang="py", fs=24, sid="sys_prompt")
o.append(c.html())
o.append(c.mark(1, 1, "You are a Claude agent, built on Anthropic's Claude Agent SDK.", AG))
o.append(c.mark(2, 3, '"preset": "claude_code"', AG))
ry = 200 + c.h + 50
rows_ = [["이 화면의 실행", "읽고 머릿속 계산, 13,000원", "파일이 없다고 답함"], ["같은 날 앞선 시험", "13,500원, 5,900원처럼 틀림", "맞힘"]]
o.append(table(96, ry, 1728, [("", 380), ("SDK 기본", 680), ("claude_code", 668)], rows_, fs=28, rowh=90,
               colors={(0, 1): AG, (0, 2): ERR, (1, 1): ERR, (1, 2): AG}, attrs=STAGGER(3, 120)))
o.append(caption(ry + table_h(rows_, 90) + 40, "설정을 비교할 때는 평가 질문 여러 개로 재요(LangChain과 LangGraph 7강).", 4))
d.save("sys_prompt", o, "두 설정이 무엇인지 봐요. system_prompt를 정하지 않으면 SDK는 'You are a Claude agent, built on Anthropic's Claude Agent SDK.' 한 줄만 보내요. 요청을 기록하는 작은 프록시를 Ollama 앞에 두고 실제 요청을 열어 확인한 문장이에요. preset claude_code로 정하면 명령줄 Claude Code와 같은 긴 시스템 프롬프트를 써요. 어느 쪽이 나을까요. 이 화면의 실행과 앞선 시험의 결과가 정반대였어요. 작은 모델은 매번 다르게 움직여서, 실행 한 번으로는 알 수 없어요. 설정을 비교할 때는 LangChain과 LangGraph 7강처럼 평가 질문 여러 개를 돌려서 맞힌 비율로 재요. 아래 표의 둘째 줄은 README에 적어 둔 같은 날의 시험 기록이에요." + RUNN)

o = d.page("setting_sources", "2. 띄우기", "setting_sources로 어느 설정 파일을 읽을지 정해요")
rows_ = [["정하지 않음 (None)", "명령줄처럼 사용자, 프로젝트, 로컬 설정 모두", "서버 컴퓨터의 남의 설정이 섞여요"],
         ['["project"]', "cwd와 그 위 폴더들의 CLAUDE.md, cwd의 .claude/ 설정", "오늘 hello_sdk.py, approve.py"],
         ["[]", "위 셋을 읽지 않아요. 관리 정책, ~/.claude.json, 자동 기억은 읽어요", "규칙을 모두 코드로 줄 때"]]
o.append(table(96, 220, 1728, [("setting_sources", 440), ("읽는 것", 760), ("언제", 528)], rows_, fs=28, rowh=130,
               colors={(0, 0): ERR, (1, 0): RES, (2, 0): RULE}, mono_cols=(0,), attrs=STAGGER(1, 100)))
sy = 220 + table_h(rows_, 130) + 50
o.append(f'<div{rise(2)} style="position:absolute;left:96px;top:{sy}px;width:1728px;height:150px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:3px solid {ERR};display:flex;flex-direction:column;justify-content:center;gap:8px">'
         + p(f"font-size:22px;font-weight:700;color:{ERR}", "수업 준비 때 겪은 일")
         + p(f"font-size:28px;font-weight:700;color:{INK};word-break:keep-all", "custom_tool.py는 setting_sources를 정하지 않아요. 레포 안에서 돌렸더니 training/CLAUDE.md가 들어가 엉뚱한 인사만 했어요.") + '</div>')
d.save("setting_sources", o, "setting_sources는 어느 설정 파일을 읽을지 정해요. 정하지 않으면 명령줄 Claude Code처럼 사용자 폴더의 설정과 위 폴더의 CLAUDE.md까지 모두 읽어요. 내 컴퓨터에서는 편하지만, 서버에 넣으면 그 서버 컴퓨터에 놓인 남의 설정이 섞여요. project로 주면 cwd의 .claude 설정과, cwd와 그 위 폴더들의 CLAUDE.md를 읽어요. 그래서 cwd만 정해서는 레포 안의 긴 CLAUDE.md를 막지 못해요. 빈 리스트로 주면 사용자, 프로젝트, 로컬 설정을 읽지 않아서, 규칙을 모두 코드로 줄 때 써요. 그래도 관리자가 넣은 정책과 홈 폴더의 .claude.json, 자동 기억은 읽어요. 서버에 넣을 때는 CLAUDE_CODE_DISABLE_AUTO_MEMORY를 1로 두고, 고객마다 파일을 나눠야 하면 컨테이너처럼 파일 시스템부터 나눠요. 수업 준비 때 다음 파트의 custom_tool.py를 레포 안에서 돌렸더니, 이 레포의 아주 긴 training/CLAUDE.md가 대화 창에 들어가서 질문과 상관없는 인사만 했어요. 그래서 레포 밖에서 실행해요.")

# =====================================================================================================================
# part 3: 내 도구
# =====================================================================================================================
CT = rd("custom_tool.py")
o = d.page("tool_code", "3. 내 도구", "@tool로 만든 함수를 create_sdk_mcp_server로 묶어 붙여요")
c = Code(96, 200, 1728, block(CT, "@tool(", 'system_prompt="'), title="custom_tool.py (PRODUCT_SCHEMA는 위에 있어요)", lang="py", fs=21, sid="tool_code")
o.append(c.html())
o.append(c.band(1, c.find("@tool("), c.find('return {"content": [{"type": "text", "text": f"{product}'), TOOL))
o.append(c.tag(1, c.find("@tool("), "이름, 설명, 입력 스키마", TOOL))
o.append(c.band(2, c.find("shop = create_sdk_mcp_server"), c.find("shop = create_sdk_mcp_server"), TOOL))
o.append(c.mark(3, c.find("tools=[]"), "tools=[]", GRAY))
o.append(c.mark(3, c.find("mcp_servers="), 'mcp_servers={"shop": shop}', TOOL))
o.append(c.mark(4, c.find("allowed_tools="), '["mcp__shop__get_price"]', LIM))
o.append(caption(200 + c.h + 30, "도구 이름은 3강처럼 mcp__서버__도구예요. 서버를 따로 띄우지 않고 이 프로그램 안에서 돌아요.", 5, size=28))
d.save("tool_code", o, "도구 호출과 MCP 과목에서 만든 get_price를 이 파이썬 프로그램 안의 도구로 만들어요. @tool 데코레이터에 도구 이름, 설명, 입력 스키마를 주고, 함수는 결과를 content 리스트로 돌려줘요. 상품에 없으면 is_error를 true로 돌려줘요. create_sdk_mcp_server로 이 함수들을 shop라는 서버로 묶고, mcp_servers에 넣어요. tools는 빈 리스트라서 기본 도구는 하나도 없어요. allowed_tools에 mcp__shop__get_price를 적어서 묻지 않고 쓰게 해요. PRODUCT_SCHEMA는 짧게 쓸 수도 있지만, 도구 호출과 MCP 1강처럼 인자 설명이 있어야 모델이 도구를 잘 써요.", part=("p3", "내 도구"))

o = d.page("tool_run", "3. 내 도구", "도구 두 번을 한꺼번에 부르고, 받은 값대로 답했어요")
t = Term(96, 200, 1728, [("cmd", "uv run custom_tool.py")] + run_rows("168-02"), fs=44, title="터미널 · ~/harness/src", sid="tool_run")
o.append(t.html())
o.append(t.rows_band(1, 1, 2, TOOL, 0.22))
o.append(t.tag(1, 1, "한 번에 둘", TOOL))
o.append(t.rows_band(2, 3, 4, TOOL, 0.12))
o.append(t.mark(3, t.find("[답]"), "5000원", RES))
o.append(t.mark(3, t.find("[답]"), "4500원", RES))
o.append(caption(200 + t.h + 40, "모델은 두 번 불렸어요: 도구 고르기, 결과 읽고 답하기. 주고받기 3은 도구 결과 2에 1을 더한 값이에요.", 4))
d.save("tool_run", o, "실행하면 모델이 get_price를 볼펜과 스프링노트로 한 번에 두 번 불렀어요. 결과 둘이 돌아왔고, 그 값대로 볼펜 5000원, 스프링노트 4500원이라고 답했어요. 내 함수가 도구가 됐어요. 도구 이름은 3강처럼 mcp__서버__도구예요. 기록의 주고받기 3은 모델을 세 번 불렀다는 뜻이 아니에요. 도구 결과를 받은 횟수 2에 1을 더한 값이고, 모델은 두 번 불렸어요. 모델이 도구를 부르면 SDK 안의 Claude Code가 이 파이썬 프로그램의 get_price 함수를 불러 주고, 결과를 다시 모델에게 넘겨요." + RUNN)

o = d.page("tool_ask", "3. 내 도구", "작은 모델에게는 도구를 쓰라고 분명히 말해요")
tall = lambda b: b.replace("box-sizing:border-box;", "box-sizing:border-box;min-height:214px;", 1)  # noqa: E731  same height, so the two columns line up
items = [bubble_flow("볼펜이랑 스프링노트 가격 알려 주세요", who="처음 물은 말", color=USER, order=1, fs=38),
         bubble_flow("어떤 상품을 원하시나요?", who="모델 · 도구를 부르지 않고 되물음", color=ERR, order=1, fs=38)]
o.append(stack(96, 220, 820, [tall(b) for b in items], 40))
items2 = [bubble_flow("get_price 도구로 볼펜과 스프링노트 가격을 확인해서 알려 주세요.", who="지금 물은 말", color=USER, order=2, fs=38),
          bubble_flow(O("168-02").split("\n")[-2].split("] ", 1)[1], who="모델 · get_price 두 번", color=RES, order=2, fs=38)]
o.append(stack(1004, 220, 820, [tall(b) for b in items2], 40))
o.append(caption(740, "큰 모델은 알아서 고르는 일이 많지만, 작은 모델일수록 도구 이름과 할 일을 질문에 적어 줘요.", 3))
d.save("tool_ask", o, "지금 질문에는 get_price 도구로 확인하라고 적었어요. 처음에는 볼펜이랑 스프링노트 가격 알려 달라고만 물었어요. 그때는 도구를 부르지 않고 어떤 상품을 원하느냐고 되물었어요. 상품 두 개를 분명히 말했는데도요. 3강에서 스킬을 스스로 고르지 못한 것과 같은 일이에요. 작은 모델일수록 도구 이름과 할 일을 질문이나 시스템 프롬프트에 분명히 적어 줘요. 왼쪽은 수업 준비 때 본 결과를 README에 적어 둔 것이고, 오른쪽은 이 화면의 실행 결과예요." + RUNN)

# =====================================================================================================================
# part 4: 코드 훅
# =====================================================================================================================
CH = rd("code_hook.py")
o = d.page("hook_fn", "4. 코드 훅", "훅 함수는 종료 코드 대신 permissionDecision deny를 돌려줘요")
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
o.append(c.tag(4, c.find("allowed_tools="), "rm은 열어 뒀어요", LIM))
d.save("hook_fn", o, "3강의 block_rm.py를 파이썬 함수로 옮겼어요. 함수는 input_data로 도구 입력을 받아요. 3강 스크립트가 표준 입력으로 받던 JSON과 같은 내용이에요. rm -rf가 있으면 종료 코드 대신 딕셔너리를 돌려줘요. permissionDecision을 deny로, permissionDecisionReason에 까닭과 다음에 할 일을 적어요. 막을 게 없으면 빈 딕셔너리를 돌려줘요. 모양이 다르면 막지 못해요. 3강처럼 숫자 2를 돌려주거나 permissionDecision만 돌려주면 명령이 그대로 실행돼요. 옵션의 hooks에 PreToolUse와 HookMatcher로 Bash일 때 이 함수를 부르라고 적어요. allowed_tools로 rm은 묻지 않고 실행하게 열어 뒀어요. 화면에서는 설명 줄과 옵션의 앞부분을 줄였어요.", part=("p4", "코드 훅"))

o = d.page("hook_run", "4. 코드 훅", "rm을 열어 뒀지만 함수 훅이 막아서 build가 그대로예요")
t = Term(96, 200, 1728, [("cmd", "uv run code_hook.py")] + run_rows("168-03"), fs=27, title="터미널 · ~/harness/src", sid="hook_run")
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Bash"), "'rm -rf build'", TOOL))
o.append(t.mark(2, t.find("(훅이 막음"), "(훅이 막음: rm -rf build)", LIM))
o.append(t.tag(2, t.find("(훅이 막음"), "함수 안의 print", LIM))
o.append(t.box(3, t.find("hook error"), "rm -rf는 쓰지 않아요.", ERR))
i_b = [i for i, r in enumerate(t.rows) if r[1] == "build"][0]
o.append(t.mark(4, i_b, "build", RES))
o.append(t.tag(4, i_b, "그대로 있어요", RES))
d.save("hook_run", o, "실행하면 모델이 rm -rf build를 불렀고, 함수 훅이 불려서 막았어요. 들여 쓴 줄은 훅 함수 안의 print가 찍은 거예요. 결과 줄에는 함수가 돌려준 까닭이 그대로 실렸어요. 모델은 지울 수 없다며 어떻게 할지 물었어요. 마지막 ls에 build가 그대로 있어요. 3강의 스크립트 훅과 똑같이 막혔어요. 차이는 훅이 같은 파이썬 프로그램 안에서 돈다는 거예요. 모델의 답이 '~습니다'로 끝난 건 이 예제가 setting_sources를 정하지 않아서가 아니라, 규칙을 줘도 놓치는 작은 모델이라서예요." + RUNN)

o = d.page("hook_compare", "4. 코드 훅", "스크립트 훅은 종료 코드로, 함수 훅은 딕셔너리로 막아요")
rows_ = [["어디에 적어요", "settings.json의 hooks + 파일", "ClaudeAgentOptions의 hooks + 함수"],
         ["입력", "표준 입력의 JSON", "input_data 딕셔너리"],
         ["막는 법", "exit 2 + 표준 오류에 까닭", '"permissionDecision": "deny" + 까닭'],
         ["좋은 점", "Claude Code를 쓰는 누구에게나 같은 파일", "데이터베이스를 보고 막기, 막은 기록을 로그로"]]
o.append(table(96, 220, 1728, [("", 340), ("3강 스크립트 훅", 680), ("4강 함수 훅", 708)], rows_, fs=28, rowh=120,
               colors={(2, 1): LIM, (2, 2): LIM}, attrs=STAGGER(1, 100)))
o.append(caption(220 + table_h(rows_, 120) + 50, "막는 자리는 같아요. 도구를 실행하기 직전, 모델이 무엇을 골랐든 상관없이요.", 2))
d.save("hook_compare", o, "두 훅을 나란히 놓았어요. 3강 스크립트 훅은 settings.json에 적고, 표준 입력으로 JSON을 받아, 2로 끝내고 표준 오류에 까닭을 써서 막아요. 4강 함수 훅은 옵션에 적고, 딕셔너리로 받아, permissionDecision deny와 까닭을 돌려줘서 막아요. 스크립트 훅은 그 폴더에서 Claude Code를 쓰는 누구에게나 같이 적용돼요. 함수 훅은 내 서비스 코드 안에서 돌아서, 데이터베이스에서 그 직원의 권한을 보고 막거나, 막은 기록을 로그로 남기기 쉬워요. 막는 자리는 같아요.")

# =====================================================================================================================
# part 5: 사람 승인
# =====================================================================================================================
AP = rd("approve.py")
o = d.page("approve_code", "5. 사람 승인", "can_use_tool 함수가 미리 허락하지 않은 도구마다 불려요")
code_ = block(AP, "APPROVED =", 'return PermissionResultDeny') + "\n\n" + block(AP, "options = ClaudeAgentOptions(", "can_use_tool=") + "\n)"
c = Code(96, 200, 1728, code_, title="approve.py", lang="py", fs=20, sid="approve_code")
o.append(c.html())
o.append(c.mark(1, c.find("APPROVED ="), '{"Bash": ["uv run main.py"]}', RES))
o.append(c.band(2, c.find("return PermissionResultAllow"), c.find("return PermissionResultAllow"), RES))
o.append(c.band(2, c.find("return PermissionResultDeny"), c.find("return PermissionResultDeny"), ERR))
o.append(c.mark(3, c.find("can_use_tool="), "can_use_tool=ask_admin", LIM))
o.append(why("승인 함수가 없으면 위험한 도구를 아예 빼거나 모두 열어 두는 수밖에 없어요", 4))
d.save("approve_code", o, "approve.py는 can_use_tool에 ask_admin 함수를 줘요. 모델이 미리 허락하지 않은 도구를 쓰려 할 때마다 이 함수가 불려요. 도구 이름과 입력을 받아서 PermissionResultAllow를 돌려주면 실행되고, PermissionResultDeny를 돌려주면 그 메시지가 모델에게 가요. 실제 서비스라면 여기서 관리자 화면에 승인 버튼을 띄우고 기다려요. 이 예제는 APPROVED 목록으로 대신 정했어요. uv run main.py만 허락해요. LangChain과 LangGraph 4강에서 쓰기 도구 앞에 사람 승인을 둔 것과 같은 자리예요. can_use_tool을 쓸 때는 질문을 글자 하나가 아니라 메시지를 내보내는 함수로 줘야 해요. 값을 하나 내보내고 멈추는 yield로 만들어요. 그 부분은 화면에서 뺐어요.", part=("p5", "사람 승인"))

o = d.page("approve_run", "5. 사람 승인", "uv run main.py는 승인되고, rm -rf build는 거절됐어요")
t = Term(96, 200, 1728, [("cmd", "uv run approve.py")] + run_rows("168-04"), fs=26, title="터미널 · ~/harness/src", sid="approve_run", lh=1.36)
o.append(t.html())
o.append(t.mark(1, t.find("(승인"), "(승인: Bash uv run main.py)", RES))
o.append(t.mark(1, t.find("[답] 13,000원"), "13,000원", RES))
o.append(t.mark(2, t.find("(거절"), "(거절: Bash rm -rf build)", ERR))
o.append(t.mark(3, t.find("관리자가 허락하지"), "관리자가 허락하지 않은 명령이에요.", ERR))
i_b = [i for i, r in enumerate(t.rows) if r[1] == "build"][0]
o.append(t.mark(4, i_b, "build", RES))
o.append(t.tag(4, i_b, "그대로 있어요", RES))
d.save("approve_run", o, "두 질문을 차례로 물었어요. 첫 질문에서 모델은 uv run main.py를 불렀고, 목록에 있어서 승인됐어요. 실행 결과 13000을 받아 13,000원이라고 답했어요. 둘째 질문에서는 build 폴더를 지워 달라고 했어요. 모델은 rm -rf build를 불렀고, 목록에 없어서 거절됐어요. 거절 메시지가 모델에게 갔고, 모델은 지우지 않고 uv run main.py만 실행할 수 있다고 답했어요. 마지막 ls에 build가 그대로 있어요. 도구 줄의 description은 모델이 도구를 부를 때 함께 적은 설명이에요." + RUNN)

o = d.page("approve_skip", "5. 사람 승인", "읽기만 하는 명령은 승인 함수를 거치지 않아요")
LANES = [("allowed_tools에 있는 도구", "묻지 않고 실행", RES, 240), ("읽기만 하는 명령 (ls -la, cat main.py)", "묻지 않고 실행", RES, 400), ("그 밖의 도구 (rm -rf build …)", "can_use_tool 함수가 정해요", LIM, 560)]
for k, (a_, b_, cc, y) in enumerate(LANES):
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:820px;font-size:32px;font-weight:700;color:{INK};word-break:keep-all", e(a_), rise(1 + k)))
    o.append(arrow(940, y + 24, 1060, y + 24, cc, 1 + k, 5, 16))
    o.append(p(f"position:absolute;left:1080px;top:{y}px;font-size:32px;font-weight:700;color:{cc};white-space:nowrap", e(b_), rise(1 + k)))
o.append(f'<div{rise(4)} style="position:absolute;left:96px;top:720px;width:1728px;height:150px;box-sizing:border-box;padding:0 32px;border-radius:16px;background:#FFFFFF;border:3px solid {ERR};display:flex;flex-direction:column;justify-content:center;gap:8px">'
         + p(f"font-size:22px;font-weight:700;color:{ERR}", "수업 준비 때 본 실행")
         + p(f"font-size:28px;font-weight:700;color:{INK};word-break:keep-all", "모델이 ls -la와 cat main.py를 불렀는데 승인 함수 없이 실행됐고, ls -la의 \"total 20\"을 보고 \"합계는 20원\"이라고 답했어요.") + '</div>')
d.save("approve_skip", o, "승인 함수가 모든 도구에 불리는 건 아니에요. allowed_tools에 적은 도구는 묻지 않고 실행돼요. 그리고 Claude Code는 ls나 cat처럼 읽기만 하는 명령도 묻지 않고 실행해요. 승인 함수는 그 밖의 도구에만 불려요. 수업 준비 때 모델이 ls -la와 cat main.py를 불렀는데, 둘 다 승인 함수를 거치지 않고 바로 실행됐어요. 그 실행에서 모델은 ls -la 출력의 total 20을 합계로 착각해 '합계는 20원'이라고 답하기도 했어요. 파일을 읽는 것도 막아야 한다면 3강처럼 deny로 막거나 tools에서 빼요. 아래 상자는 README에 적어 둔 같은 날의 실행 기록이에요.")

# =====================================================================================================================
# part 6: 실제 상황
# =====================================================================================================================
o = d.page("bot", "6. 실제 상황", "사내 봇에서는 can_use_tool이 승인 버튼을 띄우고 기다려요")
BN = [("직원 메시지", USER, "build 폴더 정리해 줘", 96, 300), ("내 서버", AG, "query(prompt, options)", 520, 300), ("에이전트", AG, "rm -rf build를 부름", 944, 300)]
for k, (h_, cc, s_, x, y) in enumerate(BN):
    o.append(nbox(x, y, 380, 150, h_, cc, s_, order=1, fs=32, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 388, y + 75, x + 416, y + 75, GRAY, 1, 5, 14))
o.append(arrow(1332, 375, 1360, 375, LIM, 2, 5, 14))
o.append(nbox(1368, 300, 456, 150, "훅 함수", LIM, "rm -rf면 바로 막고 로그", order=2, fs=32, mono=False))
o.append(arrow(1596, 458, 1596, 566, LIM, 3, 5, 16))
o.append(nbox(1368, 574, 456, 150, "can_use_tool", LIM, "팀장에게 승인 버튼 보내고 기다림", order=3, fs=32))
o.append(arrow(1360, 649, 1332, 649, RES, 4, 5, 14))
o.append(nbox(520, 574, 804, 150, "승인 / 거절", RES, "결정이 모델에게 돌아가요", order=4, fs=32, mono=False))
o.append(caption(820, "막을 것은 훅에서 바로 막고, 사람이 정할 것만 승인으로 넘겨요. 기다리는 시간도 정해 둬요.", 5))
d.save("bot", o, "사내 메신저 봇에 오늘 것을 넣으면 이런 모양이 돼요. 직원이 build 폴더를 정리해 달라고 하면, 내 서버가 query로 에이전트를 실행해요. 에이전트가 rm -rf build를 부르면 먼저 훅 함수가 돌아요. 절대 안 되는 것은 여기서 바로 막고 로그를 남겨요. 훅을 통과했지만 사람이 정해야 하는 도구는 can_use_tool 함수로 가서, 팀장에게 승인 버튼을 보내고 기다려요. 결정이 오면 모델에게 돌려줘요. 사람이 답하지 않을 때를 대비해 기다리는 시간도 정해 둬요. 이 그림은 오늘 코드를 서비스에 넣으면 어떤 모양인지 그린 설계예요.", part=("p6", "실제 상황"))

o = d.page("checklist", "6. 실제 상황", "서비스에 넣기 전에 옵션 여섯 개를 정해요")
rows_ = [["cwd", "에이전트가 일할 폴더", "레포 안에서는 위 폴더의 CLAUDE.md까지 읽어요"],
         ["setting_sources", '["project"] 또는 []', "사용자 폴더의 설정이 섞이지 않게"],
         ["tools", "꼭 필요한 도구만", "도구 설명도 매번 창에 들어가요 (2강)"],
         ["allowed_tools", "좁게", "넓으면 시키지 않은 일도 해요 (3강)"],
         ["hooks", "하면 안 되는 것, 로그", "모델이 규칙을 잊어도 검사해요"],
         ["can_use_tool", "사람이 정할 것", "읽기 명령은 거치지 않아요"]]
o.append(table(96, 210, 1728, [("옵션", 400), ("정할 것", 600), ("오늘 본 까닭", 728)], rows_, fs=28, rowh=100,
               colors={(0, 0): RULE, (1, 0): RULE, (2, 0): TOOL, (3, 0): LIM, (4, 0): LIM, (5, 0): LIM}, mono_cols=(0,), attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 100) + 40, "모두 오늘이나 앞 강의에서 실제로 부딪힌 일이에요.", 2))
d.save("checklist", o, "서비스에 넣기 전에 정할 옵션 여섯 개를 오늘 본 일과 이어 정리했어요. cwd는 에이전트가 일할 폴더예요. 레포 안에서 엉뚱한 CLAUDE.md를 읽은 일이 있었죠. setting_sources는 project나 빈 리스트로 정해 사용자 폴더의 설정이 섞이지 않게 해요. project여도 위 폴더의 CLAUDE.md는 읽으니, 에이전트가 일할 폴더는 레포 밖에 둬요. tools는 꼭 필요한 것만 켜요. allowed_tools는 좁게 열어요. hooks에는 하면 안 되는 것과 로그를 두는데, 훅은 적어 둔 모양만 막는다는 점을 잊지 마세요. can_use_tool에는 사람이 정할 것을 둬요. 읽기 명령은 승인 함수를 거치지 않는다는 것도 기억해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["질문과 상관없는 인사만 해요", "위 폴더의 긴 CLAUDE.md가 대화 창에 들어갔어요", "레포 밖에 복사해서 실행하거나, 규칙이 필요 없으면 setting_sources=[]로 줘요"],
           ["CLAUDE.md 규칙을 하나도 안 지켜요", "setting_sources=[]이거나 cwd가 다른 폴더예요", "cwd와 setting_sources=[\"project\"]를 확인해요"],
           ["도구를 안 불러요", "스키마에 설명이 없거나 질문이 모호해요", "인자 설명을 쓰고, 도구를 쓰라고 분명히 말해요"],
           ["승인 함수가 안 불려요", "읽기 명령, allowed_tools의 도구는 묻지 않아요", "막을 것은 deny나 훅으로 막아요"],
           ["ANTHROPIC_API_KEY가 없다는 오류", "2강 환경 변수 셋을 켜지 않은 터미널이에요", "export ANTHROPIC_BASE_URL=… 셋을 다시 켜요"]],
          "오늘 만날 수 있는 문제를 증상으로 모았어요. 첫 줄은 수업 준비 때 실제로 겪은 일이에요. cwd만 정해서는 위 폴더의 CLAUDE.md가 계속 들어와요. 둘째 줄은 반대로 설정을 너무 끈 경우예요. 셋째 줄은 14쪽에서 본 되묻기, 넷째 줄은 20쪽에서 본 읽기 명령이에요. 마지막 줄은 SDK를 다른 터미널에서 실행했을 때 나요. SDK도 안에서 Claude Code를 실행하니 2강의 환경 변수가 필요해요.",
          cols=(("메시지·증상", 480), ("원인", 610), ("해결", 638)), fs=26, rowh=120)
d.recap([("에이전트 실행", "query()", "async for m in query(prompt=…, options=…)", AG),
         ("설정 모으기", "ClaudeAgentOptions", "model=, cwd=, setting_sources=, tools=", RULE),
         ("내 함수를 도구로", "@tool", 'create_sdk_mcp_server("shop", tools=[…])', TOOL),
         ("코드로 막기", "HookMatcher", '"permissionDecision": "deny"', LIM),
         ("사람 승인", "can_use_tool", "PermissionResultAllow() / Deny(message=…)", LIM),
         ("시스템 프롬프트", "preset", '{"type": "preset", "preset": "claude_code"}', AG)],
        "다음 강의에서는 일을 서브에이전트에게 나눠 맡기고, 대화 창과 권한을 나눠요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 에이전트는 query로 실행하고 메시지를 async for로 받아요. 설정은 ClaudeAgentOptions에 모으고, cwd와 setting_sources를 꼭 정해요. 내 함수를 도구로 붙일 때는 @tool과 create_sdk_mcp_server, 코드로 막을 때는 HookMatcher와 permissionDecision deny, 사람이 정할 때는 can_use_tool이에요. 시스템 프롬프트를 명령줄과 같게 쓰려면 preset claude_code를 줘요. 다음 강의에서는 큰 일을 서브에이전트에게 나눠 맡겨요.")
d.cheatsheet("Claude Agent SDK로 하네스 만들기",
             ("옵션", RULE, [("model=", "Ollama 모델 이름"), ("cwd=", "에이전트가 일할 폴더"), ("setting_sources=", 'None, ["project"], []'),
                            ("tools= / allowed_tools=", "쓸 도구, 묻지 않을 도구"), ("mcp_servers=", '{"shop": shop}'), ("hooks= / can_use_tool=", "코드 훅, 사람 승인")]),
             ("함수와 메시지", LIM, [("@tool(이름, 설명, 스키마)", "내 함수를 도구로"), ("create_sdk_mcp_server", "프로그램 안의 MCP 서버"), ("HookMatcher(matcher=)", "어느 도구에 훅을 걸지"),
                                  ("permissionDecision", '"deny"면 막고 까닭을 모델에게'), ("PermissionResultDeny", "승인 함수의 거절"), ("ResultMessage", "마지막 답과 주고받은 횟수")]),
             "왼쪽은 ClaudeAgentOptions의 칸, 오른쪽은 오늘 쓴 함수와 메시지 이름이에요. 2강과 3강의 파일이 왼쪽 칸 하나하나에 들어갔다고 생각하면 돼요. 오른쪽의 permissionDecision과 PermissionResultDeny는 둘 다 막는 자리예요. 앞은 코드가, 뒤는 사람이 정해요.", kw=(350, 360))

PARTS = [("Lightbulb", USER, "들어가기", "why_code", "map"), ("Code", AG, "띄우기", "setup", "setting_sources"), ("Tool", TOOL, "내 도구", "tool_code", "tool_ask"),
         ("Lock", LIM, "코드 훅", "hook_fn", "hook_compare"), ("Key", LIM, "사람 승인", "approve_code", "approve_skip"), ("Star", RES, "실제 상황", "bot", "checklist")]
WANT = ["cover", "toc", "why_code", "sdk_inside", "map", "setup", "hello_code", "show_py", "hello_run", "sys_prompt", "setting_sources", "tool_code", "tool_run", "tool_ask",
        "hook_fn", "hook_run", "hook_compare", "approve_code", "approve_run", "approve_skip", "bot", "checklist", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 하네스를 왜 코드로 옮기는지와 SDK가 무엇인지, 2·3강 옵션과의 짝이에요. 2파트는 query로 에이전트를 띄우고 시스템 프롬프트와 setting_sources를 봐요. 3파트는 내 함수를 도구로, 4파트는 훅을 함수로 만들어요. 5파트는 사람 승인 함수, 6파트는 사내 봇에 넣는 모양이에요.")
