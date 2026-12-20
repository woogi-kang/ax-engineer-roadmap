# 중고차 가격 예측과 빨리 팔릴 차 고르기

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| 머신러닝 기초 | 응용 | 3시간 | 머신러닝 기초 1~6강 |

<!-- /curriculum:top -->

> 중고차 120대의 연습 데이터로 가격을 맞히는 회귀 모델과, 30일 안에 팔릴 차를 고르는 분류 모델을 만들어요. 그래프로 쓸 열을 고르고, 학습용과 채점용으로 나누고, 선형 회귀와 경사 하강법, KNN, 로지스틱 회귀를 차례로 써 본 뒤 처음 보는 30대로 채점해요. 머신러닝 기초 과목에서 배운 흐름을 노트북 하나에서 처음부터 끝까지 다시 밟아요.

## 완성하면

노트북 `used_cars.ipynb` 하나에 그래프 셋과 채점 결과가 남아요. 마지막 셀의 채점표는 이렇게 나와요.

```text
       할 일                  모델   점수       값
0    가격 예측    LinearRegression  MAE  149만 원
1    가격 예측    LinearRegression   R2   0.953
2  빨리 팔릴 차            KNN(K=7)  정확도  93.33%
3  빨리 팔릴 차  LogisticRegression  정확도  96.67%
```

고른 열과 `random_state`가 같으면 숫자도 똑같이 나와요. 다른 열이나 다른 K를 골랐다면 숫자는 달라도 괜찮아요. 왜 그렇게 골랐는지 노트북에 적어 두면 돼요.

노트북 맨 끝 마크다운 셀에는 쓴 열, 점수, 새 차 한 대의 예상 가격과 30일 안에 팔릴 확률을 몇 줄로 정리해요.

## 준비

- [NumPy와 pandas 시작하기](../../45-numpy-pandas)부터 쓰던 `ml-basics` 폴더를 그대로 써요. numpy, pandas, seaborn, matplotlib, scikit-learn이 들어 있어야 해요. 빠진 게 있으면 `uv add 패키지`로 넣어요.
- 시작 파일 두 개를 받아요.
  - [used_cars.csv](./starter/used_cars.csv): 중고차 120대의 연습 데이터예요. `ml-basics/datasets/`에 넣어요.
  - [used_cars.ipynb](./starter/used_cars.ipynb): 단계마다 할 일을 적어 둔 노트북이에요. `ml-basics/`에 넣고 VS Code에서 열어 커널은 `.venv`를 골라요.
- 데이터는 [데이터 시각화와 연습 데이터 만들기](../../47-plot-data)처럼 정답 규칙을 정해 두고 NumPy 난수로 만든 연습용이에요. 실제 시세가 아니에요. 열은 일곱 개예요.

| 열 | 뜻 |
| --- | --- |
| `age` | 연식(몇 년 된 차인지) |
| `mileage` | 주행거리(만 km) |
| `engine` | 배기량(cc). 1000 경차, 1600 소형, 2000 중형, 2500 준대형, 3300 대형 |
| `accidents` | 사고 횟수 |
| `owner_age` | 전 차주 나이 |
| `price` | 판매 가격(만 원) |
| `days` | 내놓고 팔릴 때까지 걸린 날 |

- 새 차 한 대를 끝까지 따라가요. 5년 된 2000cc 차로, 7.0만 km를 달렸고 사고가 1번 있었어요.

## 단계

### 1. 쓸 열을 골라요

- `price`를 세로축에 두고, 나머지 다섯 열(`days` 빼고)의 산점도를 `plt.subplots(1, 5)`의 칸마다 그려요.
- `cars.corr()`로 상관계수 표를 만들고 히트맵으로 그려요.
- `corr["price"]`로 가격 줄만 꺼내 숫자를 읽어요.
- 가격 예측에 쓸 열을 고르고, 고른 까닭을 마크다운 셀에 한두 줄로 적어요.

