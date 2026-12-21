# LLM API와 프롬프팅 5강 · 구조화 출력

> 손님 말 "라떼 두 잔이랑 레몬 에이드 하나요"를 프로그램이 계산할 수 있는 주문 데이터로 바꿔요. 모델에게 "JSON으로 주세요"라고만 하면 앞뒤에 설명이 붙어 `json.loads()`가 실패해요. Pydantic 클래스로 답의 모양을 정해 모델에 넘기고, 받은 답을 검사하고, 틀리면 한 번 더 물어요. 4강의 출력 형식 칸, 파이썬 프로그래밍의 클래스, 파이썬 백엔드 1강의 타입 힌트와 예외 처리를 이어서 써요.

<!-- curriculum:top -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:top -->

> 이 강의의 모델 응답 칸은 아직 비어 있어요. `⟦응답 대기: …⟧`로 표시한 칸은 강사 Mac의 Ollama로 실제 응답을 받아 채워요.

## 학습 목표

- 말로만 "JSON으로" 부탁한 답을 `json.loads()`가 왜 못 읽는지 실제 오류로 확인해요.
- `pydantic.BaseModel`로 주문(`Order`)과 품목(`Item`)의 칸과 타입을 정해요.
- `Literal`과 `Field(ge=1)`로 고를 수 있는 값과 범위를 막아요.
- `format=Order.model_json_schema()`로 답의 모양을 모델에 넘기고, `Order.model_validate_json()`으로 검사해요.
- 검사에 실패하면 오류 내용을 붙여 한 번 더 묻고, 그래도 안 되면 사람에게 넘겨요.
- 형식이 맞아도 내용이 틀릴 수 있다는 것을 메뉴에 없는 주문으로 확인해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 클래스, 속성, 상속(`class Item(BaseModel):`) | 파이썬 프로그래밍 13~15강 |
| `for`, `range`, 딕셔너리로 가격 찾기 | 파이썬 프로그래밍 4·7강 |
| 타입 힌트(`list[Item]`, `Order | None`), `try`/`except` | 파이썬 백엔드 1강 |
| JSON 읽기 | 자바스크립트 7강 |
| 출력 형식 칸, 시스템 규칙 | 3~4강 |

프로젝트 폴더에서 Pydantic을 넣어요.

```bash
uv add pydantic
```

## 구성

슬라이드는 응답을 채운 뒤 만들어요. 쪽 번호는 계획이에요.

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3~5 | `json.loads()`가 터지는 장면, 큰 그림, 말 → 클래스 → 데이터 |
| 1 · 모양 정하기 | 6~10 | `BaseModel`, 칸과 타입, `Literal`, `Field(ge=1, le=20)`, 기본값 |
| 2 · 모델에 넘기기 | 11~14 | `model_json_schema()`가 만드는 JSON 스키마, `format=` |
| 3 · 검사하기 | 15~18 | `model_validate_json()`, `ValidationError` 읽기, `error_count()` |
| 4 · 다시 묻기 | 19~22 | 오류를 붙여 한 번 더, 횟수 제한, 사람에게 넘기기 |
| 5 · 비교와 함정 | 23~27 | 4강의 글자 형식과 비교, 메뉴에 없는 주문이 '라떼'로 바뀌는 함정 |
| 6 · 실제 상황 | 28~30 | 주문 합계 계산, 리뷰 분류를 Pydantic으로, 연락처 뽑기 |
| 정리 | 31 | 한 장 요약 |

## 핵심 개념

```
"라떼 두 잔이랑 레몬 에이드 하나요"
        │  format = Order의 JSON 스키마
        ▼
     모델 ──▶ '{"items": [{"menu": "라떼", "qty": 2, "option": ""}, …]}'
        │  Order.model_validate_json()
        ▼
  Order(items=[Item(menu='라떼', qty=2), Item(menu='레몬 에이드', qty=1)])  ──▶ 합계 13,000원
        │  검사 실패(ValidationError)면
        └──▶ 오류를 붙여 한 번 더 묻기 → 그래도 안 되면 None, 사람에게
```

