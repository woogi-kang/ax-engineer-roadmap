"""Generates every slide of "pgvector에 저장하고 찾기" (RAG 4강) and slides/deck.json.

Story: RAG 2·3강 embedded every sentence again on every run and kept the vectors in a list. Part 1 shows that and the
plan (store once, embed only the question, find with SQL). Part 2 starts the pgvector image and finds that the vector
type does not exist until the extension is on. Part 3 practises with vector(3): toy.sql, <=> and <->, and the
dimension error. Part 4 stores the 18 chunks from Python (psycopg, register_vector, Vector, %s). Part 5 searches with
ORDER BY embedding <=> %s LIMIT 3, reads distance as 1 - similarity (0.669 and 0.331), and shows that one cutoff does not
work: the right chunk is at 0.348, 0.625 and 0.669, a wrong one at 0.574. Part 6 is the HNSW index: Seq Scan on 18 rows,
the index used for <=> but not <->. Part 7 is the list-instead-of-Vector error and what to add in production (index,
sync, model change, backup).

Every terminal line is real: tools/gen_responses.py (README outputs, 148-01..09) and tools/gen_slides_extra.py
(148-10..13, read only on the chunks table) ran pgvector 1.0.0 on PostgreSQL 18.7 (pgvector/pgvector:pg18, container
vdb), psycopg 3, the pgvector package and Ollama 0.40.25 with qwen3-embedding:0.6b.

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
SRC = lambda f: open(os.path.join(HERE, "..", "src", f), encoding="utf-8").read().rstrip()  # noqa: E731
RUN_CMD = "docker run -d --name vdb -e POSTGRES_PASSWORD=shop1234 -p 5432:5432 \\\n  -v vdb-data:/var/lib/postgresql pgvector/pgvector:pg18\ndocker exec -it vdb psql -U postgres"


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
for k, (src, vec) in enumerate((("allergy.md", "[0.04,-0.09,…]"), ("shipping.md", "[0.01,-0.05,…]"), ("points.md", "[-0.02,0.03,…]"))):
    y = y0 + 54 + k * 64
    art.append(f'<div{rise(1)}{DELAY(k * 80)} style="position:absolute;left:{x0}px;top:{y - 8}px;width:580px;height:56px;border-radius:8px;background:#252C3A;border:2px solid {"#8FB3FF" if src == "shipping.md" else "#3A4358"}"></div>')
    xx = x0
    for val, (_, w) in zip((str(k + 1), src, vec), cols):
        art.append(p(f"position:absolute;left:{xx + 10}px;top:{y + 5}px;width:{w - 10}px;font-family:{MONO};font-size:22px;color:{'#F29AC6' if val == vec else '#DCE6FF'};white-space:pre", e(val), rise(1) + DELAY(k * 80)))
        xx += w
art.append(p(f"position:absolute;left:{x0}px;top:{y0 + 290}px;width:620px;font-family:{MONO};font-size:26px;font-weight:700;line-height:1.5;color:#7EE787;white-space:pre",
             "ORDER BY embedding <=> 질문\nLIMIT 3", rise(2)))
d.cover(["pgvector에", "저장하고 찾기"], ["조각과 벡터를 PostgreSQL에 저장하고", "SQL로 가까운 조각 세 개를 찾아요"], art,
        "RAG 4강이에요. 지금까지는 조각과 벡터를 파이썬 리스트에 담아서, 프로그램이 끝나면 모두 사라졌어요. 오늘은 PostgreSQL에 pgvector라는 확장을 더해서 오른쪽처럼 조각 하나를 테이블의 행 하나로 저장해요. 파일 이름과 벡터가 같은 행에 들어가요. 질문이 오면 SQL로 거리가 가까운 조각 세 개를 꺼내요. Docker와 데이터베이스, SQL 과목에서 배운 것을 이어서 써요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("where", "1. 들어가기", "지금은 실행할 때마다 조각을 모두 다시 임베딩해요")
LANES = [("RAG 2·3강", [("실행", GRAY), ("조각 모두 embed()", VEC), ("리스트에서 cosine", DIST), ("끝나면 사라져요", ERR)]),
         ("오늘부터", [("한 번만 저장", DB), ("질문만 embed()", Q), ("SQL로 찾기", DB), ("테이블에 남아요", A)])]
for r, (lab, steps) in enumerate(LANES):
    y = 280 + r * 300
    o.append(p(f"position:absolute;left:96px;top:{y - 70}px;font-size:30px;font-weight:700;color:{SUB}", e(lab), fade(1 + r)))
    for k, (h, col) in enumerate(steps):
        x = 96 + k * 440
        o.append(nbox(x, y, 380, 130, h, col, None, order=1 + r, fs=32, mono=False, attrs=DELAY(k * 80)))
        if k < 3:
            o.append(arrow(x + 388, y + 65, x + 432, y + 65, col, 1 + r, 4, 14))
o.append(caption(900, "조각 23개를 임베딩하는 데 2.70초가 걸렸어요(9강). 같은 속도라면 1만 개에 20분 가까이 걸려요.", 3))
d.save("where", o, "2강과 3강의 프로그램은 실행할 때마다 문장이나 조각을 모두 다시 임베딩했어요. 벡터를 파이썬 리스트에 담아 뒀기 때문에 프로그램이 끝나면 사라져요. 조각이 18개일 때는 몇 초면 끝나지만 문서가 늘면 오래 기다려야 해요. 9강에서 잰 값을 미리 보면, CPU만 있는 컴퓨터에서 조각 23개를 임베딩하는 데 2.70초가 걸렸어요. 같은 속도로 계산하면 1만 개에는 20분 가까이 걸려요. 그래서 오늘은 벡터를 데이터베이스에 한 번 저장해 두고, 질문이 오면 그 질문만 임베딩해서 가까운 조각을 SQL로 찾아요. 오늘 화면의 출력은 pgvector 1.0.0이 든 PostgreSQL 18.7과 Ollama 0.40.25의 qwen3-embedding:0.6b로 실제로 받은 결과예요. 거리의 끝자리는 컴퓨터에 따라 조금 달라요.", part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "한 번 저장해 두고, 질문이 오면 가까운 조각 3개를 꺼내요")
o.append(p(f"position:absolute;left:96px;top:215px;font-size:28px;font-weight:700;color:{SUB}", "미리 한 번 (store.py)", fade(1)))
TOPN = [("조각 18개", DOC, "3강 split_paragraphs()"), ("벡터 18개", VEC, "embed()"), ("chunks 테이블", DB, "INSERT")]
for k, (h, col, s) in enumerate(TOPN):
    x = 96 + k * 600
    o.append(nbox(x, 270, 480, 150, h, col, s, order=1, fs=34, mono=False, attrs=DELAY(k * 90)))
    if k < 2:
        o.append(arrow(x + 488, 345, x + 592, 345, col, 1, 5, 16))
o.append(p(f"position:absolute;left:96px;top:505px;font-size:28px;font-weight:700;color:{SUB}", "질문이 올 때마다 (search.py)", fade(2)))
BOT = [("질문", Q, "울릉도까지 배달되나요?"), ("질문 벡터", VEC, "embed()")]
for k, (h, col, s) in enumerate(BOT):
    x = 96 + k * 600
    o.append(nbox(x, 560, 480, 150, h, col, s, order=2, fs=34, mono=False, attrs=DELAY(k * 90)))
o.append(arrow(584, 635, 688, 635, Q, 2, 5, 16))
o.append(arrow(1184, 635, 1288, 635, VEC, 3, 5, 16))
o.append(arrow(1536, 428, 1536, 552, DB, 3, 5, 16))
o.append(nbox(1296, 560, 480, 150, "ORDER BY … LIMIT 3", DB, "거리가 가까운 순서로 3개", order=3, fs=28))
o.append(caption(790, "1강의 RAG 그림에서 '벡터 저장소'와 '가까운 조각 찾기'를 오늘 만들어요.", 4))
d.save("big", o, "오늘 만들 프로그램 두 개예요. 위쪽의 store.py는 한 번만 실행해요. 3강에서 만든 문단 조각 18개를 임베딩해서, 꼬리표와 함께 chunks라는 테이블에 넣어요. 아래쪽의 search.py는 질문이 올 때마다 실행해요. 질문 하나만 임베딩해서 SQL에 넘기면 거리가 가까운 순서로 조각 세 개가 나와요. ORDER BY와 LIMIT은 SQL 1강에서 배운 것을 그대로 써요.")

# =====================================================================================================================
# part 2: pgvector 켜기
# =====================================================================================================================
o = d.page("run", "2. pgvector 켜기", "pgvector가 들어 있는 이미지로 PostgreSQL을 켜요")
c = Code(96, 200, 1728, RUN_CMD, title="터미널에 입력하기", lang="sh", fs=34, sid="run")
o.append(c.html())
i_img = c.find("pgvector/pgvector:pg18")
o.append(c.mark(1, i_img, "pgvector/pgvector:pg18", DB))
o.append(c.tag(1, i_img, "postgres:18 + pgvector 확장", DB))
o.append(c.tag(4, c.find("docker exec"), "켜고 나서 몇 초 뒤에", GRAY))
o.append(c.mark(2, 0, "--name vdb", GRAY))
o.append(c.mark(2, 0, "POSTGRES_PASSWORD=shop1234", GRAY))
o.append(c.mark(2, 0, "-p 5432:5432", GRAY))
tp = Term(96, 200 + c.h + 36, 1728, [("cmd", "docker ps --filter name=^vdb$ --format \"table {{.Names}}\\t{{.Image}}\\t{{.Ports}}\"")] + out_rows(O("148-13")), fs=28, title="터미널 · 켠 뒤", sid="run")
o.append(f'<div{rise(3)}>' + tp.html() + '</div>')
o.append(tp.mark(3, tp.find("vdb "), "0.0.0.0:5432->5432/tcp", DB))
o.append(caption(tp.top + tp.h + 40, "5432번 포트는 컨테이너 하나만 써요. 다른 PostgreSQL 컨테이너가 켜져 있으면 docker stop으로 먼저 꺼요.", 3))
o.append(why("이미 쓰는 PostgreSQL에 벡터까지 저장하면 새 데이터베이스를 따로 운영하지 않아도 돼요", 4))
d.save("run", o, "pgvector는 PostgreSQL에 벡터 자료형과 거리 계산을 더하는 확장이에요. pgvector를 만든 사람들이 공식 postgres 18 이미지에 이 확장을 넣어서 올린 이미지가 pgvector/pgvector:pg18이에요. Docker Hub의 공식 이미지는 아니에요. 환경 변수와 포트, 볼륨은 Docker와 데이터베이스 6강에서 한 것처럼 정해요. 컨테이너 이름은 vdb, 비밀번호는 shop1234로 정하고 이 과목에서 계속 써요. 전에 만든 pg나 my-pg가 5432번 포트를 쓰고 있을 수 있으니, docker ps로 찾아서 먼저 꺼요. 처음 켤 때는 데이터베이스를 준비하는 데 몇 초 걸려요. 바로 접속하면 오류가 날 수 있으니 조금 기다렸다가 docker exec로 psql에 들어가요.", part=("p2", "pgvector 켜기"))

o = d.page("ext", "2. pgvector 켜기", "확장을 켜기 전에는 vector 자료형을 쓸 수 없어요")
Q1 = "SELECT name, default_version, installed_version FROM pg_available_extensions WHERE name = 'vector';"
t1 = Term(96, 200, 1728, [("cmd", Q1)] + sql_rows(O("148-01")), fs=24, title="psql", sid="ext")
t2 = Term(96, 200 + t1.h + 30, 1728, [("cmd", "CREATE TABLE t (v vector(3));")] + sql_rows(O("148-02")), fs=24, title="psql · 켜기 전에 테이블을 만들면", sid="ext")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, t1.find("vector |"), "1.0.0", DB))
o.append(t1.under(2, t1.find("installed_version"), "installed_version", ERR))
o.append(t1.tag(2, t1.find("vector |"), "비어 있어요", ERR))
o.append(t2.box(3, t2.find("does not exist"), 'type "vector" does not exist', ERR))
fx = Code(96, t2.top + t2.h + 30, 1728, "CREATE EXTENSION IF NOT EXISTS vector;", title="확장 켜기 · 데이터베이스마다 한 번", lang="sql", fs=28, sid="ext")
o.append(f'<div{rise(4)}>' + fx.html() + '</div>')
d.save("ext", o, "psql에서 vector 확장이 있는지 확인해요. default_version에 1.0.0처럼 버전이 나오면 확장이 서버에 설치돼 있다는 뜻이에요. installed_version이 비어 있으면 지금 접속한 데이터베이스에서는 아직 켜지 않은 거예요. 이때 vector 열이 있는 테이블을 만들면 vector라는 자료형이 없다는 오류가 나요. CREATE EXTENSION으로 확장을 켜면 돼요. 데이터베이스마다 한 번씩 켜야 하고, IF NOT EXISTS를 붙이면 이미 켜져 있어도 오류가 나지 않아요.")

# =====================================================================================================================
# part 3: 3차원으로 연습
# =====================================================================================================================
TOY = SRC("toy.sql")
o = d.page("toy_sql", "3. 3차원 벡터로 연습하기", "숫자 세 개짜리 벡터를 저장하고 거리로 정렬해요")
c = Code(96, 200, 1728, TOY, title="toy.sql", lang="sql", fs=24, sid="toy_sql")
o.append(c.html())
i_v, i_i, i_sel, i_ord = c.find("vector(3)"), c.find("('노트'"), c.find("<=>"), c.find("ORDER BY")
o.append(c.mark(1, i_v, "vector(3)", VEC))
o.append(c.tag(1, i_v, "숫자 세 개를 담는 열", VEC))
o.append(c.mark(2, i_i, "'[0.9, 0.1, 0.0]'", VEC))
o.append(c.tag(2, i_i, "벡터는 대괄호로 적은 문자열", VEC))
o.append(c.mark(3, i_sel, "<=>", DIST))
o.append(c.tag(3, i_sel, "코사인 거리", DIST))
o.append(c.lsp(4, i_ord, 2))
o.append(c.tag(4, i_ord, "거리가 작은 순서로 두 행", DB))
o.append(lspot_off(5))
d.save("toy_sql", o, "실제로 쓸 벡터는 숫자가 1,024개라 눈으로 확인하기 어려우니, 숫자 세 개짜리로 먼저 연습해요. toy 테이블에 vector(3) 열을 만들어요. 괄호 안의 3이 숫자 개수이고 차원이라고 해요. 벡터 값은 대괄호 안에 숫자를 쉼표로 나눠 적은 문자열로 넣어요. 노트와 스프링노트에는 비슷한 숫자를, 휴무에는 많이 다른 숫자를 넣었어요. <=>는 두 벡터의 코사인 거리를 계산하는 연산자예요. 이 거리로 정렬하고 LIMIT 2로 앞의 두 행만 가져와요.", part=("p3", "3차원 벡터로 연습하기"))

T3 = O("148-03")
o = d.page("toy_out", "3. 3차원 벡터로 연습하기", "질문 벡터와 가까운 노트, 스프링노트 순서로 나와요")
t = Term(96, 200, 980, [("cmd", "-- toy.sql을 붙여 넣기")] + sql_rows(T3), fs=36, lh=1.6, title="psql", sid="toy_out")
o.append(t.html())
o.append(t.mark(1, t.find("노트       |"), "0.000562569122901313", DIST))
o.append(t.mark(2, t.find("스프링노트 |"), "0.0013892535523014615", DIST))
TV = [("노트", [0.9, 0.1, 0.0], DOC), ("스프링노트", [0.85, 0.15, 0.05], DOC), ("휴무", [0.0, 0.2, 0.9], GRAY), ("질문", [0.88, 0.12, 0.02], Q)]
for k, (name, v, col) in enumerate(TV):
    y = 230 + k * 170
    o.append(p(f"position:absolute;left:1140px;top:{y + 40}px;width:180px;font-size:30px;font-weight:700;color:{col};white-space:nowrap", e(name), fade(3)))
    for j, x_ in enumerate(v):
        h_ = max(x_ * 120, 4)
        o.append(f'<div{WIPE(3)}{DELAY(k * 80)} style="position:absolute;left:{1340 + j * 70}px;top:{y + 130 - h_:.0f}px;width:50px;height:{h_:.0f}px;border-radius:4px;background:{col}"></div>')
    o.append(p(f"position:absolute;left:1560px;top:{y + 44}px;font-family:{MONO};font-size:24px;color:{SUB};white-space:nowrap", e(str(v)), fade(3)))
o.append(caption(940, "세 숫자의 비율이 질문과 비슷할수록 거리가 0에 가까워요. 휴무는 셋째 숫자가 커서 거리가 멀어요.", 4))
d.save("toy_out", o, "toy.sql을 psql에 붙여 넣은 결과예요. 확장을 켜고, 테이블을 만들고, 세 행을 넣은 다음 가까운 두 행을 출력했어요. 질문 벡터와 가장 가까운 것은 노트이고 그다음이 스프링노트예요. 오른쪽에는 네 벡터의 숫자를 막대로 그렸어요. 노트와 스프링노트는 질문처럼 첫째 숫자가 크고, 휴무는 셋째 숫자가 커요. 2강의 코사인 유사도는 클수록 가까웠지만 거리는 작을수록 가까워요. 코사인 거리는 1에서 코사인 유사도를 뺀 값이에요.")

o = d.page("l2_cos", "3. 3차원 벡터로 연습하기", "같은 세 행의 직선 거리와 코사인 거리")
Q9 = "SELECT name, v <-> '[0.88, 0.12, 0.02]' AS l2, v <=> '[0.88, 0.12, 0.02]' AS cosine FROM toy ORDER BY l2;"
q9_from = Q9.index("FROM toy")
t = Term(96, 200, 1728, [("cmd", Q9[:q9_from].rstrip()), ("cmd", Q9[q9_from:])] + sql_rows(O("148-09")), fs=32.4, lh=2.0, title="psql", sid="l2_cos")
o.append(t.html())
o.append(t.mark(1, 0, "<->", DIST))
o.append(t.mark(1, 0, "<=>", DIST))
ih = t.find("l2  ")
for k, nm in enumerate(("노트  ", "스프링노트", "휴무")):
    o.append(t.rows_band(2, t.find(nm), t.find(nm), DIST if k < 2 else GRAY, 0.16 if k < 2 else 0.10))
o.append(t.box(3, t.find("휴무"), "1.2470765737258394", ERR))
o.append(t.box(3, t.find("휴무"), "0.9487202038182766", ERR))
o.append(caption(200 + t.h + 50, "둘 다 작을수록 가까워요. 이 세 행에서는 노트, 스프링노트, 휴무 순서가 같아요.", 4))
d.save("l2_cos", o, "pgvector에는 거리를 계산하는 연산자가 여러 개 있어요. <->는 두 점 사이의 직선 거리이고, <=>는 방향만 비교하는 코사인 거리예요. 같은 세 행을 두 방법으로 계산하니 값은 달라도 순서는 노트, 스프링노트, 휴무로 같아요. 순서가 달라질 때도 있어요. 질문 벡터의 숫자에 모두 10을 곱한 벡터는 방향이 같아서 코사인 거리는 0에 가깝지만, 직선 거리로는 휴무보다도 멀어요. 사이트의 직접 해 보기에서 확인할 수 있어요. 이 과목은 2강부터 코사인으로 비교했으니 <=>를 써요. 6파트에서 만들 인덱스도 이 연산자에 맞춰요.")

o = d.page("dim_err", "3. 3차원 벡터로 연습하기", "열의 차원과 숫자 개수가 다르면 저장되지 않아요")
t = Term(96, 200, 1728, [("cmd", "INSERT INTO toy (name, v) VALUES ('틀림', '[1, 2]');")] + sql_rows(O("148-04")), fs=46, title="psql", sid="dim_err")
o.append(t.html())
o.append(t.mark(1, 0, "'[1, 2]'", ERR))
o.append(t.box(2, 1, "expected 3 dimensions, not 2", ERR))
by = 200 + t.h + 100
for k, (lab, n, col) in enumerate((("오늘 만들 chunks 테이블", "vector(1024)", DB), ("qwen3-embedding:0.6b", "숫자 1,024개", VEC), ("다른 임베딩 모델을 쓰면", "숫자 개수가 다를 수 있어요", ERR))):
    y = by + k * 140
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:640px;font-size:42px;font-weight:700;color:{INK};white-space:nowrap", e(lab), rise(3)))
    o.append(p(f"position:absolute;left:760px;top:{y}px;font-family:{MONO};font-size:42px;font-weight:700;color:{col};white-space:nowrap", e(n), rise(3)))
d.save("dim_err", o, "vector(3) 열에 숫자 두 개를 넣으면 expected 3 dimensions, not 2라는 오류가 나요. 오늘 만들 chunks 테이블의 열은 vector(1024)이고, qwen3-embedding으로 만든 벡터도 숫자가 1,024개라서 그대로 들어가요. 이 오류는 임베딩 모델을 바꿨을 때 자주 나요. 모델마다 숫자 개수가 다를 수 있기 때문이에요. 모델을 바꾸면 새 모델의 숫자 개수에 맞춰 테이블을 만들고 조각을 모두 다시 임베딩해요. 숫자 개수가 같아도 다른 모델의 벡터와는 비교할 수 없어요. 연습이 끝났으면 역슬래시 q로 psql에서 나와요.")

# =====================================================================================================================
# part 4: 파이썬에서 저장
# =====================================================================================================================
o = d.page("pkg", "4. 파이썬에서 저장하기", "파이썬에서 쓸 패키지 세 개")
c = Code(96, 200, 1728, 'uv add ollama "psycopg[binary]" pgvector', title="터미널에 입력하기", lang="sh", fs=40, sid="pkg")
o.append(c.html())
PK = [("ollama", "조각과 질문을 임베딩해요", VEC), ("psycopg[binary]", "파이썬에서 PostgreSQL에 연결해요. [binary]는 필요한 라이브러리까지 함께 설치해요", DB), ("pgvector", "파이썬의 벡터를 PostgreSQL의 vector 값으로 바꿔요", VEC)]
for k, (nm, txt, col) in enumerate(PK):
    y = 200 + c.h + 80 + k * 130
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:460px;font-family:{MONO};font-size:34px;font-weight:700;color:{col};white-space:nowrap", e(nm), rise(1 + k)))
    o.append(p(f"position:absolute;left:600px;top:{y + 2}px;width:1224px;font-size:32px;line-height:1.4;color:{INK};word-break:keep-all", e(txt), rise(1 + k)))
o.append(why("임베딩하고 저장하고 찾는 일을 파이썬 프로그램 하나에서 하려고 설치해요", 4))
d.save("pkg", o, "이제 파이썬에서 데이터베이스에 연결해요. 설치할 패키지는 세 개예요. ollama는 조각과 질문을 임베딩할 때 써요. psycopg는 SQL 9강에서 쓴 PostgreSQL 연결 패키지예요. 대괄호 안에 binary를 붙이면 PostgreSQL 클라이언트 라이브러리까지 함께 설치돼요. pgvector 패키지는 파이썬의 벡터를 PostgreSQL의 vector 값으로 바꾸고, 꺼낼 때는 다시 파이썬 값으로 바꿔요. 데이터베이스에 켠 pgvector 확장과 이름은 같지만 따로 설치해야 해요.", part=("p4", "파이썬에서 저장하기"))

ST = SRC("store.py")
ST = ST[ST.index("with psycopg.connect"):].rstrip()
o = d.page("store_code", "4. 파이썬에서 저장하기", "조각 하나를 테이블의 행 하나로 저장해요")
c = Code(96, 200, 1728, ST, title="store.py", fs=20, sid="store_code")
o.append(c.html())
i_c, i_r, i_e, i_ins, i_val = c.find("psycopg.connect"), c.find("register_vector"), c.find("vector(1024)"), c.find('"INSERT'), c.find("Vector(vectors[i])")
o.append(c.lsp(1, i_c))
o.append(c.tag(1, i_c, "블록이 끝나면 커밋하고 연결 닫기", DB))
o.append(c.lsp(2, i_r))
o.append(c.tag(2, i_r, "이 연결에서 Vector 쓰기", VEC))
o.append(c.lsp(3, i_e))
o.append(c.tag(3, i_e, "꼬리표와 글 옆에 벡터 열", DB))
o.append(c.lsp(4, i_ins))
o.append(c.tag(4, i_ins - 1, "%s마다 값이 차례로 들어가요", DB))
o.append(c.lsp(5, i_val))
o.append(c.tag(5, i_val, "리스트를 Vector로 바꾸기", VEC))
o.append(lspot_off(6))
d.save("store_code", o, "store.py의 뒷부분이에요. 앞에서 조각 18개를 한 번에 임베딩해서 vectors에 담아 뒀어요. with psycopg.connect 블록이 오류 없이 끝나면 바뀐 내용이 커밋되고 연결이 닫혀요. 중간에 오류가 나면 모두 취소돼요. register_vector를 실행해야 이 연결에서 Vector 값을 주고받을 수 있어요. 테이블에는 3강에서 붙인 꼬리표 세 개와 글, 그리고 vector(1024) 열을 만들어요. INSERT의 %s에는 뒤에 적은 값이 차례로 들어가요. 값을 f-string으로 SQL에 끼워 넣으면 글의 일부가 SQL 명령으로 실행될 수 있으니 항상 %s로 넘겨요. 벡터는 Vector로 바꿔서 넣어요.")

T10 = O("148-10").split("\n\n")
o = d.page("store_out", "4. 파이썬에서 저장하기", "조각 18개가 chunks 테이블의 18행이 됐어요")
t1 = Term(96, 200, 1728, [("cmd", "uv run src/store.py")] + out_rows(O("148-05")), fs=30, title="터미널", sid="store_out")
sel = T10[1]
t2 = Term(96, 200 + t1.h + 30, 1728, [("cmd", "SELECT id, source, no, left(content, 18) AS content, vector_dims(embedding) AS dims FROM chunks ORDER BY id LIMIT 4;")] + sql_rows(sel), fs=24, title="psql로 확인하기", sid="store_out")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, 2, "18", DB))
o.append(t2.rows_band(2, t2.find("1 | allergy"), t2.find("4 | groups"), DB, 0.14))
o.append(t2.mark(3, t2.find("1 | allergy"), "1024", VEC))
o.append(t2.tag(3, t2.find("1 | allergy"), "행마다 숫자 1,024개", VEC))
o.append(caption(t2.top + t2.h + 44, "프로그램이 끝나도 벡터가 테이블에 남아서, 다시 임베딩하지 않아도 돼요.", 4))
d.save("store_out", o, "store.py를 실행하면 조각 수 18과 벡터 길이 1024가 나오고, 테이블에서 다시 센 행 수도 18이에요. psql로 앞의 네 행을 확인했어요. content는 앞 18글자만 출력했고, embedding은 숫자가 너무 많아서 vector_dims로 개수만 확인했어요. 행마다 꼬리표, 글, 벡터가 함께 들어 있어요. 이제 검색 프로그램을 다시 켜도 조각을 새로 임베딩하지 않아요. store.py에서는 테이블을 지우고 새로 만들기 때문에 여러 번 실행해도 18행이에요.")

# =====================================================================================================================
# part 5: 파이썬에서 찾기
# =====================================================================================================================
SE = SRC("search.py")
SE = SE[SE.index("def search"):SE.index('if __name__')].rstrip()
o = d.page("search_code", "5. 파이썬에서 찾기", "질문 벡터를 SQL에 넘겨 가까운 조각을 찾는 search()")
c = Code(96, 200, 1728, SE, title="search.py", fs=32, sid="search_code")
o.append(c.html())
i_q, i_d, i_o, i_l, i_t = c.find("q = ollama"), c.find("<=> %s"), c.find("ORDER BY"), c.find("LIMIT"), c.find("(Vector(q), k)")
o.append(c.mark(1, i_q, "input=question", Q))
o.append(c.mark(2, i_d, "embedding <=> %s AS distance", DIST))
o.append(c.lsp(3, i_o, 2))
o.append(c.tag(3, i_o, "가까운 행부터 k개", DB))
o.append(lspot_off(4))
o.append(c.mark(4, i_t, "(Vector(q), k)", VEC))
o.append(c.tag(4, i_t, "첫째 %s에 질문 벡터, 둘째 %s에 k", VEC))
d.save("search_code", o, "search 함수는 질문 하나를 받아서 가까운 조각 k개를 반환해요. 조각의 벡터는 이미 테이블에 있으니 질문만 임베딩해요. SELECT에서 embedding <=> %s로 질문과의 코사인 거리를 계산하고 distance라는 이름을 붙여요. ORDER BY distance로 거리가 작은 행부터 정렬하고 LIMIT으로 k개만 가져와요. 두 %s에는 Vector로 바꾼 질문 벡터와 k가 차례로 들어가요. 2강에서는 cosine으로 계산하고, sorted로 정렬하고, 앞의 세 개를 잘랐어요. 오늘은 그 일을 SQL 한 문장으로 해요.", part=("p5", "파이썬에서 찾기"))

o = d.page("search_out", "5. 파이썬에서 찾기", "세 질문 모두 답이 든 조각이 1등이에요")
rows = [("cmd", "uv run src/search.py")] + [("you" if l.startswith("질문") else "out", l.rstrip()) for l in O("148-06").split("\n")]
t = Term(96, 200, 1728, rows, fs=27, title="터미널", sid="search_out")
o.append(t.html())
for k, needle in enumerate(("0.669", "0.348", "0.625")):
    o.append(t.mark(1 + k, t.find(needle), {"0.669": "0.669  shipping.md 1번", "0.348": "0.348  points.md 3번", "0.625": "0.625  shipping.md 3번"}[needle], DOC))
o.append(t.tag(3, t.find("0.625"), "뒤에 섬 지역 배송비가 이어져요", DOC))
o.append(caption(200 + t.h + 46, "울릉도라는 말은 매뉴얼에 없지만, 제주와 섬 지역 배송을 적은 문단을 찾았어요.", 4))
d.save("search_out", o, "search.py로 질문 세 개를 검색하면 거리, 파일 이름과 문단 번호, 문단의 앞부분이 나와요. 송장 번호는 shipping.md 1번, 생일 할인은 points.md 3번이 1등이에요. 울릉도까지 배달되는지 묻는 질문은 매뉴얼과 겹치는 단어가 하나도 없는데도 shipping.md 3번을 찾았어요. 화면에는 앞 30글자만 나와서 편의점 택배 이야기로 끝나지만, 그 뒤에 제주와 섬 지역은 이틀 더 걸린다는 문장이 있어요. 가까운 순서로 정렬했으니 아래로 갈수록 거리가 커져요.")

o = d.page("dist_sim", "5. 파이썬에서 찾기", "거리 0.669는 1에서 유사도 0.331을 뺀 값이에요")
t = Term(96, 200, 1728, [("cmd", "# SELECT … embedding <=> %s AS distance, 1 - (embedding <=> %s) AS similarity")] + [("you" if l.startswith("질문") else "out", l) for l in O("148-11").split("\n")], fs=34, lh=1.75, title="파이썬", sid="dist_sim")
o.append(t.html())
r1 = t.find("shipping.md 1번")
o.append(t.mark(1, r1, "0.669", DIST))
o.append(t.mark(2, r1, "0.331", DOC))
o.append(t.tag(2, r1, "3강에서 계산한 값은 0.336", DOC))
r3 = t.find("groups.md 1번")
o.append(t.mark(3, r3, "0.786  0.214", GRAY))
o.append(t.tag(3, r3, "거리가 멀수록 유사도는 낮아요", GRAY))
fy = 200 + t.h + 80
o.append(p(f"position:absolute;left:96px;top:{fy}px;font-family:{MONO};font-size:64px;font-weight:700;color:{INK};white-space:nowrap",
           f'<span style="color:{DIST}">거리</span> = 1 - <span style="color:{DOC}">코사인 유사도</span>', rise(4)))
o.append(caption(fy + 130, "유사도는 클수록, 거리는 작을수록 가까워요. 그래서 거리는 작은 값부터 정렬해요.", 4))
d.save("dist_sim", o, "거리와 유사도가 어떤 관계인지 같은 질문으로 확인해요. SQL에서 1에서 거리를 뺀 값을 함께 출력했더니 shipping.md 1번의 유사도가 0.331이에요. 3강에서 파이썬으로 계산한 0.336과는 조금 달라요. 계산하는 방법은 같지만, 임베딩한 컴퓨터가 다르면 끝자리가 조금 달라져요. 유사도는 클수록 가까우니 2강에서는 reverse=True로 큰 값부터 정렬했고, 거리는 작을수록 가까우니 ORDER BY를 그대로 써요.")

o = d.page("baby_close", "5. 파이썬에서 찾기", "거리 기준 하나로 답이 든 조각만 고르기는 어려워요")
L0, L1, AY = 300, 1720, 500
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
OUT6 = O("148-06")
WD = [(0.348, "생일 1등", DOC, -1), (0.574, "생일 2등, 휴무 안내", ERR, -1), (0.625, "울릉도 1등", DOC, 1), (0.669, "송장 1등", DOC, -1)]
for k, (v, lab, col, side) in enumerate(WD):
    assert f"  {v:.3f}  " in OUT6, v
    o.append(ball(X(v), AY, 13, col, rise(2) + DELAY(k * 80)))
    yy = AY - 100 if side < 0 else AY + 110
    o.append(p(f"position:absolute;left:{X(v) - 170 - (125 if v == 0.574 else 0):.0f}px;top:{yy}px;width:340px;text-align:center;font-size:30px;font-weight:700;color:{col};white-space:nowrap", e(f"{lab} {v:.3f}"), fade(2)))
o.append(f'<div{fade(3)} style="position:absolute;left:{X(0.6) - 2:.0f}px;top:{AY - 190}px;width:4px;height:240px;background:{DIST}"></div>')
o.append(p(f"position:absolute;left:{X(0.6) - 300:.0f}px;top:{AY - 245}px;width:600px;text-align:center;font-size:30px;font-weight:700;color:{DIST};white-space:nowrap", "0.6보다 먼 조각을 버리면", fade(3)))
o.append(caption(790, "답이 든 조각 두 개(0.625, 0.669)를 버리고, 답이 없는 휴무 안내(0.574)는 남겨요.", 4))
d.save("baby_close", o, "검색 결과에 상관없는 조각이 섞이면, 거리가 먼 조각을 버리면 되겠다고 생각하기 쉬워요. 그럴 만한 기준이 있는지 세 질문의 결과를 한 선에 놓고 볼게요. 파란 점은 답이 든 조각이에요. 생일 질문의 1등은 0.348인데 울릉도 질문은 0.625, 송장 번호 질문은 0.669예요. 질문마다 1등의 거리가 많이 달라요. 빨간 점은 생일 질문의 2등인 휴무 안내이고, 답이 없는데도 거리가 0.574예요. 0.6을 기준으로 먼 조각을 버리면 답이 든 조각 두 개가 사라지고 휴무 안내는 남아요. 그래서 6강에서는 글자로 찾은 결과와 합치고, 7강에서는 여러 질문으로 점수를 재면서 검색 방법을 골라요.")

# =====================================================================================================================
# part 6: 인덱스
# =====================================================================================================================
o = d.page("idx_why", "6. HNSW 인덱스", "행이 많아지면 일부만 비교하는 인덱스를 써요")
import random  # noqa: E402
rnd = random.Random(7)
pts = [(rnd.uniform(1060, 1780), rnd.uniform(250, 820)) for _ in range(40)]
for k, (x, y) in enumerate(pts[:18]):
    o.append(ball(130 + (k % 6) * 145, 320 + (k // 6) * 220, 16, DB, rise(1) + DELAY(k * 20)))
o.append(p(f"position:absolute;left:96px;top:200px;font-size:28px;font-weight:700;color:{SUB}", "Seq Scan: 18행의 거리를 모두 계산", fade(1)))
o.append(p(f"position:absolute;left:1060px;top:200px;font-size:28px;font-weight:700;color:{SUB}", "HNSW: 가까운 벡터끼리 이어 둔 그래프", fade(2)))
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
o.append(caption(880, "일부만 계산해서 빠르지만 가장 가까운 행을 놓칠 수 있어요. 이런 검색을 근사 검색이라고 해요.", 4))
d.save("idx_why", o, "지금은 질문이 올 때마다 데이터베이스가 18행을 모두 읽고 거리를 계산해요. 이렇게 모든 행을 읽는 방법을 Seq Scan이라고 해요. 모두 비교하니까 가장 가까운 조각을 빠뜨리지 않지만, 행이 늘면 계산도 그만큼 늘어요. 인덱스는 행을 빨리 찾으려고 따로 만들어 두는 자료예요. pgvector의 HNSW 인덱스는 오른쪽처럼 가까운 벡터끼리 미리 이어 둬요. 질문이 오면 이어진 선을 따라 더 가까운 쪽으로 옮겨 가면서 일부 행만 계산해요. 그래서 빠르지만 가장 가까운 행을 놓칠 수도 있어요. 이런 검색을 근사 검색이라고 해요. 오른쪽의 점과 선은 설명하려고 그린 그림이에요.", part=("p6", "HNSW 인덱스"))

EX = SRC("explain.py")
EX = EX[EX.index("    conn.execute(\n        \"CREATE INDEX"):EX.index("    for op")].rstrip()
EX = "\n".join(l[4:] for l in EX.split("\n"))
o = d.page("idx_code", "6. HNSW 인덱스", "코사인 거리로 찾을 때 쓰는 HNSW 인덱스를 만들어요")
c = Code(96, 200, 1728, EX, title="explain.py", fs=26, sid="idx_code", lh=1.9)
o.append(c.html())
i_h = c.find("USING hnsw")
o.append(c.mark(1, i_h, "USING hnsw", DB))
o.append(c.mark(2, i_h, "vector_cosine_ops", DIST))
o.append(c.box(3, c.find("enable_seqscan"), "SET enable_seqscan = off", ERR))
o.append(c.tag(3, c.find("enable_seqscan"), "연습할 때만 쓰는 설정", ERR))
D10 = T10[0].split("\n")
di = D10.index("Indexes:")
t = Term(96, 200 + c.h + 40, 1728, [("cmd", "\\d chunks")] + [("dim", "  …")] + out_rows("\n".join(D10[di:])), fs=30, lh=1.7, title="psql · 만든 뒤 테이블 정보의 Indexes 부분", sid="idx_code")
o.append(f'<div{rise(4)}>' + t.html() + '</div>')
o.append(t.mark(4, t.find("hnsw"), "hnsw (embedding vector_cosine_ops)", DIST))
d.save("idx_code", o, "explain.py에서 인덱스를 만드는 부분이에요. USING hnsw로 인덱스의 종류를 정하고, 괄호 안에 어느 열을 어떤 거리로 찾을지 적어요. vector_cosine_ops는 코사인 거리 연산자인 <=>로 찾을 때 쓰는 인덱스라는 뜻이에요. 직선 거리로 찾는다면 vector_l2_ops로 만들어요. SET enable_seqscan = off는 모든 행을 읽는 방법을 되도록 쓰지 않게 하는 설정이에요. 행이 18개뿐이면 PostgreSQL이 인덱스를 쓰지 않아서, 인덱스를 쓰는 모습을 보려고 연습할 때만 넣었어요. 서비스에서는 쓰지 않아요. 아래는 psql에서 본 테이블 정보예요. Indexes 아래에 방금 만든 인덱스가 있어요.")

o = d.page("idx_seq", "6. HNSW 인덱스", "18행일 때는 인덱스가 있어도 모든 행을 읽어요")
t = Term(96, 200, 1728, [("cmd", "# 설정을 바꾸지 않고 EXPLAIN SELECT id FROM chunks ORDER BY embedding <=> %s LIMIT 3")] + out_rows(O("148-12")), fs=27, lh=2.0, title="파이썬", sid="idx_seq")
o.append(t.html())
o.append(t.box(1, t.find("Seq Scan"), "Seq Scan on chunks", DB))
o.append(t.mark(2, t.find("Seq Scan"), "cost=0.00..1.22", TOK))
o.append(t.box(3, t.find("Sort  "), "Sort", DB))
ny = 200 + t.h + 80
for k, (h, s_, col) in enumerate((("Seq Scan", "18행을 모두 읽기", DB), ("Sort", "거리 순서로 정렬하기", DB), ("Limit", "앞의 3행만 가져오기", DB))):
    x = 96 + k * 600
    o.append(nbox(x, ny, 480, 150, h, col, s_, order=4, fs=32, attrs=DELAY(k * 120)))
    if k < 2:
        o.append(arrow(x + 488, ny + 75, x + 592, ny + 75, col, 4, 5, 16))
o.append(caption(ny + 200, "PostgreSQL은 예상 비용(cost)이 적은 방법을 골라요. 행이 많아지면 같은 SQL에서 인덱스를 써요.", 4))
d.save("idx_seq", o, "인덱스를 만든 뒤에 설정을 바꾸지 않고 EXPLAIN을 실행했어요. EXPLAIN을 쓰면 SQL을 실행하지 않고 어떤 순서로 찾을지 계획만 볼 수 있어요. 맨 아래의 안쪽 줄부터 위로 읽어요. Seq Scan으로 18행을 모두 읽고, Sort에서 거리 순서로 정렬하고, Limit에서 세 행만 가져와요. 18행은 모두 읽어도 예상 비용이 1.22뿐이라서, 인덱스가 있는데도 쓰지 않았어요. 행이 많아져서 인덱스를 쓰는 비용이 더 적어지면 PostgreSQL이 같은 SQL에서 인덱스를 골라요.")

E7 = O("148-07").split("\n\n")
o = d.page("idx_ops", "6. HNSW 인덱스", "&lt;=&gt;로 찾을 때만 코사인 인덱스를 써요")
t1 = Term(96, 200, 1728, out_rows(E7[0]), fs=26, lh=1.6, title="uv run src/explain.py · 앞부분", sid="idx_ops")
t2 = Term(96, 200 + t1.h + 26, 1728, out_rows(E7[1]), fs=26, lh=1.6, title="뒷부분", sid="idx_ops")
o += [t1.html(), t2.html()]
o.append(t1.box(1, t1.find("Index Scan"), "Index Scan using chunks_embedding_idx", DIST))
o.append(t2.box(2, t2.find("Seq Scan"), "Seq Scan on chunks", ERR))
o.append(t2.box(2, t2.find("Disabled"), "Disabled: true", ERR))
o.append(t2.tag(2, t2.find("Disabled"), "쓸 수 있는 인덱스가 없어요", ERR))
o.append(caption(t2.top + t2.h + 44, "vector_cosine_ops로 만든 인덱스는 직선 거리(&lt;-&gt;) 순서로 정렬할 때 쓸 수 없어요.", 3))
d.save("idx_ops", o, "explain.py를 실행한 결과예요. 모든 행을 읽는 방법을 꺼 둔 채로 두 연산자의 계획을 비교했어요. 코사인 거리로 찾을 때는 Index Scan using chunks_embedding_idx가 나와요. 방금 만든 인덱스를 쓴다는 뜻이에요. 직선 거리로 찾을 때는 꺼 둔 Seq Scan이 나오고 Disabled: true가 붙었어요. 코사인 거리용 인덱스로는 직선 거리의 순서를 알 수 없어서, 꺼 둔 방법이라도 쓸 수밖에 없어요. 줄 끝이 잘린 것은 질문 벡터의 숫자 1,024개가 모두 나오지 않게 explain.py에서 100글자까지만 출력했기 때문이에요.")

# =====================================================================================================================
# part 7: 오류와 실제 상황
# =====================================================================================================================
E8 = O("148-08").strip("`").strip()
o = d.page("e_list", "7. 오류와 실무에서 확인할 것", "리스트를 그대로 넘기면 연산자가 없다는 오류가 나요")
t = Term(96, 200, 1728, [("cmd", "# conn.execute('SELECT id FROM chunks ORDER BY embedding <=> %s LIMIT 1', ([0.1] * 1024,))"), ("err", E8)], fs=30, lh=2.2, title="파이썬 · 마지막 줄", sid="e_list")
o.append(t.html())
o.append(t.mark(1, 0, "[0.1] * 1024", ERR))
o.append(t.box(2, t.find("double precision[]"), "double precision[]", ERR))
fx = Code(96, 200 + t.h + 60, 1728, "register_vector(conn)\nconn.execute(\"… ORDER BY embedding <=> %s LIMIT 1\", (Vector(q),))", title="고친 코드", lang="py", fs=40, sid="e_list", lh=2.2)
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(fx.mark(3, 1, "Vector(q)", VEC))
o.append(caption(fx.top + fx.h + 60, "연결마다 register_vector()를 한 번 실행하고, 벡터는 Vector()로 바꿔서 넘겨요.", 4))
d.save("e_list", o, "파이썬 리스트를 Vector로 바꾸지 않고 넘기면 이 오류가 나요. 숫자 리스트는 PostgreSQL에 숫자 배열인 double precision 배열로 전달되는데, vector와 숫자 배열의 거리를 계산하는 <=> 연산자가 없기 때문이에요. 그래서 operator does not exist라고 나와요. 리스트를 Vector로 바꾸면 vector 값으로 전달돼요. register_vector도 연결마다 한 번 실행해야 해요. 화면에는 오류 메시지의 마지막 줄만 옮겼어요.", part=("p7", "오류와 실무에서 확인할 것"))

o = d.page("x_scale", "7. 오류와 실무에서 확인할 것", "문서가 많은 서비스에서 확인할 것")
rows_ = [["검색이 느려짐", "질문마다 모든 행의 거리를 계산해요", "HNSW 인덱스를 만들고, 빠진 조각이 없는지 비교하기"],
         ["문서 하나가 바뀜", "옛 조각과 새 조각이 함께 나와요", "그 source의 행을 지우고 다시 넣기 (9강)"],
         ["임베딩 모델을 바꿈", "옛 벡터와 새 벡터를 비교할 수 없어요", "새 테이블을 만들고 모두 다시 임베딩하기"],
         ["볼 수 있는 사람이 다름", "다른 부서의 문서가 답에 나와요", "공개 범위 열을 추가하고 WHERE로 거르기 (9강)"],
         ["데이터베이스가 지워짐", "모두 다시 임베딩할 때까지 답하지 못해요", "미리 백업하고, 복원되는지도 확인하기"]]
o.append(table(96, 205, 1728, [("상황", 360), ("그대로 두면", 580), ("할 일", 788)], rows_, fs=29, rowh=116, mono_cols=(), colors={(i, 2): DB for i in range(5)}, attrs=STAGGER(1, 90)))
o.append(caption(205 + table_h(rows_, 116) + 36, "벡터도 테이블의 열이라서, 지우고 고치고 거를 때 지금까지 배운 SQL을 그대로 써요.", 2))
d.save("x_scale", o, "서비스에서는 몇 가지를 더 챙겨야 해요. 검색이 느려지면 오늘 만든 HNSW 인덱스를 써요. 다만 가까운 조각을 놓칠 수 있으니, 인덱스로 찾은 결과를 모든 행과 비교해서 찾은 결과와 맞춰 봐요. 문서가 바뀌면 그 파일의 옛 조각을 지우고 새 조각을 넣어요. 임베딩 모델을 바꾸면 모든 조각을 다시 임베딩해요. 부서마다 볼 수 있는 문서가 다르면 WHERE로 걸러요. 바뀐 문서를 다시 넣는 코드와 권한으로 거르는 코드는 9강에서 직접 만들어요. 마지막으로 데이터베이스를 정기적으로 백업해요. 원본 문서가 있으면 벡터를 다시 만들 수 있지만, 다시 임베딩하는 동안 봇이 답하지 못하고 임베딩 API를 쓴다면 요금도 또 내야 해요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([['ERROR:  type "vector" does not exist', "확장을 켜지 않았어요", "CREATE EXTENSION vector;"],
           ["ERROR:  expected 3 dimensions, not 2", "열의 차원과 숫자 개수가 달라요", "모델의 숫자 개수에 맞춰 테이블 다시 만들기"],
           [e(E8), "리스트를 그대로 넘겼어요", "register_vector(conn) 뒤에 Vector(리스트)로 넘기기"],
           ["Bind for 0.0.0.0:5432 failed: port is already allocated", "다른 컨테이너(pg, my-pg)가 5432번을 써요", "그 컨테이너를 끄고, docker rm vdb 뒤에 다시 run"],
           ["psycopg.OperationalError: … Connection refused", "vdb 컨테이너가 꺼져 있어요", "docker start vdb"],
           ["EXPLAIN에 Seq Scan만 나와요", "행이 적거나 인덱스와 연산자가 달라요", "행이 많으면 연산자에 맞는 인덱스 만들기"]],
          "오늘 나온 오류와 증상이에요. 위의 세 가지는 수업에서 본 메시지이고, 포트와 연결 오류는 컨테이너를 켜거나 다시 시작할 때 자주 만나요. 마지막의 Seq Scan은 행이 적을 때는 정상이니 행 수부터 확인해요.", fs=23, rowh=108)
d.recap([("vector 열을 만들 때", "CREATE EXTENSION", "CREATE EXTENSION IF NOT EXISTS vector", DB),
         ("조각과 벡터를 저장할 때", "INSERT … %s", "VALUES (%s, %s, %s, %s, %s)", DB),
         ("파이썬에서 벡터를 넘길 때", "Vector()", "register_vector(conn); Vector(q)", VEC),
         ("가까운 조각 k개를 찾을 때", "ORDER BY <=> LIMIT", "ORDER BY embedding <=> %s LIMIT 3", DIST),
         ("행이 많아 느려졌을 때", "HNSW 인덱스", "USING hnsw (embedding vector_cosine_ops)", DB),
         ("인덱스를 쓰는지 확인할 때", "EXPLAIN", "EXPLAIN SELECT …", GRAY)],
        "RAG 5강에서는 search()로 찾은 조각 세 개를 프롬프트에 넣고, 출처를 적은 답을 받아요.",
        "오늘 쓴 코드를 상황별로 모았어요. 확장은 데이터베이스마다 한 번 켜요. 조각과 벡터는 %s로 넘기는데, 벡터는 먼저 Vector로 바꿔요. 가까운 조각은 ORDER BY와 LIMIT으로 꺼내요. 행이 많아져 느려지면 HNSW 인덱스를 만들고 EXPLAIN으로 인덱스를 쓰는지 확인해요. 다음 강의에서는 오늘 찾은 조각을 모델에게 보내서 답을 받아요.")
d.cheatsheet("pgvector에 저장하고 찾기",
             ("SQL과 파이썬", DB, [("vector(1024)", "숫자 1,024개를 담는 열"), ("a <=> b", "코사인 거리. 작을수록 가까워요"), ("a <-> b", "직선 거리"),
                               ("ORDER BY … LIMIT 3", "가까운 행부터 3개"), ("Vector(q)", "리스트를 vector 값으로 바꾸기"), ("vector_cosine_ops", "<=>로 찾을 때 쓰는 인덱스")]),
             ("용어", DIST, [("pgvector", "PostgreSQL에 벡터를 더하는 확장"), ("코사인 거리", "1 - 코사인 유사도"), ("%s", "SQL에 값을 넘기는 자리"),
                           ("Seq Scan", "모든 행을 읽기"), ("HNSW", "가까운 벡터끼리 이어 둔 인덱스"), ("근사 검색", "빠르지만 가까운 행을 놓칠 수 있어요")]),
             "왼쪽은 오늘 쓴 SQL과 파이썬 코드, 오른쪽은 오늘 나온 용어예요. 유사도는 클수록, 거리는 작을수록 가깝다는 것을 자주 헷갈리니, 결과를 읽을 때 어느 쪽 숫자인지 먼저 확인하세요.", kw=(330, 260))

PARTS = [("Lightbulb", Q, "들어가기", "where", "big"), ("Database", DB, "pgvector 켜기", "run", "ext"), ("Activity", DIST, "3차원 벡터로 연습하기", "toy_sql", "dim_err"),
         ("Code", DB, "파이썬에서 저장하기", "pkg", "store_out"), ("Search", DIST, "파이썬에서 찾기", "search_code", "baby_close"), ("Settings", DB, "HNSW 인덱스", "idx_why", "idx_ops"),
         ("Warning", ERR, "오류와 실무에서 확인할 것", "e_list", "x_scale")]
WANT = ["cover", "toc", "where", "big", "run", "ext", "toy_sql", "toy_out", "l2_cos", "dim_err", "pkg", "store_code", "store_out",
        "search_code", "search_out", "dist_sim", "baby_close", "idx_why", "idx_code", "idx_seq", "idx_ops", "e_list", "x_scale", "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "먼저 벡터를 데이터베이스에 저장하는 이유를 보고, 2파트에서 pgvector 컨테이너와 확장을 켜요. 3파트에서는 숫자 세 개짜리 벡터로 거리 연산자를 연습해요. 4파트에서는 파이썬으로 조각 18개를 저장하고, 5파트에서는 SQL로 찾아서 거리를 읽어요. 6파트에서는 HNSW 인덱스를 만들고 언제 쓰는지 확인해요. 7파트에서는 자주 나는 오류와 서비스에서 더 챙길 일을 봐요.")
