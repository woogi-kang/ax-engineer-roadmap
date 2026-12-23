from typing import Literal

import ollama
import psycopg
from neo4j import GraphDatabase
from pgvector.psycopg import register_vector
from pydantic import BaseModel

from rag import MODEL, NOT_FOUND, answer
from search import DSN

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "cafe12345")
NAMES = {"CONTAINS": "들어감", "MAY_CONTAIN": "섞일 수 있음", "CAN_SWAP": "바꿀 수 있음"}

QUESTIONS = [
    "우유 알레르기가 있어요. 조심해야 할 메뉴를 모두 알려 주세요.",
    "견과류 알레르기가 있어요. 조심해야 할 메뉴를 모두 알려 주세요.",
    "새우 알레르기가 있어요. 조심해야 할 메뉴를 모두 알려 주세요.",
]
GUIDE = "매뉴얼에 적힌 메뉴만 알려 드려요. 다른 메뉴는 직원에게 확인해 주세요."


class Pick(BaseModel):
    ingredient: Literal["우유", "귀리 음료", "밀", "달걀", "견과류", "없음"]


def pick_ingredient(question: str) -> str:
    """질문이 묻는 재료를 그래프에 있는 이름 가운데 하나로 골라요."""
    prompt = f"""[지시]
손님이 묻는 재료가 [재료]에 있으면 그 이름을, 없으면 없음을 골라요. 비슷한 재료로 바꿔 고르지 않아요.

[재료]
우유, 귀리 음료, 밀, 달걀, 견과류

[질문]
{question}"""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        format=Pick.model_json_schema(),
        options={"temperature": 0, "seed": 7},
    )
    return Pick.model_validate_json(response.message.content).ingredient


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
    """꺼낸 사실로 답하게 하고, 매뉴얼에 적힌 메뉴만 말했다는 안내를 코드로 붙여요."""
    lines = "\n".join(facts)
    prompt = f"""[지시]
아래 [사실]만 보고 손님 질문에 해요체로 답해요. 메뉴를 빠짐없이 말하고, 바꿀 수 있는 방법이 있으면 함께 알려 줘요.
[사실]에 없는 말(안전하다, 괜찮다 같은 판단)은 쓰지 않아요. 표나 꾸밈 없이 세 문장 안으로 써요.

[사실]
{lines}

[질문]
{question}"""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content.strip() + "\n" + GUIDE


def compare(conn, question: str) -> None:
    """같은 질문을 벡터 RAG와 그래프 RAG로 답해 나란히 찍어요."""
    print("질문:", question)
    print()
    result, problems = answer(conn, question)
    print("== 벡터 RAG (5강) ==")
    print(result.answer)
    print("출처:", ", ".join(result.sources))
    print()

    ingredient = pick_ingredient(question)
    print("고른 재료:", ingredient)
    if ingredient == "없음" or ingredient not in question:  # 손님이 말하지 않은 재료로 바꿔 고르면 묻지 않아요
        print(NOT_FOUND)
        return
    facts = graph_facts(ingredient)
    print("== 그래프에서 꺼낸 사실 ==")
    for line in facts:
        print(" ", line)
    print()
    print("== 그래프 RAG ==")
    print(graph_answer(question, facts))


if __name__ == "__main__":
    with psycopg.connect(DSN) as conn:
        register_vector(conn)
        for question in QUESTIONS:
            compare(conn, question)
            print()
