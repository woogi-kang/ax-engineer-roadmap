#!/usr/bin/env bash
# Runs every git command the deck "push한 뒤 되돌리기" shows, in throwaway repos, and saves the
# commands with their real output to tools/demo-output.txt (gen.py reads that file).
# GitHub is a local bare repo reached through https://github.com/kim/team-intro.git; kim, lee, park
# and "web" (the GitHub web buttons, pressed by kim) each get their own HOME and clone.
# Dates are fixed, so the hashes come out the same on every run.
# Usage: bash tools/demo.sh            (writes tools/demo-output.txt)
#        bash tools/demo.sh /tmp/undo  (keeps the work folder there)
set -e
TOOLS=$(cd "$(dirname "$0")" && pwd)
D=${1:-$(mktemp -d)}
rm -rf "$D"; mkdir -p "$D"
OUTFILE="$TOOLS/demo-output.txt"
exec > "$OUTFILE" 2>&1
export LANG=C.UTF-8 LC_ALL=C.UTF-8
URL=https://github.com/kim/team-intro.git
CAFE=https://github.com/kim/cafe-app.git
git init -q --bare -b main "$D/github.git"
git init -q --bare -b main "$D/cafe.git"
# The editor that `git revert` opens: keep a copy of the message, then save it as it is (like :wq).
cat > "$D/editor.sh" <<'ED'
#!/bin/sh
cp "$1" "$(dirname "$0")/last-editor.txt"
ED
chmod +x "$D/editor.sh"
export GIT_EDITOR="$D/editor.sh"
n=0
t() { n=$((n+1)); local d="2026-12-01T10:$(printf %02d $n):00+09:00"; export GIT_AUTHOR_DATE=$d GIT_COMMITTER_DATE=$d; }
who() {
  export HOME="$D/home-$1"; mkdir -p "$HOME"
  if [ ! -f "$HOME/.gitconfig" ]; then
    local nm=$1; [ "$1" = web ] && nm=kim
    git config --global user.name "$nm"; git config --global user.email "$nm@example.com"
    git config --global init.defaultBranch main; git config --global core.pager cat; git config --global log.decorate short
    git config --global pull.rebase false
    git config --global url."$D/github.git".insteadOf "$URL"
    git config --global url."$D/cafe.git".insteadOf "$CAFE"
  fi
  mkdir -p "$D/$1"; cd "$D/$1"; [ -d team-intro ] && cd team-intro
  echo; echo "##### $1"
}
clean() { sed "s#$D/github-f.git#$URL#g; s#$D/github.git#$URL#g; s#$D/cafe.git#$CAFE#g; s#$D/github-f#${URL%.git}#g; s#$D/github#${URL%.git}#g; s#$D/cafe#${CAFE%.git}#g; s#$D#/tmp/undo#g"; }
r() { echo "\$ $*"; eval "$@" 2>&1 | clean || true; }
step() { echo; echo "=== $*"; }
editor() { echo "--- editor"; clean < "$D/last-editor.txt"; echo "--- /editor"; }
h() { git log --format=%h -1 --grep="$1" --fixed-strings; }   # short hash of the newest commit whose message has $1

# ---------- setup (not on the slides): team-intro like 06 ----------
who kim; t
git init -q -b main "$D/seed"; cd "$D/seed"; echo "# team-intro" > README.md; git add README.md; git commit -q -m "Initial commit"
git push -q "$D/github.git" main 2>/dev/null
for p in kim lee park web; do who $p; git clone -q $URL; done
who kim; echo "안녕하세요, kim이에요" > kim.md; t; git add kim.md; git commit -q -m "docs: kim 자기소개 추가"; git push -q origin main
who lee; git pull -q origin main; echo "안녕하세요, lee예요" > lee.md; t; git add lee.md; git commit -q -m "docs: lee 자기소개 추가"; git push -q origin main
who kim; git pull -q origin main; printf '# 깃벗 팀\n' > README.md; t; git add README.md; git commit -q -m "docs: 팀 이름을 깃벗으로 정하기"; git push -q origin main
who lee; git pull -q origin main; printf '# 깃벗 팀 (3명)\n' > README.md; t; git add README.md; git commit -q -m "docs: 팀 이름 뒤에 인원 적기"; git push -q origin main
who park; git pull -q origin main
who kim; git pull -q origin main

