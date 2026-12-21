# LangChain과 LangGraph 2강 · LangChain 기초

> LLM API와 프롬프팅 과목에서 `ollama.chat()`으로 했던 일을 LangChain의 부품으로 다시 해요. `init_chat_model()`로 모델을 만들고, 메시지 객체로 묻고, 답을 조각으로 받고(스트리밍), 네 칸 프롬프트를 틀(`ChatPromptTemplate`)로 만들어 여러 리뷰에 한 번에 쓰고, Pydantic 모델로 구조화 출력을 받아요. 하는 일은 1과목과 같아요. 다른 점은 모델을 글자 하나로 바꿔 끼울 수 있게 모양이 통일된다는 거예요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/159-langchain-basics/langchain-basics-slides.html) · [PDF 받기](https://axroadmap.com/decks/159-langchain-basics/langchain-basics-slides.pdf) | [LangChain과 LangGraph 1강 · 왜 프레임워크인가](../158-why-framework) | [LangChain과 LangGraph 3강 · LangChain으로 RAG](../160-langchain-rag) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0으로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- `init_chat_model("회사:모델")`로 모델을 만들고, 글자 하나만 바꿔 다른 회사 모델로 바꾸는 방법을 말해요.
- `SystemMessage`, `HumanMessage`로 묻고, `AIMessage`의 `content`와 `usage_metadata`를 꺼내요.
- `stream()`으로 답을 조각으로 받아요.
- `ChatPromptTemplate`로 빈칸이 있는 프롬프트 틀을 만들고, `prompt | model`과 `batch()`로 여러 입력을 한 번에 보내요.
- `with_structured_output(Pydantic 모델)`로 검사까지 끝난 객체를 받아요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `ollama.chat()`, 응답의 글자와 토큰 수 | LLM API와 프롬프팅 2강 |
| `system`, `user`, `assistant` | LLM API와 프롬프팅 3강 |
| 네 칸 프롬프트 | LLM API와 프롬프팅 4강 |
| Pydantic, `format=스키마` | LLM API와 프롬프팅 5강 |
| `init_chat_model`, 메시지 종류 | 1강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 1과목 `ollama.chat`과 나란히, 오늘의 부품 다섯 개 |
| 2 · 모델과 메시지 | 5~7 | `AIMessage`, `SystemMessage`와 `HumanMessage`, `usage_metadata`와 `response_metadata` |
| 3 · 스트리밍 | 8~9 | `stream()`의 조각, `AIMessageChunk`를 더해 답 하나로 |
| 4 · 프롬프트 틀 | 10~13 | `ChatPromptTemplate`과 빈칸, 채운 메시지, `prompt \| model`, `batch()` |
| 5 · 구조화 출력 | 14~16 | `with_structured_output`, 1과목 5강과 비교, 검사를 통과했지만 손님 말과 다른 주문 |
| 6 · 비교와 오류 | 17~20 | 1과목 코드와 나란히, 빈칸 이름 틀림, 틀 안의 JSON 중괄호, 회사 패키지 빠짐 |
| 7 · 실제 상황 | 21~22 | 모델 이름을 환경 변수로, 팀이 같이 쓰는 틀의 빈칸 확인 |
| 정리 | 23~25 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| 1과목 (`ollama`) | LangChain |
| --- | --- |
| `ollama.chat(model="…", messages=[{"role": "user", …}])` | `init_chat_model("ollama:…").invoke([HumanMessage(…)])` |
| `response.message.content` | `reply.content` |
| `prompt_eval_count`, `eval_count` | `reply.usage_metadata` (`input_tokens`, `output_tokens`) |
| `stream=True` | `model.stream(…)` |
| f-string 프롬프트 함수 | `ChatPromptTemplate` |
| `format=Order.model_json_schema()` 뒤 `model_validate_json()` | `model.with_structured_output(Order)` |

- 모양이 같으니, `"ollama:qwen3:4b-instruct-2507-q4_K_M"`를 `"anthropic:모델 이름"`이나 `"openai:모델 이름"`으로 바꾸고 회사 패키지(`langchain-anthropic`, `langchain-openai`)와 API 키만 준비하면 나머지 코드는 그대로예요. 이 과목은 키 없이 Ollama로만 실습해요.
- `prompt | model`은 "앞의 결과를 뒤에 넘긴다"는 뜻의 연결이에요. 틀을 채운 메시지가 모델에 들어가요.

## 실습

이 강의 폴더의 [src](./src)를 프로젝트 폴더에 복사해요.

### 1. 모델과 메시지

[src/chat_basics.py](./src/chat_basics.py)예요.

```python
model = init_chat_model("ollama:qwen3:4b-instruct-2507-q4_K_M", temperature=0, seed=7)

reply = model.invoke([
    SystemMessage("당신은 '우리 카페'의 주문 도우미예요. 해요체로 한 문장만 답해요."),
    HumanMessage("라떼를 소개해 주세요."),
])
```

```bash
uv run chat_basics.py
```

```
종류: AIMessage
답: 라떼는 달콤한 우유와 풍부한 카페인의 조화로, 따뜻한 하루를 위한 최고의 선택이에요.
토큰: {'input_tokens': 52, 'output_tokens': 40, 'total_tokens': 92}
```

- `init_chat_model`의 `temperature`, `seed`는 1과목의 `options`에 넣던 값이에요.
- 토큰 수 이름이 `input_tokens`, `output_tokens`로 통일됐어요. 어느 회사 모델이든 같은 이름이라 6과목에서 비용을 셀 때 편해요.

### 2. 스트리밍

[src/stream.py](./src/stream.py)는 답을 조각으로 받아 찍어요.

```python
for chunk in model.stream("아메리카노, 라떼, 레몬 에이드를 쉼표로 이어 한 줄로 적어 주세요."):
    print(repr(chunk.content), end=" ")
```

```
'아' '메' '리' '카' '노' ',' ' 라' '떼' ',' ' 레' '몬' ' 에' '이' '드' '' ''
```

조각 하나가 대체로 토큰 하나예요. 끝의 빈 조각 두 개는 "다 끝났다"는 신호와 토큰 수를 담은 마지막 조각이에요. 채팅 화면에서 글자가 한 자씩 나타나는 것이 이 조각들이에요.

### 3. 프롬프트 틀과 여러 개 한 번에

[src/template.py](./src/template.py)는 LLM 4강의 네 칸 프롬프트를 틀로 만들어요.

```python
prompt = ChatPromptTemplate.from_messages([
    ("system", "당신은 카페 사장님을 돕는 리뷰 정리 담당이에요."),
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
채운 틀: ['system', 'human']
라떼는 고소한데 자리가 너무 좁아요. → 분류: 섞임
주문하고 20분을 기다렸어요. → 분류: 나쁨
직원분이 친절해요! → 분류: 좋음
```

- `{review}`는 f-string이 아니라 틀의 빈칸이에요. `invoke({"review": …})`로 채워요.
- `batch()`는 여러 입력을 한 번에 보내요. 하나씩 `invoke()`하는 것보다 코드가 짧고, 모델 서버가 허락하면 동시에 처리해요.
- LLM 4강에서는 섞임 기준을 6강에서 더했어요. 이번 틀에는 처음부터 넣어서 첫 리뷰를 섞임으로 맞혔어요.

### 4. 구조화 출력

[src/structured.py](./src/structured.py)는 LLM 5강의 주문 읽기예요.

```python
reader = model.with_structured_output(Order)
order = reader.invoke("라떼 두 잔이랑 레몬 에이드 하나요. 라떼는 얼음 적게요.")
```

```
Order items=[Item(menu='라떼', qty=2, option='얼음 적게'), Item(menu='레몬 에이드', qty=1, option='')]
- 라떼 2 얼음 적게
- 레몬 에이드 1
```

돌려받은 것이 글자가 아니라 `Order` 객체예요. LLM 5강에서 `format=`으로 스키마를 넘기고 `model_validate_json()`으로 검사하던 두 단계를 한 번에 해 줘요. 검사에 실패하면 `ValidationError`가 나니, 5강처럼 다시 묻는 코드는 여전히 필요해요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `init_chat_model("ollama:모델", temperature=0, seed=7)` | 모델 만들기 |
| `SystemMessage(…)`, `HumanMessage(…)`, `AIMessage` | 메시지 종류 |
| `model.invoke(메시지 리스트 또는 글자)` | 한 번 묻기 |
| `reply.content`, `reply.usage_metadata` | 답 글자, 토큰 수 |
| `model.stream(…)` | 조각으로 받기 |
| `ChatPromptTemplate.from_messages([...])`, `prompt.invoke({빈칸: 값})` | 프롬프트 틀과 채우기 |
| `prompt \| model`, `chain.batch([...])` | 잇기, 여러 개 한 번에 |
| `model.with_structured_output(Pydantic 모델)` | 검사까지 끝난 객체로 받기 |

## 문제 해결

| 메시지·증상 | 원인 | 해결 |
| --- | --- | --- |
| `KeyError: "Input to ChatPromptTemplate is missing variables {'review'}.  Expected: ['review'] Received: ['text']…` | 틀의 빈칸 이름과 넘긴 딕셔너리 키가 달라요 | 빈칸 `{review}`와 `{"review": …}`를 맞춰요 |
| 프롬프트에 JSON 예시를 넣었더니 빈칸 오류가 나요 | 틀에서는 `{ }`가 빈칸이라서 JSON의 중괄호도 빈칸으로 읽어요 | 글자 그대로의 중괄호는 `{{ }}`로 두 번 써요 |
| `stream()`이 한 번에 다 나와요 | 출력을 줄 끝에서만 화면에 보여 줘요 | `print(…, end=" ", flush=True)` |
| `pydantic.ValidationError` | 모델의 답이 스키마는 맞지만 범위를 넘었어요 | LLM 5강처럼 오류를 붙여 다시 묻거나 사람에게 넘겨요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 159-langchain-basics
```

- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요.
- 다른 회사 모델 이름은 덱을 만들 때 공식 문서에서 확인해 적어요. README에는 `모델 이름`으로 비워 뒀어요.
- `MessagesPlaceholder`, 출력 파서, 비동기(`ainvoke`, `astream`), 캐시, 콜백은 2강에서 다루지 않아요. 추적은 7강에서 해요.
- 문제 해결의 `KeyError`는 같은 날 실제로 낸 문구예요. 뒤에 중괄호를 두 번 쓰라는 안내와 문서 주소가 이어져요.

슬라이드에만 쓰는 출력(채운 틀, 빈칸 이름과 중괄호의 `KeyError`, `response_metadata`, 조각을 더한 결과, 서른 잔 주문, 회사 패키지가 없을 때, `prompt | model`의 종류, 환경 변수로 고른 모델, `input_variables`)은 `tools/gen_slides_extra.py`가 `tools/out/159-05.txt`~`159-14.txt`로 받아요. 서른 잔 주문은 `ValidationError`를 보려던 실험인데, 모델이 3잔으로 읽어 검사를 통과했어요. 슬라이드 원본은 `tools/gen.py`가 만들고, 1과목 2강과 5강 코드는 그 강의 폴더에서 읽어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides langchain-basics-slides.html
node ../tools/export.js slides langchain-basics-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: LangChain과 LangGraph 1강 · 왜 프레임워크인가](../158-why-framework) · [커리큘럼](../README.md) · [다음: LangChain과 LangGraph 3강 · LangChain으로 RAG →](../160-langchain-rag)

<!-- /curriculum:nav -->
