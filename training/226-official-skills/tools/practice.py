"""Writes practice.json: terminal cells that replay what tools/demo.py really printed (tools/out/res.json).
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SC = json.load(open(os.path.join(HERE, "out", "res.json")))["scenes"]
D = json.load(open(os.path.join(CH, "slides", "deck.json")))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], v["description"]) for v in D["sections"].values())
CAFE, NEXT = "~/practice/cafe-layers", "~/practice/next-layers"


def step(scene, cmd, cwd, note=None):
    """The step whose command starts with cmd: named, not counted, so a changed demo.py cannot put another command here."""
    r = next(r for r in SC[scene] if r["cmd"].startswith(cmd))
    out = [l.rstrip() for l in re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", r["out"]).split("\n")]
    d = {"cmd": r["cmd"], "out": out or [""], "cwd": cwd}
    if note:
        d["note"] = note
    return d


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


CELLS = [
    cell("open", "already", "패키지 속 스킬 열어 보기", [step("look", "ls ", CAFE, "본문 하나와 참고 파일 아홉 개예요."), step("look", "wc -w", CAFE), step("look", "head -8", CAFE, "이름과 설명이 맨 위에 있어요.")]),
    cell("check", "check", "깔려 있는 스킬 찾아보기", [step("check", "uvx library-skills --check", CAFE, "new는 찾았지만 아직 안 이은 스킬이에요.")]),
    cell("install", "install", "FastAPI 스킬 하나만 잇기", [step("install", "uvx library-skills --skill", CAFE), step("install", "readlink", CAFE, "답이 .venv 안이면 바로 가기예요.")]),
    cell("add", "add", "Next.js 스킬 하나만 복사하기", [step("add", "npx skills add", NEXT)]),
    cell("filter", "askdev", "MenuFilter의 첫 줄을 지우고 물어보기", [step("filter", "npx tsc", NEXT, "아무 말이 없어요."), step("filter", "npx eslint", NEXT, "여기도 조용해요."), step("filter", "node ask-dev.mjs", NEXT, "개발 서버는 파일과 줄을 알려 줘요.")]),
    cell("qty", "blind", "QtyButton의 첫 줄을 지우고 물어보기", [step("qty", "node ask-dev.mjs", NEXT, "빌드 문제를 묻는 get_compilation_issues에는 안 나와요. 오류는 npm run dev를 켠 터미널에서 봐요."), step("qty", "curl", NEXT), step("qty", "node ask-dev.mjs get_logs", NEXT, "그 오류가 적힌 기록 파일의 자리예요.")]),
    cell("routes", "fournet", "개발 서버가 아는 화면 목록 보기", [step("fixed", "node ask-dev.mjs get_routes", NEXT, "get_compilation_issues 말고 다른 도구도 물을 수 있어요.")]),
    cell("style", "change", "모양을 다 바꾼 뒤 테스트 돌리기", [step("style", "uv run pytest", CAFE, "모양만 바뀌어서 56개가 그대로 통과해요.")]),
    cell("rule", "rule", "더한 규칙을 시험 한 줄로 확인하기", [{"cmd": r["cmd"], "out": r["out"].split("\n"), "cwd": CAFE, "note": n} for r, n in zip(SC["rule"], ("이름을 mocha로 적은 규칙이에요. 시험이 잡아요.", "모카로 고친 뒤예요."))]),
]
json.dump({"v": 1, "kind": "replay", "source": "226-official-skills/tools/practice.py. 출력은 tools/demo.py가 Linux에서 실제로 실행한 결과예요. 경로와 포트만 실습 폴더에 맞춰 적었어요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
