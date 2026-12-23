"""datasets/reservations.csv를 만들어요. 규칙을 정해 두고 NumPy 난수로 만든 연습용 예약이에요. 실제 가게의 기록이 아니에요.

    python tools/make_data.py

씨앗 값은 42예요. 같은 NumPy로 다시 돌리면 같은 파일이 나와요.
노쇼 확률은 일찍 예약할수록, 전에 노쇼를 했을수록 올라가고, 예약금을 내면 크게 내려가요.
"""
import pathlib

import numpy as np
import pandas as pd

OUT = pathlib.Path(__file__).resolve().parent.parent / "datasets" / "reservations.csv"


def make(seed, n):
    rng = np.random.default_rng(seed)
    lead_days = rng.integers(0, 31, n)                               # 며칠 전에 예약했나 (0~30)
    past_noshow = rng.choice([0, 1, 2, 3], n, p=[.75, .15, .07, .03])  # 전에 노쇼한 횟수
    deposit = rng.integers(0, 2, n)                                  # 예약금을 냈나 (0 안 냄, 1 냄)
    z = -4.6 + 0.13 * lead_days + 0.3 * past_noshow - 3 * deposit
    chance = 1 / (1 + np.exp(-z))                                    # 머신러닝 기초 6강의 S자 곡선
    noshow = rng.uniform(0, 1, n) < chance
    return pd.DataFrame({"lead_days": lead_days, "past_noshow": past_noshow, "deposit": deposit, "noshow": noshow})


if __name__ == "__main__":
    df = make(42, 2000)
    df.to_csv(OUT, index=False)
    print(OUT.name, df.shape, "노쇼", int(df["noshow"].sum()))
