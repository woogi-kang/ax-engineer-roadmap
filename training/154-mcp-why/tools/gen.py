"""Generates every slide of "MCP는 왜 생겼나" (도구 호출과 MCP 2강) and slides/deck.json.

Story: lesson 1's price tool lives inside one Python file. Part 1 counts the connection code when three apps want three
sets of tools (3×3=9) and what one shared protocol changes (3+3=6), then what MCP does not decide. Part 2 names the three
roles (host, client, server) and stdio. Part 3 is what a server offers (tools, resources, prompts) and who picks each, with
the capabilities the real server sent. Part 4 builds the price server and a client, and shows the 1.x import error. Part 5
records the lines with tee and reads the six real JSON-RPC lines pair by pair, then a print() that breaks the client. Part 6
is the _meta every request carries in 2026-07-28: a request without clientCapabilities, an old-style request without _meta,
the old handshake still answered, and why sessions went away. Part 7 is what to check before connecting someone else's
server, and a company system opened once.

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
d.cover(["MCP는", "왜 생겼나"], ["도구를 한 번 만들어", "여러 앱에서 함께 써요"], art,
        "1강에서 만든 가격 도구는 그 파이썬 파일 안에서만 쓸 수 있었어요. 그림의 왼쪽 세 개는 도구를 쓰려는 앱이고, 오른쪽 세 개는 도구를 가진 프로그램이에요. 가운데 파란 막대가 둘을 이어 주는 MCP예요. 오늘은 1강의 가격 조회를 MCP 서버로 바꾸고, 앱과 서버가 주고받은 JSON 여섯 줄을 읽어요. 오늘은 모델을 호출하지 않아서 Ollama가 꺼져 있어도 돼요.")

# =====================================================================================================================
# part 1: 앱마다 만든 연결 코드
# =====================================================================================================================
APPS = [("agent_loop.py", A), ("Claude Code", A), ("사내 챗봇", A)]
SRVS = [("쇼핑몰 도구", SRV), ("GitHub", SRV), ("데이터베이스", SRV)]
YS = (260, 470, 680)


def scene(o, hub):
    for k, ((a, ca), (s_, cs), y) in enumerate(zip(APPS, SRVS, YS)):
        o.append(nbox(96, y, 420, 120, a, ca, tid=f"app{k}", fs=36, mono=k == 0))
        o.append(nbox(1404, y, 420, 120, s_, cs, tid=f"srv{k}", fs=36, mono=False))
    if not hub:
        for a_y in YS:
            for s_y in YS:
                o.append(line(1, 524, a_y + 60, 1396, s_y + 60, ERR, 3))
        o.append(label(960, 872, "3 × 3 = 9", ERR, 2, size=48))
    else:
        o.append(f'<div id="hub" style="position:absolute;left:860px;top:260px;width:200px;height:540px;box-sizing:border-box;border-radius:20px;background:{RPC};'
                 f'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">'
                 + p(f"font-family:{MONO};font-size:44px;font-weight:900;color:#FFFFFF", "MCP")
                 + p("font-size:28px;line-height:1.35;color:#FFFFFF;text-align:center", "같은<br>메시지") + '</div>')
        for y in YS:
            o.append(line(1, 524, y + 60, 852, y + 60, RPC, 4))
            o.append(line(1, 1068, y + 60, 1396, y + 60, RPC, 4))
        o.append(label(960, 872, "3 + 3 = 6", RPC, 2, size=48))


o = d.page("nxm", "1. 앱마다 만든 연결 코드", "직접 연결하면 앱 3개와 도구 묶음 3개에 코드가 9벌 필요해요")
scene(o, False)
o.append(tag(96, 846, "↑ 1강의 TOOLS와 반복문을 앱마다 만들어요", ERR, 2, size=30, lead=False))
d.save("nxm", o, "1강의 도구를 Claude Code와 사내 챗봇에서도 쓰고 싶다는 요청이 왔다고 해 볼게요. 직접 연결하려면 앱마다 도구 설명을 보내고, 이름으로 함수를 찾아 실행하고, 결과를 대화에 추가하는 코드를 만들어야 해요. 앱이 세 개, 도구 묶음이 세 개면 연결 코드가 아홉 벌이에요. 가격 도구의 인자 이름을 바꾸면 세 앱을 모두 고쳐야 하고, 하나를 빠뜨리면 그 앱에서만 오류가 나요. 그림에 있는 앱과 도구는 예로 든 이름이에요. 오늘 나오는 출력은 모두 파이썬 MCP SDK mcp 2.4.0으로 실제로 실행한 결과예요.", part=("p1", "앱마다 만든 연결 코드"))

o = d.page("nplusm", "1. 앱마다 만든 연결 코드", "같은 형식의 메시지를 쓰면 연결 코드가 6벌로 줄어요", transition="magic")
scene(o, True)
o.append(tag(96, 846, "↑ 앱은 MCP 클라이언트를 한 번 만들어요", A, 2, size=30, lead=False))
o.append(tag(1404, 846, "↑ 도구는 서버로 한 번 만들어요", SRV, 2, size=30, lead=False))
d.save("nplusm", o, "이번에는 모든 앱과 도구가 같은 형식의 메시지를 쓰기로 정했어요. 앱에는 이 형식으로 요청하는 코드를, 도구를 가진 쪽에는 이 형식으로 응답하는 코드를 한 번씩만 만들면 돼요. 앱에서 세 벌, 도구에서 세 벌이니 모두 여섯 벌이고, 앱을 하나 더 추가해도 한 벌만 늘어요. 이렇게 메시지의 형식을 정한 규칙이 MCP이고, Model Context Protocol의 줄임말이에요. 앱 쪽에서 요청하는 부분을 클라이언트, 도구를 가진 쪽을 서버라고 해요. 회사가 데이터베이스 MCP 서버를 하나 만들어 두면 Claude Code와 사내 챗봇이 같은 서버에 연결해요.")

rr = [["메시지의 형식 (JSON-RPC)", "도구가 설명대로 동작하는지"],
      ["서버의 기능을 묻는 방법 (server/discover)", "모델이 알맞은 도구를 고르는지 (1강)"],
      ["도구 목록을 받는 방법 (tools/list)", "서버를 만든 사람을 믿어도 되는지 (5강)"],
      ["도구를 실행하는 방법 (tools/call)", "실행하기 전에 사람이 확인할지 (5강)"]]
o = d.page("usbc", "1. 앱마다 만든 연결 코드", "MCP가 정하는 것과 우리가 확인할 것")
o.append(table(96, 210, 1728, [("MCP가 정하는 것", 864), ("우리가 확인할 것", 864)], rr, fs=32, rowh=120,
               colors={(i, 0): RPC for i in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "MCP로 연결되는 서버라도 도구의 설명과 코드는 따로 확인해요.", 2))
d.save("usbc", o, "왼쪽은 MCP 명세에 나와 있는 내용이에요. 메시지는 JSON-RPC 형식으로 쓰고, 서버의 기능을 묻고, 도구 목록을 받고, 도구를 실행하는 요청의 이름도 정해져 있어요. 이 네 가지는 5파트에서 실제 메시지로 볼 거예요. 오른쪽은 명세에 없어서 우리가 확인해야 해요. 연결이 잘 돼도 도구가 엉뚱한 일을 하거나, 설명에 거짓말이 적혀 있을 수 있어요. 실행하기 전에 사람에게 물을지도 호스트를 만드는 사람이 정해요. 거짓 설명을 넣은 서버는 5강에서 직접 연결해 봐요.")

# =====================================================================================================================
# part 2: 호스트, 클라이언트, 서버
# =====================================================================================================================
o = d.page("roles", "2. 호스트, 클라이언트, 서버", "호스트는 서버마다 클라이언트를 하나씩 둬요")
o.append(f'<div{rise(1)} style="position:absolute;left:96px;top:220px;width:1728px;height:340px;box-sizing:border-box;border-radius:22px;border:4px solid {INK};background:#FFFFFF"></div>')
o.append(p(f"position:absolute;left:128px;top:236px;font-size:28px;font-weight:900;color:{INK}", "호스트 · Claude Code, 사내 챗봇, 내 파이썬 프로그램", fade(1)))
o.append(big(nbox(140, 320, 360, 190, "모델", A, "어떤 도구를 쓸지 정해요", order=1, fs=38, mono=False), 26))
for k, x in enumerate((720, 1080, 1440)):
    o.append(big(nbox(x, 320, 340, 190, "클라이언트", RPC, f"서버 {k + 1}에만 연결해요", order=2, fs=36, mono=False), 26))
    o.append(big(nbox(x, 720, 340, 170, ("쇼핑몰", "GitHub", "데이터베이스")[k] + " 서버", SRV, "도구, 리소스, 프롬프트", order=3, fs=34, mono=False), 26))
    o.append(line(3, x + 170, 518, x + 170, 712, RPC, 4))
o.append(label(630, 636, "JSON-RPC (stdio 또는 HTTP)", RPC, 3, size=28))
o.append(line(2, 508, 415, 712, 415, A, 4, dash=True))
o.append(caption(920, "서버가 세 개면 클라이언트도 세 개예요. 모델은 서버와 직접 통신하지 않아요.", 4))
d.save("roles", o, "MCP에 나오는 역할 세 가지예요. 호스트는 사람이 쓰는 AI 앱이에요. Claude Code나 사내 챗봇, 오늘 실행할 파이썬 프로그램이 호스트예요. 클라이언트는 호스트 안에서 서버 하나와 메시지를 주고받는 부분이라, 서버를 세 개 연결하면 클라이언트도 세 개가 생겨요. 서버는 도구나 자료를 제공하는 프로그램이에요. 모델은 서버에 직접 요청하지 않아요. 호스트가 서버에서 받은 도구 목록을 모델에게 보내고, 모델이 도구를 요청하면 클라이언트를 통해 서버에 실행을 요청해요. 1강의 반복문에서 함수를 실행하던 자리에 클라이언트의 요청이 들어간다고 보면 돼요.", part=("p2", "호스트, 클라이언트, 서버"))

STD = 'server = StdioServerParameters(command=sys.executable, args=["server.py"])'
o = d.page("stdio", "2. 호스트, 클라이언트, 서버", "서버를 하위 프로그램으로 켜는 stdio 방식")
c = Code(96, 200, 1728, STD, title="client.py", fs=36, lh=1.7, sid="stdio")
o.append(c.html())
o.append(c.mark(1, 0, 'args=["server.py"]', SRV))
y0 = 200 + c.h + 70
o.append(big(nbox(96, y0, 520, 330, "client.py", RPC, "호스트와 클라이언트", order=2, fs=44), 30))
o.append(big(nbox(1304, y0, 520, 330, "server.py", SRV, "하위 프로그램", order=2, fs=44), 30))
o.append(arrow(624, y0 + 105, 1296, y0 + 105, RPC, 3, 5, 18))
o.append(label(960, y0 + 105, "표준 입력 stdin · 요청 한 줄", RPC, 3, size=30))
o.append(arrow(1296, y0 + 225, 624, y0 + 225, SRV, 4, 5, 18))
o.append(label(960, y0 + 225, "표준 출력 stdout · 응답 한 줄", SRV, 4, size=30))
o.append(caption(y0 + 380, "같은 컴퓨터의 두 프로그램이 한 줄씩 주고받아서 주소와 포트가 필요 없어요.", 5, size=34))
d.save("stdio", o, "클라이언트와 서버를 연결하는 방법은 stdio와 HTTP 두 가지이고, 오늘은 stdio를 써요. 호스트에서 서버를 하위 프로그램으로 직접 켜는 방식이에요. client.py의 이 한 줄에는 지금 실행 중인 파이썬으로 server.py를 켜라고 적었어요. 클라이언트가 서버의 표준 입력에 요청을 한 줄 쓰면, 서버는 표준 출력에 응답을 한 줄 써요. 터미널에서 글을 입력하고 결과를 읽을 때 쓰는 것과 같은 표준 입력과 표준 출력이에요. 다른 컴퓨터에 있는 서버에는 HTTP로 연결하고, 4강에서 만들어요.")

# =====================================================================================================================
# part 3: 서버가 제공하는 세 가지
# =====================================================================================================================
rr = [[f'<b style="color:{CALL}">도구</b> tools', "모델이 쓸지 정해요", "get_price, place_order", "1~3강"],
      [f'<b style="color:{RES}">리소스</b> resources', "앱이 골라 대화에 넣어요", "products://today", "4강"],
      [f'<b style="color:{Q}">프롬프트</b> prompts', "사람이 메뉴에서 골라요", "review_reply", "4강"]]
o = d.page("three", "3. 서버가 제공하는 세 가지", "도구는 모델이, 리소스는 앱이, 프롬프트는 사람이 골라요")
o.append(table(96, 220, 1728, [("서버가 제공하는 것", 440), ("누가 고르나요", 520), ("쇼핑몰 서버의 예", 520), ("만드는 강의", 248)], rr, fs=34, rowh=150,
               mono_cols=(2,), attrs=STAGGER(1, 120)))
o.append(caption(220 + table_h(rr, 150) + 60, "언제 쓸지를 누가 정해야 하는지 생각하고 셋 중 하나로 만들어요.", 2))
d.save("three", o, "MCP 서버가 제공하는 것은 세 가지예요. 도구는 1강에서 만든 것처럼 모델이 질문을 읽고 쓸지 정해요. 리소스는 오늘의 상품 목록처럼 읽을 자료이고, 앱이 골라서 대화에 넣어요. 프롬프트는 미리 만들어 둔 요청문이에요. 예를 들어 사람이 앱의 메뉴에서 리뷰 답장 쓰기를 고르면, 그 요청문으로 대화를 시작해요. 오늘은 도구만 만들고 리소스와 프롬프트는 4강에서 만들어요. 표에 적은 이름은 3강과 4강에서 만들 쇼핑몰 서버의 이름이에요.", part=("p3", "서버가 제공하는 세 가지"))

o = d.page("caps", "3. 서버가 제공하는 세 가지", "서버의 첫 응답에 있는 capabilities")
t = Term(96, 196, 1100, out_rows("\n".join(pj(WJ[1])), "json"), fs=22, lh=1.62, title="server/discover의 응답", sid="caps")
o.append(t.html())
for k, (w, col) in enumerate((("prompts", Q), ("resources", RES), ("tools", CALL))):
    i = t.find(f'"{w}"')
    o.append(t.mark(1 + k, i, f'"{w}"', col))
o.append(t.mark(4, t.find("supportedVersions"), '["2026-07-28"]', SET))
o.append(side(t, 1, t.find('"prompts"'), "프롬프트를 요청할 수 있어요", Q, size=24))
o.append(side(t, 2, t.find('"resources"'), "리소스를 요청할 수 있어요", RES, size=24))
o.append(side(t, 3, t.find('"tools"'), "도구를 요청할 수 있어요", CALL, size=24))
o.append(side(t, 4, t.find("supportedVersions"), "지원하는 명세 버전", SET, size=24))
o.append(caption(196 + t.h + 24, "listChanged는 목록이 바뀌었을 때 알려 주는 기능이에요. 오늘은 쓰지 않아요.", 5))
d.save("caps", o, "SDK의 클라이언트는 서버에 server/discover를 가장 먼저 보내요. 화면은 그 응답이고, 한 줄로 온 JSON을 읽기 좋게 줄만 나눴어요. capabilities에는 이 서버에 요청할 수 있는 기능이 적혀 있어요. 우리 서버에는 도구 하나만 있는데 prompts와 resources도 나와요. SDK로 만든 서버는 세 가지 요청에 모두 응답하기 때문이에요. 프롬프트 목록을 요청하면 빈 목록이 와요. supportedVersions는 서버가 지원하는 명세 버전이에요. cacheScope와 ttlMs는 응답을 저장해 두고 다시 써도 되는지 알려 주는 값인데, 오늘은 다루지 않아요.")

# =====================================================================================================================
# part 4: 가격 서버 만들기
# =====================================================================================================================
SV = src("server.py")
o = d.page("server_code", "4. 가격 서버 만들기", "1강의 get_price 위에 @mcp.tool()을 적어요")
c = Code(96, 196, 1180, SV, title="server.py", fs=24, sid="server_code")
o.append(c.html())
o.append(c.mark(1, 0, "MCPServer", SRV))
o.append(c.mark(1, 2, 'MCPServer("shop")', SRV))
o.append(side(c, 1, 2, "이름이 shop인 서버", SRV))
o.append(c.mark(2, c.find("@mcp.tool()"), "@mcp.tool()", CALL))
o.append(side(c, 2, c.find("@mcp.tool()"), "바로 아래 함수를 도구로 등록", CALL))
o.append(c.band(3, c.find("def get_price"), c.find("def get_price") + 4, DESC, 0.18))
o.append(side(c, 3, c.find("def get_price") + 2, "1강과 같은 함수", DESC))
o.append(c.mark(4, c.find("mcp.run()"), "mcp.run()", SRV))
o.append(side(c, 4, c.find("mcp.run()") - 1, "stdio로 요청 기다리기", SRV))
o.append(why("도구를 서버로 만들면 여러 앱에서 같은 파일을 켜서 쓸 수 있어요", 5))
d.save("server_code", o, "server.py를 위에서부터 볼게요. MCPServer로 이름이 shop인 서버를 만들어요. 그다음 함수 위에 @mcp.tool()을 적어 이 서버의 도구로 등록해요. FastAPI에서 쓴 @app.get과 같은 데코레이터예요. 함수는 1강의 get_price를 옮겼고, 이름과 타입 힌트와 docstring으로 도구 설명을 만드는 것도 같아요. mcp.run()에 아무것도 적지 않으면 stdio로 요청을 기다려요. 그래서 이 파일만 실행하면 아무것도 출력하지 않는데, 정상이에요. 끌 때는 Ctrl+D를 누르고, Windows에서는 Ctrl+Z와 Enter를 눌러요. Ctrl+C는 한 번에 꺼지지 않을 수 있어요.", part=("p4", "가격 서버 만들기"))

CL = src("client.py")
o = d.page("client_code", "4. 가격 서버 만들기", "Client로 서버에 연결해 도구를 실행해요")
c = Code(96, 196, 1100, CL, title="client.py", fs=22, sid="client_code")
o.append(c.html())
rows = [("cmd", "uv run client.py")] + out_rows(O("154-01"))
t = Term(1232, 196, 592, rows, fs=fit_fs(rows, 592, 20), lh=1.9, title="터미널", sid="client_code")
o.append(t.html())
o.append(c.mark(1, c.find("async with Client"), "Client(server)", RPC))
o.append(t.mark(1, 1, "2026-07-28", SET))
o.append(c.mark(2, c.find("list_tools"), "await client.list_tools()", RPC))
o.append(t.mark(2, 2, "get_price", CALL))
o.append(c.mark(3, c.find("call_tool"), 'await client.call_tool("get_price", {"product": "스프링노트"})', CALL))
o.append(t.mark(3, 3, "스프링노트은(는) 4500원이에요.", RES))
o.append(tag(1232, 196 + t.h + 50, "client.py에는 get_price 함수가 없어요", GRAY, 4, size=28, w=592))
d.save("client_code", o, "client.py가 호스트이고, 그 안에서 만든 Client가 클라이언트예요. Client에 서버를 켜는 방법을 넘기고 async with로 열면, 서버를 켜고 첫 요청까지 보내요. 출력 첫 줄의 명세 버전은 둘이 함께 쓸 MCP 명세의 버전이에요. list_tools로 도구 목록을 받고, call_tool에 도구 이름과 인자를 넘겨 결과를 받아요. 1강에서는 TOOLS에서 함수를 찾아 직접 실행했는데, 여기서는 서버에 실행을 요청해요. 그래서 이 파일에는 get_price 함수가 없어요. MCP 함수는 응답을 기다려야 해서 앞에 await를 붙이고, async def 안에서 써요.")

o = d.page("old_sdk", "4. 가격 서버 만들기", "2.4.0에서 오류가 나는 옛 FastMCP 예제")
c = Code(96, 200, 1728, "from mcp.server.fastmcp import FastMCP", title="SDK 1.x로 쓴 예제", fs=40, lh=1.6, sid="old_sdk")
o.append(c.html())
o.append(c.mark(1, 0, "fastmcp import FastMCP", ERR))
t = Term(96, 200 + c.h + 30, 1728, out_rows(O("154-07")), fs=30, lh=1.55, title="mcp 2.4.0에서 실행하면", sid="old_sdk")
o.append(t.html())
o.append(t.box(2, 0, "No module named 'mcp.server.fastmcp'", lt(ERR)))
o.append(t.mark(3, t.find("from mcp.server.mcpserver import MCPServer"), "from mcp.server.mcpserver import MCPServer", SRV))
fx = Code(96, 200 + c.h + 30 + t.h + 30, 1728, "from mcp.server.mcpserver import MCPServer\nmcp = MCPServer(\"shop\")", title="고치기", fs=40, lh=1.6, sid="old_sdk")
o.append(f'<div{rise(4)}>' + fx.html() + '</div>')
d.save("old_sdk", o, "MCP 예제를 검색하면 mcp.server.fastmcp에서 FastMCP를 가져오는 코드가 많이 나와요. SDK 1.x에서 쓰던 이름이고, 2.x에서는 MCPServer로 바뀌었어요. 그래서 2.4.0에서 실행하면 ModuleNotFoundError가 나요. 오류 메시지에 새 이름과 import 문이 나와 있으니 그대로 고치면 돼요. 바뀐 내용을 설명한 문서의 주소도 있고, 옛 코드를 그대로 실행하려면 mcp를 2보다 낮은 버전으로 고정하라는 안내도 있어요. 이 과목에서는 2.4.0의 이름만 써요.")

# =====================================================================================================================
# part 5: 주고받은 메시지 읽기
# =====================================================================================================================
SP = src("spy.py").split("\n")
SPY = [l for l in SP if l.startswith("SPY =")][0]
o = d.page("spy", "5. 주고받은 메시지 읽기", "서버 앞뒤에 tee를 두고 메시지를 저장해요")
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
o.append(big(nbox(762, y0 + 280, 396, 150, "wire.log", SET, "주고받은 줄을 모두 저장", order=3, fs=38)))
for x in (738, 1626):
    o.append(arrow(x, y0 + 168, 960 + (x - 960) * 0.25, y0 + 272, SET, 3, 4, 14, dash=True))
d.save("spy", o, "spy.py는 클라이언트와 서버가 어떤 메시지를 주고받는지 보려고 만든 파일이에요. server.py를 바로 켜지 않고, 앞뒤에 tee를 넣은 셸 명령으로 켜요. tee는 받은 글을 다음 프로그램에 그대로 넘기면서 파일에도 저장하는 명령이에요. 클라이언트가 보낸 줄은 앞의 tee를 거쳐 서버로 가고, 서버의 응답은 뒤의 tee를 거쳐 클라이언트로 돌아와요. 두 tee가 모두 wire.log에 저장해서, 파일을 열면 주고받은 줄이 순서대로 남아 있어요. shlex.quote는 파이썬 경로에 빈칸이나 역슬래시가 있어도 셸이 잘못 읽지 않게 따옴표로 감싸요. macOS, 리눅스, Windows의 Git Bash에서 실행해요.", part=("p5", "주고받은 메시지 읽기"))

o = d.page("six", "5. 주고받은 메시지 읽기", "도구를 한 번 실행하는 동안 JSON 여섯 줄이 오갔어요")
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
o.append(caption(196 + t.h + 32, "요청 세 줄과 응답 세 줄이에요. id가 같은 요청과 응답이 한 쌍이에요.", 4))
d.save("six", o, "spy.py를 실행하면 wire.log에 저장한 줄을 그대로 출력해요. id가 같은 요청과 응답을 한 쌍씩 짚어 볼게요. 1번은 server/discover, 2번은 tools/list, 3번은 tools/call이에요. 모든 줄이 jsonrpc 2.0으로 시작해요. 실행할 기능의 이름과 값을 JSON으로 보내는 규칙인 JSON-RPC의 2.0 버전을 따른다는 표시예요. 요청에는 method와 params가 있고 응답에는 result가 있어요. 한 줄이 길어서 읽기 어려우니, 다음 장부터 한 쌍씩 줄을 나눠서 볼게요.", part=None)


def pair(sid, title, k, marks_req, marks_res, notes, ttl=("요청", "응답"), width=64, part_=None, fs=20, lh=1.5):
    o = d.page(sid, "5. 주고받은 메시지 읽기", title)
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


o, t1, t2 = pair("discover", "server/discover로 서버의 버전과 기능을 물어요", 0,
                 [(1, '"server/discover"', RPC), (2, '"_meta"', SET)], [(3, '"supportedVersions"', SET), (3, '"capabilities"', SRV)], "")
o.append(caption(196 + max(t1.h, t2.h) + 28, "요청의 _meta에는 클라이언트의 정보가, 응답에는 지원하는 버전과 기능이 들어 있어요.", 4))
d.save("discover", o, "첫 번째 쌍이에요. SDK의 클라이언트는 도구를 실행하기 전에 server/discover를 보내서, 서버가 지원하는 명세 버전과 기능을 확인해요. 요청의 params 안에는 _meta가 있어요. 명세 버전, 클라이언트의 이름, 클라이언트가 지원하는 기능을 적는 곳이에요. 2026-07-28 버전에서는 모든 요청에 _meta를 붙이고, 빠뜨리면 어떻게 되는지는 6파트에서 확인해요. 응답에는 supportedVersions와 3파트에서 본 capabilities가 들어 있어요. 클라이언트 이름이 mcp이고 버전이 0.1.0인 것은 SDK의 기본값이에요. 이 장부터는 한 줄로 온 JSON을 읽기 좋게 줄만 나눴어요.")

o = d.page("list", "5. 주고받은 메시지 읽기", "tools/list의 응답에 있는 도구 설명")
req = out_rows("\n".join(pj(WJ[2], width=64, key_w=1)), "json")
tl = WJ[3]["result"]["tools"]
res = out_rows("\n".join(pj(tl)), "json")
t1 = Term(96, 196, 760, req, fs=18, lh=1.9, title="요청 · id 2", sid="list")
t2 = Term(886, 196, 938, res, fs=26, title="응답 · id 2 · result의 tools", sid="list")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, t1.find('"tools/list"'), '"tools/list"', RPC))
o.append(t2.mark(2, t2.find('"name"'), '"get_price"', CALL))
o.append(t2.mark(2, t2.find('"description"'), '"상품 이름을 받아 가격을 알려 줘요."', DESC))
o.append(t2.mark(3, t2.find('"inputSchema"'), '"inputSchema"', DESC))
o.append(t2.tag(3, t2.find('"inputSchema"'), "1강의 parameters", DESC, size=28))
o.append(t2.mark(4, t2.find('"outputSchema"'), '"outputSchema"', RES))
o.append(t2.tag(4, t2.find('"outputSchema"'), "결과의 형식 (3강)", RES, size=28))
o.append(caption(196 + max(t1.h, t2.h) + 28, "호스트는 이 목록을 모델에게 보내요. 1강의 tools=와 같은 역할이에요.", 5))
d.save("list", o, "두 번째 쌍에서는 도구 목록을 받아요. 오른쪽에는 응답에서 tools만 옮겼어요. 도구의 이름과 설명, 인자의 종류가 있어서 1강에서 ollama 패키지가 만든 설명과 거의 같아요. 1강의 parameters가 여기서는 inputSchema라는 이름으로 나와요. 호스트는 이 목록을 모델에게 보내요. outputSchema에는 결과가 어떤 형식인지 적혀 있어요. 지금은 문장 하나를 반환해서 result 하나만 있는데, 3강에서 Pydantic 모델을 반환하면 주문 번호와 합계 같은 항목이 늘어나요.")

o, t1, t2 = pair("call", "tools/call로 이름과 인자를 보내고 결과를 받아요", 4,
                 [(1, '"tools/call"', RPC), (2, '"arguments": {"product": "스프링노트"}', CALL)],
                 [(3, '"content"', RES), (4, '"structuredContent"', RES), (4, '"isError": false', RES)], "", width=58, fs=21, lh=1.65)
o.append(caption(196 + max(t1.h, t2.h) + 40, "1강에서는 함수를 직접 실행했고, 여기서는 서버에 실행을 요청해요.", 5, size=32))
d.save("call", o, "세 번째 쌍에서 도구를 실행해요. 요청에는 도구 이름 get_price와 인자가 들어 있어요. 1강에서 모델이 보낸 tool_calls의 이름과 인자를 여기에 그대로 넣으면 돼요. 응답의 content는 모델이 읽을 글이고, structuredContent는 같은 결과를 프로그램에서 바로 쓸 수 있게 JSON으로 적은 값이에요. isError가 false면 도구가 정상으로 끝났다는 뜻이에요. 도구가 실패하면 true가 오고, 3강에서 일부러 실패시켜 확인해요.")

PR = 'print("가격을 찾아요:", product)'
o = d.page("print", "5. 주고받은 메시지 읽기", "서버의 도구에서 print()를 쓰면 나는 오류")
o6 = O("154-06").split("\n")
keep6 = o6[:4] + [f"… ({len(o6) - 7}줄 줄였어요)"] + [l.strip() for l in o6[-3:-1]]
rows = [("cmd", "uv run client.py")] + out_rows("\n".join(keep6))
t = Term(96, 196, 1728, rows, fs=20, lh=1.75, title=f"터미널 · get_price 안에 {PR}", sid="print")
o.append(t.html())
o.append(t.box(1, t.find("Failed to parse"), "Failed to parse JSONRPC message from server", lt(ERR)))
o.append(t.mark(2, t.find("input_value"), "input_value='가격을 찾아요: 스프링노트'", ERR))
fy = 196 + t.h + 30
fx = Code(96, fy, 1000, "import sys  # 파일 맨 위에 적어요\n\n" + PR.replace(")", ", file=sys.stderr)"), title="고치기", fs=32, lh=1.55, sid="print")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
t2 = Term(1136, fy, 688, out_rows(O("154-08")), fs=fit_fs(out_rows(O("154-08")), 688, 23), lh=1.7, title="고친 뒤", sid="print")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(4, 3, "가격을 찾아요: 스프링노트", GRAY))
o.append(caption(fy + max(fx.h, t2.h) + 30, "stdio 서버의 표준 출력에는 JSON-RPC 메시지만 써요. 기록은 표준 오류로 보내요.", 4, size=34))
d.save("print", o, "도구가 받은 값을 확인하려고 서버에 print 한 줄을 넣고 client.py를 실행했어요. 결과는 나왔지만 Failed to parse JSONRPC message from server라는 오류도 함께 나왔어요. print로 출력한 글도 표준 출력으로 나가기 때문에, 클라이언트가 그 줄을 JSON으로 읽으려다 실패한 거예요. 기록을 남기려면 파일 맨 위에 import sys를 적고 print에 file=sys.stderr를 넣어서 표준 오류로 보내요. 고친 뒤에는 오류 없이 끝나고, 확인용 글은 터미널에만 보여요. 화면에서는 긴 오류의 가운데 부분과 맨 끝의 안내 주소를 뺐어요.")

# =====================================================================================================================
# part 6: 요청마다 보내는 정보
# =====================================================================================================================
NOCAPS = '''echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_price","arguments":{"product":"스프링노트"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28"}}}' | uv run server.py'''
o = d.page("no_caps", "6. 요청마다 보내는 정보", "_meta의 필수 항목이 빠지면 서버가 요청을 거절해요")
rows = [("cmd", NOCAPS)] + out_rows(O("154-03"))
t = Term(96, 200, 1728, rows, fs=25, lh=1.9, title="터미널", sid="no_caps")
o.append(t.html())
o.append(t.mark(1, t.find('"2026-07-28"'), '"2026-07-28"', SET))
i = t.find("missing")
o.append(t.box(2, i, "missing the required envelope key(s)", lt(ERR)))
o.append(t.mark(3, t.find("clientCapabilities", 0 if "clientCapabilities" in t.rows[i][1] else 0), "clientCapabilities", SET))
ky = 200 + t.h + 40
keys = [("protocolVersion", "명세 버전", "2026-07-28", "옛 버전의 요청으로 읽어요"), ("clientInfo", "클라이언트의 이름과 버전", '{"name": "mcp", ...}', "오류는 없지만 명세에서 권해요"),
        ("clientCapabilities", "클라이언트가 지원하는 기능", "{}", "위의 오류가 와요")]
rr = [[f'<span style="font-family:{MONO};color:{SET};font-weight:700">{e(k_)}</span>', e(v_), f'<span style="font-family:{MONO}">{e(x_)}</span>', e(w_)] for k_, v_, x_, w_ in keys]
o.append(table(96, ky, 1728, [("_meta의 항목", 430), ("뜻", 450), ("SDK가 보낸 값", 428), ("빠뜨리면", 420)], rr, fs=30, rowh=104, attrs=rise(4)))
d.save("no_caps", o, "서버에 요청 한 줄을 직접 보냈어요. _meta에 명세 버전만 적고 clientCapabilities를 뺐더니, 필수 항목이 없다는 오류가 왔어요. 오류 메시지에 나오는 envelope는 봉투라는 뜻이고, _meta에 넣는 이 항목들을 가리켜요. 아래 표의 마지막 열에는 항목을 하나씩 뺐을 때의 결과를 적었어요. 명세 버전을 빼면 서버가 옛 버전의 요청으로 읽어요. clientInfo는 빼도 오류가 나지 않지만, 어느 클라이언트가 보낸 요청인지 알 수 있게 명세에서 넣으라고 권해요. 우리 클라이언트는 따로 지원하는 기능이 없어서 clientCapabilities에 빈 중괄호를 보내는데, 값이 비어 있어도 항목은 있어야 해요. SDK의 Client를 쓰면 세 항목을 직접 적지 않아도 돼요. -32602는 JSON-RPC에서 인자가 잘못됐다는 뜻의 번호예요.", part=("p6", "요청마다 보내는 정보"))

OLD1 = '''echo '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | uv run server.py'''
o = d.page("old_way", "6. 요청마다 보내는 정보", "_meta가 없으면 옛 버전의 요청으로 읽어요")
rows = [("cmd", OLD1)] + out_rows(O("154-04"))
t = Term(96, 196, 1728, rows, fs=22, lh=1.7, title="터미널 · _meta 없이", sid="old_way")
o.append(t.html())
o.append(t.box(1, 1, "Received request before initialization was complete", lt(ERR)))
ins = [json.loads(l) for l in ['{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"old-client","version":"1.0"}}}',
                               '{"jsonrpc":"2.0","method":"notifications/initialized"}', '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}']]
cy = 196 + t.h + 26
c = Code(96, cy, 1728, "\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in ins), title="옛 버전의 순서대로 보낸 세 줄", lang="json", fs=17, lh=2.1, sid="old_way")
o.append(f'<div{rise(2)}>' + c.html() + '</div>')
o.append(c.mark(2, 0, '"method":"initialize"', RPC))
o.append(c.mark(2, 1, '"method":"notifications/initialized"', RPC))
res5 = O("154-05").split("\n")
t2 = Term(96, cy + c.h + 26, 1728, out_rows("\n".join(res5), "json"), fs=21, lh=1.65, title="서버의 응답", sid="old_way")
o.append(f'<div{rise(3)}>' + t2.html() + '</div>')
o.append(t2.mark(4, t2.find('"2025-11-25"'), '"2025-11-25"', SET))
o.append(t2.mark(4, t2.find('"id":2'), '"tools"', CALL))
d.save("old_way", o, "이번에는 _meta를 모두 빼고 tools/list를 보냈어요. 서버는 2025-11-25 버전까지 쓰던 방식의 요청으로 읽고, 연결 절차가 끝나기 전에 요청이 왔다고 답했어요. 옛 버전에서는 initialize로 버전을 맞추고 initialized 알림을 보낸 다음에야 다른 요청을 보낼 수 있었어요. 가운데에 그 순서대로 보낸 세 줄이 있어요. 이렇게 보내면 2025-11-25 버전으로 연결되고 도구 목록도 와요. SDK 2.4.0의 서버는 두 방식을 모두 지원해요. Client도 먼저 server/discover를 보내 보고, 서버가 지원하지 않으면 옛 방식으로 연결해요.")

o = d.page("stateless", "6. 요청마다 보내는 정보", "요청마다 정보를 보내면 어느 컴퓨터든 처리할 수 있어요")
o.append(p(f"position:absolute;left:96px;top:190px;font-size:32px;font-weight:900;color:{GRAY}", "2025-11-25 버전까지", fade(1)))
o.append(nbox(96, 246, 360, 140, "클라이언트", RPC, order=1, fs=36, mono=False))
o.append(big(nbox(760, 246, 400, 140, "서버 컴퓨터 1", SRV, "세션 abc를 저장", order=1, fs=36, mono=False)))
o.append(big(nbox(1424, 246, 400, 140, "서버 컴퓨터 2", GRAY, "세션 abc가 없어요", order=1, fs=36, mono=False)))
o.append(arrow(464, 316, 752, 316, RPC, 1, 5, 16))
o.append(label(608, 281, "initialize", RPC, 1, size=26))
o.append(curve(2, 464, 376, 700, 1300, 492, 1600, 394, ERR, dash=True))
o.append(label(1030, 463, "다음 요청", ERR, 2, size=26))
o.append(p(f"position:absolute;left:96px;top:528px;font-size:32px;font-weight:900;color:{SET}", "2026-07-28 버전", fade(3)))
o.append(nbox(96, 584, 360, 140, "클라이언트", RPC, order=3, fs=36, mono=False))
o.append(big(nbox(760, 584, 400, 140, "서버 컴퓨터 1", SRV, "_meta를 읽고 처리", order=3, fs=36, mono=False)))
o.append(big(nbox(1424, 584, 400, 140, "서버 컴퓨터 2", SRV, "_meta를 읽고 처리", order=4, fs=36, mono=False)))
o.append(arrow(464, 654, 752, 654, RPC, 3, 5, 16))
o.append(label(608, 619, "_meta + 요청", SET, 3, size=26))
o.append(curve(4, 464, 714, 700, 1300, 830, 1600, 732, RPC))
o.append(label(1030, 801, "_meta + 다음 요청", SET, 4, size=26))
o.append(caption(880, "서버 컴퓨터를 늘려도 같은 컴퓨터로 보낼 필요가 없어요. 4강에서 서버 두 대로 확인해요.", 5))
d.save("stateless", o, "2026-07-28 버전에서 연결 절차와 세션을 왜 없앴는지 볼게요. 위쪽의 옛 방식에서는 initialize로 연결하면 그 서버 컴퓨터에 연결 정보를 세션으로 저장해요. 요청이 많아져서 컴퓨터를 두 대로 늘리면, 다음 요청이 세션이 없는 컴퓨터로 갈 수 있어요. 그래서 같은 고객의 요청을 늘 같은 컴퓨터로 보내는 설정이 필요했어요. 아래쪽의 새 방식에서는 명세 버전과 클라이언트의 정보를 요청마다 _meta에 넣으니, 어느 컴퓨터가 받아도 처리할 수 있어요. 이 장은 순서를 보여 주려고 그린 그림이고, 4강에서 HTTP 서버 두 대로 직접 확인해요.")

# =====================================================================================================================
# part 7: 실무에서 쓰기
# =====================================================================================================================
rr = [["만든 곳", "회사의 공식 저장소인지, 패키지 이름이 정확한지", "이름이 비슷한 가짜 패키지를 설치할 수 있어요"],
      ["버전", "latest 대신 정해진 버전으로 설치하기", "업데이트에 나쁜 코드가 들어와도 바로 설치돼요"],
      ["권한", "컨테이너에서 켜고, 필요한 폴더만 연결하기", "내 계정의 파일을 서버도 모두 읽을 수 있어요"],
      ["도구 목록", "설명을 읽고, 쓰지 않는 서버는 빼기", "쓰지 않는 도구의 설명만큼 토큰이 늘어요"]]
o = d.page("x_servers", "7. 실무에서 쓰기", "남이 만든 서버를 켜기 전에 확인할 네 가지")
o.append(table(96, 210, 1728, [("확인할 것", 300), ("하는 일", 714), ("하지 않으면", 714)], rr, fs=30, rowh=120,
               colors={(i, 0): SRV for i in range(4)}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rr, 120) + 50, "stdio 서버는 켜는 순간 내 계정의 권한으로 실행돼요. 도구 목록만 보려고 켤 때도 같아요.", 2))
d.save("x_servers", o, "회사에서는 GitHub나 사내 메신저, 데이터베이스처럼 이미 만들어진 서버를 연결할 때가 많아요. 그런데 stdio 서버를 켜면 남이 만든 프로그램이 내 컴퓨터에서 실행돼요. 그래서 켜기 전에 누가 만들었는지 보고, 패키지 이름도 한 글자씩 확인해요. 공식 레지스트리는 올린 사람이 그 계정의 주인인지는 확인하지만 코드가 안전한지는 검사하지 않아요. 버전은 고정하고, 켤 때는 컨테이너 안에서 필요한 폴더만 연결해요. 데이터베이스 서버라면 읽기만 되는 계정을 줘요. 연결한 뒤에는 도구 설명을 읽어 보고, 쓰지 않는 서버는 설정에서 빼요. 만든 곳과 버전을 확인하고 컨테이너에서 켜라는 권고는 MCP 문서의 로컬 서버 보안 안내에도 있어요. 코드와 도구 설명을 확인하는 연습은 5강에서 해요.", part=("p7", "실무에서 쓰기"))

o = d.page("x_company", "7. 실무에서 쓰기", "사내 주문 시스템을 MCP 서버로 만들면 여러 앱에서 써요")
o.append(big(nbox(96, 390, 460, 220, "주문 시스템", GRAY, "이미 쓰고 있는 프로그램", order=1, fs=40, mono=False)))
o.append(arrow(564, 500, 712, 500, SRV, 2, 5, 16))
o.append(big(nbox(720, 390, 440, 220, "주문 MCP 서버", SRV, "find_order, place_order", order=2, fs=40, mono=False)))
for k, (h, y) in enumerate((("Claude Code", 210), ("사내 챗봇", 420), ("내 파이썬 스크립트", 630))):
    o.append(nbox(1404, y, 420, 160, h, A, order=3, fs=38, mono=False))
    o.append(arrow(1396, y + 80, 1168, 500 + (k - 1) * 40, RPC, 3, 4, 14))
o.append(label(1290, 500, "MCP", RPC, 3, size=28))
o.append(caption(860, "3강에서 가운데에 있는 주문 MCP 서버를 만들어요.", 4, size=34))
d.save("x_company", o, "회사에 이미 주문 시스템이 있으면, 그 앞에 MCP 서버를 하나 만들고 주문 찾기와 주문 넣기를 도구로 등록해요. 그러면 개발자는 Claude Code에서, 상담원은 사내 챗봇에서, 데이터 담당자는 파이썬 프로그램에서 같은 서버를 써요. 도구를 고칠 때도 서버만 고치면 돼요. 다만 서버를 만들면 켜고 관리할 프로그램이 하나 늘어나니, 앱 하나에서만 쓸 도구라면 1강처럼 함수로 두는 편이 간단해요. 다음 강의에서 주문을 저장하고, 잘못된 개수를 막고, 실패를 알려 주는 쇼핑몰 서버를 만들어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ModuleNotFoundError: No module named 'mcp.server.fastmcp'", "SDK 1.x용 예제예요", "from mcp.server.mcpserver import MCPServer로 고쳐요"],
           ["uv run server.py가 멈춘 것처럼 보여요", "표준 입력으로 올 요청을 기다려요", "정상이에요. Ctrl+D(Windows는 Ctrl+Z, Enter)로 끄고 client.py를 실행해요"],
           ["params._meta is missing the required envelope key(s)", "_meta에 필수 항목이 없어요", "오류에 적힌 항목을 넣거나 SDK의 Client를 써요"],
           ["Received request before initialization was complete", "_meta에 명세 버전이 없어요", "protocolVersion을 넣거나 SDK의 Client를 써요"],
           ["Failed to parse JSONRPC message from server", "서버의 도구에서 print()를 썼어요", "import sys를 적고 print(..., file=sys.stderr)로 바꿔요"]],
          "실습하다가 막히면 이 표에서 증상을 찾아보세요. 둘째 줄은 서버가 요청을 기다리는 정상 상태인데, 처음 실행하면 멈춘 줄 알고 끄기 쉬워요. 셋째와 넷째 줄은 JSON을 직접 써서 보낼 때 나오고, SDK의 Client를 쓰면 만나지 않아요. 마지막 줄은 서버를 고치면서 확인용 print를 넣었을 때 자주 나와요.",
          cols=(("메시지·증상", 760), ("원인", 440), ("해결", 528)), fs=23, rowh=126)
d.recap([("MCP 서버를 만들 때", "MCPServer", 'mcp = MCPServer("shop")', SRV),
         ("함수를 도구로 등록할 때", "@mcp.tool()", "@mcp.tool()  def get_price(product: str) -> str:", CALL),
         ("stdio로 요청을 받을 때", "mcp.run()", "mcp.run()", SRV),
         ("서버에 연결할 때", "Client", "async with Client(StdioServerParameters(...)) as client:", RPC),
         ("도구를 실행할 때", "call_tool", 'await client.call_tool("get_price", {"product": "스프링노트"})', CALL),
         ("주고받은 줄을 볼 때", "tee", 'tee -a wire.log | python server.py | tee -a wire.log', SET)],
        "3강에서는 주문을 저장하고 찾는 쇼핑몰 서버를 만들고, MCP Inspector와 Claude Code에서 실행해 봐요.",
        "오늘 쓴 코드를 상황별로 정리했어요. MCPServer로 서버를 만들고 @mcp.tool()로 함수를 도구로 등록해요. mcp.run()은 stdio로 요청을 기다려요. 쓰는 쪽에서는 Client로 연결해서 list_tools로 목록을 받고 call_tool로 실행해요. 주고받은 메시지를 확인할 때는 tee로 저장해서 읽어요. 다음 강의에서는 도구 네 개가 있는 쇼핑몰 서버를 만들어요.")
d.cheatsheet("MCP의 역할과 메시지",
             ("역할과 제공하는 것", RPC, [("호스트", "사람이 쓰는 AI 앱 (Claude Code, 챗봇)"), ("클라이언트", "호스트 안에서 서버 하나와 통신하는 부분"), ("서버", "도구와 자료를 제공하는 프로그램"),
                               ("도구", "모델이 쓸지 정해요"), ("리소스", "앱이 골라 대화에 넣어요"), ("프롬프트", "사람이 메뉴에서 골라요")]),
             ("메시지", SET, [("server/discover", "지원하는 버전과 기능 묻기"), ("tools/list", "도구 목록과 inputSchema 받기"), ("tools/call", "도구 이름과 인자를 보내 실행하기"),
                            ("id", "요청과 응답을 짝짓는 번호"), ("_meta", "명세 버전과 클라이언트의 정보"), ("stdio", "표준 입력과 출력으로 한 줄씩 통신하기")]),
             "왼쪽은 세 역할과 서버가 제공하는 것, 오른쪽은 오늘 읽은 메시지예요. SDK의 Client가 메시지를 만들어 보내기 때문에 이름을 외우지 않아도 돼요. 오류가 났을 때 어느 요청에서 멈췄는지 찾을 수 있으면 충분해요. 3강에서는 MCP Inspector로 이 요청을 하나씩 보내 봐요.", kw=(260, 300))

PARTS = [("Lightbulb", Q, "앱마다 만든 연결 코드", "nxm", "usbc"), ("Link", RPC, "호스트, 클라이언트, 서버", "roles", "stdio"), ("Database", SRV, "서버가 제공하는 세 가지", "three", "caps"),
         ("Code", SRV, "가격 서버 만들기", "server_code", "old_sdk"), ("Search", RPC, "주고받은 메시지 읽기", "spy", "print"), ("Key", SET, "요청마다 보내는 정보", "no_caps", "stateless"),
         ("Star", A, "실무에서 쓰기", "x_servers", "x_company")]
WANT = ["cover", "toc", "nxm", "nplusm", "usbc", "roles", "stdio", "three", "caps", "server_code", "client_code", "old_sdk", "spy", "six", "discover", "list", "call",
        "print", "no_caps", "old_way", "stateless", "x_servers", "x_company", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트에서는 앱마다 연결 코드를 따로 만들면 무엇이 불편한지, MCP에서 무엇을 정해 두었는지 봐요. 2파트에서는 호스트, 클라이언트, 서버가 하는 일을 나누고, 3파트에서는 서버가 제공하는 세 가지를 누가 고르는지 확인해요. 4파트에서는 1강의 가격 조회를 서버로 만들어 클라이언트로 실행해요. 5파트에서는 주고받은 JSON 여섯 줄을 한 쌍씩 읽고, 6파트에서는 요청마다 붙는 _meta의 필수 항목을 확인해요. 7파트에서는 남이 만든 서버를 연결하기 전에 확인할 것과, 사내 시스템을 서버로 만드는 방법을 봐요.")
