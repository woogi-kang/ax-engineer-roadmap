"""Generates every slide of "그래프 RAG" (RAG 8강) and slides/deck.json.

Story: "니켈이 들어간 상품을 모두"처럼 흩어진 사실을 빠짐없이 모으는 질문은 조각 3개에 다 들어온다는 보장이 없어요.
Part 1 shows the 18 chunks and the LIMIT 3 window, the same facts as a table and as a graph, and today's pipeline.
Part 2 starts the official neo4j image and reads the two ports (docker ps, curl :7474). Part 3 reads a Cypher pattern,
runs toy.cypher and compares CREATE twice with MERGE twice. Part 4 asks the model for Fact(product, relation, material)
and checks the 11 facts against the manual. Part 5 loads them with MERGE, draws the whole graph and asks "모두" and
"둘 다" questions. Part 6 picks the material out of the question, answers from graph facts beside the vector RAG of
5강, counts what 3 chunks can show when products are scattered, follows materials of materials, shows that a missing
edge is not a "no", and what the model adds when the rule line is gone. Part 7 is two places people get stuck (wrong password,
lowercase relationship). Part 8 maps other domains to nodes and edges and says when to pick which RAG.

Every terminal line is real: tools/gen_responses.py (README answers, 152-01..07) and tools/gen_slides_extra.py
(152-08..13: every fact with its source, CREATE against MERGE on a Practice label that is deleted afterwards, the
edges of 스탬프, a lowercase relationship, curl :7474, docker ps) ran Neo4j Community 2026.11.0 (neo4j:2026.11),
neo4j driver 6.4.1, Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M and pgvector/pgvector:pg18. 152-14 is
src/many_cards.py, which needs no model and no database.

Layout rules (Stageshow SKILL.md, references/craft, annotations, teaching read for this deck):
1. one focal object a slide: the terminal, the code or one diagram; the rest is a satellite
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (same map as RAG 1~4강): the question orange, retrieved chunk and source blue,
   the model's answer teal, counts purple, errors red, settings ($ parameters, REL) magenta, graph nodes green
5. a comparison changes one thing (CREATE and MERGE, vector and graph RAG, with and without the rule line)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "그래프 RAG", subject="RAG", n=8)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, SRC, A, SC, ERR, SET, NODE = OR, BL, TEAL, PUR, RED, MAG, GR
NF = "매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요."
RUNG = " 출력은 Neo4j Community 2026.11.0(neo4j:2026.11)과 파이썬 neo4j 6.4.1로 실제로 받은 결과예요."
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M, Neo4j 2026.11.0으로 실제로 받은 결과예요. 같은 모델이라도 컴퓨터에 따라 뽑은 사실과 답 글자가 조금 달라요."
SRCDIR = Path(HERE, "..", "src")
KO = {"CONTAINS": "들어감", "MAY_CONTAIN": "섞일 수 있음", "CAN_SWAP": "바꿀 수 있음"}

MAN = {}
for path in sorted(Path(HERE, "..", "data", "manual").glob("*.md")):
    blocks = [b.strip() for b in path.read_text(encoding="utf-8").split("\n\n") if b.strip()]
    for i, b in enumerate(blocks[1:], start=1):
        MAN[f"{path.name}#{i}"] = b

FACTS = [[c.strip().strip('"') for c in l.split(", ")] for l in O("152-08").split("\n")[1:]]
PRODUCTS = ["스프링노트", "바인더", "볼펜", "형광펜", "스탬프", "지우개", "엽서"]
INGS = ["니켈", "플라스틱 링", "밀", "향료", "송진"]


def src_lines(name, start, end):
    lines = (SRCDIR / name).read_text(encoding="utf-8").split("\n")
    i = next(k for k, l in enumerate(lines) if l.startswith(start))
    j = next(k for k, l in enumerate(lines) if k >= i and l.startswith(end))
    return "\n".join(lines[i:j + 1])


def gnode(x, y, name, kind, attrs="", fs=28, tid=None):
    """A graph node centred on (x, y): Product is a white pill with a green rim, Material a green pill."""
    idt = f' id="{tid}"' if tid else ""
    if kind == "Product":
        st = f"background:#FFFFFF;border:3px solid {NODE};color:{NODE}"
    else:
        st = f"background:{NODE};border:3px solid {NODE};color:#FFFFFF"
    return p(f"position:absolute;left:{x:.0f}px;top:{y:.0f}px;transform:translate(-50%,-50%);padding:8px 22px;border-radius:999px;{st};"
             f"font-size:{fs}px;font-weight:700;white-space:nowrap", e(name), idt + attrs)


def gedge(x1, y1, x2, y2, rel, order=None, color=GRAY, width=3):
    da = {"CONTAINS": "", "MAY_CONTAIN": ' stroke-dasharray="14 10"', "CAN_SWAP": ' stroke-dasharray="3 9"'}[rel]
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    hx1, hy1 = x2 - 16 * math.cos(ang - 0.45), y2 - 16 * math.sin(ang - 0.45)
    hx2, hy2 = x2 - 16 * math.cos(ang + 0.45), y2 - 16 * math.sin(ang + 0.45)
    at = fade(order) if order else ""
    return (f'<svg{at} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none">'
            f'<g fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"><path{da} d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}"/>'
            f'<path d="M{hx1:.0f},{hy1:.0f} L{x2:.0f},{y2:.0f} L{hx2:.0f},{hy2:.0f}"/></g></svg>')


def nhw(name, fs=28):
    """Half the width of a gnode pill."""
    return sw(name, fs, True) / 2 + 25


def flow_card(name, text, color, order=None, fs=30, html_body=False, nfs=22, pad=20):
    body = text if html_body else e(text)
    return (f'<div{rise(order)} style="box-sizing:border-box;padding:{pad}px 30px;border-radius:16px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-family:{MONO};font-size:{nfs}px;font-weight:700;color:{color}", e(name))
            + p(f"margin-top:8px;font-size:{fs}px;line-height:1.5;color:{INK};word-break:keep-all", body) + '</div>')


def legend(x, y, order=None):
    out = []
    for k, rel in enumerate(("CONTAINS", "MAY_CONTAIN", "CAN_SWAP")):
        yy = y + k * 54
        out.append(gedge(x, yy + 18, x + 90, yy + 18, rel, order))
        out.append(p(f"position:absolute;left:{x + 110}px;top:{yy}px;font-family:{MONO};font-size:22px;font-weight:700;color:{INK};white-space:nowrap",
                     e(f"{rel} {KO[rel]}"), fade(order)))
    return out


# =====================================================================================================================
# cover
# =====================================================================================================================
art = [gnode(1250, 300, "스프링노트", "Product", rise(1), fs=30), gnode(1250, 470, "바인더", "Product", rise(1) + DELAY(90), fs=30),
       gnode(1620, 385, "니켈", "Material", rise(2), fs=30),
       gedge(1310, 305, 1570, 378, "CONTAINS", 2, "#BFC6D4"), gedge(1350, 462, 1570, 395, "CONTAINS", 2, "#BFC6D4"),
       p(f"position:absolute;left:1120px;top:580px;font-family:{MONO};font-size:24px;color:#7EE787;white-space:pre", e("MATCH (m:Product)-[:CONTAINS]->"), fade(3)),
       p(f"position:absolute;left:1120px;top:620px;font-family:{MONO};font-size:24px;color:#7EE787;white-space:pre", e("      (:Material {name: '니켈'})"), fade(3))]
d.cover(["그래프 RAG"], ["매뉴얼에서 사실을 뽑아 그래프에 넣고,", "\"모두\" 질문에 빠짐없이 답해요"], art,
        "오늘은 매뉴얼을 조각이 아니라 사실로 저장해요. 오른쪽 그림처럼 스프링노트와 바인더가 니켈에 선으로 이어져요. 이런 점과 선을 그래프라고 하고, 그래프를 담는 데이터베이스가 Neo4j예요. 아래 한 줄이 니켈로 이어진 상품을 모두 찾는 Cypher 질문이에요. 모델이 매뉴얼에서 사실을 뽑고, 우리는 그 사실을 그래프에 넣어 정확히 꺼낸 뒤, 다시 모델이 고객에게 할 말로 바꿔요. 마지막에 5강의 벡터 RAG와 나란히 비교해요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("all_q", "1. 들어가기", "'모두 알려 주세요'는 조각 3개 안에 다 있어야 답할 수 있어요")
files = ["allergy.md", "groups.md", "hours.md", "points.md", "refund.md", "shipping.md"]
for r, f in enumerate(files):
    y = 210 + r * 126
    o.append(p(f"position:absolute;left:96px;top:{y + 34}px;width:210px;font-family:{MONO};font-size:27px;font-weight:700;color:{SRC if f == 'allergy.md' else GRAY};white-space:nowrap", e(f)))
    for k in range(3):
        nm = f"{f}#{k + 1}"
        on = f == "allergy.md"
        cut = MAN[nm][:30].rstrip() + ("…" if len(MAN[nm]) > 30 else "")
        o.append(p(f"position:absolute;left:{320 + k * 334}px;top:{y}px;width:316px;height:106px;box-sizing:border-box;padding:8px 14px;border-radius:10px;background:#FFFFFF;"
                   f"border:{3 if on else 2}px solid {SRC if on else LINE};font-size:22px;line-height:1.35;color:{INK if on else GRAY};overflow:hidden;word-break:keep-all;display:flex;align-items:center", e(cut), (rise(1) if on else "")))
o.append(f'<div{fade(2)} style="position:absolute;left:307px;top:199px;width:1010px;height:128px;box-sizing:border-box;border:5px dashed {SRC};border-radius:14px"></div>')
o.append(tag(1338, 263, "LIMIT 3에 우연히 다 들어온 경우", SRC, 2))
o.append(p(f"position:absolute;left:1346px;top:462px;width:478px;font-size:30px;font-weight:700;line-height:1.5;color:{ERR};word-break:keep-all",
           "상품 설명이 100개 파일에 흩어져 있으면 조각 3개, 5개로는 빠지는 상품이 생겨요", rise(3)))
d.save("all_q", o, "우리 매뉴얼은 파일 6개, 조각 18개예요. 니켈 알레르기가 있는데 조심할 상품을 모두 알려 달라고 하면, 답에 필요한 사실은 알레르기 안내의 세 조각에 모여 있어요. 5강의 search()는 3개를 가져오니 운 좋게 셋이 다 들어와요. 그런데 실제 쇼핑몰이나 회사는 상품 설명이 상품마다 따로 있을 수 있어요. 그러면 니켈이 든 상품이 열 군데에 흩어지고, 조각 3개로는 몇 개를 빠뜨려요. 모두, 몇 개, 둘 다 같은 질문은 비슷한 조각을 찾는 방식으로는 빠짐없이 답한다는 보장이 없어요. 칸 안 글은 각 조각의 앞부분이에요.", part=("p1", "들어가기"))

o = d.page("table_graph", "1. 들어가기", "같은 사실을 점과 선으로 그리면 그래프예요")
rows_ = [[f[0], f[1], f[2]] for f in FACTS[:4]]
o.append(table(96, 210, 800, [("product", 270), ("rel", 280), ("material", 250)], rows_, fs=30, rowh=108, mono_cols=(1,)))
o.append(p(f"position:absolute;left:96px;top:780px;width:800px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "한 칸짜리 질문은 이 표에서 WHERE로도 찾아요. 여러 칸을 건너는 질문이 많아지면 선을 따라가는 쪽이 편해요."))
pos = {"스프링노트": (1080, 320), "바인더": (1080, 660), "니켈": (1580, 320), "플라스틱 링": (1580, 660)}
for nm, (x, y) in pos.items():
    o.append(gnode(x, y, nm, "Product" if nm in PRODUCTS else "Material", rise(1), fs=34))
for f in FACTS[:4]:
    (x1, y1), (x2, y2) = pos[f[0]], pos[f[2]]
    dy = 0 if y1 == y2 else (16 if y2 > y1 else -16)
    o.append(gedge(x1 + nhw(f[0], 34) + 10, y1 + dy, x2 - nhw(f[2], 34) - 12, y2 - dy, f[1], 2, NODE, 4))
o.extend(legend(1000, 790, 3))
o.append(tag(1580 + nhw("니켈", 34) + 12, 320, "점(노드)", NODE, 1, size=28))
d.save("table_graph", o, "왼쪽은 오늘 뽑을 사실 넷을 표로 적은 거예요. 상품, 관계, 재료 세 칸이에요. 오른쪽은 같은 사실을 점과 선으로 그렸어요. 상품과 재료가 점이고, 들어감과 바꿀 수 있음이 화살표 선이에요. 실선은 들어감, 점선은 바꿀 수 있음이에요. 그래프에서는 니켈 점에 들어오는 선만 따라가면 니켈이 든 상품이 다 나와요. 한 칸짜리 질문은 SQL의 WHERE로도 같은 답이 나와요. 그래프가 편해지는 자리는 여러 칸을 건너는 질문이고, 6파트에서 봐요. 표의 네 줄은 실제로 뽑아 넣은 사실이에요.")

o = d.page("plan", "1. 들어가기", "사실을 뽑아 넣고, 질문이 오면 꺼내서 답해요")
NODES = [("조각", "allergy.md 3조각", SRC, "Search"), ("extract()", "모델이 Fact 목록", A, ""), ("MERGE", "그래프에 넣기", SET, ""),
         ("MATCH", "재료를 골라 꺼내기", NODE, ""), ("모델", "사실로 답하기", A, "")]
for k, (h, s, col, _) in enumerate(NODES):
    x = 96 + k * 357
    o.append(nbox(x, 340, 300, 280, h, col, s, order=1 + (k >= 3), fs=42, mono=k in (1, 2, 3)).replace("font-size:22px", "font-size:28px"))
    if k < 4:
        o.append(arrow(x + 306, 480, x + 351, 480, col, 1 + (k >= 2), 6, 16))
o.append(p(f"position:absolute;left:96px;top:264px;width:1014px;text-align:center;font-size:30px;font-weight:700;color:{GRAY}", "미리 한 번 (4·5파트)", fade(1)))
o.append(p(f"position:absolute;left:1167px;top:264px;width:657px;text-align:center;font-size:30px;font-weight:700;color:{GRAY}", "질문이 올 때마다 (5·6파트)", fade(2)))
o.append(caption(730, "벡터 RAG는 질문이 올 때 비슷한 조각을 찾고, 그래프 RAG는 미리 뽑아 둔 사실에서 패턴으로 꺼내요.", 3, size=36))
d.save("plan", o, "오늘 만들 흐름이에요. 왼쪽 세 칸은 미리 한 번 해 두는 일이에요. 알레르기 안내 조각마다 모델에게 상품, 관계, 재료 사실을 뽑게 하고, MERGE로 그래프에 넣어요. 오른쪽 두 칸은 고객 질문이 올 때마다 하는 일이에요. 질문에서 재료를 하나 고르고, Cypher의 MATCH로 그 재료와 이어진 사실을 꺼내고, 그 사실 목록을 자료로 모델이 고객에게 할 말을 써요. 5강의 벡터 RAG와 다른 점은 찾는 대상이 조각이 아니라 사실이라는 거예요.")

# =====================================================================================================================
# part 2: Neo4j 켜기
# =====================================================================================================================
RUN = "docker run -d --name graph -p 7474:7474 -p 7687:7687 \\\n  -e NEO4J_AUTH=neo4j/shop12345 -v graph-data:/data neo4j:2026.11"
o = d.page("run", "2. Neo4j 켜기", "공식 neo4j 이미지를 비밀번호와 함께 켜요")
c = Code(96, 210, 1728, RUN, title="터미널에 칠 명령", lang="sh", fs=32, sid="run", lh=1.9)
o.append(c.html())
o.append(c.mark(1, 1, "NEO4J_AUTH=neo4j/shop12345", SET))
o.append(c.tag(1, 1, "사용자/비밀번호, 8글자 이상", SET))
o.append(c.mark(2, 0, "-p 7474:7474 -p 7687:7687", SRC))
t = Term(96, 210 + c.h + 60, 1728, [("cmd", "docker ps --filter name=^graph$")] + out_rows(O("152-13")), fs=32, title="터미널", sid="run", lh=1.9)
o.append(t.html())
o.append(t.mark(3, 2, "neo4j:2026.11", NODE))
o.append(why("설치 없이 한 줄로 켜고, 볼륨 graph-data에 그래프가 남아 다시 켜도 그대로예요", 4))
d.save("run", o, "Neo4j는 Docker Hub의 공식 이미지 neo4j로 켜요. Docker와 데이터베이스 6강에서 쓴 docker run의 -d, -p, -e, -v를 그대로 써요. NEO4J_AUTH에 사용자 이름 neo4j와 비밀번호를 빗금으로 이어 적어요. 비밀번호는 8글자 이상이어야 해요. 포트는 두 개를 열어요. 다음 장에서 둘이 무엇인지 봐요. 아래 docker ps로 graph 컨테이너가 neo4j:2026.11 이미지로 떠 있는 걸 확인했어요." + RUNG, part=("p2", "Neo4j 켜기"))

o = d.page("ports", "2. Neo4j 켜기", "7474는 브라우저 화면, 7687은 프로그램이 붙는 곳이에요")
js = O("152-12")
pretty = __import__("json").dumps(__import__("json").loads(js), indent=2, ensure_ascii=False)
t = Term(96, 200, 1728, [("cmd", "curl -s http://localhost:7474")] + out_rows(pretty, "json"), fs=28, title="터미널 (보기 좋게 줄을 나눴어요)", sid="ports")
o.append(t.html())
o.append(t.mark(1, t.find('"bolt_direct"'), "bolt://localhost:7687", NODE))
o.append(t.tag(1, t.find('"bolt_direct"'), "파이썬 neo4j 드라이버가 붙는 주소", NODE))
o.append(t.mark(2, t.find('"neo4j_version"'), "2026.11.0", SC))
o.append(t.mark(2, t.find('"neo4j_edition"'), "community", SC))
o.append(caption(200 + t.h + 40, "브라우저로 http://localhost:7474를 열면 같은 계정으로 들어가 그래프를 그림으로 볼 수 있어요.", 3))
d.save("ports", o, "7474번에 curl로 물으면 Neo4j가 자기 정보를 JSON 한 줄로 돌려줘요. 화면에서는 읽기 좋게 줄만 나눴어요. bolt_direct의 bolt://localhost:7687이 프로그램이 붙는 주소예요. 오늘 파이썬 코드는 이 주소를 써요. 버전은 2026.11.0, 무료로 쓰는 community판이에요. 7474번을 브라우저로 열면 Neo4j Browser라는 화면이 나와요. 거기서 같은 사용자와 비밀번호로 들어가 Cypher를 치면 결과를 점과 선 그림으로 보여 줘요. 이 덱에서는 그림을 직접 그려서 보여 줘요." + RUNG)

# =====================================================================================================================
# part 3: Cypher 맛보기
# =====================================================================================================================
PAT = "(:Product {name: '스프링노트'})-[:CONTAINS]->(:Material {name: '니켈'})"
o = d.page("pattern", "3. Cypher 맛보기", "Cypher는 점과 선을 그림 모양 그대로 써요")
fs_ = 44
x0 = 96
o.append(p(f"position:absolute;left:{x0}px;top:310px;font-family:{MONO};font-size:{fs_}px;font-weight:700;color:{INK};white-space:pre", e(PAT)))


def at(s):
    return x0 + tw(PAT[:PAT.index(s)], fs_)


for k, (piece, lab, col, y_lab) in enumerate(((":Product", "라벨", NODE, 226), ("{name: '스프링노트'}", "속성", SC, 226), ("-[:CONTAINS]->", "화살표가 있는 선", SRC, 412), ("(:Material {name: '니켈'})", "점 하나", NODE, 412))):
    x = at(piece)
    w = tw(piece, fs_)
    o.append(underline(1 + k, x + 4, x + w - 4, 378, col, 5))
    o.append(p(f"position:absolute;left:{x:.0f}px;top:{y_lab}px;font-size:34px;font-weight:700;color:{col};white-space:nowrap", e(lab), fade(1 + k)))
o.append(gnode(480, 680, "스프링노트", "Product", rise(5), fs=48))
o.append(gnode(1440, 680, "니켈", "Material", rise(5), fs=48))
o.append(gedge(480 + nhw("스프링노트", 48) + 14, 680, 1440 - nhw("니켈", 48) - 14, 680, "CONTAINS", 5, NODE, 5))
o.append(label(960, 636, "CONTAINS", NODE, 5, size=34))
o.append(caption(850, "( )는 점, -[ ]->는 선이에요. 괄호와 화살표를 그대로 그림으로 읽으면 돼요.", 5, size=34))
d.save("pattern", o, "Cypher는 Neo4j에 묻는 말이에요. 둥근 괄호가 점, 대괄호를 품은 화살표가 선이에요. 괄호 안 콜론 뒤의 Product와 Material는 라벨이라 점의 종류를 정해요. 중괄호 안 name: '스프링노트'는 속성이라 점에 붙은 값이에요. 선의 CONTAINS는 관계 이름이고, 화살표 방향이 상품에서 재료로 향해요. 아래처럼 그림으로 그리면 글자와 모양이 그대로 맞아요. SQL을 쓰던 사람은 표 이름 대신 라벨, 열 대신 속성이라고 생각하면 쉬워요.", part=("p3", "Cypher 맛보기"))

TOY = (SRCDIR / "toy.cypher").read_text(encoding="utf-8").rstrip()
o = d.page("toy", "3. Cypher 맛보기", "CREATE로 만들고, MATCH로 같은 모양을 모두 찾아요")
c = Code(96, 190, 1728, TOY, title="toy.cypher", lang="txt", fs=26, sid="toy")
o.append(c.html())
o.append(c.band(1, 1, 1, NODE, 0.25))
o.append(c.tag(1, 1, "점 둘과 선 하나", NODE))
o.append(c.band(2, 3, 4, NODE, 0.25))
o.append(c.tag(2, 4, "있는 두 점 사이에 선만", NODE))
o.append(c.band(3, 6, 7, SRC, 0.25))
t = Term(96, 190 + c.h + 30, 1728, out_rows(O("152-01")), fs=28, title="cypher-shell 출력", sid="toy")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(c.band(4, 10, 10, ERR, 0.25))
o.append(c.tag(4, 10, "점과 붙은 선까지 모두 지워요", ERR))
d.save("toy", o, "toy.cypher를 cypher-shell에 붙여 넣었어요. 첫 문장은 스프링노트 점, 니켈 점, 그 사이 CONTAINS 선을 한 번에 만들어요. 둘째 문장은 바인더 점만 만들어요. 셋째 문장은 MATCH로 이미 있는 바인더와 니켈을 찾아 그 사이에 선만 그어요. 넷째 문장의 MATCH는 니켈로 들어가는 CONTAINS 선을 가진 상품을 모두 찾아요. 아래 출력처럼 스프링노트와 바인더가 다 나와요. 마지막 DETACH DELETE는 연습한 점과 선을 모두 지워요. 실제 그래프에서는 조심해서 써요." + RUNG)

o = d.page("merge", "3. Cypher 맛보기", "CREATE는 칠 때마다 새로 만들고, MERGE는 없을 때만 만들어요")
r9 = O("152-09").split("\n")
c1 = Code(96, 200, 840, "CREATE (:Practice {name: '니켈'});\nCREATE (:Practice {name: '니켈'});\nMATCH (n:Practice {name: '니켈'})\nRETURN count(n) AS nodes;", title="CREATE 두 번", lang="txt", fs=34, sid="merge")
c2 = Code(984, 200, 840, "MATCH (n:Practice) DETACH DELETE n;\nMERGE (:Practice {name: '니켈'});\nMERGE (:Practice {name: '니켈'});\nMATCH (n:Practice {name: '니켈'})\nRETURN count(n) AS nodes;", title="연습 점을 지우고 MERGE 두 번", lang="txt", fs=34, sid="merge")
o += [c1.html(), c2.html()]
ty = 200 + c2.h + 36
for k, (x, blk, col) in enumerate(((96, r9[1:3], ERR), (984, r9[4:6], A))):
    t = Term(x, ty, 840, out_rows("\n".join(blk)), fs=44, title="출력", sid="merge")
    o.append(f'<div{rise(1 + k)}>' + t.html() + '</div>')
    o.append(t.mark(1 + k, 1, blk[1], col))
    o.append(t.tag(1 + k, 1, "니켈 점이 둘" if k == 0 else "니켈 점은 하나", col, size=34))
o.append(caption(ty + 270, "사실을 넣을 때는 MERGE를 써요. \"니켈\"가 여러 조각에서 나와도 점은 하나로 남아요.", 3, size=34))
d.save("merge", o, "같은 니켈 점을 CREATE로 두 번 만들고 세면 2개, MERGE로 두 번 만들고 세면 1개예요. 오른쪽 첫 줄은 왼쪽에서 만든 점 둘을 먼저 지워요. 지우지 않으면 MERGE가 이미 있는 두 점을 찾아 쓰니, 새로 만들지 않아도 2로 나와요. MERGE는 같은 라벨과 속성의 점이 이미 있으면 그걸 쓰고, 없을 때만 만들어요. 사실을 뽑아 넣다 보면 니켈이 스프링노트에서도, 바인더에서도, 볼펜에서도 나와요. CREATE로 넣으면 니켈 점이 여러 개로 갈라져서, 니켈로 들어오는 선을 찾을 때 일부만 나와요. 실제 그래프를 건드리지 않으려고 연습용 라벨 Practice로 만들었어요. 다 봤으면 오른쪽 첫 줄을 한 번 더 쳐서 Practice 점만 지워요." + RUNG)

# =====================================================================================================================
# part 4: 모델로 사실 뽑기
# =====================================================================================================================
FC = src_lines("extract.py", "class Fact(BaseModel)", "</doc>\"\"\"")
o = d.page("fact_code", "4. 모델로 사실 뽑기", "Fact 스키마로 (상품, 관계, 재료)를 뽑게 해요")
c = Code(96, 190, 1728, FC, title="extract.py", fs=20, sid="fact_code")
o.append(c.html())
o.append(c.mark(1, c.find("relation:"), 'Literal["들어감", "섞일 수 있음", "바꿀 수 있음"]', SET))
o.append(c.tag(1, c.find("relation:"), "세 관계만", SET))
o.append(c.mark(2, c.find("facts: list[Fact]"), "list[Fact]", SC))
o.append(c.tag(2, c.find("facts: list[Fact]"), "조각 하나에서 여러 개", SC))
o.append(c.band(3, c.find("상품 이름과 재료 이름은"), c.find("상품 이름과 재료 이름은"), A, 0.3))
d.save("fact_code", o, "LLM API와 프롬프팅 5강의 구조화 출력으로 사실을 받아요. Fact는 product, relation, material 세 칸이에요. relation은 Literal로 들어감, 섞일 수 있음, 바꿀 수 있음 셋만 고르게 막았어요. 관계 이름이 자유로우면 모델이 포함, 함유, 들어 있음처럼 매번 다르게 써서 그래프에서 찾기 어려워져요. 조각 하나에 사실이 여럿이라 Facts가 Fact 리스트를 받아요. 지시 칸의 칠한 줄은 이름을 자료에 적힌 낱말 그대로 쓰라는 규칙이에요. 스프링노트와 스프링노트가 다른 점이 되는 걸 막아요.", part=("p4", "모델로 사실 뽑기"))

o = d.page("extract_run", "4. 모델로 사실 뽑기", "알레르기 안내 세 조각에서 사실 11개를 뽑았어요")
t = Term(96, 190, 1728, [("cmd", "uv run src/extract.py")] + out_rows(O("152-02")), fs=28, title="터미널", sid="extract_run")
o.append(t.html())
for k, nm in enumerate(("allergy.md#1", "allergy.md#2", "allergy.md#3")):
    i = t.find("== " + nm)
    o.append(t.mark(1 + k, i, nm, SRC))
    j = t.find("== allergy.md#" + str(k + 2)) - 1 if k < 2 else len(t.rows) - 1
    o.append(t.rows_band(1 + k, i + 1, j, NODE, 0.16))
o.append(t.tag(3, len(t.rows) - 1, "섞일 수 있음", NODE))
d.save("extract_run", o, "extract.py로 알레르기 안내의 세 조각을 하나씩 넘겼어요. 첫 조각에서는 스프링노트와 바인더에 니켈이 들어가고, 둘 다 플라스틱 링으로 바꿀 수 있다는 사실 넷을 뽑았어요. 둘째 조각에서는 스탬프와 지우개에 천연고무와 향료, 엽서에 송진 다섯 개예요. 셋째 조각에서는 볼펜과 형광펜에 니켈이 섞일 수 있다는 둘이에요. 한 문장에 상품 둘과 재료 둘이 섞여 있어도 하나씩 풀어서 적었어요." + RUNN)

o = d.page("extract_check", "4. 모델로 사실 뽑기", "뽑은 사실을 매뉴얼과 맞춰 보면 빠진 것도 지어낸 것도 없어요")
items = []
for k, nm in enumerate(("allergy.md#1", "allergy.md#2", "allergy.md#3")):
    fs_ = [f for f in FACTS if f[3] == nm]
    facts_txt = "  ·  ".join(f"{f[0]} {KO[f[1]]} {f[2]}" for f in fs_)
    items.append(flow_card(f"{nm}  ·  사실 {len(fs_)}개", e(MAN[nm]) + f'<br><span style="font-size:27px;color:{NODE};font-weight:700">{e(facts_txt)}</span>', SRC, 1 + k, fs=28, html_body=True, nfs=26, pad=34))
o.append(stack(96, 200, 1728, items, 34))
d.save("extract_check", o, "매뉴얼 문단 아래에 뽑은 사실을 붙였어요. 문단마다 상품과 재료를 손가락으로 짚어 가며 맞춰 보면 빠진 사실도, 문단에 없는 사실도 없어요. 셋째 문단의 아주 적은 양이 섞일 수 있어요도 들어감이 아니라 섞일 수 있음으로 맞게 골랐어요. 지금은 사실이 11개라 사람이 다 맞춰 봤어요. 문서가 수백 개가 되면 다 볼 수 없으니, 7강처럼 몇 조각을 골라 정답 사실을 적어 두고 숫자로 재요." + RUNN)

# =====================================================================================================================
# part 5: 그래프에 넣고 묻기
# =====================================================================================================================
LOAD = src_lines("load.py", "REL = {", "            count += 1")
o = d.page("load_code", "5. 그래프에 넣고 묻기", "MERGE로 넣고, 선마다 출처를 달아요")
c = Code(96, 190, 1728, LOAD, title="load.py", fs=20, sid="load_code")
o.append(c.html())
o.append(c.mark(1, c.find("REL = {"), '"CONTAINS"', SET))
i = c.find("MERGE (m:Product")
o.append(c.mark(1, i, "$product", SET))
o.append(c.mark(1, i + 1, "$material", SET))
o.append(c.tag(1, i, "값은 $ 자리에 따로", SET))
o.append(c.mark(2, i + 2, "{REL[fact.relation]}", SET))
o.append(c.tag(2, i + 2, "관계 이름은 정해 둔 셋 중에서", SET))
o.append(c.mark(3, i + 3, "SET r.source = $source", SRC))
o.append(caption(190 + c.h + 40, "SET r.source로 선마다 어느 조각에서 뽑았는지 적어 둬요. 답의 출처로 써요.", 3, color=SRC))
o.append(c.mark(4, i, "{{name: $product}}", GRAY))
o.append(caption(190 + c.h + 100, "{{ }}는 f-string 안에서 중괄호 글자 그대로를 뜻해요.", 4, color=SUB, size=28))
d.save("load_code", o, "뽑은 사실을 넣는 load.py예요. 점 둘과 선 하나를 모두 MERGE로 넣어서 같은 상품이나 재료가 두 번 생기지 않아요. 상품과 재료 이름은 $product, $material 자리에 따로 넘겨요. 4강에서 SQL의 %s 자리에 값을 따로 넘긴 것과 같은 까닭이에요. 관계 이름은 $로 넘길 수 없어서 REL 딕셔너리로 정해 둔 세 이름 중에서만 골라 f-string으로 넣어요. SET r.source로 선마다 어느 조각에서 뽑았는지 적어 둬요. 나중에 답의 출처로 써요. 같은 사실이 두 조각에서 나오면 source는 나중 조각으로 덮여요. 이 매뉴얼은 조각마다 사실이 달라서 괜찮아요. f-string 안에서 Cypher의 중괄호를 글자 그대로 쓰려고 두 번씩 적었어요.", part=("p5", "그래프에 넣고 묻기"))

o = d.page("graph_view", "5. 그래프에 넣고 묻기", "사실 11개가 상품 7개와 재료 5개를 이어요")
mp = {m: (230, 232 + k * 114) for k, m in enumerate(PRODUCTS)}
ip = {nm: (1120, 270 + k * 152) for k, nm in enumerate(INGS)}
for f in FACTS:
    (x1, y1), (x2, y2) = mp[f[0]], ip[f[2]]
    o.append(gedge(x1 + nhw(f[0], 32) + 10, y1, x2 - nhw(f[2], 32) - 12, y2, f[1], 2, NODE if f[2] == "니켈" else "#8FA39A"))
for m, (x, y) in mp.items():
    o.append(gnode(x, y, m, "Product", rise(1), fs=32))
for nm, (x, y) in ip.items():
    o.append(gnode(x, y, nm, "Material", rise(1), fs=32, tid="milk" if nm == "니켈" else None))
o.extend(legend(1380, 260, 1))
t = Term(1380, 500, 444, [("cmd", "uv run src/load.py")] + out_rows(O("152-03")), fs=26, title="터미널", sid="graph_view")
o.append(t.html())
o.append(pulse(3, "milk"))
d.save("graph_view", o, "load.py를 돌린 뒤의 그래프 전체를 그렸어요. 왼쪽 흰 점이 상품 7개, 오른쪽 초록 점이 재료 5개예요. 선 11개가 뽑은 사실 11개예요. 실선은 들어감, 긴 점선은 섞일 수 있음, 짧은 점선은 바꿀 수 있음이에요. 니켈 점으로 들어오는 선을 진하게 칠했어요. 스프링노트, 바인더에서 실선 둘, 볼펜, 형광펜에서 긴 점선 둘이에요. 질문이 오면 이 선만 따라가면 돼요. 점과 선은 그래프에 든 것을 그대로 읽어 그렸어요." + RUNG)

GA = (SRCDIR / "graph_ask.py").read_text(encoding="utf-8")
Q1 = "MATCH (m:Product)-[r:CONTAINS|MAY_CONTAIN]->(:Material {name: '니켈'})\nRETURN m.name AS product, type(r) AS relation, r.source AS source\nORDER BY relation, product"
Q3 = "MATCH (:Material {name: '밀'})<-[:CONTAINS]-(m:Product)-[:CONTAINS]->(:Material {name: '향료'})\nRETURN m.name AS product"
assert all(l.strip() in GA for l in Q1.split("\n") + Q3.split("\n"))
r4 = O("152-04").split("\n\n")
o = d.page("ask_milk", "5. 그래프에 넣고 묻기", "니켈로 들어오는 선을 따라가면 상품 넷이 다 나와요")
c = Code(96, 190, 1728, Q1, title="graph_ask.py · 첫 질문", lang="txt", fs=28, sid="ask_milk")
o.append(c.html())
o.append(c.mark(1, 0, "CONTAINS|MAY_CONTAIN", NODE))
o.append(c.tag(1, 0, "둘 중 하나", NODE))
t = Term(96, 190 + c.h + 30, 1728, [("cmd", "uv run src/graph_ask.py")] + out_rows(r4[0]), fs=28, title="터미널 (첫 질문만)", sid="ask_milk")
o.append(t.html())
o.append(t.rows_band(2, 2, 5, NODE, 0.18))
for k in range(2, 6):
    o.append(t.mark(3, k, "allergy.md#" + t.rows[k][1].split("allergy.md#")[1][0], SRC))
o.append(t.tag(3, 2, "선에 달아 둔 출처", SRC))
o.append(caption(190 + c.h + 30 + t.h + 36, "모델을 부르지 않고 데이터베이스가 찾아서, 몇 번을 물어도 같은 네 줄이 나와요.", 4, size=34))
d.save("ask_milk", o, "graph_ask.py의 첫 질문이에요. 관계 자리에 CONTAINS와 MAY_CONTAIN을 세로 막대로 이어 둘 중 하나면 맞게 했어요. 니켈로 들어오는 두 종류의 선을 모두 따라가서 상품 이름, 관계 이름, 선에 달아 둔 출처를 돌려줘요. 결과는 스프링노트와 바인더가 들어감, 볼펜과 형광펜이 섞일 수 있음이에요. 이 단계는 모델을 부르지 않아요. 데이터베이스가 정해진 규칙으로 찾으니 같은 질문에 늘 같은 네 줄이 나와요." + RUNG)

o = d.page("ask_both", "5. 그래프에 넣고 묻기", "'천연고무와 향료 둘 다'는 선 두 개를 가진 상품 패턴으로 써요")
c = Code(96, 190, 1728, Q3, title="graph_ask.py · 셋째 질문", lang="txt", fs=28, sid="ask_both")
o.append(c.html())
t = Term(96, 190 + c.h + 30, 1728, out_rows(r4[2]), fs=32, title="출력 (셋째 질문만)", sid="ask_both")
o.append(t.html())
gy = 190 + c.h + 30 + t.h + 150
gx = (300, 830, 1330)
o.append(gnode(gx[0], gy, "밀", "Material", rise(1), fs=42))
o.append(gnode(gx[1], gy, "m:Product", "Product", rise(1), fs=42, tid="mm"))
o.append(gnode(gx[2], gy, "향료", "Material", rise(1), fs=42))
o.append(gedge(gx[1] - nhw("m:Product", 42) - 14, gy, gx[0] + nhw("밀", 42) + 14, gy, "CONTAINS", 1, NODE, 5))
o.append(gedge(gx[1] + nhw("m:Product", 42) + 14, gy, gx[2] - nhw("향료", 42) - 14, gy, "CONTAINS", 1, NODE, 5))
o.append(tag(gx[2] + nhw("향료", 42) + 20, gy, "이 모양에 맞는 m을 모두", NODE, 2, size=30))
d.save("ask_both", o, "셋째 질문은 천연고무와 향료이 둘 다 들어간 상품이에요. 상품 m에서 밀로 가는 CONTAINS 선과 향료로 가는 CONTAINS 선을 한 줄에 같이 썼어요. 왼쪽 화살표가 반대 방향인 건 밀 쪽에서 읽기 시작해서예요. 선의 방향은 그대로 상품에서 재료로 향해요. 아래 그림이 그 패턴이에요. 이 모양에 맞는 상품은 스탬프와 지우개 둘이에요. 사실을 SQL 표에 담았다면 GROUP BY와 HAVING으로도 같은 답이 나와요. 한두 칸 질문은 표로도 충분해요." + RUNG)

# =====================================================================================================================
# part 6: 벡터 RAG와 비교
# =====================================================================================================================
PK = src_lines("graph_rag.py", "class Pick(BaseModel)", "{question}\"\"\"")
PK = "\n".join(l for l in PK.split("\n") if '"""질문이 묻는' not in l)
o = d.page("pick", "6. 벡터 RAG와 비교", "질문에서 재료를 골라야 그래프에 물을 수 있어요")
c = Code(96, 190, 1728, PK, title="graph_rag.py", fs=22, lh=1.5, sid="pick")
o.append(c.html())
o.append(c.mark(1, 1, 'Literal["니켈", "플라스틱 링", "밀", "향료", "송진", "없음"]', SET))
o.append(c.tag(1, 1, "그래프에 있는 이름만", SET))
o.append(c.mark(2, c.find("고객이 묻는 재료가"), "비슷한 재료로 바꿔 고르지 않아요.", ERR))
nut = [f"{f[0]} -[{KO[f[1]]}]-> {f[2]} ({f[3]})" for f in FACTS if f[2] == "송진"]
rows_ = [["송진 알레르기가 있어요", "송진", nut[0]], ["양모 알레르기가 있어요", "없음", "\"향료\"을 골라도 질문에 없는 낱말이라 없음 문장"]]
o.append(table(96, 190 + c.h + 24, 1728, [("질문", 480), ("골라야 할 재료", 340), ("그다음", 908)], rows_, fs=26, rowh=76, colors={(0, 1): SET, (1, 1): ERR}, attrs=STAGGER(3, 100)))
d.save("pick", o, "그래프에 물으려면 먼저 고객 질문에서 재료를 골라야 해요. 재료를 코드에 니켈이라고 적어 두면, 질문이 송진으로 바뀌어도 니켈 상품을 꺼내요. 그래서 모델에게 재료를 고르게 하되, Literal로 그래프에 있는 다섯 이름과 없음 가운데서만 고르게 막았어요. 송진을 고르면 엽서 한 줄이 나와요. 양모는 매뉴얼에 없으니 없음을 골라야 하고, 그때는 그래프에 묻지 않고 5강에서 정한 없음 문장으로 답해요. 비슷한 재료로 바꿔 고르면 고객이 틀린 안내를 받아서, 지시 칸에 그러지 말라고 적었어요. 그런데 M1 Max에서 돌려 보니 양모 질문에 모델이 향료를 골랐어요. 그래서 compare()가 한 번 더 봐요. 고른 이름이 고객 질문에 없는 낱말이면 없음과 똑같이 답해요. 지시만 믿지 말고 코드로 확인할 수 있는 것은 코드로 확인해요. 아래 표의 재료는 이렇게 골라야 맞다고 사람이 적은 값이에요.", part=("p6", "벡터 RAG와 비교"))

