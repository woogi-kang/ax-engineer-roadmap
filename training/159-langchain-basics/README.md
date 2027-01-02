# LangChain과 LangGraph 2강 · LangChain 기초

> LLM API와 프롬프팅 과목에서 `ollama.chat()`으로 만든 상품 소개, 리뷰 분류, 주문 읽기를 LangChain으로 옮겨요. 다른 회사의 모델로 바꿔도 메시지와 프롬프트 코드는 고치지 않게 만들고, 마지막에는 모델 이름을 환경 변수로 받아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/159-langchain-basics/langchain-basics-slides.html) · [PDF 받기](https://axroadmap.com/decks/159-langchain-basics/langchain-basics-slides.pdf) | [LangChain과 LangGraph 1강 · 왜 프레임워크인가](../158-why-framework) | [LangChain과 LangGraph 3강 · LangChain으로 RAG](../160-langchain-rag) |

<!-- /curriculum:top -->

> 모델의 답은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0으로 받았어요(CPU 4개인 리눅스 서버, 2027-01-02). 같은 모델이라도 컴퓨터와 버전에 따라 답이 조금 달라요.

## 학습 목표

- `init_chat_model("제공사:모델")`로 모델을 만들고, 다른 회사 모델로 바꿀 때 고칠 곳(모델 이름, 패키지와 API 키, 그 회사가 받지 않는 설정)을 설명해요.
- `SystemMessage`와 `HumanMessage`로 질문하고, `AIMessage`에서 답과 토큰 수를 꺼내요.
- `stream()`으로 답을 조각으로 나눠 받고, 조각을 더해 답 하나로 만들어요.
- `ChatPromptTemplate`에 변수를 넣고, `prompt | model`과 `batch()`로 리뷰 여러 개를 보내요.
- `with_structured_output()`으로 Pydantic 객체를 받고, 검사를 통과한 답에서 더 확인할 것을 정해요.

## 시작하기 전에

| 이번에 이어서 쓰는 것 | 배운 강의 |
| --- | --- |
| `ollama.chat()`, 응답의 글과 토큰 수 | [LLM API와 프롬프팅 2강](../139-llm-first-call) |
| `system`, `user`, `assistant` 메시지 | [LLM API와 프롬프팅 3강](../140-llm-conversation) |
| 역할, 지시, 자료, 출력 형식으로 나눈 프롬프트 | [LLM API와 프롬프팅 4강](../141-prompt-four-parts) |
| Pydantic 모델과 `format=스키마` | [LLM API와 프롬프팅 5강](../142-structured-output) |
| `init_chat_model`과 메시지 종류 | [1강](../158-why-framework) |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | `ollama.chat`으로 쓴 코드와 비교하기, 프롬프트에 값을 넣고 답을 받기까지의 순서 |
| 2 · 모델과 메시지 | 5~7 | `AIMessage`로 받은 답, `SystemMessage`와 `HumanMessage`, 어느 회사 모델에서나 같은 이름으로 읽는 토큰 수 |
| 3 · 스트리밍 | 8~9 | `stream()`으로 받은 13조각, 조각을 더해 답 하나로 만들기 |
| 4 · 프롬프트 템플릿 | 10~13 | 변수가 있는 프롬프트, 값을 넣어 만든 메시지, `prompt \| model`, `batch()`로 리뷰 세 개 보내기 |
| 5 · 구조화 출력 | 14~16 | `Order` 객체로 받기, LLM API와 프롬프팅 5강 코드와 비교하기, 30개를 주문했는데 26개로 읽은 답 |
| 6 · 비교와 오류 | 17~20 | 코드 비교표, 변수 이름을 틀렸을 때, 템플릿에 JSON 예시를 넣었을 때, 다른 회사 패키지가 없을 때 |
| 7 · 실제 상황 | 21~22 | 모델 이름을 환경 변수로 받기, 함께 쓰는 템플릿의 변수 확인하기 |
| 정리 | 23~25 | 막힐 때 보는 표, 상황별 정리, 한 장 요약 |

## 핵심 개념

### 모델을 바꿀 때마다 고치는 호출 코드 (3쪽)

쇼핑몰 "우리 문구"에서는 리뷰를 분류하는 프로그램과 주문을 읽는 프로그램을 `ollama` 패키지로 만들었어요. 개발할 때는 내 컴퓨터의 Ollama로 충분했지만, 운영 서버에서는 다른 회사가 API로 제공하는 더 큰 모델을 쓰기로 했어요. Ollama, OpenAI, Anthropic처럼 모델을 호출하게 해 주는 쪽을 제공사(provider)라고 해요.

제공사마다 요청을 보내는 함수와 응답의 모양이 달라요. 출력 토큰 수만 해도 Ollama의 응답에는 `eval_count`로, OpenAI Chat Completions API의 응답에는 `completion_tokens`로 들어 있어요. 그래서 제공사를 바꾸려면 모델을 호출하고, 답을 읽고, 비용을 계산하는 코드를 두 프로그램에서 모두 고쳐야 해요.

### 배우는 내용 (4쪽)

LangChain은 여러 제공사의 모델을 같은 함수와 메시지 객체로 쓰게 해 주는 파이썬 라이브러리예요. 이번에는 프롬프트 템플릿에 리뷰를 넣어 모델에 보내고, 세 가지 방법으로 답을 받아 봐요.

```mermaid
flowchart TB
    V["{#quot;review#quot;: …}"] --> T["ChatPromptTemplate<br/>변수를 채워<br/>메시지 만들기"]
    T --> M["init_chat_model<br/>로 만든 모델"]:::hot
    M -->|"invoke"| A["AIMessage<br/>답 하나"]
    M -->|"stream"| C["AIMessageChunk<br/>여러 조각"]
    M -->|"with_structured_output"| O["Order 객체"]
```

제공사를 바꿀 때는 색이 칠해진 모델 부분을 고치고, 메시지와 템플릿, 답을 받는 코드는 그대로 써요.

### 필요한 이유 (7, 17쪽)

`ollama` 패키지로 쓴 코드와 LangChain으로 쓴 코드를 하는 일끼리 짝지었어요.

| 하는 일 | `ollama` 패키지 | LangChain |
| --- | --- | --- |
| 질문하기 | `ollama.chat(model="…", messages=[…])` | `init_chat_model("ollama:…").invoke([…])` |
| 답 꺼내기 | `response.message.content` | `reply.content` |
| 토큰 수 세기 | `prompt_eval_count`, `eval_count` | `reply.usage_metadata` |
| 나눠 받기 | `stream=True` | `model.stream(…)` |
| 프롬프트에 값 넣기 | f-string을 쓴 함수 | `ChatPromptTemplate` |
| 객체로 받기 | `format=`으로 받고 `model_validate_json()`으로 검사 | `model.with_structured_output(Order)` |

`ollama` 패키지로 쓴 코드는 Ollama에서만 실행돼요. LangChain으로 쓰면 제공사를 바꿀 때 모델을 만드는 줄을 고치고 나머지는 그대로 써요. 대신 코드가 눈에 띄게 짧아지지는 않아서, 모델을 바꿀 계획이 없다면 옮겨서 얻는 이득이 적어요.

### 모델을 만들고 메시지 보내기 (5~7쪽)

`init_chat_model()`에는 `"제공사:모델 이름"`을 적고, `temperature`와 `seed`처럼 호출할 때마다 같은 설정을 함께 넘겨요. 답은 `AIMessage` 객체로 와서, 글은 `content`에서, 토큰 수는 `usage_metadata`에서 꺼내요.

`usage_metadata`에 든 `input_tokens`, `output_tokens`, `total_tokens`는 제공사가 달라도 이름이 같아요. 비용을 계산할 때 여기서 토큰 수를 읽으면 제공사를 바꿔도 그 코드를 고치지 않아도 돼요. 제공사가 보낸 원래 이름을 보고 싶으면 `response_metadata`를 출력해요.

### 답을 나눠 받기 (8~9쪽)

`invoke()`로 호출하면 답이 모두 만들어질 때까지 기다려야 해요. 채팅 화면처럼 답을 조금씩 보여 주고 싶을 때는 `stream()`을 써서, 만들어진 만큼 조각(chunk)으로 바로 받아요. 상품 세 개를 적어 달라고 했더니 글이 있는 조각 11개가 오고, 이어서 빈 조각 2개가 왔어요. 빈 조각에는 답이 끝났다는 정보와 토큰 수가 들어 있어요.

조각은 `AIMessageChunk` 객체라서 `+`로 더하면 글이 이어지고 토큰 수도 남아요. 반복문이 끝난 뒤의 `chunk`에는 마지막 조각만 들어 있으니, 답을 저장하려면 받을 때마다 더해 둬요.

### 프롬프트를 템플릿으로 만들기 (10~13쪽)

`ChatPromptTemplate`에는 `{review}`처럼 나중에 채울 변수를 넣어 메시지를 적어 둬요. `prompt.invoke({"review": "…"})`로 값을 넣으면 모델에 보낼 메시지가 나와요. 이때는 아직 모델을 호출하지 않으니, 메시지를 먼저 출력해서 값이 제대로 들어갔는지 확인해도 돼요.

`prompt | model`로 이으면 템플릿을 채우는 일과 모델에 보내는 일을 차례로 실행해요. 이렇게 이은 것을 체인(chain)이라고 하고, 모델처럼 `invoke`, `stream`, `batch`로 호출해요. 리뷰가 여러 개면 `batch()`에 목록으로 넘겨요. 스레드 여러 개로 동시에 보내고, 답은 입력한 순서대로 반환해요. 다만 Ollama가 실제로 몇 개를 함께 처리하는지는 서버 설정과 메모리에 따라 달라요.

코드를 LangChain으로 옮겼다고 분류가 더 정확해지지는 않아요. 리뷰 세 개를 보냈더니 두 개를 잘못 분류했어요. 프롬프트를 고쳤을 때 나아졌는지는 [LLM API와 프롬프팅 6강](../143-prompt-eval-injection)처럼 정답을 적어 둔 리뷰로 확인해요.

### 답을 객체로 받기 (14~16쪽)

`model.with_structured_output(Order)`를 쓰면 스키마를 모델에 보내고, 받은 JSON을 검사하고, `Order` 객체로 바꾸는 일을 호출 한 번으로 끝내요. 검사에 실패하면 예외가 나요. 이때 다시 질문하는 코드는 직접 써야 해요.

예외 이름은 제공사마다 달라요. Ollama 모델에서는 LangChain의 `OutputParserException`이, OpenAI 모델에서는 Pydantic의 `ValidationError`가 나요. 그래서 `except ValidationError`만 적은 코드를 Ollama로 옮기면 예외를 잡지 못하고 멈춰요.

검사를 통과한 주문도 고객의 말과 다를 수 있어요. "스프링노트 서른 개 주세요."를 넣었더니 1개짜리 항목이 26번 들어간 주문이 나왔어요. 항목마다 수량이 1~20개인지만 검사하고 항목 수는 제한하지 않아서, 4개가 모자란 주문인데도 오류가 나지 않았어요.

### 다른 회사 모델로 바꾸기 (20~21쪽)

1. `"ollama:…"`를 `"anthropic:모델 이름"`이나 `"openai:모델 이름"`으로 바꿔요.
2. `uv add langchain-anthropic`이나 `uv add langchain-openai`로 제공사 패키지를 설치하고, API 키를 환경 변수로 줘요.
3. 그 제공사가 받지 않는 설정을 모델 줄에서 빼요. 이 강의의 `seed=7`을 남기면 Anthropic 모델은 호출할 때 `TypeError`로 멈춰요. OpenAI는 GPT-6 모델에서 추론(답하기 전에 생각하는 단계)을 켜면 `temperature`를 빼라고 안내해요(2026-12-22 확인).

모델 이름을 환경 변수로 받으면 코드를 고치지 않고 모델을 바꿔요. 다만 제공사마다 받는 설정이 다르니, 모델을 만드는 줄에는 어느 제공사나 받는 설정만 남겨요.

### 실무에서 쓰는 방식 (21~22쪽)

| 연습 코드 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 답이 올 때까지 기다리기 | 제한 시간을 정해요 | Ollama가 응답하지 않으면 프로그램도 끝없이 기다려요 | `chat_basics.py`의 모델 줄에 `client_kwargs={"timeout": 0.01}`을 넣고 `httpx.ReadTimeout`이 나는지 보기 |
| 요청을 한 번만 보내기 | 실패하면 몇 번까지 다시 보낼지 정해요 | 서버가 잠깐 바빴을 뿐인데 작업이 실패해요 | [LLM API와 프롬프팅 7강](../232-llm-call-failures)의 재시도 실습 |
| 리뷰를 `batch()`로 한꺼번에 보내기 | 한 번에 몇 개까지 보낼지 정해요 | 리뷰가 많으면 요청 한도를 넘어 429 오류를 받아요 | `template.py`의 `batch()`에 `config={"max_concurrency": 2}` 넣어 보기 |
| `batch()`의 답만 받기 | 실패한 리뷰는 답 대신 예외로 받아 따로 모아요 | 리뷰 하나가 실패하면 나머지 답도 받지 못해요 | `template.py`의 `batch()`에 `return_exceptions=True` 넣어 보기 |
| `Order` 객체만 받기 | 원래 응답도 함께 받아 답이 잘렸는지 확인해요 | 상품이 빠진 주문이 오류 없이 통과하기도 해요 | 실습 4의 `include_raw=True` 써 보기 |

- **재시도 기본값**: [LangChain 문서](https://docs.langchain.com/oss/python/langchain/models)에 따르면 `ChatOpenAI`와 `ChatAnthropic`은 기본으로 두 번까지 다시 보내고, `ChatOllama`는 다시 보내지 않아요. 여기에 직접 만든 재시도를 겹치면 요청이 몇 배로 늘어요.
- **제한 시간**: [`ChatOllama`](https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama)에는 `timeout` 설정이 없어요. 그래서 안에서 쓰는 HTTP 라이브러리 httpx에 `client_kwargs={"timeout": 30}`으로 넘겨요. 다른 제공사의 모델에는 `timeout=30`을 바로 적어요. 30초는 예로 든 값이고, 모델을 처음 메모리에 올리는 시간보다 길게 잡아야 해요.

요청을 나눠 보내는 속도와 고객별 한도는 [LLM API와 프롬프팅 7강](../232-llm-call-failures)에서, 비용 기록은 [LLM 운영 1강](../170-llm-cost)에서 다뤄요.

### 장단점 (17쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 제공사 패키지를 바로 쓰기 | 보낸 요청과 받은 응답을 그대로 볼 수 있고, 새로 나온 기능도 바로 써요 | 제공사를 바꾸면 모델을 호출하는 코드와 답을 읽는 코드를 모두 고쳐야 해요 |
| LangChain으로 쓰기 | 메시지와 템플릿, 토큰 수를 읽는 코드를 고치지 않고 모델을 바꿔요 | 설치해서 버전을 맞출 패키지가 늘고, 모델 설정과 예외 이름은 여전히 제공사마다 달라요 |

### 선택 기준

- 개발과 운영에서 다른 모델을 쓰거나 여러 제공사의 답을 비교하면 LangChain이 편해요. 다음 강의의 RAG와 4강의 에이전트도 같은 모델 객체를 이어서 써요.
- 제공사 하나만 쓰고 호출하는 곳이 한두 군데라면 제공사 패키지로 충분해요.
- 제공사가 새로 낸 기능을 나온 날부터 써야 하면, 그 호출만 제공사 패키지로 작성해요.

## 실습

1강의 `llm-shop` 폴더에서 이어서 해요. 폴더가 없으면 `uv init --no-package llm-shop`으로 만들고, 그 안에서 `uv add "langchain==1.7.0" "langchain-ollama==1.2.0"`을 실행해요.

[src](./src)를 받아 압축을 풀고, 안에 있는 파이썬 파일 네 개를 `pyproject.toml`이 있는 `llm-shop` 폴더로 옮겨요. `src` 폴더째 넣으면 아래 명령이 파일을 찾지 못해요.

### 1. 모델과 메시지 (5~7쪽)

[chat_basics.py](./src/chat_basics.py)에서는 답변 규칙과 질문을 메시지 두 개로 나눠 보내요.

```python
model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

reply = model.invoke([
    SystemMessage("당신은 '우리 문구'의 주문 도우미예요. 해요체로 한 문장만 답해요."),
    HumanMessage("스프링노트를 소개해 주세요."),
])
```

```bash
uv run chat_basics.py
```

```
종류: AIMessage
답: 스프링노트는 편안한 노트북을 통해 아이디어를 기록하고 공유할 수 있는 플랫폼이에요.
토큰: {'input_tokens': 54, 'output_tokens': 37, 'total_tokens': 91}
```

해요체 한 문장이라는 규칙은 지켰지만, 공책을 온라인 서비스처럼 소개했어요. 질문에 상품 정보가 없으니 모델이 이름만 보고 지어낸 답이에요. 고객에게 보여 줄 소개 글이라면 상품 설명도 메시지에 넣어요.

`temperature=0`과 `seed=7`을 줘도 답이 늘 같지는 않아요. 같은 질문을 한 번 더 보냈을 때는 출력 토큰이 39개였어요.

### 2. 스트리밍 (8~9쪽)

[stream.py](./src/stream.py)에서는 `for` 문으로 조각을 받는 대로 출력해요. `uv run stream.py`로 실행해요.

```python
for chunk in model.stream("형광펜, 스프링노트, 볼펜을 쉼표로 이어 한 줄로 적어 주세요."):
    print(repr(chunk.content), end=" ", flush=True)
```

```
'형' '광' '펜' ',' ' 스프' '링' '노' '트' ',' ' 볼' '펜' '' ''
```

`print()`는 줄이 끝날 때까지 글자를 모아 두기도 해요. 여기서는 `end=" "`로 줄을 바꾸지 않으니 `flush=True`를 넣어야 받은 조각이 바로 화면에 나와요.

### 3. 프롬프트 템플릿과 batch (10~13쪽)

[template.py](./src/template.py)는 LLM API와 프롬프팅 4강의 리뷰 분류 프롬프트를 템플릿으로 바꾼 코드예요. 그때 `[역할]`에 적었던 문장은 `system` 메시지로 옮겼어요.

```python
prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 쇼핑몰 관리자를 돕는 리뷰 정리 담당이에요."),
    ("human", """[지시]
...
<review>
{review}
</review>
..."""),
])

chain = prompt | model
replies = chain.batch([{"review": r} for r in reviews])
```

```bash
uv run template.py
```

```
채운 템플릿: ['system', 'human']
스프링노트는 튼튼한데 배송이 너무 느려요. → 분류: 나쁨
주문하고 일주일을 기다렸어요. → 분류: 섞임
상담원이 친절해요! → 분류: 좋음
```

첫 리뷰는 좋은 점과 나쁜 점이 함께 있으니 섞임, 둘째는 나쁨이어야 해요. 두 답이 뒤바뀐 것처럼 보이지만 `batch()`는 입력한 순서를 지켜요. LLM API와 프롬프팅 4강에서 예시 없는 프롬프트로 하나씩 보냈을 때도 모델은 이 두 리뷰를 나쁨과 섞임으로 잘못 분류했어요. 그때 예시를 넣자 첫 리뷰는 섞임으로 고쳐졌지만 둘째는 여전히 섞임이었어요. 프롬프트를 고친 다음에는 6강처럼 평가해서 다른 리뷰까지 나아졌는지 확인해요.

### 4. 구조화 출력 (14~16쪽)

[structured.py](./src/structured.py)에는 LLM API와 프롬프팅 5강의 주문 읽기를 옮겼어요. `uv run structured.py`로 실행해요.

```python
reader = model.with_structured_output(Order)
order = reader.invoke("스프링노트 두 개랑 볼펜 하나요. 스프링노트는 줄 없는 걸로요.")
```

```
Order items=[Item(product='스프링노트', qty=2, option='줄 없는'), Item(product='볼펜', qty=1, option='')]
- 스프링노트 2 줄 없는
- 볼펜 1
```

`order`가 `Order` 객체라서 `order.items[0].qty`처럼 점으로 이어 값을 꺼내요. 형식이 틀렸을 때 한 번 더 질문하는 함수를 `structured.py` 맨 아래에 붙여 보세요. 제공사를 바꿔도 되게 두 예외를 함께 적었어요.

```python
from langchain_core.exceptions import OutputParserException
from pydantic import ValidationError


def read_order(text: str, tries: int = 2) -> Order | None:
    question = text
    for attempt in range(1, tries + 1):
        try:
            return reader.invoke(question)
        except (OutputParserException, ValidationError) as error:
            print(f"[{attempt}번째 답이 형식에 맞지 않아요]")
            question = f"{text}\n\n형식이 틀렸어요. 다시 답해 주세요: {error}"
    return None


order = read_order("스프링노트 서른 개 주세요.")
if order:
    print(len(order.items), sum(item.qty for item in order.items))
```

실행해 보니 오류 없이 `qty=1`인 스프링노트 항목이 26개 왔어요. Ollama는 스키마를 벗어나는 값을 쓰지 못하게 하니, 모델이 `30` 대신 1개짜리 항목을 되풀이한 거예요. 형식 검사로는 이런 주문을 걸러 내지 못하니, 읽은 주문을 고객에게 보여 주고 확인받거나 큰 수량은 상담원에게 넘겨요.

길이 제한에 걸려 잘린 답도 검사를 통과하곤 해요. LangChain이 닫히지 않은 JSON의 괄호를 닫은 다음 검사하기 때문이에요. 첫 상품까지만 온 답을 넣은 아래 코드를 `structured.py`에 이어 붙이면 오류 없이 볼펜이 빠진 주문이 나와요.

```python
from langchain_core.output_parsers import PydanticOutputParser

cut = '{"items": [{"product": "스프링노트", "qty": 2, "option": ""},'
print(PydanticOutputParser(pydantic_object=Order).parse(cut))
```

```
items=[Item(product='스프링노트', qty=2, option='')]
```

어디에서 잘렸는지에 따라 오류가 나기도 해요. 모델 줄에 `num_predict=25`를 넣어 답을 25토큰에서 잘랐더니 수량이 빠져서 `items.0.qty`에 `Field required` 오류가 났어요.

검사 결과만으로는 잘린 답인지 알 수 없으니 원래 응답도 함께 받아요. `reader`를 `model.with_structured_output(Order, include_raw=True)`로 만들고 `result = reader.invoke(…)`로 받으면 `raw`, `parsed`, `parsing_error`가 든 딕셔너리가 와요. `result["raw"].response_metadata["done_reason"]`이 `length`이면 잘린 답이니 `parsed`에 주문이 있어도 쓰지 않아요.

### 5. 모델 이름을 환경 변수로 받기 (21쪽)

새 파일 `pick_model.py`를 만들어요. 환경 변수는 프로그램 밖에서 넘겨주는 값이에요.

```python
import os
from langchain.chat_models import init_chat_model

model = init_chat_model(os.environ["LLM_MODEL"])
print(type(model).__name__, model.model)
```

macOS, Linux, Windows의 Git Bash에서는 명령 앞에 값을 적어요.

```bash
LLM_MODEL=ollama:qwen3:4b-instruct-2507-q4_K_M uv run pick_model.py
```

```
ChatOllama qwen3:4b-instruct-2507-q4_K_M
```

PowerShell에서는 값을 먼저 넣고 실행해요. 창을 닫을 때까지 값이 남아요.

```powershell
$env:LLM_MODEL="ollama:qwen3:4b-instruct-2507-q4_K_M"
uv run pick_model.py
```

값을 넣지 않으면 `KeyError: 'LLM_MODEL'`로 멈춰요. 다른 제공사의 모델을 넣을 때는 공식 문서에서 이름을 먼저 확인해요. 오래된 모델은 종료되기도 해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `init_chat_model("ollama:모델", temperature=0, seed=7)` | 모델 객체 만들기 |
| `SystemMessage(…)`, `HumanMessage(…)` | 답변 규칙과 질문을 메시지로 만들기 |
| `model.invoke(메시지 목록 또는 문자열)` | 질문하고 `AIMessage` 받기 |
| `reply.content`, `reply.usage_metadata` | 답과 토큰 수 꺼내기 |
| `model.stream(…)` | 답을 조각으로 나눠 받기 |
| `ChatPromptTemplate.from_messages([...])` | 변수가 있는 프롬프트 만들기 |
| `prompt.invoke({"변수": "값"})`, `prompt.input_variables` | 변수에 값 넣기, 변수 이름 확인하기 |
| `prompt \| model`, `chain.batch([...])` | 템플릿과 모델 잇기, 입력 여러 개 보내기 |
| `model.with_structured_output(Order)` | 검사한 Pydantic 객체로 받기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `KeyError: "Input to ChatPromptTemplate is missing variables {'review'}.  Expected: ['review'] Received: ['text']…` | 템플릿의 변수 이름과 넘긴 딕셔너리의 키가 달라요 | `{review}`에 맞춰 `{"review": …}`로 넘겨요 |
| `missing variables`에 `'"분류"'`처럼 따옴표가 붙은 이름이 나와요 | 프롬프트에 적은 JSON 예시의 중괄호를 변수로 읽었어요 | 글자로 쓸 중괄호는 `{{ }}`로 두 번 적어요 |
| `KeyError: 'LLM_MODEL'` | 환경 변수를 넣지 않고 `pick_model.py`를 실행했어요 | 실습 5처럼 값을 넣고 실행해요 |
| `stream()`을 썼는데 답이 한꺼번에 나와요 | 파이썬이 줄이 끝날 때까지 출력을 모아 뒀어요 | `print(…, end=" ", flush=True)`로 바꿔요 |
| `OutputParserException: Failed to parse Order from completion …` | 답이 `Order`의 조건에 맞지 않아요. OpenAI 모델에서는 `ValidationError`로 나와요 | 두 예외를 함께 잡아 다시 질문하고(실습 4), 그래도 안 되면 사람에게 넘겨요 |
| `ImportError: Initializing ChatOpenAI requires the langchain-openai package` | 제공사 패키지를 설치하지 않았어요 | `uv add langchain-openai`를 실행하고 API 키를 준비해요 |
| `httpx.ReadTimeout: timed out` | 제한 시간 안에 답이 오지 않았어요 | 모델을 메모리에 올리는 시간까지 생각해 `client_kwargs`의 `timeout`을 늘려요 |
| `TypeError: Messages.create() got an unexpected keyword argument 'seed'` | Anthropic 모델은 `seed`를 받지 않아요 | 모델 줄에서 `seed=7`을 빼요 |

## 강사용

<details>
<summary>응답 다시 받기와 파일 구조</summary>

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py      # 159-01~04, README
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py   # 159-05~14, 슬라이드
python3 ../tools/fill_llm_responses.py 159-langchain-basics
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 확인해요
node ../tools/build_player.js slides langchain-basics-slides.html
node ../tools/export.js slides langchain-basics-slides.pdf
```

- 모델의 답은 2027-01-02에 GitHub Actions의 리눅스 서버(CPU 4개)에서 Ollama 0.40.25로 받았어요. `chat_basics.py`는 세 번 실행해서 출력 토큰이 37, 39, 39개였어요.
- `qty` 30을 답하는 연습용 서버로 `OutputParserException`과 `ValidationError`를 확인했고(2026-12-22, `langchain-openai` 1.8.11), `seed`의 `TypeError`는 `langchain-anthropic` 1.9.2로 확인했어요. 제공사 API는 호출하지 않았어요.
- 실습 4의 잘린 JSON, `num_predict=25`와 `include_raw=True`, 제한 시간 0.01초의 `httpx.ReadTimeout`, `batch()`의 `max_concurrency`와 `return_exceptions`도 같은 서버에서 2027-01-02에 실행해 확인했어요. PowerShell 명령은 실행해 보지 못했어요.
- 근거: LangChain의 [Models](https://docs.langchain.com/oss/python/langchain/models)와 [ChatOllama](https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama) 문서(2027-01-03), OpenAI의 [배포 점검 문서](https://developers.openai.com/api/docs/guides/deployment-checklist)와 [모델 종료 안내](https://developers.openai.com/api/docs/deprecations)(2026-12-22). 20쪽의 `gpt-6.1-terra`는 이 안내에서 `gpt-5-mini`를 대신할 모델로 적힌 이름이니, 수업 전에 지금도 쓸 수 있는지 확인해요.
- 대화 기록을 템플릿에 넣는 `MessagesPlaceholder`, 비동기 호출(`ainvoke`, `astream`), 캐시는 다루지 않아요. 실행 기록은 [7강](../164-langsmith)에서 해요.
- 슬라이드의 LLM API와 프롬프팅 2강과 5강 코드는 그 강의 폴더에서 읽어요. 그림을 그리는 함수는 `../tools/llmdeck.py`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 1강 · 왜 프레임워크인가](../158-why-framework) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 3강 · LangChain으로 RAG →](../160-langchain-rag)

<!-- /curriculum:nav -->
