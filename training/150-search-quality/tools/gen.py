"""Generates every slide of "섞어 찾기, 거르기, 다시 고르기" (RAG 6강) and slides/deck.json.

Story: "2만 원"으로 물으면 벡터 검색(4강)이 적립금 안내를 1등으로 가져와요. Part 1 shows that miss and the four steps
added today. Part 2 narrows the search with WHERE source = ... (filter.py) and says when an app knows the screen. Part 3 is
pg_trgm: the 0.75 of "지우개", what a trigram is (show_trgm), and "막판 수령", which matches the wrong "수령" paragraph at
0.50. Part 4 mixes the two lists with RRF: compare.py over six questions, the rrf() code, the real scores of "10일"
(0.03252 and 0.01639: the right chunk is only in one list), and why distance and similarity can't be added. Part 5 asks the
model for 0~3 points (rerank_demo.py), moves refund.md#1 to the top and counts the model calls. Part 6 is all-zero
candidates, a right chunk that still gets a wrong "없음" answer, a wrong source name and the missing extension. Part 7 maps
question shapes to steps and filters documents by permission.

Every terminal line is real: tools/gen_responses.py (README answers, 150-01..04, 12) and tools/gen_slides_extra.py
(150-05..11 without 08: show_trgm and "막판 수령" scores, the RRF scores of "10일", distance against similarity,
a wrong source name, a database without pg_trgm, the source names) ran Ollama 0.40.25 with
qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b and pgvector/pgvector:pg18 (PostgreSQL 18.7, pg_trgm) on a 4-CPU
Linux machine (2027-01-02).

Layout rules (Stageshow SKILL.md, references/craft, annotations, teaching read for this deck):
1. one focal object a slide: the terminal, the code or one diagram; the rest is a satellite
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (same map as RAG 1~4강): the question orange, retrieved chunk and source blue,
   the model's answer teal, distance, similarity and scores purple, errors red, settings (WHERE, 0.3, k=60) magenta
5. a comparison changes one thing (with and without WHERE, by meaning and by letters, before and after rerank)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "섞어 찾기, 거르기, 다시 고르기", subject="RAG", n=6)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, SRC, A, SC, ERR, SET, NODE = OR, BL, TEAL, PUR, RED, MAG, GR
NF = "매뉴얼에 없는 내용이에요. 고객센터에 문의해 주세요."

MAN = {}
for path in sorted(Path(HERE, "..", "data", "manual").glob("*.md")):
    blocks = [b.strip() for b in path.read_text(encoding="utf-8").split("\n\n") if b.strip()]
    for i, b in enumerate(blocks[1:], start=1):
        MAN[f"{path.name}#{i}"] = b


def hi(text, word, color, order=None):
    """text with word painted in color (MARK fades it in on order)."""
    at = MARK(order) if order else ""
    c = color.lstrip("#")
    rgba = f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},0.2)"
    return e(text).replace(e(word), f'<span{at} style="background:{rgba};color:{color};font-weight:700;border-radius:4px">{e(word)}</span>')


def doc_card(x, y, w, name, text, color, attrs="", fs=30, word=None, order=None, tid=None):
    idt = f' id="{tid}"' if tid else ""
    body = hi(text, word, color, order) if word else e(text)
    return (f'<div{idt}{attrs} style="position:absolute;left:{x}px;top:{y}px;width:{w}px;box-sizing:border-box;padding:22px 30px;border-radius:16px;background:#FFFFFF;border:3px solid {color}">'
            + p(f"font-family:{MONO};font-size:22px;font-weight:700;color:{color}", e(name))
            + p(f"margin-top:10px;font-size:{fs}px;line-height:1.5;color:{INK};word-break:keep-all", body) + '</div>')


# =====================================================================================================================
# cover
# =====================================================================================================================
art = [chip(1090, 280, "2만 원", Q, rise(1), fs=34, mono=False),
       arrow(1232, 300, 1336, 254, LT[SRC], 2, 4, 14), arrow(1232, 326, 1336, 372, LT[SC], 2, 4, 14),
       chip(1350, 222, "벡터 1 2 3 4 5", LT[SRC], rise(2), fs=24, bg="#252C3A"),
       chip(1350, 350, "글자 1 2 3", LT[SC], rise(2), fs=24, bg="#252C3A"),
       arrow(1445, 412, 1445, 488, "#5FD3D9", 3, 4, 14),
       chip(1350, 500, "groups.md#3  1등", "#5FD3D9", rise(3), fs=28, bg="#252C3A")]
d.cover(["섞어 찾기, 거르기,", "다시 고르기"], ["벡터 검색이 놓친 조각을", "글자와 순위와 모델로 찾아요"], art,
        "지금까지는 벡터 검색 하나로 조각을 찾았어요. 오늘은 벡터 검색이 자주 틀리는 질문을 고쳐요. 오른쪽처럼 2만 원이라고만 물으면 벡터 검색으로는 엉뚱한 조각이 1등이에요. 글자를 비교하는 검색을 하나 더 만들어 두 결과를 순위로 섞으면 예약금 2만 원을 적은 조각이 1등이 돼요. 찾을 문서를 미리 좁히는 방법과, 모델이 후보를 읽고 다시 고르게 하는 방법도 함께 써 봐요.")

# =====================================================================================================================
# part 1: 숫자로 물었을 때
# =====================================================================================================================
cmp_ = {l.split(" | ")[0]: l.split(" | ")[1:] for l in O("150-03").split("\n")[1:]}
assert cmp_["2만 원"][:2] == ["points.md#1", "groups.md#3"]
o = d.page("scone", "1. 숫자로 물었을 때", "'2만 원'으로 물었더니 적립금 안내가 1등이에요")
o.append(chip(96, 210, "질문: 2만 원", Q, "", fs=34, mono=False))
o.append(doc_card(96, 320, 820, "벡터 검색 1등 · points.md#1", MAN["points.md#1"], GRAY, rise(1), fs=34))
o.append(doc_card(1004, 320, 820, "정답 조각 · groups.md#3", MAN["groups.md#3"], SRC, rise(2), fs=34, word="2만 원", order=3))
o.append(caption(680, "\"2만 원\"이 그대로 적힌 조각이 있는데도, 금액이 나오는 다른 조각의 거리가 더 가까웠어요.", 3))
d.save("scone", o, "4강의 벡터 검색에 2만 원이라고만 넣었어요. 1등은 적립금 안내예요. 결제 금액의 1%를 적립하고 1,000원부터 쓸 수 있다는 내용이라 2만 원과는 상관없어요. 정답은 오른쪽의 대량 주문 안내예요. 제작이 시작된 뒤에 취소하면 예약금 2만 원을 돌려드리지 않는다고 적혀 있어요. 임베딩은 글의 뜻을 벡터로 바꾼 것인데, 2만 원이라고만 쓰면 무엇을 묻는지 알 만한 말이 없어요. 그래서 금액이 나오는 다른 글과도 가깝게 나온 것으로 보여요. 고객과 상담원은 금액, 날짜, 상품 번호처럼 짧은 말로 자주 물어요. 오늘 보는 출력은 CPU 4개인 리눅스 컴퓨터에서 실제로 받은 결과이고, 여러분 컴퓨터에서는 거리와 점수가 조금 다를 수 있어요.", part=("p1", "숫자로 물었을 때"))

o = d.page("plan", "1. 숫자로 물었을 때", "검색의 앞뒤에 네 단계를 추가해요")
o.append(nbox(96, 420, 220, 140, "질문", Q, "고객이 보낸 글", order=1, fs=32, mono=False))
o.append(arrow(322, 490, 380, 490, Q, 1, 4, 14))
o.append(nbox(386, 420, 260, 140, "WHERE", SET, "① 범위 좁히기", order=1, fs=32))
o.append(arrow(652, 470, 720, 360, SRC, 2, 4, 14))
o.append(arrow(652, 510, 720, 620, SC, 2, 4, 14))
o.append(nbox(726, 290, 340, 140, "<=> 벡터 검색", SRC, "4강, 후보 5개", order=2, fs=30))
o.append(nbox(726, 550, 340, 140, "pg_trgm 글자", SC, "② 후보 5개까지", order=2, fs=30))
o.append(arrow(1072, 360, 1140, 470, SRC, 3, 4, 14))
o.append(arrow(1072, 620, 1140, 510, SC, 3, 4, 14))
o.append(nbox(1146, 420, 260, 140, "rrf()", SET, "③ 순위로 섞기", order=3, fs=32))
o.append(arrow(1412, 490, 1470, 490, A, 4, 4, 14))
o.append(nbox(1476, 420, 348, 140, "rerank()", A, "④ 모델이 0~3점, 3개", order=4, fs=32))
for k, (x, txt) in enumerate(((516, "2파트"), (896, "3파트"), (1276, "4파트"), (1650, "5파트"))):
    o.append(p(f"position:absolute;left:{x - 70}px;top:{360 if k != 1 else 220}px;width:140px;text-align:center;font-size:22px;font-weight:700;color:{GRAY}", txt, fade(5)))
o.append(caption(780, "네 단계는 따로 쓸 수 있어요. 질문에 따라 필요한 것만 골라요.", 5))
d.save("plan", o, "오늘 추가할 네 단계를 순서대로 놓았어요. 먼저 WHERE로 찾을 문서를 좁힐 수 있어요. 그다음 4강의 벡터 검색과 새로 만들 글자 검색으로 후보를 따로 찾아요. 두 결과는 rrf()에서 순위로 섞어 하나로 만들어요. 마지막으로 rerank()에서 후보를 하나씩 모델에게 보내 0점에서 3점까지 받고, 점수가 높은 3개를 남겨요. 상자 위의 회색 글씨는 그 단계를 배우는 파트예요. 네 단계를 항상 다 쓸 필요는 없어요. 단계마다 어떤 질문에 효과가 있는지 확인하고, 필요한 단계만 골라요.")

# =====================================================================================================================
# part 2: 범위 좁히기
# =====================================================================================================================
VS = '''def vector_search(conn, question: str, k: int = 5, source: str = "") -> list[tuple]:
    q = Vector(ollama.embed(model=EMBED_MODEL, input=question).embeddings[0])
    if source:
        sql = """SELECT id, source, no, content FROM chunks
                 WHERE source = %s
                 ORDER BY embedding <=> %s LIMIT %s"""
        return conn.execute(sql, (source, q, k)).fetchall()
    sql = "SELECT id, source, no, content FROM chunks ORDER BY embedding <=> %s LIMIT %s"
    return conn.execute(sql, (q, k)).fetchall()'''
o = d.page("filter_code", "2. 범위 좁히기", "source를 넘기면 그 문서 안에서만 찾아요")
c = Code(96, 210, 1728, VS, title="hybrid.py", fs=30, sid="filter_code")
o.append(c.html())
o.append(c.mark(1, 0, 'source: str = ""', SET))
o.append(c.band(2, 4, 4, SET, 0.3))
o.append(c.tag(2, 4, "이 문서의 조각만 남기고", SET))
o.append(c.tag(2, 5, "그 안에서 가까운 순서로", SRC))
o.append(c.mark(3, 6, "(source, q, k)", SET))
o.append(why("고객이 보고 있는 화면을 알면 다른 문서는 찾지 않아도 돼요", 4))
d.save("filter_code", o, "4강의 검색 함수에 source라는 매개변수를 추가했어요. 기본값이 빈 글자라서 아무것도 넘기지 않으면 4강처럼 모든 문서에서 찾아요. source를 넘기면 WHERE source = %s가 붙어요. 3강에서 조각마다 적어 둔 파일 이름을 여기서 써요. 그 파일의 조각만 먼저 남기고, 남은 조각을 거리가 가까운 순서로 정렬해요. 질문과 파일 이름은 %s 자리에 따로 넘겨요. 고객이 보낸 글을 SQL에 직접 이어 붙이면 SQL 인젝션이 생길 수 있어서예요.", part=("p2", "범위 좁히기"))

o = d.page("filter_run", "2. 범위 좁히기", "알레르기 안내에서만 찾으니 맞는 조각이 1등이에요")
t = Term(96, 200, 1728, [("cmd", "uv run src/filter.py")] + out_rows(O("150-01")), fs=34, lh=1.6, title="터미널 · 질문: 필기구 괜찮을까요?", sid="filter_run")
o.append(t.html())
o.append(t.mark(1, 2, "refund.md#3", ERR))
o.append(t.tag(1, 2, "\"필기구\"가 든 교환 안내", ERR))
i = t.find("== 알레르기")
o.append(t.mark(2, i, "WHERE source = 'allergy.md'", SET))
o.append(t.rows_band(3, i + 1, i + 3, SRC, 0.2))
o.append(t.mark(3, i + 1, "allergy.md#3", SRC))
o.append(t.tag(3, i + 1, "3등에서 1등으로", SRC))
d.save("filter_run", o, "고객이 알레르기 안내 화면에서 필기구 괜찮을까요라고 물었다고 해 봐요. 모든 문서에서 찾으면 교환 안내가 1등이에요. 필기구라는 말이 이 문단에만 있거든요. 고객이 궁금한 건 교환이 아니라 알레르기 소재가 들어 있는지예요. 알레르기 안내 파일에서만 찾으면 볼펜과 형광펜에는 주요 알레르기 소재가 들어가지 않는다는 조각이 1등이 돼요. 매뉴얼에는 필기구라는 말 대신 볼펜과 형광펜이라고 적혀 있는데, 범위를 좁히니 뜻이 가까운 이 조각이 앞으로 왔어요.")

o = d.page("filter_when", "2. 범위 좁히기", "질문의 범위가 확실할 때만 걸러요")
o.append(f'<div style="position:absolute;left:96px;top:210px;width:700px;height:620px;box-sizing:border-box;border-radius:28px;background:#FFFFFF;border:2px solid {LINE}"></div>')
o.append(p(f"position:absolute;left:96px;top:210px;width:700px;height:70px;box-sizing:border-box;padding:0 32px;border-bottom:2px solid {LINE};font-size:28px;font-weight:700;line-height:70px;color:{INK}", "소재와 알레르기 안내", ' id="screen"'))
for k, nm in enumerate(("allergy.md#1", "allergy.md#2", "allergy.md#3")):
    o.append(p(f"position:absolute;left:136px;top:{310 + k * 96}px;width:620px;font-size:24px;line-height:1.4;color:{SUB};white-space:nowrap;overflow:hidden", e(MAN[nm][:26] + "…")))
o.append(p(f"position:absolute;left:136px;top:700px;width:620px;box-sizing:border-box;padding:16px 24px;border-radius:14px;border:3px solid {Q};font-size:28px;color:{INK}", "필기구 괜찮을까요?", rise(1)))
o.append(arrow(808, 735, 940, 735, SET, 2, 5, 16))
o.append(p(f"position:absolute;left:960px;top:700px;box-sizing:border-box;padding:14px 22px;border-radius:12px;background:{TERM_BG};font-family:{MONO};font-size:26px;color:#F29AC6;white-space:nowrap",
           e('vector_search(conn, q, source="allergy.md")'), rise(2)))
o.append(p(f"position:absolute;left:960px;top:260px;width:864px;font-size:30px;font-weight:700;line-height:1.5;color:{SRC};word-break:keep-all", "어느 화면에서 물었는지 앱에서 알 수 있어요", rise(3)))
o.append(p(f"position:absolute;left:960px;top:330px;width:864px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "화면에 맞는 파일 이름을 넘기면, 고객이 상품 이름을 정확히 적지 않아도 그 문서에서 찾아요.", rise(3)))
o.append(p(f"position:absolute;left:960px;top:470px;width:864px;font-size:30px;font-weight:700;line-height:1.5;color:{ERR};word-break:keep-all", "잘못 거르면 정답이 결과에서 사라져요", rise(4)))
o.append(p(f"position:absolute;left:960px;top:540px;width:864px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "같은 화면에서 \"필기구 교환돼요?\"라고 물으면 답은 환불 문서에 있어요.", rise(4)))
d.save("filter_when", o, "범위를 좁히는 일은 어느 문서에서 찾을지 확실할 때만 해요. 그림처럼 고객이 알레르기 안내 화면에서 질문을 쓰면, 앱은 그 화면에 맞는 파일 이름을 source로 넘길 수 있어요. 그런데 같은 화면에서 필기구를 교환할 수 있는지 물으면 답은 환불 문서에 있어요. 알레르기 안내로 거르면 정답 조각은 결과에서 아예 빠져요. 뒤쪽 순위에도 나오지 않아요. 화면만 보고 질문의 범위를 정할 수 없다면 거르지 않는 편이 안전해요. 왼쪽 화면은 설명하려고 그린 그림이에요.")

# =====================================================================================================================
# part 3: 글자로 찾기
# =====================================================================================================================
SQL1 = "CREATE EXTENSION IF NOT EXISTS pg_trgm;\nSELECT source, no, round(word_similarity('지우개', content)::numeric, 2) AS score\nFROM chunks ORDER BY score DESC LIMIT 3;"
o = d.page("trgm_scone", "3. 글자로 찾기", "'지우개'가 적힌 조각은 0.75점, 다음은 0.25점이에요")
c = Code(96, 196, 1728, SQL1, title="psql", lang="txt", fs=24, sid="trgm_scone")
o.append(c.html())
o.append(c.mark(1, 0, "pg_trgm", SET))
o.append(c.tag(1, 0, "PostgreSQL에 함께 들어 있는 확장", SET))
o.append(c.mark(2, 1, "word_similarity('지우개', content)", SC))
t = Term(96, 196 + c.h + 28, 1728, [("cmd", "docker exec -it vdb psql -U postgres")] + out_rows(O("150-02")), fs=24, title="터미널", sid="trgm_scone")
o.append(t.html())
r = t.find("allergy.md  |  2")
o.append(t.mark(3, r, "0.75", SC))
o.append(t.tag(3, r, "\"스탬프와 지우개에는…\"", SRC))
o.append(t.rows_band(4, r + 1, r + 2, GRAY, 0.25))
o.append(t.tag(4, r + 2, "지우개라는 말은 없어요", GRAY))
d.save("trgm_scone", o, "PostgreSQL에는 pg_trgm이라는 확장이 함께 들어 있어요. CREATE EXTENSION으로 켜면 word_similarity()를 쓸 수 있어요. 첫 번째 글의 글자가 두 번째 글에 얼마나 들어 있는지 0에서 1 사이의 점수로 계산해 줘요. 지우개를 넣었더니 지우개가 적힌 알레르기 안내의 둘째 문단이 0.75로 가장 높아요. 그다음의 두 조각은 0.25예요. 지우개라는 말은 없는데 왜 0이 아닌지는 다음 장에서 봐요. 확장이 이미 켜져 있으면 NOTICE로 시작하는 줄이 하나 더 나오는데, 건너뛰었다는 안내라 그대로 두면 돼요.", part=("p3", "글자로 찾기"))

o = d.page("trgm_show", "3. 글자로 찾기", "pg_trgm은 글자를 세 개씩 묶어 비교해요")
sh = O("150-05").split("\n")[:4]
t = Term(96, 200, 1000, [("cmd", "SELECT show_trgm('지우개');")] + out_rows("\n".join(sh)), fs=36, lh=1.6, title="psql", sid="trgm_show")
o.append(t.html())
for h in ("0x172243", "7Bc", "0x463b66", "0x77a104"):
    o.append(t.mark(1, 3, h, SC))
for k, tri in enumerate(("␣␣지", "␣지우", "지우개", "우개␣")):
    o.append(chip(1180, 196 + k * 108, tri, SC, rise(2) + DELAY(k * 120), fs=46))
o.append(tag(1430, 350, "앞에 공백 둘, 뒤에 공백 하나를 붙여 세 글자씩", SC, 2, w=394, size=26))
o.append(caption(680, "\"지우개에는\"과는 네 묶음 중 셋이 겹쳐서 0.75, \"지나면\"과는 하나만 겹쳐서 0.25예요.", 3))
o.append(caption(760, "글자가 같으면 잘 찾지만, 같은 뜻을 다른 말로 물으면 겹치는 묶음이 없어요.", 4, color=SUB, size=30))
d.save("trgm_show", o, "trgm은 trigram의 줄임말이고 글자 세 개 묶음이라는 뜻이에요. 낱말 앞에 공백 두 개, 뒤에 공백 한 개를 붙인 다음 세 글자씩 묶어요. 지우개는 오른쪽처럼 네 묶음이 돼요. show_trgm()으로 보면 한글 묶음은 뜻 없는 값으로 바뀌어 나와서, 왼쪽의 네 값이 각각 어느 묶음인지는 화면만 보고 알 수 없어요. 매뉴얼에는 지우개에는이라고 적혀 있어서 앞의 세 묶음이 겹치고 0.75가 나와요. 앞 장에서 0.25가 나온 조각에는 지나면과 지역이라는 말이 있었어요. 공백 둘과 지로 시작하는 묶음 하나가 겹친 거예요.")

o = d.page("trgm_last", "3. 글자로 찾기", "'막판 수령'은 '수령'만 겹친 문단을 가져와요")
sl = O("150-05").split("\n")[5:]
SQL2 = "SELECT source, no, round(word_similarity('막판 수령', content)::numeric, 2) AS score\nFROM chunks ORDER BY score DESC LIMIT 3;"
t = Term(96, 200, 1728, [("cmd", l) for l in SQL2.split("\n")] + out_rows("\n".join(sl)), fs=29, title="psql", sid="trgm_last")
o.append(t.html())
i = t.find("0.50")
o.append(t.mark(1, i, "0.50", SC))
o.append(t.tag(1, i, "\"수령 창구는 평일 오전 8시부터…\"", ERR))
o.append(doc_card(96, 200 + t.h + 40, 1728, "정답 조각 · hours.md#2", MAN["hours.md#2"], SRC, rise(2), word="문 닫기 30분 전까지", order=2))
o.append(caption(200 + t.h + 40 + 160, "정답에는 \"막판\"도 \"수령\"도 없어요. 글자만 비교해서는 찾을 수 없어요.", 3))
d.save("trgm_last", o, "이번에는 막판 수령으로 점수를 계산했어요. 마지막으로 상품을 찾을 수 있는 시간을 묻는 말이에요. 1등은 여는 시간을 적은 hours.md의 첫째 문단이고 0.50이에요. 막판 수령의 여섯 묶음 중에서 수령의 세 묶음이 수령 창구는이라는 말과 겹쳤어요. 정답은 둘째 문단의 문 닫기 30분 전까지인데, 막판도 수령도 적혀 있지 않아서 점수가 낮아요. 글자만 비교하면 이렇게 다른 말로 물었을 때 정답을 놓쳐요. 벡터 검색으로는 어떤 조각이 나왔는지 4파트의 표에서 확인해요.")

KS = '''def keyword_search(conn, question: str, k: int = 5) -> list[tuple]:
    sql = """SELECT id, source, no, content FROM chunks
             WHERE word_similarity(%s, content) > 0.3
             ORDER BY word_similarity(%s, content) DESC LIMIT %s"""
    return conn.execute(sql, (question, question, k)).fetchall()'''
o = d.page("keyword_code", "3. 글자로 찾기", "keyword_search()로 0.3보다 높은 조각만 가져오기")
c = Code(96, 210, 1728, KS, title="hybrid.py", fs=30, lh=2.2, sid="keyword_code")
o.append(c.html())
o.append(c.mark(1, 2, "> 0.3", SET))
o.append(c.tag(1, 2, "우연히 겹친 조각을 빼요", SET))
o.append(c.mark(2, 3, "DESC", SC))
o.append(c.tag(2, 3, "점수가 높은 순서", SC))
o.append(c.mark(3, 4, "(question, question, k)", SET))
o.append(c.tag(3, 4, "%s가 세 개라 질문을 두 번 넘겨요", SET))
o.append(caption(210 + c.h + 56, "결과는 vector_search()와 같은 (id, source, no, content) 순서예요. 그래야 두 결과를 섞을 수 있어요.", 4))
d.save("keyword_code", o, "글자 검색을 함수로 만들었어요. WHERE에서 점수가 0.3보다 높은 조각만 남기고, 점수가 높은 순서로 k개를 가져와요. 앞에서 본 0.25처럼 한 묶음만 우연히 겹친 조각은 여기서 빠져요. 0.3은 이 매뉴얼로 시험해 보고 정한 값이라, 문서가 바뀌면 다시 정해야 해요. SQL에 질문이 두 번 나오니 값도 두 번 넘겨요. 결과의 순서를 vector_search()와 똑같이 맞춰 두면 다음에 만들 rrf()가 두 결과를 같은 방법으로 읽을 수 있어요.")

# =====================================================================================================================
# part 4: 순위로 섞기
# =====================================================================================================================
o = d.page("compare", "4. 순위로 섞기", "두 검색이 놓치는 질문은 서로 달라요")
t = Term(96, 200, 1728, [("cmd", "uv run src/compare.py")] + out_rows(O("150-03")), fs=28, lh=1.75, title="터미널", sid="compare")
o.append(t.html())
for k, (nm, good) in enumerate((("2만 원", "groups.md#3"), ("채팅으로 반품 신청", "refund.md#2"))):
    i = t.find(nm + " |")
    assert cmp_[nm][2].split(",")[0] == good
    o.append(t.mark(1 + k, i, good, A, nth=1))
    o.append(t.tag(1 + k, i, ("글자 검색이 찾았어요", "벡터 검색이 찾았어요")[k], A))
for k, (nm, txt) in enumerate((("10일", "정답은 refund.md#1"), ("막판 수령", "정답은 hours.md#2"))):
    i = t.find(nm + " |")
    o.append(t.box(3, i, cmp_[nm][2].split(",")[0], ERR, nth=1, pad=3, width=3))
    o.append(t.tag(3, i, txt, ERR))
o.append(caption(200 + t.h + 48, "섞은 결과는 여섯 중 넷이 맞아요. \"10일\"은 5파트에서 고치고, \"막판 수령\"은 오늘 방법으로 고쳐지지 않아요.", 4))
d.save("compare", o, "질문 여섯 개를 두 방법으로 찾고 섞었어요. 지우개와 편의점은 두 검색이 모두 맞았어요. 2만 원은 벡터 검색이 틀렸지만 글자 검색이 맞아서 섞은 결과도 맞아요. 채팅으로 반품 신청에서는 글자 검색이 틀렸어요. 채팅으로라는 말이 든 대량 주문 안내가 1등이었지만, 섞고 나니 벡터 검색으로 찾은 반품 안내가 1등이 됐어요. 10일은 섞어도 대량 주문 안내가 1등이라 틀렸어요. 막판 수령은 두 검색이 모두 틀렸고, 섞은 결과의 3등 안에도 정답이 없어요. 둘 다 못 찾은 조각은 섞는다고 나오지 않아요. 여섯 질문은 차이를 보이려고 고른 것이라 이 결과로 어느 방법이 더 정확한지 말할 수는 없어요. 7강에서 질문 20개로 다시 재요.", part=("p4", "순위로 섞기"))

RRF = '''def rrf(*result_lists: list[tuple], k: int = 60) -> list[tuple]:
    scores = {}
    rows = {}
    for results in result_lists:
        for rank, row in enumerate(results, start=1):
            chunk_id = row[0]
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)
            rows[chunk_id] = row
    order = sorted(scores, key=lambda chunk_id: scores[chunk_id], reverse=True)
    return [rows[chunk_id] for chunk_id in order]'''
o = d.page("rrf_code", "4. 순위로 섞기", "RRF는 순위마다 1 / (60 + 순위)를 더해요")
c = Code(96, 196, 1728, RRF, title="hybrid.py", fs=28, lh=1.8, sid="rrf_code")
o.append(c.html())
o.append(c.lsp(1, 0, 1))
o.append(c.tag(1, 0, "검색 결과를 몇 개든 받아요", SET))
o.append(c.lsp(2, 4, 1))
o.append(c.tag(2, 4, "1등부터 번호를 매겨요", SC))
o.append(c.lsp(3, 6, 1))
o.append(c.lsp(4, 8, 1))
o.append(c.tag(4, 8, "점수가 높은 순서로", SC))
o.append(lspot_off(5))
o.append(why("거리와 글자 점수는 그대로 더할 수 없어서 순위만 써요", 5))
d.save("rrf_code", o, "RRF는 Reciprocal Rank Fusion의 줄임말이고, 순위의 역수를 더해서 합친다는 뜻이에요. 별표가 붙은 매개변수는 검색 결과를 몇 개든 받아요. 결과마다 enumerate로 1등부터 번호를 매기고, 60에 순위를 더한 값으로 1을 나눠서 그 조각의 점수에 더해요. 두 결과에 모두 나온 조각은 점수를 두 번 받으니 앞으로 와요. 마지막에는 점수가 높은 순서로 정렬해요. 60은 RRF를 소개한 논문에서 쓴 값이에요. 값이 클수록 1등과 2등의 점수 차이가 작아져요.")

o = d.page("rrf_calc", "4. 순위로 섞기", "'10일'의 정답은 점수를 한 번만 받았어요")
r6 = O("150-06").split("\n")
assert "refund.md#1" not in r6[0] and r6[1].split(": ")[1].startswith("refund.md#1, groups.md#1")
t = Term(96, 196, 1728, out_rows("\n".join(r6)), fs=30, title="출력 · 질문: 10일", sid="rrf_calc")
o.append(t.html())
o.append(t.mark(1, 0, "groups.md#1", SRC))
o.append(t.mark(1, 1, "refund.md#1", SC))
o.append(t.mark(1, 1, "groups.md#1", SC))
by = 196 + t.h + 50
for k, (nm, frm, val, col) in enumerate((("groups.md#1", "1/(60+1) + 1/(60+2)", r6[2].split()[1], ERR), ("refund.md#1", "1/(60+1)", r6[3].split()[1], A))):
    y = by + k * 100
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:300px;font-family:{MONO};font-size:34px;font-weight:700;color:{col};white-space:nowrap", e(nm), rise(2 + k)))
    o.append(p(f"position:absolute;left:420px;top:{y}px;font-family:{MONO};font-size:34px;color:{INK};white-space:nowrap", e(f"= {frm} = {val}"), rise(2 + k)))
o.append(tag(1130, by + 23, "벡터 1등, 글자 2등", SRC, 2))
o.append(tag(1130, by + 123, "벡터 검색의 5개에는 없고, 글자 1등", SC, 3))
o.append(caption(by + 220, "두 결과에 모두 나온 조각이 앞서요. 어느 조각이 질문에 맞는지는 순위로 알 수 없어요.", 4))
d.save("rrf_calc", o, "10일이 왜 틀렸는지 점수를 출력해 봤어요. 벡터 검색의 1등은 10개 넘게 주문할 때의 안내예요. 정답인 환불 안내는 벡터 검색의 후보 5개에 없어요. 글자 검색에서는 환불 안내가 1등, 대량 주문 안내가 2등이에요. 대량 주문 안내는 61분의 1과 62분의 1을 더해 0.03252를 받았고, 환불 안내는 61분의 1만 받아서 0.01639예요. RRF에서는 두 검색에 모두 나온 조각이 유리해서, 정답이 한쪽에만 나온 질문에서는 이렇게 밀릴 수 있어요. 이럴 때는 글을 직접 읽고 점수를 매기는 리랭크가 필요해요.")

o = d.page("units", "4. 순위로 섞기", "거리와 글자 점수를 그대로 더할 수 없는 이유")
r7 = O("150-07").split("\n")
t = Term(96, 196, 1728, out_rows("\n".join(r7)), fs=30, title="출력 · 질문: 10일", sid="units")
o.append(t.html())
by = 196 + t.h + 60
for k, ln in enumerate(r7):
    nm = ln.split()[0]
    dist, sim = float(ln.split()[2]), float(ln.split()[5])
    y = by + k * 200
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:{SRC};white-space:nowrap", e(nm)))
    o.append(bar(520, y + 60, dist * 600, 40, SRC, 1, label_="거리 (작을수록 가까움)", value=f"{dist:.3f}", fs=26))
    o.append(bar(520, y + 116, sim * 600, 40, SC, 2, label_="글자 점수 (클수록 비슷함)", value=f"{sim:.2f}", fs=26))
o.append(tag(1300, by + 80, "거리는 groups가 더 가까워요", SRC, 1))
o.append(tag(1300, by + 336, "글자 점수는 refund가 두 배예요", SC, 2))
d.save("units", o, "10일 질문에서 두 조각의 거리와 글자 점수를 함께 출력했어요. 거리는 작을수록 좋고 글자 점수는 클수록 좋으니 방향이 반대예요. 값의 폭도 달라요. 두 조각의 거리는 0.524와 0.643으로 비슷한데 글자 점수는 0.50과 1.00으로 두 배 차이가 나요. 방향을 맞춰서 더하더라도 차이가 큰 글자 점수에 따라 순서가 거의 정해져요. RRF에서는 거리와 점수 대신 1등, 2등 같은 순위만 쓰기 때문에 이 문제가 없어요.")

# =====================================================================================================================
# part 5: 모델로 다시 고르기
# =====================================================================================================================
_hy = Path(HERE, "..", "src", "hybrid.py").read_text(encoding="utf-8")
_rr = _hy[_hy.index("class Relevance"):].rstrip("\n").split("\n")
_rr = [l for l in _rr if '"""후보 조각마다' not in l]
_i, _j = _rr.index(""), None
_q = _rr.index("[질문]")
_d = next(k for k, l in enumerate(_rr) if l.startswith('</doc>"""'))
_rr = _rr[:_q - 1] + ['..."""'] + _rr[_d + 1:]
del _rr[_i]
RR = "\n".join(_rr)
o = d.page("rerank_code", "5. 모델로 다시 고르기", "후보마다 모델에게 0~3점을 받아 다시 정렬해요")
c = Code(96, 196, 1728, RR, title="hybrid.py (질문과 자료를 넣는 부분은 줄였어요)", fs=22, lh=1.42, sid="rerank_code")
o.append(c.html())
o.append(c.mark(1, 1, "Literal[0, 1, 2, 3]", SC))
o.append(c.tag(1, 1, "이 네 값만 올 수 있어요", SC))
ic = c.find("ollama.chat(")
o.append(c.band(2, ic, ic + 5, A, 0.22))
o.append(c.tag(2, c.find("for row in rows:"), "후보 하나에 모델 호출 한 번", A))
isrt = c.find("scored.sort(")
o.append(c.band(3, isrt, isrt + 1, SC, 0.25))
o.append(c.tag(3, isrt + 1, "점수가 높은 keep개만", SC))
d.save("rerank_code", o, "리랭크는 후보를 질문과 하나씩 짝지어 다시 점수를 매기는 일이에요. 점수는 LLM API와 프롬프팅 5강에서 배운 Literal로 0, 1, 2, 3만 오게 정했어요. 지시에는 몇 점이 무슨 뜻인지 적어서, 후보마다 같은 기준으로 매기게 했어요. for 문이 후보마다 모델을 한 번씩 호출하니 후보가 5개면 다섯 번이에요. 마지막에는 점수가 높은 순서로 정렬하고 keep개, 기본값으로 3개를 남겨요. 질문과 자료를 넣는 부분은 화면에서 줄였으니 전체는 파일에서 확인해요.", part=("p5", "모델로 다시 고르기"))

