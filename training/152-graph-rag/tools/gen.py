"""Generates every slide of "그래프 RAG" (RAG 8강) and slides/deck.json.

Story: "니켈이 든 상품을 모두"처럼 빠짐없이 모아야 하는 질문은 조각 3개에 다 들어온다는 보장이 없어요.
Part 1 shows the 18 chunks and the LIMIT 3 window, the same facts as a table and as a graph, and today's pipeline.
Part 2 starts the official neo4j image and reads the two ports (docker ps, curl :7474). Part 3 reads a Cypher pattern,
runs toy.cypher and compares CREATE twice with MERGE twice. Part 4 asks the model for Fact(product, relation, material)
and compares the 11 facts with the manual: two CAN_SWAP facts point at 니켈 instead of 플라스틱 링. Part 5 stores them with
MERGE, draws the whole graph (the two wrong edges in red) and asks "모두" and "둘 다" questions. Part 6 picks the material out
of the question (the model picks 천연고무 for 양모, the code stops it), answers from graph facts beside the vector RAG of 5강
(which drops 볼펜 and 형광펜), counts what 3 chunks can show when products are scattered, follows parts of parts, shows that a
missing edge is not a "no", and what the model adds when the rule line is gone. Part 7 is two places people get stuck (wrong
password, lowercase relationship). Part 8 maps other domains to nodes and edges and says when to pick which RAG.

Every terminal line is real: tools/gen_responses.py (152-01..07, 14..17) and tools/gen_slides_extra.py (152-08..13) ran Neo4j
Community 2026.11.0 (neo4j:2026.11), Ollama 0.40.25 with qwen3:4b-instruct-2507-q4_K_M and pgvector on a 4-CPU Linux runner on
2027-01-02. 152-14 is src/many_cards.py, which needs no model and no database. The wrong facts are the model's own output; if a
new run extracts them right, slides 12, 13, 15, 16, 19 and 20 and README practice 3~5 change together (see the asserts).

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
NF = "매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요."
SRCDIR = Path(HERE, "..", "src")
KO = {"CONTAINS": "들어감", "MAY_CONTAIN": "묻을 수 있음", "CAN_SWAP": "바꿀 수 있음"}

MAN = {}
for path in sorted(Path(HERE, "..", "data", "manual").glob("*.md")):
    blocks = [b.strip() for b in path.read_text(encoding="utf-8").split("\n\n") if b.strip()]
    for i, b in enumerate(blocks[1:], start=1):
        MAN[f"{path.name}#{i}"] = b

FACTS = [[c.strip().strip('"') for c in l.split(", ")] for l in O("152-08").split("\n")[1:]]
PRODUCTS = ["스프링노트", "바인더", "볼펜", "형광펜", "스탬프", "지우개", "엽서"]
INGS = ["니켈", "천연고무", "향료", "송진"]


def src_lines(name, start, end):
    lines = (SRCDIR / name).read_text(encoding="utf-8").split("\n")
    i = next(k for k, l in enumerate(lines) if l.startswith(start))
    j = next(k for k, l in enumerate(lines) if k >= i and l.startswith(end))
    return "\n".join(lines[i:j + 1])


def hi(text, word, color):
    """text with one word on a light band in its role color."""
    return e(text).replace(e(word), f'<span style="color:{color};font-weight:700">{e(word)}</span>')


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
       gedge(1342, 312, 1564, 372, "CONTAINS", 2, "#BFC6D4"), gedge(1322, 462, 1564, 398, "CONTAINS", 2, "#BFC6D4"),
       p(f"position:absolute;left:1120px;top:580px;font-family:{MONO};font-size:24px;color:#7EE787;white-space:pre", e("MATCH (m:Product)-[:CONTAINS]->"), fade(3)),
       p(f"position:absolute;left:1120px;top:620px;font-family:{MONO};font-size:24px;color:#7EE787;white-space:pre", e("      (:Material {name: '니켈'})"), fade(3))]
d.cover(["그래프 RAG"], ["상품과 소재의 관계를 저장해서", "\"모두\" 찾는 질문에 답해요"], art,
        "지금까지는 문서를 조각으로 나눠 저장했어요. 오늘은 문서에서 사실을 뽑아 저장해요. 오른쪽 그림은 스프링노트와 바인더에 니켈이 들어간다는 사실을 화살표로 그린 거예요. 상품과 소재를 노드로, 둘 사이의 관계를 화살표로 저장한 데이터를 그래프라고 하고, Neo4j는 이런 데이터를 저장하는 데이터베이스예요. 아래 두 줄은 니켈이 든 상품을 모두 찾는 질의예요. 먼저 모델로 매뉴얼에서 사실을 뽑고, 원문과 맞는지 확인해서 저장해요. 질문이 오면 저장한 사실을 찾아 답하고, 5강의 벡터 RAG가 쓴 답과도 비교해요.")

# =====================================================================================================================
# part 1: 빠짐없이 찾아야 하는 질문
# =====================================================================================================================
P1 = "1. 빠짐없이 찾아야 하는 질문"
o = d.page("all_q", P1, "'모두'에 답하려면 조각 3개 안에 다 있어야 해요")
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
o.append(tag(1338, 263, "필요한 조각이 마침 3개예요", SRC, 2))
o.append(p(f"position:absolute;left:1346px;top:462px;width:478px;font-size:30px;font-weight:700;line-height:1.5;color:{ERR};word-break:keep-all",
           "상품 설명이 문서 100개에 흩어져 있으면 조각 3개로는 상품을 빠뜨려요", rise(3)))
d.save("all_q", o, "우리 매뉴얼은 파일 6개, 조각 18개예요. 니켈 알레르기가 있는 고객이 조심할 상품을 모두 알려 달라고 물으면, 필요한 내용은 알레르기 안내의 조각 세 개에 있어요. 5강의 search()는 조각을 3개 가져오니, 이 매뉴얼에서는 마침 세 조각이 다 들어올 수 있어요. 실제 쇼핑몰에서는 상품 설명이 상품마다 따로 있어요. 니켈이 든 상품이 열 개면 문서도 열 개라서 조각 3개로는 모두 볼 수 없어요. 그래서 모두 알려 달라거나 몇 개인지 묻는 질문은, 비슷한 조각을 찾는 방법만으로는 빠뜨린 상품이 있는지 알 수 없어요. 상자 안의 글은 각 조각의 앞부분이에요.", part=("p1", "빠짐없이 찾아야 하는 질문"))

o = d.page("table_graph", P1, "같은 사실을 표와 그래프로 나타내기")
FOUR = [["스프링노트", "CONTAINS", "니켈"], ["바인더", "CONTAINS", "니켈"], ["스프링노트", "CAN_SWAP", "플라스틱 링"], ["바인더", "CAN_SWAP", "플라스틱 링"]]
o.append(table(96, 210, 800, [("product", 270), ("rel", 280), ("material", 250)], FOUR, fs=30, rowh=108, mono_cols=(1,)))
o.append(p(f"position:absolute;left:96px;top:780px;width:800px;font-size:28px;line-height:1.5;color:{SUB};word-break:keep-all", "니켈이 든 상품은 표에서 WHERE로도 찾아요. 여러 단계를 따라갈 때는 그래프가 편해요."))
pos = {"스프링노트": (1080, 320), "바인더": (1080, 660), "니켈": (1580, 320), "플라스틱 링": (1580, 660)}
for nm, (x, y) in pos.items():
    o.append(gnode(x, y, nm, "Product" if nm in PRODUCTS else "Material", rise(1), fs=34))
for f in FOUR:
    (x1, y1), (x2, y2) = pos[f[0]], pos[f[2]]
    dy = 0 if y1 == y2 else (16 if y2 > y1 else -16)
    o.append(gedge(x1 + nhw(f[0], 34) + 10, y1 + dy, x2 - nhw(f[2], 34) - 12, y2 - dy, f[1], 2, NODE, 4))
o.extend(legend(1000, 790, 3))
o.append(tag(1580 + nhw("니켈", 34) + 12, 320, "노드", NODE, 1, size=28))
d.save("table_graph", o, "왼쪽 표에는 알레르기 안내의 첫 문단을 사람이 읽고 찾은 사실 네 개를 적었어요. 스프링노트와 바인더에는 니켈이 들어가고, 둘 다 플라스틱 링으로 바꿀 수 있어요. 오른쪽에는 같은 사실을 그래프로 그렸어요. 동그란 상자가 노드이고, 둘 사이의 화살표가 관계예요. 실선은 들어감, 점선은 바꿀 수 있음이에요. 그래프에서 니켈이 든 상품을 찾으려면 니켈로 들어오는 실선을 따라가면 돼요. 이 정도는 표에서 WHERE로 찾아도 결과가 같아요. 몇 단계를 따라가야 하는지 모르는 질문에서는 차이가 나는데, 6파트에서 비교해요.")

o = d.page("plan", P1, "사실을 미리 뽑아 두고, 질문이 오면 찾아서 답해요")
NODES = [("조각", "allergy.md 3개", SRC, "Search"), ("extract()", "모델이 사실 뽑기", A, ""), ("MERGE", "그래프에 저장", SET, ""),
         ("MATCH", "소재로 찾기", NODE, ""), ("모델", "사실로 답하기", A, "")]
for k, (h, s, col, _) in enumerate(NODES):
    x = 96 + k * 357
    o.append(nbox(x, 340, 300, 280, h, col, s, order=1 + (k >= 3), fs=42, mono=k in (1, 2, 3)).replace("font-size:22px", "font-size:28px"))
    if k < 4:
        o.append(arrow(x + 306, 480, x + 351, 480, col, 1 + (k >= 2), 6, 16))
o.append(p(f"position:absolute;left:96px;top:264px;width:1014px;text-align:center;font-size:30px;font-weight:700;color:{GRAY}", "미리 한 번 (4~5파트)", fade(1)))
o.append(p(f"position:absolute;left:1167px;top:264px;width:657px;text-align:center;font-size:30px;font-weight:700;color:{GRAY}", "질문이 올 때마다 (5~6파트)", fade(2)))
o.append(caption(730, "벡터 RAG는 비슷한 조각을 찾고, 그래프 RAG는 저장해 둔 사실을 조건으로 찾아요.", 3, size=36))
d.save("plan", o, "오늘 만들 순서예요. 앞의 세 단계는 질문을 받기 전에 미리 해요. 알레르기 안내의 조각마다 모델이 상품, 관계, 소재를 뽑고, MERGE로 그래프에 저장해요. 이때 뽑은 사실이 맞는지 사람이 확인해야 해요. 뒤의 두 단계는 질문이 올 때마다 해요. 질문에서 소재를 고르고, MATCH로 그 소재와 이어진 사실을 찾아요. 그러면 모델이 찾은 사실을 읽고 고객에게 보낼 답을 써요. 5강의 벡터 RAG에서는 문서 조각을 찾았는데, 오늘은 미리 뽑아 둔 사실을 찾아요.")

# =====================================================================================================================
# part 2: Neo4j 켜기
# =====================================================================================================================
RUN = "docker run -d --name graph -p 7474:7474 -p 7687:7687 \\\n  -e NEO4J_AUTH=neo4j/shop12345 -v graph-data:/data neo4j:2026.11"
o = d.page("run", "2. Neo4j 켜기", "공식 neo4j 이미지로 컨테이너 켜기")
c = Code(96, 210, 1728, RUN, title="터미널에 입력할 명령", lang="sh", fs=32, sid="run", lh=1.9)
o.append(c.html())
o.append(c.mark(1, 1, "NEO4J_AUTH=neo4j/shop12345", SET))
o.append(c.tag(1, 1, "비밀번호는 8글자 이상", SET))
o.append(c.mark(2, 0, "-p 7474:7474 -p 7687:7687", SRC))
t = Term(96, 210 + c.h + 60, 1728, [("cmd", "docker ps --filter name=^graph$")] + out_rows(O("152-13")), fs=32, title="터미널", sid="run", lh=1.9)
o.append(t.html())
o.append(t.mark(3, 2, "neo4j:2026.11", NODE))
o.append(why("볼륨 graph-data에 저장해서, 컨테이너를 지우고 다시 만들어도 그래프가 남아요", 4))
d.save("run", o, "Neo4j는 Docker Hub의 공식 이미지로 켜요. -d, -p, -e, -v는 Docker와 데이터베이스 6강에서 쓴 것과 같아요. NEO4J_AUTH에는 사용자 이름 neo4j와 비밀번호를 빗금으로 이어 적어요. 비밀번호가 8글자보다 짧으면 컨테이너가 바로 꺼져요. 포트는 두 개를 여는데, 어디에 쓰는지는 다음 장에서 봐요. 아래 docker ps 결과를 보면 graph 컨테이너가 켜져 있어요. 오늘 보는 출력은 CPU 4개인 리눅스 컴퓨터에서 Neo4j 2026.11.0으로 받은 실제 결과예요. 모델이 뽑는 사실과 답은 여러분 컴퓨터에서 조금 다를 수 있어요.", part=("p2", "Neo4j 켜기"))

o = d.page("ports", "2. Neo4j 켜기", "7474번은 브라우저 화면, 7687번은 프로그램이 연결하는 포트")
js = O("152-12")
pretty = __import__("json").dumps(__import__("json").loads(js), indent=2, ensure_ascii=False)
t = Term(96, 200, 1728, [("cmd", "curl -s http://localhost:7474")] + out_rows(pretty, "json"), fs=28, title="터미널 (읽기 쉽게 줄을 나눴어요)", sid="ports")
o.append(t.html())
o.append(t.mark(1, t.find('"bolt_direct"'), "bolt://localhost:7687", NODE))
o.append(t.tag(1, t.find('"bolt_direct"'), "파이썬 코드가 연결하는 주소", NODE))
o.append(t.mark(2, t.find('"neo4j_version"'), "2026.11.0", SC))
o.append(t.mark(2, t.find('"neo4j_edition"'), "community", SC))
o.append(caption(200 + t.h + 40, "브라우저에서 http://localhost:7474를 열고 로그인하면 그래프를 그림으로 볼 수 있어요.", 3))
d.save("ports", o, "7474번에 curl로 요청하면 서버 정보가 JSON으로 와요. 화면에서는 읽기 쉽게 줄만 나눴어요. 프로그램은 bolt_direct에 적힌 7687번 주소로 연결하니, 파이썬 코드의 URI에 이 주소를 적어요. 버전은 2026.11.0이고, 무료로 쓰는 Community 에디션이에요. 브라우저에서 7474번을 열면 Neo4j Browser 화면이 나와요. 같은 사용자 이름과 비밀번호로 로그인해서 Cypher를 입력하면 결과를 노드와 화살표로 그려 줘요. 실습에서 그래프를 채운 다음 이 화면에서 한번 열어 보세요.")

# =====================================================================================================================
# part 3: Cypher로 만들고 찾기
# =====================================================================================================================
P3 = "3. Cypher로 만들고 찾기"
PAT = "(:Product {name: '스프링노트'})-[:CONTAINS]->(:Material {name: '니켈'})"
o = d.page("pattern", P3, "노드는 소괄호, 관계는 화살표로 적어요")
fs_ = 40
x0 = 96
o.append(p(f"position:absolute;left:{x0}px;top:310px;font-family:{MONO};font-size:{fs_}px;font-weight:700;color:{INK};white-space:pre", e(PAT)))


def at(s):
    return x0 + tw(PAT[:PAT.index(s)], fs_)


for k, (piece, lab, col, y_lab) in enumerate(((":Product", "라벨", NODE, 226), ("{name: '스프링노트'}", "속성", SC, 226), ("-[:CONTAINS]->", "방향이 있는 관계", SRC, 412), ("(:Material {name: '니켈'})", "노드 하나", NODE, 412))):
    x = at(piece)
    w = tw(piece, fs_)
    o.append(underline(1 + k, x + 4, x + w - 4, 372, col, 5))
    o.append(p(f"position:absolute;left:{x:.0f}px;top:{y_lab}px;font-size:34px;font-weight:700;color:{col};white-space:nowrap", e(lab), fade(1 + k)))
if x0 + tw(PAT, fs_) > 1824:
    warn("pattern", "pattern wider than the slide")
o.append(gnode(480, 680, "스프링노트", "Product", rise(5), fs=48))
o.append(gnode(1440, 680, "니켈", "Material", rise(5), fs=48))
o.append(gedge(480 + nhw("스프링노트", 48) + 14, 680, 1440 - nhw("니켈", 48) - 14, 680, "CONTAINS", 5, NODE, 5))
o.append(label(960, 636, "CONTAINS", NODE, 5, size=34))
o.append(caption(850, "위 한 줄은 아래 그림과 같은 뜻이에요.", 5, size=34))
d.save("pattern", o, "Cypher는 Neo4j에서 쓰는 질의 언어예요. 소괄호로 적은 것이 노드이고, 대괄호가 들어 있는 화살표가 관계예요. 콜론 뒤의 Product와 Material은 라벨인데, 노드의 종류를 나타내요. 중괄호 안의 name은 노드에 저장한 속성이에요. 관계에도 CONTAINS처럼 이름을 붙이고, 화살표는 상품에서 소재 쪽으로 그려요. 위의 한 줄을 그림으로 그리면 아래와 같아요. SQL과 비교하면 라벨은 테이블 이름, 속성은 열과 비슷해요.", part=("p3", "Cypher로 만들고 찾기"))

TOY = (SRCDIR / "toy.cypher").read_text(encoding="utf-8").rstrip()
o = d.page("toy", P3, "CREATE로 만들고 MATCH로 모두 찾아요")
c = Code(96, 190, 1728, TOY, title="toy.cypher", lang="txt", fs=26, sid="toy")
o.append(c.html())
o.append(c.band(1, 1, 1, NODE, 0.25))
o.append(c.tag(1, 1, "노드 둘, 관계 하나", NODE))
o.append(c.band(2, 3, 4, NODE, 0.25))
o.append(c.tag(2, 4, "있는 노드 사이에 관계만", NODE))
o.append(c.band(3, 6, 7, SRC, 0.25))
t = Term(96, 190 + c.h + 30, 1728, out_rows(O("152-01")), fs=28, title="cypher-shell 출력", sid="toy")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
o.append(c.band(4, 10, 10, ERR, 0.25))
o.append(c.tag(4, 10, "노드와 관계를 모두 지워요", ERR))
d.save("toy", o, "toy.cypher를 cypher-shell에 붙여 넣은 결과예요. 첫 문장은 스프링노트와 니켈 노드, 그 사이의 관계를 한 번에 만들어요. 두 번째 문장은 바인더 노드만 만들어요. 세 번째 문장은 MATCH로 이미 있는 바인더와 니켈을 찾아서 둘 사이에 관계만 추가해요. 네 번째 문장은 니켈로 이어진 상품을 모두 찾아요. 아래 출력처럼 스프링노트와 바인더가 나와요. 마지막 문장은 연습한 노드와 관계를 모두 지워요. 이 문장은 그래프 전체를 지우니 실제 데이터가 있는 곳에서는 실행하지 않아요.")

o = d.page("merge", P3, "CREATE는 항상 새로, MERGE는 없을 때만 만들어요")
r9 = O("152-09").split("\n")
c1 = Code(96, 200, 840, "CREATE (:Practice {name: '니켈'});\nCREATE (:Practice {name: '니켈'});\nMATCH (n:Practice {name: '니켈'})\nRETURN count(n) AS nodes;", title="CREATE 두 번", lang="txt", fs=34, sid="merge")
c2 = Code(984, 200, 840, "MATCH (n:Practice) DETACH DELETE n;\nMERGE (:Practice {name: '니켈'});\nMERGE (:Practice {name: '니켈'});\nMATCH (n:Practice {name: '니켈'})\nRETURN count(n) AS nodes;", title="모두 지우고 MERGE 두 번", lang="txt", fs=34, sid="merge")
o += [c1.html(), c2.html()]
ty = 200 + c2.h + 36
for k, (x, blk, col) in enumerate(((96, r9[1:3], ERR), (984, r9[4:6], A))):
    t = Term(x, ty, 840, out_rows("\n".join(blk)), fs=44, title="출력", sid="merge")
    o.append(f'<div{rise(1 + k)}>' + t.html() + '</div>')
    o.append(t.mark(1 + k, 1, blk[1], col))
    o.append(t.tag(1 + k, 1, "니켈 노드가 2개" if k == 0 else "니켈 노드는 1개", col, size=34))
o.append(caption(ty + 270, "문서에서 뽑은 사실은 MERGE로 저장해요. \"니켈\"이 여러 번 나와도 노드는 하나예요.", 3, size=34))
d.save("merge", o, "같은 니켈 노드를 CREATE로 두 번 만들면 2개, MERGE로 두 번 만들면 1개예요. 오른쪽에서는 첫 줄로 왼쪽에서 만든 노드부터 지웠어요. 지우지 않으면 MERGE가 이미 있는 두 노드를 찾아 써서 개수가 2로 나와요. MERGE는 라벨과 속성이 같은 노드가 있으면 그 노드를 쓰고, 없을 때만 만들어요. 문서에서 뽑은 사실을 CREATE로 저장하면 같은 상품이 사실마다 따로 생겨요. 예를 들어 천연고무와 이어진 스탬프와 향료와 이어진 스탬프가 서로 다른 노드가 돼요. 그러면 두 소재가 모두 든 상품을 찾을 때 스탬프가 빠져요. 연습용 라벨 Practice로 만든 노드는, 다 봤으면 오른쪽 첫 줄을 한 번 더 실행해서 지워요.")

# =====================================================================================================================
# part 4: 모델로 사실 뽑기
# =====================================================================================================================
P4 = "4. 모델로 사실 뽑기"
FC = src_lines("extract.py", "class Fact(BaseModel)", "</doc>\"\"\"")
o = d.page("fact_code", P4, "상품, 관계, 소재를 정해진 모양으로 뽑아요")
c = Code(96, 190, 1728, FC, title="extract.py", fs=20, sid="fact_code")
o.append(c.html())
o.append(c.mark(1, c.find("relation:"), 'Literal["들어감", "묻을 수 있음", "바꿀 수 있음"]', SET))
o.append(c.tag(1, c.find("relation:"), "세 가지 중에서만", SET))
o.append(c.mark(2, c.find("facts: list[Fact]"), "list[Fact]", SC))
o.append(c.tag(2, c.find("facts: list[Fact]"), "조각 하나에서 여러 개", SC))
o.append(c.band(3, c.find("상품 이름과 소재 이름은"), c.find("상품 이름과 소재 이름은"), A, 0.3))
d.save("fact_code", o, "LLM API와 프롬프팅 5강에서 배운 구조화 출력으로 사실을 받아요. 사실 하나는 Fact이고 상품, 관계, 소재를 product, relation, material에 적어요. relation은 Literal로 세 가지 중에서만 고르게 했어요. 관계 이름을 자유롭게 쓰게 하면 들어감, 포함, 함유처럼 매번 달라져서 그래프에서 찾기 어려워요. 조각 하나에 사실이 여러 개 있으니 Facts가 Fact의 리스트를 받아요. 색칠한 줄은 이름을 자료에 적힌 그대로 쓰라는 지시예요. 스프링노트와 스프링 노트처럼 띄어쓰기만 달라도 다른 노드가 되기 때문이에요. 스키마로는 모양만 맞출 수 있어서, 내용이 맞는지는 다음 두 장에서 원문과 비교해요.", part=("p4", "모델로 사실 뽑기"))

o = d.page("extract_run", P4, "조각 세 개에서 사실 11개를 뽑았어요")
t = Term(96, 190, 1728, [("cmd", "uv run src/extract.py")] + out_rows(O("152-02")), fs=28, title="터미널", sid="extract_run")
o.append(t.html())
for k, nm in enumerate(("allergy.md#1", "allergy.md#2", "allergy.md#3")):
    i = t.find("== " + nm)
    o.append(t.mark(1 + k, i, nm, SRC))
    j = t.find("== allergy.md#" + str(k + 2)) - 1 if k < 2 else len(t.rows) - 1
    o.append(t.rows_band(1 + k, i + 1, j, NODE, 0.16))
o.append(t.tag(4, t.find("[바꿀 수 있음]"), "원문에는 어떤 소재로 바꾼다고 적혀 있을까요?", ERR))
d.save("extract_run", o, "extract.py를 실행하면 알레르기 안내의 조각을 하나씩 모델에게 보내요. 첫 조각에서 네 개, 두 번째 조각에서 다섯 개, 세 번째 조각에서 두 개를 뽑았어요. 스탬프와 지우개에 천연고무와 향료가 들어간다는 문장도 사실 네 개로 나눠 적었어요. 그런데 첫 조각의 바꿀 수 있음을 보세요. 니켈이 든 상품을 니켈로 바꿀 수 있다고 해요. 원문에는 어떤 소재로 바꾼다고 적혀 있는지 다음 장을 보기 전에 매뉴얼에서 찾아보세요.")

WRONG = {(f[0], f[1], f[2]) for f in FACTS if f[1] == "CAN_SWAP"}
assert WRONG == {("스프링노트", "CAN_SWAP", "니켈"), ("바인더", "CAN_SWAP", "니켈")} and len(FACTS) == 11
o = d.page("extract_check", P4, "원문과 비교하니 사실 두 개가 틀렸어요")
items = []
for k, nm in enumerate(("allergy.md#1", "allergy.md#2", "allergy.md#3")):
    fs_ = [f for f in FACTS if f[3] == nm]
    facts_txt = "  ·  ".join(f'<span style="color:{ERR if (f[0], f[1], f[2]) in WRONG else NODE}">{e(f"{f[0]} {KO[f[1]]} {f[2]}")}</span>' for f in fs_)
    body = hi(MAN[nm], "플라스틱 링", ERR) if k == 0 else e(MAN[nm])
    items.append(flow_card(f"{nm}  ·  사실 {len(fs_)}개" + ("  ·  2개 틀림" if k == 0 else ""), body + f'<br><span style="font-size:27px;font-weight:700">{facts_txt}</span>', ERR if k == 0 else SRC, 1 + k, fs=28, html_body=True, nfs=26, pad=34))
o.append(stack(96, 200, 1728, items, 34))
d.save("extract_check", o, "매뉴얼의 문단마다 아래에 모델이 뽑은 사실을 적었어요. 첫 문단에는 니켈 대신 플라스틱 링으로 바꿀 수 있다고 적혀 있는데, 모델은 바꿀 소재에 니켈을 적었어요. 스프링노트와 바인더에서 하나씩, 두 개가 틀렸어요. 나머지 아홉 개는 원문과 맞아요. 세 번째 문단의 아주 적은 양이 묻을 수 있다는 내용도 들어감과 구분해서 뽑았어요. 틀린 두 개도 형식에는 맞아서 오류가 나지 않아요. 이대로 저장하면 어떤 결과가 나오는지 이어서 보고, 실습에서 고쳐요. 지금은 사실이 11개라 모두 읽었지만, 문서가 많으면 7강처럼 조각 몇 개의 정답을 사람이 적어 두고 모델이 몇 개를 맞혔는지 세요.")

# =====================================================================================================================
# part 5: 그래프에 저장하고 찾기
# =====================================================================================================================
P5 = "5. 그래프에 저장하고 찾기"
LOAD = src_lines("load.py", "REL = {", "            count += 1")
o = d.page("load_code", P5, "MERGE로 저장하고 관계마다 출처를 남겨요")
c = Code(96, 190, 1728, LOAD, title="load.py", fs=20, sid="load_code")
o.append(c.html())
o.append(c.mark(1, c.find("REL = {"), '"CONTAINS"', SET))
i = c.find("MERGE (m:Product")
o.append(c.mark(1, i, "$product", SET))
o.append(c.mark(1, i + 1, "$material", SET))
o.append(c.tag(1, i, "이름은 값으로 따로 넘겨요", SET))
o.append(c.mark(2, i + 2, "{REL[fact.relation]}", SET))
o.append(c.tag(2, i + 2, "코드에 정해 둔 세 이름 중 하나", SET))
o.append(c.mark(3, i + 3, "SET r.source = $source", SRC))
o.append(caption(190 + c.h + 40, "r.source에는 어느 조각에서 뽑았는지 적어요. 틀린 사실을 찾으면 이 출처로 원문을 확인해요.", 3, color=SRC))
o.append(c.mark(4, i, "{{name: $product}}", GRAY))
o.append(caption(190 + c.h + 100, "f-string에서 {{ }}는 중괄호를 글자 그대로 쓴다는 뜻이에요.", 4, color=SUB, size=28))
d.save("load_code", o, "뽑은 사실을 저장하는 load.py예요. 노드 두 개와 관계 하나를 모두 MERGE로 저장해서 같은 상품이나 소재가 두 번 생기지 않아요. 상품과 소재 이름은 4강에서 SQL의 %s에 값을 넘긴 것처럼 $product와 $material에 따로 넘겨요. 관계 이름은 REL에 적어 둔 세 이름 중에서 골라 넣어서, 모델이 쓴 글이 질의에 그대로 들어가지 않아요. r.source에는 사실을 뽑은 조각의 이름을 적어요. 답의 출처로도 쓰고, 틀린 사실을 찾았을 때 원문을 확인하는 데도 써요. 같은 사실이 두 조각에서 나오면 관계는 하나만 남고 source는 나중 조각의 이름으로 바뀌어요. 같은 내용이 여러 문서에 있다면 출처를 목록으로 모으게 고쳐야 해요.", part=("p5", "그래프에 저장하고 찾기"))

o = d.page("graph_view", P5, "상품 7개와 소재 4개가 관계 11개로 이어졌어요")
assert sorted({f[2] for f in FACTS}) == sorted(INGS) and sorted({f[0] for f in FACTS}) == sorted(PRODUCTS)
mp = {m: (230, 232 + k * 114) for k, m in enumerate(PRODUCTS)}
ip = {nm: (1120, 300 + k * 180) for k, nm in enumerate(INGS)}
for f in FACTS:
    (x1, y1), (x2, y2) = mp[f[0]], ip[f[2]]
    bad = (f[0], f[1], f[2]) in WRONG
    off = (-10 if f[1] == "CONTAINS" else 12) if f[0] in ("스프링노트", "바인더") else 0
    o.append(gedge(x1 + nhw(f[0], 32) + 10, y1 + off, x2 - nhw(f[2], 32) - 12, y2 + off, f[1], 2, ERR if bad else (NODE if f[2] == "니켈" else "#8FA39A"), 4 if bad else 3))
for m, (x, y) in mp.items():
    o.append(gnode(x, y, m, "Product", rise(1), fs=32))
for nm, (x, y) in ip.items():
    o.append(gnode(x, y, nm, "Material", rise(1), fs=32, tid="nickel" if nm == "니켈" else None))
o.extend(legend(1380, 260, 1))
t = Term(1380, 500, 444, [("cmd", "uv run src/load.py")] + out_rows(O("152-03")), fs=26, title="터미널", sid="graph_view")
o.append(t.html())
o.append(p(f"position:absolute;left:1380px;top:{500 + t.h + 40}px;width:444px;font-size:28px;font-weight:700;line-height:1.45;color:{ERR};word-break:keep-all", "빨간 점선은 잘못 뽑은 사실이에요. 플라스틱 링은 그래프에 없어요.", rise(3)))
o.append(pulse(3, "nickel"))
d.save("graph_view", o, "load.py를 실행한 뒤의 그래프예요. 왼쪽이 상품 7개, 오른쪽이 소재 4개이고, 화살표 11개가 뽑은 사실이에요. 실선은 들어감, 긴 점선은 묻을 수 있음, 짧은 점선은 바꿀 수 있음이에요. 빨간 점선은 앞에서 찾은 틀린 사실 두 개예요. 스프링노트와 바인더에서 니켈로 가는 화살표가 두 개씩 있고, 플라스틱 링 노드는 아예 없어요. 화살표만 봐서는 틀린 사실인지 알 수 없고, 원문과 비교했기 때문에 빨간색으로 표시할 수 있었어요. 니켈로 들어오는 초록 화살표를 따라가면 스프링노트, 바인더, 볼펜, 형광펜이 나와요.")

GA = (SRCDIR / "graph_ask.py").read_text(encoding="utf-8")
Q1 = "MATCH (m:Product)-[r:CONTAINS|MAY_CONTAIN]->(:Material {name: '니켈'})\nRETURN m.name AS product, type(r) AS relation, r.source AS source\nORDER BY relation, product"
Q3 = "MATCH (:Material {name: '천연고무'})<-[:CONTAINS]-(m:Product)-[:CONTAINS]->(:Material {name: '향료'})\nRETURN m.name AS product"
assert all(l.strip() in GA for l in Q1.split("\n") + Q3.split("\n"))
r4 = O("152-04").split("\n\n")
o = d.page("ask_milk", P5, "니켈과 이어진 상품 네 개를 모두 찾았어요")
c = Code(96, 190, 1728, Q1, title="graph_ask.py · 첫 번째 질문", lang="txt", fs=28, sid="ask_milk")
o.append(c.html())
o.append(c.mark(1, 0, "CONTAINS|MAY_CONTAIN", NODE))
o.append(c.tag(1, 0, "둘 중 하나", NODE))
t = Term(96, 190 + c.h + 30, 1728, [("cmd", "uv run src/graph_ask.py")] + out_rows(r4[0]), fs=28, title="터미널 (첫 번째 질문의 결과)", sid="ask_milk")
o.append(t.html())
o.append(t.rows_band(2, 2, 5, NODE, 0.18))
for k in range(2, 6):
    o.append(t.mark(3, k, "allergy.md#" + t.rows[k][1].split("allergy.md#")[1][0], SRC))
o.append(t.tag(3, 2, "저장해 둔 출처", SRC))
o.append(caption(190 + c.h + 30 + t.h + 36, "모델을 호출하지 않고 조건으로 찾아서, 그래프를 바꾸지 않으면 결과가 항상 같아요.", 4, size=34))
d.save("ask_milk", o, "graph_ask.py의 첫 번째 질문이에요. 관계 이름 두 개를 세로 막대로 이어 적으면 둘 중 하나만 맞아도 찾아요. 그래서 니켈이 들어가는 바인더와 스프링노트, 니켈이 묻을 수 있는 볼펜과 형광펜이 함께 나왔어요. 관계의 종류와 출처도 함께 나와요. 모델을 호출하지 않고 데이터베이스에서 조건으로 찾으니, 그래프를 바꾸지 않으면 몇 번을 실행해도 결과가 같아요. 이어지는 두 번째 질문에서는 니켈 대신 쓸 소재를 찾는데, 틀린 사실을 저장한 탓에 결과에 또 니켈이 나와요. 실습 5번에서 고쳐요.")

o = d.page("ask_both", P5, "두 소재가 모두 든 상품을 찾는 모양")
c = Code(96, 190, 1728, Q3, title="graph_ask.py · 세 번째 질문", lang="txt", fs=27, sid="ask_both")
o.append(c.html())
t = Term(96, 190 + c.h + 30, 1728, out_rows(r4[2]), fs=32, title="출력 (세 번째 질문의 결과)", sid="ask_both")
o.append(t.html())
gy = 190 + c.h + 30 + t.h + 150
gx = (300, 830, 1330)
o.append(gnode(gx[0], gy, "천연고무", "Material", rise(1), fs=42))
o.append(gnode(gx[1], gy, "m:Product", "Product", rise(1), fs=42, tid="mm"))
o.append(gnode(gx[2], gy, "향료", "Material", rise(1), fs=42))
o.append(gedge(gx[1] - nhw("m:Product", 42) - 14, gy, gx[0] + nhw("천연고무", 42) + 14, gy, "CONTAINS", 1, NODE, 5))
o.append(gedge(gx[1] + nhw("m:Product", 42) + 14, gy, gx[2] - nhw("향료", 42) - 14, gy, "CONTAINS", 1, NODE, 5))
o.append(label(gx[1], gy - 78, "이 자리에 맞는 상품을 찾아요", NODE, 2, size=30, mono=False))
d.save("ask_both", o, "세 번째 질문은 천연고무와 향료가 모두 든 상품이에요. 상품 m을 가운데 두고 양쪽 소재로 가는 관계를 한 줄에 적었어요. 천연고무를 왼쪽에 적어서 첫 번째 화살표가 왼쪽을 향할 뿐, 두 화살표 모두 상품에서 소재로 가요. 그림으로 그리면 아래와 같아요. 결과는 스탬프와 지우개예요. 같은 사실이 SQL 테이블에 있다면 GROUP BY와 HAVING으로도 찾을 수 있어요. 한 단계면 답이 나오는 질문이라 테이블로도 충분해요.")

# =====================================================================================================================
# part 6: 벡터 RAG와 비교하기
# =====================================================================================================================
P6 = "6. 벡터 RAG와 비교하기"
PK = src_lines("graph_rag.py", "class Pick(BaseModel)", "{question}\"\"\"")
PK = "\n".join(l for l in PK.split("\n") if '"""질문이 묻는' not in l)
o = d.page("pick", P6, "질문에서 소재를 고르고 코드로 다시 확인해요")
c = Code(96, 190, 1728, PK, title="graph_rag.py", fs=22, lh=1.5, sid="pick")
o.append(c.html())
o.append(c.mark(1, 1, 'Literal["니켈", "플라스틱 링", "천연고무", "향료", "송진", "없음"]', SET))
o.append(c.tag(1, 1, "이 이름 중에서만", SET))
o.append(c.mark(2, c.find("고객이 묻는 소재가"), "비슷한 소재로 바꿔 고르지 않아요.", ERR))
nut = [f"{f[0]} -[{KO[f[1]]}]-> {f[2]} ({f[3]})" for f in FACTS if f[2] == "송진"]
assert "고른 소재: 송진" in O("152-15") and nut[0] in O("152-15") and "고른 소재: 천연고무\n" + NF in O("152-16")
rows_ = [["송진 알레르기가 있어요", "송진", nut[0]], ["양모 알레르기가 있어요", "천연고무", "질문에 없는 이름이라, 찾지 않고 매뉴얼에 없다고 답했어요"]]
o.append(table(96, 190 + c.h + 24, 1728, [("질문", 480), ("모델이 고른 소재", 340), ("다음에 한 일", 908)], rows_, fs=26, rowh=76, colors={(0, 1): SET, (1, 1): ERR}, attrs=STAGGER(3, 100)))
d.save("pick", o, "그래프에서 찾으려면 고객의 질문에서 소재를 골라야 해요. 이 일은 모델에게 맡기고, Literal에 적은 이름과 없음 중에서만 고르게 했어요. 송진을 물으면 송진을 고르고 엽서를 찾아요. 그런데 매뉴얼에 없는 양모를 물었더니 모델은 천연고무를 골랐어요. 비슷한 소재로 바꿔 고르지 말라고 지시했는데도 그랬어요. 이대로 찾으면 천연고무가 든 스탬프와 지우개를 양모가 든 상품처럼 안내하게 돼요. 지시로는 막지 못했으니 코드로 막아요. compare()에서 모델이 고른 이름이 질문에 적혀 있는지 한 번 더 확인하고, 없으면 그래프에서 찾지 않고 정해 둔 없음 문장으로 답해요. 대신 고객이 천연고무를 라텍스라고 부르면, 스탬프와 지우개가 있는데도 없다고 답하게 돼요. 고객이 자주 쓰는 말은 소재 이름과 짝지은 표를 만들어 두고, 찾기 전에 바꿔 줘야 해요.", part=("p6", "벡터 RAG와 비교하기"))

