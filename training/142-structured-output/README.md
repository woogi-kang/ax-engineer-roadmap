# LLM API와 프롬프팅 5강 · 구조화 출력

> 손님 말 "라떼 두 잔이랑 레몬 에이드 하나요"를 프로그램이 계산할 수 있는 주문 데이터로 바꿔요. 모델에게 "JSON으로 주세요"라고만 하면 앞뒤에 설명이 붙어 `json.loads()`가 실패해요. Pydantic 클래스로 답의 모양을 정해 Ollama에 넘기고, 받은 답을 검사하고, 틀리면 한 번 더 물어요. 4강의 출력 형식 칸, 파이썬 프로그래밍의 클래스, FastAPI 1강의 타입 힌트와 예외 처리를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/142-structured-output/structured-output-slides.html) · [PDF 받기](https://axroadmap.com/decks/142-structured-output/structured-output-slides.pdf) | [LLM API와 프롬프팅 4강 · 프롬프트 네 칸](../141-prompt-four-parts) | [LLM API와 프롬프팅 6강 · 프롬프트 평가와 인젝션](../143-prompt-eval-injection) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- 말로만 "JSON으로" 부탁한 답을 `json.loads()`가 왜 못 읽는지 실제 오류로 확인해요.
- `pydantic.BaseModel`로 주문(`Order`)과 품목(`Item`)의 칸과 타입을 정해요.
- `Literal`과 `Field(ge=1)`로 고를 수 있는 값과 범위를 막아요.
- `format=Order.model_json_schema()`로 답의 모양을 Ollama에 넘기고, `Order.model_validate_json()`으로 검사해요.
- 검사에 실패하면 오류 내용을 붙여 한 번 더 묻고, 그래도 안 되면 사람에게 넘겨요.
- 형식이 맞아도 내용이 틀릴 수 있다는 것을 메뉴에 없는 주문으로 확인해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 클래스, 속성, 상속(`class Item(BaseModel):`) | 파이썬 프로그래밍 13~15강 |
| `for`, `range`, 딕셔너리로 가격 찾기 | 파이썬 프로그래밍 4·7강 |
| 타입 힌트(`list[Item]`, `Order | None`), `try`/`except` | FastAPI 1강 |
| JSON 읽기 | 자바스크립트 7강 |
| 출력 형식 칸, 시스템 규칙 | 3~4강 |

프로젝트 폴더에서 Pydantic을 넣어요.

```bash
uv add pydantic
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | `json.loads()`가 멈추는 장면, 모델이 지은 칸 이름, 큰 그림 |
| 2 · 모양 정하기 | 6~7 | `BaseModel`, `Literal`, `Field(ge=1, le=20)`, 막아 둔 값을 넣었을 때의 `ValidationError` |
| 3 · Ollama에 넘기기 | 8~10 | `model_json_schema()`가 만든 스키마, `format=`, `format`을 뺐을 때 |
| 4 · 검사하기 | 11~12 | `model_validate_json()`으로 객체 만들기, 모델 답의 실제 `ValidationError` |
| 5 · 다시 묻기 | 13~14 | 오류를 붙여 한 번 더, `None`과 직원에게 넘기기 |
| 6 · 비교와 함정 | 15~18 | 4강 글자 형식과 비교, 녹차 라떼가 라떼로 바뀌는 함정, `"없음"` 자리와 규칙 한 줄 |
| 7 · 실제 상황 | 19~20 | `PRICES`로 합계 계산, 연락처 뽑기 |
| 정리 | 21~23 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```
"라떼 두 잔이랑 레몬 에이드 하나요"
        │  system 규칙과 함께 모델이 읽어요
        ▼
     모델  (Ollama가 format= 스키마에 안 맞는 토큰을 막아요)
        │
        ▼
  '{"items": [{"menu": "라떼", "qty": 2, "option": ""}, …]}'
        │  Order.model_validate_json()
        ▼
  Order(items=[Item(menu='라떼', qty=2), Item(menu='레몬 에이드', qty=1)])  ──▶ 합계 13,000원
        │  검사 실패(ValidationError)면
        └──▶ 오류를 붙여 한 번 더 묻기 → 그래도 안 되면 None, 사람에게
```

- **Pydantic 클래스**는 데이터의 모양을 정한 틀이에요. 칸 이름, 타입, 고를 수 있는 값, 범위를 한곳에 적어요.
- `model_json_schema()`는 그 틀을 JSON 스키마로 바꿔 줘요. `format=`으로 넘기면 Ollama가 다음 토큰을 고를 때마다 스키마에 안 맞는 후보를 걸러요.
- 모델은 이 스키마를 읽지 않아요. `messages`에 적은 글만 읽어요. 그래서 클래스에 칸 설명을 적어 둬도 모델에게는 전해지지 않아요. 칸의 뜻과 규칙은 프롬프트에도 적어요. `order.py`의 `system` 규칙에 "주문 메뉴, 개수, 옵션을 뽑아요. 메뉴는 아메리카노, 라떼, 레몬 에이드뿐이에요."라고 적은 까닭이에요.
- 스키마가 토큰을 거르는 데만 쓰인다는 것은 Ollama 0.40.25의 소스 코드와 [llama.cpp 문서](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md)에서 확인했어요(2026-12-22). [Ollama 문서](https://docs.ollama.com/capabilities/structured-outputs)는 스키마를 프롬프트에도 글로 함께 넣으라고 권해요.
- 모델이 만든 글자는 믿지 않고 **검사**해요. `model_validate_json()`이 통과하면 그때부터는 파이썬 객체(`order.items[0].qty`)로 다뤄요.
- 모양을 막으면 모양은 맞지만, 내용까지 맞는 건 아니에요. "녹차 라떼"를 메뉴 셋 중 하나로 억지로 고를 수 있어요. 메뉴에 없는 것을 뜻하는 값(`"없음"`)을 두고 언제 쓰는지 규칙을 적어도, 이 모델은 여전히 라떼를 골랐어요. 모양 검사로는 내용을 막지 못하니, 원문과 다시 대조하거나 손님에게 주문을 되묻는 단계가 필요해요.

## 실습

### 1. 말로만 부탁하기

[src/plain.py](./src/plain.py)는 "JSON으로 정리해 주세요"라고만 하고 `json.loads()`로 읽어요.

```bash
uv run plain.py
```

```
```json
{
  "order": [
    {
      "item": "라떼",
      "quantity": 2
    },
    {
      "item": "레몬 에이드",
      "quantity": 1
    }
  ]
}
```
---
Traceback (most recent call last):
  File "~/plain.py", line 15, in <module>
    order = json.loads(raw)
            ^^^^^^^^^^^^^^^
  File "/usr/lib/python3.11/json/__init__.py", line 346, in loads
    return _default_decoder.decode(s)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.11/json/decoder.py", line 337, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.11/json/decoder.py", line 355, in raw_decode
    raise JSONDecodeError("Expecting value", s, err.value) from None
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

모델은 JSON을 잘 만들었지만 앞뒤에 ```` ```json ```` 표시를 붙였어요. `json.loads()`는 첫 글자부터 JSON이길 바라서 바로 멈춰요. 칸 이름도 `item`, `quantity`처럼 모델 마음대로 지었어요. 다음에 물으면 `menu`, `count`로 바뀔 수도 있어요.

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

`format=`으로 넘길 스키마를 찍어 보면 이래요.

```python
import json
print(json.dumps(Order.model_json_schema(), ensure_ascii=False, indent=2))
```

```
{
  "$defs": {
    "Item": {
      "properties": {
        "menu": {
          "enum": [
            "아메리카노",
            "라떼",
            "레몬 에이드"
          ],
          "title": "Menu",
          "type": "string"
        },
        "qty": {
          "maximum": 20,
          "minimum": 1,
          "title": "Qty",
          "type": "integer"
        },
        "option": {
          "default": "",
          "title": "Option",
          "type": "string"
        }
      },
      "required": [
        "menu",
        "qty"
      ],
      "title": "Item",
      "type": "object"
    }
  },
  "properties": {
    "items": {
      "items": {
        "$ref": "#/$defs/Item"
      },
      "title": "Items",
      "type": "array"
    }
  },
  "required": [
    "items"
  ],
  "title": "Order",
  "type": "object"
}
```

### 3. 넘기고, 검사하고, 다시 묻기

`read_order()`는 `format=Order.model_json_schema()`를 붙여 묻고, 받은 답을 `Order.model_validate_json()`으로 검사해요. 검사에 실패하면 오류를 붙여 한 번 더 물어요.

```bash
uv run order.py
```

```
손님: 라떼 두 잔이랑 레몬 에이드 하나요. 라떼는 얼음 적게요.
- 라떼 2잔 얼음 적게
- 레몬 에이드 1잔 
합계 14,000원

손님: 아아 하나 주세요
- 아메리카노 1잔 
합계 4,000원

손님: 녹차 라떼 세 잔이요
- 라떼 3잔 
합계 13,500원
```

세 번째 손님("녹차 라떼 세 잔")의 결과를 보세요. 형식 검사는 통과했지만 주문은 틀렸어요.

### 4. format을 빼면

`format=Order.model_json_schema(),` 줄을 지우고 실행하면 검사와 다시 묻기가 일하는 모습이 보여요.

```
손님: 라떼 두 잔이랑 레몬 에이드 하나요. 라떼는 얼음 적게요.
[1번째 답이 형식에 맞지 않아요] 1곳
[2번째 답이 형식에 맞지 않아요] 1곳
주문을 읽지 못했어요. 직원이 다시 여쭤볼게요.

손님: 아아 하나 주세요
[1번째 답이 형식에 맞지 않아요] 1곳
[2번째 답이 형식에 맞지 않아요] 1곳
주문을 읽지 못했어요. 직원이 다시 여쭤볼게요.

손님: 녹차 라떼 세 잔이요
[1번째 답이 형식에 맞지 않아요] 1곳
[2번째 답이 형식에 맞지 않아요] 1곳
주문을 읽지 못했어요. 직원이 다시 여쭤볼게요.
```

검사가 형식 오류를 잡았고 한 번 더 물었지만, 두 번째도 틀렸어요. 그래서 `None`을 돌려주고 직원에게 넘겼어요.

두 번째도 틀린 까닭은 모델이 읽은 글에 있어요. `system` 규칙에는 JSON으로 쓰라는 말도, `items`, `menu`, `qty`라는 칸 이름도 없어요. 다시 물을 때 붙인 오류 문장도 `Invalid JSON: expected value at line 1 column 1`이라고 할 뿐 칸 이름은 알려 주지 않아요. 바라는 모양을 알려 주지 않고 틀렸다고만 하면 모델이 맞히기 어려워요. `format=` 없이 다시 물을 때는 바라는 JSON 모양도 함께 적어요.

모양은 `format=`으로 막고, 검사와 다시 묻기는 그래도 틀렸을 때의 안전장치로 둬요. 마지막에는 사람에게 넘기는 길을 꼭 남겨요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `class Order(BaseModel):` | 데이터의 칸과 타입을 정해요 |
| `Literal["a", "b"]` | 고를 수 있는 값만 받아요 |
| `Field(ge=1, le=20)` | 숫자 범위를 막아요 |
| `Order.model_json_schema()` | `format=`에 넘길 JSON 스키마 |
| `ollama.chat(..., format=스키마)` | 스키마 모양으로만 답하게 해요. 모델이 스키마를 읽는 건 아니에요 |
| `Order.model_validate_json(글자)` | 검사하고 객체로 바꿔요. 틀리면 `ValidationError` |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | 답 앞뒤에 설명이나 ```` ``` ```` 표시가 붙었어요 | `format=`으로 스키마를 넘겨요 |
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
- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요.
- "현업에서는" 링크: /ax/models

슬라이드에만 쓰는 출력(`format`을 붙여 받은 글자와 객체, `format` 없이 받은 답과 검사 오류, 손으로 넣은 틀린 JSON의 오류, `"없음"`을 더한 스키마, 규칙 한 줄을 더한 system, 연락처 뽑기)은 `tools/gen_slides_extra.py`가 `tools/out/142-06.txt`~`142-11.txt`로 받아요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama --with pydantic tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides structured-output-slides.html
node ../tools/export.js slides structured-output-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM API와 프롬프팅 4강 · 프롬프트 네 칸](../141-prompt-four-parts) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 6강 · 프롬프트 평가와 인젝션 →](../143-prompt-eval-injection)

<!-- /curriculum:nav -->
