#!/usr/bin/env bash
# LLM 활용 과목(138~174, 144 제외)과 로컬 LLM 과목(180~187) 덱을 브라우저가 있는 컴퓨터에서 마무리해요.
# 슬라이드 원본(slides/)은 이미 커밋돼 있어요. 이 스크립트는 플레이어 HTML, PDF, 검사, 표지와 파트 그림, PDF 목록 색인을 만들어요.
#
#   cd training/site && npm ci && npx playwright install chromium   # 처음 한 번
#   bash ../tools/build_llm_decks.sh            # 전부
#   bash ../tools/build_llm_decks.sh 138 139    # 일부만
#
# 검사 결과와 화면은 $REVIEW 아래에 남아요. 화면은 한 장도 빼지 않고 원본 크기로 열어 봐요(CLAUDE.md 4번 7항).
set -euo pipefail
COURSE="$(cd "$(dirname "$0")/.." && pwd)"
SITE="$COURSE/site"
export NODE_PATH="$SITE/node_modules${NODE_PATH:+:$NODE_PATH}"
REVIEW="${REVIEW:-$(mktemp -d)}"
want=("$@")
cd "$COURSE"
for dir in 1[3-8][0-9]-*; do
  n="${dir%%-*}"
  { [ "$n" -ge 138 ] && [ "$n" -le 174 ]; } || { [ "$n" -ge 180 ] && [ "$n" -le 187 ]; } || continue
  [ -f "$dir/tools/gen.py" ] || continue
  if [ ${#want[@]} -gt 0 ] && [[ ! " ${want[*]} " == *" $n "* ]]; then continue; fi
  html="${dir#*-}-slides.html"
  echo "== $dir"
  mkdir -p "$REVIEW/$dir"
  (cd "$dir"
   python3 tools/gen.py slides
   node "$COURSE/tools/build_player.js" slides "$html"
   node "$COURSE/tools/export.js" slides "${html%.html}.pdf"
   node "$COURSE/tools/check.js" slides "$REVIEW/$dir/raw" > "$REVIEW/$dir/check.txt" 2>&1 || true
   node "$COURSE/tools/boxcheck.js" slides > "$REVIEW/$dir/boxcheck.txt" 2>&1 || true
   node "$COURSE/tools/playshots.js" "$html" "$REVIEW/$dir/played")
  (cd "$SITE"
   npm run covers -- "$dir"
   node scripts/shoot-parts.mjs "$dir"
   npm run pdf -- index "$dir")
  grep -q "no text leaves its box" "$REVIEW/$dir/boxcheck.txt" || echo "   boxcheck: 고칠 곳이 있어요 → $REVIEW/$dir/boxcheck.txt"
done
cd "$SITE"
python3 ../tools/build_readme.py
python3 ../tools/build_readme.py --check
echo "검사 결과: $REVIEW"