o = d.page("rerank_run", "5. 모델로 다시 고르기", "세 질문 중 두 질문의 1등이 바뀌었어요")
t = Term(96, 196, 1728, [("cmd", "uv run src/rerank_demo.py")] + out_rows(O("150-04")), fs=24, title="터미널", sid="rerank_run")
o.append(t.html())
i = t.find("2점  refund.md#1")
o.append(t.rows_band(1, i, i, A, 0.25))
o.append(t.tag(1, i, "섞은 결과에서는 2등", A))
i = t.find("2점  hours.md#1")
o.append(t.rows_band(2, i, i, ERR, 0.2))
o.append(t.tag(2, i, "상관없는 조각도 2점", ERR))
i = t.find("2점  allergy.md#2")
o.append(t.rows_band(3, i, i, A, 0.25))
o.append(t.tag(3, i, "엽서에 송진이 들어가요", A))
i = t.find("2점  shipping.md#3")
o.append(t.rows_band(4, i, i, A, 0.25))
o.append(t.tag(4, i, "1등 그대로", A))
d.save("rerank_run", o, "섞은 후보 5개를 모델이 다시 읽고 점수를 매겼어요. 10일 질문에서는 2등이던 환불 안내가 2점을 받아 1등이 됐어요. 그런데 여는 시간을 적은 hours.md#1도 2점을 받았어요. 모델이 매긴 점수도 틀릴 수 있다는 뜻이에요. 점수가 같으면 섞은 결과에서 앞에 있던 조각이 먼저 와서 정답이 1등이 됐어요. 송진 질문에서는 알레르기라는 말이 든 조각이 1등이었는데, 엽서에 송진이 들어간다는 조각이 올라왔어요. 그 문장은 조각의 뒷부분에 있어서 화면에서는 잘렸어요. 울릉도 질문은 1등이 그대로이고, 상관없는 두 조각이 0점을 받았어요.")

