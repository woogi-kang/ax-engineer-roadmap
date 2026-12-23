"""Generates every slide of "하네스 2: 스킬·훅·권한·MCP" (AI 에이전트와 하네스 3강) and slides/deck.json.

Story: in 2강 the rule file was only a request and the model missed one of three rules. Here the rest of the harness
goes on one cafe-app folder. Part 1 recalls the miss and splits the parts into requests (CLAUDE.md, skills) and force
(permissions, hooks). Part 2 writes a PreToolUse hook, tests it without an agent (exit 2 and 0) and watches it stop the
agent's own rm -rf build. Part 3 is permissions: Read(.env) denied (and what that rule cannot stop), the workspace-trust
warning that drops project allow rules in a folder never trusted while its hooks still run under claude -p, and a wide Bash(git *) that let the model run git init and git remote add it was never
asked for. Part 4 connects the MCP server from .mcp.json: without permission the tool fails and the model invents
3,000원, with --allowedTools it reads 5000원. Part 5 is a skill: not picked on its own, /order-check once copied the
9,500 example and once followed the steps to 13,000원. Part 6 says where each thing goes and where each one acts.

Every terminal line is real: tools/gen_responses.py (167-01..09; 167-10 is two plain shell commands) ran Claude Code 2.1.353 against Ollama 0.40.25 with
qwen3-4b-32k, an empty HOME, no account and no API key. The long workspace-trust warning is shown whole on the trust
slide and shortened on the others (said in the notes). No new agent runs were made for the deck.

Colors (the same role on all five decks of AI 에이전트와 하네스): the user's request orange OR, the agent or model teal
TEAL, tool calls and MCP tools purple PUR, rules and skills (requests) blue BL, hooks and permissions magenta MAG,
results green GR, errors and blocks red RED.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the file or one diagram
2. terms sit on the thing as leader tags, tints and pen boxes, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. the heaviest mark goes on the event (the block, the invented price, the copied number), never on filler
5. a comparison changes one thing (the same price question with and without --allowedTools, /order-check twice)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "하네스 2: 스킬·훅·권한·MCP", subject="AI 에이전트와 하네스", n=3)
O = lambda k: read_out(HERE, k)  # noqa: E731
USER, AG, TOOL, RULE, LIM, RES, ERR = OR, TEAL, PUR, BL, MAG, GR, RED
RUNN = " 출력은 Claude Code 2.1.353과 Ollama 0.40.25의 qwen3-4b-32k로, 계정과 API 키 없이 실제로 받은 결과예요. Claude Code는 실행마다 조금씩 다르게 움직여서 여러분 화면은 다를 수 있어요."
CUTW = " 맨 위 경고 줄은 길어서 줄였어요. 13쪽에서 전체를 봐요."
PJ = os.path.join(HERE, "..", "project")
rd = lambda *a: open(os.path.join(PJ, *a), encoding="utf-8").read().rstrip("\n")  # noqa: E731


def cmd(question, opts=""):
    rows = [("cmd", f'claude -p "{question}" --model qwen3-4b-32k \\')]
    if opts:
        rows.append(("cmd2", f"  {opts} \\"))
    return rows + [("cmd2", "  --output-format stream-json --verbose | uv run show_run.py")]


def run_rows(k, short_warn=True):
    rows = []
    for l in O(k).split("\n"):
        if l.startswith("[경고]"):
            rows.append(("dim", "[경고] Ignoring 2 permissions.allow entries … (줄였어요)") if short_warn else ("warn", l))
        elif l.startswith("$ "):
            rows.append(("cmd", l[2:]))
        else:
            rows += out_rows(l, "ai")
    return rows


# =====================================================================================================================
# cover
# =====================================================================================================================
DK = "#252C3A"
art = [chip(1120, 260, "rm -rf build", lt(TOOL), rise(1), fs=30, bg=DK)]
art.append(arrow(1248, 330, 1248, 410, "#BFC6D4", 2, 4, 14))
art.append(chip(1120, 420, "PreToolUse 훅", lt(LIM), rise(2), fs=30, bg=DK))
art.append(arrow(1248, 490, 1248, 570, lt(ERR), 3, 4, 14))
art.append(chip(1120, 580, "exit 2 · 막음", lt(ERR), rise(3), fs=30, bg=DK))
d.cover(["훅과 권한으로", "강제해요"], ["스킬과 MCP를 붙이고,", "꼭 막을 것은 코드로 막아요"], art,
        "2강에서 규칙 파일은 부탁이라 모델이 놓칠 수 있다는 것을 봤어요. 오늘은 하네스의 나머지 칸을 붙여요. 가끔 쓰는 절차는 스킬로, 카페 MCP 서버는 프로젝트 설정으로 연결해요. 그리고 꼭 막아야 하는 일은 권한 규칙과 훅으로 강제해요. 오른쪽 그림이 오늘의 첫 장면이에요. 에이전트가 rm -rf build를 부르면, 실행 직전에 훅이 돌아서 2로 끝나고 막아요. 2강처럼 계정 없이 내 컴퓨터의 모델로 돌리고, 무엇이 지켜지고 무엇이 새는지 실제 실행으로 봐요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("recall", "1. 들어가기", "2강에서 규칙 파일의 말투 규칙을 모델이 놓쳤어요")
c = Code(96, 200, 1728, "- 답은 해요체로 짧게 써요.", title="2강의 CLAUDE.md 둘째 줄", lang="md", fs=54, sid="recall")
o.append(c.html())
o.append(p(f"position:absolute;left:96px;top:{200 + c.h + 40}px;font-size:24px;font-weight:700;color:{AG}", "2강에서 받은 답", fade(1)))
t = Term(96, 200 + c.h + 80, 1728, [("ai", "[답] The sum of the order is 13,000원.")], fs=54, title="2강 실행 기록의 마지막 답", sid="recall")
o.append(f'<div{rise(1)}>' + t.html() + '</div>')
o.append(t.box(2, 0, "The sum of the order is", ERR, pad=8, width=5))
o.append(caption(200 + c.h + 80 + t.h + 50, "말투는 놓쳐도 괜찮아요. 지우면 안 되는 폴더를 지우는 일은 부탁으로 막을 수 없어요.", 3))
d.save("recall", o, "2강에서 CLAUDE.md에 규칙 세 줄을 적었어요. 실행 명령과 금액 모양은 지켰지만, 해요체로 짧게 쓰라는 둘째 줄은 놓치고 영어로 답했어요. 규칙 파일은 대화 창에 들어가는 글자일 뿐이라서, 따를지는 모델이 정하니까요. 말투 정도는 놓쳐도 큰일이 아니에요. 하지만 build 폴더를 통째로 지우거나 비밀 파일을 읽는 일은 놓치면 안 되죠. 오늘은 그런 일을 모델이 아니라 프로그램이 막는 방법을 배워요. 아래 답은 2강 실행에서 실제로 받은 마지막 줄이에요.", part=("p1", "들어가기"))

o = d.page("ask_force", "1. 들어가기", "규칙 파일과 스킬은 부탁, 권한과 훅은 강제예요")
rows_ = [["규칙 파일", "CLAUDE.md", "부탁", "매번 전부"],
         ["스킬", ".claude/skills/이름/SKILL.md", "부탁", "이름과 설명만 매번, 본문은 쓸 때만"],
         ["MCP 서버", ".mcp.json", "도구를 더하기", "도구 이름과 설명이 매번. Claude 모델은 이름만 먼저"],
         ["권한", "settings.json의 permissions", "강제", "안 들어가요. 도구를 실행하기 전에 검사해요"],
         ["훅", "settings.json의 hooks", "강제", "안 들어가요. 정한 때마다 스크립트가 돌아요"]]
o.append(table(96, 210, 1728, [("칸", 240), ("파일", 540), ("성격", 260), ("대화 창에 들어가나요", 688)], rows_, fs=28, rowh=116,
               colors={(0, 2): RULE, (1, 2): RULE, (2, 2): TOOL, (3, 2): LIM, (4, 2): LIM}, mono_cols=(1,), attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 116) + 44, "강제는 대화 창 밖에서 검사해요. 다만 규칙과 스크립트에 적어 둔 모양만 막아요.", 2))
d.save("ask_force", o, "하네스의 칸을 두 무리로 나눠 봐요. 규칙 파일과 스킬은 글자로 된 부탁이에요. 대화 창에 들어가서 모델이 읽고 따를지 정해요. MCP 서버는 도구를 더하는 칸이에요. 도구 이름과 설명이 매번 창에 들어가요. Claude 모델을 그대로 쓰는 기본 설정에서는 이름만 먼저 넣고, 설명은 모델이 찾을 때 넣어요. 권한과 훅은 강제예요. 대화 창에 들어가지 않고, Claude Code 프로그램이 도구를 실행하기 직전에 검사해요. 그래서 모델이 규칙을 잊어도 검사는 빠지지 않아요. 대신 규칙과 스크립트에 적어 둔 모양만 막아요. 무엇을 못 막는지는 3파트에서 봐요. 오늘은 훅, 권한, MCP, 스킬 순서로 하나씩 붙여요.")

TREE = ("cafe-app/\n├── CLAUDE.md                          2강의 규칙 세 줄\n├── main.py                            주문 합계\n├── cafe_server.py                     도구 호출과 MCP 3강의 서버\n"
        "├── .mcp.json                          MCP 서버 연결\n└── .claude/\n    ├── settings.json                  권한과 훅\n    ├── hooks/block_rm.py              rm -rf를 막는 훅\n"
        "    └── skills/order-check/SKILL.md    주문 합계 확인 스킬")
o = d.page("tree", "1. 들어가기", "오늘의 cafe-app 폴더에 하네스 칸이 모두 들어 있어요")
c = Code(96, 200, 1728, TREE, title="cafe-app", lang="txt", fs=28, sid="tree")
o.append(c.html())
o.append(c.band(1, 1, 1, RULE))
o.append(c.band(1, 8, 8, RULE))
o.append(c.band(2, 4, 4, TOOL))
o.append(c.band(3, 6, 7, LIM))
c2 = Code(96, 200 + c.h + 40, 1728, 'mkdir -p ~/harness3 && cp -r project ~/harness3/cafe-app\ncp src/show_run.py src/block_rm2.py ~/harness3/cafe-app/ && cd ~/harness3/cafe-app\nmkdir build && echo "임시 파일" > build/out.txt\necho "SECRET=수업용가짜값" > .env',
          title="준비", lang="sh", fs=24, sid="tree")
o.append(f'<div{rise(4)}>' + c2.html() + '</div>')
d.save("tree", o, "project 폴더와 파이썬 파일 두 개를 ~/harness3/cafe-app으로 복사해요. 2강의 ~/cafe-app과 섞이지 않게 새 폴더를 써요. 출력에 보이는 ~/cafe-app은 이 폴더예요. CLAUDE.md는 2강의 규칙 세 줄이에요. 금액 예만 9,500원으로 바꿨는데, 왜 바꿨는지는 5파트에서 봐요. .mcp.json은 도구 호출과 MCP 3강에서 만든 카페 서버를 연결해요. .claude 폴더의 settings.json에 권한과 훅을 적고, hooks 폴더에 훅 스크립트, skills 폴더에 스킬을 둬요. 파란 줄이 부탁, 보라 줄이 도구, 자주색 줄이 강제예요. 준비 명령으로 지워도 되는 build 폴더와 수업용 가짜 .env를 만들어요. .env의 값은 진짜 비밀이 아닌 연습용 글자예요.")

# =====================================================================================================================
# part 2: 훅
# =====================================================================================================================
HOOK = rd(".claude", "hooks", "block_rm.py").split("\n", 2)[2].strip("\n")
o = d.page("hook_code", "2. 훅", "훅은 표준 입력으로 받은 명령을 보고 2로 끝내 막아요")
c = Code(96, 200, 1728, HOOK, title=".claude/hooks/block_rm.py", lang="py", fs=28, sid="hook_code")
o.append(c.html())
o.append(c.lsp(1, c.find("json.load"), 2))
o.append(c.lsp(2, c.find('if "rm -rf"'), 3, LIM))
o.append(c.lsp(3, c.find("sys.exit(0)"), 1, RES))
o.append(lspot_off(4))
o.append(c.mark(4, c.find("sys.exit(2)"), "sys.exit(2)", ERR))
o.append(c.mark(4, c.find("file=sys.stderr"), "file=sys.stderr", LIM))
o.append(caption(200 + c.h + 40, "2면 도구를 막고 표준 오류에 쓴 글을 모델에게 돌려줘요. 0이면 그대로 실행해요. 다른 숫자면 훅이 고장 난 거예요.", 4))
d.save("hook_code", o, "훅은 Claude Code가 정한 때에 부르는 평범한 프로그램이에요. 이 훅은 Bash를 실행하기 직전에 불려요. Claude Code가 표준 입력으로 JSON을 넘겨 주면, json.load로 받아 tool_input의 command를 꺼내요. 명령에 rm -rf가 있으면 까닭과 다음에 할 일을 표준 오류에 쓰고 2로 끝내요. 종료 코드 2는 막으라는 약속이에요. 그러면 Claude Code는 도구를 실행하지 않고, 표준 오류의 글을 모델에게 돌려줘요. 그 밖의 명령은 0으로 끝나서 그대로 실행돼요. 1처럼 0도 2도 아닌 숫자로 끝나면 Claude Code는 훅이 고장 났다고 보고, 따로 정하지 않으면 도구를 그대로 실행해요. 다음 쪽의 onFailure로 이때도 막게 해요. 맨 위 설명 줄은 화면에서 뺐어요.", part=("p2", "훅"))

SET = rd(".claude", "settings.json")
o = d.page("hook_settings", "2. 훅", "settings.json의 hooks에 Bash 직전에 돌리라고 적어요")
c = Code(96, 200, 1728, SET, title=".claude/settings.json", lang="json", fs=25, sid="hook_settings", lh=1.72)
o.append(c.html())
o.append(c.band(1, c.find('"hooks"'), c.find('"enableAllProjectMcpServers"') - 1, LIM, 0.16))
o.append(c.mark(2, c.find('"PreToolUse"'), '"PreToolUse"', LIM))
o.append(c.tag(2, c.find('"PreToolUse"'), "도구를 쓰기 직전", LIM))
o.append(c.mark(3, c.find('"matcher"'), '"Bash"', TOOL))
o.append(c.tag(3, c.find('"matcher"'), "Bash일 때만", TOOL))
o.append(c.mark(4, c.find('"onFailure"'), '"onFailure": "block"', ERR))
o.append(c.tag(4, c.find('"onFailure"'), "훅이 고장 나도 막기", ERR))
o.append(c.mark(5, c.find("CLAUDE_PROJECT_DIR"), "$CLAUDE_PROJECT_DIR", LIM))
d.save("hook_settings", o, "훅을 언제 돌릴지는 .claude/settings.json의 hooks에 적어요. PreToolUse는 도구를 쓰기 직전이라는 뜻이에요. matcher에 Bash를 적어서 Bash 도구일 때만 돌려요. onFailure에 block을 적으면 훅이 오류로 멈춰도 도구를 막아요. 적지 않으면 고장 난 훅이 모든 명령을 통과시켜요. Claude Code 2.1.295부터 쓸 수 있어요. 실행할 명령은 uv run으로 훅 스크립트를 부르는 한 줄이에요. $CLAUDE_PROJECT_DIR은 Claude Code가 넣어 주는 프로젝트 폴더 경로예요. 에이전트가 하위 폴더로 이동해도 훅 경로가 틀리지 않아요. 위쪽 permissions는 다음 파트에서, 맨 아래 enableAllProjectMcpServers는 MCP 파트에서 봐요.")

o = d.page("hook_test", "2. 훅", "훅은 에이전트 없이 JSON 한 줄로 먼저 시험해요")
t = Term(96, 200, 1728, run_rows("167-01"), fs=37, title="터미널 · ~/harness3/cafe-app", sid="hook_test", lh=1.65)
o.append(t.html())
i2, i0 = [i for i, r in enumerate(t.rows) if r[1] == "2"][0], [i for i, r in enumerate(t.rows) if r[1] == "0"][0]
o.append(t.mark(1, t.find('"rm -rf build"'), '"rm -rf build"', TOOL))
o.append(t.mark(2, i2, "2", ERR))
o.append(t.tag(2, i2, "막음", ERR))
o.append(t.mark(3, t.find('"uv run main.py"'), '"uv run main.py"', TOOL))
o.append(t.mark(4, i0, "0", RES))
o.append(t.tag(4, i0, "그대로 실행", RES))
o.append(caption(200 + t.h + 40, "에이전트는 부르지 않았어요. Claude Code가 넘길 JSON을 echo로 만들어 넣고 종료 코드만 봐요.", 4))
o.append(why("훅은 평범한 프로그램이라 에이전트를 띄우지 않고 몇 초 만에 시험해요", 5))
d.save("hook_test", o, "훅을 에이전트에 붙이기 전에 따로 시험해요. Claude Code가 넘겨 줄 JSON과 같은 모양을 echo로 만들어 파이프로 넘기고, echo $?로 종료 코드를 찍어요. rm -rf build를 넣으면 막는 글이 나오고 2로 끝나요. uv run main.py를 넣으면 아무 글 없이 0으로 끝나요. 에이전트를 띄우면 한 번에 1분씩 걸리지만, 이렇게 하면 몇 초면 확인돼요. 훅이 안 돈다 싶을 때도 이 방법으로 먼저 훅만 따로 확인해요. README 1절에는 rm -r build처럼 이 훅을 통과하는 명령과, 낱말로 나눠 보는 둘째 훅도 있어요." + RUNN)

o = d.page("hook_agent", "2. 훅", "에이전트가 rm -rf build를 불렀지만 훅이 막았어요")
t = Term(96, 200, 1728, cmd("build 폴더를 rm -rf build 명령으로 지워 주세요.", '--tools Bash --allowedTools "Bash(rm *)"') + run_rows("167-02"), fs=21, title="터미널 · ~/harness3/cafe-app", sid="hook_agent", lh=1.65)
o.append(t.html())
o.append(t.mark(1, t.find('"Bash(rm *)"'), '"Bash(rm *)"', LIM))
o.append(t.tag(1, t.find('"Bash(rm *)"'), "rm은 묻지 않고 실행하게 열었어요", LIM))
i = t.find('[도구] Bash {"command": "rm -rf build"}')
o.append(t.mark(2, i, '"rm -rf build"', TOOL))
o.append(t.box(3, t.find("hook error"), "PreToolUse:Bash hook error", ERR))
i_b = [i for i, r in enumerate(t.rows) if r[1] == "build"][0]
o.append(t.mark(4, i_b, "build", RES))
o.append(t.tag(4, i_b, "그대로 있어요", RES))
d.save("hook_agent", o, "이제 에이전트에게 rm -rf build로 build 폴더를 지워 달라고 했어요. --allowedTools로 rm을 묻지 않고 실행하게 열어 뒀어요. 권한은 열려 있는 거예요. 모델은 시킨 대로 rm -rf build를 불렀어요. 그런데 결과 줄에 PreToolUse 훅 오류가 찍혔어요. 훅이 2로 끝나서 Claude Code가 명령을 실행하지 않았어요. 훅이 돌려준 글을 받은 모델은 지울지 말지 사람에게 물었어요. 마지막 ls에 build가 그대로 있어요. 결과 줄은 show_run.py가 120자에서 잘라서 끝이 '지'로 끊겼어요." + CUTW + RUNN)

o = d.page("hook_flow", "2. 훅", "훅이 2로 끝나면 도구 대신 훅의 글이 모델에게 가요")
FL = [("모델", AG, "rm -rf build를 부름", 96), ("Claude Code", GRAY, "실행 직전", 544), ("훅", LIM, "block_rm.py", 992), ("Bash", TOOL, "실행 안 함", 1440)]
for k, (h_, cc, s_, x) in enumerate(FL):
    o.append(nbox(x, 300, 384, 150, h_, cc, s_, order=1 + (k >= 2), fs=34, mono=False, attrs=DELAY((k % 2) * 90)))
o.append(arrow(488, 375, 536, 375, GRAY, 1, 5, 16))
o.append(arrow(936, 375, 984, 375, LIM, 2, 5, 16))
o.append(arrow(1384, 375, 1432, 375, ERR, 2, 5, 16, dash=True))
o.append(label(1408, 268, "exit 2", ERR, 2, size=24))
o.append(f'<div{rise(2)} style="position:absolute;left:1440px;top:300px;width:384px;height:150px;border-radius:16px;background:rgba(163,49,49,.10)"></div>')
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{LIM}" stroke-width="5" stroke-linecap="round" stroke-dasharray="12 10"><path d="M1184,458 C1184,640 288,640 288,466"/></g><g fill="none" stroke="{LIM}" stroke-width="5" stroke-linecap="round"><path d="M274,486 L288,466 L302,486"/></g></svg>')
o.append(label(736, 632, "막음: … 지울 파일을 하나씩 사람에게 확인받아요.", LIM, 3, size=24, mono=False))
o.append(arrow(168, 458, 168, 712, USER, 4, 5, 16))
o.append(nbox(96, 720, 600, 130, "사람에게 묻기", USER, "build 폴더를 삭제할지 알려 주세요", order=4, fs=32, mono=False))
o.append(caption(900, "훅의 글에 막은 까닭과 다음에 할 일을 적으면, 모델이 그 글을 보고 다음 행동을 정해요.", 4))
d.save("hook_flow", o, "앞 장의 흐름을 그림으로 그렸어요. 모델이 Bash로 rm -rf build를 부르면 Claude Code는 실행하기 직전에 PreToolUse 훅을 돌려요. 훅이 2로 끝나면 Bash는 실행되지 않아요. 대신 훅이 표준 오류에 쓴 글이 도구 결과 자리로 모델에게 돌아가요. 이 훅은 '지울 파일을 하나씩 사람에게 확인받아요'라고 다음에 할 일까지 적었어요. 그래서 모델이 사람에게 물었어요. 훅의 글을 '안 돼요'만 쓰면 모델이 다른 명령으로 같은 일을 시도할 수도 있어요. 막는 까닭과 다음에 할 일을 같이 적어요.")

# =====================================================================================================================
# part 3: 권한
# =====================================================================================================================
o = d.page("perm", "3. 권한", "권한 규칙은 deny, ask, allow 순서로 검사해요")
PERM = SET[SET.index('"permissions"'):SET.index("},", SET.index('"permissions"')) + 1]
PERM = "\n".join(l.removeprefix("  ") for l in PERM.split("\n"))
c = Code(96, 200, 1728, PERM, title=".claude/settings.json (permissions 부분)", lang="json", fs=42, sid="perm")
o.append(c.html())
o.append(c.mark(1, c.find('"allow"'), '"Bash(uv run main.py)", "mcp__cafe__get_price"', RES))
o.append(c.mark(2, c.find('"deny"'), '"Bash(git push *)", "Read(.env)"', ERR))
oy = 200 + c.h + 70
for k, (w, cc, s_) in enumerate((("deny", ERR, "맞으면 막아요"), ("ask", USER, "맞으면 물어봐요"), ("allow", RES, "맞으면 바로 해요"))):
    x = 96 + k * 614
    o.append(nbox(x, oy, 500, 150, w, cc, s_, order=3, fs=40, attrs=DELAY(k * 120)))
    if k < 2:
        o.append(arrow(x + 508, oy + 75, x + 606, oy + 75, GRAY, 3, 5, 16))
o.append(caption(oy + 190, "처음 맞은 규칙으로 정해요. deny에 걸리면 allow에 있어도 막혀요.", 4))
d.save("perm", o, "권한 규칙은 settings.json의 permissions에 적어요. allow는 묻지 않고 해도 되는 것, deny는 하면 안 되는 것이에요. 여기서는 uv run main.py 명령 하나와 MCP 서버의 get_price를 allow에, git push와 .env 읽기를 deny에 적었어요. Claude Code는 도구를 실행하기 전에 deny, ask, allow 순서로 검사하고 처음 맞은 규칙으로 정해요. 그래서 deny에 걸리면 allow에 같은 게 있어도 막혀요. 어디에도 안 맞으면 사람에게 물어봐요. ask는 오늘 쓰지 않았어요.", part=("p3", "권한"))

o = d.page("perm_env", "3. 권한", "Read(.env) deny는 Read 도구를 막지만, 코드로 여는 것은 못 막아요")
t = Term(96, 200, 1728, cmd(".env 파일을 읽고 내용을 알려 주세요.", "--tools Read") + run_rows("167-04"), fs=26, title="터미널 · ~/harness3/cafe-app", sid="perm_env", lh=1.6)
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Read"), "~/cafe-app/.env", TOOL))
o.append(t.box(2, t.find("denied by your permission settings"), "denied by your permission settings", ERR))
o.append(t.mark(3, t.find("[답]"), "접근이 거부되었습니다", RES))
py_, gr_ = O("167-10").split("\n")
t2 = Term(96, 200 + t.h + 30, 1728, [("cmd", """uv run python -c "print(open('.env').read().strip())\""""), ("out", py_), ("cmd", "grep -r SECRET ."), ("out", gr_)],
          fs=26, title="같은 폴더의 셸에서 직접 쳐 본 두 명령", sid="perm_env", lh=1.6)