GF = src_lines("graph_rag.py", "    cypher = \"\"\"", "        ORDER BY product\"\"\"")
o = d.page("facts_code", "6. 벡터 RAG와 비교", "OPTIONAL MATCH로 바꿀 재료까지 한 칸 더 따라가요")
c = Code(96, 190, 1728, GF, title="graph_rag.py · graph_facts()", lang="txt", fs=28, sid="facts_code")
o.append(c.html())
o.append(c.mark(1, 1, "(m:Product)-[r]->(:Material {name: $material})", NODE))
o.append(c.tag(1, 1, "관계 종류는 가리지 않고", NODE))
o.append(c.band(2, 2, 2, SET, 0.3))
o.append(c.tag(2, 2, "없어도 m을 버리지 않아요", SET))
t = Term(96, 190 + c.h + 30, 1728, out_rows(O("152-05").split("== 그래프에서 꺼낸 사실 ==")[1].split("== 그래프 RAG ==")[0].strip("\n")), fs=28, title="graph_facts(\"니켈\")가 만든 사실 문장", sid="facts_code")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
for i in range(len(t.rows)):
    if "바꿀 수 있음" in t.rows[i][1]:
        o.append(t.mark(4, i, "바꿀 수 있음", SET))
d.save("facts_code", o, "그래프 RAG에서 사실을 꺼내는 Cypher예요. 첫 MATCH는 니켈로 들어오는 선을 종류 상관없이 다 찾아요. 둘째 줄의 OPTIONAL MATCH는 그 상품에서 CAN_SWAP 선을 한 칸 더 따라가 바꿀 재료를 찾아요. OPTIONAL은 맞는 게 없어도 앞의 결과를 버리지 않는다는 뜻이라, 바꿀 재료가 없는 볼펜도 남아요. 그냥 MATCH로 쓰면 플라스틱 링으로 바꿀 수 없는 상품은 결과에서 빠져 버려요. 아래가 실제로 만든 사실 문장 여섯 줄이에요. 이 줄들을 모델에게 자료로 넘겨요." + RUNG)

