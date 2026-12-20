# 공유 자전거 1년 대여 기록 정리

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| 데이터 분석 | 기초 | 2.5시간 | 데이터 분석 1~3강 |

<!-- /curriculum:top -->

> 빈칸, 튀는 값, 겹친 행이 섞인 공유 자전거 1년 대여 기록을 다듬어서, 요일과 기온에 따라 대여가 어떻게 달라지는지 표와 그래프로 정리해요. 데이터 분석 과목에서 배운 pandas 표 고르기와 묶기, 빈칸 채우기와 튀는 값 찾기, 선 그래프와 산점도를 노트북 하나에서 다시 써요.

## 완성하면

프로젝트 폴더에 두 파일이 남아요.

- `bike.ipynb`: Restart 뒤 Run All을 누르면 위에서부터 정리, 월별·요일별 합계, 그래프 두 장이 차례로 나오고, 맨 아래 마크다운 셀에 내가 찾은 발견 세 줄이 있어요.
- `datasets/bike_clean.csv`: 겹친 행과 튀는 값을 빼고 빈칸을 채운 표예요. 다시 불러오면 `(362, 7)`이고 빈칸은 0개예요.

그래프는 날짜별 대여 수 선 그래프와, 평일과 주말을 다른 색으로 찍은 기온 대 대여 수 산점도예요.

## 준비

- [uv](../../09-python-uv)로 프로젝트를 만들고 패키지를 넣어요.

  ```bash
  uv init --no-package bike-rentals
  cd bike-rentals
  uv add numpy pandas matplotlib
  uv add --dev ipykernel
  mkdir datasets
  ```

- 시작 파일 두 개를 받아 넣어요.
  - [bike_rentals.csv](./starter/bike_rentals.csv): `datasets` 폴더에 넣어요. 고치지 않아요.
  - [bike.ipynb](./starter/bike.ipynb): 프로젝트 폴더에 넣어요. 단계마다 제목과 빈 셀만 있어요.
- VS Code로 `bike-rentals` 폴더를 열고 `bike.ipynb`의 커널로 `.venv`를 골라요.
- 데이터는 연습용으로 만든 2025년 1년치 기록이에요. 실제 서비스의 기록이 아니에요. 열은 이래요.

  | 열 | 뜻 |
  | --- | --- |
  | `date` | 날짜 글자 (`2025-01-01`) |
  | `day` | 1월 1일부터 센 날 (1~365) |
  | `month` | 월 (1~12) |
  | `weekday` | 요일 한 글자 (`월`~`일`) |
  | `weather` | 날씨 (`맑음`, `흐림`, `비`) |
  | `temp` | 그날 평균 기온(도) |
  | `rentals` | 그날 빌려 간 횟수(건) |

## 단계

### 1. 표를 불러와 훑어봐요

- 첫 셀에 pandas와 matplotlib을 불러오고, 둘째 셀에 운영체제에 맞는 한글 글꼴 셀을 적어요.
- `pd.read_csv`로 `datasets/bike_rentals.csv`를 불러와 `shape`와 `head()`를 봐요.
- `info()`, `describe()`, `isnull().sum()`을 셀마다 하나씩 실행해요.
- 세 가지를 마크다운 셀에 적어 둬요. 1년은 365일인데 행은 몇 개인지, 어느 열에 빈칸이 몇 개인지, `rentals`의 가장 큰 값이 무엇인지요.

<details><summary>힌트</summary>

`FileNotFoundError`가 나면 경로에 폴더 이름이 빠졌거나 CSV를 다른 폴더에 둔 거예요. 노트북이 있는 프로젝트 폴더를 기준으로 `"datasets/bike_rentals.csv"`라고 적어요. `describe()`에서는 `max`와 `75%`를 나란히 봐요. 차이가 너무 크면 튀는 값이 섞여 있다는 신호예요.

</details>

다시 볼 강의: [데이터 시각화와 연습 데이터 만들기](../../47-plot-data), [데이터 전처리 (타이타닉)](../../46-data-cleaning)

### 2. 겹친 행을 지우고 빈칸을 채워요

