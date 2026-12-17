#!/usr/bin/env bash
# Runs every git command the deck "Windows와 Mac이 섞인 팀" shows and writes the real output to
# tools/demo-output.txt, which tools/gen.py reads. Everything happens in a mktemp -d folder.
#
# How each computer is played on one Linux machine (git 2.43):
#   GitHub              a bare repository; its path is printed as https://github.com/kim/<repo> at the end
#   kim (Mac)           HOME of its own, core.autocrlf input, core.ignorecase true
#   lee (Windows)       HOME of its own, core.filemode false (Windows has no executable bit);
#                       core.autocrlf is unset at first (CRLF is saved by "the Windows editor", here printf)
#   Mac's case-insensitive disk
#                       Linux disks tell Menu.tsx and menu.tsx apart. After kim renames Menu.tsx to menu.tsx,
#                       a hard link puts the old name back on the same file, so both names open one file,
#                       like on APFS or NTFS. With core.ignorecase true, git then sees what a Mac sees.
#   Linux deploy        a fresh clone built with Next.js from training/site/node_modules (no install),
#                       only when that folder exists. See build_next() below.
# Commit dates are fixed so the hashes come out the same on every run.
# Usage: bash tools/demo.sh            (writes tools/demo-output.txt)
set -u
TOOLS=$(cd "$(dirname "$0")" && pwd)
SITE_NM=$(cd "$TOOLS/../../.." && pwd)/site/node_modules
OUTFILE="$TOOLS/demo-output.txt"
ROOT=$(mktemp -d /tmp/mixed-os-demo.XXXXXX)
LOG="$ROOT/log.txt"
export LC_ALL=C.UTF-8 NO_COLOR=1 GIT_PAGER=cat PAGER=cat GIT_CONFIG_NOSYSTEM=1
TICK=0
tick() { TICK=$((TICK + 60)); export GIT_AUTHOR_DATE="2026-12-17T10:00:00+09:00" GIT_COMMITTER_DATE="@$((1797490800 + TICK)) +0900"; }
tick

who() {  # who NAME : switch to that person's HOME
  export HOME="$ROOT/$1"
  mkdir -p "$HOME/practice"
}
setup_person() {  # setup_person NAME
  who "$1"
  git config --global user.name "$1"
  git config --global user.email "$1@example.com"
  git config --global init.defaultBranch main
  git config --global pull.rebase false
}
block() { echo; echo "### $1"; }
run() { echo "\$ $*"; eval "$@" 2>&1; echo "@rc $?"; }

{
setup_person kim
setup_person lee
mkdir -p "$ROOT/github"
git init -q --bare "$ROOT/github/team-intro.git"
git init -q --bare "$ROOT/github/cafe-app.git"

# ---------- kim makes team-intro (not shown) ----------
who kim
cd "$HOME/practice"
git clone -q "$ROOT/github/team-intro.git" team-intro 2>/dev/null
cd team-intro
printf '# team-intro\n\n- kim: 메뉴 화면\n- lee: 주문 화면\n- park: 결제 화면\n' > README.md
git add README.md; tick; git commit -q -m "docs: 역할 나누기"; git push -q origin main 2>/dev/null

# ---------- part 1: lee edits one line in a Windows editor (CRLF) ----------
who lee
cd "$HOME/practice"
git clone -q "$ROOT/github/team-intro.git" team-intro 2>/dev/null
cd team-intro
# the Windows editor saves every line with CRLF, and lee changed one line
printf '# team-intro\r\n\r\n- kim: 메뉴 화면\r\n- lee: 주문 화면, 영수증\r\n- park: 결제 화면\r\n' > README.md
block why
run git status
run git diff --stat
run git diff
block cat
run cat -A README.md
run file README.md
block autocrlf-true
run git config --global core.autocrlf true
run git config --global core.autocrlf
run git diff --stat
run git diff
block warn-lf
run 'echo "안녕하세요, lee예요" > lee.md'
run git add lee.md
run git add README.md
rm lee.md; git reset -q
git config --global --unset core.autocrlf

who kim
cd "$HOME/practice/team-intro"
block warn-crlf
run git config --global core.autocrlf input
printf '아메리카노 4500\r\n라테 5000\r\n' > menu.txt
run file menu.txt
run git add menu.txt
git reset -q; rm menu.txt

# ---------- part 2: lee pushed CRLF, kim fixes the repo with .gitattributes ----------
who lee
cd "$HOME/practice/team-intro"
git add README.md; tick; git commit -q -m "docs: lee 역할에 영수증 추가"; git push -q origin main 2>/dev/null
who kim
cd "$HOME/practice/team-intro"
git pull -q origin main 2>/dev/null
block eol-before
run git ls-files --eol
printf '* text=auto eol=lf\n*.bat text eol=crlf\n*.png binary\n' > .gitattributes
block attrs
run cat .gitattributes
run git add .gitattributes
run git add --renormalize .
run git status
tick
run git commit -m '"chore: 줄 끝을 LF로 맞추기"'
run git ls-files --eol
run git push origin main
block lee-after
who lee
cd "$HOME/practice/team-intro"
git config --global core.autocrlf true
run git pull origin main
run git ls-files --eol
run cat -A README.md
printf '# team-intro\r\n\r\n- kim: 메뉴 화면\r\n- lee: 주문 화면, 영수증\r\n- park: 결제 화면, 쿠폰\r\n' > README.md
run git diff --stat
git checkout -q -- README.md
git config --global --unset core.autocrlf

# ---------- part 3: file name case (cafe-app, Next.js) ----------
who kim
cd "$HOME/practice"
git clone -q "$ROOT/github/cafe-app.git" cafe-app 2>/dev/null
cd cafe-app
git config core.ignorecase true          # what git clone sets on a Mac by itself
mkdir -p app components
printf 'export default function RootLayout({ children }: { children: React.ReactNode }) {\n  return (\n    <html lang="ko">\n      <body>{children}</body>\n    </html>\n  );\n}\n' > app/layout.tsx
printf 'import Menu from "@/components/Menu";\n\nexport default function Home() {\n  return <Menu />;\n}\n' > app/page.tsx
printf 'export default function Menu() {\n  return <h1>오늘의 메뉴</h1>;\n}\n' > components/Menu.tsx
printf '{\n  "name": "cafe-app",\n  "private": true,\n  "scripts": { "build": "next build" }\n}\n' > package.json
printf '{\n  "compilerOptions": {\n    "target": "ES2022",\n    "lib": ["dom", "esnext"],\n    "jsx": "react-jsx",\n    "module": "esnext",\n    "moduleResolution": "bundler",\n    "strict": true,\n    "skipLibCheck": true,\n    "noEmit": true,\n    "isolatedModules": true,\n    "paths": { "@/*": ["./*"] }\n  },\n  "include": ["**/*.ts", "**/*.tsx"],\n  "exclude": ["node_modules"]\n}\n' > tsconfig.json
git add app/layout.tsx app/page.tsx components/Menu.tsx package.json tsconfig.json
tick; git commit -q -m "feat: 메뉴 화면"; git push -q origin main 2>/dev/null
block case-ignore
run git config core.ignorecase
run ls components
# kim renames the file in Finder; on a Mac both names now open the same file
mv components/Menu.tsx components/menu.tsx; ln components/menu.tsx components/Menu.tsx
sed -i 's#@/components/Menu"#@/components/menu"#' app/page.tsx
run git status
run git ls-files components
run git add app/page.tsx
tick
run git commit -m '"refactor: 컴포넌트 파일 이름을 소문자로"'
run git push origin main
block case-fix
run git mv components/Menu.tsx components/menu.tsx
run git status
tick
run git commit -m '"fix: Menu.tsx 이름을 menu.tsx로 바꾸기"'
run git ls-files components
} > "$LOG" 2>&1