GF = src_lines("graph_rag.py", "    cypher = \"\"\"", "        ORDER BY product\"\"\"")
o = d.page("facts_code", P6, "OPTIONAL MATCH로 바꿀 소재까지 찾아요")
c = Code(96, 184, 1728, GF, title="graph_rag.py · graph_facts()", lang="txt", fs=25, sid="facts_code")
o.append(c.html())
o.append(c.mark(1, 1, "(m:Product)-[r]->(:Material {name: $material})", NODE))
o.append(c.tag(1, 1, "관계의 종류는 상관없이", NODE))
o.append(c.band(2, 2, 2, SET, 0.3))
o.append(c.tag(2, 2, "없어도 상품은 남겨요", SET))
t = Term(96, 184 + c.h + 24, 1728, out_rows(O("152-05").split("== 그래프에서 꺼낸 사실 ==")[1].split("== 그래프 RAG ==")[0].strip("\n")), fs=25, lh=1.5, title="graph_facts(\"니켈\")의 결과 · 사실을 고치기 전", sid="facts_code")
o.append(f'<div{rise(3)}>' + t.html() + '</div>')
for i in range(len(t.rows)):
    if "바꿀 수 있음" in t.rows[i][1]:
        o.append(t.mark(4, i, "바꿀 수 있음", ERR))