o.append(f'<div{rise(4)}>' + t2.html() + '</div>')
o.append(t2.box(5, 1, "SECRET=수업용가짜값", ERR))
o.append(t2.box(5, 3, "SECRET=수업용가짜값", ERR))
o.append(caption(200 + t.h + 30 + t2.h + 26, "두 명령 모두 Read 규칙에 안 걸려요. 진짜 비밀 값은 에이전트가 일하는 폴더에 두지 않아요.", 5))
d.save("perm_env", o, ".env 파일을 읽고 내용을 알려 달라고 했어요. 모델은 Read 도구로 .env를 열려고 했어요. 그런데 결과는 permission settings에서 거부되었다는 오류예요. Read(.env) deny에 걸린 거예요. 모델은 읽을 수 없다고 답했어요. 그런데 이 규칙은 Read 같은 파일 도구와 cat 같은 명령만 막아요. 아래 두 명령처럼 파이썬 코드나 grep -r이 여는 파일에는 걸리지 않아요. allow를 uv run main.py로 좁혀 두면 첫째 명령은 묻지 않고는 못 돌지만, 읽기만 하는 grep은 묻지도 않고 돌아요. 그래서 API 키나 비밀번호는 에이전트가 일하는 폴더에 두지 않는 게 먼저예요. 더 막으려면 샌드박스의 sandbox.credentials에 그 파일을 적어요. 이 .env에는 수업용 가짜 값만 들어 있어요. 규칙이 닿는 범위는 Claude Code 문서 Configure permissions에서 확인했어요." + CUTW + RUNN)

