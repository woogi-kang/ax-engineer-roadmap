// 노드 두 개와 관계 하나를 손으로 만들어 봐요.
CREATE (:Product {name: '스프링노트'})-[:CONTAINS]->(:Material {name: '니켈'});
CREATE (:Product {name: '바인더'});
MATCH (m:Product {name: '바인더'}), (i:Material {name: '니켈'})
CREATE (m)-[:CONTAINS]->(i);

MATCH (m:Product)-[:CONTAINS]->(i:Material {name: '니켈'})
RETURN m.name AS product, i.name AS material;

// 연습한 노드를 모두 지워요.
MATCH (n) DETACH DELETE n;
