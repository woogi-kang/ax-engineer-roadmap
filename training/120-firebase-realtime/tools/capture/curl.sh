#!/bin/bash
# GET /api/orders를 로그인 없이 curl로 열어 보고 명령과 출력을 그대로 적어요. curl.sh 119|120
# 결과: /home/claude/w/cap120/t/curl<라벨>.txt (포트 3120은 collect.py가 3000으로 바꿔 적어요)
OUT=/home/claude/w/cap120/t/curl$1.txt
: > $OUT
run() { echo "\$ $1" >> $OUT; eval "$1" >> $OUT 2>&1; }
run "curl -s -o /dev/null -w '%{http_code}\n' localhost:3120/api/orders"
if [ "$1" = 119 ]; then
  run "curl -s localhost:3120/api/orders | jq -c '.[] | {id, customer, total, status}'"
fi
cat $OUT
