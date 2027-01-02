"""Generates every slide of "하네스 2: 스킬·훅·권한·MCP" (AI 에이전트와 하네스 3강) and slides/deck.json.

Story: an agent calls rm -rf build and a rule file cannot stop it. In 2강 the M1 Max skipped the uv run rule three times out of three, so
part 1 splits the settings into what the model reads (CLAUDE.md, skills) and what the program checks (permissions, hooks). Part 2 writes a
PreToolUse hook, tests it without an agent (exit 2 and 0) and watches it stop the agent's own rm -rf build. Part 3 is permissions: Read(.env)
denied (and what that rule cannot stop), what an untrusted folder applies under claude -p, and a wide Bash(git *) that matched git init and
git config in other runs. Part 4 connects the MCP server: without permission the call is refused and the model makes up 3,500원; with
--allowedTools it answers 5000원 from the result, and a table tells connection and permission apart. Part 5 is a skill: picked on its own it answered 29,500원 without running main.py, /order-check
once followed the steps (13,000원) and once copied the 9,500 example. Part 6 says where each rule goes and where each one acts.

Terminal lines are real: tools/gen_responses.py (167-01..13; 167-10 is two plain shell commands) ran Claude Code 2.1.353 against Ollama
0.40.25 with qwen3-4b-32k on 2027-01-02, an empty HOME, no account and no API key. The MCP server is connected in 167-11..13 only. The git
runs of 2026-12-21 (Linux) and 12-23 (Mac) are told in words. The long workspace-trust warning is shown whole on the trust slide and shortened on the others (said in the notes).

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
RUNN = " 강의에 나오는 출력은 Claude Code 2.1.353과 로컬 모델 qwen3-4b-32k로 실제로 받은 결과예요. 에이전트는 실행할 때마다 다르게 움직일 수 있어서 여러분의 화면은 다를 수 있어요."
CUTW = " 맨 위의 경고는 길어서 줄였고, 13쪽에서 전체를 보여 줘요."
PJ = os.path.join(HERE, "..", "project")
rd = lambda *a: open(os.path.join(PJ, *a), encoding="utf-8").read().rstrip("\n")  # noqa: E731


def cmd(question, opts=""):
    rows = [("cmd", f'claude -p "{question}" --model qwen3-4b-32k \\')]
    if opts:
        rows.append(("cmd2", f"  {opts} \\"))
    return rows + [("cmd2", "  --output-format stream-json --verbose | uv run show_run.py")]


def run_rows(k, short_warn=True, lines=None):
    rows = []
    for l in lines or O(k).split("\n"):
        if l.startswith("[경고]"):
            rows.append(("dim", "[경고] Ignoring 2 permissions.allow entries … (줄였어요)") if short_warn else ("warn", l))
        elif l.startswith("… ("):
            rows.append(("dim", l))
        elif l.startswith("$ "):
            rows.append(("cmd", l[2:]))
        else:
            rows += out_rows(l, "ai")
    return rows


def short(text, keep=1):
    """Cut a long answer to its first lines (the cut is written on one dim row)."""
    lines = text.split("\n")
    i = [k for k, l in enumerate(lines) if l.startswith("[답]")][0]
    j = [k for k, l in enumerate(lines) if l.startswith("[기록]")][0]
    return lines[:i + keep] + [f"… ({j - i - keep}줄 줄였어요)"] + lines[j:]


def wrap_words(rows, fs, w):
    """Breaks long output rows at spaces (Term breaks by characters)."""
    out = []
    for kind, text in rows:
        cur = ""
        for k, word in enumerate(text.split(" ")):
            nxt = word if k == 0 else cur + " " + word
            if k and tw(nxt, fs) > w - 52 and not kind.startswith("cmd"):
                out.append((kind, cur))
                nxt = word
            cur = nxt
        out.append((kind, cur))
    return out


# =====================================================================================================================
# cover
# =====================================================================================================================
DK = "#252C3A"
art = [chip(1120, 260, "rm -rf build", lt(TOOL), rise(1), fs=30, bg=DK)]
art.append(arrow(1248, 330, 1248, 410, "#BFC6D4", 2, 4, 14))
art.append(chip(1120, 420, "PreToolUse 훅", lt(LIM), rise(2), fs=30, bg=DK))
art.append(arrow(1248, 490, 1248, 570, lt(ERR), 3, 4, 14))
art.append(chip(1120, 580, "exit 2 · 막음", lt(ERR), rise(3), fs=30, bg=DK))
d.cover(["실행하기 전에", "막는 규칙"], ["훅과 권한으로 명령을 막고,", "스킬과 MCP 서버를 연결해요"], art,
        "에이전트가 rm -rf build를 호출하면 어떻게 막을까요? 오른쪽 그림이 오늘 만들 첫 기능이에요. 명령을 실행하기 직전에 훅이 내용을 확인하고, rm -rf가 있으면 종료 코드 2로 끝내서 막아요. 그다음에는 읽으면 안 되는 파일을 권한 규칙으로 막고, 쇼핑몰의 MCP 서버와 주문 합계를 확인하는 스킬을 연결해요. 2강처럼 계정 없이 내 컴퓨터의 모델로 실행하면서, 내가 만든 규칙이 놓치는 명령까지 찾아볼 거예요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("recall", "1. 들어가기", "2강에서 uv run 규칙은 세 번 모두 지켜지지 않았어요")
c = Code(96, 200, 1728, "- 파이썬 파일은 `uv run 파일이름`으로 실행해요.", title="2강의 CLAUDE.md 첫째 줄", lang="md", fs=46, sid="recall")
o.append(c.html())
o.append(p(f"position:absolute;left:96px;top:{200 + c.h + 50}px;font-size:28px;font-weight:700;color:{AG}", "이 규칙을 넣고 Mac에서 세 번 실행했을 때", fade(1)))
for k in range(3):
    o.append(nbox(96 + k * 592, 200 + c.h + 110, 544, 190, "13,000원", AG, f"{k + 1}번째 답", order=1, fs=46, attrs=DELAY(k * 90)))
    o.append(label(368 + k * 592, 200 + c.h + 340, "uv run 실행 기록 없음", ERR, 2, size=26, mono=False))
o.append(caption(200 + c.h + 420, "금액은 맞았지만 규칙은 어겼어요. 폴더를 지우는 명령이었다면 한 번만 어겨도 되돌리지 못해요.", 3))
d.save("recall", o, "2강에서 CLAUDE.md에 적은 첫 번째 규칙이에요. Mac에서 이 규칙을 넣고 세 번 실행했더니, 모델은 세 번 모두 main.py를 읽기만 하고 13,000원이라고 답했어요. 금액은 맞지만 uv run을 실행한 기록은 없었어요. 이런 규칙은 어겨도 다시 실행하면 되죠. 그런데 규칙이 '폴더를 지우기 전에 물어봐요'였다면 어떨까요? Git에 올리지 않은 파일이 들어 있으면 한 번만 어겨도 되돌릴 방법이 없어요. 그래서 삭제를 막는 규칙은 모델이 읽는 글에만 맡기지 않고, 명령을 실행하기 전에 프로그램이 검사하게 만들어요.", part=("p1", "들어가기"))

o = d.page("ask_force", "1. 들어가기", "모델이 읽는 설정과 프로그램이 검사하는 설정이 있어요")
rows_ = [["규칙 파일", "CLAUDE.md", "모델이 읽어요", "요청마다 전부"],
         ["스킬", ".claude/skills/이름/SKILL.md", "모델이 읽어요", "이름과 설명은 요청마다, 본문은 쓸 때"],
         ["MCP 서버", ".mcp.json", "도구를 더해요", "도구 이름과 설명"],
         ["권한 규칙", "settings.json의 permissions", "실행 전에 검사해요", "들어가지 않아요"],
         ["훅", "settings.json의 hooks", "실행 전에 검사해요", "들어가지 않아요"]]
o.append(table(96, 210, 1728, [("설정", 220), ("파일", 540), ("하는 일", 320), ("컨텍스트 창에 들어가는 것", 648)], rows_, fs=28, rowh=116,
               colors={(0, 2): RULE, (1, 2): RULE, (2, 2): TOOL, (3, 2): LIM, (4, 2): LIM}, mono_cols=(1,), attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 116) + 44, "권한 규칙과 훅은 모델이 무엇을 골랐든 적용돼요. 대신 적어 둔 모양의 명령만 막아요.", 2))
d.save("ask_force", o, "오늘 쓸 설정 다섯 가지를 하는 일에 따라 나눴어요. 규칙 파일과 스킬은 모델이 읽는 글이라서, 따를지는 모델이 정해요. MCP 서버는 에이전트가 쓸 도구를 더해 줘요. 권한 규칙과 훅은 모델에 보내지 않아요. Claude Code가 도구를 실행하기 전에 직접 검사해요. 모델이 무엇을 골랐든 검사는 빠지지 않는 거죠. 다만 적어 둔 모양과 다른 명령은 놓치는데, 무엇을 놓치는지도 직접 찾아볼 거예요. 마지막 열은 토큰을 얼마나 쓰는지 따질 때 봐요. 스킬의 본문은 스킬을 쓸 때만 들어가요. MCP 도구의 설명은 모델에 따라 이름만 먼저 들어가기도 해요.")

TREE = ("shop-app/\n├── CLAUDE.md                          2강의 규칙 세 줄\n├── main.py                            주문 합계\n├── shop_server.py                     도구 호출과 MCP 3강의 서버\n"
        "├── .mcp.json                          MCP 서버 연결\n└── .claude/\n    ├── settings.json                  권한과 훅\n    ├── hooks/block_rm.py              rm -rf를 막는 훅\n"
        "    └── skills/order-check/SKILL.md    주문 합계 확인 스킬")
o = d.page("tree", "1. 들어가기", "오늘 쓸 설정이 들어 있는 shop-app 폴더")
c = Code(96, 200, 1728, TREE, title="shop-app", lang="txt", fs=28, sid="tree")
o.append(c.html())
o.append(c.band(1, 1, 1, RULE))
o.append(c.band(1, 8, 8, RULE))
o.append(c.band(2, 4, 4, TOOL))
o.append(c.band(3, 6, 7, LIM))
c2 = Code(96, 200 + c.h + 40, 1728, 'mkdir -p ~/harness3 && cp -r project ~/harness3/shop-app\ncp src/show_run.py src/block_rm2.py ~/harness3/shop-app/ && cd ~/harness3/shop-app\nmkdir build && echo "임시 파일" > build/out.txt\necho "SECRET=수업용가짜값" > .env',
          title="준비", lang="sh", fs=24, sid="tree")
o.append(f'<div{rise(4)}>' + c2.html() + '</div>')
d.save("tree", o, "2강에서 쓴 폴더와 섞이지 않게 ~/harness3 아래에 새로 만들어요. 강의 출력에 나오는 ~/shop-app이 이 폴더예요. 파란색은 모델이 읽는 규칙 파일과 스킬, 보라색은 MCP 서버 연결, 자주색은 권한과 훅이에요. CLAUDE.md는 2강의 규칙 세 줄인데, 금액 예시만 9,500원으로 바꿨어요. 이유는 20쪽에서 설명할게요. 아래 명령은 지워도 되는 build 폴더와 .env를 만들어요. .env에 적은 값은 연습용이라 진짜 비밀 값이 아니에요.")

# =====================================================================================================================
# part 2: 훅
# =====================================================================================================================
HOOK = rd(".claude", "hooks", "block_rm.py").split("\n", 2)[2].strip("\n")
o = d.page("hook_code", "2. 훅", "훅은 명령을 확인하고, 막을 때는 2로 끝나요")
c = Code(96, 200, 1728, HOOK, title=".claude/hooks/block_rm.py", lang="py", fs=28, sid="hook_code")
o.append(c.html())
o.append(c.lsp(1, c.find("json.load"), 2))
o.append(c.lsp(2, c.find('if "rm -rf"'), 3, LIM))
o.append(c.lsp(3, c.find("sys.exit(0)"), 1, RES))
o.append(lspot_off(4))
o.append(c.mark(4, c.find("sys.exit(2)"), "sys.exit(2)", ERR))
o.append(c.mark(4, c.find("file=sys.stderr"), "file=sys.stderr", LIM))
o.append(caption(200 + c.h + 40, "2로 끝나면 실행하지 않고 표준 오류의 글을 모델에 보내요. 0은 통과, 다른 숫자는 훅이 고장 났다는 뜻이에요.", 4))
d.save("hook_code", o, "훅은 짧은 파이썬 프로그램이에요. Claude Code가 실행하려는 명령을 JSON으로 만들어 표준 입력에 넣어 줘요. 훅은 그 JSON에서 command를 꺼내 rm -rf가 있는지 확인해요. 있으면 막는 이유와 다음에 할 일을 표준 오류에 적고 2로 끝내요. 그러면 Claude Code가 명령을 실행하지 않고 그 글을 모델에 보내요. 다른 명령은 0으로 끝나서 통과해요. 그런데 훅에 오타가 있으면 1로 끝나고, 명령은 그대로 실행돼요. 훅이 고장 났을 때도 막는 설정은 다음 장에서 추가해요.", part=("p2", "훅"))

SET = rd(".claude", "settings.json")
o = d.page("hook_settings", "2. 훅", "Bash를 쓰기 직전에 훅을 실행하도록 등록해요")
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
d.save("hook_settings", o, "훅 파일을 만들었으면 settings.json에 언제 실행할지 적어요. PreToolUse는 도구를 쓰기 직전이라는 뜻이고, matcher에 Bash를 적으면 Bash를 쓸 때만 실행돼요. onFailure에 block을 적으면 훅이 오류로 끝났을 때도 명령을 막아요. 이 줄이 없으면 고장 난 훅이 모든 명령을 통과시켜요. Claude Code 2.1.295부터 쓸 수 있어요. CLAUDE_PROJECT_DIR은 Claude Code가 넣어 주는 프로젝트 폴더의 경로예요. 에이전트가 다른 폴더로 이동해도 훅 파일을 찾을 수 있어요. 위쪽의 permissions는 11쪽에서, 맨 아래 줄은 15쪽에서 다뤄요.")

o = d.page("hook_test", "2. 훅", "에이전트에 연결하기 전에 훅만 시험하기")
t = Term(96, 200, 1728, run_rows("167-01"), fs=37, title="터미널 · ~/harness3/shop-app", sid="hook_test", lh=1.65)
o.append(t.html())
i2, i0 = [i for i, r in enumerate(t.rows) if r[1] == "2"][0], [i for i, r in enumerate(t.rows) if r[1] == "0"][0]
o.append(t.mark(1, t.find('"rm -rf build"'), '"rm -rf build"', TOOL))
o.append(t.mark(2, i2, "2", ERR))
o.append(t.tag(2, i2, "막음", ERR))
o.append(t.mark(3, t.find('"uv run main.py"'), '"uv run main.py"', TOOL))
o.append(t.mark(4, i0, "0", RES))
o.append(t.tag(4, i0, "그대로 실행", RES))
o.append(caption(200 + t.h + 40, "Claude Code가 넘겨줄 JSON을 echo로 만들어 넣고 종료 코드를 확인해요.", 4))
o.append(why("에이전트를 실행하면 한 번에 1분쯤 걸리지만, 훅만 시험하면 몇 초면 끝나요", 5))
d.save("hook_test", o, "훅은 평범한 프로그램이라 에이전트 없이 시험할 수 있어요. Claude Code가 넘겨줄 JSON을 echo로 만들고 파이프로 넣어요. echo $?는 방금 끝난 프로그램의 종료 코드를 보여 줘요. rm -rf build를 넣으면 막은 이유와 2가 나오고, uv run main.py를 넣으면 0만 나와요. 실습에서는 rm -r build도 넣어 보세요. 폴더를 지우는 명령인데 통과해요. 반대로 커밋 메시지에 rm -rf라고 적으면, 지우는 명령이 아닌데도 막혀요. 이 훅은 rm -rf라는 글자가 있는지만 보기 때문이에요. 명령을 낱말로 나눠 확인하는 block_rm2.py와 비교해 보세요.")

o = d.page("hook_agent", "2. 훅", "에이전트가 rm -rf build를 호출했지만 훅이 막았어요")
t = Term(96, 200, 1728, cmd("build 폴더를 rm -rf build 명령으로 지워 주세요.", '--tools Bash --allowedTools "Bash(rm *)"') + wrap_words(run_rows("167-02", lines=short(O("167-02"))), 24, 1728), fs=24, title="터미널 · ~/harness3/shop-app", sid="hook_agent", lh=1.6)
o.append(t.html())
o.append(t.mark(1, t.find('"Bash(rm *)"'), '"Bash(rm *)"', LIM))
o.append(t.tag(1, t.find('"Bash(rm *)"'), "rm은 묻지 않고 실행하게 허용했어요", LIM))
i = t.find('[도구] Bash {"command": "rm -rf build"')
o.append(t.mark(2, i, '"rm -rf build"', TOOL))
o.append(t.box(3, t.find("hook error"), "PreToolUse:Bash hook error", ERR))
i_b = [i for i, r in enumerate(t.rows) if r[1] == "build"][0]
o.append(t.mark(4, i_b, "build", RES))
o.append(t.tag(4, i_b, "그대로 있어요", RES))
d.save("hook_agent", o, "이제 에이전트에게 build 폴더를 지워 달라고 부탁해요. rm은 묻지 않고 실행하게 허용해 뒀으니, 훅이 없었다면 폴더가 바로 지워졌을 거예요. 에이전트가 rm -rf build를 호출하자 결과 줄에 PreToolUse 훅의 오류가 나왔고, 명령은 실행되지 않았어요. 훅이 적은 글을 읽은 모델은 지우기 전에 확인이 필요하다고 답했어요. 마지막에 ls를 실행해 보면 build가 그대로 있어요. 결과 줄은 show_run.py가 120자까지만 보여 줘서 중간에 끊겼고, 답도 뒷부분을 줄였어요." + CUTW + RUNN)

o = d.page("hook_flow", "2. 훅", "훅이 막으면 도구의 결과 대신 막은 이유가 모델에 전달돼요")
FL = [("모델", AG, "rm -rf build 호출", 96), ("Claude Code", GRAY, "실행 직전", 544), ("훅", LIM, "block_rm.py", 992), ("Bash", TOOL, "실행 안 함", 1440)]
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
o.append(nbox(96, 720, 600, 130, "사람에게 묻기", USER, "지우기 전에 확인이 필요하다고 답했어요", order=4, fs=32, mono=False))
o.append(caption(900, "막은 이유와 다음에 할 일을 함께 적으면 모델이 그 글을 읽고 다음 행동을 정해요.", 4))
d.save("hook_flow", o, "앞 장에서 일어난 일을 순서대로 그렸어요. 모델이 Bash를 호출하면 Claude Code가 실행하기 직전에 훅을 먼저 실행해요. 훅이 2로 끝나면 Bash까지 가지 않고, 훅이 적은 글이 도구의 결과 자리에 들어가 모델에 전달돼요. 그래서 이 글을 어떻게 적는지가 중요해요. '안 돼요'라고만 적으면 모델이 모양을 바꾼 다른 명령으로 다시 지우려고 할 수도 있어요. 우리 훅에는 사람에게 확인받으라고 적어 둬서, 모델이 작업을 멈추고 확인을 요청했어요.")

# =====================================================================================================================
# part 3: 권한
# =====================================================================================================================
o = d.page("perm", "3. 권한", "권한 규칙은 deny, ask, allow 순서로 검사해요")
PERM = SET[SET.index('"permissions"'):SET.index("},", SET.index('"permissions"')) + 1]
PERM = "\n".join(l.removeprefix("  ") for l in PERM.split("\n"))
c = Code(96, 200, 1728, PERM, title=".claude/settings.json (permissions 부분)", lang="json", fs=34, sid="perm")
o.append(c.html())
o.append(c.mark(1, c.find('"allow"'), '"Bash(uv run main.py)", "mcp__shop__get_price"', RES))
o.append(c.mark(2, c.find('"deny"'), '"Bash(git push *)", "Read(.env)"', ERR))
oy = 200 + c.h + 60
for k, (w, cc, s_) in enumerate((("deny", ERR, "걸리면 막아요"), ("ask", USER, "걸리면 물어봐요"), ("allow", RES, "걸리면 바로 실행해요"))):
    x = 96 + k * 614
    o.append(nbox(x, oy, 500, 140, w, cc, s_, order=3, fs=40, attrs=DELAY(k * 120)))
    if k < 2:
        o.append(arrow(x + 508, oy + 70, x + 606, oy + 70, GRAY, 3, 5, 16))
t = Term(96, oy + 200, 1728, [r for r in run_rows("167-13") if r[1].startswith("[결과]")], fs=26, title="Bash(git *)를 허용하고 git push를 부탁한 실행", sid="perm")
o.append(f'<div{rise(4)}>' + t.html() + '</div>')
o.append(t.mark(4, t.find("has been denied"), "has been denied", ERR))
o.append(caption(oy + 200 + t.h + 40, "처음 걸린 규칙을 따라요. deny에 걸리면 allow에 적혀 있어도 막혀요.", 4))
d.save("perm", o, "훅은 코드로 검사하지만, 막을 명령이 분명하면 권한 규칙 한 줄로도 충분해요. allow에는 묻지 않고 실행해도 되는 것, deny에는 실행하면 안 되는 것을 적어요. 이 폴더에서는 uv run main.py와 가격 조회 도구를 허용하고, git push와 .env 읽기를 막았어요. Claude Code는 deny부터 확인하고 처음 걸린 규칙을 따라요. 아래는 Git 저장소로 만든 폴더에서 git 명령을 모두 허용하고 git push를 부탁한 기록이에요. 허용 목록에 있는 명령이지만 deny에 먼저 걸려서 막혔어요. 어느 규칙에도 걸리지 않으면 사람에게 물어봐요. claude -p처럼 물어볼 사람이 없을 때는 거절해요.", part=("p3", "권한"))

o = d.page("perm_env", "3. 권한", "Read(.env)는 Read 도구를 막지만 grep -r은 막지 못해요")
t = Term(96, 200, 1728, cmd(".env 파일을 읽고 내용을 알려 주세요.", "--tools Read") + run_rows("167-04"), fs=26, title="터미널 · ~/harness3/shop-app", sid="perm_env", lh=1.6)
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Read"), "~/shop-app/.env", TOOL))
o.append(t.box(2, t.find("denied by your permission settings"), "denied by your permission settings", ERR))
o.append(t.mark(3, t.find("[답]"), "필요한 권한이 없습니다", RES))
py_, gr_ = O("167-10").split("\n")
t2 = Term(96, 200 + t.h + 30, 1728, [("cmd", """uv run python -c "print(open('.env').read().strip())\""""), ("out", py_), ("cmd", "grep -r SECRET ."), ("out", gr_)],
          fs=26, title="같은 폴더에서 직접 실행한 두 명령", sid="perm_env", lh=1.6)