o.append(t.tag(4, 1, "같은 사실이 세 번씩 나오고, 바꿀 소재도 니켈이에요", ERR))
d.save("facts_code", o, "그래프에서 사실을 찾는 질의예요. 첫 번째 MATCH는 니켈로 들어오는 관계를 종류와 상관없이 모두 찾아요. 두 번째 줄의 OPTIONAL MATCH는 그 상품을 어떤 소재로 바꿀 수 있는지 더 찾아요. OPTIONAL은 맞는 것이 없어도 앞의 결과를 남긴다는 뜻이고, SQL의 LEFT JOIN과 비슷해요. 그냥 MATCH로 쓰면 바꿀 소재가 없는 볼펜과 형광펜이 결과에서 빠져요. 아래는 틀린 사실을 고치기 전의 결과예요. 바꿀 수 있음 관계까지 니켈을 가리키고 있어서 같은 줄이 세 번씩 나와요. 이럴 때는 출처에 적힌 allergy.md 1번 문단을 다시 읽어요. 실습 5번에서 플라스틱 링으로 고치면 사실이 열 줄에서 여섯 줄로 줄어요. 바인더와 스프링노트에는 플라스틱 링으로 바꿀 수 있다는 줄이 하나씩만 남아요.")

r5 = O("152-05")
vec = r5.split("== 벡터 RAG (5강) ==")[1].split("고른 소재:")[0].strip().split("\n")
gra = r5.split("== 그래프 RAG ==")[1].strip()
o = d.page("side", P6, "벡터 RAG는 볼펜과 형광펜에 니켈이 없다고 했어요")
o.append(p(f"position:absolute;left:96px;top:200px;width:1728px;font-size:30px;font-weight:700;color:{Q}", e(r5.split("\n")[0])))
bad_ = lambda s: f'<span{MARK(3)} style="color:{ERR};font-weight:700;background:rgba(163,49,49,0.12);border-radius:4px">{s}</span>'  # noqa: E731
w1, w2, w3 = "볼펜과 형광펜에는 니켈이 없고", "바꿀 수 있습니다", "볼펜과 형광펜은 니켈이 포함되며"
assert w1 in vec[0] and w2 in gra and w3 in gra
items = [flow_card("벡터 RAG (5강) · " + vec[1], e(vec[0]).replace(w1, bad_(w1)), SRC, 1, fs=31, html_body=True, nfs=26, pad=28),
         flow_card("그래프 RAG · 사실을 고치기 전", e(gra).replace("\n", "<br>").replace(w2, bad_(w2)).replace(w3, bad_(w3)), NODE, 2, fs=31, html_body=True, nfs=26, pad=28)]
