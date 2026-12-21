"""152강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬요.

README 1번의 neo4j 컨테이너(graph)를 켜고, gen_responses.py로 그래프를 채운 뒤 이 폴더에서 실행해요.

    python3 tools/gen_slides_extra.py

결과는 tools/out/152-08.txt ~ 152-13.txt에 저장돼요. 모델은 부르지 않아요.
그래프에 들어 있는 메뉴와 재료는 읽기만 해요. CREATE와 MERGE 비교(152-09)는 연습용 라벨 Practice로 만들고,
끝나면 Practice 노드만 지워요.
"""

import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
SHELL = ["docker", "exec", "-i", "graph", "cypher-shell", "-u", "neo4j", "-p", "cafe12345"]


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def run(args, stdin=""):
    done = subprocess.run(args, input=stdin, capture_output=True, text=True)
    return (done.stdout + done.stderr).strip("\n").rstrip()


# 152-08: 그래프에 든 사실 모두와 출처
save("152-08", run(SHELL, """MATCH (m:Menu)-[r]->(i:Ingredient)
RETURN m.name AS menu, type(r) AS rel, i.name AS ingredient, r.source AS source
ORDER BY source, rel, menu, ingredient;"""))

# 152-09: CREATE를 두 번 하면 점이 둘, MERGE를 두 번 하면 점이 하나
run(SHELL, "MATCH (n:Practice) DETACH DELETE n;")
lines = []
for verb in ("CREATE", "MERGE"):
    stmt = f"{verb} (:Practice {{name: '우유'}});\n{verb} (:Practice {{name: '우유'}});\nMATCH (n:Practice {{name: '우유'}}) RETURN count(n) AS nodes;"
    lines.append(f"== {verb} 두 번 ==")
    lines.append(run(SHELL, stmt))
    run(SHELL, "MATCH (n:Practice) DETACH DELETE n;")
save("152-09", "\n".join(lines))

# 152-10: 치즈 케이크에서 나가는 선
save("152-10", run(SHELL, "MATCH (:Menu {name: '치즈 케이크'})-[r]->(i:Ingredient)\nRETURN type(r) AS rel, i.name AS ingredient;"))

# 152-11: 관계 이름을 소문자로 쓰면 (줄이 없어서 verbose 형식으로 0 rows를 보여요)
save("152-11", run(SHELL + ["--format", "verbose"], "MATCH (m:Menu)-[:contains]->(i:Ingredient)\nRETURN m.name AS menu;"))

# 152-12: 7474번 주소에 물으면 돌아오는 정보
save("152-12", run(["curl", "-s", "http://localhost:7474"]))

# 152-13: 켜져 있는 graph 컨테이너
save("152-13", run(["docker", "ps", "--filter", "name=^graph$", "--format", "table {{.Names}}\t{{.Image}}\t{{.Ports}}"]))