r5 = O("152-05")
vec = r5.split("== 벡터 RAG (5강) ==")[1].split("== 그래프에서")[0].strip().split("\n")
gra = r5.split("== 그래프 RAG ==")[1].strip()
o = d.page("side", "6. 벡터 RAG와 비교", "이 매뉴얼에서는 두 방법 모두 상품 넷을 다 찾았어요")
o.append(p(f"position:absolute;left:96px;top:200px;width:1728px;font-size:30px;font-weight:700;color:{Q}", e(r5.split("\n")[0])))
items = [flow_card("벡터 RAG (5강) · " + vec[1], e(vec[0]).replace("sources:", f'<span{MARK(3)} style="color:{ERR};font-weight:700;background:rgba(163,49,49,0.12);border-radius:4px">sources:</span>'), SRC, 1, fs=34, html_body=True, nfs=26, pad=30),
         flow_card("그래프 RAG · 사실 여섯 줄로 답함", e(gra).replace("\n", "<br>").replace("니켈을 들어가므로", f'<span{MARK(3)} style="color:{ERR};font-weight:700;background:rgba(163,49,49,0.12);border-radius:4px">니켈을 들어가므로</span>'), NODE, 2, fs=34, html_body=True, nfs=26, pad=30)]
items.append(para("알레르기 사실이 한 파일 세 조각에 모여 있어서 벡터 검색에도 다 들어왔어요. 흩어져 있으면 갈려요.", 4, size=34))
o.append(stack(96, 275, 1728, items, 40))
d.save("side", o, "같은 질문을 두 방법으로 답했어요. 벡터 RAG도 스프링노트, 바인더, 볼펜, 형광펜 넷을 다 말했어요. 알레르기 사실이 한 파일의 세 조각에 모여 있어서 조각 3개 안에 다 들어왔기 때문이에요. 그래프 RAG도 넷을 다 말하고, 플라스틱 링으로 바꿀 수 있다는 것까지 알려 줬어요. 칠한 곳은 각 답의 흠이에요. 벡터 RAG 답에는 5강에서 본 sources가 또 섞였어요. 7강에서 고친 지시 한 줄을 이 폴더의 rag.py에는 아직 넣지 않았거든요. 그래프 RAG 답은 니켈을 들어가므로처럼 조사가 어색해요. 같은 코드로 송진을 물었을 때는 해요체와 세 문장 규칙을 놓쳤어요. 답의 마지막 줄은 모델이 쓴 말이 아니라 코드가 붙인 안내 문장이에요. 조금 뒤 스탬프에서 까닭을 봐요." + RUNN)

