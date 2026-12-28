#!/usr/bin/env bash
# FastAPI 3~9강(131~137)과 11~19강(189~191, 204~209)의 tools/demo.py가 읽는 예제 저장소를 다시 만들어요.
# 단계마다 끝 코드를 커밋하고 s131~s137, s189~s191, s204~s209 태그를 붙여요. s204는 14강에서 복사한 cafe-orm이고, s205는 s191에서 이어져요.
# 쓰기: bash make_repo.sh ~/w/cafe-api
# 그다음 강의마다 demo.py가 읽는 환경 변수(CAFE_API_REPO, CAFE_API, CAFE_REF, CAFE_REPO, BACKBONE)에 그 경로를 넣어요.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:?저장소를 만들 폴더를 적어 주세요}"
mkdir -p "$dest"
cd "$dest"
git init -q
for t in s131 s132 s133 s134 s135 s136 s137 s189 s190 s191 s204 s205 s206 s207 s208 s209; do
  git rm -rq --ignore-unmatch . >/dev/null
  cp -R "$here/$t/." .
  git add -A
  git -c user.name=course -c user.email=course@example.com commit -q -m "$t"
  git tag "$t"
done
git log --oneline --decorate
