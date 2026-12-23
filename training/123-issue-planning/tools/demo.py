"""Runs the deck's commands as kim, lee and park against tools/mock_github.py and prints what stays on screen.

Each command is printed as a block that tools/gen.py reads back from tools/demo-output.txt:
    ### key
    $ [user ~/practice/cafe-app] command
    ...screen lines...
    [rc=0]
Phase "before" is the team without issues (two people build the same menu page). Phase "main" is the
same team working from issues. Run through tools/demo.sh, which starts the mock in its own namespace.
"""
import os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import run

PHASE = sys.argv[1]
R = os.environ["GH_DEMO_REPOS"]
CA = os.environ["GH_DEMO_CA"]
BARE = f"{R}/kim/cafe-app.git"
STAMP = "2026-12-01T09:00:00+09:00"   # fixed dates, so commit hashes come out the same every run


def env(u):
    return {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": f"/home/{u}", "TERM": "xterm", "LANG": "C.UTF-8",
            "SSL_CERT_FILE": CA, "GIT_SSL_CAINFO": CA, "GH_TOKEN": f"gho_{u}", "GH_NO_UPDATE_NOTIFIER": "1",
            "GH_PROMPT_DISABLED": "1", "NO_COLOR": "1", "GIT_PAGER": "cat", "GH_PAGER": "cat", "PAGER": "cat",
            "GIT_TERMINAL_PROMPT": "0", "GIT_AUTHOR_DATE": STAMP, "GIT_COMMITTER_DATE": STAMP}


def sh(c, cwd, u="kim"):
    subprocess.run(c, shell=True, cwd=cwd, check=True, env=env(u))


def repo(u):
    return f"/home/{u}/practice/cafe-app"


def show(key, u, cmd, cwd=None):
    cwd = cwd or repo(u)
    out, rc = run(cwd, cmd, env(u))
    print(f"\n### {key}\n$ [{u} ~{cwd[len('/home/' + u):]}] {cmd}")
    print("\n".join(out))
    print(f"[rc={rc}]", flush=True)


