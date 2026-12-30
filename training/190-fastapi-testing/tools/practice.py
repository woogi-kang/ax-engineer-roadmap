"""이 강의의 직접 해 보기예요. practice.json을 다시 써요.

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
replay("twice", "second", "두 번째 실행부터 실패하는 테스트", "같은 테스트를 두 번 실행하기",
       step("first", 1, "둘 다 통과했어요. 코드를 그대로 두고 한 번 더 실행해요."),
       step("first", 2, "목록 테스트가 상품 다섯 개를 받아 실패했어요. 실패 화면은 E 줄과 요약만 옮겼어요.", E_),
       step("first", 3, "테스트가 등록한 지우개 두 개가 shop_demo에 남아 있어요."))
replay("swap", "still", "테스트용 데이터베이스에 연결하기", "shop_test에 연결하고 두 번 실행하기",
       step("mkdb", 0), step("mkdb", 1, "NOTICE 두 줄은 지울 테이블이 아직 없다는 알림이에요. 그대로 두면 돼요."),
       step("swap", 0, "get_conn을 shop_test에 연결하는 함수로 교체하고 실행했어요."), step("swap", 1, "두 번째 실행은 아직 실패해요.", E_),
       step("swap", 2, "shop_demo의 상품은 네 개 그대로예요."), step("swap", 3, "지우개 두 개는 shop_test에 저장됐어요."))
replay("rollback", "rb_see", "테스트가 끝나면 ROLLBACK하기", "ROLLBACK하는 테스트를 세 번 실행하기",
       step("roll", 0), step("roll", 1), step("roll", 2, "세 번 다 통과해요."), step("roll", 3, "등록 테스트를 세 번 실행해도 상품은 네 개예요."))
replay("setup", "setup_show", "fixture로 준비와 정리 묶기", "준비와 정리가 실행되는 순서 보기",
       step("setup_show", 0, "conn, client 순서로 준비하고 반대 순서로 정리해요."),
       step("setup_show", 1, "기대값을 일부러 200으로 잘못 적고 실행했어요. 테스트가 실패해도 TEARDOWN 두 줄이 나와요. 필요한 줄만 옮겼어요.", ["SETUP", "TEARDOWN", "fixtures used", "E       assert", " failed"]))
replay("all", "all14", "테스트 14개로 늘리기", "14개를 모두 실행하고 상품 수 확인하기",
       step("final", 1), step("final", 2), step("final", 4, "상품 7개와 주문 7개예요."), step("final", 5), step("final", 6), step("final", 7, "두 데이터베이스 모두 상품이 네 개예요."))
replay("find", "x_red", "실제 상황", "동료가 고친 코드에서 고장 찾기",
       step("x_change", 0, "4,900원 이하 상품은 제대로 나와요."), step("x_change", 3, "품절 안내가 달라졌고 목록에서 가위가 빠졌어요. E 줄과 요약만 옮겼어요.", E_),
       step("x_change", 4, "products.py의 <를 <=로 되돌리고 다시 실행했어요.", E_), step("x_change", 5, "orders.py의 if도 다시 둘로 나눴어요."))
replay("commit", "x_commit", "실제 상황", "테스트는 통과하는데 상품이 저장되지 않는 서버",
       step("x_commit", 0, "get_conn에서 COMMIT이 빠졌는데도 14개가 통과해요."), step("x_commit", 1, "서버를 켜고 등록하면 201과 함께 5번 상품이 와요."), step("x_commit", 2, "바로 조회하면 없는 상품이에요. COMMIT하지 않아 저장되지 않았어요."))

v = RES["versions"]
data = {"v": 1, "kind": "replay", "source": "190-fastapi-testing/tools/practice.py. 화면은 tools/demo.py가 pytest 9.2.0, FastAPI 0.168.3, PostgreSQL 18.6에서 실행한 것이에요.", "cells": CELLS}
(HERE.parent / "practice.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")
print(len(CELLS), "cells")
for c in CELLS:
    print("##", c["id"], c["page"])
    for s in c["steps"]:
        print("$", s["cmd"], *("   " + x for x in s["out"]), sep="\n")
