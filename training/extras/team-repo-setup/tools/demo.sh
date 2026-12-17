#!/usr/bin/env bash
# Runs every git command the deck shows, so the slides carry real output. Saves tools/demo-output.txt.
#
# GitHub is tools/mock_github.py: `git http-backend` on 127.0.0.1 behind the address https://github.com/kim/cafe-app.git
# (git's url.insteadOf, the way 08 reaches its local repo). Only the answer to a push into a protected main is
# written by the mock, from GitHub's docs and a real push log (see mock_github.py). Everything else is real git.
# kim, lee and park get their own HOME in a temp folder; nothing outside it is touched (no /etc/hosts, no port 443).
# Project files are small stand-ins (no npm install): the folder names and .gitignore are what matter here.
# Usage: bash tools/demo.sh            (prints the run and writes tools/demo-output.txt)
set -u
TOOLS=$(cd "$(dirname "$0")" && pwd)
W=$(mktemp -d)
PORT=$((20000 + RANDOM % 20000))
GHROOT=$W/github
mkdir -p "$GHROOT/kim" "$W/kim/practice" "$W/lee/practice" "$W/park/practice"
python3 "$TOOLS/mock_github.py" "$GHROOT" "$PORT" &
MOCK=$!
trap 'kill $MOCK 2>/dev/null; rm -rf "$W"' EXIT
sleep 1
unset GIT_DIR GIT_WORK_TREE
export GIT_PAGER=cat PAGER=cat NO_COLOR=1 LANG=C.UTF-8
export GIT_CONFIG_NOSYSTEM=1
export COLUMNS=64
ls() { command ls -C "$@"; }   # a terminal prints ls in columns; output through a pipe would be one name a line
URL=https://github.com/kim/cafe-app.git
for who in kim lee park; do
  HOME=$W/$who git config --global user.name $who
  HOME=$W/$who git config --global user.email $who@example.com
  HOME=$W/$who git config --global init.defaultBranch main
  HOME=$W/$who git config --global pull.rebase false
  HOME=$W/$who git config --global core.quotepath false
  HOME=$W/$who git config --global advice.detachedHead false
  HOME=$W/$who git config --global url."http://127.0.0.1:$PORT/".insteadOf "https://github.com/"
