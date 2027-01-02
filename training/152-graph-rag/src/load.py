from neo4j import GraphDatabase

from chunks import MANUAL, split_paragraphs
from extract import extract

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "shop12345")
REL = {"들어감": "CONTAINS", "묻을 수 있음": "MAY_CONTAIN", "바꿀 수 있음": "CAN_SWAP"}

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    driver.execute_query("MATCH (n) DETACH DELETE n")
    count = 0
    for chunk in split_paragraphs(MANUAL / "allergy.md"):
        source = f"{chunk['source']}#{chunk['no']}"
        for fact in extract(chunk["content"]):
            # 관계 이름은 Cypher의 $값으로 넘길 수 없어서, 정해 둔 세 가지 중에서 골라 넣어요.
            driver.execute_query(
                f"""MERGE (m:Product {{name: $product}})
                    MERGE (i:Material {{name: $material}})
                    MERGE (m)-[r:{REL[fact.relation]}]->(i)
                    SET r.source = $source""",
                product=fact.product, material=fact.material, source=source,
            )
            count += 1
    records, summary, keys = driver.execute_query(
        "MATCH (m:Product) RETURN count(m) AS products"
    )
    print("넣은 사실:", count, "/ 상품 수:", records[0]["products"])