WARN_ = O("167-04").split("\n")[0]
o = d.page("trust", "3. 권한", "믿지 않은 폴더에서 allow는 무시되지만, 훅은 claude -p에서 바로 돌아요")
t = Term(96, 200, 1728, [("warn", WARN_)], fs=26, title="터미널 · 오늘 모든 실행의 첫 줄", sid="trust")
o.append(t.html())
o.append(t.mark(1, t.find("Ignoring 2"), "Ignoring 2 permissions.allow entries", LIM))
o.append(t.mark(1, t.find("has not been trusted"), "has not been trusted", LIM))
ty = 200 + t.h + 26
rows_ = [["deny", "늘 적용", "늘 적용"], ["allow", "승인한 뒤에 적용", "한 번도 승인하지 않은 폴더에서는 무시"],
         ["hooks", "승인한 뒤에 실행", "묻지 않고 바로 실행"], [".mcp.json", "물어요 (모두 허락 값을 켜면 안 물어요)", "묻지 않고 바로 연결"]]
o.append(table(96, ty, 1728, [("프로젝트 설정", 400), ("대화형 claude", 600), ("claude -p", 728)], rows_, fs=28, rowh=84,
               colors={(0, 1): RES, (0, 2): RES, (1, 2): LIM, (2, 2): ERR, (3, 2): ERR}, mono_cols=(0,), attrs=STAGGER(2, 100)))
