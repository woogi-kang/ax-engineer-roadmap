#!/usr/bin/env bash
# 12강의 견적 출력을 다시 받아요. 사용법: bash tools/demo.sh
set -e
cd "$(dirname "$0")/../project"
for p in server managed; do { echo "\$ python3 quote.py plan-$p.json"; python3 quote.py "plan-$p.json"; } | tee "../tools/out/212-$p.txt"; done