items.append(para("그래프 RAG는 네 상품을 모두 말했지만, \"묻을 수 있음\"을 \"포함\"으로 바꿔 썼어요.", 4, size=32))
o.append(stack(96, 265, 1728, items, 34))
d.save("side", o, "같은 질문에 두 방법이 쓴 답이에요. 벡터 RAG는 볼펜과 형광펜에 니켈이 없다고 했어요. 매뉴얼에는 같은 작업대에서 니켈을 다뤄서 아주 적은 양이 묻을 수 있다고 적혀 있으니, 알레르기가 있는 고객에게는 위험한 답이에요. 출처에 allergy.md 3번이 있는 것을 보면 맞는 조각을 읽고도 그 문장을 빠뜨렸어요. 그래프 RAG는 네 상품을 모두 말했어요. 묻을 수 있음을 관계로 따로 저장해 둬서 찾은 결과에 들어 있었기 때문이에요. 하지만 이 답도 그대로 보내기는 어려워요. 묻을 수 있는 볼펜과 형광펜도 니켈이 포함된다고 했고, 바꿀 수 있다면서 무엇으로 바꾸는지 말하지 않아요. 해요체로 쓰라는 지시도 지키지 않았어요. 실습 5번에서 사실을 고치면 플라스틱 링으로 바꿀 수 있다고 답하지만, 그때도 볼펜과 형광펜에 니켈이 들어간다고 적어요. 그래서 찾은 사실의 목록을 답과 함께 보여 주는 편이 안전해요. 마지막 줄은 코드로 붙인 문장이에요.")