o = d.page("many", "6. 벡터 RAG와 비교", "상품이 흩어지면 조각 3개로는 세 상품까지만 봐요")
r14 = O("152-14").split("\n")
t = Term(96, 200, 1728, [("cmd", "uv run src/many_cards.py")] + out_rows("\n".join(r14)), fs=27, lh=1.8, title="터미널", sid="many")
o.append(t.html())
o.append(t.mark(1, 1, "3/6개", ERR))
o.append(t.mark(2, 2, "5/6개", ERR))
o.append(t.mark(3, 3, "6/6개", NODE))
milk = r14[2].split("(")[1].rstrip(")").split(", ")
cy = 200 + t.h + 70
for k, m in enumerate(milk):
    x = 96 + k * 292
    on = k < 3
    o.append(p(f"position:absolute;left:{x}px;top:{cy}px;width:268px;height:120px;box-sizing:border-box;display:flex;align-items:center;justify-content:center;border-radius:12px;background:#FFFFFF;border:{4 if on else 2}px solid {SRC if on else LINE};font-size:32px;font-weight:700;color:{INK if on else GRAY}", e(m), rise(1)))
o.append(p(f"position:absolute;left:96px;top:{cy + 136}px;width:852px;text-align:center;font-size:28px;font-weight:700;color:{SRC}", "조각 3개에 들어온 상품", fade(1)))
o.append(p(f"position:absolute;left:972px;top:{cy + 136}px;width:852px;text-align:center;font-size:28px;font-weight:700;color:{ERR}", "모델이 보지 못하는 상품", fade(1)))
o.append(caption(cy + 220, "사실로 뽑아 두면 뽑힌 상품은 다 나와요. 뽑을 때 놓친 상품은 그래프에도 없어요.", 3))
d.save("many", o, "상품 설명이 카드 한 장에 하나씩 흩어져 있다고 해 봐요. 니켈이 든 상품은 여섯이에요. many_cards.py는 찾기가 완벽해서 니켈 카드만 앞에 온다고 치고 세요. 그래도 조각 3개를 넘기면 상품 셋, 5개를 넘기면 다섯까지만 볼 수 있어요. 실제 벡터 검색은 다른 카드가 끼어들 수 있어서 이보다 적게 볼 수도 있어요. 사실로 미리 뽑아 두면 여섯이 다 나와요. 다만 뽑는 단계에서 놓친 상품은 그래프에도 없어요. 카드는 연습용으로 지은 상품이고, 모델과 데이터베이스 없이 센 결과예요.")