- `duplicated().sum()`으로 겹친 행을 세고, `keep=False`로 처음 것까지 모두 봐요.
- 타이타닉 표와 달리 이 표에는 `date` 열이 있어요. 날짜까지 모든 칸이 같으면 같은 날 기록이 두 번 들어간 거예요. 확인했으면 지워요.
- 기온 빈칸은 평균을 소수 첫째 자리까지 반올림해서 채우고, 날씨 빈칸은 가장 많이 나온 값으로 채워요. 둘 다 결과를 다시 담아요.
- 표 전체의 빈칸 수가 0인지 확인해요.

<details><summary>힌트</summary>

지운다는 건 남길 행을 골라 다시 담는 거예요. `df = df[남길 조건].copy()` 모양이고, 겹치지 않은 행은 `df.duplicated() == False`인 행이에요. 날씨처럼 글자인 열의 최빈값은 `mode()`가 Series라서 `[0]`으로 꺼내요.

</details>

다시 볼 강의: [데이터 전처리 (타이타닉)](../../46-data-cleaning)

### 3. 튀는 값을 찾아 처리해요

- `quantile`로 `rentals`의 Q1, Q3를 구하고, IQR의 1.5배 울타리를 계산해요.
- 울타리 밖 행을 `|`로 골라 표로 봐요. 날짜, 요일, 날씨, 기온을 보고 진짜 많이 빌린 날인지, 잘못 들어간 숫자인지 판단해요.
- 잘못 들어간 숫자라고 판단한 행만 지우고, `rentals` 열의 `describe()`를 다시 봐요.

<details><summary>힌트</summary>

튀는 값이 모두 틀린 값은 아니에요. 타이타닉에서 1등석 요금은 남기고 혼자 동떨어진 512만 지웠던 것처럼, 누구인지 보고 정해요. 같은 숫자가 평범한 날에 여러 번 나오면 기계가 잘못 센 값이기 쉬워요.

</details>

다시 볼 강의: [데이터 전처리 (타이타닉)](../../46-data-cleaning)

### 4. 월별, 요일별 합계를 구해요

- `groupby`로 월마다 대여 수 합계를 구해요.
- 요일마다 합계를 구하고 많은 순서로 세워요.
- `value_counts()`로 요일마다 날이 며칠씩 있는지도 세어 봐요.

<details><summary>힌트</summary>

`df.groupby("묶을 열")["더할 열"].sum()` 모양이에요. 월은 숫자라서 1부터 12까지 차례로 나오고, 요일은 글자라서 가나다순으로 나와요. 많은 순서는 뒤에 `sort_values(ascending=False)`를 붙여요.

</details>

다시 볼 강의: [NumPy와 pandas 시작하기](../../45-numpy-pandas)

### 5. 그래프로 그려 봐요

- `plt.subplots`로 가로로 긴 그림판을 받고, `day`를 가로, `rentals`를 세로로 선 그래프를 그려요. 제목, 축 이름, 범례를 붙여요.
- 주말(토, 일)과 평일을 나눠 두 표로 만들고, 같은 그림판에 기온 대 대여 수 산점도를 두 번 찍어요. 주말은 다른 색으로 찍고 범례를 붙여요.
- `corr()`로 기온과 대여 수의 상관계수를 소수 둘째 자리까지 찍어요.

<details><summary>힌트</summary>

주말은 `(df["weekday"] == "토") | (df["weekday"] == "일")`, 평일은 `!=`와 `&`로 골라요. 조건마다 괄호를 꼭 감싸요. 선 그래프는 행 순서대로 점을 이어요. 이 표는 날짜 순서로 놓여 있어서 `plot`을 써도 돼요. 한글이 네모로 나오면 글꼴 셀을 먼저 실행했는지 봐요.

</details>

다시 볼 강의: [데이터 시각화와 연습 데이터 만들기](../../47-plot-data), [데이터 전처리 (타이타닉)](../../46-data-cleaning)

### 6. 정리한 표를 저장하고 발견을 적어요

- 정리한 표를 `datasets/bike_clean.csv`로 저장해요. 행 번호는 넣지 않아요.
- 저장한 파일을 다시 불러와 크기와 빈칸 수를 확인해요.
- 맨 아래 마크다운 셀에 발견 세 줄을 적어요. 표나 그래프에서 읽은 숫자를 한 줄에 하나 이상 넣어요.
- Restart 뒤 Run All로 처음부터 다시 돌려서 같은 결과가 나오는지 봐요.

다시 볼 강의: [데이터 시각화와 연습 데이터 만들기](../../47-plot-data), [Jupyter 노트북 사용하기](../../10-vscode-jupyter)

## 마무리 체크리스트