o = d.page("rerank_10", "5. 모델로 다시 고르기", "'10일'의 1등이 환불 안내로 바뀌었어요")
L4 = O("150-04").split("\n")
cand = L4[1].split(": ")[1].split(", ")
sc = {l.split()[1]: l.split()[0] for l in L4[2:5]}
after = [l.split()[1] for l in L4[2:5]]
assert after[0] == "refund.md#1"
o.append(p(f"position:absolute;left:96px;top:200px;font-size:28px;font-weight:700;color:{SUB}", "섞은 후보 (RRF 순서)"))
o.append(p(f"position:absolute;left:1124px;top:200px;font-size:28px;font-weight:700;color:{SUB}", "리랭크한 뒤 (남긴 3개)", fade(1)))
for k, nm in enumerate(cand):
    o.append(chip(96, 260 + k * 104, f"{k + 1}  {nm}", SRC if nm == "refund.md#1" else GRAY, "", fs=32, tid=f"c{k}"))
for k, nm in enumerate(after):
    col = A if nm == "refund.md#1" else GRAY
    src_id = f"c{cand.index(nm)}"
    o.append(chip(1124, 260 + k * 104, f"{sc[nm]}  {nm}", col, f' data-build-in="fly order {1 + k}" data-from="{src_id}"', fs=32))
