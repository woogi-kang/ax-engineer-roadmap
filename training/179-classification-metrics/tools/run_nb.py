"""덱과 해설에 나오는 노트북 셀을 실제 Jupyter 커널로 돌려서 tools/out.json, tools/demo.log, src/metrics.ipynb에 남겨요.

    cd ml-basics폴더 && .venv/bin/python <이 폴더>/tools/run_nb.py

MAIN은 metrics.ipynb 한 권이에요. 위에서부터 한 커널로 이어서 돌려요. 맨 끝의 dump만 노트북에서 빼요. SIDE는 일부러 틀리게 쓴 셀이라 앞 셀 몇 개만 이어서 따로 돌려요.
오류는 마지막 줄만, 경고는 <stderr>로 남겨요.
"""
import json
import pathlib
import re
import sys

import nbclient
import nbformat

HERE = pathlib.Path(__file__).resolve().parent

PICK_P = '''def pick_p(answers, chances):
    """알림이 10건 이상인 기준 가운데 정밀도가 가장 높은 값을 돌려줘요."""
    best_p, top = 0.01, 0
    for i in range(1, 51):
        t = i / 100
        pred = chances >= t
        if pred.sum() >= 10 and precision_score(answers, pred) > top:
            best_p, top = t, precision_score(answers, pred)
    return best_p'''