done
N=0
newrepo() {   # GitHub's New repository button: an empty repo, no README
  rm -rf "$GHROOT/kim/cafe-app.git" "$GHROOT/protect-main"
  git init -q --bare -b main "$GHROOT/kim/cafe-app.git"
}
# run WHO DIR COMMAND...  prints "$ [who ~/dir] command" then the output, with the mock address shown as github.com
run() {
  local who=$1 dir=$2; shift 2
  N=$((N + 1))
  local d; d=$(printf '2026-12-01T10:%02d:00+09:00' $((N % 60)))
  local shown=${dir#"$W/$who"}
  echo "\$ [$who ~$shown] $*"
  (cd "$dir" && HOME=$W/$who GIT_AUTHOR_DATE=$d GIT_COMMITTER_DATE=$d eval "$@") 2>&1 \
    | sed -e "s#http://127.0.0.1:$PORT/#https://github.com/#g" -e "s#$W/\([a-z]*\)#/home/\1#g" -e 's#.*\r##'
  echo "[rc=${PIPESTATUS[0]}]"
}
quiet() { local who=$1 dir=$2; shift 2; (cd "$dir" && HOME=$W/$who eval "$@") >/dev/null 2>&1; }
project() {   # a Next.js-shaped folder with secrets and generated folders in it
  local p=$1
  mkdir -p "$p/app" "$p/certs" "$p/node_modules/next" "$p/.next/cache"
  echo '{ "name": "cafe-app", "private": true, "scripts": { "dev": "next dev" } }' > "$p/package.json"
  echo '{ "name": "cafe-app", "lockfileVersion": 3 }' > "$p/package-lock.json"
  echo 'export default function Home() { return <h1>우리 카페</h1>; }' > "$p/app/page.tsx"
  echo 'const nextConfig = {}; export default nextConfig;' > "$p/next.config.ts"
  echo '{ "name": "next" }' > "$p/node_modules/next/package.json"
  echo 'cache' > "$p/.next/cache/build.txt"
  echo '-----BEGIN CERTIFICATE----- (연습용) -----END CERTIFICATE-----' > "$p/certs/x.cert"
  cp "$TOOLS/start/env.local.txt" "$p/.env.local"
}
K=$W/kim/practice/cafe-app
L=$W/lee/practice/cafe-app
P=$W/park/practice/cafe-app

{
echo "== why-env: kim makes the repo in a hurry, no .gitignore"
newrepo
project "$K"
quiet kim "$K" git init -q
run kim "$K" git add .
run kim "$K" git commit -m '"feat: 카페 앱 시작"'
quiet kim "$K" git remote add origin $URL
run kim "$K" git push origin main
run lee "$W/lee/practice" git clone $URL
run lee "$L" ls -a
run lee "$L" cat .env.local

echo "== why-main: everyone pushes to main"
quiet park "$W/park/practice" git clone -q $URL
run park "$P" "echo 'export const menus = [\"라테\"];' > app/menus.ts"
run park "$P" git add app/menus.ts
run park "$P" git commit -m '"wip"'
run park "$P" git push origin main
run lee "$L" "echo 'export default function Menu() { return null; }' > app/menu.tsx"
run lee "$L" git add app/menu.tsx
run lee "$L" git commit -m '"메뉴 페이지"'
run lee "$L" git push origin main
run lee "$L" git pull origin main --no-edit
run lee "$L" git push origin main
run park "$P" "echo 'export const menus = [];' > app/menus.ts"
run park "$P" git add app/menus.ts
run park "$P" git commit -m '"fix: 급하게 고침"'
run park "$P" git push origin main
run kim "$K" git fetch origin
run kim "$K" git log --oneline origin/main

echo "== trap-tracked: .gitignore after the commit"
run kim "$K" "cp $TOOLS/start/gitignore.txt .gitignore"
run kim "$K" "echo 'DATABASE_URL=postgresql://cafe_user:new5678@db.example.com:5432/cafe' > .env.local"
run kim "$K" git status --short
run kim "$K" git check-ignore -v .env.local
run kim "$K" git rm --cached .env.local
run kim "$K" git status --short
run kim "$K" git check-ignore -v .env.local

echo "== setup: start again with a fresh repo"
rm -rf "$K" "$L" "$P"
newrepo
project "$K"
quiet kim "$K" git init -q
run kim "$K" ls -a
run kim "$K" git status --short
echo "== gitignore-next: create-next-app's .gitignore"
run kim "$K" "cp $TOOLS/start/next-gitignore.txt .gitignore"
run kim "$K" "cp $TOOLS/start/env.example.txt .env.example"
run kim "$K" git status --short
run kim "$K" git check-ignore -v .env.local .env.example certs/x.cert
echo "== gitignore-ours"
run kim "$K" "cp $TOOLS/start/gitignore.txt .gitignore"
run kim "$K" git status --short
run kim "$K" git check-ignore -v .env.local .env.example
run kim "$K" git check-ignore -v .env.local .env.example certs/x.cert node_modules .next
echo "== files"
run kim "$K" "cp $TOOLS/start/readme.txt README.md"
run kim "$K" "mkdir -p .github && cp $TOOLS/start/pr_template.txt .github/pull_request_template.md"
run kim "$K" git status --short
run kim "$K" git status --short -uall

echo "== first-push"
run kim "$K" git add .
run kim "$K" git commit -m '"chore: 팀 프로젝트 첫 세팅"'
run kim "$K" git remote add origin $URL
run kim "$K" git remote -v
run kim "$K" git push origin main
run kim "$K" git log --oneline origin/main

echo "== protect: main now needs a pull request with one approval"
touch "$GHROOT/protect-main"
run lee "$W/lee/practice" git clone $URL
run lee "$L" ls -a
run lee "$L" ls certs
run lee "$L" cp .env.example .env.local
run lee "$L" git status
run lee "$L" "echo 'export default function Menu() { return <h1>메뉴</h1>; }' > app/menu.tsx"
run lee "$L" git add app/menu.tsx
run lee "$L" git commit -m '"feat: 메뉴 페이지 추가"'
run lee "$L" git push origin main
echo "== to-branch: lee moves the commit to a branch (06 case 8)"
run lee "$L" git branch feature/lee-menu
run lee "$L" git reset --hard HEAD~1
run lee "$L" git checkout feature/lee-menu
run lee "$L" git push origin feature/lee-menu
run lee "$L" git log --oneline

echo "== new-env: park adds a value the app needs"
quiet park "$W/park/practice" git clone -q $URL
run park "$P" git checkout -b feature/park-menu-api
run park "$P" "printf '\n# 메뉴 서버 주소\nMENU_API_URL=\n' >> .env.example"
run park "$P" git diff
run park "$P" git add .env.example
run park "$P" git commit -m '"chore: .env.example에 MENU_API_URL 추가"'

echo "== readme-first: the repo was made on GitHub with a README"
R=$W/kim/practice/readme-test
rm -rf "$GHROOT/kim/cafe-app.git" "$GHROOT/protect-main"; git init -q --bare -b main "$GHROOT/kim/cafe-app.git"
S=$W/kim/seed; quiet kim "$W/kim" git clone -q $URL seed
quiet kim "$S" "echo '# cafe-app' > README.md && git add README.md && GIT_AUTHOR_DATE=2026-12-01T09:00:00+09:00 GIT_COMMITTER_DATE=2026-12-01T09:00:00+09:00 git commit -q -m 'Initial commit' && git push -q origin main"
project "$R"; cp "$TOOLS/start/gitignore.txt" "$R/.gitignore"
quiet kim "$R" "git init -q && git add . && git commit -q -m 'chore: 팀 프로젝트 첫 세팅' && git remote add origin $URL"
run kim "$R" git push origin main
run kim "$R" git pull origin main
run kim "$R" git pull origin main --allow-unrelated-histories --no-edit
run kim "$R" git push origin main

} > "$W/out.txt"
cat "$W/out.txt"
cp "$W/out.txt" "$TOOLS/demo-output.txt"
{ echo "== versions"; git --version; python3 --version; } >> "$TOOLS/demo-output.txt"