step "bad kim: 지우면 안 되는 lee.md를 지우고 push"
r ls
r rm lee.md
t; r git add lee.md
r git commit -m '"chore: 안 쓰는 파일 정리"'
r git push origin main

step "why lee: pull 했더니 lee.md가 사라짐"
who lee
r git pull origin main
r ls
who park; git pull -q origin main

# ---------- side world for part 4 (copied now, before the revert) ----------
git clone -q --bare "$D/github.git" "$D/github-f.git"
mkdir -p "$D/f-kim" "$D/f-lee"
cp -r "$D/kim/team-intro" "$D/f-kim/"; cp -r "$D/lee/team-intro" "$D/f-lee/"
(cd "$D/f-kim/team-intro" && git remote set-url origin "$D/github-f.git")
(cd "$D/f-lee/team-intro" && git remote set-url origin "$D/github-f.git")

# ---------- part 1: one revert ----------
who kim
step "find kim: 기록에서 실수한 커밋 찾기"
r git log --oneline
X=$(h "chore: 안 쓰는 파일 정리")
r git show $X

step "edit kim: --no-edit 없이 치면 편집기가 열려요 (복사본에서)"
mkdir -p "$D/kim-edit"; cp -r "$D/kim/team-intro" "$D/kim-edit/"; cd "$D/kim-edit/team-intro"
# git revert opens the editor by default only in a terminal; a script has none, so --edit asks for it.
t; echo "\$ git revert $X"; git revert --edit $X 2>&1 | clean
editor
n=$((n-1))
step "noedit kim: --no-edit"
cd "$D/kim/team-intro"
t; r git revert --no-edit $X
r ls

step "record kim: revert 커밋이 남기는 기록"
r git log --oneline
r git log -1

step "push kim: push"
r git push origin main
step "pull lee: pull 하면 lee.md가 돌아와요"
who lee
r git pull origin main
r ls

# ---------- part 2: several commits, conflicts ----------
step "multi-setup park: 공지 커밋 두 개"
who park
r git pull origin main
r 'echo "공지: 금요일 발표" > notice.md'
t; r git add notice.md; r git commit -m '"feat: 공지 추가"'
r 'echo "장소: 3층 회의실" >> notice.md'
t; r git add notice.md; r git commit -m '"docs: 공지에 장소 적기"'
r git push origin main
step "multi park: 두 커밋을 한 번에 되돌리기 (새 것부터)"
r git log --oneline
A=$(h "feat: 공지 추가"); B=$(h "docs: 공지에 장소 적기")
t; r git revert --no-edit $B $A
r git log --oneline
r ls
r git push origin main

step "conflict kim: 오래된 커밋을 되돌리다 충돌"
who kim
r git pull origin main
r cat README.md
r git log --oneline
N=$(h "docs: 팀 이름을 깃벗으로 정하기")
t; r git revert --no-edit $N
r git status
r cat README.md
step "abort kim: --abort로 그만두기 (복사본에서 확인)"
mkdir -p "$D/kim-abort"; cp -r "$D/kim/team-intro" "$D/kim-abort/"; cd "$D/kim-abort/team-intro"
r git revert --abort
r git status
r cat README.md
cd "$D/kim/team-intro"
step "resolve kim: 고치고 add, --continue"
r "printf '# team-intro (3명)\n' > README.md"
r git add README.md
echo "\$ git revert --continue"; git revert --continue --edit 2>&1 | clean || git revert --continue 2>&1 | clean
editor
r git log --oneline
r git push origin main