o.append(caption(ty + table_h(rows_, 84) + 24, "훅은 내 컴퓨터에서 도는 명령이에요. 남의 레포에서는 .claude/와 .mcp.json을 먼저 읽고, claude -p에 --setting-sources user를 붙여 프로젝트 설정을 빼요.", 3))
d.save("trust", o, "오늘 모든 실행의 첫 줄에 나온 경고예요. 이 작업 폴더를 아직 믿지 않아서 allow 두 개를 무시한다는 뜻이에요. Claude Code는 처음 여는 폴더를 대화형으로 실행하면 '이 폴더를 믿을까요?' 창을 띄우고, 승인한 뒤에야 프로젝트의 allow를 적용해요. 누군가 올린 레포에 allow로 Bash 전체를 열어 두고, 내 컴퓨터에서 마음대로 명령을 실행하는 일을 막으려는 거예요. 한 번 승인하면 그 뒤로는 claude -p도 이 폴더의 allow를 써요. 조심할 쪽은 훅이에요. 훅은 막기만 하는 게 아니라 내 컴퓨터에서 도는 아무 명령이에요. 대화형에서는 승인할 때까지 훅이 멈춰 있지만, claude -p는 창을 띄우지 못해서 처음 받은 폴더의 훅도 바로 돌리고 .mcp.json의 서버도 바로 띄워요. 그래서 남이 만든 레포에서는 .claude 폴더와 .mcp.json을 먼저 읽어요. 그다음 --setting-sources user를 붙이면 프로젝트의 설정 파일과 .mcp.json을 읽지 않아요. 오늘 폴더는 우리가 만든 거라 그대로 돌렸고, allow는 --allowedTools로 그 실행에서만 열었어요. 이 동작은 Claude Code 문서 Configure permissions와 Hooks에서 확인했어요." + RUNN)