<details><summary>힌트</summary>

칸 다섯 개는 `for i in range(len(columns)):` 안에서 `ax=axes[i]`로 골라요. 히트맵은 `vmin=-1, vmax=1`을 적어야 0이 가운데 색이에요. 상관계수가 0에 가까운 열은 빼도 돼요. 0.1보다 작아도 정답 규칙에 들어 있을 수 있으니, 애매하면 넣어 보고 3단계 기울기와 점수로 다시 판단해요.

</details>

다시 볼 강의: [다중 선형 회귀](../../50-multiple-regression)

### 2. 학습용과 채점용으로 나누고 크기를 맞춰요

- 고른 열을 `features` 리스트에 담고 `X = cars[features]`, `y = cars["price"]`로 나눠요.
- `train_test_split`으로 4분의 1(30대)을 채점용으로 떼어 놔요. `random_state=42`를 적어요.
- `StandardScaler`로 학습용은 `fit_transform`, 채점용은 `transform`해요.
- 바꾼 학습용 표의 열마다 평균이 0, 표준편차가 1인지 `mean(axis=0)`과 `std(axis=0)`로 확인해요.

<details><summary>힌트</summary>

돌려받는 순서는 X 학습, X 채점, y 학습, y 채점이에요. 순서를 바꿔 적으면 `Found input variables with inconsistent numbers of samples`가 나요. 평균이 `-0.`으로 찍혀도 0이에요.

</details>

다시 볼 강의: [학습·테스트 데이터 나누기와 스케일링](../../51-train-test-split)

### 3. 선형 회귀로 가격을 예측해요

- 학습용 표(`X_train`, 크기를 맞추지 않은 쪽)로 `LinearRegression`을 학습해요.
- 열마다 기울기를 찍고 "나머지 열은 그대로 두고 이 열만 1 늘리면"으로 읽어요.
- 채점용 30대로 MAE와 R²를 구해요. 학습용 R²도 구해서 비교해요.
- 새 차 한 대를 `pd.DataFrame`으로 만들어 가격을 예측해요.

<details><summary>힌트</summary>

`coef_`의 칸 순서는 `features`에 적은 열 순서예요. `for i in range(len(features)):`로 이름과 같이 찍으면 읽기 쉬워요. 새 차 표는 학습 때와 같은 열, 같은 순서로 만들어요. 채점용 R²가 학습용보다 높게 나올 수도 있어요. 채점용이 30대뿐이라 어떤 차가 뽑혔는지에 따라 흔들려요.

</details>

다시 볼 강의: [선형 회귀](../../48-linear-regression), [다중 선형 회귀](../../50-multiple-regression)

### 4. 학습률을 바꿔 학습 곡선을 비교해요

- 크기를 맞춘 표로 `SGDRegressor`를 만들고 `partial_fit`을 100번 불러 epoch마다 MSE를 기록하는 함수 `train(eta)`를 만들어요.
- `eta0`를 0.0001, 0.001, 0.01, 0.5로 바꿔 마지막 MSE와 채점용 R²를 찍어요.
- 0.0001, 0.001, 0.01 세 개의 학습 곡선을 한 그래프에 그려요.
- 어떤 학습률이 알맞은지 한 줄로 적어요.

<details><summary>힌트</summary>

학습률마다 모델을 새로 만들어야 처음부터 배워요. 그래서 `SGDRegressor(...)`를 함수 안에 둬요. 인자는 `loss="squared_error"`, `learning_rate="constant"`, `eta0=eta`, `shuffle=False`, `random_state=42`예요. 0.5에서는 오류 없이 숫자가 터져요. 그래프에 넣으면 다른 곡선이 바닥에 깔려 안 보이니 숫자로만 봐요.

</details>

다시 볼 강의: [경사 하강법](../../49-gradient-descent), [학습·테스트 데이터 나누기와 스케일링](../../51-train-test-split)

