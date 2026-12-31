# AI 에이전트 실무 3강 · 요구사항을 통과 조건으로 바꾸기

> 사장님은 "실수 없이 친절하게"를 바라요. 그 말로는 다 만들었는지 확인할 수 없어요. "30개까지는 접수, 31개부터는 사람"처럼 넣을 것과 나와야 할 것이 있는 조건으로 바꾸고, 조건을 pytest로 옮겨요. 2강에서 23개를 맞힌 코드가 여기서 두 군데 틀린 것으로 나와요. 마지막에 할 일, 하지 않을 일, 멈출 때를 실행 계약 한 장에 적어요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/212-pass-conditions/pass-conditions-slides.html) · [PDF 받기](https://axroadmap.com/decks/212-pass-conditions/pass-conditions-slides.pdf) | [AI 에이전트 실무 2강 · 맡길 일과 맡기지 않을 일 고르기](../211-choose-task) | [AI 에이전트 실무 4강 · 작은 시연으로 확인받고 넘기기](../213-demo-handoff) |

<!-- /curriculum:top -->

> 테스트 화면은 파이썬 3.13과 pytest 9.2.0으로 실제로 돌린 결과예요. 이 강의의 테스트는 모델을 부르지 않아서 1초 안에 끝나요.

## 학습 목표

- "친절하게", "실수 없이" 같은 말을 넣을 것과 나와야 할 것이 있는 조건으로 고쳐요.
- 정할 수 없는 말은 조건으로 지어내지 않고 담당자에게 물을 질문으로 바꿔요.
- 조건의 경계 양쪽을 골라 pytest로 옮기고, 코드를 일부러 틀리게 고쳐 테스트가 잡는지 봐요.
- 평가 점수가 높아도 조건을 어길 수 있는 까닭을 말해요.
- 할 일, 하지 않을 일, 분모가 있는 목표, 멈출 때를 실행 계약 한 장에 적어요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `decide()`와 `Order`, 세 판정(접수, 되묻기, 사람) | 2강 |
| `assert`, `parametrize`, 실패 화면 읽기 | 파이썬 프로그래밍 19강 |
| 끝난 상태를 확인할 수 있게 적기 | 터미널과 Git 15강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | "실수 없이 친절하게", 한마디를 세 사람이 다르게 읽는 장면, 큰 그림 |
| 2 · 조건 쓰기 | 6~9 | 30개와 31개, 조건 한 줄의 네 칸, 매니저에게 다시 묻기, 조건 다섯 개 |
| 3 · 테스트로 옮기기 | 10~16 | `make()`, 조건과 테스트 짝, 2 failed, 2강 점수가 못 본 것, 고치기, 8 passed, 일부러 틀리게 |
| 4 · 실행 계약 | 17~20 | 분모가 있는 목표, 하지 않을 일, 멈출 때, 한 장으로 |
| 5 · 실제 상황 | 21~22 | 조건에 없는 지난 날짜, 에이전트에게 맡길 때 |
| 정리 | 23~24 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### 좋은 조건은 어떻게 생겼나요?

읽은 사람이 바로 해 볼 수 있어야 해요. 한 줄에 네 가지를 적어요.

| 칸 | 묻는 것 | 예 |
| --- | --- | --- |
| 이런 글이 오면 | 무엇을 넣나요? | 라떼 30잔, 날짜와 시각과 받는 방법이 모두 있음 |
| 이렇게 나와야 해요 | 무엇이 나오면 맞나요? | 접수 |
| 경계 | 하나만 바뀌면 달라지는 자리는? | 31잔이면 사람 |
| 정한 사람 | 누구에게 확인했나요? | 매니저 |

"친절하게"는 이 칸을 채울 수 없어요. 매니저에게 어떤 답장이 친절한지 물으면 "빠진 것을 한 번에 다 알려 주는 답장이에요"라고 해요. 그 말은 확인할 수 있어요.

### 2강에서 23개를 맞혔는데 또 테스트를 해요?

2강의 점수는 모델까지 이은 전체가 주어진 글에서 얼마나 맞는지를 재요. 그 글에 없는 경우는 재지 않아요. 24개 가운데 딱 30개짜리 주문은 하나도 없었어요. 통과 조건은 거꾸로, 매니저가 정한 규칙에서 시작해 경계를 일부러 찔러 봐요. 판정하는 코드는 같은 값을 넣으면 늘 같은 답이 나와서, 값마다 한 번씩만 넣어 보면 돼요. 모델이 글을 읽는 부분은 답이 흔들리니 2강처럼 여러 글로 비율을 재요.

### 하지 않을 일을 왜 적나요?

적지 않으면 만드는 사람은 "이것도 되면 좋겠지" 하고 더하고, 쓰는 사람은 "당연히 되겠지" 하고 기대해요. 답장 자동 보내기가 그래요. 하지 않는다고 적어 두면, 나중에 더할 때 다시 이야기하게 돼요.

### 더 깊이 보기

[문제 발견과 실행 계약](https://axroadmap.com/ax/contract/) 글에서는 자동화할 일의 범위, 목표 숫자, 문제가 생기면 되돌리는 방법을 아홉 개 항목으로 적어 담당자와 합의해요.

## 실습

2강까지 했으면 `~/cafe-orders`에서 이어 해요. 건너뛰었다면 [start](./start) 폴더의 파일을 새 `~/cafe-orders` 폴더에 넣고 `uv init --bare`, `uv add ollama pydantic`을 쳐요. 1강만 건너뛰었다면 `start`의 `manager.py`와 `manager_card.md`를 더 복사해요. 그다음 이 강의의 파일 두 개를 더해요. 강의 폴더나 zip을 푼 폴더에서 쳐요. Windows에서는 Git Bash에서 쳐요.

```bash
cp src/test_decide.py src/contract.md ~/cafe-orders/
cd ~/cafe-orders
uv add --dev pytest
```

`src/decide.py`는 고친 답이에요. 아직 복사하지 않아요.

### 1. 모호한 말 고치기

왼쪽 말을 확인할 수 있는 조건으로 바꿔 봐요. 먼저 스스로 적고 견줘요.

| 들은 말 | 조건으로 고친 말 |
| --- | --- |
| 많은 주문은 여쭤봐 주세요 | 합쳐서 30개까지는 접수, 31개부터는 사람 |
| 케이크는 미리 | 찾는 날이 이틀 뒤면 접수, 내일이면 사람 |
| 실수 없이 | 매니저가 보지 않은 답장이 나간 일 0건 |
| 친절하게 | 되물을 때 빠진 것을 한 번에 모두 적기 |

"30개가 넘으면"과 "30개부터"는 딱 30개에서 갈려요. 1강에서 매니저는 "합쳐서 30개를 넘으면 사장님께 여쭤보고 답해요"라고 했어요. 그러니 딱 30개는 매니저가 정해요.

### 2. 정할 수 없으면 묻기

사장님이 말한 "친절하게"가 어떤 답장인지는 날마다 답장을 쓰는 매니저에게 물어요. 40개 주문인데 시각이 빠져 있으면 되묻기인지 사람인지도 어느 쪽이든 그럴듯해서, 만드는 사람이 정하면 안 돼요. 1강의 매니저에게 다시 물어요.

```bash
uv run manager.py
```

```
나: 친절한 답장은 어떤 답장이에요?
매니저: 빠진 것을 한 번에 다 알려 주는 답장이에요. 여러 번 물으면 손님이 번거로워해요.

나: 40개 주문에 시각이 빠져 있으면 누구에게 먼저 물어요?
매니저: 30개가 넘는 주문에 시각이 빠졌을 때는 사장님께 먼저 여쭤봐요. 안 된다고 하시면 손님에게 물을 필요가 없어요.

나: 날짜가 이미 지난 주문이 오면 어떻게 해요?
매니저: 그건 잘 모르겠어요.
```

첫 답으로 "친절하게"가 조건 5가 돼요. 둘째 질문에는 정해 둔 순서가 있었고, 조건 2가 돼요. 지난 날짜는 매니저도 몰라요. 답이 없는 것을 조건으로 지어내지 않고, 업무 카드의 '모르는 것'에 적어 사장님께 물어요.

### 3. 조건을 테스트로 옮기기

[src/test_decide.py](./src/test_decide.py)를 열어요. `make()`는 빠진 것이 없는 주문을 만들고, 시험할 칸만 바꿔서 불러요. 조건 하나가 테스트 하나예요.

```python
# 조건 1. 합쳐서 30개까지는 접수, 31개부터 사람
@pytest.mark.parametrize("qty, want", [(29, "접수"), (30, "접수"), (31, "사람")])
def test_limit(qty, want):
    assert decide(make(qty=qty), TODAY)[0] == want


# 조건 2. 30개가 넘으면 빠진 것이 있어도 사람
def test_big_order_goes_first():
    assert decide(make(qty=40, time="없음"), TODAY)[0] == "사람"
```

2강의 코드가 몇 개나 통과할지 예상하고 돌려요.

```bash
uv run pytest
```

```
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.2.0, pluggy-1.7.0
rootdir: ~/cafe-orders
configfile: pyproject.toml
plugins: anyio-4.16.0
collected 8 items

test_decide.py .F.F....                                                  [100%]

=================================== FAILURES ===================================
_________________________ test_limit[30-\uc811\uc218] __________________________

qty = 30, want = '접수'

    @pytest.mark.parametrize("qty, want", [(29, "접수"), (30, "접수"), (31, "사람")])
    def test_limit(qty, want):
>       assert decide(make(qty=qty), TODAY)[0] == want
E       AssertionError: assert '사람' == '접수'
E         
E         - 접수
E         + 사람

test_decide.py:19: AssertionError
__________________________ test_big_order_goes_first ___________________________

    def test_big_order_goes_first():
>       assert decide(make(qty=40, time="없음"), TODAY)[0] == "사람"
E       AssertionError: assert '되묻기' == '사람'
E         
E         - 사람
E         + 되묻기

test_decide.py:24: AssertionError
=========================== short test summary info ============================
FAILED test_decide.py::test_limit[30-\uc811\uc218] - AssertionError: assert '...
FAILED test_decide.py::test_big_order_goes_first - AssertionError: assert '되...
========================= 2 failed, 6 passed in 0.17s ==========================
```

두 개가 실패해요. `\uc811\uc218`는 pytest가 '접수'를 적는 방식이라 그대로 둬도 돼요.

- 딱 30개를 사람에게 넘겨요. 매니저가 정할 수 있는 주문까지 사장님을 기다리게 돼요.
- 40개인데 시각을 먼저 되물어요. 손님이 시각을 알려 준 뒤에야 "사장님께 여쭤볼게요"라고 하게 돼요.

2강의 연습 글과 새 글 36개에는 이 두 경우가 없었어요. 그래서 23개를 맞히고도 보이지 않았어요.

### 4. 코드 고치기

`decide.py`의 `decide()`에서 개수를 세는 세 줄을 `lost = …` 위로 옮기고, `>=`를 `>`로 바꿔요.

```python
    if order.diet:
        return "사람", "못 먹는 음식"
    total = sum(item.qty for item in order.items)
    if total > LIMIT:
        return "사람", f"{total}개"
    lost = missing(order, today)
    if lost:
        return "되묻기", ", ".join(lost)
```

다시 `uv run pytest`를 치면 `8 passed`가 나와요. 막히면 [src/decide.py](./src/decide.py)와 견줘요. 테스트의 `want`를 바꿔서 통과시키면 안 돼요. 매니저가 정한 답을 코드에 맞춰 고치는 셈이에요.

### 5. 테스트가 정말 잡는지 보기

`>`를 `>=`로 일부러 되돌리고 테스트만 짧게 돌려요.

```bash
uv run pytest -q
```

`1 failed, 7 passed`가 나와야 해요. 30을 뺀 29와 31만 적어 뒀다면 여기서도 모두 통과해요. 고장을 넣었는데 초록이면 그 조건은 아직 지켜지지 않는 거예요. 확인했으면 `>`로 돌려놓고 다시 `8 passed`를 봐요.

### 6. 실행 계약 쓰기

`contract.md`를 채워요. 통과 조건 다섯 줄은 테스트의 주석을 옮기면 돼요. 나머지는 이렇게 정해요.

- **하지 않을 일**: 2강에서 사람 칸에 넣은 일과, 보내기처럼 되돌릴 수 없는 일을 적어요.
- **목표**: 분모를 함께 적어요. "초안의 80%를 그대로 쓴다"는 초안 전체로 나눈 값이에요. 아직 잰 적이 없으면 80 같은 숫자를 지어내지 않고, 첫 주에 재고 정한다고 적어요.
- **멈출 때**: 무슨 일이 생기면 끄는지, 끈 다음 누가 전처럼 일하는지 적어요.

예시 답안은 [example/contract.md](./example/contract.md)에 있어요.

2강에서 골라 둔 방법은 36개 가운데 2건을 잘못 접수했어요. 그래서 '잘못 접수 0건'을 모델에게 바랄 수 없어요. 접수로 나온 글도 매니저가 읽고 보내게 해서, 잘못 나눈 글이 손님에게 가지 않게 막아요.

### 7. 바꿔 보기

오늘은 3월 10일인데 손님이 3월 5일이라고 적으면 어떻게 될까요? 맨 아래에 테스트를 더해 봐요.

```python
def test_past_day():
    assert decide(make(day="5일"), TODAY)[0] == "되묻기"
```

실패해요. 지금 코드는 지난 날짜도 접수해요. 조건에 없던 일이라 테스트 여덟 개는 이 구멍을 알려 주지 않았어요. `missing()`에서 날짜를 볼 때 `to_date(...)`가 오늘보다 앞이면 `"날짜"`를 더하도록 고쳐 봐요.

<details>
<summary>고친 모양</summary>

```python
    day = to_date(order.day, today)
    if day is None or day < today:
        lost.append("날짜")
```

</details>

되묻기가 맞는지는 아직 아무도 정하지 않았어요. 2번에서 매니저도 모른다고 했어요. 사장님께 확인하기 전에는 계약의 '정한 사람' 칸을 비워 둬요. 4강의 시작 파일에는 이 변경이 들어 있지 않아요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `uv add --dev pytest` | 만드는 사람만 쓰는 도구로 pytest 넣기 |
| `uv run pytest` | 통과 조건 모두 확인하기 |
| `uv run pytest -q` | 짧게 보기 |
| `make(qty=31)` | 한 칸만 바꾼 주문 만들기 |
| `decide(order, TODAY) == ("되묻기", "날짜, 시각")` | 판정과 까닭을 함께 확인하기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'extract'` | 2강의 파일이 없어요 | `start` 폴더의 파일을 복사해요 |
| 처음부터 `8 passed`가 나와요 | 고친 `src/decide.py`를 이미 복사했어요 | `start/decide.py`를 다시 복사하고 실패부터 봐요 |
| `Failed to spawn: pytest`나 `no tests ran` | 다른 폴더에서 쳤어요 | `cd ~/cafe-orders` 뒤에 다시 쳐요 |
| 고친 뒤에도 `test_big_order_goes_first`만 실패해요 | 부호만 바꾸고 순서를 그대로 뒀어요 | 개수를 세는 세 줄을 `lost` 위로 옮겨요 |
| `ValidationError: … way` | `way`에 셋 말고 다른 글자를 넣었어요 | `찾으러 감`, `배달`, `없음` 가운데 하나를 써요 |

## 강사용

<details>
<summary>출력 다시 받기와 파일 구조</summary>

```bash
uv run --with ollama --with pydantic --with pytest tools/gen_outputs.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides pass-conditions-slides.html
node ../tools/export.js slides pass-conditions-slides.pdf
```

- `start/`는 2강이 끝난 모양(잘못이 두 개 남은 `decide.py`), `src/`는 이 강의가 끝난 모양이에요. 2강의 `src/decide.py`를 고치면 `start/decide.py`도 같이 바꿔요.
- 출력은 2026-12-28 리눅스에서 받았어요. 매니저의 답은 Ollama 0.40.26 컨테이너에서 받았고, 1강 `src/`의 `manager.py`와 역할 카드를 써요. Mac과 Windows에서는 아직 돌려 보지 않았어요.
- 코드를 조금씩 바꿔 테스트가 잡는지 보는 방법(변이 테스트)은 이 과목의 다음 묶음에서 자동으로 해요. 여기서는 손으로 한 번만 해요.
- 웹 강의 [실행 계약](https://axroadmap.com/ax/contract/)의 아홉 칸을 처음 쓰는 사람이 채울 수 있게 줄인 모양이에요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AI 에이전트 실무 2강 · 맡길 일과 맡기지 않을 일 고르기](../211-choose-task) · [커리큘럼](../README.md) · [다음: AI 에이전트 실무 4강 · 작은 시연으로 확인받고 넘기기 →](../213-demo-handoff)

<!-- /curriculum:nav -->
