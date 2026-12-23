// 노드 두 개와 관계 하나를 손으로 만들어 봐요.
CREATE (:Menu {name: '라떼'})-[:CONTAINS]->(:Ingredient {name: '우유'});
CREATE (:Menu {name: '바닐라 라떼'});
MATCH (m:Menu {name: '바닐라 라떼'}), (i:Ingredient {name: '우유'})
CREATE (m)-[:CONTAINS]->(i);

MATCH (m:Menu)-[:CONTAINS]->(i:Ingredient {name: '우유'})
RETURN m.name AS menu, i.name AS ingredient;

// 연습한 노드를 모두 지워요.
MATCH (n) DETACH DELETE n;