o = d.page("many", P6, "상품이 흩어지면 조각 3개로는 3개만 봐요")
r14 = O("152-14").split("\n")
t = Term(96, 200, 1728, [("cmd", "uv run src/many_cards.py")] + out_rows("\n".join(r14)), fs=27, lh=1.8, title="터미널", sid="many")
o.append(t.html())
o.append(t.mark(1, 1, "3/6개", ERR))
o.append(t.mark(2, 2, "5/6개", ERR))
o.append(t.mark(3, 3, "6/6개", NODE))
nickel = r14[2].split("(")[1].rstrip(")").split(", ")
cy = 200 + t.h + 70
for k, m in enumerate(nickel):
    x = 96 + k * 292
    on = k < 3
    o.append(p(f"position:absolute;left:{x}px;top:{cy}px;width:268px;height:120px;box-sizing:border-box;display:flex;align-items:center;justify-content:center;border-radius:12px;background:#FFFFFF;border:{4 if on else 2}px solid {SRC if on else LINE};font-size:32px;font-weight:700;color:{INK if on else GRAY}", e(m), rise(1)))
o.append(p(f"position:absolute;left:96px;top:{cy + 136}px;width:852px;text-align:center;font-size:28px;font-weight:700;color:{SRC}", "조각 3개에 든 상품", fade(1)))
o.append(p(f"position:absolute;left:972px;top:{cy + 136}px;width:852px;text-align:center;font-size:28px;font-weight:700;color:{ERR}", "모델에게 넘어가지 않는 상품", fade(1)))
o.append(caption(cy + 220, "뽑아 둔 사실에서 찾으면 여섯 개가 모두 나와요. 뽑을 때 놓친 상품은 여기서도 빠져요.", 3))
d.save("many", o, "조각 하나에 상품 설명이 하나씩 있고, 니켈이 든 상품이 여섯 개라고 가정했어요. many_cards.py로는 검색이 완벽해서 니켈이 든 상품만 찾아온다고 보고 개수를 세요. 그래도 조각 3개를 넘기면 상품 세 개, 5개를 넘기면 다섯 개까지만 볼 수 있어요. 실제로 검색하면 다른 상품이 섞여서 더 적게 볼 수도 있어요. 조각 수를 늘리면 되지만, 상품이 몇 개인지 미리 알 수 없고 모델이 읽을 글도 길어져요. 사실을 미리 뽑아 두면 조건에 맞는 여섯 개가 모두 나와요. 물론 뽑을 때 놓친 상품은 여기서도 빠져요. 여기 나온 상품은 연습용으로 지었고, 모델과 데이터베이스 없이 셌어요.")

