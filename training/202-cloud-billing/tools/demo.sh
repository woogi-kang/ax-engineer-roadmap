#!/usr/bin/env bash
# 2강의 청구서 출력을 다시 받아요. 사용법: bash tools/demo.sh
set -e
cd "$(dirname "$0")/../project"
python3 bill.py > ../tools/out/202-01.txt
python3 bill.py old-test "이름 없음" first-try tutorial-vpc | tail -2 > ../tools/out/202-02.txt
cat ../tools/out/202-0?.txt