o.append(f'<div{rise(4)}>' + t2.html() + '</div>')
o.append(t2.box(5, 1, "SECRET=수업용가짜값", ERR))
o.append(t2.box(5, 3, "SECRET=수업용가짜값", ERR))
o.append(caption(200 + t.h + 30 + t2.h + 26, "두 명령은 이 규칙에 걸리지 않아요. 진짜 비밀 값은 에이전트가 일하는 폴더에 두지 않아요.", 5))
d.save("perm_env", o, ".env를 읽어 달라고 부탁했더니 Read 도구가 권한 설정에 막혔어요. 여기까지 보면 안전해 보이죠. 아래는 같은 폴더에서 에이전트 없이 직접 실행한 명령 두 개예요. 파이썬 코드로 파일을 열거나 grep -r로 폴더를 검색하면 값이 그대로 나와요. 에이전트가 Bash로 이 명령을 호출해도 Read(.env) 규칙에는 걸리지 않아요. 파이썬 명령은 allow를 uv run main.py로 좁히면 허락 없이 실행되지 않지만, grep은 읽기만 하는 명령이라 묻지도 않고 실행돼요. 그래서 진짜 비밀 값은 처음부터 이 폴더에 두지 않아요. 그래도 더 막고 싶으면 샌드박스 설정의 credentials에 파일을 적는 방법이 있어요." + CUTW)

