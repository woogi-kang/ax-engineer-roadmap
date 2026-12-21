# 중고차 연습 데이터 120대를 만들어 datasets/used_cars.csv로 저장해요.
# 데이터 분석 3강처럼 정답 규칙을 먼저 정하고, 흔들림을 섞어 만들어요.
# 실행: uv run make_data.py (ml-basics 폴더에서, datasets 폴더가 있어야 해요)
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 120

# 연식(년): 1~12년 된 차
age = rng.choice(12, n) + 1
# 주행거리(만 km): 오래된 차일수록 많이 달렸어요
mileage = (age * 1.2 + rng.uniform(0, 6, n)).round(1)
# 배기량(cc): 차급을 숫자로 적었어요. 1000 경차, 1600 소형, 2000 중형, 2500 준대형, 3300 대형
engine = rng.choice([1000, 1600, 2000, 2500, 3300], n)
# 사고 횟수: 대부분 0번이에요
accidents = rng.choice([0, 0, 0, 0, 0, 1, 1, 2, 3], n)
# 전 차주 나이: 가격과도, 팔리는 날짜와도 상관없게 만든 열이에요
owner_age = rng.uniform(25, 65, n).round().astype(int)   # astype(int): 소수점 없는 정수로 바꿔요

# 가격(만 원) 정답 규칙: 900 + 배기량 × 0.8 - 연식 × 90 - 주행거리 × 15 - 사고 × 150
price = 900 + engine * 0.8 - age * 90 - mileage * 15 - accidents * 150
price = (price + rng.normal(0, 200, n)).round(-1).astype(int)

# 팔릴 때까지 걸린 날: 오래되고 사고가 많고 큰 차일수록 오래 걸려요
days = 2 + age * 2.5 + accidents * 10 + mileage * 0.5 + (engine - 2000) * 0.01
days = (days + rng.normal(0, 8, n)).round()
days[days < 3] = 3
days = days.astype(int)

cars = pd.DataFrame({
    "age": age,
    "mileage": mileage,
    "engine": engine,
    "accidents": accidents,
    "owner_age": owner_age,
    "price": price,
    "days": days,
})
print(cars.describe().round(1))
print("30일 안에 팔린 차:", (cars["days"] <= 30).sum(), "대")

cars.to_csv("datasets/used_cars.csv", index=False)