o.append(doc_card(96, 820, 1728, "refund.md#1", MAN["refund.md#1"], A, rise(4), fs=28, word="10일 안에", order=4))
d.save("rerank_10", o, "10일로 물었을 때 리랭크하기 전과 후의 순서예요. 왼쪽은 RRF로 섞은 5개이고, 오른쪽은 모델의 점수로 다시 정렬하고 남긴 3개예요. 다음으로 넘길 때마다 후보가 하나씩 오른쪽으로 옮겨 가요. 2등이던 환불 안내가 1등이 되고, 5등이던 여는 시간 안내도 2점을 받아 2등이 됐어요. 1등이던 대량 주문 안내는 1점을 받아 3등이에요. 아래 문단에는 받은 날부터 10일 안에라는 말이 그대로 있어요. RRF에서는 순위만 더했지만, 리랭크에서는 모델이 질문과 글을 함께 읽고 점수를 매겨요.")

o = d.page("rerank_cost", "5. 모델로 다시 고르기", "질문 하나에 모델 호출이 다섯 번 늘어요")
CALLS = [("찾고 섞기", [("ollama.embed", 1, SRC), ("SELECT", 2, SET)]), ("리랭크", [("ollama.chat", 5, A)])]
for g, (lab, calls) in enumerate(CALLS):
    y = 270 + g * 210
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:220px;line-height:60px;font-size:36px;font-weight:700;color:{INK};white-space:nowrap", e(lab), rise(1 + g)))
    x = 320
    for nm, n, col in calls:
        for k in range(n):
            o.append(chip(x, y, nm, col, rise(1 + g) + DELAY(k * 120), fs=30))
            x += tw(nm, 30) + 32 + 24