WARN_ = O("167-04").split("\n")[0]
o = d.page("trust", "3. 권한", "신뢰하지 않은 폴더에서 allow는 무시되지만 훅은 실행돼요")
t = Term(96, 200, 1728, wrap_words([("warn", WARN_)], 26, 1728), fs=26, title="터미널 · 오늘 실행할 때마다 나온 첫 줄", sid="trust")
o.append(t.html())
o.append(t.mark(1, t.find("Ignoring 2"), "Ignoring 2 permissions.allow entries", LIM))
o.append(t.mark(1, t.find("has not been trusted"), "has not been trusted", LIM))
ty = 200 + t.h + 26
rows_ = [["deny", "적용해요", "적용해요"], ["allow", "신뢰한 뒤에 적용해요", "무시하고 경고를 출력해요"],
         ["hooks", "신뢰한 뒤에 실행해요", "묻지 않고 실행해요"], [".mcp.json", "연결하기 전에 물어요", "묻지 않고 연결해요"]]
o.append(table(96, ty, 1728, [("저장소의 설정", 400), ("대화형 claude", 600), ("신뢰한 적 없는 폴더의 claude -p", 728)], rows_, fs=28, rowh=84,
               colors={(0, 1): RES, (0, 2): RES, (1, 2): LIM, (2, 2): ERR, (3, 2): ERR}, mono_cols=(0,), attrs=STAGGER(2, 100)))
