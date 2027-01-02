from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "shop12345")

QUERIES = {
    "니켈이 들어가거나 묻을 수 있는 상품": """
        MATCH (m:Product)-[r:CONTAINS|MAY_CONTAIN]->(:Material {name: '니켈'})
        RETURN m.name AS product, type(r) AS relation, r.source AS source
        ORDER BY relation, product""",
    "니켈 대신 바꿀 수 있는 상품": """
        MATCH (alt:Material)<-[s:CAN_SWAP]-(m:Product)-[:CONTAINS]->(:Material {name: '니켈'})
        RETURN m.name AS product, alt.name AS swap, s.source AS source""",
    "천연고무와 향료가 모두 들어간 상품": """
        MATCH (:Material {name: '천연고무'})<-[:CONTAINS]-(m:Product)-[:CONTAINS]->(:Material {name: '향료'})
        RETURN m.name AS product""",
}

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    for title, cypher in QUERIES.items():
        records, summary, keys = driver.execute_query(cypher)
        print("==", title, "==")
        for record in records:
            print(" ", dict(record))
        print()