o.append(tag(1606, 480 + 30, "후보 수만큼", A, 2))
o.append(caption(700, "회사에서는 리랭크에 제한 시간을 둬요. 시간을 넘기면 섞은 순서를 그대로 써서 답을 보내요.", 3))
d.save("rerank_cost", o, "10일 질문 하나를 처리할 때의 호출 횟수를 세었어요. 찾고 섞는 데는 질문을 임베딩하는 요청 한 번과 SQL 두 번이 필요해요. 리랭크는 후보 5개마다 4B 모델을 한 번씩, 모두 다섯 번 호출해요. 후보를 늘리면 호출도 그만큼 늘어요. 시간은 컴퓨터마다 달라서 재지 않았으니, 실습에서 time 명령으로 직접 재 봐요. 서비스에서는 제한 시간을 정하고, 넘으면 섞은 순서를 그대로 써요. 순서가 자주 틀리는 질문에만 리랭크를 쓰기도 해요.")

# =====================================================================================================================
# part 6: 빈 결과와 오류
# =====================================================================================================================
o = d.page("all_zero", "6. 빈 결과와 오류", "후보가 모두 0점이면 모델에 묻지 않고 답해요")
r12 = O("150-12")
t = Term(96, 196, 1728, out_rows(r12[r12.index("질문: 울릉도"):].strip("\n")), fs=25, lh=1.6, title="uv run src/hybrid_rag.py (뒤의 두 질문)", sid="all_zero")
o.append(t.html())
o.append(t.mark(1, 2, "shipping.md#3", A))
o.append(t.tag(1, 3, "맞는 조각을 받고도 없다고 답했어요", ERR))
o.append(t.mark(2, 8, "(없음)", ERR))
o.append(t.mark(3, 9, NF, A))
ZERO = "return [(row[1], row[2], row[3], None) for score, row in ranked if score > 0]   # find()\n\nif not rows:                                            # answer()\n    return Answer(answer=NOT_FOUND, sources=[]), []     # 5강의 정해 둔 문장"
c = Code(96, 196 + t.h + 36, 1728, ZERO, title="hybrid_rag.py", fs=26, sid="all_zero")
o.append(f'<div{rise(4)}>' + c.html() + '</div>')
d.save("all_zero", o, "고친 검색을 5강의 답하기에 연결한 hybrid_rag.py의 결과예요. 만년필은 매뉴얼에 없는 상품이라 후보가 모두 0점을 받았어요. find()가 0점인 조각을 모두 빼니 넘길 조각이 없고, answer()는 모델에 요청하지 않고 정해 둔 문장으로 답해요. 5강에서는 상관없는 조각 세 개가 그대로 넘어갔어요. 울릉도 질문은 섬 지역 배송비가 적힌 조각이 넘어갔는데도 모델이 매뉴얼에 없다고 답했어요. 문단에는 제주와 섬 지역이라고만 적혀 있어서, 모델이 울릉도를 섬 지역으로 연결하지 못한 것으로 보여요. 검색이 맞아도 답은 틀릴 수 있으니 7강에서는 검색과 답을 따로 재요.", part=("p6", "빈 결과와 오류"))