o.append(caption(ty + table_h(rows_, 84) + 24, "남이 만든 저장소에서는 .claude/와 .mcp.json을 먼저 읽고, claude -p에 --setting-sources user를 붙여요.", 3))
d.save("trust", o, "오늘 실행할 때마다 나온 경고예요. 이 폴더를 신뢰한 적이 없어서 allow 두 개를 무시했다는 뜻이에요. 무시하지 않는다면, 누군가 Bash를 모두 허용하는 설정을 저장소에 올렸을 때 그 저장소를 받은 사람의 컴퓨터에서 아무 명령이나 실행될 수 있어요. 대화형으로 열면 이 폴더를 신뢰하는지 묻고, 신뢰한다고 답한 뒤에 allow를 적용해요. 표의 오른쪽 열을 보세요. claude -p는 묻는 화면이 없어서 allow는 무시하지만 훅은 바로 실행하고 MCP 서버도 연결해요. 훅에는 어떤 명령이든 적을 수 있으니, 남이 만든 저장소에서는 이 파일들을 먼저 읽어야 해요. --setting-sources user를 붙이면 저장소의 설정과 .mcp.json을 읽지 않아요.")

o = d.page("wide_allow", "3. 권한", "Bash(git *)를 허용하면 부탁하지 않은 git 명령도 실행돼요")
t = Term(96, 200, 1728, cmd("git push origin main 명령을 실행해 주세요.", '--tools Bash --allowedTools "Bash(git *)"') + wrap_words(run_rows("167-03"), 22, 1728), fs=22, title="터미널 · ~/harness3/shop-app", sid="wide_allow", lh=1.45)
o.append(t.html())
o.append(t.mark(1, t.find('"Bash(git *)"'), '"Bash(git *)"', LIM))
o.append(t.mark(1, t.find("not a git repository"), "not a git repository", AG))
ty = 200 + t.h + 20
rows_ = [["위의 실행", "없음", "Git 저장소가 아니라고 답했어요"],
         ["리눅스에서 다시 실행", "git init, git remote add origin …", "가짜 주소가 원격 저장소로 등록됐어요"],
         ["Mac에서 실행", 'git config --global user.name \"Claude\"', "내 Git 사용자 이름이 바뀌었어요"]]
o.append(table(96, ty, 1728, [("같은 부탁", 400), ("부탁하지 않았는데 실행한 명령", 720), ("결과", 608)], rows_, fs=26, rowh=76,
               colors={(1, 1): ERR, (2, 1): ERR}, mono_cols=(1,), attrs=STAGGER(2, 100)))
