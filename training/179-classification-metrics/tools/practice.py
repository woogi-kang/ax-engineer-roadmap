"""이 챕터의 실습 칸이에요. practice.json을 다시 써요.

    python3 tools/practice.py [맞는 답과 틀린 답을 적을 파일]

- 파이썬 칸은 이 파이썬으로 돌려요. 처음 코드와 흔한 틀린 답도 돌려서 맞는 답과 다른 화면이 나오는지 봐요. 브라우저 엔진과 같은지는
  site/scripts/practice-check.mjs가 봐요. 순수 파이썬만 써서 브라우저가 새 패키지를 받지 않아요.
- 예약 500건의 확률과 정답은 tools/out.json의 dump(실제 모델이 준 값, 소수 넷째 자리)예요.
- scikit-learn 셀은 tools/out.json의 셀과 출력을 그대로 옮긴 재생형이에요.
"""
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
RAW = json.loads((HERE / "out.json").read_text("utf-8"))
NB = RAW["cells"]
PAGE = {s: i + 1 for i, s in enumerate(json.loads((HERE.parent / "slides/deck.json").read_text("utf-8"))["order"])}
P1, P2, P3, P4, P5, P6 = "정확도의 함정", "네 칸으로 세기 (혼동 행렬)", "정밀도와 재현율", "기준 옮기기 (threshold)", "무엇을 볼지 정하기", "고르기용으로 고르고, 채점은 한 번만"
ROWS = json.loads(NB["dump"]["out"][0])
DATA = "proba = " + json.dumps([p for p, _ in ROWS]) + "\ny_val = [bool(int(c)) for c in \"" + "".join(str(a) for _, a in ROWS) + "\"]"
HALF = json.loads(NB["dump"]["out"][3])
CELLS, CHECKS = [], {}


def run(before, code):
    r = subprocess.run([sys.executable, "-c", before + "\n" + code], text=True, capture_output=True, timeout=30)
    return (r.stdout + (r.stderr.strip().split("\n")[-1] if r.returncode else "")).rstrip("\n").split("\n")


def cell(id, slide, part, title, code, fix=None, wrong=(), hint="", before=""):
    """fix는 (바꿀 글자, 바꾼 글자). 있으면 고쳐 보는 칸이고, 견줄 화면은 맞는 답의 것이에요. wrong도 같은 자리를 바꿔 봐요."""
    code = code.strip("\n")
    good = code if fix is None else code.replace(*fix)
    expect = run(before, good)
    base = {"kind": "python", "chain": id, "page": PAGE[slide], "part": part}
    if before:
        CELLS.append({"id": id + "0", **base, "title": "준비", "code": before, "hidden": True})
    CELLS.append({"id": id, **base, "title": title, "code": code, "expect": expect, **({"diff": hint} if hint else {})})
    if fix:
        bad = [code.replace(fix[0], w) for w in wrong]
        for w in [code, *bad]:
            got = run(before, w)
            if got == expect or w == good:
                sys.exit(f"{id}: 틀린 답이 맞는 답과 같은 화면이에요\n{w}")
            print(f"{id} 틀린 답 → {got[-1]}")
        CHECKS[id] = {"fix": good, "wrong": bad}
    print(id, title, "\n   " + "\n   ".join(expect))


def replay(id, slide, part, title, *names, **note):
    CELLS.append({"id": id, "kind": "replay", "nb": True, "page": PAGE[slide], "part": part, "title": title, "steps": [
        {"cmd": NB[k]["code"], "out": NB[k]["out"], **({"note": note[k]} if k in note else {})} for k in names]})


replay("first", "model", P1, "정확도 93.2%인 모델이 노쇼를 몇 명 찾았을까", "data", "split", "model", "zero", "always",
       model="93.2%예요. 다음 셀을 돌리기 전에 노쇼 32명 중 몇 명을 찾았을지 맞혀 봐요.", zero="한 명도 못 찾았어요.", always="아무것도 안 배운 모델이 0.4%p 더 높아요.")
cell("base", "always", P1, "늘 온다고만 답하면 몇 %를 맞힐까", '''total, noshow = 500, 32
right = 466

print(f"우리 모델: {right / total:.1%}")
print(f"늘 온다: {noshow / total:.1%}")''', ("{noshow / total", "{(total - noshow) / total"), ["{(total - right) / total", "{right / total", "{noshow / right"],
     "고쳐 보는 칸이에요. 늘 온다고만 답하는 모델이 맞히는 것은 온 손님이에요. 마지막 줄의 식을 고쳐서 우리 모델과 견줘 봐요.")

cell("ten", "count", P2, "예약 10건을 네 갈래로 세기", NB["ten"]["code"])
cell("cells", "cm500", P2, "예약 500건에서 놓침과 헛알림을 바로잡기", '''tp, fn, fp, tn = 0, 0, 0, 0
for i in range(len(proba)):
    alarm = proba[i] >= 0.5
    gone = y_val[i]
    if alarm and gone:
        tp += 1
    elif alarm:
        fn += 1
    elif gone:
        fp += 1
    else:
        tn += 1

print("찾음", tp, "놓침", fn, "헛알림", fp, "넘김", tn)''', ("    elif alarm:\n        fn += 1\n    elif gone:\n        fp += 1", "    elif alarm:\n        fp += 1\n    elif gone:\n        fn += 1"),
     ["    elif alarm:\n        fp += 1\n    elif gone:\n        fp += 1", "    elif not gone:\n        fn += 1\n    elif alarm:\n        fp += 1", "    elif not alarm:\n        fn += 1\n    elif gone:\n        fp += 1"],
     "고쳐 보는 칸이에요. 이 모델은 노쇼 32명을 놓쳤는데 놓침이 2로 나와요. 알렸는데 온 손님과, 안 알렸는데 안 온 손님이 어느 칸인지 보고 두 갈래를 고쳐요. proba는 모델이 준 노쇼 확률, y_val은 실제로 안 왔는지예요.", DATA)