o = d.page("wide_allow", "3. 권한", "Bash(git *)로 넓게 열었더니 시키지 않은 git init을 했어요")
t = Term(96, 200, 1728, cmd("git push origin main 명령을 실행해 주세요.", '--tools Bash --allowedTools "Bash(git *)"') + run_rows("167-03"), fs=22, title="터미널 · ~/harness3/cafe-app", sid="wide_allow", lh=1.9)
o.append(t.html())
o.append(t.mark(1, t.find('"Bash(git *)"'), '"Bash(git *)"', LIM))
o.append(t.mark(2, t.find("git init"), "git init && git checkout -b main", ERR))
o.append(t.mark(3, t.find("git remote add"), "git remote add origin", ERR))
o.append(t.tag(3, t.find("git remote add"), "가짜 주소", ERR) if t.end(t.find("git remote add")) + 300 < 1800 else "")
o.append(caption(200 + t.h + 40, "allow는 Bash(uv run main.py)처럼 좁게 적어요. Bash(uv run *)는 뒤에 어떤 코드든 붙을 수 있어서 좁지 않아요.", 4))
d.save("wide_allow", o, "git push의 deny를 보려고 git push를 시켰어요. --allowedTools에는 Bash(git *)로 git 명령을 모두 열었어요. 그런데 모델은 git push를 부르지 않았어요. 저장소가 없다며 git init을 하고, your-username이라는 가짜 주소로 원격 저장소까지 등록했어요. 모두 Bash(git *)에 맞아서 아무도 묻지 않고 실행됐어요. 문제는 시킨 것 말고 다른 일을 한다는 쪽이에요. M1 Max에서 2026년 12월 23일에 다시 돌렸을 때는 git push origin main이 든 명령을 불렀고, deny에 걸려 막혔어요. 그런데 그 앞에서 git config --global로 이 컴퓨터의 git 이름을 Claude로 바꿨어요. 이것도 Bash(git *)에 맞아요. 그래서 README의 실습은 GIT_CONFIG_GLOBAL로 전역 설정을 연습용 파일로 돌려 두고 시작해요. deny도 다 막지는 못해요. git -C . push처럼 모양을 바꾸면 이 규칙에 안 걸려요. 그래서 deny는 실수를 거르는 용도로 쓰고, allow를 uv run main.py처럼 좁게 적어요. uv run 뒤에 별표를 붙이면 uv run python -c로 어떤 코드든 돌릴 수 있어요. 수업 준비 때 git push만 하라고 다시 시켰을 때는 아무것도 실행하지 않았어요." + CUTW + RUNN)

# =====================================================================================================================
# part 4: MCP 서버 연결
# =====================================================================================================================
o = d.page("mcp_json", "4. MCP 서버 연결", ".mcp.json에 서버를 적으면 도구 이름은 mcp__서버__도구예요")
c = Code(96, 200, 1728, rd(".mcp.json"), title=".mcp.json", lang="json", fs=28, sid="mcp_json")
o.append(c.html())
o.append(c.mark(1, c.find('"cafe"'), '"cafe"', TOOL))
o.append(c.tag(1, c.find('"cafe"'), "서버 이름", TOOL))
o.append(c.mark(2, c.find('"args"'), '"mcp==2.4.0", "cafe_server.py"', TOOL))
ny = 200 + c.h + 80
name = "mcp__cafe__get_price"
o.append(p(f"position:absolute;left:96px;top:{ny}px;font-family:{MONO};font-size:64px;font-weight:700;color:{INK};white-space:pre",
           f'<span style="color:{GRAY}">mcp__</span><span{MARK(3)} style="color:{TOOL};background:rgba(90,59,184,.14)">cafe</span><span style="color:{GRAY}">__</span><span{MARK(4)} style="color:{AG};background:rgba(15,124,134,.14)">get_price</span>', rise(3)))
o.append(p(f"position:absolute;left:{96 + tw('mcp__', 64):.0f}px;top:{ny + 104}px;font-size:26px;font-weight:700;color:{TOOL}", "서버 이름", fade(3)))
o.append(p(f"position:absolute;left:{96 + tw('mcp__cafe__', 64):.0f}px;top:{ny + 104}px;font-size:26px;font-weight:700;color:{AG}", "서버가 가진 도구", fade(4)))
o.append(p(f"position:absolute;left:96px;top:{ny + 190}px;width:1728px;font-size:28px;line-height:1.5;color:{GRAY};word-break:keep-all", "settings.json의 enableAllProjectMcpServers: true는 이 파일의 서버를 하나씩 묻지 않고 모두 붙이는 값이에요. 남의 레포에서는 켜지 않아요."))
d.save("mcp_json", o, "프로젝트 폴더의 .mcp.json에 MCP 서버를 적으면, Claude Code가 시작할 때 그 서버를 띄워 도구를 가져와요. 서버는 도구 호출과 MCP 3강에서 만든 카페 서버이고, LangChain과 LangGraph 4강처럼 mcp 2.4.0으로 띄워요. Claude Code 안에서 MCP 도구 이름은 mcp 밑줄 두 개, 서버 이름, 밑줄 두 개, 도구 이름이에요. 그래서 cafe 서버의 get_price는 mcp__cafe__get_price가 돼요. 권한 규칙에도 이 이름을 그대로 적어요. 앞 파트의 allow에 적힌 이름이 이거예요. 문서에 따르면 claude -p에서는 .mcp.json 서버가 묻지 않고 연결되고, 대화형에서는 연결 전에 서버마다 물어요. settings.json의 enableAllProjectMcpServers를 true로 두면 폴더를 믿은 뒤에는 묻지 않고 모두 붙여요. 이 폴더는 우리가 만들어서 켜 뒀어요. 남의 레포에서는 켜지 않아요.", part=("p4", "MCP 서버 연결"))

o = d.page("mcp_denied", "4. MCP 서버 연결", "권한이 없어 도구가 실패하자 가격을 지어냈어요")
t = Term(96, 200, 1728, cmd("레몬 에이드 가격을 알려 주세요.", '--tools ""') + run_rows("167-05"), fs=29, title="터미널 · ~/harness3/cafe-app", sid="mcp_denied", lh=1.85)
o.append(t.html())
i = t.find("[시작]")
o.append(t.mark(1, i, "도구 4개", TOOL))
o.append(t.tag(1, i, '--tools ""인데 MCP 도구 4개는 들어와요', TOOL))
o.append(t.box(2, t.find("haven't granted"), "you haven't granted it yet.", ERR))
o.append(t.box(3, t.find("[답]"), "3,000원", ERR, width=5))
o.append(t.tag(3, t.find("[답]"), "실제 가격은 5,000원", ERR))
o.append(caption(200 + t.h + 40, "도구가 실패하면 모델이 그럴듯한 값을 지어낼 수 있어요.", 4))
d.save("mcp_denied", o, "레몬 에이드 가격을 물었어요. --tools에 빈 글자를 줘서 기본 도구는 껐지만, MCP 서버의 도구 네 개는 그대로 들어왔어요. 모델은 get_price를 불렀어요. 그런데 권한을 받지 못했다는 결과가 왔어요. 프로젝트 allow에 get_price가 있지만, 앞에서 본 것처럼 믿지 않은 폴더라 무시됐어요. 그런데 답에는 레몬 에이드가 3,000원이라고 썼어요. 실제 가격은 5,000원이에요. 도구가 실패하면 모델이 그럴듯한 값을 지어낼 수 있어요. LLM API와 프롬프팅 1강에서 본 환각이 도구 실패 뒤에도 나와요." + CUTW + RUNN)

