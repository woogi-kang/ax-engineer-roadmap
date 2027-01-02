# 클라우드 과목의 tools/demo.sh가 불러 쓰는 도구예요. 혼자 실행하지 않아요.
# 빈 HOME에서 흉내 서버로만 명령을 보내고, 화면을 tools/out/에 남겨요. 내 컴퓨터의 AWS·GCP 설정은 읽지 않아요.
set -eu
CH=$(cd "$(dirname "$0")/.." && pwd)
OUT=$CH/tools/out
LAB=$(mktemp -d)
mkdir -p "$LAB/home" "$OUT"
cp -R "$CH/project" "$LAB/work"
cd "$LAB/work"
# 켜 둔 실습 서버와 겹치지 않게 5055와 4443 대신 15055와 14443을 쓰고, 화면에는 원래 번호로 적어요.
sed -i.bak "s/:5055:/:15055:/; s/:4443:/:14443:/" compose.yaml && rm compose.yaml.bak
export COMPOSE_PROJECT_NAME=cloud-lab
run() { env -i HOME="$LAB/home" PATH="$PATH" LANG=C.UTF-8 AWS_PAGER="" CLOUDSDK_CORE_DISABLE_PROMPTS=1 ${LABENV:-} bash -c "$(printf %s "$1" | sed "s/localhost:5055/localhost:15055/g; s/localhost:4443/localhost:14443/g")" 2>&1 | sed "s/localhost:15055/localhost:5055/g; s/localhost:14443/localhost:4443/g; s#$LAB/home#/Users/kim#g; s#$LAB/work#/Users/kim/practice/cloud-lab#g"; }
rec() { f=$OUT/$1.txt; shift; : > "$f"; for c in "$@"; do printf '$ %s\n' "$c" >> "$f"; run "$c" >> "$f" || true; done; echo "--- $(basename "$f")"; cat "$f"; }
finish() { for f in compose*.yaml; do docker compose -f "$f" down -v >/dev/null 2>&1 || true; done; rm -rf "${LAB:?}"; }
trap finish EXIT
wait_url() { i=0; until curl -s -o /dev/null "$(printf %s "$1" | sed "s/:5055/:15055/; s/:4443/:14443/")"; do i=$((i+1)); [ $i -lt 60 ] || exit 1; sleep 0.5; done; }