- [ ] Restart 뒤 Run All로 처음부터 끝까지 오류 없이 실행돼요
- [ ] 정리한 표에서 `duplicated().sum()`과 `isnull().sum().sum()`이 모두 0이에요
- [ ] 지운 튀는 값이 어떤 날이었는지 노트북에 표로 남아 있어요
- [ ] 그래프 두 장에 제목, 축 이름, 범례가 있고 한글이 깨지지 않아요
- [ ] `bike_clean.csv`를 다시 불러와도 `Unnamed: 0` 열이 없어요
- [ ] 발견 세 줄마다 표나 그래프에서 읽은 숫자가 들어 있어요

## 더 해 보기

- 날씨마다 대여 수 합계와 날 수를 세고, 산점도에서 비 오는 날만 다른 색으로 찍어 보세요. 아래쪽에 따로 깔린 점들이 어떤 날인지 보여요.
- 기온 빈칸을 1년 평균 대신 그 달의 평균으로 채워 보세요. `for`로 1월부터 12월까지 돌면서, 그 달이면서 기온이 빈 행에 `df.loc[(조건1) & (조건2), "temp"] = 값`으로 넣으면 돼요.
- 요일마다 날 수가 달라서 합계만으로 비교하면 조금 기울어요. 요일별 합계를 `value_counts()`로 나눠 하루 평균을 구해 보세요.

## 예시 답안

다 해 본 뒤에 비교해 보세요. 변수 이름이나 셀 나누는 방법이 달라도 숫자가 같으면 괜찮아요. 출력까지 들어 있는 노트북, 정리한 표, 그래프 두 장은 [solution](./solution) 폴더에 있어요. VS Code는 표를 줄무늬 표로 그려요. 아래 표는 같은 결과를 글자로 옮긴 거예요.

1단계 훑어보기

```python
import pandas as pd
import matplotlib.pyplot as plt
```

```python
import platform

os_name = platform.system()
if os_name == "Windows":
    plt.rcParams["font.family"] = "Malgun Gothic"
elif os_name == "Darwin":
    plt.rcParams["font.family"] = "AppleGothic"
```

```python
df = pd.read_csv("datasets/bike_rentals.csv")
print(df.shape)
df.head()
```

```
(370, 7)
         date  day  month weekday weather  temp  rentals
0  2025-01-01    1      1       수      흐림   5.6      488
1  2025-01-02    2      1       목      맑음   2.9      408
2  2025-01-03    3      1       금       비   6.5      197
3  2025-01-04    4      1       토      흐림   6.9      800
4  2025-01-05    5      1       일      맑음   1.1      660
```

```python
df.isnull().sum()
```

```
date        0
day         0
month       0
weekday     0
weather     6
temp       10
rentals     0
dtype: int64
```

`df.describe()`에서는 `rentals`의 `75%`가 1058.75인데 `max`가 9999.0이에요. 행은 365개가 아니라 370개예요.

2단계 겹친 행과 빈칸

```python
print("겹친 행:", df.duplicated().sum())
df[df.duplicated(keep=False)]
```

```
겹친 행: 5
           date  day  month weekday weather  temp  rentals
39   2025-02-09   40      2       일      맑음   8.3     1005
40   2025-02-09   40      2       일      맑음   8.3     1005
48   2025-02-17   48      2       월      맑음   7.4      645
49   2025-02-17   48      2       월      맑음   7.4      645
163  2025-06-11  162      6       수       비  21.5      383
164  2025-06-11  162      6       수       비  21.5      383
207  2025-07-24  205      7       목      맑음  21.9     1095
208  2025-07-24  205      7       목      맑음  21.9     1095
316  2025-11-09  313     11       일       비  15.5      411
317  2025-11-09  313     11       일       비  15.5      411
```

```python
before = len(df)
df = df[df.duplicated() == False].copy()
print(before, "=>", len(df))
```

```
370 => 365
```

```python
mean_temp = round(df["temp"].mean(), 1)
print("평균 기온:", mean_temp)
df["temp"] = df["temp"].fillna(mean_temp)

mode_weather = df["weather"].mode()[0]
print("가장 많은 날씨:", mode_weather)
df["weather"] = df["weather"].fillna(mode_weather)

df.isnull().sum().sum()
```

```
평균 기온: 15.9
가장 많은 날씨: 맑음
np.int64(0)
```

3단계 튀는 값

