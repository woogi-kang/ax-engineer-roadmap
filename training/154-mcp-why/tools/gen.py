"""Generates every slide of "MCP는 왜 생겼나" (도구 호출과 MCP 2강) and slides/deck.json.

Story: lesson 1's price tool lives inside one Python loop. Part 1 counts the glue code when three apps want three sets
of tools (3×3=9) and what one agreement changes (3+3=6), then what the agreement does and does not fix. Part 2 names
the three roles (host, client, server) and the stdio pipe between them. Part 3 is what a server offers (tools,
resources, prompts) and who picks each, with the capabilities the real server announced. Part 4 builds the ten-line
server and a client, and shows the 1.x import error. Part 5 taps the pipe with tee and reads the six real JSON-RPC
lines pair by pair, then a print() that breaks the pipe. Part 6 is the 2026-07-28 envelope: a request without
clientCapabilities, an old-style request without _meta, the old handshake still answered, and why sessions went away.
Part 7 is real servers and a company tool opened once.

Every output is real: tools/gen_responses.py (README, 154-01..04) and tools/gen_slides_extra.py (154-05..08) ran the
Python MCP SDK mcp 2.4.0. No model is called in this lesson. The JSON shown pretty is the same line as in 154-02,
re-indented with json; the notes say so.

Colors, the same in all five decks of 도구 호출과 MCP: user question orange (OR), model and its answer teal (TEAL),
tool call purple (PUR), tool result and the server green (GR), tool description and schema slate (SLATE), JSON-RPC
messages and the client blue (BL), errors red (RED), settings, permissions and the _meta envelope magenta (MAG).

Stageshow principles (SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: a diagram, a code card or the JSON; labels sit on the thing as leader tags
2. a request and its reply share one id; the pair is marked in one color on both sides (annotations: direction)
3. the N×M and N+M drawings are one scene that morphs (same ids, magic transition), not two pictures
4. real strings only where the story is: the six wire lines are shown whole once, then each pair alone
5. a comparison changes one thing (with and without clientCapabilities, with and without _meta, print to stdout and stderr)
Usage: python3 tools/gen.py slides
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403


_out_rows = out_rows


def out_rows(text, kind="out", keep=None):
    """llmdeck.out_rows, but a line that says "isError": false is a success, so it keeps its color instead of red."""
    return [(kind if k == "err" and ('"isError": false' in t or '"isError":false' in t) else k, t) for k, t in _out_rows(text, kind, keep)]

d = Deck(sys.argv[1], "MCP는 왜 생겼나", subject="도구 호출과 MCP", n=2)
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
Q, A, CALL, RES, DESC, RPC, ERR, SET = OR, TEAL, PUR, GR, SLATE, BL, RED, MAG
SRV = GR
RUNM = " 출력은 모델 없이 파이썬 MCP SDK mcp 2.4.0으로 실제로 실행한 결과예요."
PRETTY = " 오른쪽 JSON은 154-02의 실제 한 줄을 json 모듈로 줄만 나눠 다시 찍었어요."


def src(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read().rstrip("\n")


def pj(o, ind=0, width=56, key_w=0):
    """Pretty JSON: a dict or list that fits width stays on one line. key_w is the room its key and the comma take, when
    the caller must not wrap (the pairs of part 5)."""
    one = json.dumps(o, ensure_ascii=False, separators=(", ", ": "))
    if not isinstance(o, (dict, list)) or len(one) + ind + abs(key_w) <= width:
        return [one]
    items = list(o.items()) if isinstance(o, dict) else [(None, v) for v in o]
    out = ["{" if isinstance(o, dict) else "["]
    for k, (key, v) in enumerate(items):
        sub = pj(v, ind + 2, width, len(json.dumps(key, ensure_ascii=False)) + 3 if key_w and key is not None else key_w and 1)
        sub[0] = (json.dumps(key, ensure_ascii=False) + ": " if key is not None else "") + sub[0]
        if k < len(items) - 1:
            sub[-1] += ","
        out += ["  " + l for l in sub]
    out.append("}" if isinstance(o, dict) else "]")
    return out


def side(c, order, i, text, color, x=None, w=None, size=26):
    return tag(x or (c.x + c.w + 28), c.y(i), e(text), color, order, size, w=w)


def line(order, x1, y1, x2, y2, color, width=4, dash=False, attrs=""):
    da = ' stroke-dasharray="10 8"' if dash else ""
    return (f'<svg{fade(order) if order else ""}{attrs} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<path{da} d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linecap="round"/></svg>')


def big(html_, size=28):
    """nbox writes its small line at 22px; on a roomy diagram it reads better larger."""
    return html_.replace("font-size:22px", f"font-size:{size}px")


def curve(order, x1, y1, cx1, cx2, cy, x2, y2, color, dash=False):
    """An arrow that dips below the boxes between its ends."""
    a = math.atan2(y2 - cy, x2 - cx2)
    h = " ".join(f"{x2 - 18 * math.cos(a + k):.0f},{y2 - 18 * math.sin(a + k):.0f}" for k in (-0.45, 0.45)).split(" ")
    da = ' stroke-dasharray="12 10"' if dash else ""
    return (f'<svg{fade(order)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path{da} d="M{x1},{y1} C{cx1},{cy} {cx2},{cy} {x2},{y2}"/>'
            f'<path d="M{h[0]} L{x2},{y2} L{h[1]}"/></g></svg>')


def hits(t, needle):
    return [(i, n) for i, (_, row) in enumerate(t.rows) for n in range(row.count(needle))]


WIRE = O("154-02").split("\n")
WJ = [json.loads(l) for l in WIRE]

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, y in enumerate((260, 400, 540)):
    art.append(p(f"position:absolute;left:1120px;top:{y}px;width:150px;height:70px;border-radius:14px;background:#252C3A;border:3px solid #F2B66D", "", rise(1)))
    art.append(p(f"position:absolute;left:1560px;top:{y}px;width:150px;height:70px;border-radius:14px;background:#252C3A;border:3px solid #7EE787", "", rise(1)))
    art.append(line(2, 1270, y + 35, 1400, 435, "#8FB3FF", 3))
    art.append(line(2, 1460, 435, 1560, y + 35, "#8FB3FF", 3))
art.append(p(f"position:absolute;left:1400px;top:385px;width:60px;height:100px;border-radius:12px;background:#8FB3FF", "", rise(2)))
art.append(p(f"position:absolute;left:1340px;top:640px;width:180px;text-align:center;font-family:{MONO};font-size:34px;font-weight:700;color:#8FB3FF", "3 + 3", fade(3)))
d.cover(["MCP는", "왜 생겼나"], ["도구를 한 번 만들어", "어느 앱에서나 써요"], art,
        "1강에서 만든 가격 도구는 우리 파이썬 루프 안에서만 쓸 수 있었어요. 오른쪽 그림의 왼쪽 세 칸은 도구를 쓰고 싶은 앱, 오른쪽 세 칸은 도구를 가진 쪽이에요. 가운데 파란 기둥 하나로 모두 이어지는 게 오늘 볼 MCP예요. 오늘은 모델을 한 번도 부르지 않아요. 대신 1강의 가격 도구를 열 줄짜리 MCP 서버로 바꾸고, 앱과 서버 사이를 실제로 오가는 JSON 여섯 줄을 한 줄씩 읽어요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
APPS = [("agent_loop.py", A), ("Claude Code", A), ("회사 챗봇", A)]
SRVS = [("카페 도구", SRV), ("GitHub", SRV), ("데이터베이스", SRV)]
YS = (260, 470, 680)


def scene(o, hub):
    for k, ((a, ca), (s_, cs), y) in enumerate(zip(APPS, SRVS, YS)):
        o.append(nbox(96, y, 420, 120, a, ca, tid=f"app{k}", fs=36, mono=k == 0))
        o.append(nbox(1404, y, 420, 120, s_, cs, tid=f"srv{k}", fs=36, mono=False))
    if not hub:
        for a_y in YS:
            for s_y in YS:
                o.append(line(1, 524, a_y + 60, 1396, s_y + 60, ERR, 3, attrs=STAGGER(1, 40) if False else ""))
        o.append(label(960, 872, "3 × 3 = 9", ERR, 2, size=48))
    else:
        o.append(f'<div id="hub" style="position:absolute;left:860px;top:260px;width:200px;height:540px;box-sizing:border-box;border-radius:20px;background:{RPC};'
                 f'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">'
                 + p(f"font-family:{MONO};font-size:44px;font-weight:900;color:#FFFFFF", "MCP")
                 + p("font-size:28px;line-height:1.35;color:#FFFFFF;text-align:center", "주고받는<br>말 하나") + '</div>')
        for y in YS:
            o.append(line(1, 524, y + 60, 852, y + 60, RPC, 4))
            o.append(line(1, 1068, y + 60, 1396, y + 60, RPC, 4))
        o.append(label(960, 872, "3 + 3 = 6", RPC, 2, size=48))


o = d.page("nxm", "1. 들어가기", "앱마다 도구마다 연결 코드를 따로 짜면 곱으로 늘어요")
scene(o, False)
o.append(tag(96, 846, "↑ 1강의 TOOLS 표와 루프를 앱마다 다시", ERR, 2, size=30, lead=False))
d.save("nxm", o, "1강의 도구를 다른 곳에서도 쓰고 싶다고 해 봐요. 왼쪽은 도구를 쓰고 싶은 앱이에요. 1강의 agent_loop.py, Claude Code, 회사 챗봇이에요. 오른쪽은 도구를 가진 쪽이에요. 우리 카페 도구, GitHub, 회사 데이터베이스예요. 지금 방식이면 앱마다 도구 설명을 만들고, 이름으로 함수를 찾고, 결과를 돌려주는 코드를 도구 묶음마다 짜야 해요. 앱 세 개와 도구 묶음 세 개면 연결 코드가 아홉 벌이에요. 앱이나 도구가 하나 늘 때마다 줄이 한 묶음씩 늘어요. 그림의 앱과 도구 이름은 예시예요.", part=("p1", "들어가기"))

o = d.page("nplusm", "1. 들어가기", "주고받는 말을 하나로 정하면 각자 한 번씩만 맞추면 돼요", transition="magic")
scene(o, True)
o.append(tag(96, 846, "↑ 앱은 MCP 클라이언트를 한 번", A, 2, size=30, lead=False))
o.append(tag(1404, 846, "↑ 도구는 MCP 서버를 한 번", SRV, 2, size=30, lead=False))
d.save("nplusm", o, "이번에는 가운데에 약속 하나를 둬요. 앱은 이 약속대로 묻는 법을 한 번만 익히고, 도구를 가진 쪽은 이 약속대로 답하는 법을 한 번만 익혀요. 그러면 연결은 앱 세 번과 도구 세 번, 여섯 번이에요. 이 약속이 MCP, Model Context Protocol이에요. 앱 쪽을 MCP 클라이언트, 도구 쪽을 MCP 서버라고 불러요. 회사가 데이터베이스 MCP 서버를 하나 만들어 두면 Claude Code도 회사 챗봇도 그대로 붙여 써요. 오늘 4파트에서 1강의 가격 도구를 이 서버로 만들어요.")

rr = [["메시지 모양: JSON-RPC 한 줄 (5파트)", "도구가 실제로 무슨 일을 하는지"],
      ["무엇을 주는지 묻기: server/discover", "모델이 도구를 잘 고를지 (1강의 설명 쓰기)"],
      ["도구 목록 받기: tools/list", "서버를 믿어도 되는지 (5강)"],
      ["도구 부르기: tools/call", "실행 전에 사람에게 물을지 (5강)"]]
o = d.page("usbc", "1. 들어가기", "MCP는 말하는 방법을 맞춰요. 도구가 믿을 만한지는 몰라요")
o.append(table(96, 210, 1728, [("MCP가 맞춰 주는 것", 864), ("맞춰 주지 않는 것", 864)], rr, fs=32, rowh=120,
               colors={(i, 0): RPC for i in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "USB-C가 꽂는 모양을 맞춰도 충전기가 불량일 수 있는 것과 같아요.", 2))
d.save("usbc", o, "MCP를 흔히 AI 앱의 USB-C라고 불러요. 꽂는 모양이 하나라서 어느 기기에나 꽂히는 것처럼, MCP를 맞춘 서버는 어느 호스트에나 붙어요. 왼쪽이 MCP가 정해 둔 것이에요. 메시지는 JSON-RPC라는 모양의 한 줄이고, 처음에 무엇을 주는지 묻고, 도구 목록을 받고, 도구를 불러요. 오른쪽은 MCP가 정해 주지 않는 것이에요. 도구가 실제로 무엇을 하는지, 설명이 정직한지, 실행 전에 사람에게 물을지는 여전히 우리가 판단해요. 오른쪽 아래 두 줄은 5강에서 직접 겪어 봐요.")

# =====================================================================================================================
# part 2: 세 역할
# =====================================================================================================================
o = d.page("roles", "2. 세 역할", "호스트 안에 서버마다 클라이언트가 하나씩 있어요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:220px;width:1728px;height:340px;box-sizing:border-box;border-radius:22px;border:4px solid {INK};background:#FFFFFF"></div>')
o.append(p(f"position:absolute;left:128px;top:236px;font-size:28px;font-weight:900;color:{INK}", "호스트 · Claude Code, 챗봇 앱, 내 파이썬 프로그램", fade(1)))
o.append(big(nbox(140, 320, 360, 190, "모델", A, "도구를 부를지 정해요", order=1, fs=38, mono=False), 26))
for k, x in enumerate((720, 1080, 1440)):
    o.append(big(nbox(x, 320, 340, 190, "클라이언트", RPC, f"서버 {k + 1}과만 말해요", order=2, fs=36, mono=False), 26))
    o.append(big(nbox(x, 720, 340, 170, ("카페", "GitHub", "데이터베이스")[k] + " 서버", SRV, "도구, 리소스, 프롬프트", order=3, fs=34, mono=False), 26))
    o.append(line(3, x + 170, 518, x + 170, 712, RPC, 4))
o.append(label(630, 636, "JSON-RPC (stdio 또는 HTTP)", RPC, 3, size=28))
o.append(line(2, 508, 415, 712, 415, A, 4, dash=True))
o.append(caption(920, "서버가 셋이면 클라이언트도 셋이에요. 모델은 서버와 직접 말하지 않아요.", 4))
d.save("roles", o, "MCP에는 역할이 셋 있어요. 호스트는 사람이 쓰는 앱이에요. Claude Code, 챗봇 화면, 오늘 짤 파이썬 프로그램이 모두 호스트가 될 수 있어요. 클라이언트는 호스트 안에서 서버 하나와 말을 주고받는 부분이에요. 서버가 셋이면 클라이언트도 셋이에요. 서버는 도구나 자료를 가진 쪽이에요. 모델은 서버와 직접 말하지 않아요. 호스트가 서버에서 받은 도구 목록을 모델에게 건네고, 모델이 부탁하면 클라이언트가 서버에 대신 물어요. 1강의 루프에서 내 코드가 하던 일을 클라이언트가 맡은 거예요.", part=("p2", "세 역할"))

STD = 'server = StdioServerParameters(command=sys.executable, args=["server.py"])'
o = d.page("stdio", "2. 세 역할", "stdio에서는 호스트가 서버를 하위 프로그램으로 켜요")
c = Code(96, 200, 1728, STD, title="client.py", fs=36, lh=1.7, sid="stdio")
o.append(c.html())
o.append(c.mark(1, 0, 'args=["server.py"]', SRV))
y0 = 200 + c.h + 70
o.append(big(nbox(96, y0, 520, 330, "client.py", RPC, "호스트이자 클라이언트", order=2, fs=44), 30))
o.append(big(nbox(1304, y0, 520, 330, "server.py", SRV, "하위 프로그램", order=2, fs=44), 30))
o.append(arrow(624, y0 + 105, 1296, y0 + 105, RPC, 3, 5, 18))
o.append(label(960, y0 + 105, "표준 입력 stdin · 요청 한 줄", RPC, 3, size=30))
o.append(arrow(1296, y0 + 225, 624, y0 + 225, SRV, 4, 5, 18))
o.append(label(960, y0 + 225, "표준 출력 stdout · 답 한 줄", SRV, 4, size=30))
o.append(caption(y0 + 380, "인터넷도 포트도 없어요. 같은 컴퓨터의 두 프로그램이 파이프로 한 줄씩 주고받아요.", 5, size=34))
d.save("stdio", o, "서버와 말을 주고받는 길은 두 가지예요. 오늘 쓰는 stdio는 호스트가 서버를 자기 아래 프로그램으로 직접 켜는 방식이에요. client.py의 이 한 줄이 지금 이 파이썬으로 server.py를 켜라는 뜻이에요. 그다음 서버의 표준 입력으로 요청을 한 줄씩 쓰고, 서버는 표준 출력으로 답을 한 줄씩 써요. 터미널에서 키보드로 입력하고 화면으로 출력을 보던 그 두 통로예요. 같은 컴퓨터 안이라 주소도 포트도 필요 없어요. 다른 컴퓨터의 서버에 붙는 HTTP 방식은 4강에서 봐요.")

# =====================================================================================================================
# part 3: 서버가 주는 세 가지
# =====================================================================================================================
rr = [[f'<b style="color:{CALL}">도구</b> tools', "모델이 부를지 정해요", "get_price, place_order", "1~3강"],
      [f'<b style="color:{RES}">리소스</b> resources', "앱이 골라 대화에 넣어요", "menu://today", "4강"],
      [f'<b style="color:{Q}">프롬프트</b> prompts', "사람이 메뉴에서 골라요", "review_reply", "4강"]]
o = d.page("three", "3. 서버가 주는 세 가지", "도구는 모델이, 리소스는 앱이, 프롬프트는 사람이 골라요")
o.append(table(96, 220, 1728, [("서버가 주는 것", 440), ("누가 고르나", 520), ("카페 서버의 예", 520), ("만드는 강의", 248)], rr, fs=34, rowh=150,
               mono_cols=(2,), attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rr, 150) + 60, "셋을 나눈 까닭은 하나예요. 언제 쓸지를 누가 정하느냐가 달라요.", 2))
d.save("three", o, "MCP 서버가 줄 수 있는 것은 세 가지예요. 도구는 1강에서 본 그것이라 질문을 본 모델이 부를지 정해요. 리소스는 오늘의 메뉴판 같은 읽을 자료라, 모델이 아니라 앱이 골라서 대화에 넣어요. 프롬프트는 미리 만들어 둔 요청문이에요. 사람이 앱 메뉴에서 리뷰 답장 쓰기 같은 것을 골라 시작해요. 오늘은 도구만 만들고, 리소스와 프롬프트는 4강에서 만들어요. 표의 카페 서버 이름은 3강과 4강에서 실제로 만드는 이름이에요.", part=("p3", "서버가 주는 세 가지"))

o = d.page("caps", "3. 서버가 주는 세 가지", "열 줄짜리 서버도 첫 답에서 세 가지를 다 알려요")
t = Term(96, 196, 1100, out_rows("\n".join(pj(WJ[1])), "json"), fs=22, lh=1.62, title="server/discover의 답", sid="caps")
o.append(t.html())
for k, (w, col) in enumerate((("prompts", Q), ("resources", RES), ("tools", CALL))):
    i = t.find(f'"{w}"')
    o.append(t.mark(1 + k, i, f'"{w}"', col))
o.append(t.mark(4, t.find("supportedVersions"), '["2026-07-28"]', SET))
o.append(side(t, 1, t.find('"prompts"'), "프롬프트를 줄 수 있어요", Q, size=24))
o.append(side(t, 2, t.find('"resources"'), "리소스를 줄 수 있어요", RES, size=24))
o.append(side(t, 3, t.find('"tools"'), "도구를 줄 수 있어요", CALL, size=24))
o.append(side(t, 4, t.find("supportedVersions"), "알아듣는 명세 판", SET, size=24))
o.append(caption(196 + t.h + 24, "listChanged는 목록이 바뀌면 알려 줄 수 있다는 뜻이에요. 오늘은 이름만 알아 둬요.", 5))
d.save("caps", o, "클라이언트가 처음 보내는 질문 server/discover의 실제 답이에요. capabilities 칸에 이 서버가 줄 수 있는 것이 적혀 있어요. 우리 서버에는 도구 하나뿐인데도 prompts, resources, tools가 다 있어요. SDK가 세 가지를 모두 받을 준비를 해 두기 때문이에요. supportedVersions는 이 서버가 알아듣는 명세 판이에요. 오늘 따르는 2026-07-28판이에요. cacheScope와 ttlMs는 답을 저장해 둬도 되는지 알려 주는 힌트라 이름만 알아 둬요." + PRETTY.replace("오른쪽", "왼쪽") + RUNM)

# =====================================================================================================================
# part 4: 열 줄짜리 서버
# =====================================================================================================================
SV = src("server.py")
o = d.page("server_code", "4. 열 줄짜리 서버", "1강의 get_price 위에 @mcp.tool() 한 줄을 얹어요")
c = Code(96, 196, 1180, SV, title="server.py", fs=24, sid="server_code")
o.append(c.html())
o.append(c.mark(1, 0, "MCPServer", SRV))
o.append(c.mark(1, 2, 'MCPServer("cafe")', SRV))
o.append(side(c, 1, 2, "서버 하나", SRV))
o.append(c.mark(2, c.find("@mcp.tool()"), "@mcp.tool()", CALL))
o.append(side(c, 2, c.find("@mcp.tool()"), "아래 함수를 도구로 등록", CALL))
o.append(c.band(3, c.find("def get_price"), c.find("def get_price") + 4, DESC, 0.18))
o.append(side(c, 3, c.find("def get_price") + 2, "1강과 같은 함수", DESC))
o.append(c.mark(4, c.find("mcp.run()"), "mcp.run()", SRV))
o.append(side(c, 4, c.find("mcp.run()") - 1, "stdio로 열고 기다려요", SRV))
o.append(why("도구를 서버로 빼 두면 어느 호스트든 이 파일을 그대로 켜서 써요", 5))
d.save("server_code", o, "src/server.py예요. MCPServer로 cafe라는 서버를 하나 만들어요. 함수 위의 @mcp.tool()처럼 @로 시작하는 줄을 데코레이터라고 해요. 지금은 아래 함수를 이 서버의 도구로 등록한다는 표시로 읽으면 돼요. 함수는 1강의 get_price와 같아요. 1강처럼 함수 이름, 타입 힌트, docstring이 도구 설명이 돼요. mcp.run()은 아무것도 안 적으면 stdio로 열려서 요청을 기다려요. 그래서 이 파일을 혼자 켜면 아무것도 안 찍고 멈춰 있는 게 정상이에요. 끌 때는 Ctrl+D로 입력을 닫아요. Windows는 Ctrl+Z를 누르고 Enter예요. 글자를 기다리는 중이라 Ctrl+C는 한 번으로 안 꺼질 수 있어요.", part=("p4", "열 줄짜리 서버"))

CL = src("client.py")
o = d.page("client_code", "4. 열 줄짜리 서버", "Client로 서버를 켜고 도구 목록을 받아 불러요")
c = Code(96, 196, 1100, CL, title="client.py", fs=22, sid="client_code")
o.append(c.html())
rows = [("cmd", "uv run client.py")] + out_rows(O("154-01"))
t = Term(1232, 196, 592, rows, fs=fit_fs(rows, 592, 20), lh=1.9, title="터미널", sid="client_code")
o.append(t.html())
o.append(c.mark(1, c.find("async with Client"), "Client(server)", RPC))
o.append(t.mark(1, 1, "2026-07-28", SET))
o.append(c.mark(2, c.find("list_tools"), "await client.list_tools()", RPC))
o.append(t.mark(2, 2, "get_price", CALL))
o.append(c.mark(3, c.find("call_tool"), 'await client.call_tool("get_price", {"menu": "라떼"})', CALL))
o.append(t.mark(3, 3, "라떼은(는) 4500원이에요.", RES))
o.append(tag(1232, 196 + t.h + 50, "async, await는 MCP 함수를 부르는 모양으로만 기억해요", GRAY, 4, size=28, w=592))
d.save("client_code", o, "src/client.py는 호스트 겸 클라이언트예요. Client에 서버를 켜는 방법을 주고 async with로 열면, 서버를 켜고 첫 인사까지 해 줘요. 첫 줄은 서로 맞춘 명세 판이에요. list_tools로 도구 목록을 받고, call_tool로 도구 이름과 인자를 보내 결과를 받아요. 1강의 TOOLS[name](**args) 자리에 call_tool이 들어왔어요. 함수가 같은 파일에 없어도 이름과 인자만으로 부를 수 있어요. async와 await는 기다리는 동안 다른 일을 할 수 있게 하는 문법인데, 지금은 MCP 함수 앞에는 await를 붙이고 async def 안에서 쓴다는 것만 알면 돼요." + RUNM)

o = d.page("old_sdk", "4. 열 줄짜리 서버", "인터넷의 FastMCP 예제는 1.x라서 2.4.0에서 멈춰요")
c = Code(96, 200, 1728, "from mcp.server.fastmcp import FastMCP", title="인터넷의 옛 예제", fs=40, lh=1.6, sid="old_sdk")
o.append(c.html())
o.append(c.mark(1, 0, "fastmcp import FastMCP", ERR))
t = Term(96, 200 + c.h + 30, 1728, out_rows(O("154-07")), fs=30, lh=1.55, title="mcp 2.4.0에서 실행하면", sid="old_sdk")
o.append(t.html())
o.append(t.box(2, 0, "No module named 'mcp.server.fastmcp'", lt(ERR)))
o.append(t.mark(3, t.find("from mcp.server.mcpserver import MCPServer"), "from mcp.server.mcpserver import MCPServer", SRV))
fx = Code(96, 200 + c.h + 30 + t.h + 30, 1728, "from mcp.server.mcpserver import MCPServer\nmcp = MCPServer(\"cafe\")", title="고치기", fs=40, lh=1.6, sid="old_sdk")
o.append(f'<div{rise(4)}>' + fx.html() + '</div>')
d.save("old_sdk", o, "MCP 예제를 검색하면 from mcp.server.fastmcp import FastMCP로 시작하는 코드가 많이 나와요. SDK 1.x 시절의 이름이에요. 2.x에서 FastMCP가 MCPServer로 바뀌어서, 2.4.0에서 실행하면 ModuleNotFoundError가 나요. 다행히 오류 글이 친절해요. 새 이름과 불러오는 줄, 옮겨 가는 안내 문서 주소까지 알려 줘요. 1.x 코드를 그대로 돌리고 싶으면 mcp를 2보다 낮은 판으로 고정하라는 말도 있어요. 이 과목은 2.4.0의 이름만 써요." + RUNM)

# =====================================================================================================================
# part 5: 오가는 말 보기
# =====================================================================================================================
SP = src("spy.py").split("\n")
SPY = [l for l in SP if l.startswith("SPY =")][0]
o = d.page("spy", "5. 오가는 말 보기", "서버 앞뒤에 tee를 끼워 오가는 줄을 파일에 남겨요")
c = Code(96, 200, 1728, SPY, title="spy.py", fs=32, lh=1.7, sid="spy")
o.append(c.html())
y0 = 200 + c.h + 120
box_ = [("Client", RPC, 96), ("tee", GRAY, 540), ("server.py", SRV, 984), ("tee", GRAY, 1428)]
for k, (h, col, x) in enumerate(box_):
    o.append(nbox(x, y0, 396, 160, h, col, order=1 + (k > 0), fs=40))
    if k < 3:
        o.append(arrow(x + 404, y0 + 80, x + 436, y0 + 80, SRV if k == 2 else RPC, 2, 4, 12))
o.append(svgpath("back", "M1626,%d C1626,%d 294,%d 294,%d" % (y0 - 8, y0 - 70, y0 - 70, y0 - 8)))
o.append(f'<svg{WIPE(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M1626,{y0 - 8} L1626,{y0 - 38} Q1626,{y0 - 58} 1606,{y0 - 58} L314,{y0 - 58} Q294,{y0 - 58} 294,{y0 - 38} L294,{y0 - 8}" fill="none" stroke="{SRV}" stroke-width="4" stroke-dasharray="10 8"/><path d="M283,{y0 - 23} L294,{y0 - 8} L305,{y0 - 23}" fill="none" stroke="{SRV}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>')
o.append(big(nbox(762, y0 + 280, 396, 150, "wire.log", SET, "오간 줄이 모두 여기에", order=3, fs=38)))
for x in (738, 1626):
    o.append(arrow(x, y0 + 168, 960 + (x - 960) * 0.25, y0 + 272, SET, 3, 4, 14, dash=True))
d.save("spy", o, "클라이언트와 서버 사이를 오가는 줄을 보고 싶어요. spy.py는 서버를 바로 켜지 않고 작은 셸 명령으로 감싸요. tee는 받은 글을 그대로 다음으로 넘기면서 파일에도 한 부 적는 명령이에요. 클라이언트가 보낸 줄은 앞의 tee를 지나며 wire.log에 적히고 서버로 가요. 서버의 답은 뒤의 tee를 지나며 적히고 클라이언트로 돌아가요. 클라이언트와 서버는 사이에 누가 끼었는지 몰라요. shlex.quote는 파이썬 경로에 빈칸이나 역슬래시가 있어도 셸이 그대로 읽게 따옴표로 감싸는 함수예요. macOS와 리눅스, Windows의 Git Bash에서 돌아가요.", part=("p5", "오가는 말 보기"))

o = d.page("six", "5. 오가는 말 보기", "도구 한 번 부르는 데 오간 줄은 여섯 개, 요청과 답 세 쌍이에요")
rows = [("cmd", "uv run spy.py")] + [("json", l) for l in WIRE]
t = Term(96, 196, 1728, rows, fs=22, lh=1.48, title="터미널", sid="six")
o.append(t.html())
starts = [i for i, (_, s) in enumerate(t.rows) if s.startswith('{"jsonrpc"')]
for k, i in enumerate(starts):
    od = 1 + k // 2
    o.append(t.mark(od, i, '"id":%d' % (k // 2 + 1), RPC))
    if k % 2 == 0:
        m_ = WJ[k]["method"]
        o.append(t.mark(od, i, f'"method":"{m_}"', RPC))
    else:
        o.append(t.mark(od, i, '"result"', RES))
o.append(caption(196 + t.h + 32, "모든 줄이 \"jsonrpc\":\"2.0\"으로 시작해요. 요청과 답은 같은 id로 짝을 지어요.", 4))
d.save("six", o, "spy.py를 실행하면 wire.log에 남은 줄을 그대로 찍어요. 여섯 줄이에요. 클릭할 때마다 같은 id를 가진 요청과 답 한 쌍을 칠해요. 1번은 server/discover, 2번은 tools/list, 3번은 tools/call이에요. 모든 줄은 JSON-RPC라는 약속의 모양이라 jsonrpc 2.0으로 시작해요. 요청에는 method와 params가, 답에는 result가 있어요. 한 줄이 아주 길죠. 다음 장부터 한 쌍씩 줄을 나눠서 읽어요." + RUNM, part=None)


def pair(sid, title, k, marks_req, marks_res, notes, ttl=("요청", "답"), width=64, part_=None, fs=20, lh=1.5):
    o = d.page(sid, "5. 오가는 말 보기", title)
    req = out_rows("\n".join(pj(WJ[k], width=width, key_w=1)), "json")
    res = out_rows("\n".join(pj(WJ[k + 1], width=width, key_w=1)), "json")
    while 52 + 16 + max(len(req), len(res)) * fs * lh + 18 > 760 and fs > 15:
        fs -= 1
    t1 = Term(96, 196, 846, req, fs=fs, lh=lh, title=f"{ttl[0]} · id {k // 2 + 1}", sid=sid)
    t2 = Term(978, 196, 846, res, fs=fs, lh=lh, title=f"{ttl[1]} · id {k // 2 + 1}", sid=sid)
    o += [t1.html(), t2.html()]
    for od, needle, col in marks_req:
        for i, n in hits(t1, needle)[:1]:
            o.append(t1.mark(od, i, needle, col, nth=n))
    for od, needle, col in marks_res:
        for i, n in hits(t2, needle)[:1]:
            o.append(t2.mark(od, i, needle, col, nth=n))
    return o, t1, t2


o, t1, t2 = pair("discover", "처음에는 서버가 무엇을 주는지 물어요", 0,
                 [(1, '"server/discover"', RPC), (2, '"_meta"', SET)], [(3, '"supportedVersions"', SET), (3, '"capabilities"', SRV)], "")
o.append(caption(196 + max(t1.h, t2.h) + 28, "요청에는 봉투(_meta)가, 답에는 지원하는 판과 줄 수 있는 것이 들어 있어요.", 4))
d.save("discover", o, "첫 쌍이에요. 클라이언트는 다짜고짜 도구를 부르지 않고, 먼저 server/discover로 서버가 무엇을 하는지 물어요. 요청의 params 안에 _meta라는 칸이 있어요. 판 번호, 클라이언트 이름, 클라이언트가 할 수 있는 일 세 가지가 들어 있어요. 2026-07-28판은 이걸 모든 요청에 붙이는데, 6파트에서 이 봉투를 자세히 봐요. 답에는 알아듣는 판과, 3파트에서 본 줄 수 있는 것 목록이 와요. clientInfo의 mcp와 0.1.0은 SDK가 넣는 기본 이름이에요." + PRETTY.replace("오른쪽 JSON은", "두 칸의 JSON은").replace("한 줄을", "줄을") + RUNM)

o = d.page("list", "5. 오가는 말 보기", "tools/list의 답에 1강에서 모델에게 준 설명이 들어 있어요")
req = out_rows("\n".join(pj(WJ[2], width=64, key_w=1)), "json")
tl = WJ[3]["result"]["tools"]
res = out_rows("\n".join(pj(tl)), "json")
t1 = Term(96, 196, 760, req, fs=18, lh=1.9, title="요청 · id 2", sid="list")
t2 = Term(886, 196, 938, res, fs=26, title="답 · id 2 · result의 tools 칸", sid="list")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, t1.find('"tools/list"'), '"tools/list"', RPC))
o.append(t2.mark(2, t2.find('"name"'), '"get_price"', CALL))
o.append(t2.mark(2, t2.find('"description"'), '"메뉴 이름을 받아 가격을 알려 줘요."', DESC))
o.append(t2.mark(3, t2.find('"inputSchema"'), '"inputSchema"', DESC))
o.append(t2.tag(3, t2.find('"inputSchema"'), "1강의 parameters", DESC, size=28))
o.append(t2.mark(4, t2.find('"outputSchema"'), '"outputSchema"', RES))
o.append(t2.tag(4, t2.find('"outputSchema"'), "결과의 모양 (3강)", RES, size=28))
o.append(caption(196 + max(t1.h, t2.h) + 28, "호스트는 이 목록을 받아 1강처럼 모델에게 넘겨요.", 5))
d.save("list", o, "두 번째 쌍은 도구 목록이에요. 오른쪽은 답의 tools 칸만 옮겼어요. 이름, 설명, 인자 모양이 있어요. 1강에서 ollama 패키지가 만들어 모델에게 보낸 설명과 거의 같은 모양이고, 칸 이름만 parameters에서 inputSchema로 달라요. 호스트는 이 목록을 받아 모델에게 넘겨요. outputSchema는 결과가 어떤 모양인지 알려 줘요. 지금은 글자 칸 result 하나인데, 3강에서 Pydantic 모델을 돌려주면 칸이 늘어요." + PRETTY.replace("오른쪽 JSON은", "두 칸의 JSON은").replace("한 줄을", "줄을") + RUNM)

o, t1, t2 = pair("call", "tools/call로 이름과 인자를 보내고 결과를 받아요", 4,
                 [(1, '"tools/call"', RPC), (2, '"arguments": {"menu": "라떼"}', CALL)],
                 [(3, '"content"', RES), (4, '"structuredContent"', RES), (4, '"isError": false', RES)], "", width=58, fs=21, lh=1.65)
o.append(caption(196 + max(t1.h, t2.h) + 40, "1강의 tool_calls와 role: tool 메시지가 MCP에서는 이 한 쌍이에요.", 5, size=32))
d.save("call", o, "세 번째 쌍이 진짜 도구 호출이에요. 요청에 도구 이름 get_price와 인자 menu 라떼를 담아 보내요. 1강에서 모델이 돌려준 tool_calls의 name과 arguments와 같은 내용이에요. 답의 content는 사람과 모델이 읽을 글이고, structuredContent는 같은 결과를 프로그램이 바로 쓸 JSON으로 준 거예요. isError가 false면 도구가 제대로 끝났다는 뜻이에요. 실패하면 true가 오는데, 3강에서 일부러 실패시켜 봐요." + PRETTY.replace("오른쪽 JSON은", "두 칸의 JSON은").replace("한 줄을", "줄을") + RUNM)

PR = 'print("가격을 찾아요:", menu)'
o = d.page("print", "5. 오가는 말 보기", "stdio 서버에서 print()를 하면 클라이언트가 그 줄을 못 읽어요")
o6 = O("154-06").split("\n")
keep6 = o6[:4] + [f"… ({len(o6) - 7}줄 줄였어요)"] + [l.strip() for l in o6[-3:-1]]
rows = [("cmd", "uv run client.py")] + out_rows("\n".join(keep6))
t = Term(96, 196, 1728, rows, fs=20, lh=1.75, title=f"터미널 · get_price 안에 {PR}", sid="print")
o.append(t.html())
o.append(t.box(1, t.find("Failed to parse"), "Failed to parse JSONRPC message from server", lt(ERR)))
o.append(t.mark(2, t.find("input_value"), "input_value='가격을 찾아요: 라떼'", ERR))
fy = 196 + t.h + 30
fx = Code(96, fy, 1000, "import sys  # 파일 맨 위에 적어요\n\n" + PR.replace(")", ", file=sys.stderr)"), title="고치기", fs=32, lh=1.55, sid="print")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
t2 = Term(1136, fy, 688, out_rows(O("154-08")), fs=fit_fs(out_rows(O("154-08")), 688, 23), lh=1.7, title="고친 뒤", sid="print")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(4, 3, "가격을 찾아요: 라떼", GRAY))
o.append(caption(fy + max(fx.h, t2.h) + 30, "stdout은 JSON-RPC만 다니는 길이에요. 서버의 기록은 stderr로 보내요.", 4, size=34))
d.save("print", o, "서버 도구 안에 확인용 print 한 줄을 넣고 client.py를 다시 돌렸어요. 결과는 나왔지만 Failed to parse JSONRPC message from server가 찍혀요. print가 쓴 가격을 찾아요 라떼가 stdout으로 나가서, 클라이언트가 그 줄을 JSON-RPC 메시지로 읽으려다 실패했어요. 운이 나쁘면 진짜 답이 뒤섞여 연결이 깨져요. 서버에서 무언가 찍고 싶으면 파일 맨 위에 import sys를 적고, print에 file=sys.stderr를 붙여 표준 오류로 보내요. 고친 뒤에는 오류 없이 끝나고, 그 줄은 터미널에 기록으로만 보여요. 고친 서버는 임시 폴더의 사본이에요. 트레이스백 가운데 줄과 맨 끝의 안내 주소 한 줄은 줄였어요." + RUNM)

# =====================================================================================================================
# part 6: 2026-07-28판
# =====================================================================================================================
NOCAPS = '''echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_price","arguments":{"menu":"라떼"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28"}}}' | uv run server.py'''
o = d.page("no_caps", "6. 2026-07-28판", "판 번호와 할 수 있는 일은 꼭 있어야 서버가 받아 줘요")
rows = [("cmd", NOCAPS)] + out_rows(O("154-03"))
t = Term(96, 200, 1728, rows, fs=25, lh=1.9, title="터미널", sid="no_caps")
o.append(t.html())
o.append(t.mark(1, t.find('"2026-07-28"'), '"2026-07-28"', SET))
i = t.find("missing")
o.append(t.box(2, i, "missing the required envelope key(s)", lt(ERR)))
o.append(t.mark(3, t.find("clientCapabilities", 0 if "clientCapabilities" in t.rows[i][1] else 0), "clientCapabilities", SET))
ky = 200 + t.h + 40
keys = [("protocolVersion", "명세 판 번호", "2026-07-28", "옛 방식 요청으로 읽어요"), ("clientInfo", "클라이언트 이름과 판", '{"name": "mcp", ...}', "받아 줘요. 넣기를 권해요"),
        ("clientCapabilities", "클라이언트가 할 수 있는 일", "{}", "위의 오류가 와요")]
rr = [[f'<span style="font-family:{MONO};color:{SET};font-weight:700">{e(k_)}</span>', e(v_), f'<span style="font-family:{MONO}">{e(x_)}</span>', e(w_)] for k_, v_, x_, w_ in keys]
o.append(table(96, ky, 1728, [("_meta 봉투의 열쇠", 430), ("뜻", 450), ("우리가 보낸 값", 428), ("빠지면", 420)], rr, fs=30, rowh=104, attrs=rise(4)))
d.save("no_caps", o, "서버에 직접 한 줄을 넣어 봤어요. 판 번호만 넣고 clientCapabilities를 빼서 보냈더니 오류가 왔어요. 봉투에 꼭 있어야 하는 열쇠가 빠졌다는 뜻이에요. SDK의 Client는 아래 표의 세 가지를 요청마다 붙여요. 맨 오른쪽 칸은 server.py에 하나씩 빼고 보내 본 결과예요. 판 번호가 없으면 서버가 옛 방식 요청으로 읽어요. 다음 장에서 봐요. 클라이언트 이름은 없어도 받아 주지만, 누가 보냈는지 알 수 있게 명세가 넣기를 권해요. 할 수 있는 일은 없으면 오류예요. 우리 클라이언트는 할 수 있는 일이 없어서 빈 중괄호를 보냈는데, 빈 것이라도 칸은 있어야 해요. 직접 JSON을 쓰지 말고 SDK의 Client를 쓰면 이런 칸을 알아서 채워요. -32602는 JSON-RPC에서 인자가 잘못됐다는 오류 번호예요." + RUNM, part=("p6", "2026-07-28판"))

OLD1 = '''echo '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | uv run server.py'''
o = d.page("old_way", "6. 2026-07-28판", "봉투가 없으면 옛 방식으로 읽고 연결 절차부터 하래요")
rows = [("cmd", OLD1)] + out_rows(O("154-04"))
t = Term(96, 196, 1728, rows, fs=22, lh=1.7, title="터미널 · _meta 없이", sid="old_way")
o.append(t.html())
o.append(t.box(1, 1, "Received request before initialization was complete", lt(ERR)))
ins = [json.loads(l) for l in ['{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"old-client","version":"1.0"}}}',
                               '{"jsonrpc":"2.0","method":"notifications/initialized"}', '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}']]
cy = 196 + t.h + 26
c = Code(96, cy, 1728, "\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in ins), title="옛 방식으로 표준 입력에 보낸 세 줄", lang="json", fs=17, lh=2.1, sid="old_way")
o.append(f'<div{rise(2)}>' + c.html() + '</div>')
o.append(c.mark(2, 0, '"method":"initialize"', RPC))
o.append(c.mark(2, 1, '"method":"notifications/initialized"', RPC))
res5 = O("154-05").split("\n")
t2 = Term(96, cy + c.h + 26, 1728, out_rows("\n".join(res5), "json"), fs=21, lh=1.65, title="서버의 답", sid="old_way")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(4, t2.find('"2025-11-25"'), '"2025-11-25"', SET))
o.append(t2.mark(4, t2.find('"id":2'), '"tools"', CALL))
d.save("old_way", o, "이번에는 _meta를 통째로 빼고 tools/list를 보냈어요. 서버는 이걸 2025-11-25판까지의 옛 요청으로 읽고, 연결 절차가 끝나기 전에 요청이 왔다고 해요. 옛 판에서는 initialize로 판을 맞추고 initialized 알림을 보낸 뒤에야 다른 요청을 받았어요. 가운데 세 줄이 그 순서예요. 이렇게 보내니 옛 판으로 맞춘 답과 도구 목록이 잘 왔어요. SDK 2.4.0 서버는 두 방식을 다 알아들어요. 우리 Client는 먼저 server/discover로 새 방식을 묻고, 서버가 모르면 옛 방식으로 바꿔요. 가운데 세 줄은 tools/gen_slides_extra.py가 서버의 표준 입력에 넣은 그대로예요." + RUNM)

o = d.page("stateless", "6. 2026-07-28판", "요청마다 봉투를 붙이니 어느 서버 컴퓨터가 받아도 돼요")
o.append(p(f"position:absolute;left:96px;top:190px;font-size:32px;font-weight:900;color:{GRAY}", "2025-11-25판까지", fade(1)))
o.append(nbox(96, 246, 360, 140, "클라이언트", RPC, order=1, fs=36, mono=False))
o.append(big(nbox(760, 246, 400, 140, "서버 컴퓨터 1", SRV, "세션 abc를 기억", order=1, fs=36, mono=False)))
o.append(big(nbox(1424, 246, 400, 140, "서버 컴퓨터 2", GRAY, "세션 abc를 몰라요", order=1, fs=36, mono=False)))
o.append(arrow(464, 316, 752, 316, RPC, 1, 5, 16))
o.append(label(608, 281, "initialize", RPC, 1, size=26))
o.append(curve(2, 464, 376, 700, 1300, 492, 1600, 394, ERR, dash=True))
o.append(label(1030, 463, "다음 요청", ERR, 2, size=26))
o.append(p(f"position:absolute;left:96px;top:528px;font-size:32px;font-weight:900;color:{SET}", "2026-07-28판", fade(3)))
o.append(nbox(96, 584, 360, 140, "클라이언트", RPC, order=3, fs=36, mono=False))
o.append(big(nbox(760, 584, 400, 140, "서버 컴퓨터 1", SRV, "봉투만 보고 처리", order=3, fs=36, mono=False)))
o.append(big(nbox(1424, 584, 400, 140, "서버 컴퓨터 2", SRV, "봉투만 보고 처리", order=4, fs=36, mono=False)))
o.append(arrow(464, 654, 752, 654, RPC, 3, 5, 16))
o.append(label(608, 619, "_meta + 요청", SET, 3, size=26))
o.append(curve(4, 464, 714, 700, 1300, 830, 1600, 732, RPC))
o.append(label(1030, 801, "_meta + 다음 요청", SET, 4, size=26))
o.append(caption(880, "손님이 늘어 서버 컴퓨터를 여러 대로 늘려도, 어느 컴퓨터든 요청 하나만 보고 답해요. 4강에서 두 대로 확인해요.", 5))
d.save("stateless", o, "2026-07-28판에서 연결 절차와 세션을 없앤 까닭을 그림으로 봐요. 위는 옛 방식이에요. initialize로 연결을 맺으면 그 서버 컴퓨터가 세션을 기억해요. 손님이 많아 서버 컴퓨터를 두 대로 늘리면, 다음 요청이 세션을 모르는 컴퓨터로 갈 수 있어요. 그래서 같은 손님을 늘 같은 컴퓨터로 보내는 장치가 따로 필요했어요. 아래는 새 방식이에요. 요청마다 판 번호와 클라이언트 정보를 봉투에 담아 보내니, 어느 컴퓨터가 받아도 혼자 처리할 수 있어요. 이 장은 흐름을 보여 주려고 그린 그림이에요. 4강에서 HTTP 서버 두 대로 직접 확인해요.")

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
rr = [["코드 저장소", "이슈 찾기, PR 읽기, 리뷰 남기기", "저장소 회사가 직접 만든 서버가 많아요"],
      ["팀 메신저", "채널 읽기, 메시지 보내기", "보내기는 실행 전에 사람 확인"],
      ["데이터베이스", "표 목록 보기, 읽기 쿼리", "읽기 전용 계정으로 붙여요"],
      ["사내 문서", "문서 찾기, 문서 읽기", "회사가 직접 만들어 안에서만 열어요"]]
o = d.page("x_servers", "7. 실제 상황", "쓰는 서비스마다 MCP 서버를 붙여 한 호스트에서 써요")
o.append(table(96, 210, 1728, [("서버", 400), ("주로 여는 도구", 680), ("붙일 때 볼 것", 648)], rr, fs=30, rowh=120,
               colors={(i, 0): SRV for i in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "서버는 남이 만든 코드이고, 켜면 내 권한으로 실행돼요. 출처와 코드부터 보고 켜요.", 2))
d.save("x_servers", o, "현업에서는 이미 만들어진 MCP 서버를 골라 붙이는 일이 많아요. 코드 저장소 서비스는 이슈와 PR을 다루는 서버를, 팀 메신저는 채널을 읽고 보내는 서버를 내놓아요. 데이터베이스 서버는 표를 보고 쿼리를 돌려요. 호스트 하나에 여러 서버를 붙이면, 모델이 질문에 맞는 서버의 도구를 골라 써요. 다만 서버는 남이 만든 코드이고, 내 컴퓨터에서 켜는 순간 내 권한으로 실행돼요. 도구 목록을 보려고 켤 때도 똑같아요. 그래서 만든 곳을 확인하고 코드를 읽은 다음에 켜서 도구 목록을 봐요. 살펴보는 순서는 5강에서 직접 해 봐요. 보내기나 지우기처럼 무언가 바꾸는 도구는 실행 전에 사람이 확인하게 두고, 데이터베이스는 읽기 전용 계정으로 붙여요. 표의 서버는 종류별 예시예요.", part=("p7", "실제 상황"))

o = d.page("x_company", "7. 실제 상황", "회사 주문 시스템을 MCP 서버로 한 번 열면 여러 곳에서 써요")
o.append(big(nbox(96, 390, 460, 220, "주문 시스템", GRAY, "이미 있는 사내 프로그램", order=1, fs=40, mono=False)))
o.append(arrow(564, 500, 712, 500, SRV, 2, 5, 16))
o.append(big(nbox(720, 390, 440, 220, "주문 MCP 서버", SRV, "find_order, place_order", order=2, fs=40, mono=False)))
for k, (h, y) in enumerate((("Claude Code", 210), ("사내 챗봇", 420), ("내 파이썬 스크립트", 630))):
    o.append(nbox(1404, y, 420, 160, h, A, order=3, fs=38, mono=False))
    o.append(arrow(1396, y + 80, 1168, 500 + (k - 1) * 40, RPC, 3, 4, 14))
o.append(label(1290, 500, "MCP", RPC, 3, size=28))
o.append(caption(860, "3강에서 이 가운데 칸, 주문을 받고 찾는 카페 서버를 직접 만들어요.", 4, size=34))
d.save("x_company", o, "회사에 이미 주문 시스템이 있다고 해 봐요. 그 앞에 MCP 서버 하나를 세우고 주문 찾기와 주문 넣기 도구를 열어요. 그러면 개발자는 Claude Code에서, 직원은 사내 챗봇에서, 데이터 담당자는 파이썬 스크립트에서 같은 서버를 써요. 도구를 고치면 한 곳만 고치면 돼요. 1파트의 3 더하기 3이 이 모양이에요. 다음 강의에서 가운데 칸을 만들어요. 주문을 받아 파일에 저장하고, 범위 밖 잔 수를 막고, 실패를 알리는 카페 서버예요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ModuleNotFoundError: No module named 'mcp.server.fastmcp'", "SDK 1.x 예제를 따라 했어요", "from mcp.server.mcpserver import MCPServer"],
           ["uv run server.py가 아무것도 안 하고 멈춰 있어요", "stdio 서버는 입력을 기다려요", "정상이에요. 클라이언트가 켜고 꺼요. 직접 켰으면 Ctrl+D(Windows는 Ctrl+Z, Enter)"],
           ["params._meta is missing the required envelope key(s)", "요청에 봉투 값이 빠졌어요", "직접 쓰지 말고 SDK의 Client를 써요"],
           ["Received request before initialization was complete", "_meta 없는 옛 방식 요청이에요", "initialize부터 하거나 Client를 써요"],
           ["Failed to parse JSONRPC message from server", "서버에서 print()로 stdout에 썼어요", "import sys를 적고 print(..., file=sys.stderr)"]],
          "오늘 만난 메시지를 한 표에 모았어요. 다섯 줄 모두 오늘 실제로 받은 메시지예요. 둘째 줄은 오류는 아니지만 처음 서버를 켜 본 사람이 가장 많이 묻는 증상이에요. 셋째와 넷째 줄은 JSON을 손으로 보낼 때만 나와요. 평소에는 SDK의 Client가 알아서 채워요.",
          cols=(("메시지·증상", 760), ("원인", 440), ("해결", 528)), fs=23, rowh=126)
d.recap([("도구를 서버로 열어요", "MCPServer", 'mcp = MCPServer("cafe")', SRV),
         ("함수를 도구로 등록해요", "@mcp.tool()", "@mcp.tool()\\ndef get_price(menu: str) -> str:".replace("\\n", "  "), CALL),
         ("서버를 stdio로 켜요", "mcp.run()", "mcp.run()", SRV),
         ("서버에 붙어요", "Client", "async with Client(StdioServerParameters(...)) as client:", RPC),
         ("목록 받고 불러요", "list_tools", 'await client.call_tool("get_price", {"menu": "라떼"})', CALL),
         ("오가는 줄을 봐요", "tee", 'tee -a wire.log | python server.py | tee -a wire.log', SET)],
        "3강에서는 주문을 받고 찾는 카페 서버를 만들고, MCP Inspector와 Claude Code로 불러 봐요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. MCPServer로 서버를 만들고 @mcp.tool()로 함수를 도구로 등록해요. mcp.run()은 stdio로 열어요. 서버를 쓰는 쪽은 Client로 붙어서 list_tools로 목록을 받고 call_tool로 불러요. 무엇이 오가는지 궁금하면 tee로 줄을 남겨 봐요. 다음 강의에서는 도구 네 개짜리 카페 서버를 만들어요.")
d.cheatsheet("MCP의 역할과 메시지",
             ("역할과 셋", RPC, [("호스트", "사람이 쓰는 앱 (Claude Code, 챗봇)"), ("클라이언트", "호스트 안에서 서버 하나와 말해요"), ("서버", "도구, 리소스, 프롬프트를 가진 쪽"),
                               ("도구", "모델이 부를지 정해요"), ("리소스", "앱이 골라 대화에 넣어요"), ("프롬프트", "사람이 메뉴에서 골라요")]),
             ("메시지", SET, [("server/discover", "판과 줄 수 있는 것 묻기"), ("tools/list", "도구 목록과 inputSchema"), ("tools/call", "이름과 인자로 부르기"),
                            ("id", "요청과 답을 짝짓는 번호"), ("_meta", "판, 클라이언트 이름, 할 수 있는 일"), ("stdio", "표준 입력과 출력으로 한 줄씩")]),
             "왼쪽은 오늘 배운 역할과 서버가 주는 세 가지, 오른쪽은 오늘 읽은 메시지예요. 메시지 이름은 외우지 않아도 돼요. SDK의 Client가 알아서 보내요. 3강부터는 이 메시지를 MCP Inspector로 직접 보내 봐요.", kw=(260, 300))

PARTS = [("Lightbulb", Q, "들어가기", "nxm", "usbc"), ("Link", RPC, "세 역할", "roles", "stdio"), ("Database", SRV, "서버가 주는 세 가지", "three", "caps"),
         ("Code", SRV, "열 줄짜리 서버", "server_code", "old_sdk"), ("Search", RPC, "오가는 말 보기", "spy", "print"), ("Key", SET, "2026-07-28판", "no_caps", "stateless"),
         ("Star", A, "실제 상황", "x_servers", "x_company")]
WANT = ["cover", "toc", "nxm", "nplusm", "usbc", "roles", "stdio", "three", "caps", "server_code", "client_code", "old_sdk", "spy", "six", "discover", "list", "call",
        "print", "no_caps", "old_way", "stateless", "x_servers", "x_company", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 연결 코드가 곱으로 늘어나는 문제와 MCP가 맞춰 주는 것이에요. 2파트는 호스트, 클라이언트, 서버와 stdio예요. 3파트는 서버가 주는 세 가지와 누가 고르는지예요. 4파트는 열 줄짜리 서버와 클라이언트를 짜요. 5파트는 오가는 JSON 여섯 줄을 한 쌍씩 읽어요. 6파트는 2026-07-28판의 봉투와 세션이 없어진 까닭, 7파트는 실제로 서버를 붙이는 모습이에요.")