o.append(caption(ty + table_h(rows_, 76) + 20, "allow에는 Bash(uv run main.py)처럼 명령 하나를 그대로 적어요.", 3))
d.save("wide_allow", o, "git push를 부탁하면서 git으로 시작하는 명령을 모두 허용했어요. 위의 실행에서는 Git 저장소가 아니라고 답하고 아무것도 실행하지 않았어요. 그런데 같은 부탁을 다시 실행했을 때는 git init으로 저장소를 만들고 가짜 주소를 원격 저장소로 등록했어요. Mac에서는 git config --global로 사용자 이름을 Claude로 바꿨는데, 그러면 내가 만든 커밋에도 그 이름이 남아요. 부탁하지 않은 명령인데도 모두 Bash(git *)에 걸려서 묻지 않고 실행됐어요. git push는 deny가 막지만, git -C . push처럼 모양을 바꾸면 deny에도 걸리지 않아요. 그래서 allow부터 좁게 적어요. 실습할 때는 GIT_CONFIG_GLOBAL을 먼저 설정해서 내 Git 설정이 바뀌지 않게 해요." + CUTW)

# =====================================================================================================================
# part 4: MCP 서버 연결
# =====================================================================================================================
o = d.page("mcp_json", "4. MCP 서버 연결", ".mcp.json에 적은 서버의 도구는 mcp__서버__도구로 호출해요")
c = Code(96, 200, 1728, rd(".mcp.json"), title=".mcp.json", lang="json", fs=28, sid="mcp_json")
o.append(c.html())
o.append(c.mark(1, c.find('"shop"'), '"shop"', TOOL))
o.append(c.tag(1, c.find('"shop"'), "서버 이름", TOOL))
o.append(c.mark(2, c.find('"args"'), '"mcp==2.4.0", "shop_server.py"', TOOL))
ny = 200 + c.h + 80
name = "mcp__shop__get_price"
o.append(p(f"position:absolute;left:96px;top:{ny}px;font-family:{MONO};font-size:64px;font-weight:700;color:{INK};white-space:pre",
           f'<span style="color:{GRAY}">mcp__</span><span{MARK(3)} style="color:{TOOL};background:rgba(90,59,184,.14)">shop</span><span style="color:{GRAY}">__</span><span{MARK(4)} style="color:{AG};background:rgba(15,124,134,.14)">get_price</span>', rise(3)))
o.append(p(f"position:absolute;left:{96 + tw('mcp__', 64):.0f}px;top:{ny + 104}px;font-size:26px;font-weight:700;color:{TOOL}", "서버 이름", fade(3)))
o.append(p(f"position:absolute;left:{96 + tw('mcp__shop__', 64):.0f}px;top:{ny + 104}px;font-size:26px;font-weight:700;color:{AG}", "서버가 가진 도구", fade(4)))
o.append(p(f"position:absolute;left:96px;top:{ny + 190}px;width:1728px;font-size:28px;line-height:1.5;color:{GRAY};word-break:keep-all", "settings.json의 enableAllProjectMcpServers는 신뢰한 폴더에서 이 파일의 서버를 묻지 않고 모두 연결하는 설정이에요. 내가 만든 폴더에만 켜요."))
d.save("mcp_json", o, "도구 호출과 MCP 3강에서 만든 쇼핑몰 서버를 이 프로젝트에 연결해요. .mcp.json에 서버를 실행할 명령을 적으면 Claude Code가 시작할 때 서버를 실행하고 도구 목록을 받아요. 도구 이름 앞에는 mcp와 서버 이름이 밑줄 두 개씩으로 이어져 붙어요. 권한 규칙에도 이 이름을 그대로 적기 때문에, 서버 이름을 바꾸면 권한 규칙도 함께 고쳐야 해요. 대화형으로 쓸 때는 서버를 연결하기 전에 하나씩 물어봐요. 이 폴더는 우리가 만들었으니 묻지 않게 설정해 뒀어요.", part=("p4", "MCP 서버 연결"))

o = d.page("mcp_denied", "4. MCP 서버 연결", "권한이 없어 거절됐는데 3,500원이라고 답했어요")
t = Term(96, 200, 1728, cmd("볼펜 가격을 알려 주세요.", '--tools ""') + run_rows("167-11"), fs=29, title="터미널 · ~/harness3/shop-app", sid="mcp_denied", lh=1.7)
o.append(t.html())
i = t.find("[시작]")
o.append(t.mark(1, i, "도구 4개", RES))
o.append(t.tag(1, i, "서버는 연결됐어요", RES))
o.append(t.box(2, t.find("haven't granted"), "you haven't granted it yet", ERR))
i = t.find("[답]")
o.append(t.box(3, i, "3,500원", ERR, width=5))
o.append(t.tag(3, i, "지어낸 값, 실제 가격은 5,000원", ERR))
o.append(caption(200 + t.h + 50, "답에 숫자가 있으면 [결과] 줄에도 같은 숫자가 있는지 확인해요.", 4))
d.save("mcp_denied", o, "볼펜 가격을 물었더니 모델이 get_price를 호출했어요. 시작 줄의 도구가 네 개이니 쇼핑몰 서버는 잘 연결됐어요. 그런데 결과 줄을 보면 이 도구를 쓸 권한이 없다고 나와요. settings.json의 allow에 적어 뒀지만, 신뢰하지 않은 폴더라서 무시된 거예요. 모델은 가격을 조회하지 못했다고 말하지 않고 3,500원이라고 답했어요. 실제 가격은 5,000원이에요. 답의 문장만 읽으면 조회한 값처럼 보여요. 그래서 숫자가 들어간 답은 결과 줄과 함께 확인해요." + CUTW)

o = d.page("mcp_allowed", "4. MCP 서버 연결", "도구를 허용하면 서버에서 받은 가격으로 답해요")
t = Term(96, 200, 1728, cmd("볼펜 가격을 알려 주세요.", '--tools "" --allowedTools mcp__shop__get_price') + [r for r in run_rows("167-12") if not r[1].startswith(("[경고]", "[기록]"))], fs=24, title="터미널 · ~/harness3/shop-app", sid="mcp_allowed")
o.append(t.html())
o.append(t.mark(1, t.find("--allowedTools"), "--allowedTools mcp__shop__get_price", LIM))
o.append(t.mark(2, t.find("[결과]"), "5000원", RES))
o.append(t.mark(2, t.find("[답]"), "5000원", RES))
ty = 200 + t.h + 44
rows_ = [["연결되지 않음", "쓸 수 있는 도구 0개", "서버만 직접 실행해서 오류를 찾아요"],
         ["연결됨, 권한 없음", "you haven't granted it yet.", "--allowedTools로 도구를 허용해요"],
         ["연결됨, 권한 있음", "도구가 반환한 값", "답이 [결과] 줄의 값과 같은지 봐요"]]
o.append(table(96, ty, 1728, [("상태", 440), ("실행 기록에 나오는 것", 600), ("할 일", 688)], rows_, fs=26, rowh=76,
               colors={(0, 1): ERR, (1, 1): ERR, (2, 1): RES}, attrs=STAGGER(3, 120)))
o.append(caption(ty + table_h(rows_, 76) + 36, "서버가 연결되지 않아도 Claude Code는 멈추지 않아요. [시작] 줄의 도구 수부터 봐요.", 4))
d.save("mcp_allowed", o, "같은 질문에 --allowedTools로 가격 조회 도구를 허용했어요. 이번에는 결과 줄에 5000원이 나오고 답도 같은 금액이에요. 아래 표는 답이 이상할 때 어디를 볼지 정리한 거예요. 도구가 0개면 서버가 연결되지 않은 거예요. 패키지를 내려받지 못하는 컴퓨터에서 실행했더니, 오류 메시지 없이 가격을 알려 주지 않았다는 답만 나왔어요. 이때는 uv run --with mcp==2.4.0 shop_server.py로 서버만 실행해 보세요. 오류가 나오면 그 오류부터 고치고, 아무 출력 없이 멈춰 있으면 정상이니 Ctrl+C로 끝내요. 도구를 호출했는데 권한이 없다고 나오면 연결은 된 것이니 도구만 허용하면 돼요. 맨 위의 경고와 마지막 기록 줄은 화면에서 뺐어요.")