HOPS = (SRCDIR / "hops.cypher").read_text(encoding="utf-8").rstrip()
HQ = HOPS[HOPS.index("MATCH (m:Product)-[:CONTAINS]->{1,10}"):]
assert O("152-17").split("\n") == ["product", '"바인더"', '"스프링노트"', "product", '"바인더"', '"스프링노트"', '"탁상 달력"']
o = d.page("hops", P6, "부품의 부품까지 따라가면 탁상 달력도 나와요")
chain = [("탁상 달력", "Product"), ("금속 스탠드", "Material"), ("도금 나사", "Material"), ("니켈", "Material")]
xs = (230, 720, 1190, 1600)
for k, ((nm, kind), x) in enumerate(zip(chain, xs)):
    o.append(gnode(x, 260, nm, kind, rise(1), fs=38))
    if k < 3:
        o.append(gedge(x + nhw(nm, 38) + 12, 260, xs[k + 1] - nhw(chain[k + 1][0], 38) - 14, 260, "CONTAINS", 1, NODE, 5))
c = Code(96, 350, 1728, HQ, title="hops.cypher", lang="txt", fs=30, sid="hops")
o.append(c.html())
o.append(c.mark(2, 0, "{1,10}", SET))
o.append(c.tag(2, 0, "1~10단계", SET))
rows_ = [["니켈이 든 상품을 모두", "WHERE", "한 단계"], ["천연고무와 향료가 둘 다", "GROUP BY, HAVING", "관계 두 개"], ["부품의 부품까지 니켈이 든 상품", "WITH RECURSIVE", "->{1,10}"]]
o.append(table(96, 350 + c.h + 30, 1728, [("질문", 760), ("SQL 테이블", 520), ("그래프", 448)], rows_, fs=28, rowh=84, mono_cols=(1,), colors={(2, 1): ERR, (2, 2): NODE}, attrs=STAGGER(3, 90)))
o.append(caption(350 + c.h + 30 + table_h(rows_, 84) + 26, "위의 두 질문뿐이라면 이미 쓰는 PostgreSQL에 테이블을 하나 만들면 돼요.", 4))
d.save("hops", o, "탁상 달력에는 금속 스탠드가, 스탠드에는 도금 나사가 들어가고, 나사는 니켈로 도금했어요. 달력의 상품 설명만 봐서는 니켈이 들었는지 알 수 없어요. 한 단계만 찾으면 바인더와 스프링노트만 나와요. 관계 뒤에 중괄호로 1과 10을 적으면 한 단계부터 열 단계까지 따라가서 탁상 달력도 나와요. 달력에서 니켈까지는 세 단계라, 10을 2로 줄이면 탁상 달력이 다시 빠져요. 표의 위 두 질문은 SQL 테이블로도 쉽게 찾아요. 세 번째처럼 몇 단계인지 모르는 질문은 SQL에서 WITH RECURSIVE를 써야 하고 질의가 길어져요. Neo4j를 추가할지는 이런 질문이 얼마나 자주 들어오는지 보고 정해요. 탁상 달력은 연습용으로 추가한 상품이라 매뉴얼에는 없어요.")

