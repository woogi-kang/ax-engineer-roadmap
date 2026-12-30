# 로컬 모델 골라 쓰기 1강 · 모델 종류와 멀티모달

> 모델마다 넣을 수 있는 것과 돌려주는 것이 달라요. 종류를 확인하는 법을 익히고, 영수증 사진을 읽는 모델로 가게 이름과 품목과 합계를 받아요. 모델이 읽은 합계는 코드로 다시 더해 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/184-model-types/model-types-slides.html) · [PDF 받기](https://axroadmap.com/decks/184-model-types/model-types-slides.pdf) | [LLM API와 프롬프팅 6강 · 프롬프트 평가와 인젝션](../143-prompt-eval-injection) | [로컬 모델 골라 쓰기 2강 · 고르기만 하는 decision 모델](../185-decision-models) |

<!-- /curriculum:top -->

> 출력은 2026-12-23에 Mac(M1 Max)의 Ollama 0.40.25, `qwen3.5:2b`, 파이썬 `ollama` 0.6.5로 실제로 받은 결과예요. 영수증 세 장은 수업용으로 그린 그림이에요.

## 학습 목표

- 넣는 것과 받는 것으로 모델 종류를 나눠요.
- `ollama show`의 `Capabilities`에서 사진을 받는지 확인해요.
- 터미널에서 사진 경로와 질문을 함께 넣어요.
- `images`와 `format`으로 영수증을 정해진 모양의 값으로 받아요.
- 품목 금액을 코드로 더해 합계와 견주고, 다르면 사람에게 넘겨요.
- 부탁 글을 고친 뒤 가진 사진 전부로 다시 확인해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `ollama run`, `ollama show` | 로컬 LLM 시작하기 1강, 2강 |
| `num_ctx`와 메모리 | 로컬 LLM 시작하기 3강 |
| 파이썬에서 모델 부르기, `llm-cafe` 폴더 | LLM API와 프롬프팅 2강 |
| Pydantic 스키마를 `format`에 넣기 | LLM API와 프롬프팅 5강 |

모델 파일이 약 3.1GB라 미리 받아 두면 좋아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 사진을 못 보는 모델과 보는 모델, 넣는 것과 받는 것 |
| 2 · 모델 종류 | 6~8 | 여섯 종류, `Capabilities` 읽기, 임베딩 모델의 답 |
| 3 · 터미널에서 사진 묻기 | 9~10 | 모델 받기, 경로를 적는 법, `Added image` |
| 4 · 파이썬으로 영수증 읽기 | 11~15 | 받을 모양, `images`, 실행, 합계 검산, 틀린 영수증 |
| 5 · 오류와 함정 | 16~18 | 틀린 파일 이름, 이름과 수량, 진짜 사진 |
| 6 · 실제 상황 | 19~21 | 영수증 정리, 비슷한 문의 찾기, 통화 녹음 |
| 정리 | 22~24 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart LR
    P["사진 + 부탁"] --> M["사진을 받는<br/>모델"] --> V["정해진<br/>모양의 값"] --> C["코드로 검산"]:::hot
    C -->|"같음"| S["저장"]
    C -->|"다름"| H["사람이 확인"]
```

- **멀티모달** 모델은 글, 사진, 소리 가운데 둘 이상을 함께 받는 모델이에요.
- **Capabilities**는 모델이 할 수 있는 일을 적은 칸이에요. 사진을 받으면 `vision`이 있어요.
- **임베딩** 모델은 답 대신 글의 뜻을 나타내는 숫자 묶음을 돌려줘요. 비슷한 글을 찾을 때 써요.
- **검산**은 모델이 읽은 값끼리 앞뒤가 맞는지 코드로 확인하는 일이에요.

종류는 이렇게 나눠요. 크기는 2026-12-23에 Ollama 라이브러리에서 읽었고, 컴퓨터와 압축에 따라 달라요. 이름은 자주 바뀌니 종류를 기억해요.

| 종류 | 넣는 것 | 하는 일 | 예 |
| --- | --- | --- | --- |
| 글 생성 | 글 | 답, 요약, 고쳐 쓰기 | [granite4.2:3b](https://ollama.com/library/granite4.2) 2.2GB |
| 글과 사진 | 글, 사진 | 사진을 보고 답하기 | [qwen3.5:2b](https://ollama.com/library/qwen3.5) 2.7~3.1GB |
| 글, 사진, 소리 | 글, 사진, 소리 | 녹음까지 듣고 답하기 | [gemma4:e2b](https://ollama.com/library/gemma4) 4.3~7.5GB |
| 문서 읽기(OCR) | 사진 | 사진 속 글자 옮기기 | [glm-ocr](https://ollama.com/library/glm-ocr) 1.8~2.7GB |
| 임베딩 | 글 | 비슷한 글 찾기 | [embeddinggemma-2](https://ollama.com/library/embeddinggemma-2) 0.3~1.5GB |
| decision | 글, 사진 | 정해 둔 답에서 고르기 | [d3:2b](https://ollama.com/library/d3) 3.1~3.2GB |

이미지와 영상을 만드는 모델, 목소리를 만드는 모델은 이 과목에서 다루지 않아요.

## 실습

LLM API와 프롬프팅 2강에서 만든 `llm-cafe` 폴더에서 이어서 해요. [receipt.py](./src/receipt.py)와 [names.py](./src/names.py)를 이 폴더에 두고, 그림 세 장은 `img` 폴더를 만들어 넣어요.

- [receipt_cafe.png](./src/img/receipt_cafe.png): 합계가 맞는 영수증. 날짜가 없어요.
- [receipt_refund.png](./src/img/receipt_refund.png): 원두 200g을 환불한 영수증
- [receipt_wrong.png](./src/img/receipt_wrong.png): 합계가 틀리게 찍힌 영수증

### 1. 쓰던 모델에 사진 주기

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M './img/receipt_cafe.png 합계가 얼마예요?'
```

첫 문장만 옮겼어요. 뒤로 메뉴와 가격을 글로 알려 달라는 말이 이어졌어요.

```
죄송하지만, 파일 `./img/receipt_cafe.png`에 대한 내용을 직접 확인하거나 접근할 수 없습니다.
```

글만 받는 모델이라 경로를 글자로 읽었어요. 무엇을 받는 모델인지 확인해요.

```bash
ollama show qwen3:4b-instruct-2507-q4_K_M
```

`Capabilities`에 `completion`은 있고 `vision`은 없어요.

### 2. 사진을 받는 모델 고르기

```bash
ollama pull qwen3.5:2b
```

```bash
ollama show qwen3.5:2b
```

```
  Capabilities
    completion
    vision
    thinking
        levels     false, true
        default    true
    tools
```

`vision`이 있어요. `thinking`의 `default`가 `true`라서 그냥 부르면 답하기 전에 생각 글을 써요. 값을 옮기는 일에는 필요 없으니 끄고 써요.

### 3. 터미널에서 사진 묻기

사진 경로를 질문과 같은 따옴표 안에 적어요. 지금 폴더에서 시작하는 경로에는 `./`를 붙여요.

```bash
ollama run qwen3.5:2b --think=false './img/receipt_cafe.png 합계가 얼마예요? 한 문장으로 답해 주세요.'
```

```
Added image './img/receipt_cafe.png'
합계는 14,000원입니다.
```

`Added image` 줄이 나와야 사진이 들어간 거예요.

### 4. 받을 모양 적기

여러 장을 표로 옮기려면 값이 늘 같은 모양으로 와야 해요. `receipt.py`는 받을 값을 클래스로 적었어요.

```python
class Item(BaseModel):
    name: str
    qty: int
    amount: int


class Receipt(BaseModel):
    store: str
    date: str
    items: list[Item]
    total: int
```

금액을 `int`로 적어서 바로 더할 수 있어요.

### 5. 사진을 넣어 부르기

```python
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "user", "content": PROMPT, "images": [path]},
        ],
        format=Receipt.model_json_schema(),
        think=False,
        options={"temperature": 0, "num_ctx": 4096},
    )
```

앞 과목에서 쓰던 모양에 `images`가 늘었어요. 값은 사진 경로를 담은 리스트예요. `think=False`는 터미널의 `--think=false`와 같아요.

```bash
uv run receipt.py img/receipt_cafe.png
```

```
우리 카페 날짜 없음
  아메리카노 2 2개 9,000원
  라떼 1 1개 5,000원
적힌 합계 14,000원, 더한 합계 14,000원
맞아요
```

이 영수증에는 날짜가 없어요. 모델은 `date`를 빈 글자로 돌려줬고, `날짜 없음`은 우리 코드가 찍은 말이에요. 이번에는 지어내지 않았지만 다른 사진에서도 그런지는 확인해야 해요.

### 6. 합계를 코드로 다시 더하기

```python
def check(receipt):
    """품목 금액을 코드로 더해 합계와 견줘요"""
    added = sum(item.amount for item in receipt.items)
    return added == receipt.total, added
```

합계가 틀리게 찍힌 영수증을 넣어 봐요.

```bash
uv run receipt.py img/receipt_wrong.png
```

```
우리 카페 2026-12-19 14:20
  아메리카노 2 2개 9,000원
  치즈케이크 1 1개 6,500원
적힌 합계 16,500원, 더한 합계 15,500원
사람이 다시 봐요
```

모델은 적힌 글자를 그대로 옮겼고, 틀린 것은 영수증이에요. 두 값이 다를 때 모델이 잘못 읽었는지 영수증이 틀렸는지 코드는 몰라요. 그래서 사람에게 넘겨요. 할인이나 배달비가 따로 적힌 영수증이라면 그 줄도 셈에 넣어야 해요.

### 7. 이름에 붙은 수량 고치기

앞의 출력을 보면 이름이 `아메리카노 2`예요. 수량이 이름에도 붙었어요. 부탁 글에 예시를 하나 더하고 다시 읽어요.

```python
HINT = ' name에는 수량을 빼고 품목 이름만 적어요. 예: "카푸치노 3"은 name이 카푸치노, qty가 3이에요.'
```

```bash
uv run names.py
```

```
고치기 전
  아메리카노 2 / 2개
  라떼 1 / 1개
  원두 200g 1 / 1개
예시를 넣은 뒤
  아메리카노 / 2개
  라떼 / 1개
  원두 / 200개
```

두 줄은 고쳐졌는데 원두 200g이 200개가 됐어요. 금액은 그대로라 6번의 검산은 통과해요. 고친 뒤에는 고치려던 사진만 보지 말고 가진 사진 전부로 다시 확인해요.

같은 일을 열일곱 번 시켰더니 열여섯 번은 200개였고, 한 번은 이름이 `원두 200g1`에 수량이 1개였어요. `temperature`가 0이어도 답이 늘 같지는 않아요.

### 8. 파일 이름 틀려 보기

```bash
ollama run qwen3.5:2b --think=false './img/receipt_cafee.png 합계가 얼마예요? 한 문장으로 답해 주세요.'
```

```
이미지의 내용을 확인할 수 없기 때문에 정확한 합계 금액을 알려드리기가 어렵습니다.
```

파일이 없다는 오류가 나오지 않아요. 대신 `Added image` 줄이 없어요. 파이썬에서 같은 실수를 하면 `File img/receipt_cafee.png does not exist`가 나오면서 멈춰요.

### 9. 내 일에 맞는 종류 고르기

맡기고 싶은 일 하나를 골라 네 가지를 적어 보세요.

| 따져 볼 것 | 영수증 정리의 예 |
| --- | --- |
| 넣는 것 | 휴대폰으로 찍은 영수증 |
| 받을 것 | 가게, 날짜, 품목, 합계 |
| 틀리면 | 장부 금액이 어긋나요 |
| 확인하는 법 | 품목을 더해 합계와 견줘요 |

진짜 영수증은 구겨지고 흐려요. 쓰기 전에 실제 사진 20장쯤을 사람이 옮겨 적고 모델이 읽은 값과 견줘요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama pull qwen3.5:2b` | 글과 사진을 받는 모델을 받아요 |
| `ollama show qwen3.5:2b` | `Capabilities`에서 `vision`을 확인해요 |
| `ollama run qwen3.5:2b --think=false './img/receipt_cafe.png 합계가 얼마예요?'` | 터미널에서 사진을 묻고 생각 글은 꺼요 |
| `uv run receipt.py img/receipt_cafe.png` | 영수증을 읽고 합계를 검산해요 |
| `{"role": "user", "content": PROMPT, "images": [path]}` | 파이썬에서 사진을 넣어요 |
| `Receipt.model_json_schema()` | `format`에 넣을 모양을 만들어요 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| 이미지를 확인할 수 없다고 답해요 | 글만 받는 모델이거나 경로가 틀렸어요 | `vision`이 있는지, `Added image`가 나왔는지 봐요 |
| `File … does not exist` | 파이썬에 넘긴 경로에 파일이 없어요 | `ls img`로 이름을 확인해요 |
| 숫자가 줄줄이 나와요 | 임베딩 모델에 말을 걸었어요 | `Capabilities`에 `completion`이 있는 모델을 써요 |
| 답이 한참 뒤에 나와요 | 생각 글이 켜져 있어요 | `think=False`로 꺼요 |
| `사람이 다시 봐요` | 읽은 값이나 영수증이 틀렸어요 | 사진과 품목을 견줘요 |
| `model 'qwen3.5:2b' not found` | 모델을 받지 않았어요 | `ollama pull qwen3.5:2b` |

## 강사용

<details>
<summary>출력 다시 받기와 확인한 범위</summary>

```bash
python3 tools/gen_responses.py
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides model-types-slides.html
node ../tools/export.js slides model-types-slides.pdf
```

- 직접 돌린 모델은 `qwen3:4b-instruct-2507-q4_K_M`, `qwen3.5:2b`, `qwen3-embedding:0.6b`, `d3:2b`예요. 표의 나머지 모델은 라이브러리 페이지만 읽었어요.
- `qwen3.5:2b`는 이 Mac에서 `mxfp8` 압축으로 받아졌고 `ollama ls`에 3.1GB로 나왔어요.
- 영수증 그림 세 장에서 금액은 모두 맞게 읽었어요. 실제 사진, 손글씨, 구겨진 영수증으로는 재지 않았어요.
- 7번에서 Pydantic `Field(description="수량을 뺀 품목 이름")`만 더해 봤을 때는 세 장 모두 결과가 그대로였어요.
- 틀린 합계 영수증은 `tools/draw.js`로, 나머지 두 장은 `scope/180-187-local-llm-trial/draw.py`로 그렸어요.
- 소리를 받는 모델과 OCR 모델은 돌려 보지 않았어요. Windows에서도 돌려 보지 않았어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LLM API와 프롬프팅 6강 · 프롬프트 평가와 인젝션](../143-prompt-eval-injection) · [커리큘럼](../README.md) · [다음: 로컬 모델 골라 쓰기 2강 · 고르기만 하는 decision 모델 →](../185-decision-models)

<!-- /curriculum:nav -->