- **Pydantic 클래스**는 데이터의 모양을 정한 틀이에요. 칸 이름, 타입, 고를 수 있는 값, 범위를 한곳에 적어요.
- `model_json_schema()`는 그 틀을 모델이 읽는 JSON 스키마로 바꿔 줘요. Ollama는 `format=`으로 받은 스키마에 맞는 글자만 고르게 해요.
- 모델이 만든 글자는 믿지 않고 **검사**해요. `model_validate_json()`이 통과하면 그때부터는 파이썬 객체(`order.items[0].qty`)로 다뤄요.
- 모양을 막으면 모양은 맞지만, 내용까지 맞는 건 아니에요. "녹차 라떼"를 메뉴 셋 중 하나로 억지로 고를 수 있어요. 메뉴에 없는 것을 뜻하는 값(예: `"없음"`)을 두거나, 원문과 다시 대조하는 장치가 필요해요.

## 실습

### 1. 말로만 부탁하기

[src/plain.py](./src/plain.py)는 "JSON으로 정리해 주세요"라고만 하고 `json.loads()`로 읽어요.

```bash
uv run plain.py
```

```
⟦응답 대기: 142-01⟧
```

### 2. Pydantic으로 모양 정하기

[src/order.py](./src/order.py)의 앞부분이에요.

```python
from typing import Literal
from pydantic import BaseModel, Field, ValidationError

class Item(BaseModel):
    menu: Literal["아메리카노", "라떼", "레몬 에이드"]
    qty: int = Field(ge=1, le=20)
    option: str = ""

class Order(BaseModel):
    items: list[Item]
```

모델에 넘길 스키마를 찍어 보면 이래요.

```python
import json
print(json.dumps(Order.model_json_schema(), ensure_ascii=False, indent=2))
```

```
⟦응답 대기: 142-02⟧
```

### 3. 넘기고, 검사하고, 다시 묻기

`read_order()`는 `format=Order.model_json_schema()`를 붙여 묻고, 받은 답을 `Order.model_validate_json()`으로 검사해요. 검사에 실패하면 오류를 붙여 한 번 더 물어요.

```bash
uv run order.py
```

```
⟦응답 대기: 142-03⟧
```

세 번째 손님("녹차 라떼 세 잔")의 결과를 보세요. 형식 검사는 통과했지만 주문은 틀렸어요.

### 4. format을 빼면

`format=Order.model_json_schema(),` 줄을 지우고 실행하면 검사와 다시 묻기가 일하는 모습이 보여요.

```
⟦응답 대기: 142-04⟧
```

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `class Order(BaseModel):` | 데이터의 칸과 타입을 정해요 |
| `Literal["a", "b"]` | 고를 수 있는 값만 받아요 |
| `Field(ge=1, le=20)` | 숫자 범위를 막아요 |
| `Order.model_json_schema()` | 모델에 넘길 JSON 스키마 |
| `ollama.chat(..., format=스키마)` | 스키마 모양으로만 답하게 해요 |
| `Order.model_validate_json(글자)` | 검사하고 객체로 바꿔요. 틀리면 `ValidationError` |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| ⟦응답 대기: 142-05⟧ | 답 앞뒤에 설명이나 ```` ``` ```` 표시가 붙었어요 | `format=`으로 스키마를 넘겨요 |
| `ValidationError: … Input should be '아메리카노', '라떼' or '레몬 에이드'` | 메뉴에 없는 값이 왔어요 | 다시 묻거나, 없는 메뉴를 뜻하는 값을 `Literal`에 더해요 |
| `ValidationError: … Input should be greater than or equal to 1` | 개수가 0이나 음수예요 | 손님에게 개수를 다시 여쭤요 |
| `ModuleNotFoundError: No module named 'pydantic'` | 패키지를 안 넣었어요 | `uv add pydantic` |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with ollama --with pydantic tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 142-structured-output
```

- `ValidationError` 두 줄은 클라우드 작업 컴퓨터에서 Pydantic 2.14.4로 직접 검사해 옮겼어요(2026-12-21).
- 버전: `pydantic` 2.14.4, `ollama`(파이썬) 0.6.5, 서버 Ollama 0.40.25.

</details>

---

<!-- curriculum:nav -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:nav -->
