#!/bin/bash
# post.sh 이름 가격 [주소]
# /admin 폼을 JavaScript 없이 보내요. 페이지 HTML의 숨은 칸($ACTION_ID_...)을 찾아 그대로 curl로 보내요.
# 예: bash tools/post.sh 바닐라라떼 5800
PORT=${PORT:-3000}
PAGE=${3:-/admin}
ID=$(curl -s "http://localhost:$PORT$PAGE" | grep -o '\$ACTION_ID_[0-9a-f]*' | head -1)
if [ -z "$ID" ]; then echo "숨은 칸을 찾지 못했어요. npm run dev가 켜져 있는지 봐요"; exit 1; fi
echo "$ID"
curl -s -o /dev/null -D - -w "%{http_code}\n" "http://localhost:$PORT$PAGE" \
  -H "Origin: http://localhost:$PORT" \
  --form-string "$ID=" \
  --form-string "name=$1" \
  --form-string "price=$2" | grep -i "^HTTP\|^location\|^[0-9]"
