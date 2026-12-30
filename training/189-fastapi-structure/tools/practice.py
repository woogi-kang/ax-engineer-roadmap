"""Writes practice.json (terminal replay cells) from tools/out/res.json and polish.json. Usage: python3 tools/practice.py"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SC = json.load(open(os.path.join(HERE, "out", "res.json")))["scenes"]
G = SC["git"]
POL = json.load(open(os.path.join(HERE, "out", "polish.json")))
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\]8;;[^\x1b]*\x1b\\")


def step(row, note=None, cwd="~/shop-api"):
    out = [l.rstrip("\r").split("\r")[-1].rstrip() for l in ANSI.sub("", row["out"]).replace("\r\n", "\n").split("\n")]
    while out and not out[-1]:
        out.pop()
    d = {"cmd": row["cmd"], "out": [re.sub(r"\t+", "   ", l) for l in out], "cwd": cwd}
    if note:
        d["note"] = note
    return d


def cell(id, page, part, title, *steps):
    return {"id": id, "page": page, "part": part, "title": title, "steps": list(steps)}


B, OV = SC["before"][1:], SC["override"]
CELLS = [
    cell("base", 7, "큰 그림", "옮기기 전의 답 받아 두기", step(B[0]), step(B[1], "상품 함수가 보내는 404예요."),
         step(B[2], "주문 함수가 보내는 400이에요. 표에는 아무것도 들어가지 않아요.")),
    cell("uvadd", 19, "비밀번호를 .env로", "pydantic-settings를 프로젝트에 적어 두기", step(SC["step_settings"][0], "+로 시작하는 줄이 없어요. 새로 설치한 패키지가 없다는 뜻이에요.")),
    cell("override", 24, "비밀번호를 .env로", "환경 변수와 .env 가운데 누가 이길까요", step(OV[0], ".env에 적은 5173이에요. 같은 명령 앞에 환경 변수를 붙이면 무엇이 나올지 먼저 예상해 봐요."), step(OV[1])),
    cell("status", 25, "비밀번호를 .env로", ".env가 Git 목록에서 사라지는지 보기", step(G["status_before"], ".env가 보여요. 여기서 .gitignore에 .env 한 줄을 더했다고 생각하고 같은 명령을 다시 쳐요."), step(G["status_after"])),
    cell("lee", 30, "실제 상황", "받은 레포에 .env 만들기", step(G["ls"], ".env.example은 있고 .env는 없어요."), step(G["cp"], "이제 .env를 열어 비밀번호를 적고 서버를 켜요."), step(G["lee_ok"][0])),
    cell("history", 32, "실제 상황", "지난 커밋에 남은 비밀번호 찾기", step(G["log"]), step(G["grep_now"], "아무것도 안 나와요. 지금 파이썬 파일에는 비밀번호가 없어요."), step(G["show"], "첫 커밋에는 그대로 있어요.")),
    cell("docs-only", 36, "실제 상황", "문서를 다듬은 뒤에도 답이 그대로인지 보기", step(POL["same"][3], "품절인 상품도 보여 준다고 적은 대로예요."),
         step(POL["same"][1], "문서에 적은 404의 예시와 같은 글자예요. 보내는 것은 함수 안의 raise예요.")),
]
json.dump({"v": 1, "kind": "replay", "source": "189-fastapi-structure/tools/demo.py가 실제로 실행한 출력이에요(tools/out/res.json). 36쪽은 tools/polish.py의 출력이에요(tools/out/polish.json).", "cells": CELLS},
          open(os.path.join(HERE, "..", "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
