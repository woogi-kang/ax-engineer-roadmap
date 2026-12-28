#!/usr/bin/env bash
# 7강의 데이터베이스 옮기기를 컨테이너로 실제로 돌리고 출력을 남겨요. 사용법: bash tools/demo_db.sh
# 5강의 cafe-api 이미지가 없으면 만들어 쓰고 끝나면 지워요.
. "$(dirname "$0")/../../tools/cloud_lab.sh"
D="docker compose -f compose.db.yaml"
docker image inspect cafe-api >/dev/null 2>&1 || BUILT=1
[ -z "${BUILT:-}" ] || docker build -q ${HTTPS_PROXY:+--network host --build-arg HTTPS_PROXY=$HTTPS_PROXY} -t cafe-api "$CH/../205-cloud-dockerfile/project" >/dev/null
sed -i.bak 's/"8000:/"18000:/' compose.db.yaml && rm compose.db.yaml.bak
DB() { sh -c "$1" 2>&1 | grep -v "^ \(Network\|Container\)" || true; }
recdb() { f=$OUT/$1.txt; shift; : > "$f"; for c in "$@"; do printf '$ %s\n' "$c" >> "$f"; DB "$(printf %s "$c" | sed 's/localhost:8000/localhost:18000/')" >> "$f"; done; echo "--- $(basename "$f")"; cat "$f"; }
$D up -d --wait >/dev/null 2>&1; wait_url http://localhost:18000/
recdb 207-10 "$D exec -T local-db psql -q -U postgres -d shop_demo -c \"INSERT INTO menus (name, price) VALUES ('쑥라떼', 5800)\"" "curl -s 'http://localhost:8000/menus?maxPrice=6000' | grep -o 쑥라떼" "$D exec -T cloud-db psql -U postgres -d shop_demo -c '\\dt'"
recdb 207-11 "$D exec -T local-db pg_dump -U postgres shop_demo > backup.sql" "$D exec -T cloud-db psql -q -U postgres -d shop_demo < backup.sql >/dev/null" "$D exec -T cloud-db psql -U postgres -d shop_demo -c 'SELECT count(*) FROM menus'"
recdb 207-12 "DB_HOST=cloud-db $D up -d --wait"
wait_url http://localhost:18000/
recdb 207-13 "$D stop local-db" "curl -s http://localhost:8000/menus"
[ -z "${BUILT:-}" ] || docker image rm -f cafe-api >/dev/null