### 5. 30일 안에 팔릴 차를 골라요

- `y_fast = cars["days"] <= 30`으로 True와 False 정답을 만들고 `value_counts()`로 몇 대씩인지 봐요.
- 같은 `X`와 `y_fast`를 `stratify=y_fast`를 넣어 다시 나누고, 새 `StandardScaler`로 크기를 맞춰요.
- `KNeighborsClassifier`의 K를 1, 3, 5, 7, 9로 바꿔 채점용 정확도를 찍고 K 하나를 골라요.
- `LogisticRegression(max_iter=1000)`으로 학습하고 `classes_`, 가중치, 정확도를 찍어요.
- 새 차를 `transform`한 뒤 두 모델의 `predict`와 로지스틱 회귀의 30일 안에 팔릴 확률을 찍어요.

<details><summary>힌트</summary>

정답이 바뀌었으니 나누기와 크기 맞추기를 새로 해요. 2단계와 같은 이름(`X_train` 등)을 쓰면 회귀용 나눔이 덮이니, 3~4단계를 다시 돌리려면 2단계 셀부터 실행해요. KNN은 거리를 재서 다수결하니 크기를 맞춘 표를 그대로 써요. 확률은 `predict_proba(new_scaled)[0, 1]`이에요. `[0]`만 적으면 두 칸이 남아 f-string에서 `TypeError`가 나요.

</details>

다시 볼 강의: [KNN 분류 (얼굴 데이터)](../../52-face-knn), [로지스틱 회귀](../../53-logistic-regression)

### 6. 채점표와 결과를 한 장으로 정리해요

- 점수 넷(가격 예측의 MAE와 R², 두 분류 모델의 정확도)을 딕셔너리 리스트로 모아 `pd.DataFrame`으로 만들어요.
- 맨 끝에 마크다운 셀을 하나 만들고 채점표, 쓴 열과 뺀 열, 알맞은 학습률, 새 차의 예상 가격과 확률을 적어요.
- Restart 뒤 Run All로 처음부터 끝까지 다시 돌려 숫자가 그대로인지 봐요.

<details><summary>힌트</summary>

값을 `f"{lr_mae:,.0f}만 원"`, `f"{knn_acc:.2%}"`처럼 글자로 만들어 담으면 표가 깔끔해요. 마크다운 표는 `| 할 일 | 모델 | 점수 |` 줄 아래에 `| --- | --- | --- |`를 두고 한 줄씩 적어요.

</details>

다시 볼 강의: [경사 하강법](../../49-gradient-descent), [로지스틱 회귀](../../53-logistic-regression)

## 마무리 체크리스트

- [ ] 뺀 열이 있다면 왜 뺐는지 상관계수 숫자로 적었어요
- [ ] MAE, R², 정확도는 모두 채점용 30대로 구했어요
- [ ] `fit_transform`은 학습용에만 쓰고, 채점용과 새 차에는 `transform`만 썼어요
- [ ] 학습률 넷을 비교하고 알맞은 값을 골랐어요
- [ ] 새 차 한 대의 예상 가격과 30일 안에 팔릴 확률을 찍었어요
- [ ] Restart 뒤 Run All로 오류 없이 끝까지 돌아가요

## 더 해 보기

- `owner_age`까지 다섯 열로 다시 학습해 채점용 R²가 어떻게 바뀌는지 보세요.
- `random_state`를 0, 1, 2로 바꿔 가격 예측의 R²와 로지스틱 회귀 정확도가 얼마나 흔들리는지 표로 모아 보세요.
- 크기를 맞추지 않은 표로 KNN을 학습해 정확도를 비교해 보세요. 숫자가 큰 `engine`이 거리를 거의 다 차지해요.

## 예시 답안