o = d.page("e_narrow", "6. 빈 결과와 오류", "source 이름이 틀려도 오류는 나지 않아요")
c = Code(96, 196, 1728, 'vector_search(conn, "필기구 괜찮을까요?", k=3, source="allergy")', title="파이썬", fs=28, sid="e_narrow")
o.append(c.html())
o.append(c.box(1, 0, '"allergy"', ERR, pad=1, width=3))
t = Term(96, 196 + c.h + 28, 1728, out_rows(O("150-09")), fs=30, title="출력", sid="e_narrow")
o.append(t.html())
o.append(t.mark(1, 0, "0", ERR))
t2 = Term(96, 196 + c.h + 28 + t.h + 40, 1728, [("cmd", "SELECT DISTINCT source FROM chunks ORDER BY source;")] + out_rows(O("150-11")), fs=24, title="psql · 저장된 이름 확인", sid="e_narrow")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, t2.find("allergy.md"), "allergy.md", SRC))
d.save("e_narrow", o, "source에 allergy.md 대신 allergy를 넣었어요. 오류 메시지는 없고 찾은 조각 수만 0이에요. WHERE에 맞는 행이 하나도 없을 뿐 SQL에는 문제가 없어서, 틀린 줄 알아차리기 어려워요. 이대로 답하면 고객은 매뉴얼에 있는 내용도 없다고 안내받아요. 이름이 헷갈리면 SELECT DISTINCT source로 저장된 이름을 확인해요. 서비스에서는 source로 쓸 수 있는 이름의 목록을 코드에 적어 두고, 목록에 없는 이름이면 오류를 내요.")

