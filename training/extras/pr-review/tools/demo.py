"""Runs every command of the deck as kim, lee or park and prints what stays on screen (see tools/demo.sh).
Three people share kim/team-intro on the mock GitHub. Each has a home folder and a gh token (GH_TOKEN).
Clicks on the GitHub web page (Commit suggestion) are done the way GitHub does them: a commit pushed to
the PR branch by a separate clone. Commit dates are fixed, so hashes are the same on every run."""
import os, shutil, subprocess, sys, urllib.request, ssl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import run

R = os.environ["GH_DEMO_REPOS"]
CA = os.environ["GH_DEMO_CA"]
BARE = R + "/kim/team-intro.git"
URL = "https://github.com/kim/team-intro.git"
CLOCK = [0]


def env_for(who):
    CLOCK[0] += 1
    t = f"2026-12-17T10:{CLOCK[0] // 60:02d}:{CLOCK[0] % 60:02d}+09:00"
    return {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": f"/home/{who}", "TERM": "xterm", "LANG": "C.UTF-8",
            "SSL_CERT_FILE": CA, "GIT_SSL_CAINFO": CA, "GH_TOKEN": f"gho_{who}", "BROWSER": "true",
            "GH_NO_UPDATE_NOTIFIER": "1", "GH_PROMPT_DISABLED": "1", "NO_COLOR": "1", "GIT_PAGER": "cat", "GH_PAGER": "cat",
            "PAGER": "cat", "GIT_TERMINAL_PROMPT": "0", "GIT_MERGE_AUTOEDIT": "no",
            "GIT_AUTHOR_DATE": t, "GIT_COMMITTER_DATE": t}


def sh(who, c, cwd=None):
    subprocess.run(c, shell=True, cwd=cwd or f"/home/{who}", check=True, env=env_for(who))


def show(who, cwd, cmd):
    out, rc = run(cwd, cmd, env_for(who))
    home = f"/home/{who}"
    p = "~" + cwd[len(home):] if cwd.startswith(home) else cwd
    print(f"\n$ [{who} {p}] {cmd}")
    print("\n".join(out))
    print(f"[rc={rc}]")


def protect():
    ctx = ssl.create_default_context(cafile=CA)
    ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT   # the demo CA is a bare openssl one
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ctx))
    opener.open(urllib.request.Request("https://github.com/_demo/protect", method="POST", data=b"")).read()


def web_commit(branch, script, msg, trailer=None):
    """A commit made on the GitHub page (Commit suggestion): author kim, committer GitHub."""
    w = "/tmp/web-edit"
    shutil.rmtree(w, ignore_errors=True)
    e = env_for("kim")
    e.update(GIT_AUTHOR_NAME="kim", GIT_AUTHOR_EMAIL="kim@example.com", GIT_COMMITTER_NAME="GitHub", GIT_COMMITTER_EMAIL="noreply@github.com")
    subprocess.run(f"git clone -q -b {branch} {BARE} {w}", shell=True, check=True, env=e)
    subprocess.run(script, shell=True, cwd=w, check=True, env=e)
    full = msg + (f"\n\nCo-authored-by: {trailer}" if trailer else "")
    subprocess.run(["git", "add", "-A"], cwd=w, check=True, env=e)
    subprocess.run(["git", "commit", "-q", "-m", full], cwd=w, check=True, env=e)
    subprocess.run(f"git push -q origin {branch}", shell=True, cwd=w, check=True, env=e)
    shutil.rmtree(w)


README0 = "# team-intro\n\n우리 팀 소개 페이지예요.\n"
LINKS = "\n## 팀원\n\n- [kim](kim.md)\n- [lee](lee.md)\n- [park](prak.md)\n"
RULES = "\n## 모임 규칙\n\n- 모임은 매주 화요일 저녁 8시예요.\n- 늦으면 단톡방에 먼져 알려요.\n- 회의록은 돌아가며 써요.\n"

# ---------- setup (not shown): team-intro as 11 left it ----------
for who in ("kim", "lee", "park"):
    os.makedirs(f"/home/{who}/practice", exist_ok=True)
    sh(who, f"git config --global user.name {who} && git config --global user.email {who}@example.com && "
            "git config --global init.defaultBranch main && git config --global pull.rebase false")
os.makedirs(R + "/kim", exist_ok=True)
sh("kim", f"git init -q --bare -b main {BARE}")
sh("kim", f"git clone -q {URL} practice/team-intro 2>/dev/null")
K = "/home/kim/practice/team-intro"
sh("kim", f"printf '{README0}' > README.md && git add README.md && git commit -q -m 'docs: README 추가' && "
          "echo '# kim' > kim.md && git add kim.md && git commit -q -m 'feat: kim 소개 추가' && git push -q origin main", K)
sh("kim", "git checkout -q -b feature/kim-hobby && echo '취미: 등산' >> kim.md && git add kim.md && git commit -q -m 'feat: kim 취미 추가' && "
          "git push -q origin feature/kim-hobby && git checkout -q main && git merge -q --no-ff -m 'Merge pull request #2 from kim/feature/kim-hobby' feature/kim-hobby && "
          "git push -q origin main && git branch -q -d feature/kim-hobby && git push -q origin --delete feature/kim-hobby", K)