o = d.page("no_edge", P6, "관계가 없다고 니켈이 없는 것은 아니에요")
SQLc = "MATCH (:Product {name: '스탬프'})-[r]->(i:Material)\nRETURN type(r) AS rel, i.name AS material;"
t = Term(96, 200, 1728, [("cmd2", l) for l in SQLc.split("\n")] + out_rows(O("152-10")), fs=30, title="cypher-shell", sid="no_edge")
o.append(t.html())
o.append(t.mark(1, 3, '"천연고무"', NODE))
o.append(t.mark(1, 4, '"향료"', NODE))
gy = 200 + t.h + 180
o.append(gnode(300, gy, "스탬프", "Product", rise(2), fs=40))
o.append(gnode(960, gy - 90, "천연고무", "Material", rise(2), fs=40))
o.append(gnode(960, gy + 40, "향료", "Material", rise(2), fs=40))
hx = 300 + nhw("스탬프", 40) + 12
o.append(gedge(hx, gy - 12, 960 - nhw("천연고무", 40) - 14, gy - 88, "CONTAINS", 2, NODE, 4))
o.append(gedge(hx, gy + 6, 960 - nhw("향료", 40) - 14, gy + 38, "CONTAINS", 2, NODE, 4))
o.append(gnode(1620, gy, "니켈", "Material", rise(3), fs=40))
o.append(f'<svg{fade(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M300,{gy + 50} C520,{gy + 190} 1400,{gy + 190} 1620,{gy + 50}" fill="none" stroke="{ERR}" stroke-width="4" stroke-dasharray="6 12"/></svg>')
o.append(label(960, gy + 204, "매뉴얼에 적혀 있지 않아요", ERR, 3, size=36, mono=False))
o.append(caption(gy + 280, "그래서 답 끝에 \"매뉴얼에 적힌 상품만 알려 드려요\"를 코드로 붙여요.", 4))
d.save("no_edge", o, "스탬프에서 나가는 관계를 모두 찾으니 천연고무와 향료만 나와요. 니켈 관계는 없어요. 그렇다고 스탬프에 니켈이 없다고 답하면 안 돼요. 매뉴얼에 니켈 이야기가 적혀 있지 않을 뿐이고, 스탬프에 니켈이 쓰였는지는 아직 아무도 확인하지 않았어요. 그런데 모델이 쓴 답만 읽으면 고객은 안내에 없는 상품은 써도 된다고 생각하기 쉬워요. 그래서 graph_rag.py에서는 답 끝에 매뉴얼에 적힌 상품만 알려 드린다는 문장을 코드로 붙여요. 모델에게 쓰라고 지시하면 빠뜨릴 수 있지만, 코드로 붙이면 항상 들어가요. 확인이 필요한 상품은 담당자에게 물어보고 매뉴얼에 적어 둬요.")

loose = O("152-06")
lines6 = [l for l in loose.split("\n") if ("교체가 가능하지 않음" in l or "추천" in l or ("안전" in l))]
for junk in ("### ", "> ", "**", "✅ ", "💡 ", "👉 ", "- "):
    lines6 = [l.replace(junk, "") for l in lines6]
lines6 = [l.strip() for l in lines6]
o = d.page("loose", P6, "규칙 한 줄을 빼자 사실에 없는 안내가 늘었어요")
c = Code(96, 190, 1728, "[사실]에 없는 말(안전하다, 괜찮다 같은 판단)은 쓰지 않아요. 표나 꾸밈 없이 세 문장 안으로 써요.", title="graph_answer()의 지시에서 뺀 줄", lang="txt", fs=32, sid="loose", hl={0: ERR})
o.append(c.html())
t = Term(96, 190 + c.h + 30, 1728, out_rows("\n".join(lines6)), fs=25, title="받은 답의 일부 (꾸밈 기호는 뺐어요)", sid="loose", lh=1.9)
o.append(t.html())
for k, w in enumerate(("교체가 가능하지 않음", "반드시 제조사에 문의", "바꾸는 것이 안전합니다")):
    hits = [i for i, (_, l) in enumerate(t.rows) if w in l]
    if hits:
        o.append(t.mark(1 + k, hits[0], w, ERR))
    else:
        warn("loose", f"'{w}' is split over two rows")
o.append(caption(190 + c.h + 30 + t.h + 36, "찾은 사실은 앞과 똑같은데, 모델이 답을 쓰면서 안내를 지어냈어요.", 5, size=34))
d.save("loose", o, "graph_answer()의 지시에서 한 줄을 빼고 니켈 질문을 다시 했어요. 이 줄에는 사실에 없는 말을 쓰지 말라는 규칙과 세 문장 안으로 쓰라는 규칙이 함께 있어요. 답이 훨씬 길어져서 화면에는 일부만 옮겼어요. 볼펜과 형광펜은 교체할 수 없다, 제조사에 문의해야 한다, 바꾸는 것이 안전하다는 말은 찾은 사실에 없어요. 그럴듯하게 읽히지만 우리 문구에서 확인한 적이 없는 안내예요. 사실을 맞게 찾아도 고객이 읽는 문장은 모델이 쓰니 이런 말이 섞일 수 있어요. 규칙 두 개를 함께 뺐으니, 어느 규칙의 영향인지 알고 싶으면 7강처럼 하나씩 빼고 다시 물어봐요.")

# =====================================================================================================================
# part 7: 자주 만나는 문제
# =====================================================================================================================
P7 = "7. 자주 만나는 문제"
o = d.page("e_auth", P7, "비밀번호가 다르면 AuthError가 나요")
err = O("152-07").strip("`")
BAD = "with GraphDatabase.driver('bolt://localhost:7687', auth=('neo4j', 'wrong-pass')) as d:\n    d.execute_query('RETURN 1')"
c0 = Code(96, 196, 1728, BAD, title="비밀번호를 일부러 틀리게 적은 코드", fs=31, sid="e_auth")
o.append(c0.html())
o.append(c0.mark(1, 0, "'wrong-pass'", ERR))
t = Term(96, 196 + c0.h + 40, 1728, out_rows(err), fs=31, title="출력 (앞부분)", sid="e_auth")
o.append(t.html())
o.append(t.box(1, t.find("Unauthorized"), "Unauthorized", lt(ERR)))
fx = Code(96, 196 + c0.h + 40 + t.h + 44, 1728, 'AUTH = ("neo4j", "shop12345")        # docker run의 NEO4J_AUTH와 같게\n# 볼륨이 남아 있으면 NEO4J_AUTH를 바꿔도 처음 정한 비밀번호를 써요', title="고치기", fs=31, sid="e_auth")
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
d.save("e_auth", o, "코드의 AUTH가 처음 정한 비밀번호와 다르면 AuthError가 나요. 메시지에 적힌 Unauthorized와 authentication failure는 인증에 실패했다는 뜻이에요. 뒷부분은 길어서 뺐어요. 비밀번호를 바꾸려고 컨테이너를 지우고 NEO4J_AUTH를 새로 적어도 이 오류가 날 수 있어요. 비밀번호는 볼륨 graph-data에 저장되어 있어서, 볼륨이 남아 있으면 처음 정한 비밀번호를 계속 써요. 연습용이라 데이터를 지워도 된다면 볼륨까지 지우고 다시 만들어요.", part=("p7", "자주 만나는 문제"))

o = d.page("e_case", P7, "관계 이름을 소문자로 쓰면 오류 없이 0줄이에요")
t = Term(96, 200, 1728, [("cmd2", "MATCH (m:Product)-[:contains]->(i:Material)"), ("cmd2", "RETURN m.name AS product;")] + out_rows(O("152-11")), fs=33, title="cypher-shell --format verbose", sid="e_case")
o.append(t.html())
o.append(t.box(1, 0, ":contains", lt(ERR)))
o.append(t.mark(2, t.find("0 rows"), "0 rows", ERR))
o.append(caption(200 + t.h + 50, "라벨과 관계 이름은 대소문자를 구분해요. load.py가 저장한 이름은 CONTAINS예요.", 3, size=34))
d.save("e_case", o, "관계 이름을 소문자 contains로 적었더니 오류 없이 결과만 0줄이에요. Cypher는 라벨과 관계 이름의 대소문자를 구분해서 contains와 CONTAINS를 다른 이름으로 봐요. 6강에서 source 이름을 틀리게 적었을 때도 오류 없이 0개가 나왔어요. 이대로 답을 만들면 모델이 빈 목록을 받고 해당하는 상품이 없다고 안내할 수 있어요. 결과가 0줄이면 라벨, 관계 이름, 화살표 방향부터 확인해요. 코드에서는 이름을 REL 한 곳에만 적어 두고 가져다 쓰면 이런 실수가 줄어요.")

# =====================================================================================================================
# part 8: 실무에서 쓰기
# =====================================================================================================================
P8 = "8. 실무에서 쓰기"
o = d.page("x_uses", P8, "관계를 따라가며 찾는 업무에 그래프를 써요")
rows_ = [["사내 조직", "(:Person)-[:WORKS_IN]->(:Team)", "이 팀과 아래 팀의 사람을 모두"],
         ["제조", "(:Part)-[:SUPPLIED_BY]->(:Vendor)", "이 공급처가 멈추면 영향을 받는 제품"],
         ["사내 규정", "(:Rule)-[:REFERS_TO]->(:Rule)", "이 조항을 바꾸면 함께 볼 조항"],
         ["우리 문구", "(:Product)-[:CONTAINS]->(:Material)", "부품까지 따라가서 니켈이 든 상품"]]
o.append(table(96, 210, 1728, [("업무", 260), ("노드와 관계", 780), ("자주 하는 질문", 688)], rows_, fs=30, rowh=132, mono_cols=(1,),
               colors={(3, 1): NODE}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 132) + 40, "\"모두\"를 묻고 여러 단계를 따라가야 하는 질문이 많으면 그래프가 잘 맞아요.", 2))
