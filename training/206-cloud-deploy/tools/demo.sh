#!/usr/bin/env bash
# 6강의 출력을 실제로 받아 tools/out/206-NN.txt에 남겨요. 사용법: bash tools/demo.sh
# 18000번과 18001번을 쓰고 8000번과 8001번으로 적어요. visits 이미지는 끝나면 지워요.
set -eu
CH=$(cd "$(dirname "$0")/.." && pwd); OUT=$CH/tools/out; LAB=$(mktemp -d)
export COMPOSE_PROJECT_NAME=deploy-lab
cp -R "$CH/project/." "$LAB"; cd "$LAB"
finish() { docker compose down >/dev/null 2>&1 || true; docker image rm -f visits >/dev/null 2>&1 || true; rm -rf "${LAB:?}"; }
trap finish EXIT
sed -i.bak 's/"8000:80"/"18000:80"/' compose.yaml; sed -i.bak 's/8001/18001/g' first.sh; rm -- *.bak
docker build -q ${HTTPS_PROXY:+--network host --build-arg HTTPS_PROXY=$HTTPS_PROXY} -t visits . >/dev/null
up() { docker compose up -d "$@" >/dev/null 2>&1; sleep 5; }
ask() { f=$OUT/$1.txt; : > "$f"; for _ in $(seq "$2"); do curl -s http://localhost:18000/ >> "$f"; echo >> "$f"; sleep 1.1; done; echo "--- $1"; cat "$f"; }
up; ask 206-01 3
up --scale app=3; ask 206-02 6
up --force-recreate --scale app=1; ask 206-03 1
bash first.sh | tee "$OUT/206-04.txt"
