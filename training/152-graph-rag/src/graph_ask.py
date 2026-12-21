from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "cafe12345")

QUERIES = {
    "우유가 들어가거나 섞일 수 있는 메뉴": """
        MATCH (m:Menu)-[r:CONTAINS|MAY_CONTAIN]->(:Ingredient {name: '우유'})
        RETURN m.name AS menu, type(r) AS relation, r.source AS source
        ORDER BY relation, menu""",
    "우유 대신 바꿀 수 있는 메뉴": """
        MATCH (alt:Ingredient)<-[s:CAN_SWAP]-(m:Menu)-[:CONTAINS]->(:Ingredient {name: '우유'})
        RETURN m.name AS menu, alt.name AS swap, s.source AS source""",
    "밀과 달걀이 모두 들어간 메뉴": """
        MATCH (:Ingredient {name: '밀'})<-[:CONTAINS]-(m:Menu)-[:CONTAINS]->(:Ingredient {name: '달걀'})
        RETURN m.name AS menu""",
}

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    for title, cypher in QUERIES.items():
        records, summary, keys = driver.execute_query(cypher)
        print("==", title, "==")
        for record in records:
            print(" ", dict(record))
        print()
