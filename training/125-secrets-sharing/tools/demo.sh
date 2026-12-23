#!/usr/bin/env bash
# Runs every git command the deck "비밀 값 나누기와 새어 나갔을 때" shows, in throwaway repos, and
# saves the commands with their real output to tools/demo-output.txt (gen.py reads that file).
# GitHub is a local bare repo reached through https://github.com/kim/cafe-app.git (url.insteadOf);
# the temporary path is written back as that address in the saved output. kim and lee each get
# their own HOME and clone. Dates are fixed, so the hashes come out the same on every run.
# The database address and passwords are made-up examples.
# Usage: bash tools/demo.sh            (writes tools/demo-output.txt)
#        bash tools/demo.sh /tmp/sec   (keeps the work folder there)
set -e
TOOLS=$(cd "$(dirname "$0")" && pwd)
D=${1:-$(mktemp -d)}
rm -rf "$D"; mkdir -p "$D"
OUTFILE="$TOOLS/demo-output.txt"
exec > "$OUTFILE" 2>&1
export LANG=C.UTF-8 LC_ALL=C.UTF-8
URL=https://github.com/kim/cafe-app.git
OLD='postgresql://postgres.abcd:old-pass-1111@pooler.example.com:6543/postgres'
NEW='postgresql://postgres.abcd:new-pass-2222@pooler.example.com:6543/postgres'
git init -q --bare -b main "$D/github.git"
n=0
t() { n=$((n+1)); local d="2026-12-10T10:$(printf %02d $n):00+09:00"; export GIT_AUTHOR_DATE=$d GIT_COMMITTER_DATE=$d; }
who() {
  export HOME="$D/home-$1"; mkdir -p "$HOME"
  if [ ! -f "$HOME/.gitconfig" ]; then
    git config --global user.name "$1"; git config --global user.email "$1@example.com"
    git config --global init.defaultBranch main; git config --global core.pager cat
    git config --global pull.rebase false; git config --global protocol.version 0
    git config --global url."$D/github.git".insteadOf "$URL"
  fi
  mkdir -p "$D/$1"; cd "$D/$1"; [ -d cafe-app ] && cd cafe-app
  echo; echo "##### $1"
}
clean() { sed "s#$D/github.git#$URL#g; s#$D/github#${URL%.git}#g; s#$D#/tmp/sec#g"; }
r() { echo "\$ $*"; eval "$@" 2>&1 | clean || true; }
step() { echo; echo "=== $*"; }

echo "# git $(git --version | cut -d' ' -f3), made by tools/demo.sh in a temporary folder (prompt ~/practice/cafe-app)"

# ---------- setup (not on the slides): cafe-app with a first commit, no .gitignore yet ----------
who kim; t
git clone -q $URL 2>/dev/null; cd cafe-app
mkdir -p app; printf '{\n  "name": "cafe-app"\n}\n' > package.json
printf 'export default function Home() {\n  return <h1>우리 카페</h1>;\n}\n' > app/page.tsx
printf 'MENU_API_URL=http://localhost:8000\nNEXT_PUBLIC_SHOP_PHONE=02-123-4567\nDATABASE_URL=%s\n' "$OLD" > .env.local

step "leak: .gitignore 없이 git add ."
r git status --short
t; r git add .
r git commit -m '"feat: 메뉴 화면 첫 버전"'
r git show --stat --oneline HEAD
r git push origin main

step "teammate: lee가 clone하면 .env.local이 같이 와요"
who lee; git clone -q $URL 2>/dev/null; cd cafe-app
r ls -a
r cat .env.local

# the password itself is already changed in Supabase, and the new one is only in the vault and Vercel
step "untrack: 기록 대상에서 빼고 .gitignore"
who kim
r git rm --cached .env.local
printf '.env*\n!.env.example\n' > .gitignore
printf '# 우리 카페 앱에 필요한 환경 변수 이름이에요. 값은 팀 볼트에서 받아요.\nMENU_API_URL=http://localhost:8000\nNEXT_PUBLIC_SHOP_PHONE=02-123-4567\nDATABASE_URL=postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@[POOLER-HOST]:6543/postgres\n' > .env.example
r git status --short
r git check-ignore -v .env.local
t; r git add .gitignore .env.example
r git commit -m '"chore: .env.local을 기록에서 빼고 .env.example 추가"'
r git push origin main
r ls -a

step "rotate: 새 비밀번호는 기록에서 뺀 뒤에 .env.local에 (kim)"
printf 'MENU_API_URL=http://localhost:8000\nNEXT_PUBLIC_SHOP_PHONE=02-123-4567\nDATABASE_URL=%s\n' "$NEW" > .env.local
r git status --short

step "history: 지난 커밋에는 옛 값이 남아요"
r git log --oneline -- .env.local
r git show HEAD~1:.env.local

step "lee pull: 파일이 지워져요"
who lee
r git pull origin main
r ls -a

step "newcomer: park이 처음 받을 때"
who park; git clone -q $URL 2>/dev/null; cd cafe-app
r ls -a
r cat .env.example
r cp .env.example .env.local
r git status --short

# ---------- the cover, and the README's trouble table ----------
step "after: 정리를 마친 kim의 폴더"
who kim
r git check-ignore -v .env.local
r git status --short
r git rm --cached .env.local

step "modified: .env.local을 고친 채로 pull하면 (lee의 다른 폴더, kim이 빼기 전 커밋)"
export HOME="$D/home-lee"; cd "$D/lee"
git clone -q $URL cafe-app-old 2>/dev/null; cd cafe-app-old
git reset -q --hard HEAD~1
echo 'MENU_API_URL=http://localhost:3000' >> .env.local
r git status --short
r git pull origin main