HOPS = (SRCDIR / "hops.cypher").read_text(encoding="utf-8").rstrip()
HQ = HOPS[HOPS.index("MATCH (m:Product)-[:CONTAINS]->{1,10}"):]
o = d.page("hops", "6. 벡터 RAG와 비교", "재료의 재료까지 따라갈 때 그래프가 편해요")
chain = [("초코 스탬프", "Product"), ("초콜릿 크림", "Material"), ("생크림", "Material"), ("니켈", "Material")]
xs = (230, 720, 1190, 1600)
for k, ((nm, kind), x) in enumerate(zip(chain, xs)):
    o.append(gnode(x, 260, nm, kind, rise(1), fs=38))
    if k < 3:
        o.append(gedge(x + nhw(nm, 38) + 12, 260, xs[k + 1] - nhw(chain[k + 1][0], 38) - 14, 260, "CONTAINS", 1, NODE, 5))
c = Code(96, 350, 1728, HQ, title="hops.cypher", lang="txt", fs=30, sid="hops")
o.append(c.html())
o.append(c.mark(2, 0, "{1,10}", SET))
o.append(c.tag(2, 0, "한 칸부터 열 칸까지", SET))
rows_ = [["니켈이 든 상품을 모두", "WHERE", "한 칸 패턴"], ["천연고무와 향료이 둘 다", "GROUP BY, HAVING", "선 두 개 패턴"], ["재료의 재료까지 니켈이 든 상품", "WITH RECURSIVE", "->{1,10}"]]
o.append(table(96, 350 + c.h + 30, 1728, [("질문", 760), ("SQL 표", 520), ("그래프", 448)], rows_, fs=28, rowh=84, mono_cols=(1,), colors={(2, 1): ERR, (2, 2): NODE}, attrs=STAGGER(3, 90)))
o.append(caption(350 + c.h + 30 + table_h(rows_, 84) + 26, "위 두 줄 같은 질문뿐이면 이미 쓰는 PostgreSQL에 사실 표를 하나 두면 돼요.", 4))
d.save("hops", o, "니켈이 든 상품을 찾는 질문은 SQL 표로도 풀려요. 사실을 표에 담고 WHERE를 쓰면 돼요. 천연고무와 향료이 둘 다 든 상품도 GROUP BY와 HAVING으로 나와요. 그래프가 편해지는 자리는 몇 칸을 건너야 하는지 모를 때예요. 초코 스탬프에는 초콜릿 크림이, 그 안에는 생크림이, 생크림에는 니켈이 들어가요. 한 칸만 보면 초코 스탬프는 니켈 상품에서 빠져요. 중괄호 1, 10은 이 선을 한 칸부터 열 칸까지 따라가라는 뜻이라, 스프링노트와 바인더에 초코 스탬프까지 셋이 나와요. SQL에서는 표를 되풀이해 이어 붙이는 WITH RECURSIVE를 써야 해요. 이런 질문이 자주 나올 때 Neo4j를 켜요. 초코 스탬프는 연습용으로 지은 상품이에요.")

