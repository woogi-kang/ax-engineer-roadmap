P(){ eval "$PV $OPT python $*"; }; N=$PWD/tools/out/new; C(){ docker exec -i graph cypher-shell -u neo4j -p shop12345 --format plain; }
P tools/gen_responses.py > /dev/null 2>&1
{ echo "== 제약"; printf '%s\n' "MATCH (n) DETACH DELETE n;" "CREATE CONSTRAINT product_name IF NOT EXISTS FOR (m:Product) REQUIRE m.name IS UNIQUE;" "CREATE CONSTRAINT material_name IF NOT EXISTS FOR (i:Material) REQUIRE i.name IS UNIQUE;" "SHOW CONSTRAINTS YIELD name, type;" | C; echo "== load"; (cd src; P load.py 2>/dev/null; echo "load exit $?")
echo "== 고치는 질의"; cat <<'Q' | C
MATCH (m:Product)-[r:CAN_SWAP]->(:Material {name: '니켈'})
MERGE (alt:Material {name: '플라스틱 링'})
MERGE (m)-[s:CAN_SWAP]->(alt)
SET s.source = r.source
DELETE r;
Q
echo "== graph_ask"; (cd src; P graph_ask.py 2>/dev/null); echo "== graph_rag"; (cd src; P graph_rag.py 2>/dev/null); echo "== hops {1,2}"; sed 's/{1,10}/{1,2}/' src/hops.cypher | C; } > $N/fix.txt 2>&1
