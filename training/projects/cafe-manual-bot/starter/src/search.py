import psycopg

DSN = "postgresql://postgres:cafe1234@localhost:5432/manual_bot"
COMMON = 5    # 조각 이만큼 이상에 들어 있는 낱말은 흔한 낱말로 봐요
CUT = 0.3     # word_similarity()가 이보다 큰 조각만 가져와요


def split_words(question: str) -> list[str]:
    """질문에서 물음표를 빼고 띄어쓰기로 나눠요."""
    return question.replace("?", "").split()


def all_rows(conn) -> list[tuple]:
    """저장한 조각을 모두 (id, source, no, content)로 가져와요."""
    return conn.execute("SELECT id, source, no, content FROM chunks ORDER BY id").fetchall()


def pick_words(question: str, rows: list[tuple]) -> list[str]:
    """질문 낱말 가운데 흔한 낱말을 빼요. "있어요"처럼 여러 조각에 든 말은 찾는 데 도움이 안 돼요."""
    picked = []
    # 6단계: split_words(question)의 낱말마다 그 낱말이 든 조각을 세고, COMMON보다 적을 때만 담아요
    return picked


def word_search(conn, question: str, k: int = 3) -> list[tuple]:
    """낱말로 찾기. 질문 낱말이 많이 든 조각부터 k개를 가져와요. 하나도 없는 조각은 빼요."""
    rows = all_rows(conn)
    words = split_words(question)
    scored = []
    # 3단계: 조각마다 든 낱말 수를 세어 (낱말 수, row)로 담고, 많은 순서로 세워 row만 k개 돌려줘요
    return []


# 받은 그대로 써요. 7단계에서 불러요.
def rrf(*result_lists: list[tuple], k: int = 60) -> list[tuple]:
    """RAG 6강과 같아요. 검색 결과 여러 개를 순위로 섞어요. 앞에 있을수록 점수가 커요."""
    scores = {}
    rows = {}
    for results in result_lists:
        for rank, row in enumerate(results, start=1):
            chunk_id = row[0]
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)
            rows[chunk_id] = row
    order = sorted(scores, key=lambda chunk_id: scores[chunk_id], reverse=True)
    return [rows[chunk_id] for chunk_id in order]


def keyword_search(conn, question: str, k: int = 3) -> list[tuple]:
    """글자로 찾기. word_similarity()가 CUT보다 큰 조각을 비슷한 순서로 가져와요."""
    # 7단계: 먼저 질문을 통째로 넣어 찾아 보고, 낱말마다 찾아 섞는 모양으로 고쳐요
    return []


if __name__ == "__main__":
    questions = ["수업에 빠지면 어떻게 해요?", "택배비는 얼마예요?", "주차할 곳 있어요?"]
    with psycopg.connect(DSN) as conn:
        for label, find in [("낱말로 찾기", word_search)]:
            print(f"== {label} ==")
            for question in questions:
                print("질문:", question)
                for chunk_id, source, no, content in find(conn, question):
                    print(f"  {source}#{no}  {content[:30]!r}")
