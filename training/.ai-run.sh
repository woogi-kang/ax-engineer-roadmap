#!/usr/bin/env bash
# 강의 하나의 모델 응답을 다시 받아요. 쓰는 법: bash ai-run.sh 149
set -x
cd training; T=$PWD; d=$(ls -d $1-*); n=$1; Q4=qwen3:4b-instruct-2507-q4_K_M
docker run -d --name ollama --network host -v ollama:/root/.ollama -v /home/runner:/home/runner -v /tmp:/tmp ollama/ollama:$([ $1 = 182 ] && echo 0.40.26 || echo 0.40.25)
printf '#!/bin/sh\nw=$PWD; exec docker exec -i ${OLLAMA_HOST:+-e OLLAMA_HOST=$OLLAMA_HOST} -w "$w" ollama ollama "$@"\n' | sudo tee /usr/local/bin/ollama >/dev/null; sudo chmod +x /usr/local/bin/ollama
for i in $(seq 30); do curl -sf localhost:11434/api/version && break; sleep 1; done
pull() { for m in "$@"; do ollama pull $m 2>&1 | tail -1; done; }
[ $n = 185 ] || pull $Q4
case $n in 14[6-9]|15[0-2]|16[0-4]|17[01]|184) pull qwen3-embedding:0.6b;; esac
if [ $n = 182 ] || [ $n = 181 ]; then
  for x in "Qwen Q8_0 Qwen3-0.6B-Q8_0" "unsloth Q4_K_M Qwen3-0.6B-Q4_K_M"; do set -- $x; m=hf.co/$1/Qwen3-0.6B-GGUF:$2
    ollama pull $m 2>&1 | tail -1; ollama show $m >/dev/null 2>&1 || { curl -sSL -o /tmp/$3.gguf https://huggingface.co/$1/Qwen3-0.6B-GGUF/resolve/main/$3.gguf; ls -l /tmp/$3.gguf; echo "FROM /tmp/$3.gguf" > /tmp/M; ollama create $m -f /tmp/M 2>&1 | tail -1; echo "직접 받음 $m"; }; done
fi
[ $n = 184 ] && pull qwen3.5:2b d3:2b
[ $n = 185 ] && pull d3:2b
PV='uv run --no-project --python 3.13'
case $n in 14[89]|15[012]|16[034]|171)
  docker run -d --name vdb -e POSTGRES_PASSWORD=shop1234 -p 5432:5432 pgvector/pgvector:pg18; sleep 8
  docker exec vdb psql -U postgres -c 'CREATE EXTENSION IF NOT EXISTS vector; ' -c 'CREATE EXTENSION IF NOT EXISTS pg_trgm;'
  case $n in 149|15[012]|171) s=$(ls -d 148-*); (cd $s/src && $PV --with ollama --with "psycopg[binary]" --with pgvector python store.py);; esac;;
esac
[ $n = 152 ] && { docker run -d --name graph -e NEO4J_AUTH=neo4j/shop12345 -p 7474:7474 -p 7687:7687 neo4j:2026.11; sleep 30; }
case $n in 155|16[6-9])
  sudo npm i -g @anthropic-ai/claude-code@2.1.353 >/dev/null 2>&1; sudo mkdir -p /opt/node22/bin; for b in claude node uv; do sudo ln -sf "$(readlink -f $(which $b))" /opt/node22/bin/$b; done; claude --version;;
esac
case $n in 16[6-9])
  printf "FROM $Q4\nPARAMETER num_ctx 32768\n" > /tmp/Modelfile; ollama create qwen3-4b-32k -f /tmp/Modelfile 2>&1 | tail -1;;
esac
if [ $n = 184 ] || [ $n = 185 ]; then
  sudo apt-get install -y --no-install-recommends fonts-noto-cjk >/dev/null 2>&1; mkdir -p /tmp/pw; (cd /tmp/pw && npm i --no-fund --no-audit playwright@1.66.0 >/dev/null 2>&1 && npx playwright install --with-deps chromium 2>&1 | tail -1)
  (cd 184-* && NODE_PATH=/tmp/pw/node_modules node tools/draw.js); cp 184-*/src/img/receipt_shop.png 184-*/src/img/receipt_refund.png 185-*/src/img/
fi
cd $d; mkdir -p tools/out/new; [ -f $T/.ai-only ] && { o=$(awk -F"\t" -v n=$n '$1==n&&$2~/gen_(responses|outputs)/{print $3}' $T/.ai-deps); PV="$PV" OPT="$o" timeout 40m bash -x $T/.ai-extra/$n.sh; git status --short . | head; exit 0; }; cp -r tools/out /tmp/before; touch -d 2001-01-01 tools/out/*.txt
for k in $(cat $T/.ai-drop | tr ' ' '\n' | grep "^$n-"); do rm -f tools/out/$k.txt; done
opt() { awk -F'\t' -v n=$n -v f=$1 '$1==n&&$2==f{print $3}' $T/.ai-deps; }
go() { f=$1; shift; [ -f tools/$f.py ] || return 0; o=$(opt $f); if [ "$o" = - ]; then timeout 45m python3 tools/$f.py "$@"; else eval "timeout 45m $PV $o python tools/$f.py $*"; fi; echo "exit $? $f $*"; }
[ $n = 182 ] && { sed -i 's/timeout=100/timeout=1500/' tools/gen_responses.py; go gen_responses quant; go gen_responses long; }
[ $n = 185 ] && go gen_responses 185-08
case $n in 139|181|182|185) ;; 21*) go gen_outputs;; *) go gen_responses; [ $n = 151 ] && python3 tools/gen_runs.py; go gen_slides_extra;; esac
find tools/out -name '*.txt' ! -newermt 2002-01-01 | sort | sed 's/^/안 바뀐 파일: /'
# 강의 글에 나오는 예제 파일을 하나씩 돌린 결과도 남겨요
o=$(opt gen_responses); [ "$o" = - ] && o=; case $n in 18*|16[6-9]|155|21*) ;; *)
  (cd src; for p in *.py; do { echo "\$ uv run $p"; eval "timeout 150 $PV $o python $p" </dev/null 2>&1 | head -c 6000; echo "[끝 ${PIPESTATUS[0]}]"; } > ../tools/out/new/run-${p%.py}.txt; done);; esac
[ -f $T/.ai-extra/$n.sh ] && PV="$PV" OPT="$o" timeout 30m bash $T/.ai-extra/$n.sh
mkdir -p tools/out/files; cp -r data/runs tools/out/files/ 2>/dev/null; cp src/img/receipt_*.png tools/out/files/ 2>/dev/null; git status --short . | head -40
