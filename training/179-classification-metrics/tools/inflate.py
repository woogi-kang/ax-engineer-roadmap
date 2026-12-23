"""6파트의 "부풀려진 만큼"이 이 표 하나의 우연이 아닌지 봐요. 같은 규칙(make_data.py)으로 예약을 새로 만들어 재요.

    python tools/inflate.py > tools/inflate.log

씨앗 값 0~199마다 새 예약을 만들어 1000건으로 학습하고, n건을 보고 기준을 고른 뒤, 고르지 않은 새 예약 20000건으로 다시 재요.
"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from make_data import make

COLS = ["lead_days", "past_noshow", "deposit"]
TS = [i / 100 for i in range(1, 51)]


def for_call(y, chance):
    """재현율이 0.8 이상인 기준 가운데 가장 높은 값"""
    return max([t for t in TS if (chance[y] >= t).mean() >= .8], default=.01)


def for_cancel(y, chance):
    """알림이 10건 이상인 기준 가운데 정밀도가 가장 높은 값"""
    ok = [t for t in TS if (chance >= t).sum() >= 10]
    return max(ok, key=lambda t: y[chance >= t].mean())


recall = lambda y, c, t: (c[y] >= t).mean()
precision = lambda y, c, t: y[c >= t].mean()
for n in (500, 5000):
    got = {"재현율": [], "정밀도": []}
    for seed in range(200):
        df = make(seed, 1000 + n + 20000)
        X, y = df[COLS].to_numpy(), df["noshow"].to_numpy()
        a, b = slice(1000, 1000 + n), slice(1000 + n, None)
        s = StandardScaler()
        m = LogisticRegression(max_iter=1000).fit(s.fit_transform(X[:1000]), y[:1000])
        c = m.predict_proba(s.transform(X))[:, 1]
        for name, rule, score in (("재현율", for_call, recall), ("정밀도", for_cancel, precision)):
            t = rule(y[a], c[a])
            got[name].append((score(y[a], c[a], t), score(y[b], c[b], t)))
    for name, v in got.items():
        v = np.array(v)
        print(f"{n}건을 보고 {name}로 고름: 고른 자리 {v[:, 0].mean():.1%}, 새 예약 {v[:, 1].mean():.1%}, 차이 {(v[:, 0] - v[:, 1]).mean() * 100:.1f}%p (표준오차 {(v[:, 0] - v[:, 1]).std() / 200 ** .5 * 100:.1f})")
