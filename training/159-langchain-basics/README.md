# LangChain과 LangGraph 2강 · LangChain 기초

> LLM API와 프롬프팅 과목에서 `ollama.chat()`으로 했던 일을 LangChain의 부품으로 다시 해요. `init_chat_model()`로 모델을 만들고, 메시지 객체로 묻고, 답을 조각으로 받고(스트리밍), 네 칸 프롬프트를 틀(`ChatPromptTemplate`)로 만들어 여러 리뷰에 한 번에 쓰고, Pydantic 모델로 구조화 출력을 받아요. 하는 일은 LLM API 과목과 같아요. 다른 점은 어느 회사 모델이든 같은 모양의 코드로 부른다는 거예요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/159-langchain-basics/langchain-basics-slides.html) · [PDF 받기](https://axroadmap.com/decks/159-langchain-basics/langchain-basics-slides.pdf) | [LangChain과 LangGraph 1강 · 왜 프레임워크인가](../158-why-framework) | [LangChain과 LangGraph 3강 · LangChain으로 RAG](../160-langchain-rag) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M), `langchain` 1.7.0, `langchain-ollama` 1.2.0으로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- `init_chat_model("회사:모델")`로 모델을 만들고, 다른 회사 모델로 바꿀 때 고칠 세 가지(회사 글자, 패키지와 키, 안 받는 설정)를 말해요.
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
| 1 · 들어가기 | 3~4 | LLM API 과목 `ollama.chat`과 나란히, 오늘의 부품 다섯 개 |
| 2 · 모델과 메시지 | 5~7 | `AIMessage`, `SystemMessage`와 `HumanMessage`, `usage_metadata`와 `response_metadata` |
| 3 · 스트리밍 | 8~9 | `stream()`의 조각, `AIMessageChunk`를 더해 답 하나로 |
| 4 · 프롬프트 틀 | 10~13 | `ChatPromptTemplate`과 빈칸, 채운 메시지, `prompt \| model`, `batch()` |
| 5 · 구조화 출력 | 14~16 | `with_structured_output`, LLM API와 프롬프팅 5강과 비교, 검사를 통과했지만 손님 말과 다른 주문 |
| 6 · 비교와 오류 | 17~20 | LLM API 과목 코드와 나란히, 빈칸 이름 틀림, 틀 안의 JSON 중괄호, 회사 패키지 빠짐 |
| 7 · 실제 상황 | 21~22 | 모델 이름을 환경 변수로, 팀이 같이 쓰는 틀의 빈칸 확인 |
| 정리 | 23~25 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| LLM API 과목 (`ollama`) | LangChain |
| --- | --- |
| `ollama.chat(model="…", messages=[{"role": "user", …}])` | `init_chat_model("ollama:…").invoke([HumanMessage(…)])` |
| `response.message.content` | `reply.content` |
| `prompt_eval_count`, `eval_count` | `reply.usage_metadata` (`input_tokens`, `output_tokens`) |
| `stream=True` (LLM API 과목에서는 안 썼어요) | `model.stream(…)` |
| f-string 프롬프트 함수 | `ChatPromptTemplate` |
| `format=Order.model_json_schema()` 뒤 `model_validate_json()` | `model.with_structured_output(Order)` |

- 모양이 같으니 다른 회사 모델로 바꿀 때 메시지, 틀, `stream`, `batch` 코드는 그대로 둬요. 모델 줄의 `"ollama:qwen3:4b-instruct-2507-q4_K_M"`를 `"anthropic:모델 이름"`이나 `"openai:모델 이름"`으로 바꾸고, 회사 패키지(`langchain-anthropic`, `langchain-openai`)와 API 키를 준비해요.
- 그 회사가 안 받는 설정은 모델 줄에서 빼요. 이 강의의 `seed=7`을 남기면 Anthropic은 모델을 부르는 순간 `TypeError`로 멈춰요. OpenAI는 GPT-6 모델이 추론을 하는 설정이면 `temperature`를 빼라고 안내해요(2026-12-22 공식 문서 확인). 이 과목은 키 없이 Ollama로만 실습해요.
- `prompt | model`은 "앞의 결과를 뒤에 넘긴다"는 뜻의 연결이에요. 틀을 채운 메시지가 모델에 들어가요.

## 실습

1강의 `llm-cafe` 폴더에서 이어 해요. 새로 만들었다면 `uv init --no-package llm-cafe`로 만든 폴더 안에서 `uv add "langchain==1.7.0" "langchain-ollama==1.2.0"`을 먼저 쳐요.

[src](./src)를 받아 풀면 `src` 폴더가 나와요. 그 안의 파이썬 파일 네 개를 꺼내 `llm-cafe`에 바로 넣어요. `pyproject.toml`과 같은 자리예요. `src` 폴더째 두면 `uv run chat_basics.py`가 파일을 못 찾아요.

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

- `init_chat_model`의 `temperature`, `seed`는 LLM API 과목의 `options`에 넣던 값이에요.
- 토큰 수 이름이 `input_tokens`, `output_tokens`로 통일됐어요. 어느 회사 모델이든 같은 이름이라 LLM 운영 과목에서 비용을 셀 때 편해요.

### 2. 스트리밍

[src/stream.py](./src/stream.py)는 답을 조각으로 받아 찍어요.

```python
for chunk in model.stream("아메리카노, 라떼, 레몬 에이드를 쉼표로 이어 한 줄로 적어 주세요."):
    print(repr(chunk.content), end=" ", flush=True)
```

```
'아' '메' '리' '카' '노' ',' ' 라' '떼' ',' ' 레' '몬' ' 에' '이' '드' '' ''
```

`flush=True`는 조각을 받을 때마다 바로 화면에 내보내라는 뜻이에요. `end=" "`로 줄을 안 바꾸면 파이썬이 글자를 모아 뒀다가 줄이 끝날 때 한꺼번에 보여 줘서, 이 값이 없으면 조각으로 받는 티가 안 나요.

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

돌려받은 것이 글자가 아니라 `Order` 객체예요. LLM 5강에서 `format=`으로 스키마를 넘기고 `model_validate_json()`으로 검사하던 두 단계를 한 번에 해 줘요.

검사에 실패하면 오류가 나니, 5강처럼 다시 묻는 코드는 여전히 필요해요. 이때 오류 이름이 모델 회사마다 달라요. Ollama에서는 LangChain의 `OutputParserException`이 나고, OpenAI 모델에서는 pydantic의 `ValidationError`가 그대로 나요. 5강의 `except ValidationError`만 옮겨 오면 Ollama에서는 오류를 놓치고 프로그램이 멈춰요. 그래서 둘을 함께 잡아요. `structured.py` 맨 아래에 붙여 써요.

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


print(read_order("라떼 서른 잔 주세요."))
```

`qty`는 20까지라서, 모델이 `30`을 두 번 답하면 안내 두 줄 뒤에 `None`이 찍혀요. 이때는 사람에게 넘겨요. 모델이 서른을 `3`으로 잘못 읽으면 검사를 통과해 버리니, 큰 주문은 손님에게 한 번 더 확인해요.

### 5. 모델 이름을 환경 변수로

내 컴퓨터에서는 Ollama로, 서비스 서버에서는 회사 모델로 돌리고 싶으면 모델 이름을 코드 밖에서 받아요. 새 파일 `pick_model.py`에 적어요.

```python
import os
from langchain.chat_models import init_chat_model

model = init_chat_model(os.environ["LLM_MODEL"], temperature=0)
print(type(model).__name__, model.model)
```

맥, 리눅스, Git Bash에서는 명령 앞에 값을 붙여요.

```bash
LLM_MODEL=ollama:qwen3:4b-instruct-2507-q4_K_M uv run pick_model.py
```

```
ChatOllama qwen3:4b-instruct-2507-q4_K_M
```

윈도우 PowerShell에서는 값을 먼저 넣고 실행해요. 창을 닫을 때까지 그 값이 남아요.

```powershell
$env:LLM_MODEL="ollama:qwen3:4b-instruct-2507-q4_K_M"
uv run pick_model.py
```

값을 안 넣으면 `KeyError: 'LLM_MODEL'`로 멈춰요. 회사 모델은 새 판이 나오면 옛 이름이 없어지기도 하니, 이름을 이렇게 빼 두고 그 회사 문서에서 지금 쓸 수 있는 이름을 골라 넣어요.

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
| `KeyError: 'LLM_MODEL'` | 환경 변수를 안 넣고 `pick_model.py`를 돌렸어요 | 실습 5처럼 값을 넣고 돌려요 |
| `stream()`이 한 번에 다 나와요 | 출력을 줄 끝에서만 화면에 보여 줘요 | `print(…, end=" ", flush=True)` |
| `langchain_core.exceptions.OutputParserException: Failed to parse Order from completion …` | 모델의 답이 스키마의 범위를 넘었어요. 답이 JSON이 아니면 같은 오류에 `Invalid json output`이라고 적혀요. OpenAI 모델에서는 `pydantic_core._pydantic_core.ValidationError`로 나와요 | 두 오류를 함께 잡아 다시 묻거나(실습 4) 사람에게 넘겨요 |
| `TypeError: Messages.create() got an unexpected keyword argument 'seed'` | 바꾼 회사가 `seed`를 안 받아요 | 모델 줄에서 `seed=7`을 빼요 |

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
- `OutputParserException`과 `ValidationError`는 2026-12-22에 `qty` 30을 답하는 가짜 서버로 확인했어요(`langchain-ollama` 1.2.0, `langchain-openai` 1.8.11). `seed`의 `TypeError`는 `langchain-anthropic` 1.9.2로 확인했어요. 회사 API는 부르지 않았어요. OpenAI의 `temperature` 안내는 [배포 점검 문서](https://developers.openai.com/api/docs/guides/deployment-checklist)에 있어요.
- 20쪽 코드의 `gpt-6.1-terra`는 2026-12-22 [OpenAI 모델 종료 안내](https://developers.openai.com/api/docs/deprecations)에서 `gpt-5-mini`(2026-12-11 종료)를 바꿀 모델로 적힌 이름이에요. 수업 전에 지금도 쓸 수 있는지 봐요. 실습 5의 PowerShell 명령은 맥에서 돌려 보지 못했어요.
- 문제 해결의 빈칸 이름 `KeyError`는 2026-12-21에 실제로 낸 문구예요. 뒤에 중괄호를 두 번 쓰라는 안내와 문서 주소가 이어져요.

슬라이드에만 쓰는 출력(채운 틀, 빈칸 이름과 중괄호의 `KeyError`, `response_metadata`, 조각을 더한 결과, 서른 잔 주문, 회사 패키지가 없을 때, `prompt | model`의 종류, 환경 변수로 고른 모델, `input_variables`)은 `tools/gen_slides_extra.py`가 `tools/out/159-05.txt`~`159-14.txt`로 받아요. 서른 잔 주문은 검사 오류를 보려던 실험인데, 모델이 3잔으로 읽어 검사를 통과했어요. 슬라이드 원본은 `tools/gen.py`가 만들고, LLM API와 프롬프팅 2강과 5강 코드는 그 강의 폴더에서 읽어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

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