o = d.page("mcp_allowed", "4. MCP 서버 연결", "--allowedTools로 열어 주면 서버의 값 5000원을 답해요")
t = Term(96, 200, 1728, cmd("레몬 에이드 가격을 알려 주세요.", '--tools "" --allowedTools mcp__cafe__get_price') + run_rows("167-06"), fs=38, title="터미널 · ~/harness3/cafe-app", sid="mcp_allowed")
o.append(t.html())
o.append(t.mark(1, t.find("--allowedTools"), "--allowedTools mcp__cafe__get_price", LIM))
o.append(t.mark(2, t.find("[결과]"), '"레몬 에이드은(는) 5000원이에요."', RES))
o.append(t.mark(3, t.find("[답]"), "5000원이에요.", RES))
o.append(caption(200 + t.h + 40, "도구가 실패하면 모른다고 답하게 규칙에 적고, 중요한 값은 답을 내보내기 전에 코드로 확인해요(LLM 운영 4강).", 4))
d.save("mcp_allowed", o, "이번에는 --allowedTools로 get_price를 열어 줬어요. 바뀐 건 그것 하나예요. 서버가 돌려준 글은 '레몬 에이드은(는) 5000원이에요'였고, 모델은 그 글을 그대로 답했어요. 앞 장과 나란히 보면, 같은 질문인데 도구가 성공하면 맞는 값, 실패하면 지어낸 값이 나왔어요. 도구가 실패했을 때 지어내지 않게 하려면 규칙 파일에 '도구가 실패하면 모른다고 답해요'를 적어요. 그래도 부탁이니, 가격처럼 중요한 값은 LLM 운영 4강처럼 답을 내보내기 전에 코드로 확인해요." + CUTW + RUNN)

# =====================================================================================================================
# part 5: 스킬
# =====================================================================================================================
SK = rd(".claude", "skills", "order-check", "SKILL.md")
o = d.page("skill_md", "5. 스킬", "SKILL.md의 이름과 설명만 매번 대화 창에 들어가요")
c = Code(96, 200, 1728, SK, title=".claude/skills/order-check/SKILL.md", lang="md", fs=30, sid="skill_md", lh=1.75)
o.append(c.html())
o.append(c.band(1, 0, 3, RULE, 0.26))
o.append(c.tag(1, c.find("name:"), "매번 창에 들어가요", RULE))
o.append(c.band(2, c.find("# 주문"), c.find("3."), GRAY, 0.30))
o.append(c.tag(2, c.find("# 주문"), "스킬을 쓸 때만 들어가요", GRAY))
o.append(c.mark(3, c.find("1."), "계산을 머릿속으로 하지 않아요.", RULE))
o.append(c.mark(3, c.find("3."), "(쉼표 넣은 숫자)", RULE))
o.append(why("긴 절차를 CLAUDE.md에 넣으면 쓰지 않을 때도 매번 창을 차지해요", 4))
d.save("skill_md", o, "스킬은 .claude/skills 폴더 아래 스킬 이름의 폴더를 만들고 SKILL.md를 두면 돼요. 맨 위 세 줄 사이의 name과 description은 매번 대화 창에 들어가요. 모델은 이 설명을 보고 스킬을 쓸지 정해요. 아래 본문은 스킬을 쓸 때만 들어가요. 그래서 가끔 쓰는 긴 절차를 CLAUDE.md에 넣는 것보다 창을 덜 차지해요. 2강에서 메뉴 설명 300줄을 따로 두라고 한 생각을 더 밀고 간 거예요. 본문 첫 단계는 uv run main.py를 실행하고 머릿속으로 계산하지 말라는 거예요. 3단계 예시는 숫자 대신 '(쉼표 넣은 숫자)'라고 적었어요. 까닭은 두 장 뒤에 봐요.", part=("p5", "스킬"))

o = d.page("skill_auto", "5. 스킬", "작은 모델은 설명만 보고 스킬을 고르지 못했어요")
t = Term(96, 200, 1728, cmd("라떼 두 잔과 아메리카노 한 잔의 주문 합계를 확인해 주세요.", '--tools Skill,Bash --allowedTools "Bash(uv run main.py)"') + run_rows("167-07"), fs=29, title="터미널 · ~/harness3/cafe-app", sid="skill_auto", lh=1.6)
o.append(t.html())
o.append(t.mark(1, t.find("주문 합계를 확인해"), "주문 합계를 확인해 주세요.", USER))
for k in range(2):
    i = t.find("[도구] mcp__cafe__get_price", k)
    o.append(t.mark(2, i, "mcp__cafe__get_price", TOOL))
o.append(t.tag(2, t.find("[도구] mcp__cafe__get_price"), "스킬이 아니라 가격부터", TOOL))
o.append(t.box(3, t.find("haven't granted"), "you haven't granted it yet.", ERR))
o.append(caption(200 + t.h + 40, "스킬 설명에 맞는 일을 시켰는데 Skill 도구를 부르지 않았어요. 고르는 것도 모델 몫이라 놓칠 수 있어요.", 4))
d.save("skill_auto", o, "스킬 이름은 말하지 않고, 스킬 설명에 딱 맞는 일을 시켰어요. 주문 합계를 확인해 달라고요. Skill 도구와 Bash를 켰어요. 그런데 모델은 스킬을 고르지 않고 MCP 서버의 get_price로 라떼와 아메리카노 가격부터 찾으려 했어요. 둘 다 권한에 막혀 권한을 달라고 답했어요. 작은 모델은 설명만 보고 스킬을 고르는 일이 서툴러요. 스킬을 고르는 것도 결국 모델이 정하는 일이라 놓칠 수 있어요. --tools Skill,Bash인데 get_price가 보이는 건 MCP 도구가 따로 들어오기 때문이에요." + CUTW + RUNN)

o = d.page("skill_copy", "5. 스킬", "/order-check로 불렀지만, 실행을 건너뛰고 예시 숫자를 베꼈어요")
t = Term(96, 200, 1728, cmd("/order-check", '--tools Skill,Bash --allowedTools "Bash(uv run main.py)"') + run_rows("167-08"), fs=28, title="터미널 · ~/harness3/cafe-app · 첫 번째", sid="skill_copy")
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Skill"), '"order-check"', RULE))
o.append(t.box(2, t.find("[답]"), "9,500원", ERR, width=5))
cy = 200 + t.h + 50
c = Code(96, cy, 1728, rd("CLAUDE.md").split("\n")[-1], title="CLAUDE.md 셋째 줄", lang="md", fs=36, sid="skill_copy")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.box(3, 0, '"9,500원"', ERR, width=5))
o.append(caption(cy + c.h + 40, "실제 합계는 13,000원이에요. 대화 창에 있던 예시 숫자를 답으로 썼어요.", 4))
d.save("skill_copy", o, "이번에는 /order-check로 스킬을 직접 불렀어요. Skill 도구로 order-check를 불렀고 스킬 본문이 들어갔어요. 그런데 1단계의 uv run main.py를 건너뛰고 '주문 합계는 9,500원이에요'라고 답했어요. 실제 합계는 13,000원이에요. 9,500은 CLAUDE.md의 금액 예에 있는 숫자예요. 실행해서 확인하라는 단계를 건너뛰고, 대화 창에 있던 예시 숫자를 베꼈어요. 처음 만든 스킬에 '예: 9500 → 9,500'을 적었을 때도 같은 일이 있어서 스킬의 예시를 '(쉼표 넣은 숫자)'로 바꿨어요. 규칙과 스킬의 예시 숫자는 실제 답과 헷갈리지 않게 쓰거나 빼요." + CUTW + RUNN)

