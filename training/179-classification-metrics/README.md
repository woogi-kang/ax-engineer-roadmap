# 머신러닝 기초 7강 · 분류 모델 채점하기

> 정확도가 93.2%인데 찾아야 할 손님은 한 명도 못 찾은 모델이 있어요. 왜 그런 점수가 나오는지 알아낸 다음, 답을 네 칸으로 나눠 세고 판단 기준을 옮겨 쓸모 있게 만들어요. 기준은 고르기용 데이터로 정하고, 덮어 둔 채점용은 마지막에 한 번만 열어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/179-classification-metrics/classification-metrics-slides.html) · [PDF 받기](https://axroadmap.com/decks/179-classification-metrics/classification-metrics-slides.pdf) | [머신러닝 기초 6강 · 로지스틱 회귀](../53-logistic-regression) | [HTML과 CSS 1강 · HTML 문서 구조](../54-html-basics) |

<!-- /curriculum:top -->

## 학습 목표

- 늘 많은 쪽으로만 답하는 모델의 정확도를 먼저 재서, 내 모델이 그보다 나은지 견줘요.
- 네 칸을 손으로 세고, `confusion_matrix`가 준 표에서 놓친 것과 잘못 알린 것을 짚어요.
- 정밀도와 재현율을 손으로 계산하고 scikit-learn 값과 맞춰 봐요.
- 놓치는 것과 잘못 알리는 것 가운데 무엇이 더 비싼지 따져서 볼 값을 정하고, 그 값에 맞는 기준을 골라요.
- 기준은 고르기용으로 고르고 채점용은 한 번만 보는 까닭을, 200번 돌린 결과로 말해요.

## 시작하기 전에

- 머신러닝 기초: 나누기와 표준화([4강](../51-train-test-split)), 고르기용 떼기([5강](../52-face-knn)), `predict_proba`와 0.5 기준([6강](../53-logistic-regression))
- 데이터 분석: True/False 열과 `&`, `value_counts`([1강](../45-numpy-pandas)), `plt.plot`([3강](../47-plot-data))
- 파이썬 프로그래밍: `for`([2강](../13-python-strings-lists)), `if`([6강](../17-python-if)), 함수([8강](../19-python-functions))

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–4 | 표지, 오늘의 순서, 폴더 준비, 예약 표 |
| 1. 정확도의 함정 | 5–10 | 셋으로 나누기, 93.2%, 노쇼 0명, 늘 "온다"고 답하는 모델, 드물수록 높아지는 정확도, 전체 흐름 |
| 2. 네 칸으로 세기 (혼동 행렬) | 11–15 | 예약 10건 손으로 세기, TP와 FN 같은 이름, 코드로 세기, `confusion_matrix`의 축, 500건 |
| 3. 정밀도와 재현율 | 16–20 | 두 가지 질문, 손 계산과 scikit-learn, 인자 순서, 찾는 쪽, 0으로 나누는 경고 |
| 4. 기준 옮기기 (threshold) | 21–27 | 확률 꺼내기, 선 하나로 자르기, 기준 0.1, 눌러 보기, 표와 그래프, F1 |
| 5. 무엇을 볼지 정하기 | 28–31 | 전화와 취소, 재현율 80% 지키기, 맡기지 않는 판단, 다른 일의 예 |
| 6. 고르기용으로 고르고, 채점은 한 번만 | 32–37 | 운이 섞이는 까닭, 200번 실험, 부풀려진 만큼, 씨앗 값 하나의 함정, 세 데이터의 할 일, 마지막 채점 |
| 정리 | 38–39 | 막힐 때, 한 장 요약 |

## 핵심 개념

### 정확도가 93%면 좋은 모델 아닌가요?

찾는 것이 얼마나 드문지에 달렸어요. 예약 100건에 노쇼(예약하고 안 온 손님)가 6건이면, 아무것도 안 배우고 "온다"고만 답해도 94%를 맞혀요. 그래서 이런 모델의 정확도부터 재고, 내 모델이 그보다 나은지 봐요.

### 네 칸은 어떻게 읽나요?

모델의 답과 실제를 견주면 네 가지가 나와요. 이 표를 혼동 행렬이라고 불러요.

| | "온다"고 답 | "노쇼"라고 답 |
| --- | --- | --- |
| 실제로 옴 | 넘김 (TN) | 헛알림 (FP) |
| 실제 노쇼 | 놓침 (FN) | 찾음 (TP) |

scikit-learn은 줄이 실제, 칸이 모델의 답이에요. 축을 바꿔 그리는 책과 도구도 있으니 축 이름부터 봐요. 영어 이름은 뒤 글자부터 읽어요. FN은 N(온다)이라고 답했는데 F(틀림), 그러니까 놓침이에요. P는 좋다는 뜻이 아니라 우리가 찾는 쪽이라는 뜻이에요.

### 정밀도와 재현율은 무엇이 다른가요?

- 정밀도 = 찾음 / (찾음 + 헛알림). 노쇼라고 알린 예약 가운데 정말 노쇼인 비율이에요. 낮으면 알림을 안 믿게 돼요.
- 재현율 = 찾음 / (찾음 + 놓침). 정말 노쇼인 예약 가운데 찾아낸 비율이에요. 낮으면 놓친 것이 많아요.

둘 다 넘김을 쓰지 않아서, 온 손님이 아무리 많아도 점수가 저절로 올라가지 않아요. [RAG 7강](../151-rag-eval)에서 필요한 조각을 빠짐없이 찾았는지 잴 때도 같은 재현율을 써요.

### 둘 중에 무엇을 봐야 하나요?

틀렸을 때 무엇이 더 비싼지로 정해요. 확인 전화를 거는 일이면 잘못 알려도 1분 통화로 끝나니 재현율을 먼저 봐요. 자리를 취소하는 일이면 헛알림 한 건이 문 앞에서 돌아가는 손님이라 정밀도를 먼저 봐요. 한쪽만 끝까지 올리면 안 돼요. 모두에게 알리면 재현율은 언제나 100%예요.

F1은 둘을 섞은 숫자 하나(2 × 정밀도 × 재현율 / (정밀도 + 재현율))예요. 두 값을 똑같이 중요하게 치기 때문에, 내 일에서 무엇이 비싼지는 담겨 있지 않아요.

### 채점용이 있는데 왜 고르기용을 또 떼나요?

기준 50개를 같은 데이터에 대 보고 가장 잘 맞은 것을 고르면, 그 점수에는 이 데이터에서만 통한 운이 섞여요. 채점용을 보고 고르면 채점용 점수도 그렇게 돼요. 그래서 고르는 일은 고르기용으로 끝내고, 채점용은 다 정한 뒤에 한 번 봐요.

### 기준을 고른 다음 모델을 다시 학습하나요?

이 강의에서는 안 해요. 0.09는 지금 모델이 준 확률에 맞춰 고른 자리예요. 다시 학습하면 확률이 달라져서 기준도 다시 골라야 해요.

### 이 숫자들은 어디까지 믿을 수 있나요?

- 예약 표는 규칙을 정해 두고 난수로 만든 연습용이고, 손해를 비교한 표도 정해 둔 예예요. 실제 가게의 비율이나 손해가 아니에요.
- 고르기용의 노쇼는 32명이라 한 명에 재현율이 3%p쯤 움직여요. 알림이 열두어 건뿐인 기준의 정밀도는 더 크게 흔들려요. 알림 한두 건으로 나온 100%는 우연일 수 있어요.
- 부풀려지는 정도는 데이터 크기에 따라 달라요. 새로 만든 예약으로 재 보니 재현율 차이는 500건을 보고 고를 때 3.6%p, 5,000건이면 0.2%p였어요. 알림 10건 이상 가운데 정밀도가 가장 높은 기준을 고르면 5,000건에서도 6.2%p가 남았어요.
- 데이터가 적어 셋으로 나누기 아까우면 교차 검증을 써요. 이 강의에서는 다루지 않아요. 그때도 채점용은 따로 둬요.

## 실습

끝난 모양은 [src/](./src/)의 `metrics.ipynb`예요. 셀 번호가 슬라이드와 같고, 여기에 없는 확인 셀도 들어 있어요. 돌려 보려면 이름을 `metrics-done.ipynb`로 바꿔 `ml-basics`에 넣어요. 다른 폴더에서 열면 `datasets`를 못 찾아요.

### 1. 폴더와 표 준비하기

6강까지 쓰던 `ml-basics`가 있으면 새로 설치할 것은 없어요. 없으면 만들 폴더가 있는 곳에서 이렇게 쳐요.

```bash
uv init --no-package ml-basics
cd ml-basics
uv add numpy pandas matplotlib scikit-learn
uv add --dev ipykernel
mkdir datasets
```

[reservations.csv](./datasets/reservations.csv)를 받아 `ml-basics/datasets`에 넣어요. VS Code로 `ml-basics`를 열고 `metrics.ipynb`를 만든 뒤 커널은 `.venv`를 골라요. 아래 셀을 위에서부터 차례로 쳐요.

```python
import pandas as pd

df = pd.read_csv("datasets/reservations.csv")

print(df.shape)
print(df["noshow"].value_counts())
df.head()
```

`(2000, 4)`와 `False 1873`, `True 127`이 나오고 맨 앞 5줄이 보여요. 한 줄이 예약 한 건이에요. `lead_days`는 며칠 전에 예약했는지, `past_noshow`는 전에 노쇼한 횟수, `deposit`은 예약금을 냈는지(1이면 냄), `noshow`는 안 왔는지예요.

### 2. 정확도부터 재기

채점용 500건을 먼저 떼어 덮어 두고, 남은 데이터에서 고르기용 500건을 떼요. `test_size`에 정수를 적으면 그 수만큼 떼요.

```python
from sklearn.model_selection import train_test_split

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
print("고르기용의 노쇼:", y_val.sum())
```

`학습용 1000 고르기용 500 채점용 500`과 `고르기용의 노쇼: 32`가 나와요. 6강처럼 표준화하고 학습해요.

```python
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
X_fit_scaled = scaler.fit_transform(X_fit)
X_val_scaled = scaler.transform(X_val)

model = LogisticRegression(max_iter=1000)
model.fit(X_fit_scaled, y_fit)

print(f"정확도: {model.score(X_val_scaled, y_val):.1%}")
```

`정확도: 93.2%`면 잘 맞히는 것 같아요. 노쇼 32명 가운데 몇 명을 찾았을지 먼저 맞혀 보고 다음 셀을 돌려요.

```python
pred = model.predict(X_val_scaled)

print("실제 노쇼:", y_val.sum())
print("노쇼라고 답한 예약:", pred.sum())
print("그중 진짜 노쇼:", (pred & y_val).sum())
```

`실제 노쇼: 32`, `노쇼라고 답한 예약: 2`, `그중 진짜 노쇼: 0`이 나와요. 한 명도 못 찾았어요. 맞힌 466건은 모두 원래 올 손님이에요. 아무것도 안 배우는 모델과 견줘 봐요.

```python
from sklearn.dummy import DummyClassifier

always = DummyClassifier(strategy="most_frequent")
always.fit(X_fit_scaled, y_fit)

print("앞의 5건에 한 답:", always.predict(X_val_scaled[:5]))
print(f"정확도: {always.score(X_val_scaled, y_val):.1%}")
```

앞의 5건에 모두 `False`라고 답했고 `정확도: 93.6%`예요. 우리 모델보다 0.4%p 더 높아요.

### 3. 네 칸으로 세기

예약 10건으로 먼저 손으로 세어 봐요. `truth`가 실제, `guess`가 모델의 답이고 `True`가 노쇼예요.

```python
truth = [True, False, True, False, False, True, False, True, False, False]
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

print("찾음", tp, "놓침", fn, "헛알림", fp, "넘김", tn)
```

`찾음 3 놓침 1 헛알림 2 넘김 4`가 나와요. 같은 일을 scikit-learn에 맡겨 봐요.

```python
from sklearn.metrics import confusion_matrix

cm = confusion_matrix(truth, guess)
print(cm)
print("놓침:", cm[1, 0])
```

```
[[4 2]
 [1 3]]
놓침: 1
```

`cm[1, 0]`은 1번 줄(실제 노쇼)의 0번 칸(온다고 답함)이라 놓침이에요. `confusion_matrix(y_val, pred)`로 500건도 세어 보면 윗줄이 `466`과 `2`, 아랫줄이 `32`와 `0`이에요. 93.2%는 넘김 466건에서만 나온 점수였어요.

### 4. 정밀도와 재현율

```python
precision = tp / (tp + fp)
recall = tp / (tp + fn)

print("정밀도:", precision)
print("재현율:", recall)

from sklearn.metrics import precision_score, recall_score

print("정밀도:", precision_score(truth, guess))
print("재현율:", recall_score(truth, guess))
```

두 번 모두 `정밀도: 0.6`, `재현율: 0.75`가 나와요. 손으로 구한 값과 같아요. 괄호 안의 순서를 `(guess, truth)`로 바꿔 돌려 봐요. 오류 없이 두 값이 서로 바뀌어요. 정답을 먼저 넣어야 해요.

### 5. 기준 옮기기

`predict`는 확률 0.5에서 잘라요. 확률을 직접 꺼내 봐요.

```python
proba = model.predict_proba(X_val_scaled)[:, 1]

print("가장 큰 확률:", proba.max().round(3))
print("0.5를 넘은 예약:", (proba >= 0.5).sum())
```

`가장 큰 확률: 0.534`, `0.5를 넘은 예약: 2`가 나와요. 두 건뿐이라 나머지가 모두 "온다"가 됐어요. 기준을 0.1로 내려요. 바뀌는 것은 첫 줄의 숫자 하나예요.

```python
pred = proba >= 0.1

print(confusion_matrix(y_val, pred))
print(f"정밀도: {precision_score(y_val, pred):.1%}")
print(f"재현율: {recall_score(y_val, pred):.1%}")
print(f"정확도: {(pred == y_val).mean():.1%}")
```

```
[[382  86]
 [  7  25]]
정밀도: 22.5%
재현율: 78.1%
정확도: 81.4%
```

정확도는 떨어졌는데 노쇼는 25명을 찾았어요. `0.1`을 `0.05`로, 다시 `0.2`로 바꿔 돌려 봐요. 기준을 내리면 재현율은 93.8%로 오르고, 올리면 56.2%로 내려가요. 정밀도는 거꾸로 19.7%와 32.1%예요. 여러 기준을 한 표에 놓는 셀은 끝난 노트북의 [16]번, 그래프를 그리는 셀은 [17]번, F1을 구하는 셀은 [19]번이에요. F1이 가장 높은 기준은 0.2인데, 거기서는 노쇼 14명을 놓쳐요.

### 6. 할 일에 맞는 기준 고르기

확인 전화를 거는 일이라 재현율을 봐요. 80%를 지키면서 전화를 가장 적게 거는 기준을 골라요. 함수 안 첫 줄의 큰따옴표 세 개는 함수가 하는 일을 적은 설명이에요. 실행 결과에는 영향이 없어요.

```python
def pick(answers, chances):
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
print(f"정밀도: {precision_score(y_val, pred):.1%}")
```

`기준: 0.09 전화할 예약: 113`, `재현율: 81.2%`, `정밀도: 23.0%`가 나와요. 500통 대신 113통이면 노쇼 32명 가운데 26명에게 닿아요. 자리를 취소하는 일이라면 정밀도 90%는 돼야 하는데, 이 모델은 어떤 기준에서도 50%를 못 넘어요. 그 일은 맡기지 않아요. 두 값을 함께 올리려면 기준을 옮기는 것으로는 안 되고, 손님 정보를 더 모으거나 모델을 바꿔야 해요.

### 7. 부풀려진 만큼 재기

81.2%는 기준을 고른 자리에서 다시 잰 점수예요. 남은 1,500건을 200가지로 나눠서, 고른 500건과 처음 보는 500건의 점수를 견줘요. 덮어 둔 채점용은 쓰지 않아요. 10초쯤 걸려요.

```python
picked, fresh = [], []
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
result.mean().round(3)
```

고른 500건은 `0.823`, 처음 보는 500건은 `0.794`예요. 고른 자리의 점수가 평균 2.9%p 높아요. 그런데 200번 가운데 고른 쪽이 더 높았던 것은 110번뿐이고, 처음 다섯 번은 세 번이 거꾸로였어요. 한 번 재 보고 "괜찮던데요"라고 말할 수 없는 까닭이에요. 알림이 10건 이상인 기준 가운데 정밀도가 가장 높은 것을 고르면 41.8%와 34.8%로 7.0%p까지 벌어져요. 이 셀들은 끝난 노트북의 [23]번, [25]번, [26]번에 있어요.

### 8. 채점용은 한 번만 열기

```python
X_test_scaled = scaler.transform(X_test)
proba_test = model.predict_proba(X_test_scaled)[:, 1]
pred_test = proba_test >= best

print("기준:", best)
print(confusion_matrix(y_test, pred_test))
print(f"재현율: {recall_score(y_test, pred_test):.1%}")
print(f"정밀도: {precision_score(y_test, pred_test):.1%}")
```

```
기준: 0.09
[[385  83]
 [  7  25]]
재현율: 78.1%
정밀도: 23.1%
```

재현율이 78.1%예요. 80%에 못 미쳤다고 기준을 0.08로 바꾸면 채점용이 고르기용이 돼 버려요. 다시 채점하려면 아무도 안 본 데이터를 새로 떼어야 해요. 그러니 그대로 78.1%라고 보고해요. 꼭 80%를 넘어야 하면 처음부터 고르기용에서 85%처럼 여유를 두고 골라요.

### 9. 직접 해 보기

실습 5번에서 `pred = proba >= 0.1`의 기준을 `0.25`로, 다시 `0.3`으로 올려요. 기준을 올렸으니 정밀도도 오를까요? 먼저 맞혀 보고 돌려요.

<details>
<summary>답 보기</summary>

34.4%에서 27.3%로 내려가요. 알림이 32건에서 22건으로 줄면서 빠진 10건 가운데 5건이 진짜 노쇼였어요. 정밀도를 볼 때는 알림이 몇 건인지도 같이 봐요.

</details>

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `DummyClassifier(strategy="most_frequent")` | 늘 많은 쪽으로만 답하는, 견줄 모델을 만들어요 |
| `confusion_matrix(정답, 답)` | 네 칸을 세요. 줄이 실제, 칸이 답이에요 |
| `precision_score(정답, 답)` | 알린 것 가운데 맞은 비율 |
| `recall_score(정답, 답)` | 찾아야 할 것 가운데 찾은 비율. `pos_label`로 찾는 쪽을 바꿔요 |
| `f1_score(정답, 답)` | 정밀도와 재현율을 섞은 숫자 하나 |
| `model.predict_proba(X)[:, 1] >= t` | 내가 정한 기준 `t`로 답을 만들어요 |

## 문제 해결

| 보이는 것 | 원인 | 해결 |
| --- | --- | --- |
| `FileNotFoundError: [Errno 2] No such file or directory: 'datasets/reservations.csv'` | 표가 `datasets` 폴더에 없어요 | 받은 파일을 `ml-basics/datasets`로 옮겨요 |
| `UndefinedMetricWarning: Precision is ill-defined` | 알린 예약이 0건이라 0으로 나눴어요 | `pred.sum()`을 보고 기준을 내려요 |
| `ValueError: pos_label=1 is not a valid label. It should be one of ['노쇼' '옴']` | 정답이 글자예요 | `pos_label="노쇼"`를 적어요 |
| 정밀도와 재현율이 뒤바뀌었어요 | 정답과 답을 거꾸로 넣었어요 | 정답을 먼저 넣어요 |
| 500건 모두 노쇼라고 나와요 | `[:, 0]`은 온다의 확률이에요 | `[:, 1]`을 꺼내요 |
| 3번의 표가 화면과 달라요 | 뒤 셀이 `pred`에 다른 기준의 답을 담았어요 | `pred = model.predict(...)` 셀부터 다시 실행해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

`tools/run_nb.py`가 셀을 실제 커널로 돌려 `tools/out.json`과 `src/metrics.ipynb`를 쓰고, `tools/gen.py`가 그 출력으로 슬라이드를 만들어요. `tools/inflate.py`는 새로 만든 예약으로 부풀려진 만큼을 한 번 더 재요. `tools/practice.py`는 실습 칸을 써요. 예약 표는 `tools/make_data.py`가 씨앗 값 42로 만들어요. 며칠 전에 예약했는지(0~30), 전에 노쇼한 횟수(0~3), 예약금(0, 1)을 고르고, `-4.6 + 0.13 × 날 수 + 0.3 × 횟수 - 3 × 예약금`을 S자 곡선에 넣은 확률로 노쇼를 정해요.

```bash
python3 tools/run_nb.py
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides classification-metrics-slides.html
```

`run_nb.py`는 `datasets/reservations.csv`가 있는 `ml-basics`에서 돌려요. 출력은 2026-12-23 macOS에서 Python 3.14.1, scikit-learn 1.9.1, pandas 3.1.1, NumPy 2.5.5로 만들었어요. scikit-learn 1.10.0과 pandas 3.1.2에서도 노트북 셀의 출력이 같았어요. 영어 Windows Server 2025에서 `metrics.ipynb`를 돌려도 셀의 출력이 같았어요. Windows의 VS Code 화면은 보지 못했어요.

확인한 문서(2026-12-23, scikit-learn 1.10.0): [confusion_matrix](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.confusion_matrix.html), [precision_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_score.html), [recall_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.recall_score.html), [train_test_split](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html), [DummyClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html), [판단 기준 조정](https://scikit-learn.org/stable/modules/classification_threshold.html), [교차 검증](https://scikit-learn.org/stable/modules/cross_validation.html). 기준을 자동으로 고르는 `TunedThresholdClassifierCV`는 판단 기준 조정 문서에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 머신러닝 기초 6강 · 로지스틱 회귀](../53-logistic-regression) · [커리큘럼](../README.md) · [다음: HTML과 CSS 1강 · HTML 문서 구조 →](../54-html-basics)

<!-- /curriculum:nav -->