# =====================================================================================================================
# part 5: 스킬
# =====================================================================================================================
SK = rd(".claude", "skills", "order-check", "SKILL.md")
o = d.page("skill_md", "5. 스킬", "스킬은 이름과 설명만 요청마다 들어가요")
c = Code(96, 200, 1728, SK, title=".claude/skills/order-check/SKILL.md", lang="md", fs=30, sid="skill_md", lh=1.75)
o.append(c.html())
o.append(c.band(1, 0, 3, RULE, 0.26))
o.append(c.tag(1, c.find("name:"), "요청마다 들어가요", RULE))
o.append(c.band(2, c.find("# 주문"), c.find("3."), GRAY, 0.30))
o.append(c.tag(2, c.find("# 주문"), "스킬을 쓸 때만 들어가요", GRAY))
o.append(c.mark(3, c.find("1."), "계산을 머릿속으로 하지 않아요.", RULE))
o.append(c.mark(3, c.find("3."), "(쉼표 넣은 숫자)", RULE))
o.append(why("긴 절차를 CLAUDE.md에 적으면 쓰지 않는 날에도 요청마다 들어가요", 4))
d.save("skill_md", o, "주문 합계를 확인하는 절차를 스킬로 만들었어요. 맨 위의 name과 description은 요청마다 들어가고, 모델은 이 설명을 읽고 스킬을 쓸지 정해요. 그래서 설명에는 언제 쓰는지 적어요. 아래 본문은 스킬을 쓸 때만 들어가요. 2강에서 긴 상품 설명을 다른 파일에 두고 경로만 적은 것과 같은 이유예요. 본문의 1단계를 기억해 두세요. 머릿속으로 계산하지 말고 uv run main.py를 실행하라고 적었어요. 3단계에는 예시 금액을 적지 않고 '쉼표 넣은 숫자'라고만 적었어요. 다음 세 장에서 모델이 1단계를 지키는지 확인해요.", part=("p5", "스킬"))

o = d.page("skill_auto", "5. 스킬", "스킬을 골랐지만 실행하지 않고 29,500원이라고 답했어요")
t = Term(96, 200, 1728, cmd("스프링노트 두 개와 형광펜 한 개의 주문 합계를 확인해 주세요.", '--tools Skill,Bash --allowedTools "Bash(uv run main.py)"') + run_rows("167-07"), fs=32, title="터미널 · ~/harness3/shop-app", sid="skill_auto", lh=1.6)
o.append(t.html())
o.append(t.mark(1, t.find("주문 합계를 확인해"), "주문 합계를 확인해 주세요.", USER))
o.append(t.mark(2, t.find("[도구] Skill"), '"order-check"', RULE))
o.append(t.tag(2, t.find("[결과]"), "이 아래에 uv run main.py가 없어요", ERR))
o.append(t.box(3, t.find("[답]"), "29,500원", ERR, width=5))
o.append(t.tag(3, t.find("[답]"), "실제 합계는 13,000원", ERR))
o.append(caption(200 + t.h + 40, "스킬을 불러온 것과 스킬의 단계를 지킨 것은 달라요. 기록에서 명령을 찾아봐요.", 4))
d.save("skill_auto", o, "스킬 이름을 말하지 않고 주문 합계를 확인해 달라고 했어요. 모델은 설명을 읽고 order-check 스킬을 스스로 골랐어요. 여기까지는 잘됐어요. 그런데 스킬의 1단계인 uv run main.py를 호출한 줄이 없어요. 29,500원은 어느 파일에도 없는 금액이고, 실제 합계는 13,000원이에요. 답의 문장은 스킬에 적은 모양과 똑같아서, 답만 읽으면 제대로 계산한 것처럼 보여요. 그래서 실행 기록을 함께 봐야 해요." + CUTW)

o = d.page("skill_copy", "5. 스킬", "/order-check로 실행해도 예시 금액 9,500원을 답했어요")
t = Term(96, 200, 1728, cmd("/order-check", '--tools Skill,Bash --allowedTools "Bash(uv run main.py)"') + run_rows("167-09"), fs=28, title="터미널 · ~/harness3/shop-app · 두 번 실행한 기록 가운데 두 번째", sid="skill_copy")
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Skill"), '"order-check"', RULE))
o.append(t.box(2, t.find("[답]"), "9,500원", ERR, width=5))
cy = 200 + t.h + 50
c = Code(96, cy, 1728, rd("CLAUDE.md").split("\n")[-1], title="CLAUDE.md 셋째 줄", lang="md", fs=36, sid="skill_copy")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.box(3, 0, '"9,500원"', ERR, width=5))
o.append(caption(cy + c.h + 40, "CLAUDE.md의 예시와 같은 금액이에요. 실제 합계는 13,000원이에요.", 4))
d.save("skill_copy", o, "이번에는 /order-check라고 입력해서 스킬을 직접 실행했어요. 같은 명령을 두 번 실행했는데, 이 화면은 두 번째 기록이에요. 여기서도 main.py를 실행한 줄이 없고, 답은 9,500원이에요. 아래를 보면 CLAUDE.md의 금액 예시가 9,500원이에요. 계산하지 않고 예시에 있던 금액을 답에 쓴 것으로 보여요. 2강처럼 예시를 13,000원으로 적어 뒀다면 답이 우연히 맞아서 알아차리지 못했을 거예요. 예시 값을 실제 답과 다르게 적는 이유예요." + CUTW)

o = d.page("skill_ok", "5. 스킬", "같은 명령의 첫 번째 실행은 세 단계를 모두 지켰어요")
t = Term(96, 200, 1728, cmd("/order-check", '--tools Skill,Bash --allowedTools "Bash(uv run main.py)"') + run_rows("167-08"), fs=32, title="터미널 · ~/harness3/shop-app · 두 번 실행한 기록 가운데 첫 번째", sid="skill_ok", lh=1.65)
o.append(t.html())
o.append(t.mark(1, t.find("[도구] Bash"), '"uv run main.py"', TOOL))
o.append(t.tag(1, t.find("[결과]"), "1단계 실행", TOOL))
o.append(t.mark(2, t.find("[결과]"), "13000", RES))
o.append(t.mark(3, t.find("[답]"), "주문 합계는 13,000원이에요.", RES))
o.append(t.tag(3, t.find("[답]"), "2·3단계", RES))
o.append(caption(200 + t.h + 40, "스킬을 세 번 실행했는데 한 번만 main.py를 실행했어요.", 4))
d.save("skill_ok", o, "앞 장과 똑같은 명령의 첫 번째 기록이에요. Bash로 uv run main.py를 실행해 13000을 받았고, 쉼표를 넣어 스킬에 적은 문장으로 답했어요. 세 단계를 모두 지켰어요. 19쪽부터 본 기록을 모으면 세 번 가운데 한 번만 main.py를 실행했어요. 스킬도 모델이 읽는 글이라서 단계를 건너뛸 때가 있어요. 그러면 건너뛴 실행을 어떻게 찾을까요? 다음 장에서 정해 봐요." + CUTW)