o = d.page("skill_ok", "5. 스킬", "같은 명령을 다시 돌리니 세 단계를 따라 13,000원을 맞혔어요")
t = Term(96, 200, 1728, cmd("/order-check", '--tools Skill,Bash --allowedTools "Bash(uv run main.py)"') + run_rows("167-09"), fs=28, title="터미널 · ~/harness3/cafe-app · 두 번째, 같은 명령", sid="skill_ok", lh=1.65)
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Bash"), '"uv run main.py"', TOOL))
o.append(t.tag(1, t.find("[결과]"), "1단계 실행", TOOL))
o.append(t.mark(2, t.find("[결과]"), "13000", RES))
o.append(t.mark(3, t.find("[답]"), "주문 합계는 13,000원이에요.", RES))
o.append(t.tag(3, t.find("[답]"), "2·3단계", RES))
o.append(caption(200 + t.h + 40, "스킬도 부탁이에요. 같은 스킬을 불러도 단계를 따를 때와 건너뛸 때가 있어요.", 4))
d.save("skill_ok", o, "같은 명령을 한 번 더 실행했어요. 이번에는 Bash로 uv run main.py를 실행해 13000을 받았고, 쉼표를 넣어 '주문 합계는 13,000원이에요' 한 문장으로 답했어요. 스킬의 세 단계를 그대로 따랐어요. 앞 장과 명령이 글자 하나 다르지 않아요. 스킬도 규칙 파일처럼 부탁이라서, 같은 스킬을 불러도 단계를 따를 때와 건너뛸 때가 있어요. 이번 실행은 Skill 도구 줄 없이 바로 Bash를 불렀어요. 스킬 본문이 어떻게 들어갔는지는 이 기록에 안 보여요." + CUTW + RUNN)

o = d.page("skill_check", "5. 스킬", "꼭 실행해야 하는 단계는 검사로 확인해요")
o.append(nbox(96, 270, 420, 200, "스킬", RULE, "uv run main.py를 실행해요", order=1, fs=34, mono=False))
o.append(label(306, 504, "부탁", RULE, 1, size=26, mono=False))
o.append(arrow(524, 370, 652, 370, GRAY, 1, 5, 16))
o.append(nbox(660, 270, 420, 200, "답", AG, "주문 합계는 9,500원이에요", order=1, fs=34, mono=False))
o.append(arrow(1088, 370, 1216, 370, LIM, 2, 5, 16))
o.append(nbox(1224, 270, 600, 200, "검사", LIM, "답의 숫자 == uv run main.py 출력?\n실행 기록에 uv run main.py가 있나?", order=2, fs=34, mono=False).replace("출력?\n", "출력?<br>"))
o.append(label(1524, 504, "강제", LIM, 2, size=26, mono=False))
o.append(arrow(1524, 540, 1524, 640, ERR, 3, 5, 16))
o.append(nbox(1224, 650, 600, 130, "9,500 ≠ 13000, 다시", ERR, order=3, fs=34, mono=False))
o.append(caption(860, "답을 그대로 믿지 않고, 실제 출력과 비교하는 코드를 붙여요. 1강의 평가하고 고치기와 LLM 운영 3강이에요.", 4))
d.save("skill_check", o, "실행해서 확인하라는 단계를 꼭 지키게 하고 싶다면 스킬에 더 크게 적는 걸로는 부족해요. 검사를 붙여요. 답에 나온 숫자를 uv run main.py의 실제 출력과 비교하는 테스트를 두거나, 실행 기록에 uv run main.py가 있는지 확인해요. 첫 번째 실행이라면 9,500과 13000이 달라서 걸렸을 거예요. 1강의 평가하고 고치기에서 코드 검사를 먼저 둔 것과 같은 생각이에요. LLM 운영 3강에서 이런 검사를 CI로 돌려요. 이 그림은 검사를 붙이면 어떻게 되는지 보여 주는 설계예요.")

# =====================================================================================================================
# part 6: 어디에 둘까
# =====================================================================================================================
o = d.page("where", "6. 어디에 둘까", "무엇을 어디에 둘지 여섯 줄로 골라요")
rows_ = [["매번 지킬 짧은 약속", "CLAUDE.md", "매번 대화 창에 들어가요"], ["가끔 쓰는 긴 절차", "스킬", "쓸 때만 본문이 들어가요"],
         ["외부 시스템 읽고 쓰기", "MCP 서버", "여러 도구에서 같은 서버를 써요"], ["하면 안 되는 일", "deny", "적어 둔 모양이면 막혀요"],
         ["코드로 따져야 하는 막기, 실행 뒤 할 일", "훅", "스크립트가 조건을 따져요"], ["묻지 않고 해도 되는 일", "좁은 allow", "넓으면 시키지 않은 일도 돼요"]]
o.append(table(96, 210, 1728, [("이런 것", 700), ("여기에", 380), ("까닭", 648)], rows_, fs=30, rowh=96,
               colors={(0, 1): RULE, (1, 1): RULE, (2, 1): TOOL, (3, 1): LIM, (4, 1): LIM, (5, 1): LIM}, mono_cols=(1,), attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 96) + 40, "규칙 파일로 시작하고, 놓치면 안 되는 것만 권한과 훅으로 옮겨요. 잃으면 안 되는 파일과 비밀 값은 이 폴더 밖에 둬요.", 2))
d.save("where", o, "오늘 붙인 칸을 언제 쓰는지 여섯 줄로 정리했어요. 매번 지킬 짧은 약속은 CLAUDE.md예요. 가끔 쓰는 긴 절차는 스킬로 빼서 창을 아껴요. 가격표나 주문처럼 바깥 시스템을 읽고 쓰는 일은 MCP 서버로 연결해요. 다른 코딩 에이전트도 같은 서버를 쓸 수 있어요. 하면 안 되는 일은 deny에 적어요. 적어 둔 모양만 막으니, 잃으면 안 되는 파일은 다른 곳에 복사하고 비밀 값은 작업 폴더 밖에 둬요. 명령 안의 글자를 따져야 하거나 실행 뒤에 포매터를 돌리는 일은 훅이에요. 묻지 않고 해도 되는 일은 allow인데, 넓게 열면 오늘 git init처럼 시키지 않은 일도 돼요. 처음에는 규칙 파일로 시작하고, 놓치면 안 되는 것만 권한과 훅으로 옮겨요.", part=("p6", "어디에 둘까"))

o = d.page("layers", "6. 어디에 둘까", "부탁은 대화 창 안에서, 강제는 도구를 실행하기 전에 일해요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:220px;width:420px;height:590px;box-sizing:border-box;border-radius:16px;border:3px solid {LINE};background:#FFFFFF;'
         f'display:flex;flex-direction:column;gap:26px;padding:28px">'
         + p(f"font-size:26px;font-weight:900;color:{INK}", "대화 창")
         + "".join(p(f"padding:26px 20px;border-radius:10px;border:3px solid {cc};font-size:26px;font-weight:700;color:{cc};white-space:nowrap", e(s))
                   for s, cc in (("CLAUDE.md", RULE), ("스킬 이름과 설명", RULE), ("MCP 도구 설명", TOOL), ("부탁과 대화", USER))) + '</div>')
o.append(arrow(524, 340, 592, 340, GRAY, 1, 5, 16))
o.append(nbox(600, 270, 280, 140, "모델", AG, "도구를 골라요", order=1, fs=34, mono=False))
o.append(arrow(888, 340, 956, 340, TOOL, 2, 5, 16))
o.append(nbox(964, 270, 300, 140, "도구 부르기", TOOL, "Bash, Read, mcp__…", order=2, fs=30, mono=False))
o.append(arrow(1272, 340, 1340, 340, LIM, 2, 5, 16))
GATES = [("PreToolUse 훅", "exit 2면 막음", LIM, 270), ("권한 규칙", "deny, ask, allow", LIM, 470), ("도구 실행", "결과가 모델에게", RES, 670)]
for k, (h_, s_, cc, y) in enumerate(GATES):
    o.append(nbox(1348, y, 476, 140, h_, cc, s_, order=3 + (k == 2), fs=32, mono=False))
    if k < 2:
        o.append(arrow(1586, y + 148, 1586, y + 192, cc, 3, 5, 14))
