#!/usr/bin/env bash
# 10강의 출력을 실제로 받아 tools/out/201-NN.txt에 남겨요. 사용법: bash tools/demo.sh
# Ollama가 켜져 있고 qwen3:4b-instruct-2507-q4_K_M 모델이 있어야 해요. 이미지를 만드느라 처음에는 몇 분 걸려요.
# 18080번을 쓰고 8080으로 적어요. Ollama를 컨테이너로 켰다면 NET에 그 네트워크 이름을 줘요(예: NET=agentlab).
set -eu
CH=$(cd "$(dirname "$0")/.." && pwd); OUT=$CH/tools/out; NAME=recruit-demo; URL=http://localhost:18080
finish() { docker rm -f $NAME >/dev/null 2>&1 || true; }
trap finish EXIT
mkdir -p "$OUT"; cd "$CH/project"
docker build -q ${HTTPS_PROXY:+--network host --build-arg HTTPS_PROXY=$HTTPS_PROXY} -t recruit-agent . >/dev/null
if [ -n "${NET:-}" ]; then HOSTS="--network $NET"; else HOSTS="--add-host host.docker.internal:host-gateway"; fi
up() { finish; docker run -d --name $NAME $HOSTS -p 127.0.0.1:18080:8080 --env-file local.env "$@" recruit-agent >/dev/null; wait_up; }
wait_up() { i=0; until curl -s -o /dev/null $URL/ping; do i=$((i+1)); [ $i -lt 60 ] || exit 1; sleep 0.5; done; }
ask() { curl -s -m 300 -X POST -H 'Content-Type: application/json' -H "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id: $1" -d "{\"prompt\": \"$2\"}" $URL/invocations; echo; }
up
{ curl -s $URL/ping; echo; } | tee "$OUT/201-01.txt"
{ ask kim "회비 얼마예요?"; ask kim "그럼 1년이면 얼마예요?"; ask lee "그럼 1년이면 얼마예요?"; } | tee "$OUT/201-02.txt"
docker restart $NAME >/dev/null; wait_up
ask kim "제가 방금 뭘 물어봤죠?" | tee "$OUT/201-03.txt"
# 6절: 공고에 없는 것을 물어요. 지어내는지 봐요.
{ ask park "차를 가져가도 되나요?"; ask new "신입생만 들어갈 수 있어요?"; ask refund "중간에 그만두면 회비 돌려줘요?"; } | tee "$OUT/201-05.txt"
# 문제 해결: 컨테이너 안의 localhost는 컨테이너 자신이라 Ollama에 닿지 못해요.
up -e MODEL_URL=http://localhost:11434/v1
{ ask kim "회비 얼마예요?"; docker logs $NAME 2>&1 | grep '^openai\.' | tail -n 1; } | tee "$OUT/201-04.txt"
