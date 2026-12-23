"""Generates every slide of "pgvector에 저장하고 찾기" (RAG 4강) and slides/deck.json.

Story: RAG 2·3강 embedded every sentence again on every run and kept the vectors in a list. Part 1 shows that and the
plan (store once, embed only the question, find with SQL). Part 2 starts the pgvector image and finds that the vector
type does not exist until the extension is on. Part 3 practises with vector(3): toy.sql, <=> and <->, and the
dimension error. Part 4 stores the 18 chunks from Python (psycopg, register_vector, Vector, %s). Part 5 searches with
ORDER BY embedding <=> %s LIMIT 3, reads distance as 1 - similarity (0.510 is 3강's 0.490), and looks at the close
distances of the 애기 question. Part 6 is the HNSW index: Seq Scan on 18 rows, the index used for <=> but not <->.
Part 7 is the list-instead-of-Vector error and what changes when the documents number in the tens of thousands.

Every terminal line is real: tools/gen_responses.py (README outputs, 148-01..09) and tools/gen_slides_extra.py
(148-10..12, read only on the chunks table) ran pgvector 1.0.0 on PostgreSQL 18.7 (pgvector/pgvector:pg18, container
vdb), psycopg 3.3.10, pgvector 0.5.1 and Ollama 0.40.25 with qwen3-embedding:0.6b.

Colors, one a role in all four RAG decks (145~148): the question orange, the manual and a found chunk blue, the model's
answer teal, distance and similarity purple, made-up answers and errors red, token counts slate, vectors magenta,
the database and SQL green.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching):
1. one focal object a slide: the terminal, the code or one diagram; the toy vectors are a satellite beside the output
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (above)
5. a comparison changes one thing: <=> and <-> on the same rows, the same EXPLAIN with and without the index
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "pgvector에 저장하고 찾기", subject="RAG", n=4)
O = lambda k: read_out(HERE, k)  # noqa: E731
Q, DOC, A, DIST, ERR, TOK, VEC, DB = OR, BL, TEAL, PUR, RED, SLATE, MAG, GR
RUNP = " 출력은 pgvector 1.0.0(PostgreSQL 18.7) 컨테이너에서 실제로 받은 결과예요."
RUNN = " 출력은 pgvector 1.0.0(PostgreSQL 18.7)과 Ollama 0.40.25의 qwen3-embedding:0.6b로 실제로 받은 결과예요. 거리의 끝자리는 컴퓨터에 따라 조금 달라요."
SRC = lambda f: open(os.path.join(HERE, "..", "src", f), encoding="utf-8").read().rstrip()  # noqa: E731
RUN_CMD = "docker run -d --name vdb -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 \\\n  -v vdb-data:/var/lib/postgresql pgvector/pgvector:pg18\ndocker exec -it vdb psql -U postgres"


def sql_rows(text, kind="out"):
    return out_rows(text, kind, err_words=("ERROR", "Error", "error"))


# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
cols = [("id", 80), ("source", 200), ("embedding", 300)]
x0, y0 = 1120, 340
xx = x0
for name, w in cols:
    art.append(p(f"position:absolute;left:{xx}px;top:{y0}px;width:{w}px;font-family:{MONO};font-size:24px;font-weight:700;color:#7EE787", e(name), fade(1)))
    xx += w
for k, (src, vec) in enumerate((("allergy.md", "[0.04,-0.09,…]"), ("seats.md", "[0.01,-0.05,…]"), ("points.md", "[-0.02,0.03,…]"))):
    y = y0 + 54 + k * 64
    art.append(f'<div{rise(1)}{DELAY(k * 80)} style="position:absolute;left:{x0}px;top:{y - 8}px;width:580px;height:56px;border-radius:8px;background:#252C3A;border:2px solid {"#8FB3FF" if src == "seats.md" else "#3A4358"}"></div>')
    xx = x0
    for val, (_, w) in zip((str(k + 1), src, vec), cols):
        art.append(p(f"position:absolute;left:{xx + 10}px;top:{y + 5}px;width:{w - 10}px;font-family:{MONO};font-size:22px;color:{'#F29AC6' if val == vec else '#DCE6FF'};white-space:pre", e(val), rise(1) + DELAY(k * 80)))
        xx += w
art.append(p(f"position:absolute;left:{x0}px;top:{y0 + 290}px;width:620px;font-family:{MONO};font-size:26px;font-weight:700;line-height:1.5;color:#7EE787;white-space:pre",
             "ORDER BY embedding <=> 질문\nLIMIT 3", rise(2)))
d.cover(["pgvector에", "저장하고 찾기"], ["조각과 벡터를 PostgreSQL 표에 넣고", "SQL 한 줄로 가까운 조각을 찾아요"], art,
        "RAG 4강이에요. 지금까지는 조각과 벡터를 파이썬 리스트에만 들고 있었어요. 오늘은 PostgreSQL에 pgvector라는 확장을 켜고, 오른쪽처럼 조각마다 꼬리표와 벡터를 한 줄로 저장해요. 그러면 질문이 올 때 SQL 한 줄로 가까운 조각 세 개를 꺼낼 수 있어요. Docker와 데이터베이스 과목에서 쓴 컨테이너와 SQL을 그대로 이어서 써요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("where", "1. 들어가기", "지금은 실행할 때마다 조각을 모두 다시 임베딩해요")
LANES = [("RAG 2·3강", [("실행", GRAY), ("조각 전부 embed()", VEC), ("리스트에서 cosine", DIST), ("끝나면 사라짐", ERR)]),
         ("오늘부터", [("한 번만 저장", DB), ("질문만 embed()", Q), ("SQL로 찾기", DB), ("표에 남아요", A)])]
for r, (lab, steps) in enumerate(LANES):
    y = 280 + r * 300
    o.append(p(f"position:absolute;left:96px;top:{y - 70}px;font-size:30px;font-weight:700;color:{SUB}", e(lab), fade(1 + r)))
    for k, (h, col) in enumerate(steps):
        x = 96 + k * 440
        o.append(nbox(x, y, 380, 130, h, col, None, order=1 + r, fs=32, mono=False, attrs=DELAY(k * 80)))
        if k < 3:
            o.append(arrow(x + 388, y + 65, x + 432, y + 65, col, 1 + r, 4, 14))
o.append(caption(900, "매뉴얼이 수천 조각이면 실행할 때마다 다시 임베딩할 수 없어요. 한 번 만든 벡터는 저장해 둬요.", 3))
d.save("where", o, "2강과 3강의 프로그램은 실행할 때마다 문장이나 조각을 모두 다시 임베딩했어요. 벡터는 파이썬 리스트에만 있어서 프로그램이 끝나면 사라져요. 조각이 18개라 몇 초면 됐지만, 회사 문서 수천 조각을 질문마다 다시 임베딩할 수는 없어요. 그래서 오늘부터는 조각과 벡터를 데이터베이스에 한 번 저장해 둬요. 질문이 오면 질문 하나만 임베딩하고, 가까운 조각은 데이터베이스가 SQL로 찾아 줘요.", part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "chunks 표에 넣어 두고, ORDER BY와 LIMIT으로 가까운 3개를 꺼내요")
o.append(p(f"position:absolute;left:96px;top:215px;font-size:28px;font-weight:700;color:{SUB}", "미리 한 번 (store.py)", fade(1)))
TOPN = [("조각 18개", DOC, "3강 split_paragraphs()"), ("벡터 18개", VEC, "embed()"), ("chunks 표", DB, "INSERT")]
for k, (h, col, s) in enumerate(TOPN):
    x = 96 + k * 600
    o.append(nbox(x, 270, 480, 150, h, col, s, order=1, fs=34, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 488, 345, x + 592, 345, col, 1, 5, 16))
o.append(p(f"position:absolute;left:96px;top:505px;font-size:28px;font-weight:700;color:{SUB}", "질문이 올 때마다 (search.py)", fade(2)))
BOT = [("질문", Q, "애기 데리고…"), ("질문 벡터", VEC, "embed()")]
for k, (h, col, s) in enumerate(BOT):
    x = 96 + k * 600
    o.append(nbox(x, 560, 480, 150, h, col, s, order=2, fs=34, mono=False, attrs=DELAY(k * 90)))
o.append(arrow(584, 635, 688, 635, Q, 2, 5, 16))
o.append(arrow(1184, 635, 1288, 635, VEC, 3, 5, 16))
o.append(arrow(1536, 428, 1536, 552, DB, 3, 5, 16))
o.append(nbox(1296, 560, 480, 150, "ORDER BY … LIMIT 3", DB, "SQL이 가까운 조각을 줄 세워요", order=3, fs=28))
o.append(caption(790, "1강의 RAG 그림에서 벡터 저장소와 찾기 칸을 오늘 만들어요.", 4))
d.save("big", o, "오늘의 큰 그림이에요. 위 줄은 한 번만 해요. 3강의 문단 조각 18개를 임베딩해서 chunks라는 표에 꼬리표와 같이 넣어요. 이 일은 store.py가 해요. 아래 줄은 질문이 올 때마다 해요. 질문 하나만 임베딩하고, 그 벡터를 SQL에 넘겨서 거리가 가까운 순서로 줄을 세운 뒤 세 개만 가져와요. 이 일은 search.py가 해요. ORDER BY와 LIMIT은 SQL 1강에서 쓴 그대로예요.")

# =====================================================================================================================
# part 2: pgvector 켜기
# =====================================================================================================================
o = d.page("run", "2. pgvector 켜기", "pgvector 이미지로 PostgreSQL 컨테이너를 켜요")
c = Code(96, 200, 1728, RUN_CMD, title="터미널에 칠 것", lang="sh", fs=34, sid="run")
o.append(c.html())
i_img = c.find("pgvector/pgvector:pg18")
o.append(c.mark(1, i_img, "pgvector/pgvector:pg18", DB))
o.append(c.tag(1, i_img, "공식 postgres:18 + pgvector 확장", DB))
o.append(c.tag(4, c.find("docker exec"), "처음에는 몇 초 기다렸다가", GRAY))
o.append(c.mark(2, 0, "--name vdb", GRAY))
o.append(c.mark(2, 0, "POSTGRES_PASSWORD=cafe1234", GRAY))
o.append(c.mark(2, 0, "-p 5432:5432", GRAY))
tp = Term(96, 200 + c.h + 36, 1728, [("cmd", "docker ps --filter name=^vdb$ --format \"table {{.Names}}\\t{{.Image}}\\t{{.Ports}}\"")] + out_rows(O("148-13")), fs=28, title="터미널 · 켠 뒤", sid="run")
o.append(f'<div{rise(3)}>' + tp.html() + '</div>')
o.append(tp.mark(3, tp.find("vdb "), "0.0.0.0:5432->5432/tcp", DB))
o.append(caption(tp.top + tp.h + 40, "5432번은 한 컨테이너만 써요. docker ps로 pg나 my-pg가 켜져 있는지 보고, docker stop 이름으로 먼저 꺼요.", 3))
o.append(why("벡터 전용 데이터베이스를 따로 두지 않고, 쓰던 PostgreSQL 표에 꼬리표와 벡터를 같이 둬요", 4))
d.save("run", o, "pgvector는 PostgreSQL에 벡터 칸과 거리 계산을 더하는 확장이에요. pgvector 개발진이 공식 postgres 18 이미지에 이 확장만 넣어 올린 이미지가 pgvector/pgvector:pg18이에요. Docker Hub의 공식 이미지 표시는 없지만, 그 위의 PostgreSQL은 공식 이미지 그대로라서 Docker와 데이터베이스 6강의 -e, -p, -v가 똑같이 통해요. 컨테이너 이름은 vdb, 비밀번호는 cafe1234로 이 과목 끝까지 같이 써요. 그 강의의 pg나 SQL 과목의 my-pg가 5432번 포트를 쓰고 있으면 겹치니까 docker ps로 찾아 먼저 꺼요. 처음 켤 때는 데이터베이스를 준비하느라 몇 초 걸려요. 바로 들어가면 접속이 안 될 수 있으니 조금 기다렸다가 docker exec로 psql에 들어가요.", part=("p2", "pgvector 켜기"))

o = d.page("ext", "2. pgvector 켜기", "확장을 켜기 전에는 vector라는 자료형이 없어요")
Q1 = "SELECT name, default_version, installed_version FROM pg_available_extensions WHERE name = 'vector';"
t1 = Term(96, 200, 1728, [("cmd", Q1)] + sql_rows(O("148-01")), fs=24, title="psql", sid="ext")
t2 = Term(96, 200 + t1.h + 30, 1728, [("cmd", "CREATE TABLE t (v vector(3));")] + sql_rows(O("148-02")), fs=24, title="psql · 켜기 전에 만들면", sid="ext")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, t1.find("vector |"), "1.0.0", DB))
o.append(t1.under(2, t1.find("installed_version"), "installed_version", ERR))
o.append(t1.tag(2, t1.find("vector |"), "비어 있어요", ERR))
o.append(t2.box(3, t2.find("does not exist"), 'type "vector" does not exist', ERR))
fx = Code(96, t2.top + t2.h + 30, 1728, "CREATE EXTENSION IF NOT EXISTS vector;", title="고치기 · 데이터베이스마다 한 번", lang="sql", fs=28, sid="ext")
o.append(f'<div{rise(4)}>' + fx.html() + '</div>')
d.save("ext", o, "psql에서 이 컨테이너에 vector 확장이 있는지 봐요. default_version 1.0.0은 확장이 설치돼 있다는 뜻이고, installed_version이 비어 있는 건 아직 이 데이터베이스에서 켜지 않았다는 뜻이에요. 이 상태에서 vector 칸을 만들면 type vector does not exist가 나와요. CREATE EXTENSION으로 켜면 돼요. 데이터베이스마다 한 번만 하면 되고, IF NOT EXISTS를 붙이면 이미 켜져 있어도 오류가 나지 않아요." + RUNP)

# =====================================================================================================================
# part 3: 3차원으로 연습
# =====================================================================================================================
TOY = SRC("toy.sql")
o = d.page("toy_sql", "3. 3차원으로 연습", "vector(3) 칸에 '[숫자, 숫자, 숫자]'로 넣어요")
c = Code(96, 200, 1728, TOY, title="toy.sql", lang="sql", fs=24, sid="toy_sql")
o.append(c.html())
i_v, i_i, i_sel, i_ord = c.find("vector(3)"), c.find("('라떼'"), c.find("<=>"), c.find("ORDER BY")
o.append(c.mark(1, i_v, "vector(3)", VEC))
o.append(c.tag(1, i_v, "숫자 세 개짜리 벡터 칸", VEC))
o.append(c.mark(2, i_i, "'[0.9, 0.1, 0.0]'", VEC))
o.append(c.tag(2, i_i, "벡터는 대괄호 글자로", VEC))
o.append(c.mark(3, i_sel, "<=>", DIST))
o.append(c.tag(3, i_sel, "코사인 거리", DIST))
o.append(c.lsp(4, i_ord, 2))
o.append(c.tag(4, i_ord, "거리가 작은 줄부터, 두 줄만", DB))
o.append(lspot_off(5))
d.save("toy_sql", o, "숫자 1,024개는 눈으로 볼 수 없으니 숫자 세 개짜리 벡터로 먼저 연습해요. toy 표에 vector(3) 칸을 만들어요. 괄호 안의 3이 숫자 개수예요. 벡터 값은 대괄호 안에 숫자를 쉼표로 적은 글자로 넣어요. 라떼와 카페라떼는 비슷하게, 주차는 전혀 다르게 숫자를 정했어요. SELECT에서 <=>는 두 벡터의 코사인 거리를 재는 연산자예요. ORDER BY distance는 거리가 작은 줄부터 세우고, LIMIT 2는 앞에서 두 줄만 가져와요. 둘 다 SQL 1강에서 썼고, 이번에는 방금 잰 거리로 줄을 세우는 것만 달라요.", part=("p3", "3차원으로 연습"))

T3 = O("148-03")
o = d.page("toy_out", "3. 3차원으로 연습", "질문 벡터와 가까운 라떼, 카페라떼 순으로 나와요")
t = Term(96, 200, 980, [("cmd", "-- toy.sql을 붙여 넣기")] + sql_rows(T3), fs=36, lh=1.6, title="psql", sid="toy_out")
o.append(t.html())
o.append(t.mark(1, t.find("라떼     |"), "0.000562569122901313", DIST))
o.append(t.mark(2, t.find("카페라떼 |"), "0.0013892535523014615", DIST))
TV = [("라떼", [0.9, 0.1, 0.0], DOC), ("카페라떼", [0.85, 0.15, 0.05], DOC), ("주차", [0.0, 0.2, 0.9], GRAY), ("질문", [0.88, 0.12, 0.02], Q)]
for k, (name, v, col) in enumerate(TV):
    y = 230 + k * 170
    o.append(p(f"position:absolute;left:1140px;top:{y + 40}px;width:180px;font-size:30px;font-weight:700;color:{col};white-space:nowrap", e(name), fade(3)))
    for j, x_ in enumerate(v):
        h_ = max(x_ * 120, 4)
        o.append(f'<div{WIPE(3)}{DELAY(k * 80)} style="position:absolute;left:{1340 + j * 70}px;top:{y + 130 - h_:.0f}px;width:50px;height:{h_:.0f}px;border-radius:4px;background:{col}"></div>')
    o.append(p(f"position:absolute;left:1560px;top:{y + 44}px;font-family:{MONO};font-size:24px;color:{SUB};white-space:nowrap", e(str(v)), fade(3)))
o.append(caption(940, "막대 모양이 질문과 닮을수록 거리가 0에 가까워요. 주차는 모양이 달라서 두 줄 안에 못 들어왔어요.", 4))
d.save("toy_out", o, "toy.sql을 psql에 붙여 넣었어요. 확장을 켜고, 표를 만들고, 세 줄을 넣은 뒤 가까운 두 줄을 찍어요. 질문 벡터 0.88, 0.12, 0.02와 거리가 가장 작은 건 라떼, 그다음이 카페라떼예요. 오른쪽 막대는 네 벡터의 숫자 세 개를 그대로 그린 그림이에요. 라떼와 카페라떼는 질문과 막대 모양이 거의 같고, 주차는 세 번째 숫자가 커서 모양이 완전히 달라요. 2강의 코사인 유사도는 클수록 가까웠는데, 거리는 작을수록 가까워요. 거리는 1에서 유사도를 뺀 값이라서 그래요." + RUNP)

o = d.page("l2_cos", "3. 3차원으로 연습", "직선 거리와 코사인 거리는 줄 세운 순서가 같아요")
Q9 = "SELECT name, v <-> '[0.88, 0.12, 0.02]' AS l2, v <=> '[0.88, 0.12, 0.02]' AS cosine FROM toy ORDER BY l2;"
t = Term(96, 200, 1728, [("cmd", Q9)] + sql_rows(O("148-09")), fs=32.4, lh=2.0, title="psql", sid="l2_cos")
o.append(t.html())
o.append(t.mark(1, 0, "<->", DIST))
o.append(t.mark(1, 0, "<=>", DIST))
ih = t.find("l2  ")
for k, nm in enumerate(("라떼 ", "카페라떼", "주차")):
    o.append(t.rows_band(2, t.find(nm), t.find(nm), DIST if k < 2 else GRAY, 0.16 if k < 2 else 0.10))
o.append(t.box(3, t.find("주차"), "1.2470765737258394", ERR))
o.append(t.box(3, t.find("주차"), "0.9487202038182766", ERR))
o.append(caption(200 + t.h + 50, "둘 다 작을수록 가까워요. 숫자 크기는 달라도 순서는 라떼, 카페라떼, 주차로 같아요.", 4))
d.save("l2_cos", o, "pgvector의 거리 연산자는 여러 개예요. <->는 두 점 사이의 직선 거리, <=>는 방향만 비교하는 코사인 거리예요. 같은 세 줄을 두 거리로 나란히 찍었더니 숫자 크기는 다르지만 줄 세운 순서는 라떼, 카페라떼, 주차로 같아요. 주차는 두 거리 모두 크게 떨어져 있어요. 이 과목은 2강부터 코사인으로 비교했으니 <=>를 써요. 어느 연산자를 쓰느냐는 6파트의 인덱스와도 맞춰야 해요." + RUNP)

o = d.page("dim_err", "3. 3차원으로 연습", "vector(3) 칸에 숫자 두 개를 넣으면 거절해요")
t = Term(96, 200, 1728, [("cmd", "INSERT INTO toy (name, v) VALUES ('틀림', '[1, 2]');")] + sql_rows(O("148-04")), fs=46, title="psql", sid="dim_err")
o.append(t.html())
o.append(t.mark(1, 0, "'[1, 2]'", ERR))
o.append(t.box(2, 1, "expected 3 dimensions, not 2", ERR))
by = 200 + t.h + 100
for k, (lab, n, col) in enumerate((("오늘의 chunks 표", "vector(1024)", DB), ("qwen3-embedding:0.6b", "숫자 1,024개", VEC), ("다른 임베딩 모델로 바꾸면", "숫자 개수가 다를 수 있어요", ERR))):
    y = by + k * 140
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:640px;font-size:42px;font-weight:700;color:{INK};white-space:nowrap", e(lab), rise(3)))
    o.append(p(f"position:absolute;left:760px;top:{y}px;font-family:{MONO};font-size:42px;font-weight:700;color:{col};white-space:nowrap", e(n), rise(3)))
d.save("dim_err", o, "칸을 vector(3)으로 만들었으니 숫자 개수가 다르면 넣을 수 없어요. 숫자 두 개를 넣었더니 expected 3 dimensions, not 2로 거절해요. 오늘 만들 chunks 표는 vector(1024)이고, qwen3-embedding이 숫자 1,024개를 만드니까 맞아요. 이 오류는 임베딩 모델을 바꿨을 때 자주 만나요. 모델마다 숫자 개수가 달라서 그래요. 그때는 표를 새 길이로 다시 만들고 모든 조각을 다시 임베딩해요. 2강에서 본 것처럼 다른 모델의 벡터끼리는 비교할 수도 없으니까요. \\q로 psql에서 나와요." + RUNP)

# =====================================================================================================================
# part 4: 파이썬에서 저장
# =====================================================================================================================
o = d.page("pkg", "4. 파이썬에서 저장", "psycopg로 붙고, pgvector 패키지로 벡터를 주고받아요")
c = Code(96, 200, 1728, 'uv add ollama "psycopg[binary]" pgvector', title="터미널에 칠 것", lang="sh", fs=40, sid="pkg")
o.append(c.html())
PK = [("ollama", "질문과 조각을 임베딩해요", VEC), ("psycopg[binary]", "파이썬에서 PostgreSQL에 붙어요. [binary]면 따로 설치할 것 없이", DB), ("pgvector", "파이썬 리스트를 PostgreSQL의 vector로 바꿔 줘요", VEC)]
for k, (nm, txt, col) in enumerate(PK):
    y = 200 + c.h + 80 + k * 130
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:460px;font-family:{MONO};font-size:34px;font-weight:700;color:{col};white-space:nowrap", e(nm), rise(1 + k)))
    o.append(p(f"position:absolute;left:600px;top:{y + 2}px;width:1224px;font-size:32px;line-height:1.4;color:{INK};word-break:keep-all", e(txt), rise(1 + k)))
o.append(why("파이썬 코드 안에서 저장하고 찾아야 질문이 올 때마다 자동으로 돌아가요", 4))
d.save("pkg", o, "이제 파이썬에서 데이터베이스를 써요. 패키지 세 개를 더해요. ollama는 지금까지처럼 임베딩에 써요. psycopg는 파이썬에서 PostgreSQL에 붙는 패키지예요. 대괄호 binary를 붙이면 PostgreSQL 프로그램을 따로 설치하지 않아도 바로 돼요. pgvector 패키지는 파이썬의 숫자 리스트를 PostgreSQL의 vector 값으로 바꿔 주고, 꺼낼 때는 다시 바꿔 줘요. FastAPI 과목처럼 uv add로 프로젝트에 더해요.", part=("p4", "파이썬에서 저장"))

ST = SRC("store.py")
ST = ST[ST.index("with psycopg.connect"):].rstrip()
o = d.page("store_code", "4. 파이썬에서 저장", "표를 만들고, 조각마다 %s 자리로 값을 넣어요")
c = Code(96, 200, 1728, ST, title="store.py", fs=20, sid="store_code")
o.append(c.html())
i_c, i_r, i_e, i_ins, i_val = c.find("psycopg.connect"), c.find("register_vector"), c.find("vector(1024)"), c.find('"INSERT'), c.find("Vector(vectors[i])")
o.append(c.lsp(1, i_c))
o.append(c.tag(1, i_c, "블록이 끝나면 저장하고 닫아요", DB))
o.append(c.lsp(2, i_r))
o.append(c.tag(2, i_r, "Vector를 주고받을 준비", VEC))
o.append(c.lsp(3, i_e))
o.append(c.tag(3, i_e, "꼬리표 칸 넷 + 벡터 칸", DB))
o.append(c.lsp(4, i_ins))
o.append(c.tag(4, i_ins - 1, "INSERT의 %s 자리에 값이 차례로", DB))
o.append(c.lsp(5, i_val))
o.append(c.tag(5, i_val, "리스트를 Vector로 감싸요", VEC))
o.append(lspot_off(6))
d.save("store_code", o, "store.py의 뒷부분이에요. 앞에서 조각 18개를 한 번에 임베딩해 vectors에 담아 뒀어요. with psycopg.connect로 붙으면 블록이 문제없이 끝날 때 저장, 곧 커밋하고 연결을 닫아요. register_vector를 한 번 불러야 Vector 값을 넣고 꺼낼 수 있어요. 표에는 3강의 꼬리표 넷과 content, 그리고 vector(1024) 칸을 만들어요. INSERT의 %s 자리에는 뒤의 튜플 값이 차례로 들어가요. 값을 f-string으로 SQL에 끼우면 손님이 쓴 글자가 SQL 명령으로 읽힐 수 있어서 늘 %s로 넘겨요. 벡터는 Vector로 감싸서 넣어요.")

T10 = O("148-10").split("\n\n")
o = d.page("store_out", "4. 파이썬에서 저장", "조각 18개가 chunks 표의 줄 18개가 됐어요")
t1 = Term(96, 200, 1728, [("cmd", "uv run src/store.py")] + out_rows(O("148-05")), fs=30, title="터미널", sid="store_out")
sel = T10[1]
t2 = Term(96, 200 + t1.h + 30, 1728, [("cmd", "SELECT id, source, no, left(content, 18) AS content, vector_dims(embedding) AS dims FROM chunks ORDER BY id LIMIT 4;")] + sql_rows(sel), fs=24, title="psql로 들여다보기", sid="store_out")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, 2, "18", DB))
o.append(t2.rows_band(2, t2.find("1 | allergy"), t2.find("4 | groups"), DB, 0.14))
o.append(t2.mark(3, t2.find("1 | allergy"), "1024", VEC))
o.append(t2.tag(3, t2.find("1 | allergy"), "줄마다 숫자 1,024개", VEC))
o.append(caption(t2.top + t2.h + 44, "이제 프로그램을 껐다 켜도 벡터가 표에 남아 있어요. 다시 임베딩하지 않아요.", 4))
d.save("store_out", o, "store.py를 돌리면 조각 수 18, 벡터 길이 1024가 찍히고, 표에서 다시 세어 본 줄 수도 18이에요. psql로 들어가서 앞 네 줄을 봤어요. content는 앞 18글자만, embedding은 숫자 1,024개를 다 찍으면 화면을 덮어서 vector_dims로 개수만 찍었어요. 줄마다 꼬리표, 글, 벡터가 같이 들어 있어요. 이제 프로그램을 껐다 켜도 벡터가 표에 남아 있으니 다시 임베딩하지 않아요. store.py는 처음에 표를 지우고 새로 만들어서, 여러 번 돌려도 18줄이에요." + RUNN)

# =====================================================================================================================
# part 5: 파이썬에서 찾기
# =====================================================================================================================
SE = SRC("search.py")
SE = SE[SE.index("def search"):SE.index('if __name__')].rstrip()
o = d.page("search_code", "5. 파이썬에서 찾기", "질문 벡터를 %s로 넘기면 SQL이 거리순으로 세워요")
c = Code(96, 200, 1728, SE, title="search.py", fs=32, sid="search_code")
o.append(c.html())
i_q, i_d, i_o, i_l, i_t = c.find("q = ollama"), c.find("<=> %s"), c.find("ORDER BY"), c.find("LIMIT"), c.find("(Vector(q), k)")
o.append(c.mark(1, i_q, "input=question", Q))
o.append(c.mark(2, i_d, "embedding <=> %s AS distance", DIST))
o.append(c.lsp(3, i_o, 2))
o.append(c.tag(3, i_o, "가까운 줄부터 k개", DB))
o.append(lspot_off(4))
o.append(c.mark(4, i_t, "(Vector(q), k)", VEC))
o.append(c.tag(4, i_t, "첫 %s에 질문 벡터, 둘째 %s에 k", VEC))
d.save("search_code", o, "search 함수는 질문 하나를 받아요. 질문만 임베딩해요. 조각들은 이미 표에 있으니까요. SELECT에서 embedding <=> %s로 표의 벡터와 질문 벡터의 코사인 거리를 재고, distance라는 이름을 붙여요. ORDER BY distance로 거리가 작은 줄부터 세우고 LIMIT으로 k개만 가져와요. %s 두 자리에는 Vector로 감싼 질문 벡터와 k가 차례로 들어가요. 2강에서 파이썬으로 직접 짠 cosine, sorted, [:3]을 SQL 한 문장이 대신해요.", part=("p5", "파이썬에서 찾기"))

o = d.page("search_out", "5. 파이썬에서 찾기", "세 질문 모두 맞는 조각이 1등이에요")
rows = [("cmd", "uv run src/search.py")] + [("you" if l.startswith("질문") else "out", l.rstrip()) for l in O("148-06").split("\n")]
t = Term(96, 200, 1728, rows, fs=27, title="터미널", sid="search_out")
o.append(t.html())
for k, needle in enumerate(("seats.md 1번", "points.md 3번", "0.673")):
    o.append(t.mark(1 + k, t.find(needle), needle if needle != "0.673" else "0.673  seats.md 3번", DOC))
o.append(t.tag(3, t.find("0.673"), "반려동물과 유모차 문단", DOC))
o.append(caption(200 + t.h + 46, "2강에서 문장 단위로는 놓친 애기 질문도, 문단 조각에서는 1등으로 찾았어요.", 4))
d.save("search_out", o, "search.py는 질문 세 개를 찾아서 거리, 꼬리표, 문단의 앞부분을 찍어요. 와이파이 질문은 seats.md 1번, 생일 질문은 points.md 3번이 1등이에요. 1강의 낱말 검색이 아무것도 못 찾은 애기 질문도 seats.md 3번이 1등이에요. 2강에서 문장 하나씩 비교할 때는 도장 문장에 1등을 내줬는데, 3강의 문단 조각에는 반려동물 문장과 유모차 문장이 함께 들어 있어서 결과가 달라졌어요. 거리는 작을수록 가까우니 위에서 아래로 갈수록 숫자가 커져요." + RUNN)

o = d.page("dist_sim", "5. 파이썬에서 찾기", "거리 0.510은 1에서 3강의 유사도 0.490을 뺀 값이에요")
t = Term(96, 200, 1728, [("cmd", "# SELECT … embedding <=> %s AS distance, 1 - (embedding <=> %s) AS similarity")] + [("you" if l.startswith("질문") else "out", l) for l in O("148-11").split("\n")], fs=34, lh=1.75, title="파이썬", sid="dist_sim")
o.append(t.html())
r1 = t.find("seats.md 1번")
o.append(t.mark(1, r1, "0.510", DIST))
o.append(t.mark(2, r1, "0.490", DOC))
o.append(t.tag(2, r1, "3강 문단 조각의 점수와 같아요", DOC))
r3 = t.find("seats.md 3번")
o.append(t.mark(3, r3, "0.202", DOC))
o.append(t.tag(3, r3, "3강의 seats.md 3: 0.202", DOC))
fy = 200 + t.h + 80
o.append(p(f"position:absolute;left:96px;top:{fy}px;font-family:{MONO};font-size:64px;font-weight:700;color:{INK};white-space:nowrap",
           f'<span style="color:{DIST}">거리</span> = 1 - <span style="color:{DOC}">코사인 유사도</span>', rise(4)))
o.append(caption(fy + 130, "유사도는 클수록, 거리는 작을수록 가까워요. 같은 계산을 뒤집어 본 거예요.", 4))
d.save("dist_sim", o, "거리와 유사도가 어떤 관계인지 같은 질문으로 확인했어요. SQL에서 1에서 거리를 뺀 값을 같이 찍었더니 seats.md 1번이 0.490이에요. 3강에서 파이썬 cosine으로 계산한 문단 조각의 점수 0.490과 같아요. 3번 문단의 0.202도 3강과 같아요. 데이터베이스가 2강의 cosine과 같은 계산을 하고, 1에서 뺀 값을 거리로 돌려준 거예요. 그래서 ORDER BY는 작은 순서, 2강의 sorted는 reverse=True로 큰 순서였어요." + RUNN)

ab = [l for l in O("148-06").split("\n\n")[2].split("\n")[1:]]
abv = [(float(l.split()[0]), " ".join(l.split()[1:3])) for l in ab]
o = d.page("baby_close", "5. 파이썬에서 찾기", "애기 질문의 1등, 2등, 3등은 거리 차이가 0.02 안쪽이에요")
L0, L1, AY = 300, 1720, 520
X = lambda v: L0 + (v - 0.30) / (0.75 - 0.30) * (L1 - L0)  # noqa: E731


def ball(x, y, r_, col, attrs):
    """A plain round point (dot() without text draws a flat pill)."""
    return (f'<div{attrs} style="position:absolute;left:{x - r_:.0f}px;top:{y - r_:.0f}px;width:{r_ * 2}px;height:{r_ * 2}px;'
            f'border-radius:50%;background:{col}"></div>')


o.append(f'<div{WIPE(1)} style="position:absolute;left:{L0}px;top:{AY - 2}px;width:{L1 - L0}px;height:4px;background:{INK}"></div>')
for v in (0.3, 0.4, 0.5, 0.6, 0.7):
    o.append(p(f"position:absolute;left:{X(v) - 60:.0f}px;top:{AY + 58}px;width:120px;text-align:center;font-family:{MONO};font-size:30px;color:{SUB}", f"{v:.1f}", fade(1)))
o.append(p(f"position:absolute;left:96px;top:{AY - 25}px;width:160px;font-size:34px;font-weight:700;color:{DIST}", "거리", fade(1)))
o.append(tag(L0, AY + 150, "← 가까워요", DIST, 1, size=32, lead=False))
WD = [(0.510, "와이파이 1등", DOC), (0.366, "생일 1등", DOC)]
for k, (v, lab, col) in enumerate(WD):
    o.append(ball(X(v), AY, 13, col, rise(2)))
    o.append(p(f"position:absolute;left:{X(v) - 170:.0f}px;top:{AY - 110}px;width:340px;text-align:center;font-size:30px;font-weight:700;color:{col};white-space:nowrap", e(f"{lab} {v:.3f}"), fade(2)))
for k, (v, lab) in enumerate(abv):
    o.append(ball(X(v), AY, 6 if k else 13, ERR if k else DOC, rise(3) + DELAY(k * 80)))
lo, hi = abv[0][0], abv[-1][0]
o.append(outline(3, X(lo) - 26, AY - 40, X(hi) - X(lo) + 46, 80, ERR, 3, 14, dash=True))
o.append(p(f"position:absolute;left:{(X(lo) + X(hi)) / 2 - 320:.0f}px;top:{AY - 110}px;width:640px;text-align:center;font-size:30px;font-weight:700;color:{ERR};white-space:nowrap",
           e(f"애기 질문의 1~3등: {lo:.3f}, {abv[1][0]:.3f}, {hi:.3f}"), fade(3)))
o.append(caption(800, "2등과 3등은 환불과 적립 문단이라 상관이 없어요. 질문을 조금만 바꿔도 순서가 뒤집힐 수 있어요.", 4))
d.save("baby_close", o, f"세 질문의 거리를 한 선 위에 놓았어요. 생일 질문의 1등은 0.366, 와이파이는 0.510이에요. 애기 질문은 1등 seats.md 3번이 {lo:.3f}, 2등 환불 문단이 {abv[1][0]:.3f}, 3등 적립 문단이 {hi:.3f}로 거의 붙어 있어요. 1등은 맞았지만 아슬아슬하게 맞은 거예요. 2등과 3등은 애기와 상관없는 문단인데도 세 개 안에 들어왔어요. 이런 조각이 모델에게 같이 넘어가면 답이 흔들릴 수 있어요. 낱말 검색과 섞어 찾기, 다시 순위 매기기는 6강, 이런 질문이 얼마나 되는지 세는 방법은 7강에서 해요." + RUNN)

# =====================================================================================================================
# part 6: 인덱스
# =====================================================================================================================
o = d.page("idx_why", "6. 인덱스", "줄이 많아지면 하나하나 재는 대신 인덱스로 후보만 훑어요")
import random  # noqa: E402
rnd = random.Random(7)
pts = [(rnd.uniform(1060, 1780), rnd.uniform(250, 820)) for _ in range(40)]
for k, (x, y) in enumerate(pts[:18]):
    o.append(ball(130 + (k % 6) * 145, 320 + (k // 6) * 220, 16, DB, rise(1) + DELAY(k * 20)))
o.append(p(f"position:absolute;left:96px;top:200px;font-size:28px;font-weight:700;color:{SUB}", "Seq Scan: 18줄을 하나씩 다 재요", fade(1)))
o.append(p(f"position:absolute;left:1060px;top:200px;font-size:28px;font-weight:700;color:{SUB}", "HNSW: 이웃끼리 이은 길을 따라가요", fade(2)))
lines, link = [], {q_: set() for q_ in pts}
for (x, y) in pts:
    nb = sorted(pts, key=lambda q_: (q_[0] - x) ** 2 + (q_[1] - y) ** 2)[1:3]
    for (x2, y2) in nb:
        lines.append(f'<path d="M{x:.0f},{y:.0f} L{x2:.0f},{y2:.0f}"/>')
        link[(x, y)].add((x2, y2))
        link[(x2, y2)].add((x, y))
o.append(f'<svg{fade(2)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><g stroke="#B4C4B0" stroke-width="3" fill="none">{"".join(lines)}</g></svg>')
for (x, y) in pts:
    o.append(ball(x, y, 11, "#9DBFA6", fade(2)))
gap = lambda q_: (q_[0] - 1500) ** 2 + (q_[1] - 560) ** 2  # noqa: E731
path = [min(pts, key=lambda q_: (q_[0] - 1110) ** 2 + (q_[1] - 302) ** 2)]
seen = {path[0]: None}
for q_ in path:  # breadth first along the drawn links, so the purple route never leaves them
    for n_ in sorted(link[q_]):
        if n_ not in seen:
            seen[n_] = q_
            path.append(n_)
goal = min(seen, key=gap)
path = [goal]
while seen[path[-1]]:
    path.append(seen[path[-1]])
path.reverse()
o.append(f'<svg{WIPE(3)} viewBox="0 0 1920 1080" style="position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none"><path d="M' + " L".join(f"{x:.0f},{y:.0f}" for x, y in path) + f'" stroke="{DIST}" stroke-width="5" fill="none"/></svg>')
o.append(dot(1500, 560, "질문", Q, rise(3), fs=20))
o.append(caption(880, "수만 줄이어도 그중 일부만 재고 끝나요. 대신 아주 가끔 진짜 1등을 놓칠 수 있어요(근사 검색).", 4))
d.save("idx_why", o, "지금은 질문이 오면 데이터베이스가 18줄과의 거리를 하나하나 다 재요. 이걸 Seq Scan, 다 훑기라고 해요. 18줄이면 순식간이지만 문서가 수만 조각이면 질문마다 수만 번을 재야 해요. 인덱스는 책 뒤의 찾아보기 같은 거예요. pgvector의 HNSW 인덱스는 오른쪽처럼 벡터마다 가까운 이웃을 미리 이어 둬요. 질문이 오면 이 길을 따라 점점 가까운 쪽으로 옮겨 가서, 표의 일부만 재고 후보를 찾아요. 대신 길을 따라가다 진짜 1등을 놓치는 일이 아주 가끔 있어서 근사 검색이라고 불러요. 오른쪽 점과 길은 설명하려고 그린 그림이에요.", part=("p6", "인덱스"))

EX = SRC("explain.py")
EX = EX[EX.index("    conn.execute(\n        \"CREATE INDEX"):EX.index("    for op")].rstrip()
EX = "\n".join(l[4:] for l in EX.split("\n"))
o = d.page("idx_code", "6. 인덱스", "vector_cosine_ops는 <=>로 찾을 때 쓰는 인덱스예요".replace("<", "&lt;").replace(">", "&gt;"))
c = Code(96, 200, 1728, EX, title="explain.py", fs=26, sid="idx_code", lh=1.9)
o.append(c.html())
i_h = c.find("USING hnsw")
o.append(c.mark(1, i_h, "USING hnsw", DB))
o.append(c.mark(2, i_h, "vector_cosine_ops", DIST))
o.append(c.box(3, c.find("enable_seqscan"), "SET enable_seqscan = off", ERR))
o.append(c.tag(3, c.find("enable_seqscan"), "연습할 때만", ERR))
D10 = T10[0].split("\n")
di = D10.index("Indexes:")
t = Term(96, 200 + c.h + 40, 1728, [("cmd", "\\d chunks")] + [("dim", "  …")] + out_rows("\n".join(D10[di:])), fs=30, lh=1.7, title="psql · 만든 뒤 표 정보의 Indexes 부분", sid="idx_code")
o.append(f'<div{rise(4)}>' + t.html() + '</div>')
o.append(t.mark(4, t.find("hnsw"), "hnsw (embedding vector_cosine_ops)", DIST))
d.save("idx_code", o, "explain.py에서 인덱스를 만들어요. USING hnsw로 HNSW 인덱스를 고르고, 괄호 안에 어느 칸에 어떤 거리로 만들지 적어요. vector_cosine_ops는 코사인 거리, <=>로 찾을 때 쓰는 인덱스라는 뜻이에요. 직선 거리용은 vector_l2_ops예요. 다음 줄의 SET enable_seqscan = off는 다 훑기를 끄는 설정이에요. 다음 장에서 볼 것처럼 줄이 18개뿐이면 PostgreSQL이 인덱스를 안 쓰고 다 훑어서, 인덱스를 쓰는 모습을 보려고 연습할 때만 꺼요. 실제 서비스에서는 끄지 않아요. 아래는 만든 뒤 \\d chunks로 본 표 정보의 마지막 부분이에요." + RUNP)

o = d.page("idx_seq", "6. 인덱스", "줄이 18개뿐이면 PostgreSQL은 인덱스가 있어도 다 훑어요")
t = Term(96, 200, 1728, [("cmd", "# 다 훑기를 끄지 않고 EXPLAIN SELECT id FROM chunks ORDER BY embedding <=> %s LIMIT 3")] + out_rows(O("148-12")), fs=27, lh=2.0, title="파이썬", sid="idx_seq")
o.append(t.html())
o.append(t.box(1, t.find("Seq Scan"), "Seq Scan on chunks", DB))
o.append(t.mark(2, t.find("Seq Scan"), "cost=0.00..1.22", TOK))
o.append(t.box(3, t.find("Sort  "), "Sort", DB))
ny = 200 + t.h + 80
for k, (h, s_, col) in enumerate((("Seq Scan", "18줄을 다 읽어요", DB), ("Sort", "거리순으로 세워요", DB), ("Limit", "앞에서 3줄", DB))):
    x = 96 + k * 600
    o.append(nbox(x, ny, 480, 150, h, col, s_, order=4, fs=32, attrs=DELAY(k * 120)))
    if k < 2:
        o.append(arrow(x + 488, ny + 75, x + 592, ny + 75, col, 4, 5, 16))
o.append(caption(ny + 200, "PostgreSQL이 비용(cost)을 따져 더 싼 쪽을 골라요. 줄이 많아지면 같은 SQL이 저절로 인덱스를 써요.", 4))
d.save("idx_seq", o, "인덱스를 만든 표에 다 훑기를 끄지 않고 EXPLAIN을 붙였어요. EXPLAIN은 SQL을 실행하지 않고 어떻게 찾을지 계획만 보여 줘요. 아래에서 위로 읽어요. Seq Scan으로 18줄을 다 읽고, Sort로 거리순으로 세우고, Limit으로 세 줄만 가져와요. 인덱스가 있는데도 안 썼어요. 줄이 18개뿐이면 다 읽는 비용이 1.22로 아주 싸서 PostgreSQL이 이쪽을 골라요. 줄이 수천, 수만 개가 되면 같은 SQL에서 저절로 인덱스를 고르니 SQL을 바꿀 필요는 없어요." + RUNN)

E7 = O("148-07").split("\n\n")
o = d.page("idx_ops", "6. 인덱스", "&lt;=&gt;는 인덱스를 쓰고, &lt;-&gt;는 못 써서 다 훑어요")
t1 = Term(96, 200, 1728, out_rows(E7[0]), fs=26, lh=1.6, title="uv run src/explain.py · 앞부분", sid="idx_ops")
t2 = Term(96, 200 + t1.h + 26, 1728, out_rows(E7[1]), fs=26, lh=1.6, title="뒷부분", sid="idx_ops")
o += [t1.html(), t2.html()]
o.append(t1.box(1, t1.find("Index Scan"), "Index Scan using chunks_embedding_idx", DIST))
o.append(t2.box(2, t2.find("Seq Scan"), "Seq Scan on chunks", ERR))
o.append(t2.box(2, t2.find("Disabled"), "Disabled: true", ERR))
o.append(t2.tag(2, t2.find("Disabled"), "꺼 놨는데도 다 훑어요", ERR))
o.append(caption(t2.top + t2.h + 44, "인덱스를 만들 때 고른 거리와 찾을 때 쓰는 연산자를 맞춰요.", 3))
d.save("idx_ops", o, "explain.py를 돌린 결과예요. 다 훑기를 끈 채로 두 연산자의 계획을 봤어요. <=>로 찾을 때는 Index Scan using chunks_embedding_idx, 방금 만든 인덱스를 써요. <->로 찾을 때는 다 훑기를 꺼 놨는데도 Seq Scan이 나오고 Disabled: true가 붙어요. 쓸 수 있는 인덱스가 없어서 꺼 둔 방법이라도 쓸 수밖에 없다는 뜻이에요. 코사인용 인덱스로는 직선 거리 순서를 낼 수 없거든요. 질문 벡터의 숫자 1,024개가 줄에 그대로 찍혀서 explain.py가 100글자에서 잘라 보여 줘요." + RUNN)

# =====================================================================================================================
# part 7: 오류와 실제 상황
# =====================================================================================================================
E8 = O("148-08").strip("`").strip()
o = d.page("e_list", "7. 오류와 실제 상황", "리스트를 그대로 넘기면 숫자 배열로 읽어서 <=>가 없다고 해요".replace("<", "&lt;").replace(">", "&gt;"))
t = Term(96, 200, 1728, [("cmd", "# conn.execute('SELECT id FROM chunks ORDER BY embedding <=> %s LIMIT 1', ([0.1] * 1024,))"), ("err", E8)], fs=30, lh=2.2, title="파이썬 · 마지막 줄", sid="e_list")
o.append(t.html())
o.append(t.mark(1, 0, "[0.1] * 1024", ERR))
o.append(t.box(2, t.find("double precision[]"), "double precision[]", ERR))
fx = Code(96, 200 + t.h + 60, 1728, "register_vector(conn)\nconn.execute(\"… ORDER BY embedding <=> %s LIMIT 1\", (Vector(q),))", title="고치기", lang="py", fs=40, sid="e_list", lh=2.2)
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(fx.mark(3, 1, "Vector(q)", VEC))
o.append(caption(fx.top + fx.h + 60, "벡터는 늘 Vector()로 감싸서 넘기고, 연결마다 register_vector()를 불러요.", 4))
d.save("e_list", o, "파이썬 리스트를 Vector로 감싸지 않고 그대로 넘기면 이 오류가 나요. psycopg는 숫자 리스트를 PostgreSQL의 숫자 배열, double precision 배열로 보내요. vector와 숫자 배열 사이에는 <=> 연산자가 없으니 operator does not exist라고 해요. Vector로 감싸면 pgvector 패키지가 vector 값으로 바꿔서 보내요. register_vector도 연결마다 한 번 불러야 해요. 화면은 Traceback의 마지막 줄만 보여 줬어요." + RUNP, part=("p7", "오류와 실제 상황"))

o = d.page("x_scale", "7. 오류와 실제 상황", "문서가 수만 건이면 인덱스, 다시 넣기, 거르기를 챙겨요")
rows_ = [["줄이 수만 개", "질문마다 다 훑으면 느려요", "HNSW 인덱스, 거리 연산자와 ops 맞추기"],
         ["문서 하나가 바뀜", "옛 조각과 새 조각이 섞여요", "DELETE … WHERE source = 그 파일, 다시 INSERT"],
         ["임베딩 모델 바꿈", "차원이 다르거나 비교가 안 돼요", "표를 새로 만들고 모두 다시 임베딩"],
         ["부서별 문서", "다른 부서 조각이 끼어요", "꼬리표 칸과 WHERE로 먼저 거르기 (6강)"]]
o.append(table(96, 210, 1728, [("상황", 360), ("그냥 두면", 560), ("이렇게", 808)], rows_, fs=30, rowh=135, mono_cols=(), colors={(0, 2): DB, (1, 2): DB, (2, 2): DB, (3, 2): DB}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 135) + 40, "벡터는 PostgreSQL 표의 한 칸이라, 지금까지 배운 SQL로 지우고, 고치고, 거를 수 있어요.", 2))
d.save("x_scale", o, "회사 문서 수만 건을 넣는다면 몇 가지가 더 필요해요. 줄이 많으면 오늘 만든 HNSW 인덱스가 제 몫을 해요. 문서 하나가 바뀌면 그 파일의 옛 조각을 source 꼬리표로 지우고 새 조각을 넣어요. 임베딩 모델을 바꾸면 차원이 달라질 수 있으니 표를 새로 만들고 모두 다시 임베딩해요. 부서별로 볼 수 있는 문서가 다르면 꼬리표 칸을 두고 WHERE로 먼저 걸러요. 이건 6강에서 해요. 벡터 전용 데이터베이스와 달리 쓰던 PostgreSQL이라, 지금까지 배운 SQL을 그대로 써요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([['ERROR:  type "vector" does not exist', "확장을 켜지 않았어요", "CREATE EXTENSION vector;"],
           ["ERROR:  expected 3 dimensions, not 2", "칸의 차원과 숫자 개수가 달라요", "모델의 벡터 길이로 표를 다시 만들기"],
           [e(E8), "리스트를 그대로 넘겼어요", "Vector(리스트), register_vector(conn)"],
           ["Bind for 0.0.0.0:5432 failed: port is already allocated", "다른 컨테이너(pg, my-pg)가 5432번을 써요", "docker ps로 찾아 stop, docker rm vdb 뒤 다시 run"],
           ["psycopg.OperationalError: … Connection refused", "vdb 컨테이너가 꺼져 있어요", "docker start vdb"],
           ["EXPLAIN에 Seq Scan만 나와요", "줄이 적거나 인덱스와 연산자가 달라요", "줄이 적으면 그대로, 연산자와 ops 맞추기"]],
          "오늘 만난 오류와 증상이에요. 위 세 줄은 오늘 실제로 받은 메시지예요. 포트와 연결 오류는 README의 문제 해결 표에서 옮겼어요. 마지막 줄은 오류가 아니라 정상일 수도 있으니 줄 수부터 봐요.", fs=23, rowh=108)
d.recap([("벡터 칸이 필요해요", "CREATE EXTENSION", "CREATE EXTENSION IF NOT EXISTS vector", DB),
         ("조각과 벡터를 저장", "INSERT … %s", "VALUES (%s, %s, %s, %s, %s)", DB),
         ("파이썬 벡터 넘기기", "Vector()", "register_vector(conn); Vector(q)", VEC),
         ("가까운 조각 k개", "ORDER BY <=> LIMIT", "ORDER BY embedding <=> %s LIMIT 3", DIST),
         ("줄이 많아졌어요", "HNSW 인덱스", "USING hnsw (embedding vector_cosine_ops)", DB),
         ("어떻게 찾을지 보기", "EXPLAIN", "EXPLAIN SELECT …", GRAY)],
        "RAG 5강에서는 search()로 찾은 조각 세 개를 프롬프트에 붙여, 출처를 단 답을 받아요.",
        "오늘 한 것을 언제 쓰는지로 정리해요. 데이터베이스마다 확장을 한 번 켜요. 조각과 벡터는 %s 자리로 넣고, 벡터는 Vector로 감싸요. 가까운 조각은 ORDER BY와 LIMIT으로 꺼내요. 줄이 많아지면 HNSW 인덱스를 만들고, EXPLAIN으로 쓰는지 확인해요. 다음 강의에서는 드디어 찾은 조각으로 모델이 답을 써요.")
d.cheatsheet("pgvector에 저장하고 찾기",
             ("SQL과 파이썬", DB, [("vector(1024)", "숫자 1,024개짜리 벡터 칸"), ("a <=> b", "코사인 거리, 작을수록 가까움"), ("a <-> b", "직선 거리"),
                               ("ORDER BY … LIMIT 3", "가까운 줄부터 3개"), ("Vector(q)", "리스트를 vector로"), ("vector_cosine_ops", "<=>용 HNSW 인덱스")]),
             ("낱말", DIST, [("pgvector", "PostgreSQL의 벡터 확장"), ("거리", "1 - 코사인 유사도"), ("%s 자리", "값은 SQL 밖에서 넘겨요"),
                           ("Seq Scan", "모든 줄을 다 훑기"), ("HNSW", "이웃을 이어 둔 인덱스"), ("근사 검색", "빠르지만 가끔 1등을 놓쳐요")]),
             "왼쪽은 오늘 쓴 SQL과 파이썬, 오른쪽은 오늘 배운 낱말이에요. 거리와 유사도의 방향이 반대라는 것만 기억해도 결과를 잘못 읽는 일이 줄어요.", kw=(330, 260))

PARTS = [("Lightbulb", Q, "들어가기", "where", "big"), ("Database", DB, "pgvector 켜기", "run", "ext"), ("Activity", DIST, "3차원으로 연습", "toy_sql", "dim_err"),
         ("Code", DB, "파이썬에서 저장", "pkg", "store_out"), ("Search", DIST, "파이썬에서 찾기", "search_code", "baby_close"), ("Settings", DB, "인덱스", "idx_why", "idx_ops"),
         ("Warning", ERR, "오류와 실제 상황", "e_list", "x_scale")]
WANT = ["cover", "toc", "where", "big", "run", "ext", "toy_sql", "toy_out", "l2_cos", "dim_err", "pkg", "store_code", "store_out",
        "search_code", "search_out", "dist_sim", "baby_close", "idx_why", "idx_code", "idx_seq", "idx_ops", "e_list", "x_scale", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 왜 데이터베이스에 저장하는지와 오늘의 큰 그림이에요. 2파트는 pgvector 컨테이너를 켜고 확장을 켜요. 3파트는 숫자 세 개짜리 벡터로 거리 연산자를 연습해요. 4파트는 파이썬에서 조각 18개를 저장하고, 5파트는 SQL로 찾고 거리를 읽어요. 6파트는 HNSW 인덱스, 7파트는 오류와 문서가 많을 때 챙길 것이에요.")