다 해 본 뒤에 비교해 보세요. 고른 열이나 K가 다르면 숫자는 달라도 괜찮아요. 출력과 그래프가 든 노트북과 데이터를 만든 코드(`make_data.py`, 정답 규칙이 들어 있어요)는 [solution](./solution) 폴더에 있어요. 아래는 그 노트북의 주요 셀과 실제로 실행한 출력이에요.

1단계, 가격 줄의 상관계수

```python
corr = cars.corr()
corr["price"].round(2)
```

```text
age         -0.40
mileage     -0.35
engine       0.84
accidents   -0.07
owner_age   -0.05
price        1.00
days         0.09
Name: price, dtype: float64
```

`owner_age`는 가격과 상관없어서 뺐어요. `accidents`는 0에 가깝지만 넣어 보니 기울기가 -95로 나와서 남겼어요.

2단계와 3단계, 나누고 선형 회귀로 채점하기

```python
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

features = ["age", "mileage", "engine", "accidents"]
X = cars[features]
y = cars["price"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

model = LinearRegression()
model.fit(X_train, y_train)

for i in range(len(features)):
    print(features[i], "기울기:", round(model.coef_[i], 1))
print("절편:", round(model.intercept_, 1))

test_pred = model.predict(X_test)
lr_mae = mean_absolute_error(y_test, test_pred)
lr_r2 = r2_score(y_test, test_pred)

print(f"채점용 MAE: {lr_mae:,.0f}만 원")
print(f"채점용 R2: {lr_r2:.3f}")
print(f"학습용 R2: {r2_score(y_train, model.predict(X_train)):.3f}")

new_car = pd.DataFrame({"age": [5], "mileage": [7.0], "engine": [2000], "accidents": [1]})
price_pred = model.predict(new_car)[0]
print(f"예상 가격: {price_pred:,.0f}만 원")
```

```text
age 기울기: -56.4
mileage 기울기: -48.2
engine 기울기: 0.8
accidents 기울기: -95.0
절편: 910.0
채점용 MAE: 149만 원
채점용 R2: 0.953
학습용 R2: 0.928
예상 가격: 1,848만 원
```

`age`와 `mileage`는 서로 상관계수가 0.91이에요. 두 열이 같이 오르내려서 기울기를 나눠 가졌어요. 기울기는 단위가 달라서 크기만 보고 어느 열이 더 중요하다고 말하지 않아요.

4단계, 학습률 비교

```python
from sklearn.linear_model import SGDRegressor
from sklearn.metrics import mean_squared_error

def train(eta, epochs=100):
    sgd = SGDRegressor(loss="squared_error", learning_rate="constant",
                       eta0=eta, shuffle=False, random_state=42)
    losses = []
    for epoch in range(epochs):
        sgd.partial_fit(X_train_scaled, y_train)
        losses.append(mean_squared_error(y_train, sgd.predict(X_train_scaled)))
    return sgd, losses

for eta in [0.0001, 0.001, 0.01, 0.5]:
    sgd, losses = train(eta)
    r2 = r2_score(y_test, sgd.predict(X_test_scaled))
    print("eta0 =", eta, "| 마지막 MSE =", round(losses[-1]), "| 채점용 R2 =", round(r2, 3))
```

```text
eta0 = 0.0001 | 마지막 MSE = 602202 | 채점용 R2 = 0.149
eta0 = 0.001 | 마지막 MSE = 42119 | 채점용 R2 = 0.953
eta0 = 0.01 | 마지막 MSE = 42202 | 채점용 R2 = 0.954
eta0 = 0.5 | 마지막 MSE = 993722772897578618978304 | 채점용 R2 = -1.4699938282966879e+18
```

0.0001은 100번으로는 아직 내려가는 중이고, 0.5는 숫자가 터졌어요. 0.01은 몇 epoch 만에 바닥에 닿고 R²가 선형 회귀와 비슷해요. 학습 곡선 그림은 노트북에서 봐요.

5단계, 30일 안에 팔릴 차