```python
q1 = df["rentals"].quantile(0.25)
q3 = df["rentals"].quantile(0.75)
iqr = q3 - q1
upper = q3 + 1.5 * iqr
lower = q1 - 1.5 * iqr
print("울타리:", lower, "~", upper)

outliers = df[(df["rentals"] < lower) | (df["rentals"] > upper)]
outliers
```

```
울타리: -10.0 ~ 1702.0
           date  day  month weekday weather  temp  rentals
81   2025-03-21   80      3       금      흐림   9.4     9999
101  2025-04-10  100      4       목      흐림  12.2     9999
258  2025-09-12  255      9       금      맑음  22.5     9999
```

특별할 것 없는 평일에 똑같은 9999가 세 번 나와요. 계수기가 잘못 센 값으로 보고 이 세 줄만 지웠어요.

```python
before = len(df)
df = df[df["rentals"] < 9999].copy()
print(before, "=>", len(df))
```

```
365 => 362
```

4단계 월별, 요일별 합계

```python
monthly = df.groupby("month")["rentals"].sum()
monthly
```

```
month
1     15295
2     17640
3     19695
4     23689
5     28065
6     30441
7     33229
8     33003
9     28173
10    27021
11    22293
12    19243
Name: rentals, dtype: int64
```

```python
df.groupby("weekday")["rentals"].sum().sort_values(ascending=False)
```

```
weekday
일    51718
토    50641
월    41685
수    39969
화    39450
목    38154
금    36170
Name: rentals, dtype: int64
```

`df["weekday"].value_counts()`로 세면 수요일이 53일로 가장 많고, 금요일은 튀는 값 두 줄이 빠져서 50일이에요.

5단계 그래프

```python
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(df["day"], df["rentals"], label="하루 대여 수")
ax.set_title("2025년 날짜별 대여 수")
ax.set_xlabel("1월 1일부터 센 날")
ax.set_ylabel("대여 수(건)")
ax.legend()
plt.show()
```

```python
weekend = df[(df["weekday"] == "토") | (df["weekday"] == "일")]
workday = df[(df["weekday"] != "토") & (df["weekday"] != "일")]

plt.figure(figsize=(7, 5))
plt.scatter(workday["temp"], workday["rentals"], alpha=0.5, label="평일")
plt.scatter(weekend["temp"], weekend["rentals"], alpha=0.5, color="red", label="주말")
plt.title("기온과 대여 수")
plt.xlabel("기온(도)")
plt.ylabel("대여 수(건)")
plt.legend()
plt.show()

print("상관계수:", round(df["temp"].corr(df["rentals"]), 2))
```

```
상관계수: 0.66
```

그린 그래프는 [daily-rentals.png](./solution/daily-rentals.png), [temp-vs-rentals.png](./solution/temp-vs-rentals.png)예요. 산점도에서 기온이 15.9인 자리에 세로로 선 점들은 빈칸을 평균으로 채운 날이에요.

6단계 저장과 발견

```python
df.to_csv("datasets/bike_clean.csv", index=False)

check = pd.read_csv("datasets/bike_clean.csv")
print(check.shape)
check.isnull().sum().sum()
```

```
(362, 7)
np.int64(0)
```

마지막 마크다운 셀의 발견 세 줄은 이렇게 적었어요.

```text
- 대여가 가장 많은 요일은 일요일(51,718건)과 토요일(50,641건)이에요. 평일은 36,170~41,685건이에요.
- 7월(33,229건)과 8월(33,003건)에 가장 많이 빌리고, 1월(15,295건)은 그 절반도 안 돼요.
- 기온이 높을수록 대여가 늘어요(상관계수 0.66). 같은 기온이면 주말 점이 평일 점보다 위에 있어요.
```

이 연습 데이터는 47강처럼 정답 규칙을 정해 두고 NumPy 난수(시드 42)로 만들었어요. 하루 대여 수는 `(400 + 기온 × 28 + 주말이면 250) × 날씨(맑음 1, 흐림 0.9, 비 0.5)`에 잡음을 더한 값이에요. 그래서 주말이 많고, 더울수록 늘고, 비 오는 날은 절반쯤으로 줄어요. 상관계수가 1에 가깝지 않은 건 주말과 비가 기온과 상관없이 대여 수를 크게 바꾸기 때문이에요. 만드는 코드는 [make_data.py](./solution/make_data.py)예요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