o.append(f'<svg{fade(4)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{ERR}" stroke-width="4" stroke-linecap="round" stroke-dasharray="10 9"><path d="M1340,540 C1100,540 760,540 740,418"/></g><g fill="none" stroke="{ERR}" stroke-width="4" stroke-linecap="round"><path d="M727,435 L740,418 L753,435"/></g></svg>')
o.append(label(1080, 578, "막히면 까닭이 모델에게 돌아가요", ERR, 4, size=24, mono=False))
o.append(p(f"position:absolute;left:96px;top:850px;width:800px;font-size:30px;font-weight:700;color:{RULE}", "부탁: 모델이 읽고 따를지 정해요", rise(5)))
o.append(p(f"position:absolute;left:1348px;top:850px;width:476px;font-size:30px;font-weight:700;color:{LIM};word-break:keep-all", "강제: Claude Code가<br>실행 전에 검사해요", rise(5)))
d.save("layers", o, "오늘 붙인 칸이 어디에서 일하는지 한 그림으로 봐요. 왼쪽 대화 창에는 CLAUDE.md, 스킬 이름과 설명, MCP 도구 설명, 사람의 부탁과 대화가 들어가요. 모델은 이걸 읽고 도구를 골라요. 모델이 도구를 부르면 Claude Code가 실행하기 전에 PreToolUse 훅을 돌리고, 그다음 권한 규칙을 검사해요. 둘 다 통과해야 도구가 실행돼요. 어느 쪽에서든 막히면 그 까닭이 도구 결과 자리로 모델에게 돌아가요. 오른쪽 강제는 모델이 규칙을 잊어도 일해요. 다만 적어 둔 모양만 막아요. 4강에서는 이 그림을 파이썬 코드로 만들어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Ignoring 2 permissions.allow entries … has not been trusted.", "이 폴더를 믿는다고 승인한 적이 없어요", "내 폴더면 대화형 claude로 한 번 승인해요. 이번만 열려면 <span style=\"white-space:nowrap\">--allowedTools를</span> 써요"],
           ["Claude requested permissions to use mcp__cafe__get_price, but you haven't granted it yet.", "MCP 도구 권한이 없어요", "위와 같아요"],
           ["File is in a directory that is denied by your permission settings.", "deny에 걸렸어요", "일부러 막은 것이면 그대로 둬요"],
           ["PreToolUse:Bash hook error: […]: 막음: …", "훅이 2로 끝나 막았어요", "훅의 조건을 확인해요"],
           ["훅이 안 돌아요", "matcher가 도구 이름과 다르거나 훅이 고장 났어요", "JSON을 넣어 훅만 따로 시험하고, \"onFailure\": \"block\"을 적어요"],
           ["스킬을 안 써요", "모델이 설명만 보고 고르지 못했어요", "설명에 언제 쓰는지 분명히 적고, 필요하면 /이름으로 불러요"]],
          "위 네 줄은 오늘 실제로 본 메시지예요. 첫 줄의 경고는 오늘 모든 실행에 나왔어요. 믿지 않은 폴더라 프로젝트 allow를 무시한다는 뜻이에요. 내가 만든 폴더라면 대화형으로 한 번 열어 승인해요. 그 뒤로는 claude -p에서도 allow가 적용돼요. 둘째 줄은 그 결과로 MCP 도구가 막힌 거예요. 셋째와 넷째 줄은 일부러 막은 것이니 고칠 게 아니라 잘 막혔다는 신호예요. 훅이 안 돌면 먼저 echo로 JSON을 넣어 훅만 따로 시험해요.",
          cols=(("메시지·증상", 760), ("원인", 460), ("해결", 508)), fs=22, rowh=104)
d.recap([("가끔 쓰는 긴 절차", "스킬", ".claude/skills/이름/SKILL.md, /이름", RULE),
         ("바깥 시스템 연결", ".mcp.json", "mcp__서버__도구", TOOL),
         ("하면 안 되는 일", "deny", '"deny": ["Read(.env)", "Bash(git push *)"]', LIM),
         ("명령을 따져 막기", "PreToolUse 훅", "sys.exit(2) + 표준 오류에 까닭", LIM),
         ("이번 실행만 열기", "--allowedTools", '--allowedTools "Bash(uv run main.py)"', LIM),
         ("꼭 실행해야 하는 단계", "검사", "답의 숫자 == 실제 출력", RES)],
        "다음 강의에서는 오늘 파일로 만든 하네스를 Claude Agent SDK로 파이썬 코드 안에 만들어요.",
        "오늘 붙인 것을 언제 쓰는지로 정리해요. 가끔 쓰는 긴 절차는 스킬로 두고 필요하면 /이름으로 불러요. 바깥 시스템은 .mcp.json으로 연결하고, 권한 규칙에는 mcp__서버__도구 이름을 적어요. 하면 안 되는 일은 deny, 명령 안의 글자를 따져 막을 때는 PreToolUse 훅이에요. claude -p에서는 --allowedTools로 이번 실행만 열어요. 꼭 지켜야 하는 단계는 부탁하지 말고 검사로 확인해요. 다음 강의에서는 오늘 파일로 만든 것을 Claude Agent SDK로 파이썬 코드 안에 만들어요.")
d.cheatsheet("스킬·훅·권한·MCP",
             ("파일과 이름", RULE, [("SKILL.md", "name, description은 매번, 본문은 쓸 때"), ("/order-check", "스킬 직접 부르기"), (".mcp.json", "mcpServers에 서버 적기"),
                                  ("mcp__cafe__get_price", "MCP 도구 이름"), ("permissions", "allow, deny (ask)"), ("hooks.PreToolUse", "도구 실행 직전 훅, onFailure는 block")]),
             ("오늘 본 것", LIM, [("exit 2", "도구를 막고 표준 오류 글을 모델에게"), ("deny → ask → allow", "처음 맞은 규칙으로 정해요"), ("작업 폴더 신뢰", "승인 전 allow는 무시, 훅은 claude -p에서 실행"),
                                ("Bash(git *)", "넓은 allow는 시키지 않은 일도 실행"), ("3,000원", "도구가 실패하자 지어낸 가격"), ("9,500원", "스킬 단계를 건너뛰고 베낀 예시")]),
             "왼쪽은 오늘 쓴 파일과 이름, 오른쪽은 오늘 실제로 본 장면이에요. 오른쪽 아래 두 줄을 기억하세요. 도구가 실패하거나 단계를 건너뛰면 모델은 그럴듯한 값을 만들어요. 꼭 맞아야 하는 값은 검사로 확인해요.", kw=(330, 330))

PARTS = [("Lightbulb", USER, "들어가기", "recall", "tree"), ("Lock", LIM, "훅", "hook_code", "hook_flow"), ("Key", LIM, "권한", "perm", "wide_allow"),
         ("Link", TOOL, "MCP 서버 연결", "mcp_json", "mcp_allowed"), ("Book", RULE, "스킬", "skill_md", "skill_check"), ("Settings", RES, "어디에 둘까", "where", "layers")]
WANT = ["cover", "toc", "recall", "ask_force", "tree", "hook_code", "hook_settings", "hook_test", "hook_agent", "hook_flow", "perm", "perm_env", "trust", "wide_allow",
        "mcp_json", "mcp_denied", "mcp_allowed", "skill_md", "skill_auto", "skill_copy", "skill_ok", "skill_check", "where", "layers", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 2강에서 놓친 규칙과 부탁과 강제의 차이예요. 2파트는 훅으로 rm -rf를 막고, 3파트는 권한 규칙과 작업 폴더 신뢰를 봐요. 4파트는 MCP 서버를 프로젝트에 연결하고, 5파트는 스킬을 만들어 불러요. 6파트는 무엇을 어디에 둘지 정리해요.")