def write(u, path, text):
    full = os.path.join(repo(u), path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write(text)


# ---------- the team repo on "GitHub" and three clones (not shown) ----------
os.makedirs(f"{R}/kim")
sh(f"git init -q --bare -b main {BARE}", "/")
for u in ("kim", "lee", "park"):
    os.makedirs(f"/home/{u}/practice")
    sh(f"git config --global user.name {u} && git config --global user.email {u}@example.com && "
       "git config --global init.defaultBranch main && git config --global pull.rebase false", f"/home/{u}", u)
seed = "/home/kim/seed"
sh(f"git clone -q {BARE} {seed} 2>/dev/null", "/home/kim")
with open(f"{seed}/README.md", "w") as f:
    f.write("# cafe-app\n\n우리 카페 주문 앱이에요.\n")
os.makedirs(f"{seed}/app")
with open(f"{seed}/app/page.tsx", "w") as f:
    f.write("export default function Home() {\n  return <h1>우리 카페</h1>;\n}\n")
sh("git add README.md app/page.tsx && git commit -q -m 'chore: 프로젝트 시작' && git push -q origin main", seed)
if PHASE == "main":
    sh("git branch dev && git push -q origin dev", seed)
shutil.rmtree(seed)
for u in ("kim", "lee", "park"):
    sh(f"git clone -q https://github.com/kim/cafe-app.git 2>/dev/null", f"/home/{u}/practice", u)

MENU_KIM = "export default function MenuPage() {\n  return <ul><li>아메리카노 4,500원</li></ul>;\n}\n"
MENU_LEE = "const menus = [{ name: '아메리카노', price: 4500 }];\n\nexport default function MenuPage() {\n  return <ul>{menus.map((m) => <li key={m.name}>{m.name}</li>)}</ul>;\n}\n"

if PHASE == "before":
    print("== phase before")
    show("b-issue", "kim", 'gh issue create --title "메뉴 목록 화면 만들기" --body "메뉴 이름과 가격을 보여 줘요"')
    sh("git checkout -q -b feature/menu", repo("kim"))
    write("kim", "app/menu/page.tsx", MENU_KIM)
    sh("git add app/menu/page.tsx && git commit -q -m 'feat: 메뉴 목록 화면' && git push -q origin feature/menu 2>/dev/null", repo("kim"), "kim")
    show("b-pr-kim", "kim", 'gh pr create --title "feat: 메뉴 목록 화면" --body "메뉴 목록을 만들었어요"')
    sh("git checkout -q -b feature/menu-list", repo("lee"), "lee")
    write("lee", "app/menu/page.tsx", MENU_LEE)
    sh("git add app/menu/page.tsx && git commit -q -m 'feat: 메뉴 목록 화면' && git push -q origin feature/menu-list 2>/dev/null", repo("lee"), "lee")
    show("b-pr-lee", "lee", 'gh pr create --title "feat: 메뉴 목록 화면" --body "메뉴 목록 만들었어요"')
    show("b-pr-list", "kim", "gh pr list")
    show("b-approve", "kim", "gh pr review 3 --approve")
    show("b-merge", "kim", "gh pr merge 3 --squash")
    show("b-issue-list", "kim", "gh issue list")
    sys.exit(0)

print("== phase main")
# two issues from before today (not shown)
sh('gh issue create --title "README에 팀 규칙 적기" --body "브랜치 이름, 커밋 메시지 규칙" --assignee kim --label documentation >/dev/null', repo("kim"))
sh('gh issue create --title "첫 화면 만들기" --body "가게 이름과 메뉴 보기 버튼" --assignee park --label enhancement >/dev/null', repo("kim"))

# part 1 and 2: a good issue, assignee and label
write("kim", "../menu-list.md", "메뉴 목록 화면을 만들어요.\n\n## 할 일\n- [ ] 메뉴 데이터 만들기 (이름, 가격)\n- [ ] /menu 화면에 카드로 보여 주기\n- [ ] 가격에 천 단위 쉼표 넣기\n\n## 완료 조건\n- /menu에서 메뉴 6개가 이름, 가격과 함께 보여요\n")
show("cat-body", "kim", "cat menu-list.md", "/home/kim/practice")
show("create", "kim", 'gh issue create --title "메뉴 목록 화면 만들기" --assignee lee --label enhancement --body-file ../menu-list.md')
show("list", "kim", "gh issue list")
show("list-lee", "kim", "gh issue list --assignee lee")
show("list-me", "lee", "gh issue list --assignee @me")
show("view", "lee", "gh issue view 3")

# part 3: branch, commit, PR with Closes, merge
show("branch", "lee", "git checkout -b feature/3-menu-list")
write("lee", "app/menu/page.tsx", MENU_LEE)
show("add", "lee", "git add app/menu/page.tsx")
show("commit", "lee", 'git commit -m "feat: 메뉴 목록 화면 추가 (#3)"')
show("push", "lee", "git push origin feature/3-menu-list")
show("pr-create", "lee", 'gh pr create --title "feat: 메뉴 목록 화면" --body "Closes #3"')
show("pr-view", "kim", "gh pr view 4")
show("approve", "kim", "gh pr review 4 --approve")
show("merge", "kim", "gh pr merge 4 --squash")
show("view-closed", "kim", "gh issue view 3")
show("list-after", "kim", "gh issue list")
show("list-closed", "kim", "gh issue list --state closed")

# trap: a PR into dev does not close its issue
sh("git checkout -q -b feature/2-home origin/dev 2>/dev/null", repo("park"), "park")
write("park", "app/page.tsx", "export default function Home() {\n  return (\n    <main>\n      <h1>우리 카페</h1>\n      <a href=\"/menu\">메뉴 보기</a>\n    </main>\n  );\n}\n")
sh("git add app/page.tsx && git commit -q -m 'feat: 첫 화면에 메뉴 보기 버튼 (#2)' && git push -q origin feature/2-home 2>/dev/null", repo("park"), "park")
show("dev-pr", "park", 'gh pr create --base dev --title "feat: 첫 화면" --body "Closes #2"')
show("dev-merge", "kim", "gh pr merge 5 --squash")
show("dev-view", "kim", "gh issue view 2")
show("dev-close", "kim", 'gh issue close 2 --comment "dev에 합쳤어요. #5 참고"')

# real case: a bug report
write("park", "../bug.md", "## 어떻게 하면 생기나요\n1. /menu에서 아메리카노를 담아요\n2. /cart로 가요\n\n## 기대한 것\n합계 4,500원\n\n## 실제로 본 것\n합계 0원\n")
show("bug-create", "park", 'gh issue create --title "장바구니 합계가 0원으로 보여요" --label bug --assignee park --body-file ../bug.md')
show("bug-list", "kim", "gh issue list --label bug")
show("bug-branch", "park", "git checkout -b fix/6-cart-total main")

# real case: an issue that is too big, split in three
sh('gh issue create --title "장바구니 기능 만들기" --assignee kim --label enhancement --body "담기, 수량, 합계, 비우기, 주문 버튼, 빈 장바구니 안내, 새로고침해도 남기" >/dev/null', repo("kim"))
show("split-1", "kim", 'gh issue create --title "장바구니에 메뉴 담기" --assignee kim --label enhancement --body "#7에서 나눴어요"')
show("split-2", "kim", 'gh issue create --title "장바구니 수량 바꾸기" --assignee lee --label enhancement --body "#7에서 나눴어요"')
show("split-3", "kim", 'gh issue create --title "주문하기 버튼" --assignee park --label enhancement --body "#7에서 나눴어요"')
show("split-close", "kim", 'gh issue close 7 --comment "#8, #9, #10으로 나눴어요"')
show("split-list", "kim", "gh issue list")

# errors for the trouble slide
show("err-label", "kim", 'gh issue create --title "주문 내역 화면" --label feature --body "주문한 메뉴 목록"')
show("err-view", "kim", "gh issue view 99")
