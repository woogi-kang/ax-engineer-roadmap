"""Writes practice.json (screens of tools/demo.py and Python cells) and quiz.json. Page numbers come from slides/deck.json.
Usage: python3 tools/practice.py   (after gen.py)"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
D = json.load(open(os.path.join(CH, "slides", "deck.json"), encoding="utf-8"))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], k, v["description"]) for k, v in D["sections"].items())
CWD = "~/practice/cloud-rollout"


def head(cid, slide, title):
    _, k, t = [x for x in STARTS if x[0] <= PAGE[slide]][-1]
    return {"id": cid, "page": PAGE[slide], "part": f"{k[1:]} · {t}", "title": title}


def steps(name, *notes):
    """Every command of tools/out/<name>.txt with the output saved under it. A note of None leaves the step without one."""
    with open(os.path.join(HERE, "out", name + ".txt"), encoding="utf-8") as f:
        lines = f.read().rstrip("\n").split("\n")
    out = []
    for l in lines:
        if l.startswith("$ "):
            out.append({"cmd": l[2:], "out": [], "cwd": CWD})
        elif l.strip():
            out[-1]["out"].append(l.rstrip())
    for s, n in zip(out, notes):
        if n:
            s["note"] = n
    return out


JUDGE = '''RULES = {"min_requests": 60, "stop_errors": 3, "max_error_rate": 1.0}


def judge(count, errors, time_is_up):
    rate = 100 * errors / count if count else 0
    if rate > RULES["max_error_rate"] and errors >= RULES["stop_errors"]:
        return "오류율 초과"
    if not time_is_up:
        return "기다리기"
    if rate > RULES["max_error_rate"]:
        return "오류율 초과"
    return "통과"


for count, errors, time_is_up in ((32, 3, False), (30, 0, False), (4, 0, True), (120, 0, True)):
    print(f"{count}건 가운데 {errors}건:", judge(count, errors, time_is_up))'''
MISS = '''rate = 0.01

for count in (60, 100, 300):
    print(f"요청 {count}건: {(1 - rate) ** count:.1%}")'''
P95 = '''from math import ceil

times = [12, 9, 11, 10, 9, 13, 10, 12, 11, 9, 10, 14, 9, 11, 10, 12, 9, 10, 640, 700]

average = sum(times) / len(times)
p95 = sorted(times)[ceil(len(times) * 0.95) - 1]
print("평균", average)
print("p95", p95)'''
CELLS = [
    {**head("latest", "latest", "같은 이름으로 두 번 만들기"), "steps": steps("latest", None, "v1 이미지예요.", None, "ID가 바뀌었고 앞의 이미지는 목록에 없어요."),
     "diff": "빌드 진행 글자는 뺐어요. 이미지 ID는 컴퓨터마다 달라요."},
    {**head("smoke", "smoke", "새 버전에 직접 요청하기"), "steps": steps("smoke", None, "18201번은 nginx를 거치지 않고 canary로 연결돼요.", "4,500원짜리 두 권을 10% 할인했어요.")},
    {**head("five", "five", "버전별로 오류 세기"), "steps": steps("five", "두 버전을 합친 결과예요.", "같은 1,000건을 버전별로 나눴어요."), "diff": "요청을 무작위로 나눠서 건수는 실행할 때마다 달라요."},
    {**head("p95", "five", "평균과 p95 비교하기"), "chain": "p95", "kind": "python", "code": P95, "expect": ["평균 76.55", "p95 640"]},
    {**head("judge", "judge", "4건만 보고 통과시키는 문제 고치기"), "chain": "judge", "kind": "python", "code": JUDGE,
     "expect": ["32건 가운데 3건: 오류율 초과", "30건 가운데 0건: 기다리기", "4건 가운데 0건: 요청 부족", "120건 가운데 0건: 통과"],
     "diff": "시간이 끝났을 때 `count`가 `RULES[\"min_requests\"]`보다 적으면 `\"요청 부족\"`을 반환하는 조건을 추가해요."},
    {**head("rollback", "rollback", "기준을 넘은 v2 되돌리기"), "steps": steps("rollback", "오류가 3건이 되고 1%를 넘은 때에 멈췄어요."), "diff": "멈추는 시각과 건수는 실행할 때마다 달라요."},
    {**head("odds", "odds", "오류를 한 건도 못 볼 확률"), "chain": "odds", "kind": "python", "code": MISS, "expect": ["요청 60건: 54.7%", "요청 100건: 36.6%", "요청 300건: 4.9%"]},
    {**head("rename", "rename", "열 이름을 바꾼 뒤의 주문"), "steps": steps("rename", None, "v3가 저장할 열이 없어져서 모든 주문이 실패해요.")},
    {**head("expand", "expand", "새 열을 추가한 뒤의 주문"), "steps": steps("expand", None, "v3의 코드에는 새 열이 없지만 주문은 그대로 돼요.")},
]

QUIZ = [
    ("되돌릴 이미지에 이름 붙이기", [
        ("same-tag", "버그를 고친 이미지를 태그 `v2`로 다시 만들어 저장소에 올렸어요. 어떤 문제가 생기나요?", ["서버마다 다른 코드가 `v2`로 실행될 수 있어요", "이전 `v2`가 저절로 `v1`로 바뀌어요", "태그가 같으면 이미지가 두 배로 커져요"], 0,
         ["", "태그는 저절로 다른 이름으로 바뀌지 않아요.", "태그는 이름이라서 이미지 크기와 상관없어요."], "언제 받았는지에 따라 같은 이름의 다른 이미지가 실행돼요. 고칠 때마다 새 태그를 붙여요.", "tags"),
        ("which-commit", "이미지 태그로 커밋 번호를 쓰면 무엇이 좋은가요?", ["이미지를 더 빨리 내려받아요", "이전 이미지를 저장하지 않아도 돼요", "이미지에 들어간 코드를 찾을 수 있어요"], 2,
         ["태그 이름은 내려받는 속도를 바꾸지 않아요.", "되돌리려면 이전 이미지도 저장소에 남아 있어야 해요.", ""], "커밋 번호로 `git`에서 그때의 코드를 바로 찾을 수 있어요.", "tags")]),
    ("요청 5%만 새 버전으로 보내기", [
        ("both-bad", "평소 오류율이 0.1%인 서비스예요. 카나리 배포 중에 stable은 6%, canary는 6.2%가 실패해요. 무엇부터 확인하나요?", ["두 버전이 함께 쓰는 데이터베이스", "새 버전의 코드", "비율을 나누는 `5%` 설정"], 0,
         ["", "새 버전의 코드만 틀렸다면 stable은 평소처럼 0.1%쯤이어야 해요.", "비율은 어느 버전으로 보낼지만 정하고 오류를 만들지 않아요."], "두 버전이 같은 시간에 함께 실패하면 둘이 함께 쓰는 데이터베이스부터 확인해요.", "five"),
        ("total-rate", "10%를 새 버전에 보내는데 새 버전의 요청이 모두 실패해요. 전체 오류율은 얼마쯤인가요?", ["1%", "10%", "100%"], 1,
         ["새 버전으로 간 요청이 전체의 10%이고, 그 요청이 모두 실패해요.", "", "이전 버전으로 간 90%는 성공해요."], "전체의 10%가 모두 실패하니 10%예요. 버전별로 나눠 세면 새 버전만 100%로 보여요.", "five"),
        ("reload-why", "비율을 바꾼 뒤 `docker compose restart door`를 쓰면 안 되는 이유는 무엇인가요?", ["설정 파일이 처음 상태로 돌아가서", "두 버전의 컨테이너도 함께 꺼져서", "다시 시작하는 동안 요청을 받지 못해서"], 2,
         ["`door` 폴더의 파일은 컨테이너 밖에 있어서 그대로 남아요.", "`door`만 다시 시작하고 앱 컨테이너는 그대로 실행돼요.", ""], "`reload`는 새 설정을 쓰는 프로세스를 먼저 시작해서 요청이 끊기지 않아요.", "reload")]),
    ("기준을 정하고 스크립트에 맡기기", [
        ("one-error", "시간이 20초 남았고, 새 버전은 20건 가운데 1건이 실패했어요. `judge`는 무엇을 반환하나요?", ["오류율 초과", "기다리기", "요청 부족"], 1,
         ["오류율은 5%지만 오류가 3건보다 적어서 바로 되돌리지 않아요.", "", "요청 수는 시간이 끝난 뒤에 확인해요."], "오류 한 건은 우연일 수 있어서 3건이 되거나 시간이 끝날 때까지 기다려요.", "judge"),
        ("threshold", "평소 오류율이 0.8%인 서비스예요. `max_error_rate`를 0.5로 적으면 어떻게 되나요?", ["문제가 없는 새 버전도 되돌아가요", "새 버전의 오류율이 0.5%로 줄어요", "이전 버전이 먼저 멈춰요"], 0,
         ["", "기준은 판단에만 쓰이고 오류를 줄이지 않아요.", "기준은 새 버전에만 적용해요."], "기준은 평소 오류율보다 조금 높게 정해요.", "rules"),
        ("after-back", "새 버전이 할인 금액을 잘못 계산해서 이전 버전으로 되돌렸어요. 다음에 할 일은 무엇인가요?", ["새 버전 이미지를 지워요", "비율을 5%로 다시 올려요", "틀린 금액으로 저장된 주문을 찾아요"], 2,
         ["원인을 찾을 때 필요하니 남겨 둬요.", "원인을 고치기 전에 다시 보내면 틀린 주문이 또 생겨요.", ""], "이미지를 되돌려도 이미 저장된 주문은 바뀌지 않아요.", "after")]),
    ("요청이 적은 서비스", [
        ("zero-of-ten", "새 버전이 요청 10건을 모두 성공했어요. 어떻게 판단하나요?", ["오류율이 0%이니 100%로 올려요", "10건으로는 부족하니 더 지켜봐요", "성공한 요청이 적으니 고장 난 버전이에요"], 1,
         ["1% 오류가 있는 버전도 10건이 모두 성공할 확률이 약 90%예요.", "", "요청이 적게 왔다고 버전이 고장 난 것은 아니에요."], "오류율과 함께 몇 건을 봤는지 확인해요.", "odds"),
        ("small-shop", "하루에 요청이 500건 오는 쇼핑몰이에요. 어떤 배포 방법이 알맞은가요?", ["직접 시험한 뒤 한 번에 전환하기", "1%부터 시작하는 카나리", "일주일 동안 5%로 두기"], 0,
         ["", "하루에 5건뿐이라 오류를 판단할 수 없어요.", "일주일을 봐도 175건이고, 그동안 다른 배포도 밀려요."], "새 버전을 따로 준비해 주요 기능을 확인하고, 이전 버전은 잠시 남겨 둬요.", "small")]),
    ("되돌아가지 않는 데이터베이스", [
        ("not-null", "카나리 배포 전에 `ADD COLUMN memo text NOT NULL`로 열을 추가하려고 해요. 주문이 이미 저장된 테이블이라면 어떻게 되나요?", ["이전 버전만 잠깐 느려져요", "이전 주문의 `memo`가 비어 있어서 추가가 실패해요", "새 버전이 `memo`를 채울 때까지 기다려요"], 1,
         ["열이 추가되지 않으니 이전 버전은 그대로 동작해요.", "", "데이터베이스는 앱이 값을 넣을 때까지 기다리지 않아요."], "기본값 없이 `NOT NULL`을 적으면 이미 저장된 주문에는 값이 없어서 추가할 수 없어요. 빈 값을 허용해서 추가하고 나중에 채워요.", "expand"),
        ("rollback-to", "v5를 배포한 다음 `unit_price`를 지웠어요. v5에 문제가 생기면 어떻게 하나요?", ["v4로 되돌려요", "v3로 되돌려요", "v5를 고친 새 버전을 배포해요"], 2,
         ["v4는 지운 `unit_price`에도 저장해서 오류가 나요.", "v3는 지운 `unit_price`에만 저장해서 오류가 나요.", ""], "이전 열을 지우면 되돌릴 버전이 없어요. 그래서 며칠 써 본 뒤에 지워요.", "steps"),
        ("write-both", "v4가 같은 값을 두 열에 저장하는 이유는 무엇인가요?", ["조회를 빠르게 하려고", "값이 틀렸는지 서로 비교하려고", "v3로 되돌려도 주문을 읽을 수 있게 하려고"], 2,
         ["열이 두 개라고 조회가 빨라지지는 않아요.", "두 열에는 같은 변수를 넣어서 틀린 값도 똑같이 들어가요.", ""], "v3의 코드는 `unit_price`만 쓰기 때문에 이 열에도 값이 있어야 해요.", "both")]),
    ("실무에서 쓰는 방식", [
        ("still-old", "Cloud Run에서 비율을 나눠 배포한 적이 있어요. 오늘 새 버전을 배포했는데 고객에게 보이지 않아요. 무엇을 확인하나요?", ["비율이 이전 버전에 묶여 있는지", "이미지의 크기가 너무 큰지", "리전이 서울인지"], 0,
         ["", "이미지가 커서 문제라면 배포가 늦어지거나 실패해요.", "리전은 서버가 있는 지역이고, 어느 버전을 보여 줄지와는 관계없어요."], "비율을 한 번 나누면 다음 배포도 그 비율을 따라요. `--to-latest`로 가장 새 버전에 보내요.", "gcloud"),
        ("breaker", "새 컨테이너는 잘 켜졌는데 주문 요청만 500으로 실패해요. ECS에서 무엇이 이 문제를 찾나요?", ["배포 회로 차단기", "오류 수를 보는 CloudWatch 알람", "태그 덮어쓰기 금지 설정"], 1,
         ["배포 회로 차단기는 새 컨테이너가 켜지지 않거나 상태 확인에 실패하는 문제를 찾아요.", "", "태그 설정은 이미지가 바뀌는 것만 막아요."], "켜진 뒤의 오류는 지표를 보는 알람으로 찾고, `rollback`을 켜서 되돌려요.", "express")]),
]
quiz = {"parts": [{"part": part, "questions": [{"id": i, "q": q, "choices": c, "answer": a, "notes": n, "explain": x, "page": PAGE[s]} for i, q, c, a, n, x, s in qs]} for part, qs in QUIZ]}
for part, (_, k, t) in zip(quiz["parts"], [s for s in STARTS if s[1][0] == "p"]):
    assert part["part"] == t, (part["part"], t)

with open(os.path.join(CH, "practice.json"), "w", encoding="utf-8") as f:
    json.dump({"v": 1, "kind": "replay", "source": "234-cloud-rollout/tools/practice.py. 터미널 셀은 tools/demo.py가 2026-12-31에 Docker로 실제로 실행한 결과예요. 파이썬 셀은 이 실습에 맞게 줄인 코드예요.", "cells": CELLS}, f, ensure_ascii=False, indent=1)
with open(os.path.join(CH, "quiz.json"), "w", encoding="utf-8") as f:
    json.dump(quiz, f, ensure_ascii=False, indent=1)
print(len(CELLS), "cells,", sum(len(p["questions"]) for p in quiz["parts"]), "questions")