o = d.page("no_edge", "6. 벡터 RAG와 비교", "선이 없다는 건 '매뉴얼에 안 적혀 있다'는 뜻이에요")
SQLc = "MATCH (:Product {name: '스탬프'})-[r]->(i:Material)\nRETURN type(r) AS rel, i.name AS material;"
t = Term(96, 200, 1728, [("cmd2", l) for l in SQLc.split("\n")] + out_rows(O("152-10")), fs=30, title="cypher-shell", sid="no_edge")
o.append(t.html())
o.append(t.mark(1, 3, '"밀"', NODE))
o.append(t.mark(1, 4, '"향료"', NODE))
gy = 200 + t.h + 180
o.append(gnode(300, gy, "스탬프", "Product", rise(2), fs=40))
o.append(gnode(960, gy - 90, "밀", "Material", rise(2), fs=40))
o.append(gnode(960, gy + 40, "향료", "Material", rise(2), fs=40))
hx = 300 + nhw("스탬프", 40) + 12
o.append(gedge(hx, gy - 12, 960 - nhw("밀", 40) - 14, gy - 88, "CONTAINS", 2, NODE, 4))
o.append(gedge(hx, gy + 6, 960 - nhw("향료", 40) - 14, gy + 38, "CONTAINS", 2, NODE, 4))
o.append(gnode(1620, gy, "니켈", "Material", rise(3), fs=40))
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M300,{gy + 50} C520,{gy + 190} 1400,{gy + 190} 1620,{gy + 50}" fill="none" stroke="{ERR}" stroke-width="4" stroke-dasharray="6 12"/></svg>')
o.append(label(960, gy + 204, "선 없음 ≠ 니켈 없음", ERR, 3, size=36, mono=False))
o.append(caption(gy + 280, "그래서 답 뒤에 \"매뉴얼에 적힌 상품만 알려 드려요\"를 모델 대신 코드가 붙여요.", 4))
d.save("no_edge", o, "스탬프에서 나가는 선을 모두 찾았어요. 천연고무와 향료 둘이에요. 니켈 선은 없어요. 그런데 스탬프에는 치즈가 들어가니 니켈 알레르기가 있는 고객은 조심해야 해요. 매뉴얼의 알레르기 안내가 스탬프에는 천연고무와 향료만 적었을 뿐이에요. 그래프에 선이 없다는 건 매뉴얼에 적혀 있지 않다는 뜻이지, 들어가지 않는다는 뜻이 아니에요. 그래서 답하기 지시에서 사실에 없는 판단을 쓰지 말라고 막고, 답 뒤에는 매뉴얼에 적힌 상품만 알려 드린다는 문장을 코드로 붙여요. 모델에게 맡기면 빠질 때가 있어서예요. 이 경우에는 매뉴얼을 고쳐 니켈을 적는 게 맞아요." + RUNG)