MAIN = {
    "data": '''import pandas as pd

df = pd.read_csv("datasets/reservations.csv")

print(df.shape)
print(df["noshow"].value_counts())
df.head()''',
    "split": '''from sklearn.model_selection import train_test_split

X = df[["lead_days", "past_noshow", "deposit"]]
y = df["noshow"]

# 채점용 500건을 먼저 떼어 덮어 두기
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=500, random_state=42, stratify=y
)
# 남은 1500건에서 고르기용 500건 떼기
X_fit, X_val, y_fit, y_val = train_test_split(
    X_train, y_train, test_size=500, random_state=42, stratify=y_train
)

print("학습용", len(X_fit), "고르기용", len(X_val), "채점용", len(X_test))
print("고르기용의 노쇼:", y_val.sum())''',
    "model": '''from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
X_fit_scaled = scaler.fit_transform(X_fit)
X_val_scaled = scaler.transform(X_val)

model = LogisticRegression(max_iter=1000)
model.fit(X_fit_scaled, y_fit)

print(f"정확도: {model.score(X_val_scaled, y_val):.1%}")''',
    "zero": '''pred = model.predict(X_val_scaled)

print("실제 노쇼:", y_val.sum())
print("노쇼라고 답한 예약:", pred.sum())
print("그중 진짜 노쇼:", (pred & y_val).sum())''',
    "always": '''from sklearn.dummy import DummyClassifier

always = DummyClassifier(strategy="most_frequent")
always.fit(X_fit_scaled, y_fit)

print("앞의 5건에 한 답:", always.predict(X_val_scaled[:5]))
print(f"정확도: {always.score(X_val_scaled, y_val):.1%}")''',
    "ten": '''truth = [True, False, True, False, False, True, False, True, False, False]
guess = [True, True, True, False, False, False, False, True, True, False]

tp, fn, fp, tn = 0, 0, 0, 0
for i in range(len(truth)):
    if truth[i] and guess[i]:
        tp += 1
    elif truth[i]:
        fn += 1
    elif guess[i]:
        fp += 1
    else:
        tn += 1

print("찾음", tp, "놓침", fn, "헛알림", fp, "넘김", tn)''',
    "cm10": '''from sklearn.metrics import confusion_matrix

cm = confusion_matrix(truth, guess)
print(cm)
print("놓침:", cm[1, 0])''',
    "cm500": '''cm = confusion_matrix(y_val, pred)
pd.DataFrame(cm, index=["실제 옴", "실제 노쇼"], columns=["온다고 답", "노쇼라고 답"])''',
    "hand": '''precision = tp / (tp + fp)
recall = tp / (tp + fn)

print("정밀도:", precision)
print("재현율:", recall)''',
    "sk": '''from sklearn.metrics import precision_score, recall_score

print("정밀도:", precision_score(truth, guess))
print("재현율:", recall_score(truth, guess))''',
    "swap": '''print("정밀도:", precision_score(guess, truth))
print("재현율:", recall_score(guess, truth))''',
    "pos": '''print(f"노쇼를 찾는 쪽으로 두면: {recall_score(y_val, pred):.1%}")
print(f"온 손님을 찾는 쪽으로 두면: {recall_score(y_val, pred, pos_label=False):.1%}")''',
    "warn": '''print("정밀도:", precision_score(y_val, always.predict(X_val_scaled)))''',
    "proba": '''proba = model.predict_proba(X_val_scaled)[:, 1]

print("가장 큰 확률:", proba.max().round(3))
print("0.5를 넘은 예약:", (proba >= 0.5).sum())''',
    "t01": '''pred = proba >= 0.1

print(confusion_matrix(y_val, pred))
print(f"정밀도: {precision_score(y_val, pred):.1%}")
print(f"재현율: {recall_score(y_val, pred):.1%}")
print(f"정확도: {(pred == y_val).mean():.1%}")''',
    "table": '''rows = []
for t in [0.02, 0.05, 0.1, 0.2, 0.3, 0.5]:
    pred = proba >= t
    rows.append({
        "기준": t,
        "알림": pred.sum(),
        "찾음": (pred & y_val).sum(),
        "정밀도": precision_score(y_val, pred),
        "재현율": recall_score(y_val, pred),
    })
pd.DataFrame(rows).round(3)''',
    "plot": '''import matplotlib.pyplot as plt

ts = [i / 100 for i in range(1, 36)]
plt.plot(ts, [precision_score(y_val, proba >= t) for t in ts], label="precision")
plt.plot(ts, [recall_score(y_val, proba >= t) for t in ts], label="recall")
plt.xlabel("threshold")
plt.legend()
plt.show()''',
    "wobble": '''for t in [0.2, 0.25, 0.3, 0.35]:
    pred = proba >= t
    print(t, "알림", pred.sum(), "찾음", (pred & y_val).sum(), f"정밀도 {precision_score(y_val, pred):.1%}")''',
    "f1": '''from sklearn.metrics import f1_score

print("손으로:", round(2 * precision * recall / (precision + recall), 3))
print("f1_score:", round(f1_score(truth, guess), 3))

for t in [0.09, 0.2]:
    pred = proba >= t
    print(t, f"F1 {f1_score(y_val, pred):.3f}", "놓침", (y_val & (proba < t)).sum())''',
    "pick": '''def pick(answers, chances):
    """재현율이 0.8 이상인 기준 가운데 가장 높은 값을 돌려줘요."""
    best = 0.01
    for i in range(1, 51):
        t = i / 100
        if recall_score(answers, chances >= t) >= 0.8:
            best = t
    return best

best = pick(y_val, proba)
pred = proba >= best
print("기준:", best, "전화할 예약:", pred.sum())
print(f"재현율: {recall_score(y_val, pred):.1%}")
print(f"정밀도: {precision_score(y_val, pred):.1%}")''',
    "cancel": '''for t in [0.3, 0.35, 0.36, 0.38, 0.5]:
    pred = proba >= t
    print(t, "취소할 자리", pred.sum(), f"정밀도 {precision_score(y_val, pred):.1%}")''',
    "repeat": '''picked, fresh = [], []
for seed in range(200):
    X_1, X_rest, y_1, y_rest = train_test_split(X_train, y_train, test_size=1000, random_state=seed, stratify=y_train)
    X_2, X_3, y_2, y_3 = train_test_split(X_rest, y_rest, test_size=500, random_state=seed, stratify=y_rest)
    s = StandardScaler()
    m = LogisticRegression(max_iter=1000)
    m.fit(s.fit_transform(X_1), y_1)
    proba_2 = m.predict_proba(s.transform(X_2))[:, 1]
    proba_3 = m.predict_proba(s.transform(X_3))[:, 1]

    t = pick(y_2, proba_2)
    picked.append(recall_score(y_2, proba_2 >= t))
    fresh.append(recall_score(y_3, proba_3 >= t))

result = pd.DataFrame({"고른 500건": picked, "처음 보는 500건": fresh})
result.mean().round(3)''',
    "seeds": '''print(result.head().round(3))
print("고른 쪽이 더 높았던 횟수:", (result["고른 500건"] > result["처음 보는 500건"]).sum())''',
    "final": '''X_test_scaled = scaler.transform(X_test)
proba_test = model.predict_proba(X_test_scaled)[:, 1]
pred_test = proba_test >= best

print("기준:", best)
print(confusion_matrix(y_test, pred_test))
print(f"재현율: {recall_score(y_test, pred_test):.1%}")
print(f"정밀도: {precision_score(y_test, pred_test):.1%}")''',
}

# 6파트의 반복 실험을 정밀도로 바꾼 것. 앞 셀의 pick, result를 덮어쓰지 않게 이름을 다르게 지어요.
MAIN["pick-p"] = PICK_P
MAIN["repeat-p"] = MAIN["repeat"].replace("recall_score(", "precision_score(").replace("pick(y_2", "pick_p(y_2").replace("result", "result_p")
# 덱의 점 그림, 눌러 보기 장, 막대그래프와 실습 칸이 쓰는 값이에요. 노트북에는 없는 셀이에요.
MAIN["dump"] = '''print([[round(float(p), 4), int(a)] for p, a in zip(proba, y_val)])
print((result["고른 500건"] - result["처음 보는 500건"]).round(4).tolist())
print([[t, float(precision_score(y_val, proba >= t)), float(recall_score(y_val, proba >= t))] for t in ts])

X_1, X_rest, y_1, y_rest = train_test_split(X_train, y_train, test_size=1000, random_state=36, stratify=y_train)
X_2, X_3, y_2, y_3 = train_test_split(X_rest, y_rest, test_size=500, random_state=36, stratify=y_rest)
s = StandardScaler()
m = LogisticRegression(max_iter=1000).fit(s.fit_transform(X_1), y_1)
print([[i / 100] + [round(float(recall_score(y, m.predict_proba(s.transform(X))[:, 1] >= i / 100)), 3) for X, y in ((X_2, y_2), (X_3, y_3))] for i in range(4, 13)])'''

