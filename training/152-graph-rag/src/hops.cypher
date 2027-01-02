// 부품의 부품까지 따라가야 니켈이 나오는 상품을 하나 더해요. 연습용으로 지은 상품이라 매뉴얼에는 없어요.
MERGE (m:Product {name: '탁상 달력'})
MERGE (a:Material {name: '금속 스탠드'})
MERGE (b:Material {name: '도금 나사'})
MERGE (c:Material {name: '니켈'})
MERGE (m)-[:CONTAINS]->(a)
MERGE (a)-[:CONTAINS]->(b)
MERGE (b)-[:CONTAINS]->(c);

// 선을 하나만 따라가요.
MATCH (m:Product)-[:CONTAINS]->(:Material {name: '니켈'})
RETURN m.name AS product ORDER BY product;

// 선을 한 개부터 열 개까지 따라가요.
MATCH (m:Product)-[:CONTAINS]->{1,10}(:Material {name: '니켈'})
RETURN m.name AS product ORDER BY product;