loose = O("152-06")
lines6 = [l for l in loose.split("\n") if ("안전" in l or "유발하지" in l)]
for junk in ("### ", "> ", "**", "✅ ", "💡 ", "👉 "):
    lines6 = [l.replace(junk, "") for l in lines6]
lines6 = [l.strip() for l in lines6]
o = d.page("loose", "6. 벡터 RAG와 비교", "규칙 두 개를 빼면 사실에 없는 '안전하다'를 덧붙여요")
c = Code(96, 190, 1728, "[사실]에 없는 말(안전하다, 괜찮다 같은 판단)은 쓰지 않아요. 표나 꾸밈 없이 세 문장 안으로 써요.", title="graph_answer() 지시에서 뺀 줄", lang="txt", fs=32, sid="loose", hl={0: ERR})
o.append(c.html())
t = Term(96, 190 + c.h + 30, 1728, out_rows("\n".join(lines6)), fs=26, title="받은 답에서 '안전'이 든 줄만", sid="loose", lh=2.1)
o.append(t.html())
o.append(t.mark(1, t.find("안전한 대안"), "안전한 대안", ERR))
o.append(t.mark(2, t.find("안전합니다:"), "안전합니다", ERR))
o.append(t.box(3, t.find("유발하지 않습니다"), "알레르기 반응을 유발하지 않습니다", lt(ERR), pad=1))
o.append(t.mark(4, t.find("바꾸면 안전"), "바꾸면 안전합니다", ERR))
o.append(caption(190 + c.h + 30 + t.h + 50, "사실 목록은 정확했어요. 마지막에 말을 만드는 건 모델이라, 지시로 막고 7강처럼 다시 봐요.", 5, size=34))
d.save("loose", o, "graph_answer()의 지시에서 이 한 줄을 빼고 다시 물었어요. 줄에는 규칙이 두 개 들어 있어요. 없는 판단을 쓰지 말라는 것과 세 문장 안으로 쓰라는 것이에요. 함께 뺐으니 어느 쪽 탓인지 가르려면 7강처럼 하나씩 빼고 다시 물어요. 답이 표와 굵은 글씨가 섞인 긴 글로 바뀌었고, 그중 안전이라는 말이 든 줄만 골라 찍었어요. 플라스틱 링은 알레르기 반응을 유발하지 않는다는 말은 사실 목록 어디에도 없어요. 볼펜도 플라스틱 링으로 바꾸면 안전하다는 말도 모델이 지어냈어요. 알레르기처럼 고객 몸에 닿는 답에서는 위험한 말이에요. 그래프가 사실을 정확히 꺼내 줘도 마지막 문장은 모델이 만들어요. 원래 출력의 이모지, 제목 표시, 굵은 글씨 표시는 빼고 글자만 옮겼어요." + RUNN)

# =====================================================================================================================
# part 7: 막히는 곳
# =====================================================================================================================
o = d.page("e_auth", "7. 막히는 곳", "비밀번호가 다르면 AuthError가 나요")
err = O("152-07").strip("`")
BAD = "with GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'wrong-pass')) as d:\n    d.execute_query('RETURN 1')"
c0 = Code(96, 196, 1728, BAD, title="파이썬 · 비밀번호만 틀리게", fs=31, sid="e_auth")
o.append(c0.html())
o.append(c0.mark(1, 0, "'wrong-pass'", ERR))
t = Term(96, 196 + c0.h + 40, 1728, out_rows(err), fs=31, title="출력 (앞부분)", sid="e_auth")
o.append(t.html())
o.append(t.box(1, t.find("Unauthorized"), "Unauthorized", lt(ERR)))
fx = Code(96, 196 + c0.h + 40 + t.h + 44, 1728, 'AUTH = ("neo4j", "shop12345")        # docker run의 NEO4J_AUTH와 같게\n# 볼륨 graph-data에 처음 정한 비밀번호가 남아 있으면 NEO4J_AUTH를 바꿔도 그대로예요', title="고치기", fs=31, sid="e_auth")
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
d.save("e_auth", o, "파이썬 코드의 AUTH가 docker run에서 정한 비밀번호와 다르면 AuthError가 나요. 메시지 끝의 authentication failure가 비밀번호가 틀렸다는 뜻이에요. 이 출력은 비밀번호를 일부러 wrong-pass로 바꿔 받았고, 메시지가 길어서 앞부분만 남겼어요. 자주 헷갈리는 경우가 있어요. 컨테이너를 지우고 NEO4J_AUTH를 바꿔 다시 켜도, 볼륨 graph-data에 처음 정한 비밀번호가 남아 있으면 옛 비밀번호가 그대로예요. 이때는 옛 비밀번호로 들어가거나 볼륨까지 지우고 다시 만들어요." + RUNG, part=("p7", "막히는 곳"))

o = d.page("e_case", "7. 막히는 곳", "관계 이름을 소문자로 쓰면 오류 없이 0줄이에요")
t = Term(96, 200, 1728, [("cmd2", "MATCH (m:Product)-[:contains]->(i:Material)"), ("cmd2", "RETURN m.name AS product;")] + out_rows(O("152-11")), fs=33, title="cypher-shell --format verbose", sid="e_case")
o.append(t.html())
o.append(t.box(1, 0, ":contains", lt(ERR)))
o.append(t.mark(2, t.find("0 rows"), "0 rows", ERR))
o.append(caption(200 + t.h + 50, "라벨과 관계 이름은 대소문자를 가려요. load.py가 넣은 이름은 CONTAINS예요.", 3, size=34))
d.save("e_case", o, "관계 이름을 contains처럼 소문자로 쓰면 오류는 안 나고 결과만 0줄이에요. Cypher는 라벨과 관계 이름의 대소문자를 가려서, contains와 CONTAINS를 다른 관계로 봐요. 6강에서 source 이름을 틀렸을 때처럼 오류가 없어서 더 늦게 알아채요. 모델이 0줄짜리 사실을 받으면 상품이 없다고 답할 수 있어요. 이름은 load.py의 REL 딕셔너리에 한 곳에만 적어 두고, 묻는 코드도 거기서 가져다 쓰면 이런 실수가 줄어요. 0 rows를 보여 주려고 verbose 형식으로 찍었어요." + RUNG)