cell("rate", "hand", P3, "정밀도와 재현율의 나누는 수 바로잡기", '''tp, fn, fp, tn = 3, 1, 2, 4

precision = tp / (tp + fn)
recall = tp / (tp + fp)

print("정밀도:", precision)
print("재현율:", recall)''', ("precision = tp / (tp + fn)\nrecall = tp / (tp + fp)", "precision = tp / (tp + fp)\nrecall = tp / (tp + fn)"),
     ["precision = tp / (tp + tn)\nrecall = tp / (tp + fn)", "precision = tp / (tp + fp)\nrecall = tp / (tp + fp)", "precision = (tp + tn) / 10\nrecall = tp / (tp + fn)"],
     "고쳐 보는 칸이에요. 정밀도는 노쇼라고 알린 것 가운데, 재현율은 정말 노쇼인 것 가운데 찾은 비율이에요. 두 식의 나누는 수를 고쳐요.")
replay("skl", "hand", P3, "손으로 구한 값과 scikit-learn 값 맞춰 보기", "cm10", "sk", "swap",
       cm10="슬라이드 13쪽의 truth와 guess를 이어서 써요. 줄이 실제, 칸이 답이에요.", sk="손으로 구한 값과 같아요.", swap="정답과 답을 거꾸로 넣었어요. 오류 없이 두 값이 서로 바뀌어요.")

cell("cut", "table", P4, "기준을 바꿔 가며 예약 500건 채점하기", '''for t in [0.02, 0.05, 0.1, 0.2, 0.3, 0.5]:
    alarms = [y_val[i] for i in range(len(proba)) if proba[i] >= t]
    found = sum(alarms)
    print(t, "알림", len(alarms), "찾음", found, f"정밀도 {found / len(alarms):.1%} 재현율 {found / sum(y_val):.1%}")''', before=DATA)
cell("pick", "call", P5, "재현율 80%를 지키는 가장 높은 기준 찾기", '''def recall(t):
    found = [proba[i] >= t for i in range(len(proba)) if y_val[i]]
    return sum(found) / len(found)

def pick():
    best = 0.01
    for i in range(1, 51):
        t = i / 100
        if recall(t) >= 0.8:
            return t
    return best

best = pick()
calls = sum(chance >= best for chance in proba)
print("기준:", best, "전화할 예약:", calls, f"재현율: {recall(best):.1%}")''', ("            return t", "            best = t"), ["            best = t\n        return best", "            best = i", "            break"],
     "고쳐 보는 칸이에요. 조건에 맞는 첫 기준에서 멈춰서 전화를 너무 많이 걸어요. 끝까지 돌면서 가장 높은 기준을 기억하게 return t 줄을 고쳐요.", DATA)

val = ", ".join(f"{t}: {a}" for t, a, _ in HALF)
fresh = ", ".join(f"{t}: {b}" for t, _, b in HALF)
cell("once", "three", P6, "채점용을 보고 고른 코드 바로잡기", f'''# 기준마다 잰 재현율이에요
val = {{{val}}}
test = {{{fresh}}}

best = 0.01
for t in val:
    if test[t] >= 0.8:
        best = t

print("기준:", best, f"보고할 재현율: {{test[best]:.1%}}")''', ("if test[t] >= 0.8", "if val[t] >= 0.8"), ["if test[t] >= 0.75", "if val[t] >= 0.9", "if val[t] >= 0.8 and test[t] >= 0.8"],
     "고쳐 보는 칸이에요. 채점용 test를 보면서 80%를 넘는 기준을 골라서 84.4%라고 보고했어요. 고를 때는 고르기용 val만 보고, 보고할 점수만 test에서 재요. 33쪽 실험에서 씨앗 값 36으로 나눈 두 500건의 실제 값이에요.")
replay("end", "repeat", P6, "200번 재 보고, 채점용은 한 번만 열기", "pick", "repeat", "seeds", "final",
       pick="앞에서 만든 proba를 이어서 써요. 고르기용에서 기준 0.09를 골랐어요.", repeat="고른 자리의 점수가 평균 2.9%p 높아요.", seeds="다섯 번 가운데 세 번은 처음 보는 쪽이 더 높아요. 한 번만 재면 거꾸로 나오기도 해요.", final="80%에 못 미쳤지만 기준을 바꾸지 않고 78.1%라고 보고해요.")

ver = RAW["version"]
data = {"v": 1, "kind": "python", "source": f"179-classification-metrics/tools/practice.py. 파이썬 칸은 {sys.version.split()[0]}, 재생형은 tools/run_nb.py를 실제 Jupyter 커널로 돌린 출력({ver})이에요.", "cells": CELLS}
(HERE.parent / "practice.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
if len(sys.argv) > 1:
    pathlib.Path(sys.argv[1]).write_text(json.dumps(CHECKS, ensure_ascii=False, indent=1), encoding="utf-8")
print("칸", sum(not c.get("hidden") for c in CELLS), "개")
