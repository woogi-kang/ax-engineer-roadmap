from typing import Literal

import ollama
import psycopg
from neo4j import GraphDatabase
from pgvector.psycopg import register_vector
from pydantic import BaseModel

from rag import MODEL, NOT_FOUND, answer
from search import DSN

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "shop12345")
NAMES = {"CONTAINS": "들어감", "MAY_CONTAIN": "묻을 수 있음", "CAN_SWAP": "바꿀 수 있음"}

QUESTIONS = [
    "니켈 알레르기가 있어요. 조심해야 할 상품을 모두 알려 주세요.",
    "송진 알레르기가 있어요. 조심해야 할 상품을 모두 알려 주세요.",
    "양모 알레르기가 있어요. 조심해야 할 상품을 모두 알려 주세요.",
]
GUIDE = "매뉴얼에 적힌 상품만 알려 드려요. 다른 상품은 고객센터에 확인해 주세요."


class Pick(BaseModel):
    material: Literal["니켈", "플라스틱 링", "천연고무", "향료", "송진", "없음"]


def pick_material(question: str) -> str:
    """질문이 묻는 소재를 그래프에 있는 이름 가운데 하나로 골라요."""
    prompt = f"""[지시]
고객이 묻는 소재가 [소재]에 있으면 그 이름을, 없으면 없음을 골라요. 비슷한 소재로 바꿔 고르지 않아요.

[소재]
니켈, 플라스틱 링, 천연고무, 향료, 송진

[질문]
{question}"""
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        format=Pick.model_json_schema(),
        options={"temperature": 0, "seed": 7},
    )
    return Pick.model_validate_json(response.message.content).material


def graph_facts(material: str) -> list[str]:
    """그 소재와 이어진 상품을 찾고, 대신 쓸 소재까지 따라가 사실 문장으로 적어요."""
    cypher = """
        MATCH (m:Product)-[r]->(:Material {name: $material})
        OPTIONAL MATCH (m)-[s:CAN_SWAP]->(alt:Material)
        RETURN m.name AS product, type(r) AS relation, r.source AS source,
               alt.name AS swap, s.source AS swap_source
        ORDER BY product"""
    lines = []
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        records, summary, keys = driver.execute_query(cypher, material=material)
    for record in records:
        lines.append(f"{record['product']} -[{NAMES[record['relation']]}]-> {material} ({record['source']})")
        if record["swap"]:
            lines.append(f"{record['product']} -[바꿀 수 있음]-> {record['swap']} ({record['swap_source']})")
    return lines


def graph_answer(question: str, facts: list[str]) -> str:
    """꺼낸 사실로 답하게 하고, 매뉴얼에 적힌 상품만 말했다는 안내를 코드로 붙여요."""
    lines = "\n".join(facts)
    prompt = f"""[지시]
아래 [사실]만 보고 고객 질문에 해요체로 답해요. 상품을 빠짐없이 말하고, 바꿀 수 있는 방법이 있으면 함께 알려 줘요.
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
    """같은 질문을 벡터 RAG와 그래프 RAG로 답해 나란히 출력해요."""
    print("질문:", question)
    print()
    result, problems = answer(conn, question)
    print("== 벡터 RAG (5강) ==")
    print(result.answer)
    print("출처:", ", ".join(result.sources))
    print()

    material = pick_material(question)
    print("고른 소재:", material)
    if material == "없음" or material not in question:  # 고객이 말하지 않은 소재로 바꿔 고르면 묻지 않아요
        print(NOT_FOUND)
        return
    facts = graph_facts(material)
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