o = d.page("e_trgm", "6. 빈 결과와 오류", "pg_trgm을 켜지 않으면 함수를 찾지 못해요")
c0 = Code(96, 196, 1728, 'keyword_search(conn, "지우개")', title="파이썬 · pg_trgm을 켜지 않은 데이터베이스", fs=26, sid="e_trgm")
o.append(c0.html())
t = Term(96, 196 + c0.h + 24, 1728, out_rows(O("150-10")), fs=25, title="출력", sid="e_trgm")
o.append(t.html())
o.append(t.box(1, 0, "word_similarity(unknown, text) does not exist", ERR, pad=6))
fx = Code(96, 196 + c0.h + 24 + t.h + 40, 1728, "docker exec -it vdb psql -U postgres\nCREATE EXTENSION IF NOT EXISTS pg_trgm;", title="고치기", lang="sh", fs=28, sid="e_trgm")
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
o.append(caption(196 + c0.h + 24 + t.h + 40 + fx.h + 36, "확장은 데이터베이스마다 켜요. 컨테이너를 새로 만들었다면 다시 켜야 해요.", 3))
d.save("e_trgm", o, "pg_trgm을 켜지 않은 데이터베이스에서 글자 검색을 하면 word_similarity라는 함수가 없다는 오류가 나요. 괄호 안의 unknown과 text는 함수에 넘긴 두 값의 타입이에요. 확장은 한 번 켜면 그 데이터베이스에 계속 남아요. 컨테이너를 새로 만들거나 다른 데이터베이스에 연결했다면, psql로 들어가 CREATE EXTENSION을 다시 실행해요. 화면에는 Traceback의 앞줄을 빼고 옮겼어요.")

# =====================================================================================================================
# part 7: 질문에 맞게 쓰기
# =====================================================================================================================
o = d.page("x_which", "7. 질문에 맞게 쓰기", "질문의 모양에 따라 먼저 써 볼 방법")
rows_ = [["상품 코드, 금액, 날짜처럼 짧은 말", "글자 검색", "벡터 검색은 짧은 말에서 자주 틀려요"],
         ["매뉴얼과 다른 말로 쓴 문장", "벡터 검색", "글자 검색으로는 겹치는 말이 없어요"],
         ["어느 화면이나 제품의 질문인지 알 때", "WHERE", "범위가 확실할 때만 써요"],
         ["정답이 후보에 있는데 순서가 틀릴 때", "리랭크", "후보 수만큼 모델을 더 호출해요"]]
o.append(table(96, 210, 1728, [("질문의 모양", 720), ("먼저 쓸 방법", 400), ("이유나 조건", 608)], rows_, fs=28, rowh=110,
               colors={(0, 1): SC, (1, 1): SRC, (2, 1): SET, (3, 1): A}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 110) + 40, "후보 5개 안에 정답이 없으면 리랭크로는 못 고쳐요. 검색이나 매뉴얼의 글부터 고쳐요.", 2))
d.save("x_which", o, "오늘 배운 방법을 질문의 모양으로 나눴어요. 상품 코드나 금액처럼 짧은 말로 물으면 글자 검색이 잘 찾아요. 고객이 매뉴얼과 다른 말로 물으면 겹치는 글자가 없으니 벡터 검색이 필요해요. 화면이나 제품을 알면 WHERE로 범위를 좁혀요. 정답이 후보 안에 있는데 순서가 틀리면 리랭크를 써요. 막판 수령처럼 후보에도 정답이 없으면 리랭크는 도움이 되지 않아요. 이때는 매뉴얼에 마지막 수령 시간이라는 말을 넣는 것처럼 문서를 고치는 방법도 있어요. 회사에서는 리랭크에 크로스 인코더를 쓰기도 해요. 질문과 글을 함께 읽고 점수만 내도록 만든 모델이에요. 이 과목에서는 이름만 소개해요.", part=("p7", "질문에 맞게 쓰기"))

o = d.page("x_dept", "7. 질문에 맞게 쓰기", "볼 수 없는 문서는 검색할 때 빼요")
o.append(nbox(96, 330, 400, 160, "고객", Q, "\"배송이 늦으면 보상돼요?\"", order=1, fs=32, mono=False))
o.append(arrow(504, 410, 620, 410, SET, 2, 5, 16))
o.append(p(f"position:absolute;left:640px;top:370px;box-sizing:border-box;padding:16px 24px;border-radius:12px;background:{TERM_BG};font-family:{MONO};font-size:28px;color:#F29AC6;white-space:nowrap",
           e("WHERE scope = ANY('{고객}')"), rise(2)))