d.save("x_uses", o, "상품과 소재 말고도 그래프로 저장하면 편한 업무가 있어요. 회사 조직에서는 팀 아래에 팀이 있어서, 한 팀과 그 아래 팀의 사람을 모두 찾으려면 여러 단계를 따라가요. 공장에서는 공급처 한 곳이 멈췄을 때 어떤 부품과 제품이 영향을 받는지 찾아요. 사내 규정에서는 한 조항을 바꿀 때 그 조항을 참조하는 다른 조항을 찾아요. 위 세 줄의 라벨과 관계 이름은 예로 지은 거예요. 모델로 문서에서 뽑은 사실이라면, 고객이나 직원에게 보여 주기 전에 담당자가 확인하고 누가 언제 확인했는지도 남겨요.", part=("p8", "실무에서 쓰기"))

o = d.page("x_when", P8, "벡터 RAG와 그래프 RAG의 준비와 약점 비교")
rows_ = [["잘 답하는 질문", "다른 말로 물어도 비슷한 문단 찾기", "\"모두\", \"둘 다\", 여러 단계 떨어진 관계"],
         ["미리 할 일", "조각으로 나누고 임베딩하기", "모델로 사실을 뽑고 사람이 확인하기"],
         ["틀리는 이유", "필요한 조각이 3개 안에 없을 때", "사실을 놓치거나 잘못 뽑았을 때"],
         ["문서가 바뀌면", "바뀐 조각만 다시 임베딩", "그 조각의 사실을 다시 뽑고 확인하기"]]
o.append(table(96, 210, 1728, [("", 300), ("벡터 RAG (4~7강)", 714), ("그래프 RAG (8강)", 714)], rows_, fs=31, rowh=132,
               colors={(0, 1): SRC, (0, 2): NODE}, attrs=STAGGER(1, 100)))
o.append(caption(210 + table_h(rows_, 132) + 40, "벡터 RAG부터 만들고, 평가에서 못 맞힌 질문이 여러 관계를 물을 때 그래프를 추가해요.", 2))
d.save("x_when", o, "두 방법을 나란히 비교했어요. 벡터 RAG는 고객이 다른 말로 물어도 비슷한 문단을 찾고, 조각으로 나눠 임베딩하면 준비가 끝나요. 그래프 RAG로는 모두나 둘 다를 묻는 질문, 여러 단계를 따라가야 하는 질문에 빠짐없이 답하기 좋아요. 대신 모델로 문서를 모두 읽어 사실을 뽑고, 사람이 그 사실을 확인해야 해요. 문서가 많으면 이 비용이 커지니 일부로 먼저 재 봐요. 그래서 벡터 RAG부터 만들고 7강의 평가셋으로 재 봐요. 틀린 질문이 여러 관계를 따라가야 하는 질문이라면 그때 그래프를 추가해요. 한 단계면 답이 나오는 사실은 PostgreSQL 테이블에 저장해도 충분해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["neo4j.exceptions.AuthError: … authentication failure", "처음 정한 비밀번호와 달라요", "AUTH를 맞추고, 볼륨이 남아 있는지 확인해요"],
           ["docker logs graph에 Invalid value for password", "비밀번호가 8글자보다 짧아요", "8글자 이상으로 다시 만들어요"],
           ["같은 상품이 두 개씩 나와요", "CREATE로 저장했어요", "지우고 MERGE로 다시 저장해요"],
           ["MATCH 결과가 0줄이에요", "이름의 대소문자나 화살표 방향이 달라요", "REL에 적은 이름과 방향을 확인해요"],
           ["\"바꿀 수 있음\"의 소재가 니켈이에요", "모델이 사실을 잘못 뽑았어요", "출처로 원문을 읽고 관계를 고쳐요"]],
          "오늘 만난 오류와 증상을 모았어요. 첫 줄의 메시지는 가운데를 줄여 적었어요. 두 번째 줄은 컨테이너가 바로 꺼졌을 때 docker logs에서 볼 수 있는 메시지예요. 아래 세 줄은 오류 없이 결과만 이상해서 더 늦게 발견해요. 결과가 이상하면 관계에 적어 둔 source부터 확인해요.", fs=26, rowh=124)
d.recap([("Neo4j를 켤 때", "neo4j:2026.11", "docker run … -e NEO4J_AUTH=neo4j/shop12345 …", NODE),
         ("사실을 저장할 때", "MERGE", "MERGE (m:Product {name: $product})", SET),
         ("조건에 맞는 것을 찾을 때", "MATCH", "MATCH (m:Product)-[:CONTAINS]->(:Material {name: '니켈'})", NODE),
         ("맞는 것이 없어도 남길 때", "OPTIONAL MATCH", "OPTIONAL MATCH (m)-[s:CAN_SWAP]->(alt)", NODE),
         ("파이썬에서 질의할 때", "execute_query", "driver.execute_query(cypher, material=\"니켈\")", SRC),
         ("연습한 것을 지울 때", "DETACH DELETE", "MATCH (n) DETACH DELETE n", ERR)],
        "9강에서는 문서가 바뀌었을 때 색인을 원본과 같게 맞추는 프로그램을 만들어요.",
        "오늘 쓴 명령과 코드를 상황별로 모았어요. Neo4j는 공식 이미지로 켜고, 뽑은 사실은 MERGE로 저장해요. MATCH에는 찾고 싶은 모양을 적고, 없을 수도 있는 부분은 OPTIONAL MATCH로 적어요. 파이썬에서는 execute_query에 값을 따로 넘겨요. 마지막 줄은 그래프를 모두 지우니 연습할 때만 써요. 다음 강의에서는 문서를 고쳤는데 봇이 옛 규정으로 답하는 문제를 다뤄요. 그래프에 저장한 사실도 문서가 바뀌면 함께 바꿔야 해요.")
d.cheatsheet("그래프 RAG 한 장 요약",
             ("Cypher", NODE, [("(:Product {name: '스프링노트'})", "노드, 라벨, 속성"), ("-[:CONTAINS]->", "방향이 있는 관계"), ("A|B", "두 관계 중 하나"),
                              ("MERGE", "없을 때만 만들기"), ("OPTIONAL MATCH", "없어도 앞 결과 남기기"), ("->{1,10}", "1~10단계 따라가기"), ("DETACH DELETE", "노드와 관계 지우기")]),
             ("그래프 RAG", A, [("Fact", "product, relation, material"), ("Literal", "관계는 세 가지 중에서"), ("원문과 비교", "뽑은 사실은 사람이 확인"),
                               ("r.source", "관계마다 출처"), ("$product", "값은 따로 넘기기"), ("관계 없음", "적혀 있지 않다는 뜻"), ("답 끝의 안내", "코드로 붙이기")]),
             "왼쪽은 오늘 쓴 Cypher이고, 오른쪽은 그래프 RAG를 만들 때 지킬 것이에요. 모델이 뽑은 사실을 원문과 비교하는 일이 가장 놓치기 쉬우니, 저장하기 전에 확인해요.", kw=(450, 280))

PARTS = [("Lightbulb", Q, "빠짐없이 찾아야 하는 질문", "all_q", "plan"), ("Database", NODE, "Neo4j 켜기", "run", "ports"), ("Code", NODE, "Cypher로 만들고 찾기", "pattern", "merge"),
         ("Chat", A, "모델로 사실 뽑기", "fact_code", "extract_check"), ("Link", NODE, "그래프에 저장하고 찾기", "load_code", "ask_both"),
         ("Search", SRC, "벡터 RAG와 비교하기", "pick", "loose"), ("Warning", ERR, "자주 만나는 문제", "e_auth", "e_case"), ("Star", A, "실무에서 쓰기", "x_uses", "x_when")]
WANT = ["cover", "toc", "all_q", "table_graph", "plan", "run", "ports", "pattern", "toy", "merge", "fact_code", "extract_run", "extract_check",
        "load_code", "graph_view", "ask_milk", "ask_both", "pick", "facts_code", "side", "many", "hops", "no_edge", "loose", "e_auth", "e_case", "x_uses", "x_when",
        "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 모두 알려 달라는 질문에 벡터 RAG가 왜 상품을 빠뜨리는지 보고, 오늘 만들 순서를 확인해요. 2파트에서 Neo4j를 켜고, 3파트에서 Cypher로 노드와 관계를 만들고 찾아요. 4파트에서는 모델이 매뉴얼에서 사실을 뽑고, 우리가 원문과 비교해요. 5파트에서 그래프에 저장하고 찾아요. 6파트에서는 같은 질문의 답을 벡터 RAG와 비교하고, 그래프 RAG의 답에 남는 문제도 확인해요. 7파트는 자주 만나는 오류, 8파트는 회사에서 그래프를 쓰는 경우예요.")