build_next() {  # build_next DIR : next build in DIR, Next.js taken from training/site (nothing installed)
  [ -d "$SITE_NM/next" ] || { echo "(training/site/node_modules has no next; build skipped)"; return; }
  ( cd "$1" && ln -s "$SITE_NM" node_modules \
    && printf 'export default { turbopack: { root: "/" } };\n' > next.config.mjs \
    && echo "\$ npm run build" && NEXT_TELEMETRY_DISABLED=1 timeout 600 node node_modules/next/dist/bin/next build 2>&1 | sed 's/\x1b\[[0-9;]*m//g'; echo "@rc ${PIPESTATUS[0]}" )
}
{
echo; echo "### deploy-fail"
git clone -q "$ROOT/github/cafe-app.git" "$ROOT/deploy-1" 2>/dev/null
( cd "$ROOT/deploy-1" && git checkout -q 1>/dev/null 2>&1; ls components | sed 's/^/# repo: components\//' )
build_next "$ROOT/deploy-1"
} >> "$LOG" 2>&1

{
who kim
cd "$HOME/practice/cafe-app"
git push -q origin main 2>/dev/null
echo; echo "### deploy-ok"
git clone -q "$ROOT/github/cafe-app.git" "$ROOT/deploy-2" 2>/dev/null
build_next "$ROOT/deploy-2" | grep -E '^\$|Compiled|Next.js|@rc|Route|○ /'

# ---------- part 4: executable bit ----------
who lee
cd "$HOME/practice/team-intro"
git config core.filemode false           # what git clone sets on Windows by itself
printf '#!/usr/bin/env bash\necho "준비 끝"\n' > setup.sh
chmod +x setup.sh
block chmod-lee
run git config core.filemode
run git add setup.sh
tick
run git commit -m '"chore: 준비 스크립트 추가"'
git push -q origin main 2>/dev/null
block chmod-kim
who kim
cd "$HOME/practice/team-intro"
run git pull origin main
# an interactive bash, so the message reads as it does in a terminal (no script name, no line number)
echo '$ ./setup.sh'; bash --norc --noprofile -i 2>&1 <<< './setup.sh' | grep 'Permission denied'; echo '@rc 126'
run bash setup.sh
block chmod-fix
who lee
cd "$HOME/practice/team-intro"
run git update-index --chmod=+x setup.sh
run git status
tick
run git commit -m '"fix: setup.sh에 실행 권한 주기"'
run git push origin main
block chmod-after
who kim
cd "$HOME/practice/team-intro"
run git pull origin main
run ./setup.sh
run git ls-files -s setup.sh
} >> "$LOG" 2>&1

# GitHub's address instead of the bare repository path; the deploy folders as the project folder
sed -e "s#$ROOT/github/#https://github.com/kim/#g" \
    -e "s#\.$ROOT/deploy-[12]/#./#g" -e "s#\[project\]$ROOT/deploy-[12]#[project]#g" "$LOG" > "$OUTFILE"
echo "git $(git --version | cut -d' ' -f3), wrote $OUTFILE"
rm -rf "$ROOT"
