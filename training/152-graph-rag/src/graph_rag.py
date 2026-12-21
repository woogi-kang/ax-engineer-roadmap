import ollama
import psycopg
from neo4j import GraphDatabase
from pgvector.psycopg import register_vector

from rag import MODEL, answer
from search import DSN

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "cafe12345")
NAMES = {"CONTAINS": "들어감", "MAY_CONTAIN": "섞일 수 있음", "CAN_SWAP": "바꿀 수 있음"}

QUESTION = "우유 알레르기가 있어요. 조심해야 할 메뉴를 모두 알려 주세요."


def graph_facts(ingredient: str) -> list[str]:
    """그 재료와 이어진 메뉴를 한 칸 건너까지 따라가 사실 문장으로 돌려줘요."""
    cypher = """
        MATCH (m:Menu)-[r]->(:Ingredient {name: $ingredient})
        OPTIONAL MATCH (m)-[s:CAN_SWAP]->(alt:Ingredient)
        RETURN m.name AS menu, type(r) AS relation, r.source AS source,
               alt.name AS swap, s.source AS swap_source
        ORDER BY menu"""
    lines = []
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        records, summary, keys = driver.execute_query(cypher, ingredient=ingredient)
    for record in records:
        lines.append(f"{record['menu']} -[{NAMES[record['relation']]}]-> {ingredient} ({record['source']})")
        if record["swap"]:
            lines.append(f"{record['menu']} -[바꿀 수 있음]-> {record['swap']} ({record['swap_source']})")
    return lines


def graph_answer(question: str, facts: list[str]) -> str:
    prompt = f"""[지시]
아래 [사실]만 보고 손님 질문에 해요체로 답해요. 메뉴를 빠짐없이 말하고, 바꿀 수 있는 방법이 있으면 함께 알려 줘요.
[사실]에 없는 말(안전하다, 괜찮다 같은 판단)은 쓰지 않아요. 표나 꾸밈 없이 세 문장 안으로 써요.

[사실]
{chr(10).join(facts)}

[질문]
{question}"""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content.strip()


if __name__ == "__main__":
    print("질문:", QUESTION)
    print()

    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        result, problems = answer(conn, QUESTION)
    print("== 벡터 RAG (5강) ==")
    print(result.answer)
    print("출처:", ", ".join(result.sources))
    print()

    facts = graph_facts("우유")
    print("== 그래프에서 꺼낸 사실 ==")
    for line in facts:
        print(" ", line)
    print()
    print("== 그래프 RAG ==")
    print(graph_answer(QUESTION, facts))