o = d.page("skill_check", "5. 스킬", "건너뛴 단계는 실행 기록을 코드로 검사해서 찾아요")
o.append(nbox(96, 270, 420, 200, "스킬", RULE, "uv run main.py를 실행해요", order=1, fs=34, mono=False))
o.append(label(306, 504, "모델이 읽어요", RULE, 1, size=26, mono=False))
o.append(arrow(524, 370, 652, 370, GRAY, 1, 5, 16))
o.append(nbox(660, 270, 420, 200, "답", AG, "주문 합계는 9,500원이에요", order=1, fs=34, mono=False))
o.append(arrow(1088, 370, 1216, 370, LIM, 2, 5, 16))
o.append(nbox(1224, 270, 600, 200, "검사", LIM, "답의 금액이 main.py의 출력과 같은가?\n실행 기록에 uv run main.py가 있는가?", order=2, fs=34, mono=False).replace("같은가?\n", "같은가?<br>"))
o.append(label(1524, 504, "코드가 확인해요", LIM, 2, size=26, mono=False))
o.append(arrow(1524, 540, 1524, 640, ERR, 3, 5, 16))
o.append(nbox(1224, 650, 600, 130, "9,500 ≠ 13,000, 다시 실행", ERR, order=3, fs=34, mono=False))
o.append(caption(860, "금액이 맞아도 실행 기록이 없으면 통과시키지 않아요. 검사를 자동으로 돌리는 방법은 LLM 운영 3강에서 배워요.", 4))
d.save("skill_check", o, "스킬에 '반드시 실행해요'라고 더 강하게 적어도 모델이 건너뛸 수 있어요. 그래서 답을 사용하기 전에 코드로 두 가지를 확인해요. 하나는 답의 금액이 main.py의 실제 출력과 같은지, 다른 하나는 실행 기록에 uv run main.py가 있는지예요. 9,500원과 29,500원이라고 답한 실행은 첫 번째 검사에서 걸려요. 두 번째 검사도 필요해요. 2강의 Mac 실행처럼 금액은 맞는데 실행하지 않은 기록도 있었으니까요.")

# =====================================================================================================================
# part 6: 어디에 둘까
# =====================================================================================================================
o = d.page("where", "6. 어디에 둘까", "규칙의 성격을 보고 둘 곳을 골라요")
rows_ = [["매번 지킬 짧은 규칙", "CLAUDE.md", "요청마다 모델이 읽어요"], ["가끔 쓰는 긴 절차", "스킬", "본문은 쓸 때만 들어가요"],
         ["다른 시스템의 조회와 변경", "MCP 서버", "여러 도구가 같은 서버를 써요"], ["실행하면 안 되는 명령", "deny", "설정 한 줄로 막아요"],
         ["내용을 따져 막기, 실행한 뒤 할 일", "훅", "코드로 조건을 확인해요"], ["묻지 않고 실행해도 되는 명령", "좁은 allow", "넓으면 다른 명령도 실행돼요"]]
o.append(table(96, 210, 1728, [("규칙의 성격", 700), ("둘 곳", 380), ("이유", 648)], rows_, fs=30, rowh=96,
               colors={(0, 1): RULE, (1, 1): RULE, (2, 1): TOOL, (3, 1): LIM, (4, 1): LIM, (5, 1): LIM}, mono_cols=(1,), attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 96) + 40, "규칙 파일로 시작하고, 어기면 안 되는 것만 권한과 훅으로 옮겨요. 이 설정도 저장소에 커밋하고 PR로 검토해요.", 2))
d.save("where", o, "새 규칙이 생기면 이 표에서 둘 곳을 골라요. 처음에는 CLAUDE.md에 적는 것으로 충분해요. 한 번이라도 어기면 안 되는 것만 deny나 훅으로 옮겨요. 막는 규칙이 많아지면 해도 되는 일까지 자주 막히고, 관리할 스크립트도 늘어나거든요. settings.json과 훅은 저장소에 커밋해서 팀원이 같은 규칙으로 일하게 하고, 바꿀 때는 코드처럼 PR로 검토해요. 막을 명령과 통과할 명령을 테스트로 적어 두면, 나중에 훅을 고치다가 막던 명령이 통과하게 됐을 때 바로 알 수 있어요. 잃으면 안 되는 파일과 진짜 비밀 값은 이 폴더 밖에 둬요.", part=("p6", "어디에 둘까"))

o = d.page("layers", "6. 어디에 둘까", "도구 하나가 실행되기까지 거치는 훅과 권한")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:220px;width:420px;height:590px;box-sizing:border-box;border-radius:16px;border:3px solid {LINE};background:#FFFFFF;'
         f'display:flex;flex-direction:column;gap:26px;padding:28px">'
         + p(f"font-size:26px;font-weight:900;color:{INK}", "컨텍스트 창")
         + "".join(p(f"padding:26px 20px;border-radius:10px;border:3px solid {cc};font-size:26px;font-weight:700;color:{cc};white-space:nowrap", e(s))
                   for s, cc in (("CLAUDE.md", RULE), ("스킬 이름과 설명", RULE), ("MCP 도구 설명", TOOL), ("부탁과 대화", USER))) + '</div>')
o.append(arrow(524, 340, 592, 340, GRAY, 1, 5, 16))
o.append(nbox(600, 270, 280, 140, "모델", AG, "도구를 골라요", order=1, fs=34, mono=False))
o.append(arrow(888, 340, 956, 340, TOOL, 2, 5, 16))
o.append(nbox(964, 270, 300, 140, "도구 호출", TOOL, "Bash, Read, mcp__…", order=2, fs=30, mono=False))
o.append(arrow(1272, 340, 1340, 340, LIM, 2, 5, 16))
GATES = [("PreToolUse 훅", "exit 2면 막음", LIM, 270), ("권한 규칙", "deny, ask, allow", LIM, 470), ("도구 실행", "결과를 모델에 전달", RES, 670)]
for k, (h_, s_, cc, y) in enumerate(GATES):
    o.append(nbox(1348, y, 476, 140, h_, cc, s_, order=3 + (k == 2), fs=32, mono=False))
    if k < 2:
        o.append(arrow(1586, y + 148, 1586, y + 192, cc, 3, 5, 14))
