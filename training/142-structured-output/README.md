# LLM API와 프롬프팅 5강 · 구조화 출력

> 고객이 쓴 "스프링노트 두 개랑 볼펜 하나요"에서 상품과 수량을 뽑아 합계까지 계산해요. 주문의 형식을 Pydantic 클래스로 정해 Ollama에 넘기고, 받은 답을 검사한 다음, 검사를 통과했는데도 틀린 주문을 찾아내요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/142-structured-output/structured-output-slides.html) · [PDF 받기](https://axroadmap.com/decks/142-structured-output/structured-output-slides.pdf) | [LLM API와 프롬프팅 4강 · 프롬프트의 네 부분](../141-prompt-four-parts) | [LLM API와 프롬프팅 6강 · 프롬프트 평가와 인젝션](../143-prompt-eval-injection) |

<!-- /curriculum:top -->

> 모델의 답은 2027년 1월 2일에 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 받았어요. 같은 설정으로 실행해도 컴퓨터나 실행에 따라 글자가 조금 달라질 수 있어요.

## 학습 목표

- JSON으로 달라고 부탁해서 받은 답이 왜 `json.loads()`에서 오류를 내는지 메시지를 읽고 찾아요.
- 주문과 품목의 필드, 타입, 범위를 Pydantic 클래스로 정해요.
- 클래스를 JSON 스키마(JSON의 형식을 적는 표준)로 바꿔 `format=`에 넘기고, 필드의 뜻을 프롬프트에도 적는 이유를 설명해요.
- 받은 답을 `model_validate_json()`으로 검사하고, 실패하면 오류를 붙여 한 번 더 물어요.
- 품목이 비었거나 상품이 바뀐 주문은 검사를 통과해도 틀린 답이니, 코드로 확인하고 고객에게도 확인받아요.

## 시작하기 전에

- [2강](../139-llm-first-call)의 `ollama.chat()`, [3강](../140-llm-conversation)의 `system`과 `messages`, [4강](../141-prompt-four-parts)의 출력 형식을 이어서 써요.
- Pydantic의 `BaseModel`과 `Field`는 [FastAPI 5강](../133-fastapi-body)에서, `json.loads()`와 `try`/`except`는 [FastAPI 1강](../129-python-errors-files)에서 배웠어요.
- Ollama를 켜고, 4강까지 쓰던 `llm-shop` 폴더에서 Pydantic을 설치해요.

```bash
uv add pydantic
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 1 · JSON을 읽지 못한 코드 | 3~5 | 인사말이 붙은 답, 코드와 다른 항목 이름, 주문 한 건을 처리하는 순서 |
| 2 · 주문 형식 정하기 | 6~7 | `Item`과 `Order` 클래스, 정한 형식과 다른 값을 넣었을 때의 오류 |
| 3 · Ollama에 형식 넘기기 | 8~11 | 클래스를 JSON 스키마로 바꾸기, Ollama가 글자 후보를 지우는 과정, `format=`을 뺐을 때의 답 |
| 4 · 받은 답 검사하기 | 12~13 | 객체로 바꾸기, JSON이 아닌 답과 잘린 답 |
| 5 · 실패하면 다시 묻기 | 14~15 | `read_order()`, 원하는 형식을 함께 알려 주기 |
| 6 · 검사를 통과한 틀린 답 | 16~19 | 4강과 비교, 0원 주문과 바뀐 상품, `"없음"`을 추가한 결과 |
| 7 · 업무에 적용하기 | 20~21 | 코드로 합계 계산하기, 메시지에서 연락처 뽑기 |
| 정리 | 22~24 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 인사말 때문에 멈춘 주문 접수 (3~4쪽)

"우리 문구"의 상담원은 채팅으로 들어온 주문을 읽고 상품과 수량을 주문 화면에 옮겨 적어요. 이 일을 줄이려고 모델에게 주문을 JSON으로 정리해 달라고 했더니, 답을 읽던 프로그램이 첫 글자에서 멈췄어요. 모델이 JSON 앞에 "물론입니다!"로 시작하는 인사말을 붙였기 때문이에요.

인사말을 잘라 내도 합계는 계산하지 못해요. 우리 코드는 `product`와 `qty`를 읽는데 모델은 `name`과 `quantity`라고 적었고, 부탁하지 않은 `unit`과 `total_items`까지 넣었어요.

### 배우는 내용 (5쪽)

구조화 출력은 모델의 답을 미리 정한 형식으로 받는 방법이에요. 주문의 형식을 파이썬 클래스로 적고, 그 클래스를 스키마(형식을 Ollama가 읽을 수 있게 적은 데이터)로 바꿔 요청에 함께 보내요. 받은 답은 합계를 계산하기 전에 검사해요.

```mermaid
flowchart TB
    Q["고객의 말"] --> M["모델<br/>스키마에 맞는<br/>글자만 쓰기"]
    M --> V["Order로<br/>검사하기"]:::hot
    V -->|"통과"| S["합계 계산하기"]
    V -->|"첫 번째 실패"| R["오류를 붙여<br/>다시 묻기"]
    R --> M
    V -->|"두 번째 실패"| H["상담원에게<br/>넘기기"]
```

### 필요한 이유 (3, 11, 15쪽)

스프링노트 두 개와 볼펜 하나를 주문하는 말을 세 가지 방법으로 보냈어요. 합계까지 계산한 것은 마지막 방법뿐이에요.

| 보낸 방법 | 받은 답 | 프로그램의 결과 |
| --- | --- | --- |
| "JSON으로 정리해 주세요"라고 적기 | 앞뒤에 인사말과 설명이 붙은 JSON | `json.loads()`가 첫 글자에서 멈췄어요 |
| 상품, 개수, 옵션을 뽑으라고만 적기 | 사람이 읽기 좋게 목록으로 정리한 글 | 다시 물어도 검사에 실패해서 상담원에게 넘겼어요 |
| 두 번째 방법에 `format=`으로 스키마 넘기기 | 클래스에 적은 이름을 쓴 JSON | 합계 14,000원을 계산했어요 |

### 클래스로 주문의 형식 정하기 (6~7쪽)

```python
class Item(BaseModel):
    product: Literal["형광펜", "스프링노트", "볼펜"]
    qty: int = Field(ge=1, le=20)
    option: str = ""

class Order(BaseModel):
    items: list[Item]
```

`Literal`은 적어 둔 값 가운데 하나만 받게 하는 타입이라서 `product`에는 세 상품의 이름만 들어가요. `ge=1`은 1 이상, `le=20`은 20 이하라는 뜻이니 `qty`에는 1부터 20까지의 정수만 들어가고요. `option`에는 기본값을 적어 둬서, 답에 이 항목이 없어도 오류가 나지 않아요.

정한 형식과 다른 값이 오면 `ValidationError`가 나고, 메시지에 틀린 위치가 `items.0.product`처럼 나와요. `items` 리스트의 0번째 품목에 있는 `product`가 틀렸다는 뜻이에요.

### 모델이 쓸 수 있는 글자 제한하기 (8~11쪽)

`Order.model_json_schema()`를 호출하면 클래스가 JSON 스키마로 바뀌어요. JSON 스키마는 JSON에 어떤 항목과 값이 들어가야 하는지 적는 표준 형식이에요. 이 스키마를 `format=`에 넘기면, Ollama는 모델이 다음 토큰을 고를 때마다 스키마에 맞지 않는 후보를 지워요. 주문은 `{`로 시작해야 하니 "물론입니다!"의 "물"은 첫 글자가 될 수 없고, 항목 이름도 클래스에 적은 것만 쓸 수 있어요.

그렇다고 모델이 스키마를 읽은 것은 아니에요. Ollama가 모델을 실행할 때 쓰는 프로그램인 llama.cpp의 [문서](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md)에는, 스키마를 후보를 지우는 데만 쓰고 프롬프트에는 넣지 않는다고 적혀 있어요. 클래스에 필드 설명을 자세히 적어도 모델에게는 전달되지 않으니, 필드의 뜻과 규칙은 프롬프트에도 적어야 해요.

### 답을 검사하고 다시 묻기 (12~15쪽)

받은 답을 `Order.model_validate_json()`에 넣으면 JSON이 클래스의 규칙에 맞는지 검사하고, 맞으면 `Order` 객체를 반환해요. 이때 `order.items[0].qty`는 정수라서 가격과 바로 곱해요.

`format=`을 써도 검사는 필요해요. 답이 길이 제한에 걸리면 JSON이 닫는 괄호 없이 중간에 끊겨서 오기 때문이에요. 검사에 실패하면 모델의 답과 오류 내용을 `messages`에 추가해 한 번 더 묻고, 또 실패하면 `None`을 반환해서 상담원에게 넘겨요.

다시 물을 때는 원하는 형식도 함께 알려 줘야 해요. `format=`을 빼고 "형식이 틀렸어요"라는 말과 오류 내용만 보냈더니 세 고객 모두 두 번째 답도 틀렸어요. 모델이 읽은 글 어디에도 `items`, `product`, `qty`라는 이름이 없었기 때문이에요. 원하는 JSON의 예시를 붙이자 두 고객의 답이 두 번째에 통과했어요.

### 검사를 통과한 틀린 주문 찾기 (16~19쪽)

`format=`을 넘기면 오류 없이 끝나지만, 세 고객 가운데 두 고객의 주문이 틀렸어요.

| 고객의 말 | 검사를 통과한 답 | 통과한 이유 |
| --- | --- | --- |
| 하이라이터 하나 주세요 | 품목 없음, 합계 0원 | `list[Item]`에는 최소 개수를 적지 않아서 빈 리스트도 통과해요 |
| 미니 스프링노트 세 개요 | 스프링노트 3개, 합계 13,500원 | `product`에 쓸 수 있는 이름이 세 개뿐이라 목록에 없는 상품도 그중 하나로 적혀요 |

하이라이터 주문은 프롬프트로 고쳤어요. `system` 메시지 끝에 "하이라이터는 형광펜이에요."를 추가하자 형광펜 1개, 합계 4,000원으로 읽었어요. 하지만 고객이 어떤 이름으로 부를지 모두 적어 둘 수는 없으니, 빈 주문은 `if not order.items`로도 걸러 내요.

미니 스프링노트 주문은 고치지 못했어요. `Literal`에 `"없음"`을 추가하고 목록에 없는 상품은 `"없음"`으로 적으라는 규칙까지 `system` 메시지에 썼는데도, 이 모델은 스프링노트 3개라고 답했어요. 이런 주문은 결제하기 전에 주문 내용을 보여 주고 고객에게 확인받아요.

### 실무에서 쓰는 방식

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 두 번 실패하면 안내 문구만 출력하기 | 고객의 말, 모델의 답, 오류를 함께 저장하기 | 어떤 주문이 왜 실패했는지 몰라 프롬프트를 고치지 못해요 | 실습 8에서 실패한 답을 파일에 저장해요 |
| 필드의 타입과 범위만 검사하기 | 품목이 비었는지, 재고가 충분한지 코드로 확인하기 | 0원 주문이나 재고보다 많은 주문이 접수돼요 | 실습 6에서 빈 주문을 막아요 |
| 상품 이름을 `Literal`에 직접 적기 | 데이터베이스에 있는 상품 목록을 읽어 `Literal`에 넣기 | 새 상품을 등록해도 주문을 받지 못해요 | `Literal[tuple(PRICES)]`로 바꾸고 `PRICES`에 바인더를 추가해 스키마를 다시 출력해요 |
| 스키마를 `format=`에만 넘기기 | 스키마나 JSON 예시를 프롬프트에도 적기 | 모델이 필드의 뜻을 모르는 채로 값을 골라요 | 실습 4의 `EXAMPLE`을 `system` 메시지에도 넣어요 |

- [Ollama 문서](https://docs.ollama.com/capabilities/structured-outputs)도 스키마를 프롬프트에 글로 함께 넣는 편이 좋다고 안내해요.
- OpenAI API에도 구조화 출력이 있어요. [OpenAI 문서](https://developers.openai.com/api/docs/guides/structured-outputs)는 이 기능을 쓰더라도 거절한 답, 잘린 답, API 오류를 처리하고, 스키마로 표현하지 못하는 업무 규칙은 따로 검사하라고 설명해요. 한도 초과나 시간 초과가 났을 때 다시 보내는 방법은 [7강](../232-llm-call-failures)에서 다뤄요.

### 장단점

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 프롬프트에 형식을 글로 적기 | 어느 모델에서나 쓸 수 있고 코드가 짧아요 | 인사말이 붙거나 항목 이름이 달라져서 답을 읽는 코드에서 오류가 나기 쉬워요 |
| 스키마를 넘기고 검사하기 | 이름과 타입이 정해져 있어 받은 값을 바로 계산에 써요 | 상품이 바뀔 때마다 클래스도 고쳐야 하고, 목록에 없는 값이 오류 없이 다른 값으로 바뀔 수 있어요 |

### 선택 기준

- 주문, 예약, 문의 분류처럼 답을 데이터베이스에 저장하거나 계산에 쓰면 구조화 출력을 써요.
- 상품 소개나 답장처럼 사람이 그대로 읽는 글은 형식을 정하지 않아도 돼요.
- 금액이나 재고처럼 계산하거나 조회해서 알 수 있는 값은 모델에게 묻지 않고 코드에서 구해요.
- 상품과 수량을 화면에서 고를 수 있으면 모델보다 입력 양식이 정확해요. 구조화 출력은 고객이 글로만 주문할 때 써요.

[LLM 엔지니어링](https://axroadmap.com/ax/models/) 글에서는 여러 모델의 구조화 출력을 같은 기준으로 비교해요.

## 실습

[src/plain.py](./src/plain.py), [src/order.py](./src/order.py), [src/contact.py](./src/contact.py)를 받아 `llm-shop` 폴더에 넣고, 모든 명령을 이 폴더에서 실행해요.

### 1. JSON으로 달라고 부탁하기 (3~4쪽)

```bash
uv run plain.py
```

````
물론입니다! 아래는 "스프링노트 두 개랑 볼펜 하나"를 JSON으로 정리한 예시입니다:

```json
{
  "items": [
    {
      "name": "스프링노트",
      "quantity": 2,
      "unit": "개"
    },
    {
      "name": "볼펜",
      "quantity": 1,
      "unit": "개"
    }
  ],
  "total_items": 3
}
```

이 JSON은 주문 내용을 명확하고 구조적으로 표현하고 있습니다. 필요에 따라 추가 정보(예: 가격, 총액, 주문일 등)도 포함할 수 있습니다.
---
Traceback (most recent call last):
  File "~/plain.py", line 15, in <module>
    order = json.loads(raw)
  … (json 모듈 안쪽 줄은 줄였어요)
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
````

마지막 줄의 `line 1 column 1`이 멈춘 위치예요. JSON은 `{`나 `[` 같은 글자로 시작해야 하는데 "물"이 나와서 오류가 났어요.

### 2. 스키마 출력하기 (6~8쪽)

`schema.py`를 새로 만들어 `product`와 `qty`의 스키마를 출력해요.

```python
from order import Order

item = Order.model_json_schema()["$defs"]["Item"]
print(item["properties"]["product"])
print(item["properties"]["qty"])
print("꼭 있어야 하는 필드:", item["required"])
```

```bash
uv run schema.py
```

```
{'enum': ['형광펜', '스프링노트', '볼펜'], 'title': 'Product', 'type': 'string'}
{'maximum': 20, 'minimum': 1, 'title': 'Qty', 'type': 'integer'}
꼭 있어야 하는 필드: ['product', 'qty']
```

`Literal`은 `enum`으로, `ge`와 `le`는 `minimum`과 `maximum`으로 바뀌었어요. 기본값이 없는 필드만 `required`에 들어가요. 스키마 전체는 `print(Order.model_json_schema())`로 볼 수 있어요.

### 3. 주문을 읽고 합계 계산하기 (9~17쪽)

```bash
uv run order.py
```

```
고객: 스프링노트 두 개랑 볼펜 하나요. 스프링노트는 줄 없는 걸로요.
- 스프링노트 2개 줄 없음
- 볼펜 1개 
합계 14,000원

고객: 하이라이터 하나 주세요
합계 0원

고객: 미니 스프링노트 세 개요
- 스프링노트 3개 미니
합계 13,500원
```

첫 번째 주문만 맞았어요. 한 번 더 실행하자 옵션의 `줄 없음`이 `줄 없는`으로 바뀌고 `미니`는 빠졌지만, 세 주문의 상품과 합계는 같았어요.

### 4. `format=` 빼고 다시 묻기 (11~15쪽)

`order.py`에서 `format=Order.model_json_schema(),` 줄을 지우고 실행해요.

```
고객: 스프링노트 두 개랑 볼펜 하나요. 스프링노트는 줄 없는 걸로요.
[1번째 답이 형식에 맞지 않아요] 1곳
[2번째 답이 형식에 맞지 않아요] 1곳
주문을 읽지 못했어요. 상담원이 다시 여쭤볼게요.
```

나머지 두 고객도 결과가 같아요. 다시 물을 때 원하는 형식을 함께 보내려면 `MODEL` 줄 아래에 `EXAMPLE`을 추가해요.

```python
EXAMPLE = '{"items": [{"product": "상품 이름", "qty": 1, "option": ""}]}'
```

`read_order()`의 마지막 `messages.append(...)`도 바꾸고 다시 실행해요.

```python
            messages.append({"role": "user", "content": f"형식이 틀렸어요: {error}\n이 모양의 JSON만 써 주세요: {EXAMPLE}"})
```

실제 상품을 예시에 적으면 모델이 그 상품을 옮겨 쓸 수 있어서 `상품 이름`이라고 적었어요. 이 코드로 실행했을 때 첫 번째와 세 번째 고객은 두 번째 답이 검사를 통과했어요. 하이라이터를 주문한 고객은 모델이 JSON 앞뒤에 설명을 또 붙여서 두 번 모두 실패했어요. 예시만으로는 다른 글을 덧붙이는 것까지 막지 못해요. 결과를 봤으면 지운 `format=` 줄을 되돌려요.

### 5. 잘린 답과 범위를 넘은 수량 검사하기 (7, 13쪽)

`check.py`를 새로 만들어 틀린 JSON 두 개를 직접 넣어요. 모델은 호출하지 않아요.

```python
from pydantic import ValidationError

from order import Order

for raw in ['{"items": [{"product": "스프링노트", "qty": 2, "opt', '{"items": [{"product": "스프링노트", "qty": 30}]}']:
    try:
        Order.model_validate_json(raw)
    except ValidationError as error:
        print(error)
```

```
1 validation error for Order
  Invalid JSON: EOF while parsing a string at line 1 column 56 [type=json_invalid, input_value='{"items": [{"product": "...노트", "qty": 2, "opt', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/json_invalid
1 validation error for Order
items.0.qty
  Input should be less than or equal to 20 [type=less_than_equal, input_value=30, input_type=int]
    For further information visit https://errors.pydantic.dev/2.14/v/less_than_equal
```

첫 번째는 답이 [2강](../139-llm-first-call)에서 본 `num_predict`에 걸려 잘렸을 때의 오류예요. EOF는 읽는 도중에 글이 끝났다는 뜻이에요.

두 번째 오류는 JSON을 직접 넣어서 나왔어요. `format=`을 쓰면 모델은 30을 쓸 수 없어서 1부터 20 사이의 다른 수를 적고, 그 답은 검사를 통과해요. `order.py`에서 고객의 말을 "스프링노트 서른 개요"로 바꿔 실행하면 이 문제를 볼 수 있어요. 강의를 만들 때는 서른 개가 3개로, 스물다섯 개가 20개로 적혔어요.

### 6. 빈 주문과 목록에 없는 상품 처리하기 (17~20쪽)

`order.py` 아래쪽의 조건에 `not order.items`를 추가해요.

```python
        if order is None or not order.items:
            print("주문을 읽지 못했어요. 상담원이 다시 여쭤볼게요.")
```

다시 실행하면 하이라이터 주문에 합계 0원 대신 상담원 안내가 나와요. `items`에 `Field(min_length=1)`을 적는 방법도 있지만, 이 조건은 스키마에도 들어가요. 그러면 모델이 빈 리스트를 쓰지 못하고 세 상품 가운데 하나를 고를 수 있어서 코드로 확인했어요.

이번에는 목록에 없는 상품을 표시할 값을 추가해요. `product`의 `Literal`에 `"없음"`을 넣고, `system` 메시지 끝에 규칙을 적어요.

```python
    product: Literal["형광펜", "스프링노트", "볼펜", "없음"]
```

```python
        {"role": "system", "content": "고객 말에서 주문 상품, 개수, 옵션을 뽑아요. 상품은 형광펜, 스프링노트, 볼펜뿐이에요. 상품 목록에 없는 것을 주문하면 product를 없음으로 적어요."},
```

`PRICES`에는 `"없음"`이 없으니 합계를 계산하기 전에 건너뛰어요.

```python
            for item in order.items:
                if item.product == "없음":
                    print("- 목록에 없는 상품이 있어요. 상담원이 다시 여쭤볼게요.")
                    continue
```

다시 실행하면 이 모델은 세 번째 주문을 이번에도 스프링노트 3개로 읽어요. 더 큰 모델로 바꾸면 결과가 달라지는지 비교해 보세요.

### 7. 메시지에서 연락처 뽑기 (21쪽)

```bash
uv run contact.py
```

```
Contact(name='김하늘', phone='010-1234-5678', pickup='내일 오전 10시')
번호가 원문에 있어요
```

마지막 줄은 뽑은 번호가 고객의 메시지에 그대로 있는지 `in`으로 확인한 결과예요. 메시지에서 번호를 지우고 "김하늘이에요."로 끝나게 바꿔 실행해 보세요. 강의를 만들 때는 `phone`에 빈 문자열이 오고, 이름은 `김하늘이`로 잘못 적혔어요. 파이썬에서 `"" in text`는 `True`라서, 번호가 비었는지 `contact.phone and`로 먼저 확인해야 "번호가 원문에 있어요"라고 잘못 나오지 않아요.

### 8. 실패한 답을 파일에 저장하기

`order.py`의 맨 위에 `import json`을 추가하고, `except` 안의 `print(...)` 아래에 두 줄을 넣어요.

```python
            with open("failed.jsonl", "a", encoding="utf-8") as file:
                file.write(json.dumps({"text": text, "raw": raw, "error": str(error)}, ensure_ascii=False) + "\n")
```

실습 4에서 바꾼 `messages.append(...)`와 실습 6에서 바꾼 `system` 메시지를 원래대로 돌리고, `format=` 줄을 잠시 지운 다음 실행해요. 세 고객이 두 번씩 실패해서 `failed.jsonl`에 여섯 줄이 생겨요. JSONL은 한 줄에 JSON을 하나씩 적는 형식이에요. 고객의 말에는 이름이나 전화번호가 있을 수 있으니, 실제 서비스에서는 볼 수 있는 사람과 보관 기간도 정해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `class Order(BaseModel):` | 답에 들어갈 필드와 타입 정하기 |
| `Literal["a", "b"]` | 적어 둔 값만 받기 |
| `Field(ge=1, le=20)` | 숫자의 범위 정하기 |
| `Order.model_json_schema()` | 클래스를 JSON 스키마로 바꾸기 |
| `ollama.chat(..., format=스키마)` | 스키마에 맞는 글자만 쓰게 하기 |
| `Order.model_validate_json(raw)` | 답을 검사하고 객체로 바꾸기 |
| `if not order.items:` | 품목이 없는 주문 찾기 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | JSON 앞에 인사말이나 ```` ```json ````이 붙었어요 | `format=`으로 스키마를 넘겨요 |
| `Input should be '형광펜', '스프링노트' or '볼펜'` | 목록에 없는 상품이 왔어요 | 고객에게 주문 내용을 보여 주고 확인받아요 |
| `Invalid JSON: EOF while parsing …` | 답이 길이 제한에 걸려 잘렸어요 | `num_predict`를 늘리고 다시 물어요 |
| 오류는 없는데 합계가 0원이에요 | 빈 `items`도 검사를 통과해요 | 실습 6처럼 `not order.items`를 확인해요 |
| 오류는 없는데 수량이 달라요 | 20개 넘게 주문했는데 `qty`에는 20까지만 쓸 수 있어요 | 고객에게 수량을 다시 물어봐요 |
| `ModuleNotFoundError: No module named 'pydantic'` | 패키지를 설치하지 않았어요 | `uv add pydantic`을 실행해요 |
| `ModuleNotFoundError: No module named 'order'` | `order.py`가 다른 폴더에 있어요 | 받은 파일을 `llm-shop`에 넣고 그 폴더에서 실행해요 |

## 강사용

<details>
<summary>다시 만드는 법, 버전, 근거</summary>

```bash
uv run --with ollama --with pydantic tools/gen_responses.py
uv run --with ollama --with pydantic tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides structured-output-slides.html
node ../tools/export.js slides structured-output-slides.pdf
```

- 출력은 2027년 1월 2일에 GitHub Actions의 리눅스 서버(CPU 4개)에서 받았어요. 버전은 Ollama 0.40.25, 파이썬 3.13, `pydantic` 2.14.4예요. 실습 4의 `EXAMPLE`, 실습 5의 서른 개와 스물다섯 개, 실습 7의 번호 없는 메시지, 본문의 "하이라이터는 형광펜이에요."는 1월 3일에 같은 환경에서 받았고, 그 답은 `tools/out`에 없어요.
- `tools/out/142-01.txt`~`142-05.txt`는 실습의 출력이고 `142-06.txt`~`142-13.txt`는 슬라이드에만 쓰는 출력이에요. `gen_slides_extra.py`는 이미 있는 파일을 건너뛰니, 다시 받으려면 파일을 먼저 지워요. `142-02.txt`는 스키마 전체이고, 실습 2의 코드는 pydantic 2.13.5에서 따로 실행했어요. 실습 6의 빈 주문 처리와 실습 8은 받아 둔 답을 넣어 코드가 동작하는지만 확인했어요.
- 근거(2027년 1월 3일에 확인): [Ollama의 구조화 출력](https://docs.ollama.com/capabilities/structured-outputs), [OpenAI의 구조화 출력](https://developers.openai.com/api/docs/guides/structured-outputs), [llama.cpp의 문법](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md). 스키마가 모델에게 전달되지 않는 것은 Ollama 0.40.25의 소스 코드에서도 확인했어요(2026년 12월 22일).

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM API와 프롬프팅 4강 · 프롬프트의 네 부분](../141-prompt-four-parts) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 6강 · 프롬프트 평가와 인젝션 →](../143-prompt-eval-injection)

<!-- /curriculum:nav -->