for who in ("lee", "park"):
    sh(who, f"git clone -q {URL} practice/team-intro 2>/dev/null")
L = "/home/lee/practice/team-intro"
P = "/home/park/practice/team-intro"
sh("lee", "echo '# lee' > lee.md && git add lee.md && git commit -q -m 'feat: lee 소개 추가' && git push -q origin main", L)
sh("park", "git pull -q origin main", P)
sh("kim", "git pull -q origin main", K)

print("== why: park's PR merged without a review")
sh("park", "git checkout -q -b feature/park-intro && echo '# park' > park.md && "
           f"printf '{LINKS}' >> README.md && git add park.md README.md && git commit -q -m 'docs: park 소개와 팀원 링크 추가' && "
           "git push -q origin feature/park-intro", P)
show("park", P, 'gh pr create --title "docs: park 소개와 팀원 링크 추가" --body "park.md를 만들고 README에 링크를 달았어요"')
show("kim", K, "gh pr merge 3 --merge")
show("kim", K, "git pull origin main")
show("kim", K, 'grep -n "park" README.md')
show("lee", L, "git pull origin main")
show("lee", L, "sed -i 's/prak.md/park.md/' README.md && git add README.md && git commit -m 'fix: park 링크 주소 고치기'")
show("lee", L, "git push origin main")
show("kim", K, "git pull origin main")
show("kim", K, "git log --oneline")

print("== part 1: kim opens a PR and asks lee")
show("kim", K, "git checkout -b feature/meeting-rules")
sh("kim", f"printf '{RULES}' >> README.md", K)
show("kim", K, "git diff")
show("kim", K, "git add README.md && git commit -m 'docs: 모임 규칙 추가'")
show("kim", K, "git push origin feature/meeting-rules")
show("kim", K, 'gh pr create --title "docs: 모임 규칙 추가" --body "README에 모임 규칙 세 줄을 적었어요" --reviewer lee')
show("kim", K, "gh pr view 4")

print("== part 2: lee reviews")
show("lee", L, "gh pr status")
show("lee", L, "gh pr checkout 4")
show("lee", L, "git branch")
show("lee", L, "tail -4 README.md")
show("lee", L, 'gh pr review 4 --request-changes -b "오타 하나와 장소 한 줄을 댓글로 남겼어요"')
show("kim", K, "gh pr view 4")

print("== part 3: kim applies the suggestion on the web, then fixes the rest")
web_commit("feature/meeting-rules", "sed -i 's/먼져/먼저/' README.md", "fix: 먼져를 먼저로 고치기", "lee <lee@example.com>")
# the trap first, on a copy of kim's folder: commit and push without pulling the suggestion commit
TRAP = "/home/kim/practice/trap/team-intro"
os.makedirs(os.path.dirname(TRAP))
shutil.copytree(K, TRAP, symlinks=True)
sh("kim", "echo '- 장소는 온라인 회의방이에요.' >> README.md", TRAP)
show("kim", TRAP, "git add README.md && git commit -m 'docs: 모임 장소 추가'")
show("kim", TRAP, "git push origin feature/meeting-rules")
show("kim", TRAP, "git pull origin feature/meeting-rules")
show("kim", TRAP, "git log --oneline -4")
shutil.rmtree("/home/kim/practice/trap")
# the right order in kim's real folder
show("kim", K, "git pull origin feature/meeting-rules")
show("kim", K, "git log --oneline -3")
sh("kim", "echo '- 장소는 온라인 회의방이에요.' >> README.md", K)
show("kim", K, "git diff")
show("kim", K, "git add README.md && git commit -m 'docs: 모임 장소 추가'")
show("kim", K, "git push origin feature/meeting-rules")
show("kim", K, "git log --oneline -4")

print("== part 3b: lee approves, kim merges")
show("lee", L, "git pull origin feature/meeting-rules")
show("lee", L, "gh pr review 4 --approve")
show("kim", K, "gh pr view 4")
show("kim", K, "gh pr merge 4 --merge")
show("kim", K, "git checkout main")
show("kim", K, "git pull origin main")
show("kim", K, "git log --oneline -5")

print("== part 4: draft PR, then a protected main")
protect()
show("kim", K, "git checkout -b feature/kim-photo")
sh("kim", "echo '사진: 준비 중' >> kim.md", K)
show("kim", K, "git add kim.md && git commit -m 'docs: kim 사진 자리 추가'")
show("kim", K, "git push origin feature/kim-photo")
show("kim", K, 'gh pr create --draft --title "docs: kim 사진 자리 추가" --body "사진은 다음 주에 넣을게요"')
show("kim", K, "gh pr view 5")
show("kim", K, "gh pr ready 5")
show("kim", K, "gh pr edit 5 --add-reviewer lee")
show("kim", K, "gh pr merge 5 --merge")
show("kim", K, "gh pr status")
show("lee", L, "gh pr review 5 --approve")
show("kim", K, "gh pr merge 5 --merge")