# ---------- part 3: merge commit and the PR Revert button ----------
step "pr-setup lee: 브랜치에서 메뉴판 두 커밋, push"
who lee
r git pull origin main
r git checkout -b feature/menu
r 'echo "# 메뉴판" > menu.md'
t; r git add menu.md; r git commit -m '"feat: 메뉴판 추가"'
r 'echo "아메리카노 4500" >> menu.md'
t; r git add menu.md; r git commit -m '"feat: 메뉴판에 가격 적기"'
r git push origin feature/menu
step "pr-merge web: PR #3 Create a merge commit (GitHub이 하는 일)"
who web
git pull -q origin main
r git fetch origin
t; r git merge --no-ff origin/feature/menu -m '"Merge pull request #3 from kim/feature/menu"'
r git push origin main
step "merge-pull kim: PR이 합쳐진 main 받기"
who kim
r git pull origin main
r git log --oneline
M=$(h "Merge pull request #3")
step "merge-err kim: merge 커밋을 -m 없이 되돌리면 (복사본)"
mkdir -p "$D/kim-cmd"; cp -r "$D/kim/team-intro" "$D/kim-cmd/"; cd "$D/kim-cmd/team-intro"
r git revert --no-edit $M
r git log -1 $M
step "merge-m1 kim: -m 1 (복사본)"
t; r git revert -m 1 --no-edit $M
r git log -1
r ls
n=$((n-1))

step "button web: Revert 버튼이 하는 일 (새 브랜치, 되돌리는 커밋, 새 PR #4, Merge)"
who web
git pull -q origin main
r git checkout -b revert-3-feature/menu
t; r git revert -m 1 --no-edit $M
r git push origin revert-3-feature/menu
r git checkout main
t; r git merge --no-ff revert-3-feature/menu -m '"Merge pull request #4 from kim/revert-3-feature/menu"'
r git push origin main
step "button-pull kim: Revert PR이 합쳐진 main 받기"
who kim
r git pull origin main
r git log --oneline
r ls

# ---------- part 5: bring it back ----------
step "remerge lee: 고친 뒤 브랜치를 다시 합쳐도 안 돌아와요"
who lee
r git checkout main
r git pull origin main
r ls
r git merge feature/menu
r ls
R=$(h 'Revert "Merge pull request #3')
step "rerevert lee: revert 커밋을 다시 revert"
r git log --oneline
t; r git revert --no-edit $R
r ls
r cat menu.md
r git log -1
r git push origin main

# ---------- part 4: reset + push in the side world (copied right after the bad push) ----------
step "reset kim: push한 커밋을 reset으로 지우고 push"
export HOME="$D/home-kim"; cd "$D/f-kim/team-intro"; echo; echo "##### kim (side)"
r git log --oneline
r git reset --hard HEAD~1
r git log --oneline
r git push origin main
step "force-lee lee: 그 사이 lee가 사라진 lee.md를 다시 만들어 push"
export HOME="$D/home-lee"; cd "$D/f-lee/team-intro"; echo; echo "##### lee (side)"
r 'echo "안녕하세요, lee예요" > lee.md'
t; r git add lee.md; r git commit -m '"docs: lee 자기소개 다시 추가"'
r git push origin main
step "force kim: git push --force (수업에서 쓰지 않아요)"
export HOME="$D/home-kim"; cd "$D/f-kim/team-intro"; echo; echo "##### kim (side)"
r git push --force origin main
step "force-after lee: lee가 GitHub을 보면"
export HOME="$D/home-lee"; cd "$D/f-lee/team-intro"; echo; echo "##### lee (side)"
r git fetch origin
r git log --oneline origin/main
r git log --oneline

# ---------- real situations: a secret, and pushed or not ----------
step "secret kim: 비밀 값을 push한 뒤 revert"
who kim
mkdir -p "$D/kim/practice"; cd "$D/kim/practice"
git init -q cafe-app; cd cafe-app; git remote add origin $CAFE
echo "# 우리 카페" > README.md; t; git add README.md; git commit -q -m "docs: README 추가"; git push -q origin main
r 'echo "PAYMENT_KEY=sk_test_51Hx9demo0000" > .env'
t; r git add .env; r git commit -m '"feat: 결제 키 설정 추가"'
r git push origin main
S=$(h "feat: 결제 키 설정 추가")
t; r git revert --no-edit $S
r git push origin main
r ls -a
r git show $S

step "pushed kim: push 했는지 헷갈릴 때"
r 'echo "영업시간: 9시~21시" >> README.md'
t; r git add README.md; r git commit -m '"docs: 영업시간 적기"'
r git fetch origin
r git log --oneline
r git log --oneline origin/main
echo; echo "=== versions"; git --version
