"""Generates every slide of "섞어 찾기, 거르기, 다시 고르기" (RAG 6강) and slides/deck.json.

Story: "스콘" 한 낱말로 물으면 뜻으로 찾기(4강)가 와이파이 조각을 1등으로 가져와요. Part 1 shows that miss and the four
devices added today. Part 2 narrows the search with WHERE source = ... (filter.py) and says when an app knows the
screen. Part 3 is pg_trgm: the 0.67 of "스콘", what a trigram is (show_trgm), and why "라스트 오더" scores 0.14 against
"마지막 주문". Part 4 mixes the two lists with RRF: compare.py over six questions, the rrf() code, the real scores of
"10분" (0.03252 and 0.03202), and why distance and similarity can't be added. Part 5 asks the model for 0~3 points
(rerank_demo.py), moves refund.md#1 to the top and counts the model calls. Part 6 is all-zero candidates, a filter that is too
narrow and the missing extension. Part 7 maps question shapes to devices and filters company documents by team.

Every terminal line is real: tools/gen_responses.py (README answers, 150-01..04) and tools/gen_slides_extra.py
(150-05..11 without 08: show_trgm and "라스트 오더" scores, the RRF scores of "10분", distance against similarity,
a wrong source name, a database without pg_trgm, the source names) ran Ollama 0.40.25 with
qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b and pgvector/pgvector:pg18 (PostgreSQL 18.7, pg_trgm).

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
RUNN = " 출력은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b, pgvector 1.0.0(PostgreSQL 18.7)으로 실제로 받은 결과예요. 같은 모델이라도 컴퓨터에 따라 순위와 점수가 조금 달라요."
RUNE = " 결과는 qwen3-embedding:0.6b와 pgvector 1.0.0(PostgreSQL 18.7, pg_trgm)으로 실제로 받은 값이에요."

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


def chunk_name(line):
    return line.split()[0]


# =====================================================================================================================
# cover
# =====================================================================================================================
art = [chip(1120, 280, "스콘", Q, rise(1), fs=34, mono=False),
       arrow(1232, 300, 1336, 254, LT[SRC], 2, 4, 14), arrow(1232, 326, 1336, 372, LT[SC], 2, 4, 14),
       chip(1350, 222, "뜻으로 1 2 3 4 5", LT[SRC], rise(2), fs=24, bg="#252C3A"),
       chip(1350, 350, "글자로 1 2 3", LT[SC], rise(2), fs=24, bg="#252C3A"),
       arrow(1445, 412, 1445, 488, "#5FD3D9", 3, 4, 14),
       chip(1350, 500, "allergy.md#2  1등", "#5FD3D9", rise(3), fs=28, bg="#252C3A")]
d.cover(["섞어 찾기, 거르기,", "다시 고르기"], ["뜻으로 찾기가 놓친 조각을", "글자와 순위와 모델로 되찾아요"], art,
        "오늘은 4강의 검색을 단단하게 만들어요. 오른쪽 그림처럼 스콘 한 낱말로 물으면 뜻으로 찾기는 엉뚱한 조각을 1등으로 가져와요. 글자로 찾기를 하나 더 돌리고 두 결과를 순위로 섞으면, 스콘이 든 알레르기 안내 조각이 1등으로 올라와요. 그 앞뒤로 찾을 범위를 줄이는 거르기와, 후보를 모델이 다시 점수 매기는 리랭크도 붙여요. 네 장치 모두 오늘 실제로 돌린 결과로 봐요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
cmp_ = O("150-03").split("\n")
o = d.page("scone", "1. 들어가기", "'스콘' 한 낱말로 물으면 뜻으로 찾기가 엉뚱한 1등을 줘요")
o.append(chip(96, 210, "질문: 스콘", Q, "", fs=34, mono=False))
o.append(doc_card(96, 320, 820, "뜻으로 찾기 1등 · seats.md#1", MAN["seats.md#1"], GRAY, rise(1), fs=34))
o.append(doc_card(1004, 320, 820, "정답 조각 · allergy.md#2", MAN["allergy.md#2"], SRC, rise(2), fs=34, word="스콘", order=3))
o.append(caption(680, "낱말 하나짜리 질문은 뜻을 담을 문장이 없어서, 벡터가 엉뚱한 조각과 가까워지기도 해요.", 3))
d.save("scone", o, "스콘이라는 한 낱말로 4강의 뜻으로 찾기를 돌렸더니 와이파이와 콘센트 이야기가 든 seats.md#1이 1등으로 왔어요. 스콘이 들어간 문단은 알레르기 안내의 둘째 문단인데 1등이 아니었어요. 임베딩은 문장의 뜻을 숫자로 바꾸는데, 낱말 하나짜리 질문은 기댈 문장이 거의 없어요. 손님은 메뉴 이름, 금액, 상품 번호처럼 낱말 하나로 자주 물어요. 이런 질문에는 글자가 똑같은 조각을 찾는 방법이 더 잘 맞아요. 오늘은 그 방법을 붙이고, 두 방법을 섞어요." + RUNE, part=("p1", "들어가기"))

o = d.page("plan", "1. 들어가기", "오늘은 찾기 앞뒤에 장치 네 개를 붙여요")
o.append(nbox(96, 420, 220, 140, "질문", Q, "손님이 친 글", order=1, fs=32, mono=False))
o.append(arrow(322, 490, 380, 490, Q, 1, 4, 14))
o.append(nbox(386, 420, 260, 140, "WHERE", SET, "① 범위 줄이기", order=1, fs=32))
o.append(arrow(652, 470, 720, 360, SRC, 2, 4, 14))
o.append(arrow(652, 510, 720, 620, SC, 2, 4, 14))
o.append(nbox(726, 290, 340, 140, "<=> 뜻으로", SRC, "4강, 후보 5개", order=2, fs=30))
o.append(nbox(726, 550, 340, 140, "pg_trgm 글자로", SC, "② 후보 5개", order=2, fs=30))
o.append(arrow(1072, 360, 1140, 470, SRC, 3, 4, 14))
o.append(arrow(1072, 620, 1140, 510, SC, 3, 4, 14))
o.append(nbox(1146, 420, 260, 140, "rrf()", SET, "③ 순위로 섞기", order=3, fs=32))
o.append(arrow(1412, 490, 1470, 490, A, 4, 4, 14))
o.append(nbox(1476, 420, 348, 140, "rerank()", A, "④ 모델이 0~3점, 3개", order=4, fs=32))
for k, (x, txt) in enumerate(((516, "2파트"), (896, "3파트"), (1276, "4파트"), (1650, "5파트"))):
    o.append(p(f"position:absolute;left:{x - 70}px;top:{360 if k != 1 else 220}px;width:140px;text-align:center;font-size:22px;font-weight:700;color:{GRAY}", txt, fade(5)))
o.append(caption(780, "네 장치는 모두 따로 켜고 끌 수 있어요. 질문 모양에 따라 필요한 것만 써요.", 5))
d.save("plan", o, "오늘 붙일 장치 네 개를 한 그림에 놓았어요. 먼저 WHERE로 찾을 범위를 줄일 수 있어요. 그다음 4강의 뜻으로 찾기 옆에 글자로 찾기를 하나 더 돌려서 후보를 두 줄 받아요. rrf()가 두 줄을 순위로 섞어 한 줄로 만들어요. 마지막으로 rerank()가 후보를 하나씩 모델에게 보여 주고 0점에서 3점까지 받아, 높은 3개만 남겨요. 회색 글씨는 각 장치를 몇 파트에서 만드는지예요. 실제 서비스에서도 이 네 가지를 이 순서로 많이 붙여요.")

# =====================================================================================================================
# part 2: 거르기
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
o = d.page("filter_code", "2. 거르기", "source를 주면 WHERE를 붙여 그 파일 안에서만 찾아요")
c = Code(96, 210, 1728, VS, title="hybrid.py", fs=30, sid="filter_code")
o.append(c.html())
o.append(c.mark(1, 0, 'source: str = ""', SET))
o.append(c.band(2, 4, 4, SET, 0.3))
o.append(c.tag(2, 4, "꼬리표로 먼저 거르고", SET))
o.append(c.tag(2, 5, "그 안에서 가까운 순서로", SRC))
o.append(c.mark(3, 6, "(source, q, k)", SET))
o.append(why("앱이 손님이 어느 화면에서 물었는지 알면, 다른 문서는 처음부터 볼 필요가 없어요", 4))
d.save("filter_code", o, "4강의 검색 함수에 source 매개변수를 더했어요. 기본값은 빈 글자라서, 아무것도 안 주면 4강과 똑같이 전체에서 찾아요. source를 주면 WHERE source = %s를 붙여요. 3강에서 조각마다 붙인 파일 이름 꼬리표가 여기서 쓰여요. 먼저 그 파일의 조각만 남기고, 남은 조각을 거리 순서로 줄 세워요. 값은 4강처럼 %s 자리에 따로 넘겨요. 질문 글을 SQL에 직접 끼우지 않아요.", part=("p2", "거르기"))

o = d.page("filter_run", "2. 거르기", "알레르기 안내 안에서만 찾으면 맞는 조각이 1등이에요")
t = Term(96, 200, 1728, [("cmd", "uv run src/filter.py")] + out_rows(O("150-01")), fs=34, lh=1.6, title="터미널 · 질문: 케이크 괜찮을까요?", sid="filter_run")
o.append(t.html())
o.append(t.mark(1, 2, "refund.md#3", ERR))
o.append(t.tag(1, 2, "\"케이크\"에 끌렸어요", ERR))
i = t.find("== 알레르기")
o.append(t.mark(2, i, "WHERE source = 'allergy.md'", SET))
o.append(t.rows_band(3, i + 1, i + 3, SRC, 0.2))
o.append(t.mark(3, i + 1, "allergy.md#2", SRC))
o.append(t.tag(3, i + 1, "치즈 케이크에 밀과 달걀", SRC))
d.save("filter_run", o, "손님이 앱의 알레르기 안내 화면에서 케이크 괜찮을까요라고 물었다고 해 봐요. 거르지 않으면 환불과 교환 조각이 1등이에요. 케이크라는 낱말이 들어 있어서 끌려 왔어요. 손님이 궁금한 건 교환이 아니라 케이크에 무엇이 들었는지예요. 알레르기 안내 파일 안에서만 찾으면 치즈 케이크에 밀과 달걀이 들어간다는 조각이 1등이 돼요. 나머지 둘도 알레르기 조각이라 모델이 답할 재료가 늘어요." + RUNE)

o = d.page("filter_when", "2. 거르기", "범위를 확실히 알 때만 걸러요")
o.append(f'<div style="position:absolute;left:96px;top:210px;width:700px;height:620px;box-sizing:border-box;border-radius:28px;background:#FFFFFF;border:2px solid {LINE}"></div>')
o.append(p(f"position:absolute;left:96px;top:210px;width:700px;height:70px;box-sizing:border-box;padding:0 32px;border-bottom:2px solid {LINE};font-size:28px;font-weight:700;line-height:70px;color:{INK}", "알레르기 안내", ' id="screen"'))
for k, nm in enumerate(("allergy.md#1", "allergy.md#2", "allergy.md#3")):
    o.append(p(f"position:absolute;left:136px;top:{310 + k * 96}px;width:620px;font-size:24px;line-height:1.4;color:{SUB};white-space:nowrap;overflow:hidden", e(MAN[nm][:26] + "…")))
o.append(p(f"position:absolute;left:136px;top:700px;width:620px;box-sizing:border-box;padding:16px 24px;border-radius:14px;border:3px solid {Q};font-size:28px;color:{INK}", "케이크 괜찮을까요?", rise(1)))
o.append(arrow(808, 735, 940, 735, SET, 2, 5, 16))
o.append(p(f"position:absolute;left:960px;top:700px;box-sizing:border-box;padding:14px 22px;border-radius:12px;background:{TERM_BG};font-family:{MONO};font-size:26px;color:#F29AC6;white-space:nowrap",
           e('vector_search(conn, q, source="allergy.md")'), rise(2)))
o.append(p(f"position:absolute;left:960px;top:260px;width:864px;font-size:30px;font-weight:700;line-height:1.5;color:{SRC};word-break:keep-all", "앱은 손님이 어느 화면에 있는지 알아요", rise(3)))
o.append(p(f"position:absolute;left:960px;top:330px;width:864px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "그 화면의 파일 이름을 source로 넘기면 손님이 낱말을 덜 정확하게 써도 범위 안에서 찾아요.", rise(3)))
o.append(p(f"position:absolute;left:960px;top:470px;width:864px;font-size:30px;font-weight:700;line-height:1.5;color:{ERR};word-break:keep-all", "모를 때 거르면 답이 든 조각이 빠져요", rise(4)))
o.append(p(f"position:absolute;left:960px;top:540px;width:864px;font-size:28px;line-height:1.5;color:{INK};word-break:keep-all", "같은 화면에서 \"케이크 교환돼요?\"라고 물으면 답은 환불 문서에 있어요.", rise(4)))
d.save("filter_when", o, "거르기는 범위를 확실히 알 때 써요. 그림처럼 손님이 앱의 알레르기 안내 화면에서 질문 칸에 글을 쓰면, 앱은 화면 이름으로 source를 정해 넘길 수 있어요. 손님이 메뉴 이름을 정확히 안 써도 범위 안에서 찾으니 덜 헤매요. 반대로 같은 화면에서 케이크 교환을 물으면 답은 환불 문서에 있어요. 알레르기 안내로 걸러 버리면 그 조각은 아예 후보에 못 들어와요. 그래서 거르기는 화면이 질문 범위를 확실히 정해 줄 때만 써요. 화면 모양은 흐름을 보여 주려고 그린 그림이에요.")

# =====================================================================================================================
# part 3: 글자로 찾기
# =====================================================================================================================
SQL1 = "CREATE EXTENSION IF NOT EXISTS pg_trgm;\nSELECT source, no, round(word_similarity('스콘', content)::numeric, 2) AS score\nFROM chunks ORDER BY score DESC LIMIT 3;"
o = d.page("trgm_scone", "3. 글자로 찾기", "word_similarity()는 '스콘'이 든 조각에만 0.67을 줘요")
c = Code(96, 196, 1728, SQL1, title="psql", lang="txt", fs=24, sid="trgm_scone")
o.append(c.html())
o.append(c.mark(1, 0, "pg_trgm", SET))
o.append(c.tag(1, 0, "PostgreSQL에 들어 있는 확장", SET))
o.append(c.mark(2, 1, "word_similarity('스콘', content)", SC))
t = Term(96, 196 + c.h + 28, 1728, [("cmd", "docker exec -it vdb psql -U postgres")] + out_rows(O("150-02")), fs=24, title="터미널", sid="trgm_scone")
o.append(t.html())
r = t.find("allergy.md |  2")
o.append(t.mark(3, r, "0.67", SC))
o.append(t.tag(3, r, "\"치즈 케이크와 스콘에는…\"", SRC))
o.append(t.rows_band(4, r + 1, r + 2, GRAY, 0.25))
o.append(t.tag(4, r + 2, "스콘이 없으면 0", GRAY))
d.save("trgm_scone", o, "PostgreSQL에는 pg_trgm이라는 확장이 들어 있어요. CREATE EXTENSION으로 한 번 켜면 word_similarity() 함수를 쓸 수 있어요. 이 함수는 첫 글자가 둘째 글자 안 어딘가에 얼마나 비슷하게 들어 있는지를 0에서 1 사이로 알려 줘요. 스콘이 든 알레르기 둘째 조각만 0.67이고, 나머지는 0이에요. 뜻은 전혀 보지 않고 글자만 봐요. 이미 확장을 켠 데이터베이스에서는 NOTICE로 시작하는 줄이 하나 더 나와요. 켜져 있어서 건너뛰었다는 안내라 그대로 두면 돼요." + RUNE, part=("p3", "글자로 찾기"))

o = d.page("trgm_show", "3. 글자로 찾기", "pg_trgm은 낱말을 글자 세 개씩 묶어 비교해요")
sh = O("150-05").split("\n")[:4]
t = Term(96, 200, 1000, [("cmd", "SELECT show_trgm('스콘');")] + out_rows("\n".join(sh)), fs=36, lh=1.6, title="psql", sid="trgm_show")
o.append(t.html())
o.append(t.mark(1, 3, "0xd906aa", SC))
o.append(t.mark(1, 3, "0xebdfe8", SC))
o.append(t.mark(1, 3, "0x06f4a2", SC))
for k, tri in enumerate(("␣␣스", "␣스콘", "스콘␣")):
    o.append(chip(1180, 206 + k * 130, tri, SC, rise(2) + DELAY(k * 120), fs=50))
o.append(tag(1430, 360, "앞에 빈칸 둘, 뒤에 빈칸 하나를 붙여 세 글자씩", SC, 2, w=394, size=26))
o.append(caption(650, "한글 묶음은 숫자로 찍혀요. 세 묶음이 조각 쪽 묶음과 많이 겹칠수록 점수가 높아요.", 3))
o.append(caption(730, "그래서 \"스콘\"처럼 글자가 똑같은 낱말에는 강하고, 말을 바꿔 쓰면 겹칠 묶음이 없어요.", 4, color=SUB, size=30))
d.save("trgm_show", o, "pg_trgm의 trgm은 trigram, 글자 세 개 묶음이라는 뜻이에요. show_trgm()으로 스콘을 어떻게 묶는지 봤어요. 낱말 앞에 빈칸 두 개, 뒤에 빈칸 하나를 붙인 뒤 세 글자씩 잘라요. 그래서 오른쪽처럼 세 묶음이 생겨요. 영어 묶음은 글자 그대로 보이는데, 한글 묶음은 이렇게 숫자로 바꿔 찍혀요. 세 숫자와 오른쪽 세 묶음의 짝은 화면에서 알 수 없어서 따로 잇지 않았어요. 조각도 같은 방법으로 묶고, 겹치는 묶음이 많을수록 점수가 높아요." + RUNE)

o = d.page("trgm_last", "3. 글자로 찾기", "'라스트 오더'는 매뉴얼의 '마지막 주문'과 글자가 안 겹쳐요")
sl = O("150-05").split("\n")[5:]
SQL2 = "SELECT source, no, round(word_similarity('라스트 오더', content)::numeric, 2) AS score\nFROM chunks ORDER BY score DESC LIMIT 3;"
t = Term(96, 200, 1728, [("cmd", l) for l in SQL2.split("\n")] + out_rows("\n".join(sl)), fs=29, title="psql", sid="trgm_last")
o.append(t.html())
for k in range(3):
    o.append(t.mark(1, t.find("0.14", k), "0.14", SC))
o.append(t.tag(1, t.find("0.14", 0), "기준 0.3보다 낮아서 모두 탈락", SC))
o.append(doc_card(96, 200 + t.h + 40, 1728, "정답 조각 · hours.md#2", MAN["hours.md#2"], SRC, rise(2), word="마지막 주문", order=2))
o.append(caption(200 + t.h + 40 + 160, "뜻으로 찾기는 이 질문의 1등으로 hours.md#2를 가져왔어요(4파트). 두 방법이 서로 못 찾는 걸 찾아요.", 3))
d.save("trgm_last", o, "이번엔 라스트 오더로 글자 점수를 매겼어요. 가장 높은 조각도 0.14예요. 매뉴얼에는 마지막 주문이라고 적혀 있어서, 라스트 오더와 겹치는 글자 묶음이 거의 없어요. 0.14짜리 세 조각도 라스트 오더와는 상관없는 조각이에요. 반대로 4강의 뜻으로 찾기는 라스트 오더와 마지막 주문이 같은 뜻이라는 걸 알아서 hours.md#2를 1등으로 가져와요. 4파트의 비교 표에서 이 결과를 다시 봐요." + RUNE)

KS = '''def keyword_search(conn, question: str, k: int = 5) -> list[tuple]:
    sql = """SELECT id, source, no, content FROM chunks
             WHERE word_similarity(%s, content) > 0.3
             ORDER BY word_similarity(%s, content) DESC LIMIT %s"""
    return conn.execute(sql, (question, question, k)).fetchall()'''
o = d.page("keyword_code", "3. 글자로 찾기", "keyword_search()는 0.3보다 높은 조각만 가져와요")
c = Code(96, 210, 1728, KS, title="hybrid.py", fs=30, lh=2.2, sid="keyword_code")
o.append(c.html())
o.append(c.mark(1, 2, "> 0.3", SET))
o.append(c.tag(1, 2, "이보다 낮으면 버려요", SET))
o.append(c.mark(2, 3, "DESC", SC))
o.append(c.tag(2, 3, "점수가 큰 순서", SC))
o.append(c.mark(3, 4, "(question, question, k)", SET))
o.append(c.tag(3, 4, "%s가 세 개라 질문을 두 번 넘겨요", SET))
o.append(caption(210 + c.h + 56, "돌려주는 모양은 vector_search()와 같은 (id, source, no, content)예요. 그래야 다음 파트에서 둘을 섞어요.", 4))
d.save("keyword_code", o, "글자로 찾기를 함수로 만들었어요. WHERE에서 점수가 0.3보다 높은 조각만 남기고, 점수가 큰 순서로 k개를 가져와요. 0.3은 이 매뉴얼로 몇 번 돌려 보고 정한 값이에요. 라스트 오더처럼 0.14밖에 안 되는 조각은 여기서 버려져서 결과가 비어요. %s 자리가 질문, 질문, k로 세 개라서 질문을 두 번 넘겨요. 돌려주는 줄 모양을 vector_search()와 똑같이 맞춘 게 중요해요. 다음 파트의 rrf()가 두 결과를 같은 방법으로 읽어요.")

# =====================================================================================================================
# part 4: 섞기
# =====================================================================================================================
o = d.page("compare", "4. 섞기", "두 검색의 1등이 다르면 섞은 결과는 어느 쪽일까요")
t = Term(96, 200, 1728, [("cmd", "uv run src/compare.py")] + out_rows(O("150-03")), fs=30, lh=1.75, title="터미널", sid="compare")
o.append(t.html())
for nm in ("스콘", "2만 원", "테라스"):
    i = t.find(nm + " |")
    o.append(t.mark(1, i, t.rows[i][1].split(" | ")[3].split(",")[0], A))
o.append(t.tag(1, t.find("테라스 |"), "글자로 1등이 올라왔어요", A))
i = t.find("라스트 오더 |")
o.append(t.mark(2, i, "(없음)", SC))
o.append(t.tag(2, i, "뜻으로 1등이 남았어요", SRC))
i = t.find("영수증 없어도")
o.append(t.mark(3, i, "refund.md#2", A, nth=1))
i = t.find("10분 |")
o.append(t.box(4, i, "groups.md#1", ERR, nth=1, pad=3, width=3))
o.append(t.tag(4, i, "맞는 건 refund.md#1", ERR))
o.append(caption(200 + t.h + 48, "여섯 중 다섯은 맞는 조각이 1등이에요. 틀린 \"10분\"은 5파트에서 바로잡아요.", 5))
d.save("compare", o, "여섯 질문을 두 방법으로 찾고 섞은 결과예요. 스콘, 2만 원, 테라스는 뜻으로 찾은 1등이 틀렸지만 글자로 찾은 1등이 맞았고, 섞은 결과도 맞는 조각이 1등이에요. 라스트 오더는 글자로는 하나도 못 찾았는데, 뜻으로 찾은 1등이 그대로 남았어요. 영수증 없어도 환불은 글자로 찾기가 영수증이 든 와이파이 조각을 가져왔지만, 섞으면 뜻으로 찾은 환불 조각이 1등이에요. 10분은 섞은 결과의 1등이 단체 주문 조각이라 틀렸어요. 다음 장들에서 섞는 방법과 10분이 왜 틀렸는지 봐요." + RUNE, part=("p4", "섞기"))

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
o = d.page("rrf_code", "4. 섞기", "RRF는 순위마다 1 / (60 + 순위)를 더해요")
c = Code(96, 196, 1728, RRF, title="hybrid.py", fs=28, lh=1.8, sid="rrf_code")
o.append(c.html())
o.append(c.lsp(1, 0, 1))
o.append(c.tag(1, 0, "결과 리스트를 몇 개든 받아요", SET))
o.append(c.lsp(2, 4, 1))
o.append(c.tag(2, 4, "1등부터 번호를 매겨요", SC))
o.append(c.lsp(3, 6, 1))
o.append(c.lsp(4, 8, 1))
o.append(c.tag(4, 8, "점수가 큰 순서로", SC))
o.append(lspot_off(5))
o.append(why("거리와 글자 점수는 단위가 달라서, 순위만 남겨 같은 저울에 올려요", 5))
d.save("rrf_code", o, "RRF는 Reciprocal Rank Fusion, 순위의 역수를 더해 섞는다는 뜻이에요. 별표 붙은 매개변수는 검색 결과 리스트를 몇 개든 받아요. 각 리스트에서 enumerate에 start=1을 줘서 1등부터 번호를 매겨요. 셋째 줄 스포트라이트가 계산이에요. 60 더하기 순위로 1을 나눈 값을 그 조각의 점수에 더해요. 두 리스트 모두에 나온 조각은 두 번 더해져서 위로 올라가요. 마지막에 점수가 큰 순서로 줄 세워 돌려줘요. 60은 RRF를 처음 낸 논문에서 쓴 값이고, 앞 순위와 뒤 순위의 차이를 부드럽게 해요.")

o = d.page("rrf_calc", "4. 섞기", "'10분'은 0.0005 차이로 단체 주문 조각이 이겼어요")
r6 = O("150-06").split("\n")
t = Term(96, 196, 1728, out_rows("\n".join(r6)), fs=30, title="출력 · 질문: 10분", sid="rrf_calc")
o.append(t.html())
o.append(t.mark(1, 0, "groups.md#1", SRC))
o.append(t.mark(1, 0, "refund.md#1", SRC))
o.append(t.mark(1, 1, "refund.md#1", SC))
o.append(t.mark(1, 1, "groups.md#1", SC))
by = 196 + t.h + 50
for k, (nm, frm, val, col) in enumerate((("groups.md#1", "1/(60+1) + 1/(60+2)", r6[2].split()[1], ERR), ("refund.md#1", "1/(60+4) + 1/(60+1)", r6[3].split()[1], A))):
    y = by + k * 100
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:300px;font-family:{MONO};font-size:34px;font-weight:700;color:{col};white-space:nowrap", e(nm), rise(2 + k)))
    o.append(p(f"position:absolute;left:420px;top:{y}px;font-family:{MONO};font-size:34px;color:{INK};white-space:nowrap", e(f"= {frm} = {val}"), rise(2 + k)))
o.append(tag(1130, by + 23, "뜻으로 1등, 글자로 2등", SRC, 2))
o.append(tag(1130, by + 123, "뜻으로 4등, 글자로 1등", SC, 3))
o.append(caption(by + 220, "두 검색이 반대로 1등을 줬어요. 이럴 땐 순위만 보는 RRF가 어느 쪽이 맞는지 알 수 없어요.", 4))
d.save("rrf_calc", o, "10분 질문의 두 순위와 RRF 점수를 찍어 봤어요. 뜻으로 찾기는 10잔 이상 단체 주문 조각을 1등, 10분 안에 다시 만들어 준다는 환불 조각을 4등으로 줬어요. 글자로 찾기는 반대로 환불 조각이 1등, 단체 주문 조각이 2등이에요. 단체 주문은 61분의 1 더하기 62분의 1로 0.03252, 환불은 64분의 1 더하기 61분의 1로 0.03202예요. 0.0005 차이로 단체 주문이 이겼어요. 두 검색이 서로 다른 조각을 1등으로 주면 순위만으로는 판단이 어려워요. 이때 조각 내용을 직접 읽어 보는 리랭크가 필요해요." + RUNE)

o = d.page("units", "4. 섞기", "거리와 글자 점수는 방향도 크기도 달라 그냥 못 더해요")
r7 = O("150-07").split("\n")
t = Term(96, 196, 1728, out_rows("\n".join(r7)), fs=30, title="출력 · 질문: 10분", sid="units")
o.append(t.html())
by = 196 + t.h + 60
for k, ln in enumerate(r7):
    nm = ln.split()[0]
    dist, sim = float(ln.split()[2]), float(ln.split()[5])
    y = by + k * 200
    o.append(p(f"position:absolute;left:96px;top:{y}px;font-family:{MONO};font-size:30px;font-weight:700;color:{SRC};white-space:nowrap", e(nm)))
    o.append(bar(520, y + 60, dist * 600, 40, SRC, 1, label_="거리 (작을수록 가까움)", value=f"{dist:.3f}", fs=26))
    o.append(bar(520, y + 116, sim * 600, 40, SC, 2, label_="글자 점수 (클수록 비슷함)", value=f"{sim:.2f}", fs=26))
o.append(tag(1300, by + 80, "거리는 groups가 가까운데", SRC, 1))
o.append(tag(1300, by + 336, "글자 점수는 refund가 두 배", SC, 2))
d.save("units", o, "두 조각의 거리와 글자 점수를 같이 찍었어요. 거리는 작을수록 가깝고, 글자 점수는 클수록 비슷해요. 방향이 반대예요. 크기도 달라요. 거리는 이 매뉴얼에서 대개 0.5에서 0.8 사이를 오가고, 글자 점수는 0부터 1까지 넓게 퍼져요. 두 값을 그대로 더하면 글자 점수 쪽이 결과를 거의 다 정해 버려요. 그래서 RRF는 값을 버리고 순위만 남겨요. 1등은 1등, 2등은 2등으로 같은 저울에 올려요." + RUNE)

# =====================================================================================================================
# part 5: 다시 고르기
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
o = d.page("rerank_code", "5. 다시 고르기", "후보마다 모델에게 0~3점을 받아 다시 줄 세워요")
c = Code(96, 196, 1728, RR, title="hybrid.py (질문과 자료 칸은 줄였어요)", fs=22, lh=1.42, sid="rerank_code")
o.append(c.html())
o.append(c.mark(1, 1, "Literal[0, 1, 2, 3]", SC))
o.append(c.tag(1, 1, "이 네 값 말고는 못 와요", SC))
ic = c.find("ollama.chat(")
o.append(c.band(2, ic, ic + 5, A, 0.22))
o.append(c.tag(2, c.find("for row in rows:"), "후보 하나에 모델 한 번", A))
isrt = c.find("scored.sort(")
o.append(c.band(3, isrt, isrt + 1, SC, 0.25))
o.append(c.tag(3, isrt + 1, "점수 높은 keep개만", SC))
d.save("rerank_code", o, "리랭크는 후보를 질문과 하나씩 짝지어 모델에게 다시 점수를 받는 거예요. 점수는 LLM API와 프롬프팅 5강의 Literal로 0, 1, 2, 3 네 값만 오게 막았어요. 지시에 점수마다 뜻을 적어 줘서 모델이 기준을 알고 매겨요. for 문이 후보마다 모델을 한 번씩 불러요. 후보가 5개면 5번이에요. 마지막에 점수가 높은 순서로 줄 세워 keep개, 기본 3개만 남겨요. 질문과 자료를 넣는 칸은 화면에서 줄였어요. 파일에는 질문 칸과 doc 칸이 있어요.", part=("p5", "다시 고르기"))

o = d.page("rerank_run", "5. 다시 고르기", "모델이 매긴 점수로 세 질문 중 둘의 1등이 바뀌었어요")
t = Term(96, 196, 1728, [("cmd", "uv run src/rerank_demo.py")] + out_rows(O("150-04")), fs=24, title="터미널", sid="rerank_run")
o.append(t.html())
i = t.find("2점  refund.md#1")
o.append(t.rows_band(1, i, i, A, 0.25))
o.append(t.tag(1, i, "섞기에선 2등이었어요", A))
i = t.find("2점  allergy.md#2")
o.append(t.rows_band(2, i, i, A, 0.25))
o.append(t.tag(2, i, "견과류가 든 조각", A))
i = t.find("1점  seats.md#3")
o.append(t.rows_band(3, i, i, ERR, 0.2))
o.append(t.tag(3, i, "겨우 1점", ERR))
d.save("rerank_run", o, "섞어 찾은 후보 5개를 모델에게 다시 매기게 했어요. 10분 질문은 섞기에서 2등이던 환불 조각이 2점을 받아 1등이 됐어요. 단체 주문 조각은 0점이에요. 견과류 알레르기 질문은 알레르기라는 낱말에 끌려 1등이던 조각 대신, 아몬드 쿠키에 견과류가 든다는 조각이 2점으로 올라왔어요. 애기 질문은 유모차 문장이 든 조각이 1점으로 겨우 남았어요. 점수는 컴퓨터에 따라 달라서, 클라우드 컴퓨터에서 돌렸을 때는 이 조각도 0점이었어요. 0점이 되면 어떻게 되는지는 6파트에서 봐요. 화면에는 남긴 3개만 찍었어요." + RUNN)

o = d.page("rerank_10", "5. 다시 고르기", "'10분'의 1등이 환불 조각으로 바뀌었어요")
cand = O("150-04").split("\n")[1].split(": ")[1].split(", ")
sc = {l.split()[1]: l.split()[0] for l in O("150-04").split("\n")[2:5]}
o.append(p(f"position:absolute;left:96px;top:200px;font-size:28px;font-weight:700;color:{SUB}", "섞은 후보 (RRF 순서)"))
o.append(p(f"position:absolute;left:1124px;top:200px;font-size:28px;font-weight:700;color:{SUB}", "리랭크 뒤 (남긴 3개)", fade(1)))
for k, nm in enumerate(cand):
    o.append(chip(96, 260 + k * 104, f"{k + 1}  {nm}", SRC if nm == "refund.md#1" else GRAY, "", fs=32, tid=f"c{k}"))
after = [nm for nm in ("refund.md#1", "groups.md#1", "hours.md#2")]
for k, nm in enumerate(after):
    col = A if nm == "refund.md#1" else GRAY
    src_id = f"c{cand.index(nm)}"
    o.append(chip(1124, 260 + k * 104, f"{sc[nm]}  {nm}", col, f' data-build-in="fly order {1 + k}" data-from="{src_id}"', fs=32))
o.append(doc_card(96, 820, 1728, "refund.md#1", MAN["refund.md#1"], A, rise(4), fs=28, word="10분 안에", order=4))
d.save("rerank_10", o, "10분 질문의 후보가 리랭크로 어떻게 움직였는지 그렸어요. 왼쪽은 RRF가 섞은 5개, 오른쪽은 모델이 매긴 점수로 다시 줄 세운 3개예요. 한 번 누를 때마다 후보가 하나씩 오른쪽 자리로 날아가요. 2등이던 환불 조각이 2점으로 1등이 되고, 단체 주문과 마지막 주문 조각은 0점이에요. 아래 문단을 보면 10분 안에라는 말이 그대로 있어요. 모델은 조각을 질문과 나란히 읽어서, 10잔과 10분의 차이를 알아봐요." + RUNN)

o = d.page("rerank_cost", "5. 다시 고르기", "리랭크는 질문 하나에 모델을 다섯 번 더 불러요")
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
o.append(caption(700, "모델 한 번이 임베딩이나 SQL보다 훨씬 오래 걸려요. 그래서 후보를 5개 안으로 줄이고, 리랭크는 그 몇 개에만 써요.", 3))
d.save("rerank_cost", o, "10분 질문 하나를 처리할 때 부르는 것을 세어 봤어요. 찾고 섞는 데는 질문 임베딩 한 번과 SQL 두 번이면 돼요. 리랭크는 섞은 후보 5개마다 4B 모델을 한 번씩, 모두 다섯 번 불러요. 모델은 답을 글자로 써야 해서 한 번 부를 때마다 임베딩이나 SQL보다 훨씬 오래 걸려요. 후보 수만큼 느려지니 후보를 늘리지 말고, 리랭크는 꼭 필요할 때만 써요.")

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("all_zero", "6. 비교와 오류", "후보가 모두 0점이면 모델에게 묻지 않고 '없음'으로 답해요")
r12 = O("150-12")
t = Term(96, 196, 1728, out_rows(r12[r12.index("질문: 애기"):].strip("\n")), fs=25, lh=1.6, title="uv run src/hybrid_rag.py (뒤의 두 질문)", sid="all_zero")
o.append(t.html())
o.append(t.mark(1, 2, "seats.md#3", A))
o.append(t.mark(2, 8, "(없음)", ERR))
o.append(t.mark(3, 9, "매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요.", ERR))
ZERO = "return [(row[1], row[2], row[3], None) for score, row in ranked if score > 0]   # find()\n\nif not rows:                                            # answer()\n    return Answer(answer=NOT_FOUND, sources=[]), []     # 5강의 없음 문장"
c = Code(96, 196 + t.h + 36, 1728, ZERO, title="hybrid_rag.py", fs=26, sid="all_zero")
o.append(f'<div{rise(4)}>' + c.html() + '</div>')
d.save("all_zero", o, "찾기를 이어 붙인 hybrid_rag.py의 출력에서 뒤의 두 질문이에요. 애기 질문은 유모차 문장이 든 조각만 1점을 받아 넘어갔고, 답도 맞게 왔어요. 아이스크림은 매뉴얼에 없는 메뉴예요. 후보가 모두 0점이라 넘긴 조각이 없고, 모델에게 답을 시키지 않고 없음 문장으로 답해요. 5강에서는 상관없는 조각 셋이 그대로 넘어갔어요. 아래 코드는 hybrid_rag.py의 두 곳이에요. find()가 0점인 조각을 빼고, answer()는 남은 조각이 없으면 5강의 NOT_FOUND 문장으로 답해요. 애기 질문도 1점이 0점으로 바뀌면 없음이 돼요. 이렇게 아슬아슬한 질문은 7강의 평가셋에 넣어 두고 지켜봐요." + RUNN, part=("p6", "비교와 오류"))

o = d.page("e_narrow", "6. 비교와 오류", "source 이름이 틀리면 오류 없이 빈 결과가 와요")
c = Code(96, 196, 1728, 'vector_search(conn, "케이크 괜찮을까요?", k=3, source="allergy")', title="파이썬", fs=28, sid="e_narrow")
o.append(c.html())
o.append(c.box(1, 0, '"allergy"', ERR, pad=1, width=3))
t = Term(96, 196 + c.h + 28, 1728, out_rows(O("150-09")), fs=30, title="출력", sid="e_narrow")
o.append(t.html())
o.append(t.mark(1, 0, "0", ERR))
t2 = Term(96, 196 + c.h + 28 + t.h + 40, 1728, [("cmd", "SELECT DISTINCT source FROM chunks ORDER BY source;")] + out_rows(O("150-11")), fs=24, title="psql · 이름 확인", sid="e_narrow")
o.append(f'<div{rise(2)}>' + t2.html() + '</div>')
o.append(t2.mark(3, t2.find("allergy.md"), "allergy.md", SRC))
d.save("e_narrow", o, "source에 allergy.md 대신 allergy만 넣었어요. 오류 메시지는 없고, 찾은 조각 수만 0이에요. WHERE에 맞는 줄이 하나도 없으니 SQL로서는 정상이에요. 오류가 안 나서 더 늦게 알아채요. 모델은 빈 자료를 받고 없음이라고 답할 테니, 손님은 매뉴얼에 있는 내용도 없다고 듣게 돼요. 이름이 헷갈리면 SELECT DISTINCT source로 저장된 이름을 그대로 확인해요." + RUNE)

o = d.page("e_trgm", "6. 비교와 오류", "pg_trgm을 안 켠 데이터베이스면 함수가 없다고 해요")
c0 = Code(96, 196, 1728, 'keyword_search(conn, "스콘")', title="파이썬 · pg_trgm을 켜지 않은 데이터베이스", fs=26, sid="e_trgm")
o.append(c0.html())
t = Term(96, 196 + c0.h + 24, 1728, out_rows(O("150-10")), fs=25, title="출력", sid="e_trgm")
o.append(t.html())
o.append(t.box(1, 0, "word_similarity(unknown, text) does not exist", ERR, pad=6))
fx = Code(96, 196 + c0.h + 24 + t.h + 40, 1728, "docker exec -it vdb psql -U postgres\nCREATE EXTENSION IF NOT EXISTS pg_trgm;", title="고치기", lang="sh", fs=28, sid="e_trgm")
o.append(f'<div{rise(2)}>' + fx.html() + '</div>')
o.append(caption(196 + c0.h + 24 + t.h + 40 + fx.h + 36, "확장은 데이터베이스마다 따로 켜요. 컨테이너를 새로 만들었다면 한 번 더 켜요.", 3))
d.save("e_trgm", o, "pg_trgm을 켜지 않은 데이터베이스에서 글자로 찾기를 부르면 word_similarity라는 함수가 없다는 오류가 나요. unknown과 text는 넘긴 두 값의 타입이에요. 확장은 데이터베이스 하나에 한 번 켜면 계속 남지만, 컨테이너를 새로 만들거나 다른 데이터베이스에 붙으면 다시 켜야 해요. psql로 들어가 CREATE EXTENSION을 한 줄 치면 돼요. 이 출력은 확장을 켜지 않은 임시 데이터베이스를 만들어 받았고, Traceback 앞줄은 뺐어요.")

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
o = d.page("x_which", "7. 실제 상황", "질문 모양에 따라 먼저 꺼낼 장치가 달라요")
rows_ = [["상품 코드, 주문 번호, 사람 이름", "글자로 찾기", "뜻이 없는 낱말은 벡터가 약해요"],
         ["\"라스트 오더\"처럼 말을 바꿔 쓴 질문", "뜻으로 찾기", "글자가 안 겹쳐요"],
         ["부서, 제품, 화면을 알고 있음", "WHERE 거르기", "범위가 확실할 때만"],
         ["둘 다 그럴듯한 후보가 섞임", "리랭크", "후보 몇 개에만, 느려요"]]
o.append(table(96, 210, 1728, [("질문 모양", 720), ("먼저 꺼낼 장치", 400), ("까닭", 608)], rows_, fs=28, rowh=110,
               colors={(0, 1): SC, (1, 1): SRC, (2, 1): SET, (3, 1): A}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 110) + 40, "실제 서비스는 리랭크 전용으로 만든 작은 모델(크로스 인코더)을 많이 써요. 이 과목에서는 이름만 알아 둬요.", 2))
d.save("x_which", o, "오늘 붙인 장치를 질문 모양으로 다시 나눴어요. 쇼핑몰의 상품 코드나 사내 문서의 사람 이름처럼 뜻이 없는 낱말은 글자로 찾기가 잘 찾아요. 손님이 매뉴얼과 다른 말로 물으면 뜻으로 찾기가 필요해요. 앱이 부서나 제품 화면을 알면 WHERE로 먼저 걸러요. 후보가 둘 다 그럴듯하면 리랭크로 다시 골라요. 실제 서비스에서는 리랭크에 대화 모델 대신 리랭크 전용으로 만든 작은 모델을 많이 써요. 질문과 문서를 같이 넣어 점수 하나만 내는 모델이라 빨라요. 이 과목에서는 쓰지 않고 이름만 소개해요.", part=("p7", "실제 상황"))

o = d.page("x_dept", "7. 실제 상황", "회사 문서는 부서와 권한으로 먼저 걸러요")
o.append(nbox(96, 330, 400, 160, "인사팀 직원", Q, "\"휴가 며칠 남았어요?\"", order=1, fs=32, mono=False))
o.append(arrow(504, 410, 620, 410, SET, 2, 5, 16))
o.append(p(f"position:absolute;left:640px;top:370px;box-sizing:border-box;padding:16px 24px;border-radius:12px;background:{TERM_BG};font-family:{MONO};font-size:28px;color:#F29AC6;white-space:nowrap",
           e("WHERE dept = '인사' AND level <= 2"), rise(2)))
o.append(arrow(1260, 410, 1376, 410, SRC, 3, 5, 16))
o.append(nbox(1384, 330, 440, 160, "인사 규정 조각", SRC, "볼 수 있는 문서만 후보로", order=3, fs=32, mono=False))
o.append(nbox(1384, 560, 440, 140, "재무 기밀 조각", GRAY, "처음부터 후보에 없음", order=4, fs=30, mono=False))
o.append(caption(780, "프롬프트로 \"이 문서는 말하지 마\"라고 막는 것보다, 처음부터 찾지 않는 게 안전해요.", 4))
d.save("x_dept", o, "회사 안 문서 도우미에서는 거르기를 권한에도 써요. 그림처럼 직원의 부서와 등급을 꼬리표로 붙여 두고, WHERE로 그 직원이 볼 수 있는 조각만 후보에 넣어요. 재무 기밀 문서는 처음부터 검색 결과에 들어오지 않아요. 모델에게 이 문서는 말하지 말라고 지시하는 방법도 있지만, LLM API와 프롬프팅 6강에서 봤듯이 지시는 뚫릴 수 있어요. 데이터베이스에서 걸러 내면 모델이 아예 볼 수 없어요. 그림의 표 이름과 조건은 흐름을 보여 주려고 지은 예시예요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["UndefinedFunction: function word_similarity(unknown, text) does not exist", "pg_trgm 확장을 안 켰어요", "psql에서 CREATE EXTENSION pg_trgm;"],
           ["거른 뒤 조각이 0개예요", "source 이름이 틀렸어요 (allergy, allergy.md)", "SELECT DISTINCT source FROM chunks;"],
           ["글자로 찾기 결과가 늘 비어요", "기준 0.3이 높거나 질문이 길어요", "기준을 낮추거나 낱말만 넘기기"],
           ["두 검색이 1등을 반대로 줘요", "순위만으로는 못 가려요", "리랭크로 후보를 다시 읽기"],
           ["리랭크가 너무 느려요", "후보 수만큼 모델을 불러요", "후보를 5개 안으로, 필요한 질문에만"]],
          "오늘 만난 증상과 오류를 모았어요. 첫 줄은 실제 오류 메시지라 그대로 찾으면 돼요. 둘째 줄은 오류가 안 나서 더 조심해야 해요. 나머지 세 줄은 결과가 이상할 때 어느 장치를 볼지예요.",
          cols=(("메시지·증상", 700), ("원인", 540), ("해결", 488)), fs=25, rowh=116)
d.recap([("범위를 알 때", "WHERE", "vector_search(conn, q, source=\"allergy.md\")", SET),
         ("정확한 낱말로 물을 때", "word_similarity", "keyword_search(conn, q)  # > 0.3", SC),
         ("두 결과를 합칠 때", "rrf()", "rrf(vector_search(…), keyword_search(…))", SET),
         ("후보가 헷갈릴 때", "rerank()", "rerank(question, candidates[:5])", A),
         ("모두 0점일 때", "NOT_FOUND", "5강의 없음 문장, 직원에게", A)],
        "7강에서는 질문 20개로 뜻으로 찾기와 섞어 찾기를 나란히 재고, 숫자 뒤에 숨은 차이를 봐요.",
        "오늘 붙인 장치를 언제 꺼내는지로 모았어요. 범위를 알면 WHERE로 거르고, 정확한 낱말로 물으면 글자로 찾기를 더해요. 두 결과는 rrf()로 순위만 보고 섞어요. 후보가 헷갈리면 리랭크로 모델에게 다시 읽혀요. 리랭크 점수가 모두 0이면 5강의 없음 문장으로 넘겨요. 다음 강의에서는 이 장치들이 정말 나아졌는지 질문 20개로 재요.")
d.cheatsheet("섞어 찾기, 거르기, 다시 고르기 한 장 요약",
             ("코드", SET, [("WHERE source = %s", "꼬리표로 범위 줄이기"), ("CREATE EXTENSION pg_trgm", "글자 비교 확장 켜기"), ("word_similarity(q, c)", "글자가 얼마나 들었나 (0~1)"),
                           ("1 / (60 + 순위)", "RRF 점수, 더해서 섞기"), ("Literal[0, 1, 2, 3]", "리랭크 점수 칸"), ("rerank(q, rows, keep=3)", "후보마다 모델 한 번")]),
             ("언제", A, [("낱말 하나, 코드, 이름", "글자로 찾기"), ("말을 바꿔 물음", "뜻으로 찾기"), ("1등이 서로 다름", "RRF, 그다음 리랭크"),
                         ("화면, 부서를 앎", "WHERE"), ("모두 0점", "없음 문장, 직원에게"), ("느려짐", "후보 수를 줄이기")]),
             "왼쪽은 오늘 쓴 코드, 오른쪽은 어떤 질문에 무엇을 꺼낼지예요. 장치는 많을수록 좋은 게 아니라, 질문에 맞는 것만 켜요.", kw=(360, 300))

PARTS = [("Lightbulb", Q, "들어가기", "scone", "plan"), ("Settings", SET, "거르기", "filter_code", "filter_when"), ("Search", SC, "글자로 찾기", "trgm_scone", "keyword_code"),
         ("Link", SET, "섞기", "compare", "units"), ("Activity", A, "다시 고르기", "rerank_code", "rerank_cost"), ("Warning", ERR, "비교와 오류", "all_zero", "e_trgm"),
         ("Star", SRC, "실제 상황", "x_which", "x_dept")]
WANT = ["cover", "toc", "scone", "plan", "filter_code", "filter_run", "filter_when", "trgm_scone", "trgm_show", "trgm_last", "keyword_code",
        "compare", "rrf_code", "rrf_calc", "units", "rerank_code", "rerank_run", "rerank_10", "rerank_cost", "all_zero", "e_narrow", "e_trgm",
        "x_which", "x_dept", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 스콘을 못 찾는 뜻으로 찾기와 오늘 붙일 장치 네 개예요. 2파트는 WHERE로 거르기, 3파트는 pg_trgm으로 글자로 찾기예요. 4파트는 두 결과를 RRF로 섞고, 5파트는 모델에게 후보를 다시 매기게 해요. 6파트는 모두 0점일 때와 흔한 오류, 7파트는 실제 서비스에서 장치를 고르는 법이에요.")