```python
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression

y_fast = cars["days"] <= 30
print(y_fast.value_counts())

X_train, X_test, y_train, y_test = train_test_split(
    X, y_fast, test_size=0.25, random_state=42, stratify=y_fast
)

fast_scaler = StandardScaler()
X_train_scaled = fast_scaler.fit_transform(X_train)
X_test_scaled = fast_scaler.transform(X_test)
print("채점용 중 빨리 팔린 차:", y_test.sum(), "/", len(y_test))

for K in [1, 3, 5, 7, 9]:
    knn = KNeighborsClassifier(n_neighbors=K)
    knn.fit(X_train_scaled, y_train)
    print(f"K={K} 정확도: {knn.score(X_test_scaled, y_test):.2%}")
```

```text
days
False    65
True     55
Name: count, dtype: int64
채점용 중 빨리 팔린 차: 14 / 30
K=1 정확도: 83.33%
K=3 정확도: 83.33%
K=5 정확도: 90.00%
K=7 정확도: 93.33%
K=9 정확도: 93.33%
```

7과 9가 같아서 작은 7을 골랐어요. 채점용이 30대라 한 대만 더 맞혀도 3.33%p가 오르니, 비슷한 K끼리는 큰 차이로 보지 않아요.

```python
knn = KNeighborsClassifier(n_neighbors=7)
knn.fit(X_train_scaled, y_train)
knn_acc = knn.score(X_test_scaled, y_test)

logi = LogisticRegression(max_iter=1000)
logi.fit(X_train_scaled, y_train)
logi_acc = logi.score(X_test_scaled, y_test)

print("클래스:", logi.classes_.tolist())
print("가중치:", logi.coef_[0].round(2))
print(f"KNN(K=7) 정확도: {knn_acc:.2%}")
print(f"로지스틱 회귀 정확도: {logi_acc:.2%}")

new_scaled = fast_scaler.transform(new_car)

print("KNN 예측:", knn.predict(new_scaled)[0])
print("로지스틱 회귀 예측:", logi.predict(new_scaled)[0])
print(f"30일 안에 팔릴 확률: {logi.predict_proba(new_scaled)[0, 1]:.2%}")
```

```text
클래스: [False, True]
가중치: [-0.99 -0.71 -1.76 -1.52]
KNN(K=7) 정확도: 93.33%
로지스틱 회귀 정확도: 96.67%
KNN 예측: False
로지스틱 회귀 예측: True
30일 안에 팔릴 확률: 68.27%
```

가중치 넷이 모두 마이너스예요. 이 데이터에서는 오래되고, 많이 달리고, 배기량이 크고, 사고가 많은 차일수록 "30일 안에 팔림"에서 멀어지는 쪽으로 배웠어요. 새 차는 두 모델의 답이 갈렸어요. 로지스틱 회귀의 확률 68.27%를 같이 보면 아주 확실한 차는 아니라는 걸 알 수 있어요.

6단계, 채점표

```python
scores = pd.DataFrame([
    {"할 일": "가격 예측", "모델": "LinearRegression", "점수": "MAE", "값": f"{lr_mae:,.0f}만 원"},
    {"할 일": "가격 예측", "모델": "LinearRegression", "점수": "R2", "값": f"{lr_r2:.3f}"},
    {"할 일": "빨리 팔릴 차", "모델": "KNN(K=7)", "점수": "정확도", "값": f"{knn_acc:.2%}"},
    {"할 일": "빨리 팔릴 차", "모델": "LogisticRegression", "점수": "정확도", "값": f"{logi_acc:.2%}"},
])
scores
```

```text
       할 일                  모델   점수       값
0    가격 예측    LinearRegression  MAE  149만 원
1    가격 예측    LinearRegression   R2   0.953
2  빨리 팔릴 차            KNN(K=7)  정확도  93.33%
3  빨리 팔릴 차  LogisticRegression  정확도  96.67%
```

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
