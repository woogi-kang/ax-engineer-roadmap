# 공유 자전거 1년 대여 기록(연습 데이터)을 만들어요.
# 데이터 분석 3강처럼 정답 규칙을 정해 두고 NumPy 난수(시드 42)로 만들어서, 정리한 결과가 맞는지 확인할 수 있어요.
#
# 정답 규칙(하루 대여 수)
#   (400 + 기온 × 28 + 주말(토, 일)이면 250) × 날씨(맑음 1, 흐림 0.9, 비 0.5) + 잡음(평균 0, 표준편차 60)
#
# 일부러 섞은 문제
#   기온 빈칸 10칸, 날씨 빈칸 6칸, 대여 수 9999(계수기 오류) 3칸, 같은 날 기록이 두 번 들어간 행 5줄
#
# 실행: uv run make_data.py  (datasets/bike_rentals.csv를 만들어요)
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

month_days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
month_temp = [5, 7, 10, 14, 19, 23, 26, 27, 23, 18, 12, 7]   # 달마다 평균 기온
weekdays = ["수", "목", "금", "토", "일", "월", "화"]          # 2025년 1월 1일은 수요일

# 1. 날짜, 몇 번째 날, 월, 요일
dates = []
days = []
months = []
names = []
day = 0
for m in range(1, 13):
    for d in range(1, month_days[m - 1] + 1):
        day += 1
        dates.append(f"2025-{m:02d}-{d:02d}")
        days.append(day)
        months.append(m)
        names.append(weekdays[(day - 1) % 7])
n = len(days)   # 365

# 2. 기온과 날씨
base = np.array([month_temp[m - 1] for m in months])
temp = (base + rng.normal(0, 2, n)).round(1)
weather = rng.choice(["맑음", "흐림", "비"], n, p=[0.6, 0.25, 0.15])

# 3. 정답 규칙으로 대여 수 만들기
weekend = np.array([w == "토" or w == "일" for w in names])
rentals = 400 + temp * 28
rentals[weekend] += 250
rentals[weather == "흐림"] *= 0.9
rentals[weather == "비"] *= 0.5
rentals = (rentals + rng.normal(0, 60, n)).round().astype(int)

df = pd.DataFrame({
    "date": dates,
    "day": days,
    "month": months,
    "weekday": names,
    "weather": weather,
    "temp": temp,
    "rentals": rentals,
})

# 4. 일부러 문제 섞기 (겹치지 않게 날 24개를 뽑아 나눠 써요)
picked = rng.choice(n, 24, replace=False)
df.loc[picked[:10], "temp"] = np.nan        # 기온 센서가 빠진 날
df.loc[picked[10:16], "weather"] = np.nan   # 날씨를 안 적은 날
df.loc[picked[16:19], "rentals"] = 9999     # 계수기 오류
twice = df.loc[picked[19:24]]               # 같은 날 기록이 두 번 들어간 행
df = pd.concat([df, twice]).sort_values("day", kind="stable")

df.to_csv("datasets/bike_rentals.csv", index=False)
print(df.shape)