SIDE = {
    "label": (["ten", "sk"], '''precision_score(["노쇼", "옴", "노쇼"], ["노쇼", "노쇼", "노쇼"])'''),
    "label-ok": (["ten", "sk"], '''print(precision_score(["노쇼", "옴", "노쇼"], ["노쇼", "노쇼", "노쇼"], pos_label="노쇼"))'''),
    "allnames": (["data", "split", "model"], '''print("보기 순서:", model.classes_)
print("0번 칸을 꺼내면:", (model.predict_proba(X_val_scaled)[:, 0] >= 0.1).sum())'''),
}


PARTS = {"data": "분류 모델 채점하기", "split": "1. 정확도의 함정", "ten": "2. 네 칸으로 세기 (혼동 행렬)", "hand": "3. 정밀도와 재현율", "proba": "4. 기준 옮기기 (threshold)",
         "pick": "5. 무엇을 볼지 정하기", "repeat": "6. 고르기용으로 고르고, 채점은 한 번만", "pick-p": "더 해 보기: 정밀도로 고르면 얼마나 부풀려질까요"}


def save(nb):
    """강의를 마친 모양의 노트북. 셀 번호가 슬라이드와 같아요. 경고에 찍힌 폴더 이름은 줄여요."""
    out = nbformat.v4.new_notebook(metadata={"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}})
    for i, (k, c) in enumerate(zip(MAIN, nb.cells)):
        if k == "dump":
            continue
        if k in PARTS:
            out.cells.append(nbformat.v4.new_markdown_cell(("# " if k == "data" else "## ") + PARTS[k], id=f"part-{i}"))
        d = nbformat.v4.new_code_cell(c.source, id=f"cell-{i + 1}", execution_count=c.execution_count, outputs=c.outputs)
        for o in d.outputs:
            if "text" in o:
                o["text"] = re.sub(r"/\S*/site-packages", ".venv/.../site-packages", o["text"])
        out.cells.append(d)
    nbformat.validate(out)
    (HERE.parent / "src").mkdir(exist_ok=True)
    nbformat.write(out, HERE.parent / "src" / "metrics.ipynb")


def run(cells, keep=False):
    nb = nbformat.v4.new_notebook()
    nb.cells = [nbformat.v4.new_code_cell(c) for c in cells]
    nbclient.NotebookClient(nb, kernel_name="python3", allow_errors=True, timeout=600).execute()
    if keep:
        save(nb)
    res = []
    for c in nb.cells:
        out, err, img = [], [], None
        for o in c.outputs:
            if o.output_type == "error":
                out.append(f"{o.ename}: {o.evalue}")
            elif o.output_type == "stream":
                (err if o.name == "stderr" else out).append(o.text.rstrip("\n"))
            else:
                d = o.get("data", {})
                img = d.get("image/png", img)
                if "text/plain" in d and "image/png" not in d:
                    out.append(d["text/plain"])
        res.append({"n": c.execution_count, "code": c.source, "out": "\n".join(out).split("\n") if out else [],
                    "err": re.sub(r"/\S*/site-packages", ".venv/.../site-packages", "\n".join(err)).split("\n") if err else [], "img": bool(img)})
    return res


if __name__ == "__main__":
    data = dict(zip(MAIN, run(list(MAIN.values()), keep=True), strict=True))
    for k, (before, *cells) in SIDE.items():
        got = run([MAIN[b] for b in before] + cells)[len(before):]
        for i, g in enumerate(got):
            data[k if len(got) == 1 else f"{k}{i}"] = g
    import sklearn
    import numpy
    import pandas
    ver = f"Python {sys.version.split()[0]}, scikit-learn {sklearn.__version__}, pandas {pandas.__version__}, numpy {numpy.__version__}"
    (HERE / "out.json").write_text(json.dumps({"version": ver, "cells": data}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(HERE / "demo.log", "w", encoding="utf-8") as f:
        print("#", ver, file=f)
        for k, c in data.items():
            print(f"\n=== {k} [{c['n']}]\n{c['code']}\n---", *c["out"], *(["<stderr>", *c["err"]] if c["err"] else []), *(["(그림)"] if c["img"] else []), sep="\n", file=f)
    print(ver, len(data), "셀")
