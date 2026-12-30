"""이 챕터의 실습 칸이에요. practice.json을 다시 써요.

    python3 tools/practice.py

모두 터미널 화면을 하나씩 따라가는 칸이에요. tools/demo.py가 tools/out/res.json에 남긴 화면에서 옮기고, 긴 pytest 화면은 볼 줄만 골라요.
줄을 고른 칸은 note에 적어요.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
RES = json.loads((HERE / "out/res.json").read_text("utf-8"))
SC = RES["scenes"]
PAGE = {s: i + 1 for i, s in enumerate(json.loads((HERE.parent / "slides/deck.json").read_text("utf-8"))["order"])}
CELLS = []


def step(scene, n, note="", keep=None):
    r = SC[scene][n]
    out = [re.sub(r"\x1b\[[0-9;]*m", "", x).rstrip() for x in r["out"].rstrip("\n").split("\n")]
    out = [x for x in out if not re.fullmatch(r"[\u2800-\u28ff]+", x.strip())]   # uv의 진행 표시가 남은 줄
    if keep:
        out = [x for x in out if any(k in x for k in keep)]
        assert out, (scene, n)
    while out and not out[-1]:
        out.pop()
    return {"cmd": r["cmd"], "out": out, "cwd": "~/shop-api", **({"note": note} if note else {})}


def replay(id, slide, part, title, *steps):
    CELLS.append({"id": id, "kind": "replay", "page": PAGE[slide], "part": part, "title": title, "steps": list(steps)})


E_ = ["E       ", "FAILED", " passed", " failed"]
replay("twice", "second", "두 번 돌리면 깨지는 테스트", "같은 테스트를 두 번 돌리기",
       step("first", 1, "둘 다 통과했어요. 코드를 그대로 두고 한 번 더 돌려요."),
       step("first", 2, "목록 테스트가 다섯 개를 받았어요. 실패 화면은 E 줄과 요약만 옮겼어요.", E_),
       step("first", 3, "테스트가 넣은 지우개가 진짜 상품 표에 남아 있어요."))
replay("swap", "still", "연습용 데이터베이스로 바꿔 끼우기", "연습용으로 바꾼 뒤 두 번 돌리기",
       step("mkdb", 0), step("mkdb", 1, "CREATE TABLE 앞의 NOTICE는 처음이라 지울 표가 없다는 말이에요."),
       step("swap", 0, "get_conn 자리에 shop_test로 연결하는 함수를 끼웠어요."), step("swap", 1, "두 번째는 아직 실패해요.", E_),
       step("swap", 2, "진짜 상품은 그대로예요."), step("swap", 3, "지우개 두 줄은 여기에 쌓였어요."))
replay("rollback", "rb_see", "끝나면 ROLLBACK", "되돌리는 테스트를 세 번 돌리기",
       step("roll", 0), step("roll", 1), step("roll", 2, "세 번 다 통과해요."), step("roll", 3, "등록 테스트를 세 번 돌렸는데 네 줄이에요."))
replay("setup", "setup_show", "fixture로 준비와 정리 묶기", "준비와 정리가 도는 순서 보기",
       step("setup_show", 0, "conn, client 순서로 준비하고 반대로 정리해요."),
       step("setup_show", 1, "기대값을 200으로 틀리게 적었어요. 실패해도 TEARDOWN 두 줄이 있어요. 필요한 줄만 옮겼어요.", ["SETUP", "TEARDOWN", "fixtures used", "E       assert", " failed"]))
replay("all", "all14", "테스트 14개로 늘리기", "14개를 모두 돌리고 표 세어 보기",
       step("final", 1), step("final", 2), step("final", 4, "상품 7개와 주문 7개예요."), step("final", 5), step("final", 6), step("final", 7, "두 데이터베이스가 모두 네 줄이에요."))
replay("find", "x_red", "실제 상황", "동료가 고친 코드에서 고장 찾기",
       step("x_change", 0, "4900원 이하는 멀쩡해 보여요."), step("x_change", 3, "가위가 빠졌고, 품절 문구가 달라졌어요. E 줄과 요약만 옮겼어요.", E_),
       step("x_change", 4, "products.py의 <를 <=로 되돌리고 다시 돌렸어요.", E_), step("x_change", 5, "orders.py의 if를 둘로 나눴어요."))
replay("commit", "x_commit", "실제 상황", "테스트는 통과하는데 저장이 안 되는 서버",
       step("x_commit", 0, "get_conn이 COMMIT하지 않게 바뀌었는데 14개가 통과해요."), step("x_commit", 1, "등록됐다고 5번을 돌려줘요."), step("x_commit", 2, "바로 물었는데 없어요. 저장되지 않았어요."))

v = RES["versions"]
data = {"v": 1, "kind": "replay", "source": "190-fastapi-testing/tools/practice.py. 화면은 tools/demo.py가 pytest 9.2.0, FastAPI 0.168.3, PostgreSQL 18.6에서 실행한 것이에요.", "cells": CELLS}
(HERE.parent / "practice.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")
print(len(CELLS), "cells")
for c in CELLS:
    print("##", c["id"], c["page"])
    for s in c["steps"]:
        print("$", s["cmd"], *("   " + x for x in s["out"]), sep="\n")
