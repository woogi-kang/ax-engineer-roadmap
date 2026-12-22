"""Writes practice.json from tools/out/*.txt, so the site's replay cells show the same real output as the slides.

Usage: python3 tools/practice.py (run tools/demo.py first)
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SETUP, FIRST = "~/practice/setup", "~/practice/first-push"


def out(name):
    with open(os.path.join(HERE, "out", name + ".txt")) as f:
        return f.read().rstrip("\n").split("\n")


def session(*names):
    """`~ % cmd` lines and the output under each of them -> replay steps."""
    steps = []
    for line in [t for n in names for t in out(n)]:
        m = re.match(r"(~\S*) % (.*)", line)
        if m:
            steps.append({"cmd": m[2], "out": [], "cwd": m[1]})
        else:
            steps[-1]["out"].append(line)
    return steps


def check(name, note=None):
    s = {"cmd": "bash check.sh", "out": out(name), "cwd": SETUP}
    return s | ({"note": note} if note else {})


def cell(cid, page, title, part, steps, diff=None):
    c = {"id": cid, "page": page, "title": title, "part": part, "steps": steps}
    return c | ({"diff": diff} if diff else {})


P2, P3, P4, P5 = "2. 받은 스크립트를 읽고 실행하기", "3. 첫날: Git과 VS Code", "4. GitHub 첫 로그인", "5. ~/.zshrc, Node, JDK"
YOURS = "버전과 있음, 없음은 컴퓨터마다 달라요"
grep_ = [s | {"cwd": SETUP} for s in session("check-read")]
nvm = out("nvm-read")
at = lambda t: next(i for i, v in enumerate(nvm) if v.startswith("$ " + t))
nvm_steps = [{"cmd": nvm[i][2:], "out": [nvm[i + 1]], "cwd": SETUP} for i in (at("grep -c sudo"), at('grep -n "Appending'))]
nvm_steps[0]["note"] = "0줄이에요. 관리자 권한을 쓰지 않아요."
nvm_steps[1]["note"] = "설정 파일에 nvm을 부르는 줄을 더한다는 안내예요."
grep_[0]["note"] = "관리자 권한으로 실행하는 줄이 없어요."
grep_[1]["note"] = "설치하는 줄도 없어요. 보기만 하는 스크립트예요."
git = session("push", "push-ok")
first = next(i for i, s in enumerate(git) if s["cmd"] == "git init")

cells = [
    cell("read-check", 8, "실행하기 전에 낱말 세기", P2, grep_),
    cell("run-check", 9, "점검 스크립트 돌리기", P2, [check("no-git", "맨 위 [첫날] 묶음의 없음부터 봐요. Git이 없는 Mac에서 나오는 결과예요.")], YOURS),
    cell("run-again", 13, "Git을 깐 뒤 다시 점검하기", P3, [
        {"cmd": "git --version", "out": [out("hello")[1]], "cwd": SETUP, "note": "버전이 나오면 터미널이 Git을 찾은 거예요."},
        check("missing", "Git 줄이 있음으로 바뀌고 맨 아래 문장도 바뀌었어요.")], YOURS),
    cell("first-push", 18, "첫 커밋을 만들어 올리기", P4, git[first:], "커밋 번호는 내 화면과 달라요"),
    cell("zshrc", 20, "설정 파일에 한 줄 더하기", P5, session("zshrc-old")),
    cell("read-nvm", 21, "nvm 설치 스크립트 먼저 보기", P5, nvm_steps),
    cell("run-last", 27, "다 채운 뒤 점검하기", P5, [check("ready")], YOURS),
]
cells[4]["steps"][2]["note"] = "파일에 적힌 글자만 나와요. 인사말은 새 터미널을 열 때 찍혀요."
cells[4]["steps"][1]["note"] = "꺾쇠 두 개는 파일 맨 끝에 덧붙여요."
data = {"v": 1, "kind": "replay",
        "source": "tools/demo.py로 2026-12-23에 macOS(bash 3.2.57, git 2.54.0)에서 실제로 실행한 출력. GCM과 JDK 줄은 버전만 답하는 가짜 명령, push는 로컬 저장소로 실행하고 주소만 맞췄어요",
        "cells": cells}
with open(os.path.join(HERE, "..", "practice.json"), "w") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
    f.write("\n")
print(len(cells), "cells", sum(len(c["steps"]) for c in cells), "steps")