# =====================================================================================================================
# part 8: 실제 상황
# =====================================================================================================================
o = d.page("x_uses", "8. 실제 상황", "사람과 부서, 부품과 공급처도 점과 선이에요")
rows_ = [["사내 조직", "(:Person)-[:WORKS_IN]->(:Team)", "\"결제팀 사람을 모두\""],
         ["제조", "(:Part)-[:SUPPLIED_BY]->(:Vendor)", "\"이 공급처가 멈추면 어떤 제품이 서요?\""],
         ["규정", "(:Rule)-[:REFERS_TO]->(:Rule)", "\"휴가 규정이 기대는 조항을 모두\""],
         ["우리 문구", "(:Product)-[:CONTAINS]->(:Material)", "\"니켈이 든 상품을 모두\""]]
o.append(table(96, 210, 1728, [("어디서", 260), ("점과 선", 780), ("잘 맞는 질문", 688)], rows_, fs=30, rowh=132, mono_cols=(1,),
               colors={(3, 1): NODE}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 132) + 40, "\"모두\", \"몇 개\", \"한 칸 건너\"가 들어간 질문이 많으면 그래프를 생각해 봐요.", 2))
d.save("x_uses", o, "오늘 만든 상품과 재료 그래프는 다른 일에도 그대로 쓰여요. 회사에서는 사람과 팀을 이어 결제팀 사람을 모두 찾아요. 공장에서는 부품과 공급처를 이어, 한 공급처가 멈추면 어떤 제품까지 영향을 받는지 선을 따라가요. 규정끼리 참조하는 조항을 이어 두면 한 조항을 바꿀 때 같이 볼 조항을 빠짐없이 찾아요. 위 세 줄의 라벨과 관계 이름은 흐름을 보여 주려고 지은 예시예요. 모두, 몇 개, 한 칸 건너 같은 말이 질문에 자주 나오면 그래프가 잘 맞아요.", part=("p8", "실제 상황"))

o = d.page("x_when", "8. 실제 상황", "벡터 RAG와 그래프 RAG는 잘하는 질문이 달라요")
rows_ = [["잘하는 질문", "말을 바꿔 물어도 비슷한 문단 찾기", "\"모두\", \"둘 다\", 한 칸 건너"],
         ["미리 할 일", "조각 자르고 임베딩", "모델로 사실 뽑고 MERGE"],
         ["틀리는 곳", "필요한 조각이 3개 밖에 있음", "뽑기에서 놓치거나 잘못 뽑음"],
         ["문서가 바뀌면", "그 조각만 다시 임베딩", "그 조각의 사실을 다시 뽑아 고치기"]]
o.append(table(96, 210, 1728, [("", 300), ("벡터 RAG (4~7강)", 714), ("그래프 RAG (8강)", 714)], rows_, fs=31, rowh=132,
               colors={(0, 1): SRC, (0, 2): NODE}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 132) + 40, "벡터 RAG로 시작하고, \"모두\"와 여러 칸 질문이 자주 나올 때 사실을 따로 뽑아 둬요.", 2))
d.save("x_when", o, "두 방법을 나란히 정리했어요. 벡터 RAG는 고객이 말을 바꿔 물어도 비슷한 문단을 찾는 데 강하고, 준비도 조각을 자르고 임베딩하면 끝이라 가벼워요. 그래프 RAG는 모두, 둘 다, 한 칸 건너 같은 질문에 빠짐없이 답해요. 대신 모델로 사실을 뽑는 단계가 있어서 준비가 무겁고, 거기서 놓치면 그래프도 틀려요. 그래서 벡터 RAG로 시작하고, 모두나 여러 칸을 건너는 질문이 자주 나올 때 사실을 따로 뽑아 둬요. 사실이 한두 칸짜리면 PostgreSQL 표로 충분하고, 칸 수를 모르는 연결이 많으면 Neo4j를 켜요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["neo4j.exceptions.AuthError: … authentication failure", "비밀번호가 NEO4J_AUTH와 달라요", "AUTH 맞추기, 볼륨에 옛 비밀번호가 남았는지 보기"],
           ["docker logs graph에 Invalid value for password", "비밀번호가 8글자보다 짧아요", "8글자 이상으로 다시 켜기"],
           ["같은 상품이 두 개씩 생겨요", "CREATE로 넣었어요", "다 지우고 MERGE로 다시 넣기"],
           ["MATCH 결과가 0줄이에요", "관계 이름 대소문자가 달라요 (contains)", "REL 딕셔너리의 이름 그대로 쓰기"],
           ["선이 없는 상품을 \"없음\"이라고 답해요", "선 없음과 재료 없음을 같게 봤어요", "답 뒤에 안내 문장을 코드로 붙이기"]],
          "오늘 만난 증상과 오류를 모았어요. 첫 줄은 실제 메시지의 앞부분이에요. 둘째 줄은 컨테이너 로그에 나오는 문구라 docker logs로 봐요. 나머지는 오류 없이 결과가 이상한 경우라 더 조심해요.", fs=26, rowh=124)
d.recap([("Neo4j를 켤 때", "neo4j:2026.11", "docker run … -e NEO4J_AUTH=neo4j/shop12345 …", NODE),
         ("점과 선을 넣을 때", "MERGE", "MERGE (m:Product {name: $product})", SET),
         ("패턴으로 찾을 때", "MATCH", "MATCH (m:Product)-[:CONTAINS]->(:Material {name: '니켈'})", NODE),
         ("없어도 남길 때", "OPTIONAL MATCH", "OPTIONAL MATCH (m)-[s:CAN_SWAP]->(alt)", NODE),
         ("파이썬에서 물을 때", "execute_query", "driver.execute_query(cypher, material=\"니켈\")", SRC),
         ("연습한 것을 지울 때", "DETACH DELETE", "MATCH (n) DETACH DELETE n", ERR)],
        "다음 과목 도구 호출과 MCP에서는 모델이 필요한 함수를 골라 부르게 해요.",
        "오늘 쓴 것을 언제 쓰는지로 모았어요. Neo4j는 공식 이미지로 켜고, 사실은 MERGE로 넣어요. 찾을 때는 MATCH에 그림 모양 그대로 패턴을 쓰고, 없어도 남길 부분은 OPTIONAL MATCH로 써요. 파이썬에서는 driver.execute_query에 값을 이름으로 따로 넘겨요. 마지막 줄은 그래프를 통째로 지우니 연습할 때만 써요. RAG 과목은 여기까지예요. 다음 과목에서는 모델이 필요한 함수를 스스로 골라 부르게 해요.")
d.cheatsheet("그래프 RAG 한 장 요약",
             ("Cypher", NODE, [("(:Product {name: '스프링노트'})", "점, 라벨, 속성"), ("-[:CONTAINS]->", "방향이 있는 선"), ("A|B", "관계 둘 중 하나"),
                              ("MERGE", "없을 때만 만들기"), ("OPTIONAL MATCH", "없어도 앞 결과 남기기"), ("->{1,10}", "한 칸부터 열 칸까지"), ("DETACH DELETE", "점과 붙은 선 지우기")]),
             ("그래프 RAG", A, [("Fact", "product, relation, material"), ("Literal 관계", "세 이름만"), ("r.source", "선마다 출처"),
                               ("$product", "값은 따로 넘기기"), ("재료 고르기", "Literal, 없으면 없음"), ("선 없음", "적혀 있지 않음일 뿐"), ("답하기 지시", "사실에 없는 판단 금지")]),
             "왼쪽은 오늘 쓴 Cypher, 오른쪽은 그래프 RAG를 만들 때 지킬 것이에요. 실습할 때 이 장을 옆에 두고 봐요.", kw=(370, 280))

PARTS = [("Lightbulb", Q, "들어가기", "all_q", "plan"), ("Database", NODE, "Neo4j 켜기", "run", "ports"), ("Code", NODE, "Cypher 맛보기", "pattern", "merge"),
         ("Chat", A, "모델로 사실 뽑기", "fact_code", "extract_check"), ("Link", NODE, "그래프에 넣고 묻기", "load_code", "ask_both"),
         ("Search", SRC, "벡터 RAG와 비교", "pick", "loose"), ("Warning", ERR, "막히는 곳", "e_auth", "e_case"), ("Star", A, "실제 상황", "x_uses", "x_when")]
WANT = ["cover", "toc", "all_q", "table_graph", "plan", "run", "ports", "pattern", "toy", "merge", "fact_code", "extract_run", "extract_check",
        "load_code", "graph_view", "ask_milk", "ask_both", "pick", "facts_code", "side", "many", "hops", "no_edge", "loose", "e_auth", "e_case", "x_uses", "x_when",
        "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 모두 알려 주세요 질문이 어려운 까닭과 그래프 그림이에요. 2파트는 Neo4j를 켜고, 3파트는 Cypher를 맛봐요. 4파트는 모델로 사실을 뽑고, 5파트는 그래프에 넣고 물어요. 6파트는 질문에서 재료를 골라 묻고, 5강의 벡터 RAG, SQL 표와 비교하고, 그래프 RAG가 틀리는 곳을 봐요. 7파트는 막히는 곳, 8파트는 다른 분야에서 쓰는 모습이에요.")