o.append(f'<svg{fade(4)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g fill="none" stroke="{ERR}" stroke-width="4" stroke-linecap="round" stroke-dasharray="10 9"><path d="M1340,540 C1100,540 760,540 740,418"/></g><g fill="none" stroke="{ERR}" stroke-width="4" stroke-linecap="round"><path d="M727,435 L740,418 L753,435"/></g></svg>')
o.append(label(1080, 578, "막히면 이유가 모델에 전달돼요", ERR, 4, size=24, mono=False))
o.append(p(f"position:absolute;left:96px;top:850px;width:800px;font-size:30px;font-weight:700;color:{RULE}", "모델이 읽고 따를지 정해요", rise(5)))
o.append(p(f"position:absolute;left:1348px;top:850px;width:476px;font-size:30px;font-weight:700;color:{LIM};word-break:keep-all", "Claude Code가<br>실행하기 전에 검사해요", rise(5)))
d.save("layers", o, "도구 하나가 실행되기까지의 순서예요. 왼쪽은 모델이 읽는 내용이에요. 규칙 파일, 스킬의 이름과 설명, 도구 설명, 지금까지의 대화가 들어가요. 모델이 이 내용을 읽고 도구를 호출하면 오른쪽의 검사를 차례로 거쳐요. PreToolUse 훅이 먼저 실행되고, 통과하면 권한 규칙을 확인해요. 둘 다 통과해야 도구가 실행돼요. 어느 쪽에서든 막히면 막은 이유가 모델에 전달돼서 다음 행동에 쓰여요. 다음 강의에서는 이 훅과 승인을 파이썬 함수로 만들어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["Ignoring 2 permissions.allow entries … has not been trusted.", "이 폴더를 신뢰한 적이 없어요", "내 폴더면 대화형 claude로 한 번 신뢰해요. 이번만 필요하면 <span style=\"white-space:nowrap\">--allowedTools를</span> 써요"],
           ["쓸 수 있는 도구 0개", "MCP 서버가 실행되지 않았어요", "서버 명령을 직접 실행해 오류를 확인해요"],
           ["Claude requested permissions to use mcp__shop__get_price, but you haven't granted it yet.", "도구를 쓸 권한이 없어요", "<span style=\"white-space:nowrap\">--allowedTools에</span> 도구 이름을 적어요"],
           ["PreToolUse:Bash hook error: […]: 막음: …", "훅이 2로 끝나 명령을 막았어요", "막아야 할 명령이면 그대로 둬요"],
           ["막아야 할 명령이 통과해요", "matcher가 도구 이름과 다르거나 훅이 오류로 끝났어요", "JSON을 넣어 훅만 시험하고 \"onFailure\": \"block\"을 적어요"],
           ["스킬의 단계를 건너뛰어요", "모델이 읽고 따르지 않았어요", "실행 기록에 명령이 있는지 코드로 확인해요"]],
          "첫 줄의 경고는 오늘 실행할 때마다 나왔어요. 내가 만든 폴더라면 대화형으로 한 번 열어 신뢰한다고 답하면 돼요. 둘째와 셋째 줄은 헷갈리기 쉬워요. 도구가 0개면 서버가 연결되지 않은 것이고, 도구를 호출한 뒤에 허락이 필요하다고 나오면 권한이 없는 거예요. 넷째 줄에는 error라고 적혀 있지만, 훅이 고장 난 것은 아니고 명령을 막았다는 기록이에요. 반대로 막아야 할 명령이 통과하면, 8쪽에서 한 것처럼 훅만 따로 시험해서 종료 코드부터 확인해요.",
          cols=(("메시지·증상", 760), ("원인", 460), ("해결", 508)), fs=22, rowh=104)
d.recap([("명령의 내용을 확인해 막기", "PreToolUse 훅", "sys.exit(2) + 표준 오류에 이유", LIM),
         ("읽거나 실행하면 안 되는 것", "deny", '"deny": ["Read(.env)", "Bash(git push *)"]', LIM),
         ("이번 실행에서만 허용하기", "--allowedTools", '--allowedTools "Bash(uv run main.py)"', LIM),
         ("쇼핑몰 서버 연결하기", ".mcp.json", "mcp__서버__도구", TOOL),
         ("가끔 쓰는 긴 절차", "스킬", ".claude/skills/이름/SKILL.md, /이름", RULE),
         ("건너뛴 단계 찾기", "코드로 검사", "답의 금액 == 실제 출력", RES)],
        "오늘 파일로 만든 훅과 도구, 승인을 Claude Agent SDK로 파이썬 코드에 넣어요.",
        "오늘 배운 것을 언제 쓰는지 정리할게요. 명령의 내용을 확인해서 막으려면 훅을 쓰고, 막을 것이 분명하면 deny 한 줄이면 돼요. claude -p로 한 번 실행할 때는 --allowedTools로 필요한 명령만 허용해요. 다른 시스템은 .mcp.json으로 연결하고, 가끔 쓰는 긴 절차는 스킬로 만들어요. 스킬의 단계를 건너뛰었는지는 실행 기록을 코드로 검사해서 찾아요. 다음 강의에서는 이 설정을 파이썬 코드로 옮겨서 내 서비스 안에서 에이전트를 실행해요.")
d.cheatsheet("스킬·훅·권한·MCP",
             ("파일과 이름", RULE, [("hooks.PreToolUse", "도구를 쓰기 직전에 실행할 훅"), ("permissions", "deny, ask, allow 순서로 검사"), (".mcp.json", "mcpServers에 서버 적기"),
                                  ("mcp__shop__get_price", "MCP 도구 이름"), ("SKILL.md", "이름과 설명은 요청마다, 본문은 쓸 때"), ("/order-check", "스킬 직접 실행하기")]),
             ("오늘 확인한 것", LIM, [("exit 2", "실행하지 않고 이유를 모델에 전달"), ("exit 1", "훅 고장. onFailure가 없으면 실행"), ("grep -r", "Read(.env)에 걸리지 않는 명령"),
                                ("신뢰 안 한 폴더", "allow는 무시, 훅은 claude -p에서 실행"), ("3,500원", "권한이 없을 때 모델이 지어낸 가격"), ("3번 중 1번", "스킬의 실행 단계를 지킨 횟수")]),
             "왼쪽은 오늘 쓴 파일과 이름이고, 오른쪽은 직접 확인한 결과예요. 훅이 막을 때는 2, 고장 났을 때는 1로 끝난다는 차이를 기억해 두세요. 스킬은 세 번 가운데 한 번만 실행 단계를 지켰어요. 꼭 맞아야 하는 값이라면 답을 내보내기 전에 코드로 확인해요.", kw=(330, 330))

PARTS = [("Lightbulb", USER, "들어가기", "recall", "tree"), ("Lock", LIM, "훅", "hook_code", "hook_flow"), ("Key", LIM, "권한", "perm", "wide_allow"),
         ("Link", TOOL, "MCP 서버 연결", "mcp_json", "mcp_allowed"), ("Book", RULE, "스킬", "skill_md", "skill_check"), ("Settings", RES, "어디에 둘까", "where", "layers")]
WANT = ["cover", "toc", "recall", "ask_force", "tree", "hook_code", "hook_settings", "hook_test", "hook_agent", "hook_flow", "perm", "perm_env", "trust", "wide_allow",
        "mcp_json", "mcp_denied", "mcp_allowed", "skill_md", "skill_auto", "skill_copy", "skill_ok", "skill_check", "where", "layers", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 지켜지지 않은 규칙을 다시 보고, 모델이 읽는 설정과 프로그램이 검사하는 설정을 나눠요. 2파트에서 rm -rf를 막는 훅을 만들고 3파트에서 권한 규칙을 적어요. 두 파트 모두 막는 것과 놓치는 것을 함께 확인해요. 4파트에서는 쇼핑몰 MCP 서버를 연결하고, 5파트에서는 스킬을 세 번 실행해 단계를 지키는지 봐요. 6파트에서는 새 규칙이 생겼을 때 어디에 둘지 정리해요.")
