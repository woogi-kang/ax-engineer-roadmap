#!/usr/bin/env bash
# Builds the team repo cafe-app the deck reads (kim, lee, park, two pull requests merged on GitHub)
# in a temporary folder and runs every command the slides show, so the slides carry real output.
# Commits get fixed dates, so the hashes come out the same on every run.
# Usage (in 127-history-search): bash tools/demo.sh > tools/demo-output.txt
set -eu
TOOLS=$(cd "$(dirname "$0")" && pwd)
WORK=$(mktemp -d)
export HOME="$WORK/home" GIT_CONFIG_NOSYSTEM=1 GIT_PAGER=cat PAGER=cat LANG=C.UTF-8 LC_ALL=C.UTF-8 NO_COLOR=1
mkdir -p "$HOME"
git config --global init.defaultBranch main
git config --global pull.rebase false
REPO="$WORK/cafe-app"
mkdir "$REPO" && cd "$REPO"
git init -q
git remote add origin https://github.com/kim/cafe-app.git

# as WHO at WHEN: author and committer are the same person, like a commit made on their own computer
as() {
  local who=$1 when=$2; shift 2
  GIT_AUTHOR_DATE="$when" GIT_COMMITTER_DATE="$when" git -c user.name="$who" -c user.email="$who@example.com" "$@"
}
# a merge made with the Merge pull request button: author is the person who pressed it, committer is GitHub
gh_merge() {
  local who=$1 when=$2 branch=$3 msg=$4
  GIT_AUTHOR_DATE="$when" GIT_COMMITTER_DATE="$when" GIT_AUTHOR_NAME="$who" GIT_AUTHOR_EMAIL="$who@example.com" \
    GIT_COMMITTER_NAME=GitHub GIT_COMMITTER_EMAIL=noreply@github.com git merge -q --no-ff "$branch" -m "$msg"
}
menu() {   # menu INDENT AMERICANO LATTE [VANILLA]
  local s; s=$(printf '%*s' "$1" '')
  {
    echo "{"
    echo "$s\"americano\": $2,"
    if [ $# -ge 4 ]; then echo "$s\"vanilla_latte\": $4,"; fi
    echo "$s\"latte\": $3"
    echo "}"
  } > menu.json
}

# ---- setup (not shown): the history the team made from 12-01 to 12-10 ----
printf '# 우리 카페 메뉴판\n' > README.md
git add README.md && as kim "2026-12-01T09:00:00+09:00" commit -q -m "docs: 첫 README"
menu 2 4000 5000
git add menu.json && as kim "2026-12-01T10:00:00+09:00" commit -q -m "feat: 메뉴판 첫 버전"
menu 2 4000 5000 5500
git add menu.json && as park "2026-12-02T11:00:00+09:00" commit -q -m "feat: 바닐라라떼 추가"
git checkout -q -b feature/lee-price
menu 2 4500 5000 5500
git add menu.json && as lee "2026-12-03T14:00:00+09:00" commit -q -m "fix: 아메리카노 4500원으로" -m "원두 납품가가 올라서 500원 올려요."
git checkout -q main
gh_merge kim "2026-12-03T16:00:00+09:00" feature/lee-price "Merge pull request #12 from kim/feature/lee-price"
printf '# 우리 카페 메뉴판\n\n영업시간: 매일 8시~21시\n' > README.md
git add README.md && as kim "2026-12-04T09:30:00+09:00" commit -q -m "docs: README에 영업시간 추가"
menu 4 4500 5000 5500
git add menu.json && as park "2026-12-05T18:00:00+09:00" commit -q -m "style: menu.json 들여쓰기 4칸으로"
git checkout -q -b feature/park-sale
menu 4 4300 5000 5500
git add menu.json && as park "2026-12-08T10:00:00+09:00" commit -q -m "feat: 겨울 할인 아메리카노 4300원" -m "12월 31일까지만 할인해요. 1월 1일에 4500원으로 돌려요."
git checkout -q main
gh_merge lee "2026-12-08T11:00:00+09:00" feature/park-sale "Merge pull request #15 from kim/feature/park-sale"
printf '# 우리 카페 메뉴판\n\n메뉴와 가격은 menu.json에 있어요.\n' > README.md
git add README.md && as lee "2026-12-10T15:00:00+09:00" commit -q -m "docs: README 문장 다듬기"
git branch -q -d feature/lee-price feature/park-sale

H() { git log --format=%h --grep="$1" -1; }
SALE=$(H "^feat: 겨울 할인"); TIDY=$(H "^docs: README 문장"); PR15=$(H "^Merge pull request #15")

run() { echo; echo "\$ $*"; eval "$@" 2>&1 || true; }
echo "# git $(git --version | cut -d' ' -f3), made by tools/demo.sh in a temporary folder (prompt ~/practice/cafe-app)"

echo "== why"
run cat menu.json
run git log --oneline

echo "== file log"
run git log --oneline -- menu.json
run git log -p -- menu.json

echo "== pickaxe"
run git log -S '"4500"' --oneline

echo "== blame"
run git blame menu.json
run git blame -L 2,2 menu.json
run git blame -L 2,3 menu.json
run git blame -w menu.json

echo "== show"
run git show "$SALE"

echo "== pr"
run git log --oneline -6
run git log --oneline "$PR15^1..$PR15"

echo "== squash"   # the same PR merged with Squash and merge instead, in a copy of the repo
cp -R "$REPO" "$WORK/squash" && cd "$WORK/squash"
git reset -q --hard "$PR15^1"
git merge -q --squash "$SALE" >/dev/null && GIT_COMMITTER_NAME=GitHub GIT_COMMITTER_EMAIL=noreply@github.com GIT_AUTHOR_DATE="2026-12-08T11:00:00+09:00" GIT_COMMITTER_DATE="2026-12-08T11:00:00+09:00" \
  git -c user.name=park -c user.email=park@example.com commit -q -m "feat: 겨울 할인 아메리카노 4300원 (#15)"
run git log --oneline -3
cd "$REPO"

echo "== errors"
run git log --oneline menu.jsn
run git log --oneline -- menu.jsn
run git blame menu.jsn
run git blame -L 9,9 menu.json

echo "== case 1"
run git blame -L 2,2 menu.json
run git show --stat "$SALE"
run git log --oneline -3

echo "== case 2"
run cat README.md
run git blame README.md
run git log -S 영업시간 --oneline -- README.md
run git show "$TIDY"

rm -rf "$WORK"