o.append(arrow(1260, 410, 1376, 410, SRC, 3, 5, 16))
o.append(nbox(1384, 330, 440, 160, "고객용 배송 안내", SRC, "볼 수 있는 조각만 후보로", order=3, fs=32, mono=False))
o.append(nbox(1384, 560, 440, 140, "상담팀의 보상 기준", GRAY, "처음부터 후보에 없음", order=4, fs=30, mono=False))
o.append(caption(780, "모델에게 \"말하지 마\"라고 지시해도 답에 나올 수 있으니, 처음부터 넘기지 않아요.", 4))
d.save("x_dept", o, "WHERE는 권한을 지킬 때도 써요. 조각마다 누가 볼 수 있는지 저장해 두고, 고객이 물으면 고객용 조각에서만 찾아요. 상담팀만 보는 보상 기준은 처음부터 후보에 들어오지 않아요. 모델에게 이 내용은 말하지 말라고 지시하는 방법도 있지만, LLM API와 프롬프팅 6강에서 봤듯이 지시는 지켜지지 않을 때가 있어요. 어떤 문서까지 볼 수 있는지는 질문이나 화면에서 받은 값으로 정하지 않고, 서버에서 로그인한 사용자의 권한을 보고 정해요. 이 방법은 9강에서 직접 만들어요. 그림의 scope라는 이름도 9강의 코드에서 가져왔어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["UndefinedFunction: function word_similarity(unknown, text) does not exist", "pg_trgm 확장을 켜지 않았어요", "psql에서 CREATE EXTENSION pg_trgm;"],
           ["거른 뒤에 조각이 0개예요", "source 이름이 틀렸어요 (allergy, allergy.md)", "SELECT DISTINCT source FROM chunks;"],
           ["글자 검색의 결과가 비어 있어요", "글자가 겹치지 않거나 0.3보다 낮아요", "psql에서 점수를 먼저 확인해요"],
           ["정답이 2등에 머물러요", "정답이 한쪽 검색에만 나왔어요", "리랭크로 후보를 다시 읽어요"],
           ["리랭크가 너무 느려요", "후보 수만큼 모델을 호출해요", "후보를 줄이고 필요한 질문에만 써요"]],
          "오늘 만난 증상과 오류를 모았어요. 첫 줄은 실제 오류 메시지예요. 둘째 줄은 오류 없이 결과만 비어서 원인을 찾기 더 어려워요. 나머지 줄에는 결과가 이상할 때 어느 단계를 확인할지 적었어요. 먼저 정답 조각이 후보에 있는지 보고, 있으면 순서를, 없으면 검색을 고쳐요.",
          cols=(("메시지·증상", 700), ("원인", 540), ("해결", 488)), fs=25, rowh=116)
d.recap([("찾을 문서를 알 때", "WHERE", "vector_search(conn, q, source=\"allergy.md\")", SET),
         ("짧은 말로 물을 때", "word_similarity", "keyword_search(conn, q)  # > 0.3", SC),
         ("두 결과를 합칠 때", "rrf()", "rrf(vector_search(…), keyword_search(…))", SET),
         ("후보의 순서가 틀릴 때", "rerank()", "rerank(question, candidates[:5])", A),
         ("후보가 모두 0점일 때", "NOT_FOUND", "모델에 묻지 않고 정해 둔 문장으로", A)],
        "7강에서는 질문 20개로 벡터 검색과 섞은 검색을 비교하고, 검색과 답을 따로 재요.",
        "오늘 배운 방법을 언제 쓰는지로 정리했어요. 찾을 문서를 알면 WHERE로 좁히고, 짧은 말로 묻는 질문에는 글자 검색을 추가해요. 두 결과는 rrf()로 순위만 보고 합쳐요. 후보의 순서가 틀리면 모델이 다시 읽게 하고, 후보가 모두 0점이면 정해 둔 문장으로 답해요. 7강에서는 이 방법들로 검색이 정말 나아졌는지 질문 20개로 재요.")
d.cheatsheet("섞어 찾기, 거르기, 다시 고르기 한 장 요약",
             ("코드", SET, [("WHERE source = %s", "한 문서 안에서만 찾기"), ("CREATE EXTENSION pg_trgm", "글자를 비교하는 확장 켜기"), ("word_similarity(q, c)", "글자가 얼마나 들어 있는지 (0~1)"),
                           ("1 / (60 + 순위)", "검색마다 더하는 RRF 점수"), ("Literal[0, 1, 2, 3]", "리랭크 점수로 올 수 있는 값"), ("rerank(q, rows, keep=3)", "후보마다 모델 호출 한 번")]),
             ("언제", A, [("금액, 날짜, 코드", "글자 검색"), ("다른 말로 물음", "벡터 검색"), ("1등이 서로 다름", "RRF, 그다음 리랭크"),
                         ("화면, 권한을 앎", "WHERE"), ("모두 0점", "정해 둔 문장, 상담원 연결"), ("너무 느림", "후보 줄이기, 제한 시간")]),
             "왼쪽은 오늘 쓴 코드이고, 오른쪽은 질문에 따라 쓸 방법이에요. 단계를 추가할 때마다 코드와 걸리는 시간이 늘어나니, 7강의 점수로 효과를 확인하고 필요한 것만 남겨요.", kw=(360, 300))

PARTS = [("Lightbulb", Q, "숫자로 물었을 때", "scone", "plan"), ("Settings", SET, "범위 좁히기", "filter_code", "filter_when"), ("Search", SC, "글자로 찾기", "trgm_scone", "keyword_code"),
         ("Link", SET, "순위로 섞기", "compare", "units"), ("Activity", A, "모델로 다시 고르기", "rerank_code", "rerank_cost"), ("Warning", ERR, "빈 결과와 오류", "all_zero", "e_trgm"),
         ("Star", SRC, "질문에 맞게 쓰기", "x_which", "x_dept")]
WANT = ["cover", "toc", "scone", "plan", "filter_code", "filter_run", "filter_when", "trgm_scone", "trgm_show", "trgm_last", "keyword_code",
        "compare", "rrf_code", "rrf_calc", "units", "rerank_code", "rerank_run", "rerank_10", "rerank_cost", "all_zero", "e_narrow", "e_trgm",
        "x_which", "x_dept", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 벡터 검색이 2만 원이라는 질문에서 왜 틀렸는지 보고, 검색에 추가할 네 단계를 확인해요. 2파트에서는 WHERE로 범위를 좁히고, 3파트에서는 pg_trgm으로 글자 검색을 만들어요. 4파트에서 두 결과를 RRF로 섞고, 5파트에서 모델이 후보를 다시 고르게 해요. 6파트에서는 후보가 모두 0점일 때와 자주 만나는 오류를 다뤄요. 7파트에서는 질문에 따라 어느 방법을 쓸지 정해요.")
