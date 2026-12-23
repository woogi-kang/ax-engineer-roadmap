"""Generates every slide of "LangChain으로 RAG" (LangChain과 LangGraph 3강) and slides/deck.json.

Story: what we wrote by hand in RAG 4강 and 5강 (CREATE TABLE, ollama.embed, INSERT, ORDER BY <=>, the <doc id> prompt and
Answer) is done again with LangChain parts on the same manual and the same vdb container, and the distances and sources come
out the same. Part 1 rereads the RAG 4강 code and names the three parts (store, retriever, chain). Part 2 puts the chunks
in: store.py, Document, add_documents. Part 3 opens the table with psql and sets it beside the RAG 4강 table. Part 4 finds:
the same distances, the 애기 question still a close call, filter as WHERE, a filter on a tag the Document never got. Part 5
answers: the retriever, the <doc> text that is still our code, the filled prompt, the four answers and one answer that
left 해요체. Part 6 compares and shows the two errors. Part 7 swaps the store for InMemoryVectorStore (same order, a score
that now goes up) and says when hand-written SQL is better.

Every terminal line is real: tools/gen_responses.py (160-01..04, README answers) and tools/gen_slides_extra.py (160-05..11:
the missing-table and refused-connection errors, rows read with psql, the retriever type and its three documents for a
question the manual cannot answer, a filter on a missing tag, the filled prompt, the in-memory store) ran Ollama 0.40.25
with qwen3:4b-instruct-2507-q4_K_M and qwen3-embedding:0.6b, langchain 1.7.0, langchain-ollama 1.2.0, langchain-postgres
0.0.19 and the pgvector/pgvector:pg18 container vdb. RAG 4강 (148), 5강 (149) and 6강 (150) code and output are their own
files.

Colors (shared with LangChain과 LangGraph 1·2·4~7강): user input orange OR, model answer teal TEAL, messages and prompt template
blue BL, tools and tool calls purple PUR, graph state and nodes green GR, errors red RED, settings and middleware magenta MAG.
This deck adds slate SLATE for the vector store, its table and the distances it returns.

Layout rules (Stageshow, github.com/benjitaylor/skills: SKILL.md, references/craft, annotations, teaching read for this deck):
1. one focal object a slide: the terminal, the code or one diagram; the RAG 4강 panel is the quieter satellite
2. terms sit on the thing as leader tags and pen marks, not in cards
3. say it once: the notes explain, the slide keeps one caption line
4. one color a role on every slide (above), and the hand-written line and the part that replaces it share a color
5. a comparison changes one thing (the same three questions through SQL and through the store)
Highlights come from tools/HIGHLIGHT.md, many kinds. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "LangChain으로 RAG", subject="LangChain과 LangGraph", n=3)
O = lambda k: read_out(HERE, k)  # noqa: E731
TRAIN = os.path.join(HERE, "..", "..")
OUT148 = os.path.join(TRAIN, "148-pgvector", "tools")
OUT149 = os.path.join(TRAIN, "149-rag-answer", "tools")
Q, A, MSG, TOOL, NODE, ERR, SET, DB = OR, TEAL, BL, PUR, GR, RED, MAG, SLATE
RUNN = " 출력은 Ollama 0.40.25, qwen3:4b-instruct-2507-q4_K_M, qwen3-embedding:0.6b, langchain 1.7.0, langchain-postgres 0.0.19로 실제로 받은 결과예요."
EMB = " 출력은 qwen3-embedding:0.6b, langchain-postgres 0.0.19, vdb 컨테이너로 실제로 받은 결과이고, 대화 모델은 부르지 않았어요."
NORUN = " 모델을 부르지 않는 출력이라 langchain-postgres 0.0.19면 누구나 같게 나와요."
ME = "160-langchain-rag/src/"


def src(path, a=None, b=None):
    """Lines a..b (1-based, inclusive) of a real file, path relative to training/."""
    with open(os.path.join(TRAIN, path), encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")
    return "\n".join(lines[(a or 1) - 1:b or len(lines)])


def block(text, head):
    """One blank-line separated block of an output that starts with head."""
    for b in text.split("\n\n"):
        if b.startswith(head):
            return b
    raise ValueError(head)


S3 = O("160-03")
S148 = read_out(OUT148, "148-06")

# =====================================================================================================================
# cover
# =====================================================================================================================
art = []
for k, (txt, col) in enumerate((("seats.md#1", "#A9C1DA"), ("seats.md#3", "#A9C1DA"), ("hours.md#2", "#A9C1DA"))):
    art.append(p(f"position:absolute;left:1140px;top:{280 + k * 96}px;width:300px;height:76px;box-sizing:border-box;border-radius:12px;background:#252C3A;border:3px solid {col};"
                 f"display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:28px;font-weight:700;color:#DCE6FF", txt, rise(2) + DELAY(k * 90)))
for k, dist in enumerate(("0.510", "0.798", "0.833")):
    art.append(p(f"position:absolute;left:1470px;top:{294 + k * 96}px;font-family:{MONO};font-size:32px;font-weight:700;color:#A9C1DA", dist, fade(2)))
art.append(arrow(1290, 572, 1290, 640, "#8FB3FF", 3, 4, 16))
art.append(p(f"position:absolute;left:1140px;top:650px;width:560px;height:96px;box-sizing:border-box;border-radius:14px;border:3px solid #5FD3D9;"
             f"display:flex;align-items:center;padding:0 24px;font-size:30px;font-weight:700;color:#5FD3D9;white-space:nowrap", "영수증 아래쪽에 적혀 있어요.", rise(3)))
d.cover(["LangChain으로", "RAG 다시 짜기"], ["직접 짠 표, 찾기, 답하기를", "부품에 맡기고 결과를 견줘요"], art,
        "오늘은 RAG 과목에서 손으로 짠 일을 LangChain 부품으로 다시 해요. 매뉴얼도, 임베딩 모델도, vdb 컨테이너도 그대로예요. 오른쪽 그림은 와이파이 질문으로 찾은 실제 조각 세 개와 거리, 그리고 그 조각으로 만든 답이에요. 숫자가 RAG 4강과 소수점까지 같아요. 부품이 무엇을 대신해 주고, 무엇은 여전히 우리가 정해야 하는지가 오늘의 질문이에요.")

# =====================================================================================================================
# part 1: 들어가기
# =====================================================================================================================
o = d.page("rag_before", "1. 들어가기", "RAG 4강에서는 표, 임베딩, INSERT를 손으로 짰어요")
c = Code(96, 196, 1728, src("148-pgvector/src/store.py", 12, 34), title="RAG 4강 · store.py", lang="py", fs=18, sid="rag_before")
o.append(c.html())
o.append(c.band(1, 0, 0, SET, 0.26))
o.append(c.tag(1, 0, "임베딩 받기", SET))
o.append(c.band(2, 8, 17, DB, 0.26))
o.append(c.tag(2, 9, "표 만들기", DB))
o.append(c.band(3, 18, 22, DB, 0.18))
o.append(c.tag(3, 18, "한 줄씩 INSERT", DB))
o.append(caption(196 + c.h + 26, "오늘은 이 세 덩어리를 부품에 맡기고, 찾은 거리와 답이 그대로인지 봐요.", 4))
d.save("rag_before", o, "RAG 4강에서 매뉴얼 조각을 pgvector에 넣던 코드예요. 세 덩어리로 나뉘어요. 위는 조각 18개를 임베딩 모델에 보내 벡터를 받는 부분이에요. 가운데는 vector(1024) 칸이 있는 chunks 표를 만드는 SQL이에요. 아래는 조각마다 INSERT를 한 줄씩 보내는 for 문이에요. 오늘은 이 세 덩어리를 LangChain 부품에 맡겨요. 같은 매뉴얼, 같은 임베딩 모델, 같은 vdb 컨테이너를 쓰니까 결과가 같아야 해요.", part=("p1", "들어가기"))

o = d.page("three_parts", "1. 들어가기", "저장소, 리트리버, 체인 세 부품으로 나눠요")
o.append(nbox(96, 300, 300, 150, "조각 18개", GRAY, "RAG 3강 chunks.py", order=1, fs=30, mono=False))
o.append(arrow(404, 375, 476, 375, DB, 1))
o.append(nbox(484, 300, 420, 150, "PGVectorStore", DB, "넣기, 표 lc_chunks", order=1, fs=32))
o.append(arrow(912, 375, 984, 375, DB, 2))
o.append(nbox(992, 300, 380, 150, "retriever", DB, "질문 → 조각 3개", order=2, fs=34))
o.append(arrow(1380, 375, 1452, 375, MSG, 3))
o.append(nbox(1460, 300, 364, 150, "chain", MSG, "prompt | model", order=3, fs=34))
o.append(chip(1136, 560, "질문", Q, fill=True, mono=False, fs=30, attrs=rise(2)))
o.append(arrow(1182, 552, 1182, 460, Q, 2))
o.append(arrow(1642, 460, 1642, 560, A, 4))
o.append(nbox(1460, 570, 364, 130, "Answer", A, "answer, sources", order=4, fs=32))
for k, (x, w, txt) in enumerate(((484, 420, "2·3파트"), (992, 380, "4파트"), (1460, 364, "5파트"))):
    o.append(p(f"position:absolute;left:{x}px;top:250px;width:{w}px;text-align:center;font-size:24px;font-weight:700;color:{GRAY}", txt, fade(5)))
o.append(caption(800, "부품끼리는 약속된 모양으로만 이어져요. 저장소를 바꿔 끼워도 체인은 그대로예요.", 5))
d.save("three_parts", o, "오늘 쓸 부품은 셋이에요. 저장소는 조각을 임베딩과 함께 표에 넣고 뜻으로 찾아요. pgvector용이 PGVectorStore예요. 리트리버는 질문을 넣으면 조각 목록이 나온다는 모양만 약속한 부품이에요. 체인은 2강의 프롬프트 틀과 모델을 이은 것이고, 이번에는 답과 출처를 Answer 객체로 받아요. 회색 글씨가 오늘 몇 파트에서 그 부품을 보는지예요. 조각 나누기는 부품을 쓰지 않고 RAG 3강의 chunks.py를 그대로 써요. 그래야 결과를 RAG 과목과 견줄 수 있어요.")

# =====================================================================================================================
# part 2: 넣기
# =====================================================================================================================
o = d.page("store_py", "2. 넣기", "store.py에 연결, 표 만들기, 저장소 열기를 모아요")
c = Code(96, 196, 1728, src(ME + "store.py", 5, 25), title="store.py", lang="py", fs=18, sid="store_py")
o.append(c.html())
o.append(c.mark(1, 0, "postgresql+psycopg", DB))
o.append(c.tag(1, 0, "psycopg 3으로 붙어요", DB))
o.append(c.mark(2, 1, '"lc_chunks"', DB))
o.append(c.tag(2, 1, "RAG 과목의 chunks 표는 그대로 둬요", DB))
o.append(c.mark(3, 4, 'OllamaEmbeddings(model="qwen3-embedding:0.6b")', SET))
o.append(c.mark(4, 12, "vector_size=1024", DB))
o.append(c.mark(4, 13, 'metadata_columns=[Column("source", "TEXT"), Column("no", "INTEGER")]', NODE))
o.append(c.mark(5, 19, 'metadata_columns=["source", "no"]', NODE))
d.save("store_py", o, "store.py는 다른 파일이 불러 쓰는 설정 모음이에요. 연결 주소는 RAG 4강과 같은 비밀번호와 포트인데, 앞에 postgresql+psycopg가 붙어요. psycopg 3으로 붙는다는 뜻이에요. 표 이름은 새로 lc_chunks로 정해서 RAG 과목의 chunks 표는 건드리지 않아요. 임베딩은 OllamaEmbeddings가 맡고, 모델은 RAG 과목과 같은 qwen3-embedding이에요. make_table은 표를 지우고 1024차원 표를 새로 만들어요. 꼬리표 source와 no는 metadata_columns로 따로 칸을 만들고, 저장소를 열 때도 같은 이름을 적어요. 이 두 곳이 맞아야 4파트의 거르기가 돼요.", part=("p2", "넣기"))

o = d.page("document", "2. 넣기", "조각 dict를 Document로 바꿔 글자와 꼬리표를 묶어요")
c1 = Code(96, 210, 1728, src(ME + "chunks.py", 13, 13), title="chunks.py · RAG 3강과 같은 dict", lang="py", fs=30, sid="document")
o.append(c1.html())
o.append(c1.mark(1, 0, '"content": block', A))
o.append(c1.mark(2, 0, '"source": path.name', NODE))
o.append(c1.mark(2, 0, '"no": i', NODE))
c2 = Code(96, 210 + c1.h + 60, 1728, src(ME + "load.py", 9, 12), title="load.py", lang="py", fs=30, lh=1.8, sid="document")
o.append(f'<div{rise(1)}>' + c2.html() + '</div>')
o.append(c2.mark(1, 1, 'page_content=c["content"]', A))
o.append(c2.mark(2, 1, 'metadata={"source": c["source"], "no": c["no"]}', NODE))
o.append(caption(210 + c1.h + 60 + c2.h + 50, "title은 넣지 않았어요. 필요한 꼬리표만 골라 metadata에 담아요.", 3))
d.save("document", o, "RAG 3강의 chunks.py는 조각마다 source, title, no, content를 가진 dict를 만들어요. LangChain은 조각을 Document라는 객체로 다뤄요. 글자는 page_content, 꼬리표는 metadata dict에 넣어요. 같은 색끼리 짝이에요. 이번에는 source와 no만 꼬리표로 넣고 title은 뺐어요. 넣지 않은 꼬리표는 나중에 거를 수도 출처로 쓸 수도 없으니, 무엇을 담을지는 여전히 우리가 정해요.")

o = d.page("load_run", "2. 넣기", "add_documents 한 줄이 임베딩과 INSERT를 같이 해요")
c1 = Code(96, 196, 1728, src("148-pgvector/src/store.py", 30, 34), title="RAG 4강 · store.py", lang="py", fs=19, sid="load_run")
o.append(c1.html())
o.append(c1.band(1, 0, 4, DB, 0.20))
c2 = Code(96, 196 + c1.h + 30, 1728, src(ME + "load.py", 13, 15), title="load.py", lang="py", fs=24, sid="load_run")
o.append(f'<div{rise(1)}>' + c2.html() + '</div>')
o.append(c2.mark(1, 0, "store.add_documents(docs)", DB))
t = Term(96, 196 + c1.h + 30 + c2.h + 30, 1728, [("cmd", "uv run src/load.py")] + out_rows(O("160-01")), fs=22, title="터미널", sid="load_run")
o.append(t.html())
o.append(t.mark(2, 1, "18", DB))
o.append(t.mark(3, 2, "{'source': 'allergy.md', 'no': 1}", NODE))
o.append(why("조각이 몇 개든 임베딩 받기와 INSERT 반복을 매번 다시 짜지 않아요", 4))
d.save("load_run", o, "위는 RAG 4강에서 조각마다 INSERT를 보내던 for 문이에요. 그 앞에서 임베딩도 따로 받았어요. LangChain에서는 Document 리스트를 add_documents에 넘기면 임베딩을 받고 표에 넣는 일을 한 번에 해요. 돌려주는 것은 넣은 줄마다 새로 붙인 id 목록이라서, 그 길이가 18이면 18개가 다 들어간 거예요. 첫 조각의 꼬리표와 글자 앞부분도 찍어서 확인했어요. 이 예제는 make_table이 표를 지우고 다시 만들어서, 두 번 돌려도 18개예요." + EMB)

# =====================================================================================================================
# part 3: 표 열어 보기
# =====================================================================================================================
o = d.page("d_table", "3. 표 열어 보기", "부품이 만든 표를 psql로 열어 봐요")
rows = [("cmd", "docker exec -it vdb psql -U postgres -c '\\d lc_chunks'")] + out_rows(O("160-02"))
t = Term(96, 200, 1728, rows, fs=32, title="터미널", sid="d_table")
o.append(t.html())
o.append(t.mark(1, t.find("langchain_id"), "langchain_id       | uuid", DB))
o.append(t.mark(2, t.find("embedding"), "vector(1024)", DB))
o.append(t.rows_band(3, t.find(" source"), t.find(" no "), NODE, 0.26))
o.append(t.tag(3, t.find(" no "), "metadata_columns로 만든 칸", NODE))
o.append(t.mark(4, t.find("langchain_metadata"), "langchain_metadata", GRAY))
o.append(t.tag(4, t.find("langchain_metadata"), "칸이 없는 꼬리표가 가는 곳", GRAY))
o.append(t.box(5, t.find("lc_chunks_pkey"), "PRIMARY KEY", lt(DB)))
d.save("d_table", o, "부품이 무엇을 만들었는지 psql로 열었어요. 칸은 여섯 개예요. 줄 번호 대신 langchain_id라는 uuid가 붙었고, 글자는 content, 벡터는 vector(1024) 칸이에요. source와 no는 우리가 metadata_columns로 만들라고 한 칸이에요. 그 밖의 꼬리표는 langchain_metadata라는 json 칸에 들어가요. 인덱스는 기본 키 하나뿐이에요. RAG 4강에서 직접 만든 HNSW 인덱스는 없어요." + NORUN, part=("p3", "표 열어 보기"))

o = d.page("rows", "3. 표 열어 보기", "넣은 줄도 SELECT로 그대로 읽혀요")
SQL7 = "SELECT source, no, left(content, 16) AS content, langchain_metadata FROM lc_chunks ORDER BY source, no LIMIT 4"
c = Code(96, 200, 1728, SQL7, title="psql", lang="txt", fs=24, sid="rows")
o.append(c.html())
t = Term(96, 200 + c.h + 30, 1728, out_rows(O("160-07")), lh=1.6, fs=32, title="터미널", sid="rows")
o.append(t.html())
o.append(t.rows_band(1, 2, 5, NODE, 0.18))
for i in range(2, 6):
    o.append(t.mark(2, i, "{}", GRAY))
o.append(caption(200 + c.h + 30 + t.h + 40, "부품이 만든 표도 보통의 PostgreSQL 표예요. 이상하면 SQL로 직접 열어 봐요.", 3))
d.save("rows", o, "표에 들어간 줄을 SQL로 직접 읽었어요. source와 no 칸에 꼬리표가 제대로 들어갔어요. langchain_metadata는 모두 빈 중괄호예요. 꼬리표 두 개가 모두 따로 칸을 가져서 남은 것이 없거든요. 부품이 만든 표라도 데이터베이스 안에서는 보통 표예요. 결과가 이상할 때 이렇게 열어 보면 부품 안을 몰라도 원인을 좁힐 수 있어요. content는 앞 16글자만 잘라 봤어요." + NORUN)

o = d.page("vs_4", "3. 표 열어 보기", "RAG 4강의 chunks 표와 칸이 거의 같아요")
rows_ = [["id bigserial", "langchain_id uuid", "번호 대신 무작위 id"], ["source, title, no", "source, no", "metadata_columns로 고른 꼬리표만"],
         ["content text", "content text", "같아요"], ["embedding vector(1024)", "embedding vector(1024)", "같아요"],
         ["(없음)", "langchain_metadata json", "칸이 없는 꼬리표"], ["HNSW 인덱스 (직접 만듦)", "기본 키만", "조각이 수만 개면 apply_vector_index"]]
o.append(table(96, 210, 1728, [("RAG 4강 chunks", 560), ("3강 lc_chunks", 560), ("다른 점", 608)], rows_, fs=27, rowh=94,
               colors={(0, 1): DB, (1, 1): NODE, (4, 1): GRAY, (5, 1): ERR}, mono_cols=(0, 1), attrs=STAGGER(1, 80)))
o.append(spot(2, 96, 210 + 82 + 5 * 94, 1728, 94))
o.append(spot_off(3))
o.append(caption(210 + table_h(rows_, 94) + 40, "조각 18개는 인덱스 없이도 빨라요. 인덱스를 둘지는 여전히 우리가 정해요.", 3))
d.save("vs_4", o, "RAG 4강에서 손으로 만든 chunks 표와 오늘 부품이 만든 lc_chunks 표를 칸마다 놓았어요. 글자와 벡터 칸은 이름과 종류까지 같아요. 번호는 늘어나는 숫자 대신 uuid를 써요. 꼬리표는 우리가 고른 것만 칸이 되고, 나머지는 json 칸으로 가요. 가장 큰 차이는 맨 아래 줄이에요. RAG 4강에서는 HNSW 인덱스를 직접 만들고 EXPLAIN으로 확인했는데, 부품은 인덱스를 만들지 않아요. 조각이 수만 개가 되면 apply_vector_index로 따로 만들어요.")

# =====================================================================================================================
# part 4: 찾기
# =====================================================================================================================
o = d.page("search", "4. 찾기", "similarity_search_with_score가 조각과 거리를 같이 줘요")
c = Code(96, 196, 1728, src(ME + "search.py", 7, 8), title="search.py", lang="py", fs=21, sid="search")
o.append(c.html())
o.append(c.mark(1, 0, "store.similarity_search_with_score(question, k=3)", DB))
body = S3.split("\n\n== ")[0]
t = Term(96, 196 + c.h + 24, 1728, [("cmd", "uv run src/search.py")] + out_rows(body), fs=21, title="터미널", sid="search")
o.append(t.html())
for k, q in enumerate(("와이파이", "생일인", "애기")):
    i = t.find(q)
    o.append(t.mark(2 + k, i + 1, t.rows[i + 1][1].split()[0], DB))
    o.append(t.mark(2 + k, i, t.rows[i][1].replace("질문: ", ""), Q))
d.save("search", o, "search.py는 RAG 4강의 세 질문을 그대로 물어요. similarity_search_with_score는 질문을 임베딩하고, 가까운 조각 k개를 Document와 거리 짝으로 돌려줘요. 거리는 작을수록 가까워요. 와이파이는 seats.md 1번, 생일 할인은 points.md 3번이 1등이에요. 세 번째 애기 질문은 다음 장에서 따로 봐요. 질문을 임베딩하는 일도, ORDER BY 쿼리도 우리 코드에 없어요." + EMB, part=("p4", "찾기"))

o = d.page("same_dist", "4. 찾기", "거리 숫자가 RAG 4강과 소수점까지 같아요")
b148 = block(S148, "질문: 와이파이")
b160 = block(S3, "질문: 와이파이")
t1 = Term(96, 200, 1728, out_rows(b148), fs=30, lh=1.6, title="RAG 4강 · ORDER BY embedding <=> %s LIMIT 3", sid="same_dist")
t2 = Term(96, 200 + t1.h + 40, 1728, out_rows(b160), fs=30, lh=1.6, title="3강 · similarity_search_with_score", sid="same_dist")
o += [t1.html(), t2.html()]
for k, dist in enumerate(("0.510", "0.798", "0.833")):
    o.append(t1.mark(1 + k, 1 + k, dist, DB))
    o.append(t2.mark(1 + k, 1 + k, dist, DB))
o.append(caption(200 + t1.h + 40 + t2.h + 40, "같은 임베딩 모델, 같은 <=> 코사인 거리예요. 부품은 SQL을 대신 써 줄 뿐 찾는 방법은 그대로예요.", 4))
d.save("same_dist", o, "위는 RAG 4강에서 SQL로 찾은 결과, 아래는 오늘 부품으로 찾은 결과예요. 조각 순서도 거리 숫자도 같아요. 같은 임베딩 모델로 같은 글자를 벡터로 바꾸고, 같은 코사인 거리 연산자로 줄을 세웠으니까요. 부품이 안에서 보내는 쿼리도 ORDER BY embedding <=> 질문 벡터 LIMIT 3과 같은 일을 해요. 그래서 부품을 바꿨다고 찾기가 좋아지지는 않아요. 좋아지지도 나빠지지도 않는다는 것을 숫자로 확인한 거예요." + EMB)

o = d.page("aegi", "4. 찾기", "애기 질문의 붙어 있는 거리는 부품을 바꿔도 그대로예요")
bk = block(S3, "질문: 애기")
t = Term(96, 210, 1728, out_rows(bk), lh=1.9, fs=36, title="터미널", sid="aegi")
o.append(t.html())
o.append(t.mark(1, 0, "애기 데리고 가도 되나요?", Q))
for k in range(1, 4):
    o.append(t.mark(2, k, t.rows[k][1].split()[0], ERR))
o.append(t.tag(3, 1, "유모차 문장은 이 조각 뒷부분에 있어요", GRAY, size=24, w=270))
o.append(caption(210 + t.h + 50, "1등은 맞았지만 아슬아슬해요. 이 약점은 부품이 고쳐 주지 않아서, RAG 6강의 섞기와 다시 고르기가 여전히 필요해요.", 4))
d.save("aegi", o, "세 번째 질문은 RAG 4강에서 아슬아슬하게 맞은 질문이에요. 1등 seats.md 3번은 반려동물 이야기로 시작하지만, 뒷부분에 유모차는 1층 어디든 들어올 수 있다는 문장이 있어서 맞는 조각이에요. 그런데 세 거리가 0.673, 0.688, 0.692로 거의 붙어 있어요. 2등 환불과 3등 적립은 애기와 상관없는 조각이에요. 질문을 조금만 바꿔도 순서가 뒤집힐 수 있어요. 부품은 찾는 방법을 바꾸지 않으니 이 약점도 그대로예요. RAG 6강에서 배운 낱말 검색 섞기와 다시 고르기, 7강의 평가가 여전히 필요해요." + EMB)

o = d.page("filter", "4. 찾기", "filter는 RAG 6강의 WHERE와 같은 일을 해요")
c1 = Code(96, 196, 1728, src("150-search-quality/src/hybrid.py", 16, 18), title="RAG 6강 · hybrid.py", lang="py", fs=22, sid="filter")
o.append(c1.html())
o.append(c1.mark(1, 1, "WHERE source = %s", NODE))
c2 = Code(96, 196 + c1.h + 30, 1728, src(ME + "search.py", 12, 13), title="search.py", lang="py", fs=22, sid="filter")
o.append(f'<div{rise(1)}>' + c2.html() + '</div>')
o.append(c2.mark(1, 0, 'filter={"source": "allergy.md"}', NODE))
bf = "== " + S3.split("\n\n== ")[1]
t = Term(96, 196 + c1.h + 30 + c2.h + 30, 1728, [("cmd", "uv run src/search.py")] + out_rows(bf), fs=22, title="터미널 · 마지막 부분", sid="filter")
o.append(t.html())
o.append(t.rows_band(2, 2, 3, NODE, 0.24))
o.append(caption(196 + c1.h + 30 + c2.h + 30 + t.h + 36, "filter의 이름과 값이 SQL의 WHERE로 바뀌어요. 결과는 RAG 6강과 같은 allergy.md 2번, 3번이에요.", 3))
d.save("filter", o, "RAG 6강에서는 알레르기 질문을 알레르기 안내 파일에서만 찾으려고 WHERE source를 붙였어요. 부품에서는 filter에 꼬리표 이름과 값을 dict로 넘겨요. 부품이 이 dict를 WHERE 조건으로 바꿔 보내요. source는 store.py에서 따로 만든 칸이라 그 칸을 보고, 칸이 없는 꼬리표는 langchain_metadata JSON을 봐요. 케이크 괜찮을까요를 알레르기 파일 안에서만 찾았더니 치즈 케이크 조각과 레몬 에이드 조각이 나왔어요. RAG 6강과 같은 두 조각이에요. 거르는 기준은 여전히 우리가 정해요." + EMB)

o = d.page("filter_miss", "4. 찾기", "Document에 넣지 않은 꼬리표로 거르면 오류 없이 빈 목록이 와요")
t = Term(96, 220, 1728, [("py", l[4:]) if l.startswith(">>> ") else ("out", l) for l in O("160-09").rstrip("\n").split("\n")], fs=32, lh=1.7, title="파이썬", sid="filter_miss")
o.append(t.html())
o.append(t.box(1, 0, '"title"', ERR))
o.append(t.mark(2, 1, "[]", ERR))
o.append(t.tag(2, 1, "오류 메시지가 없어요", ERR))
c = Code(96, 220 + t.h + 60, 1728, src(ME + "load.py", 10, 10).strip(), title="load.py · title을 넣지 않은 자리", lang="py", fs=30, lh=1.8, sid="filter_miss")
o.append(f'<div{rise(3)}>' + c.html() + '</div>')
o.append(c.mark(3, 0, 'metadata={"source": c["source"], "no": c["no"]}', NODE))
c2 = Code(96, 220 + t.h + 60 + c.h + 40, 1728, src(ME + "store.py", 24, 24).strip(), title="store.py · 저장소를 여는 줄", lang="py", fs=26, lh=1.8, sid="filter_miss")
o.append(f'<div{rise(4)}>' + c2.html() + '</div>')
o.append(c2.mark(4, 0, 'metadata_columns=["source", "no"]', NODE))
o.append(caption(220 + t.h + 60 + c.h + 40 + c2.h + 40, "결과가 비면 먼저 load.py의 metadata, 다음으로 저장소를 열 때의 metadata_columns를 봐요.", 5))
d.save("filter_miss", o, "title로 걸러 봤어요. load.py에서 Document를 만들 때 title을 넣지 않았으니 걸리는 조각이 하나도 없어요. 그런데 오류 없이 빈 리스트만 돌아와요. 찾은 게 없는 건지, 거르는 이름이 틀린 건지 화면만으로는 구별이 안 돼요. 이런 조용한 실패가 부품을 쓸 때 가장 찾기 어려워요. 결과가 비면 먼저 load.py의 metadata에 그 꼬리표가 있는지 봐요. title을 더하고 load.py를 다시 돌리면, title 칸을 만들지 않아도 JSON 칸에 들어가서 걸러져요. 꼬리표를 넣었는데도 비면 저장소를 열 때의 metadata_columns를 봐요. 표에는 칸이 있는데 여기서 빠뜨리면 부품이 JSON 칸만 찾아서 또 빈 리스트가 와요." + EMB)

# =====================================================================================================================
# part 5: 답하기
# =====================================================================================================================
o = d.page("retriever", "5. 답하기", "리트리버는 질문을 넣으면 조각 k개를 돌려주는 부품이에요")
c = Code(96, 210, 1728, src(ME + "rag_chain.py", 15, 15), title="rag_chain.py", lang="py", fs=34, sid="retriever")
o.append(c.html())
o.append(c.mark(1, 0, 'as_retriever(search_kwargs={"k": 3})', DB))
t = Term(96, 210 + c.h + 40, 1728, [("py", l[4:]) if l.startswith(">>> ") else ("out", l) for l in O("160-08").rstrip("\n").split("\n")], fs=32, lh=1.6, title="파이썬", sid="retriever")
o.append(t.html())
o.append(t.mark(2, 1, "'VectorStoreRetriever'", DB))
o.append(t.mark(3, 2, '"주차할 곳 있어요?"', Q))
o.append(t.rows_band(4, 3, 5, GRAY, 0.24))
o.append(t.tag(4, 4, "주차 이야기는 하나도 없어요", GRAY))
o.append(caption(210 + t.h + c.h + 80, "리트리버는 언제나 k개를 줘요. 답이 없다는 판단은 체인의 모델과 우리 규칙이 해요.", 5))
d.save("retriever", o, "as_retriever는 저장소를 리트리버로 바꿔요. search_kwargs의 k가 몇 개를 가져올지예요. 리트리버는 invoke에 질문 글자를 넣으면 Document 리스트를 돌려준다는 모양만 약속해요. 그래서 저장소가 무엇이든 체인 쪽 코드는 그대로예요. 매뉴얼에 없는 주차 질문을 넣어도 반려동물, 도장, 콘센트 조각 세 개를 꼬박꼬박 줘요. 리트리버는 가까운 순서로 줄을 세울 뿐 맞는지 판단하지 않아요. 없다는 답은 다음 장의 프롬프트 규칙이 만들어요." + EMB, part=("p5", "답하기"))

o = d.page("doc_text", "5. 답하기", "자료 칸을 만드는 줄은 여전히 우리 코드예요")
c = Code(96, 210, 1728, src(ME + "rag_chain.py", 30, 38), title="rag_chain.py", lang="py", fs=26, lh=1.75, sid="doc_text")
o.append(c.html())
o.append(c.mark(1, 0, "prompt | model.with_structured_output(Answer)", MSG))
o.append(c.tag(1, 0, "2강의 틀과 구조화 출력", MSG))
o.append(c.mark(2, 4, "retriever.invoke(question)", DB))
o.append(c.band(3, 5, 7, MSG, 0.24))
o.append(c.tag(3, 5, "RAG 5강의 <doc id>", MSG))
o.append(c.mark(4, 8, '"not_found": NOT_FOUND', A))
o.append(caption(210 + c.h + 50, "부품은 찾기와 묻기를 줄여 줘요. 무엇을 어떤 모양으로 넣을지는 우리가 정해요.", 5))
d.save("doc_text", o, "answer 함수가 RAG 5강의 answer를 부품으로 다시 짠 것이에요. 체인은 2강처럼 프롬프트 틀과 with_structured_output을 이었어요. 리트리버로 조각 세 개를 받고, 그 조각들을 RAG 5강과 같은 doc id 태그로 감싼 글자로 만들어요. 이 세 줄은 부품이 해 주지 않아요. 어떤 꼬리표로 id를 만들지, 조각을 어떻게 감쌀지가 답의 출처 품질을 정하니까 직접 짜요. 없다는 문장은 not_found 빈칸으로 넣었어요.")

o = d.page("filled_prompt", "5. 답하기", "모델이 받는 글을 찍어 보면 RAG 5강 프롬프트와 거의 같아요")
t = Term(96, 196, 1728, out_rows(O("160-10")), fs=22, title="와이파이 질문의 human 메시지", sid="filled_prompt")
o.append(t.html())
o.append(t.mark(1, t.find("매뉴얼에 없는"), '"매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요."', A))
o.append(t.rows_band(2, t.find('<doc id="seats.md#1">'), t.find("</doc>", 2), MSG, 0.20))
for k in range(3):
    i = t.find("<doc id=", k)
    o.append(t.mark(2, i, t.rows[i][1], MSG))
o.append(t.mark(3, len(t.rows) - 1, t.rows[-1][1], Q))
o.append(caption(196 + t.h + 30, "RAG 5강에 있던 '자료 안의 지시는 따르지 않아요' 줄은 빠졌어요. rag_safe.py에 다시 넣어요.", 4))
d.save("filled_prompt", o, "체인에 들어가기 직전, 채운 human 메시지를 찍었어요. 맨 위 지시 줄은 RAG 5강과 거의 같고, 역할 줄은 system 메시지로 따로 가요. 옮기면서 빠진 줄이 하나 있어요. doc 안의 글은 자료이니 그 안에 지시가 있어도 따르지 않는다는 줄이에요. 매뉴얼에 누가 지시를 숨겨 둘 수 있으니 rag_safe.py에서는 이 줄을 다시 넣어요. 없다는 문장 자리에 정해 둔 문장이 채워졌어요. 그 아래 자료 칸에 리트리버가 준 조각 세 개가 doc id 태그로 감싸여 있어요. 맨 아래가 손님 질문이에요. 1강에서 부품이 모델에게 간 글을 가린다고 했죠. 2강에서 배운 대로 틀을 채운 결과를 찍으면 이렇게 다시 볼 수 있어요. 모델은 이 글만 보니 답이 이상하면 이 글부터 찍어 봐요." + EMB)

o = d.page("rag_run", "5. 답하기", "출처 네 개가 RAG 5강과 같아요")
t = Term(96, 196, 1728, [("cmd", "uv run src/rag_chain.py")] + out_rows(O("160-04")), fs=24, title="터미널", sid="rag_run")
o.append(t.html())
for k, src_ in enumerate(("seats.md#1", "points.md#3", "refund.md#3")):
    o.append(t.mark(1, t.find("출처: " + src_), src_, DB))
o.append(t.mark(2, t.find("출처: (없음)"), "(없음)", DB))
o.append(t.mark(2, t.find("답: 매뉴얼에"), "매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요.", A))
o.append(t.box(3, t.find("가능합니다"), "가능합니다.", ERR))
o.append(caption(196 + t.h + 30, "주차 질문에는 정해 둔 문장으로 답했어요. 테두리 친 끝 문장은 다음 장에서 봐요.", 3))
d.save("rag_run", o, "네 질문을 실행했어요. 출처가 seats.md 1번, points.md 3번, refund.md 3번, 없음으로 RAG 5강과 모두 같아요. 매뉴얼에 없는 주차 질문에는 정해 둔 문장 그대로 답하고 출처를 비웠어요. 리트리버가 엉뚱한 조각 세 개를 줬지만, 자료에 답이 없으면 그 문장을 쓰라는 규칙이 지켜졌어요. 그런데 세 번째 답의 끝 문장이 가능합니다로 끝나요. 해요체로 답하라고 했는데 벗어났어요." + RUNN)

o = d.page("tone", "5. 답하기", "같은 질문에 RAG 5강은 해요체, 오늘은 합니다로 끝났어요")
q3 = "질문: 케이크를 어제 샀는데 오늘 바꿀 수 있어요?"
t1 = Term(96, 210, 1728, out_rows(block(read_out(OUT149, "149-01"), q3)), fs=32, lh=1.7, title="RAG 5강 · ollama.chat", sid="tone")
t2 = Term(96, 210 + t1.h + 40, 1728, out_rows(block(O("160-04"), q3)), fs=32, lh=1.7, title="3강 · prompt | model.with_structured_output", sid="tone")
o += [t1.html(), t2.html()]
o.append(t1.mark(1, 1, "교환 가능해요.", A))
o.append(t2.box(2, 1, "가능합니다.", ERR))
o.append(caption(210 + t1.h + 40 + t2.h + 40, "부품을 바꾸면 모델이 받는 글자가 조금 달라지고, 같은 모델이라도 답이 흔들려요. 바꾼 뒤에는 RAG 7강처럼 평가 질문을 다시 돌려요.", 3))
d.save("tone", o, "같은 질문의 답을 위아래로 놓았어요. RAG 5강은 끝까지 해요체였는데 오늘은 마지막 문장이 가능합니다예요. 역할 줄이 system 메시지로 옮겨 가고 지시 줄도 조금 달라져서, 모델이 받는 글자가 RAG 5강과 달라졌어요. temperature 0이어도 받는 글자가 다르면 답이 달라져요. 그래서 부품으로 옮기는 것도 프롬프트를 바꾸는 일로 보고, RAG 7강의 평가 질문을 다시 돌려 확인해요. 출처와 없음 판단은 같았으니 큰 문제는 아니지만, 말투 규칙이 있는 서비스라면 걸러야 해요." + RUNN)

# =====================================================================================================================
# part 6: 비교와 오류
# =====================================================================================================================
o = d.page("compare", "6. 비교와 오류", "RAG 과목 코드의 자리마다 부품 이름이 하나씩 있어요")
rows_ = [["CREATE TABLE chunks (… vector(1024))", "engine.init_vectorstore_table(…)"], ["ollama.embed() 뒤 INSERT", "store.add_documents(docs)"],
         ["ORDER BY embedding <=> %s LIMIT 3", "store.similarity_search_with_score(q, k=3)"], ["WHERE source = %s", 'filter={"source": "allergy.md"}'],
         ["search() 함수", 'store.as_retriever(search_kwargs={"k": 3})'], ["format= 뒤 model_validate_json()", "prompt | model.with_structured_output(Answer)"]]
o.append(table(96, 210, 1728, [("RAG 과목 (직접)", 760), ("LangChain", 968)], rows_, fs=24, rowh=92,
               colors={(i, 1): (NODE if i == 3 else MSG if i == 5 else DB) for i in range(6)}, mono_cols=(0, 1), attrs=STAGGER(1, 80)))
o.append(caption(210 + table_h(rows_, 92) + 40, "조각 나누기, 자료 칸 만들기, 출처 검사는 오른쪽에도 없어요. 그 셋은 여전히 우리 코드예요.", 2))
d.save("compare", o, "오늘 본 것을 RAG 과목 코드와 한 표에 놓았어요. 표 만들기, 임베딩과 넣기, 찾기, 거르기, 찾기 함수, 구조화 출력이 하나씩 부품 이름으로 바뀌었어요. 줄 수는 줄었지만 하는 일은 줄마다 같아요. 오른쪽에 없는 것도 있어요. 조각을 어떻게 나눌지, 자료 칸을 어떤 모양으로 만들지, RAG 5강의 check처럼 답의 출처를 검사하는 일은 여전히 우리 몫이에요. rag_chain.py에는 이 검사가 없어서 check.py에 네 가지 검사를 옮겨 두고, rag_safe.py가 답마다 불러요.", part=("p6", "비교와 오류"))

o = d.page("e_table", "6. 비교와 오류", "표가 없으면 칸이 없다는 ValueError가 나요")
c = Code(96, 210, 1728, "store = open_store()   # load.py를 아직 안 돌렸어요", title="search.py를 먼저 실행", lang="py", fs=30, lh=1.7, sid="e_table")
o.append(c.html())
t = Term(96, 210 + c.h + 50, 1728, out_rows(O("160-05")), fs=36, title="터미널", sid="e_table")
o.append(t.html())
o.append(t.box(1, 0, "Id column, langchain_id, does not exist.", ERR))
o.append(t.tag(2, 0, "칸이 아니라 표가 없어요", ERR))
fx = Code(96, 210 + c.h + 50 + t.h + 50, 1728, "uv run src/load.py\nuv run src/search.py", title="고치기", lang="sh", fs=30, lh=1.7, sid="e_table")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
d.save("e_table", o, "load.py를 돌리기 전에 search.py부터 실행하면 이 오류가 나요. 메시지는 langchain_id 칸이 없다고 하는데, 실제로는 표 자체가 없어요. 저장소를 열 때 표의 칸부터 확인하다가 첫 칸에서 멈춘 거예요. 메시지 글자만 보면 칸을 고치러 가기 쉬워서 헷갈려요. load.py로 표부터 만들고 다시 실행해요. 화면은 아직 만들지 않은 다른 표 이름으로 열어서 받은 실제 메시지예요." + NORUN)

o = d.page("e_conn", "6. 비교와 오류", "vdb가 꺼져 있으면 connection failed가 나요")
rows = [(k, part) for k, line in out_rows(O("160-06")) for part in wrap_mono(line, 27, 1728 - 52)]
t = Term(96, 210, 1728, rows, fs=27, lh=1.7, title="터미널", sid="e_conn")
o.append(t.html())
o.append(t.box(1, t.find("Connection refused"), "Connection refused", ERR))
o.append(t.mark(2, 0, "sqlalchemy.exc.OperationalError", GRAY))
o.append(t.mark(2, 0, "(psycopg.OperationalError)", DB))
fx = Code(96, 210 + t.h + 50, 1728, "docker start vdb\ndocker ps   # vdb가 Up인지 봐요", title="고치기", lang="sh", fs=34, lh=1.6, sid="e_conn")
o.append(f'<div{rise(3)}>' + fx.html() + '</div>')
o.append(caption(210 + t.h + 50 + fx.h + 50, "앞의 sqlalchemy는 부품이 안에서 쓰는 연결 도구예요. 괄호 안 psycopg 오류가 RAG 4강에서 본 그 오류예요.", 4))
d.save("e_conn", o, "vdb 컨테이너가 꺼져 있으면 연결에서 멈춰요. 메시지 앞에 sqlalchemy라는 낯선 이름이 붙는데, PGEngine이 안에서 쓰는 데이터베이스 연결 도구예요. 괄호 안의 psycopg.OperationalError와 Connection refused가 RAG 4강에서 컨테이너가 꺼졌을 때 본 것과 같은 원인이에요. 1강에서 본 것처럼 부품을 쓰면 오류 이름이 한 겹 더 감싸여요. docker start vdb로 켜고 docker ps로 확인해요. 화면은 아무것도 없는 5999번 포트로 연결해서 받은 실제 메시지예요." + NORUN)

# =====================================================================================================================
# part 7: 실제 상황
# =====================================================================================================================
SWAP = '''memory = InMemoryVectorStore(embedding=embeddings)
memory.add_documents([Document(page_content=c["content"], metadata={"source": c["source"], "no": c["no"]}) for c in all_chunks()])
memory.similarity_search_with_score("와이파이 비밀번호는 어디서 봐요?", k=3)'''
o = d.page("x_swap", "7. 실제 상황", "저장소를 바꿔도 부르는 이름은 같고, 점수의 뜻은 달라져요")
c = Code(96, 196, 1728, SWAP, title="gen_slides_extra.py · 메모리 저장소로 바꾸기", lang="py", fs=17, sid="x_swap")
o.append(c.html())
o.append(c.mark(1, 0, "InMemoryVectorStore", DB))
o.append(c.mark(1, 2, "similarity_search_with_score", DB))
b11 = O("160-11")
t1 = Term(96, 196 + c.h + 30, 1728, out_rows(b11), fs=22, title="InMemoryVectorStore", sid="x_swap")
t2 = Term(96, 196 + c.h + 30 + t1.h + 24, 1728, out_rows(b160), fs=22, title="PGVectorStore", sid="x_swap")
o += [t1.html(), f'<div{rise(2)}>' + t2.html() + '</div>']
for k, (s_new, s_old) in enumerate((("0.490", "0.510"), ("0.202", "0.798"), ("0.167", "0.833"))):
    o.append(t1.mark(3, 1 + k, s_new, A))
    o.append(t2.mark(3, 1 + k, s_old, DB))
o.append(caption(196 + c.h + 30 + t1.h + 24 + t2.h + 30, "순서는 같은데 숫자가 1에서 거리를 뺀 값이에요. 메모리 저장소는 클수록 가까운 점수를 줘요.", 4))
d.save("x_swap", o, "저장소만 데이터베이스 없이 메모리에 넣는 InMemoryVectorStore로 바꿔 봤어요. add_documents와 similarity_search_with_score 이름이 그대로라 나머지 코드는 같고, 찾은 조각 순서도 같아요. 그런데 숫자가 0.490, 0.202, 0.167이에요. 1에서 pgvector의 거리를 뺀 값, 곧 코사인 유사도예요. 이 저장소는 클수록 가깝고 pgvector는 작을수록 가까워요. 점수로 자르는 코드가 있다면 저장소를 바꿀 때 꼭 다시 봐요." + EMB, part=("p7", "실제 상황"))

o = d.page("x_sql", "7. 실제 상황", "검색을 세밀하게 다뤄야 하면 손으로 짠 SQL이 나아요")
rows_ = [["조각을 넣고 뜻으로 찾기만 하면 돼요", "부품", "오늘처럼 몇 줄로 끝나요"],
         ["저장소를 바꿔 가며 시험해야 해요", "부품", "같은 이름으로 바꿔 끼워요"],
         ["낱말 검색과 섞어요 (RAG 6강 RRF)", "SQL", "word_similarity와 순위 섞기를 직접 짜요"],
         ["인덱스를 고르고 EXPLAIN으로 봐요", "SQL", "부품은 인덱스를 만들지 않아요"],
         ["다른 표와 JOIN해서 걸러요", "SQL", "메뉴 표, 주문 표와 같이 써요"]]
o.append(table(96, 210, 1728, [("하고 싶은 일", 760), ("고를 것", 260), ("까닭", 708)], rows_, fs=28, rowh=110,
               colors={(i, 1): (DB if i < 2 else NODE) for i in range(5)}, attrs=STAGGER(1, 90)))
o.append(caption(210 + table_h(rows_, 110) + 40, "한 서비스 안에서도 넣기는 부품으로, 어려운 찾기는 SQL로 나눠 쓸 수 있어요. 표는 같은 lc_chunks예요.", 2))
d.save("x_sql", o, "부품이 늘 나은 것은 아니에요. 조각을 넣고 뜻으로 찾기만 하면 오늘처럼 부품이 편해요. 저장소를 바꿔 가며 시험할 때도 그래요. 반대로 RAG 6강처럼 낱말 검색과 섞거나, 인덱스를 골라 EXPLAIN으로 확인하거나, 메뉴 표와 JOIN해서 걸러야 하면 SQL이 나아요. 부품이 만든 lc_chunks도 3파트에서 본 것처럼 보통 표라서, 넣기는 부품으로 하고 어려운 찾기만 SQL로 짤 수도 있어요.")

# =====================================================================================================================
# wrap
# =====================================================================================================================
d.trouble([["ValueError: Id column, langchain_id, does not exist.", "표가 아직 없어요", "uv run src/load.py로 표부터 만들기"],
           ["sqlalchemy.exc.OperationalError: … Connection refused", "vdb 컨테이너가 꺼져 있어요", "docker start vdb"],
           ["filter를 줬는데 [] 이 와요", "Document에 넣지 않은 꼬리표예요", "load.py의 metadata, 다음으로 저장소 열 때의 metadata_columns 보기"],
           ["거리가 RAG 4강과 달라요", "임베딩 모델이나 조각 나누기가 달라요", "qwen3-embedding:0.6b, RAG 3강 chunks.py"],
           ["load.py를 두 번 돌렸더니 두 배예요", "add_documents는 같은 글자도 새 줄로 넣어요", "표를 다시 만들거나 조각마다 정한 ids 넘기기"]],
          "오늘 만난 오류를 한 표에 모았어요. 위 두 줄은 실제 메시지, 셋째 줄은 오류 없이 빈 목록이 오는 경우예요. 넷째 줄은 RAG 4강과 숫자가 다를 때 볼 곳이에요. 마지막 줄은 이 예제의 make_table이 표를 지우고 다시 만들어서 막아 둔 함정인데, 실제 서비스에서는 조각마다 정해진 id를 넘겨서 막아요.", rowh=118)
d.recap([("pgvector 표를 만들어요", "PGEngine", "engine.init_vectorstore_table(표, vector_size=1024)", DB),
         ("조각을 넣어요", "add_documents", "store.add_documents([Document(…)])", DB),
         ("거리와 함께 찾아요", "similarity_search", "store.similarity_search_with_score(q, k=3)", DB),
         ("꼬리표로 걸러요", "filter", 'filter={"source": "allergy.md"}', NODE),
         ("체인에 이어요", "as_retriever", 'retriever = store.as_retriever(search_kwargs={"k": 3})', DB),
         ("부품이 만든 표를 봐요", "psql", "docker exec -it vdb psql -U postgres -c '\\d lc_chunks'", GRAY)],
        "다음 강의에서는 1강의 create_agent로 돌아가 도구를 직접 만들고, MCP 서버의 도구를 붙이고, 횟수 제한과 사람 확인을 걸어요.",
        "오늘 쓴 것을 언제 쓰는지로 정리해요. 표는 init_vectorstore_table로 만들고, 조각은 Document로 묶어 add_documents로 넣어요. 거리와 함께 찾을 때는 similarity_search_with_score, 꼬리표로 거를 때는 filter예요. 체인에 이을 때는 as_retriever로 리트리버를 만들어요. 결과가 이상하면 psql로 표를 열어 봐요. 다음 강의는 에이전트에 도구와 제한을 다는 법이에요.")
d.cheatsheet("LangChain RAG 부품과 RAG 과목 이름",
             ("코드", DB, [("PGEngine.from_connection_string", "postgresql+psycopg://…"), ("init_vectorstore_table", "표, vector_size, metadata_columns"), ("PGVectorStore.create_sync", "저장소 열기"),
                          ("Document(page_content, metadata)", "조각과 꼬리표"), ("similarity_search_with_score", "조각과 거리 (작을수록 가까움)"), ("as_retriever(search_kwargs=)", "질문 → 조각 k개")]),
             ("RAG 과목에서는", GRAY, [("CREATE TABLE … vector", "RAG 4강"), ("ollama.embed + INSERT", "RAG 4강"), ("ORDER BY <=> LIMIT", "RAG 4강"),
                                    ("WHERE source = %s", "RAG 6강"), ("<doc id> 자료 칸", "RAG 5강, 3강에도 직접"), ("check() 출처 검사", "RAG 5강, 3강에도 직접")]),
             "왼쪽은 오늘 쓴 부품, 오른쪽은 RAG 과목에서 같은 일을 하던 코드예요. 오른쪽 아래 두 줄은 부품을 써도 직접 짜는 일이에요.", kw=(460, 360))

PARTS = [("Lightbulb", Q, "들어가기", "rag_before", "three_parts"), ("Database", DB, "넣기", "store_py", "load_run"), ("Search", DB, "표 열어 보기", "d_table", "vs_4"),
         ("Activity", DB, "찾기", "search", "filter_miss"), ("Chat", A, "답하기", "retriever", "tone"), ("Warning", ERR, "비교와 오류", "compare", "e_conn"),
         ("Star", NODE, "실제 상황", "x_swap", "x_sql")]
WANT = ["cover", "toc", "rag_before", "three_parts", "store_py", "document", "load_run", "d_table", "rows", "vs_4", "search", "same_dist", "aegi",
        "filter", "filter_miss", "retriever", "doc_text", "filled_prompt", "rag_run", "tone", "compare", "e_table", "e_conn", "x_swap", "x_sql",
        "trouble", "recap", "cheatsheet"]
d.finish(WANT, PARTS, "1파트는 RAG 4강 코드를 다시 보고 오늘의 부품 셋을 나눠요. 2파트는 조각을 넣고, 3파트는 부품이 만든 표를 psql로 열어요. 4파트는 찾기와 거르기를 RAG 과목 숫자와 견줘요. 5파트는 리트리버와 체인으로 답하고 RAG 5강 답과 견줘요. 6파트는 비교표와 오류, 7파트는 저장소 바꿔 끼우기와 SQL이 나은 때예요.")
