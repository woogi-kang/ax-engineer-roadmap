// 재료의 재료가 있는 메뉴를 하나 더해요. 연습용으로 지은 메뉴라 매뉴얼에는 없어요.
MERGE (m:Menu {name: '초코 케이크'})
MERGE (a:Ingredient {name: '초콜릿 크림'})
MERGE (b:Ingredient {name: '생크림'})
MERGE (c:Ingredient {name: '우유'})
MERGE (m)-[:CONTAINS]->(a)
MERGE (a)-[:CONTAINS]->(b)
MERGE (b)-[:CONTAINS]->(c);

// 한 칸만 따라가요.
MATCH (m:Menu)-[:CONTAINS]->(:Ingredient {name: '우유'})
RETURN m.name AS menu ORDER BY menu;

// 한 칸부터 열 칸까지 따라가요.
MATCH (m:Menu)-[:CONTAINS]->{1,10}(:Ingredient {name: '우유'})
RETURN m.name AS menu ORDER BY menu;
