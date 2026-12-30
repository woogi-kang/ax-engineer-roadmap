"""Writes practice.json: terminal cells that replay what tools/demo.py really printed (tools/out/res.json).
Usage: python3 tools/practice.py   (after gen.py, which fixes the page numbers in slides/deck.json)"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
SC = json.load(open(os.path.join(HERE, "out", "res.json")))["scenes"]
D = json.load(open(os.path.join(CH, "slides", "deck.json")))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], v["description"]) for v in D["sections"].values())


def step(scene, start, note=None):
    """The step whose command starts with `start`: named, not counted, so a changed demo.py cannot put another command here."""
    r = next(r for r in SC[scene] if r["cmd"].startswith(start))
    d = {"cmd": r["cmd"], "out": [re.sub(r"[✨🚀]\s*", "", l).rstrip() for l in r["out"].strip("\n").split("\n")], "cwd": "~/practice/next-layers"}
    if note:
        d["note"] = note
    return d


def cell(cid, slide, title, steps):
    p = PAGE[slide]
    return {"id": cid, "page": p, "part": [d for a, d in STARTS if a <= p][-1], "title": title, "steps": steps}


CELLS = [
    cell("leak", "leak", "주문 API로 99잔 보내기", [step("one_door_99", "curl", "장바구니에만 max(10)을 적은 때예요. 201이고 합계가 544,500원이에요.")]),
    cell("schemas", "twocopies", "같은 검사가 몇 벌인지 찾기", [step("schemas", "grep", "두 파일에서 나와요.")]),
    cell("both", "both", "규칙을 모은 뒤 다시 보내기", [step("two_doors_99", "curl", "조금 전과 같은 명령이에요. 이제 400이에요."), step("two_doors_mix", "curl", "메뉴마다 10잔씩, 더하면 20잔이에요. 이것도 막아요."), step("two_doors_ok", "curl", "2잔은 전처럼 받아요."), step("schemas_after", "grep -rn 'const", "검사는 한 벌이에요.")]),
    cell("test", "run", "규칙만 시험하기", [step("test_plain", "node", "package.json에 type을 적기 전이에요. 돌지만 경고가 나와요."), step("test_ok", "npm test", "type을 module로 적은 뒤예요.")]),
    cell("lint", "breaklint", "규칙 파일에서 바깥을 불러 보기", [step("lint_bad", "npx", "맨 위에 next/cache를 불렀을 때예요."), step("lint_rel", "npx", "../data/menus를 불러도 막아요.")]),
    cell("openapi", "api", "카페 API의 모양 받아 오기", [step("api_menus", "curl", "카페 API가 켜져 있는지 먼저 봐요."), step("openapi", "npx", "lib/cafe-api.d.ts가 생겨요.")]),
    cell("image", "image", "사진 칸이 빠졌을 때", [step("tsc_image", "npx", "API가 준 메뉴를 그대로 돌려줬을 때예요. 줄 번호는 파일에 남은 옛 코드에 따라 달라요.")]),
    cell("price", "proof", "카페 API의 값 바꾸고 주문하기", [step("price", "docker exec my-pg"), step("price", "docker exec my-redis", "카페 API가 담아 둔 메뉴를 비워요."), step("price", "curl -s localhost", "Next.js가 담아 둔 메뉴를 비워요."), step("price", "curl -s -w", "6,000원 두 잔이에요. 확인했으면 5500으로 되돌려요.")]),
    cell("status", "status", "두 앱의 상태 이름 견주기", [step("tsc_status", "npx", "준비 중을 접수로 바꿔 주지 않았을 때예요.")]),
]
json.dump({"v": 1, "kind": "replay", "source": "220-next-layers/tools/practice.py. 출력은 tools/demo.py가 Linux에서 Next.js 앱과 FastAPI 서버에 실제로 보낸 결과예요.", "cells": CELLS},
          open(os.path.join(CH, "practice.json"), "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "cells")
