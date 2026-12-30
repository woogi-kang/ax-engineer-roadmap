# RAG 1강 · 왜 RAG인가

> 모델은 우리 카페의 영업시간도, 생일 할인도 몰라요. 그래서 물으면 그럴듯하게 지어내요. 매뉴얼을 통째로 붙여 넣으면 맞게 답하지만, 문서가 많아지면 그렇게 할 수 없어요. 질문에 맞는 문서만 찾아 붙이는 방법(RAG)이 왜 필요한지, 낱말 검색으로는 왜 부족한지 직접 보여 줘요. LLM API와 프롬프팅 과목의 `ollama.chat()`, 네 칸 프롬프트를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/145-why-rag/why-rag-slides.html) · [PDF 받기](https://axroadmap.com/decks/145-why-rag/why-rag-slides.pdf) | [로컬 모델 골라 쓰기 4강 · 온디바이스 AI](../187-on-device-ai) | [RAG 2강 · 임베딩과 유사도](../146-embeddings) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- 모델이 모르는 사실(우리 카페 규칙)을 물으면 지어낸다는 것을 다시 확인해요.
- 매뉴얼을 통째로 붙여 넣으면 맞게 답하지만 읽는 토큰이 크게 는다는 것을 숫자로 봐요.
- 질문과 같은 낱말이 든 파일을 찾는 낱말 검색이 "애기"와 "유모차", "생일인"과 "생일이"에서 왜 놓치는지 설명해요.
- 질문 → 찾기 → 붙이기 → 답하기, RAG의 큰 그림을 그려요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 딕셔너리, 튜플 리스트, `max()` | 파이썬 프로그래밍 4·11강 |
| 리스트 컴프리헨션 | 파이썬 프로그래밍 12강 |
| 파일 읽기 | FastAPI 1강 |
| `ollama.chat()`, 네 칸 프롬프트, 구분 태그 | LLM API와 프롬프팅 2·4강 |

### 파일을 놓는 자리

이 과목 여덟 강의는 LLM API와 프롬프팅 2강에서 만든 `llm-cafe` 프로젝트를 이어 써요. 그 폴더가 없으면 새로 만들어요.

```bash
uv init --no-package llm-cafe
cd llm-cafe
uv add ollama
```

[src](./src)와 [data](./data) 폴더를 통째로 받아 `llm-cafe` 안에 나란히 둬요. `src`에는 이 강의의 파이썬 파일이, `data/manual`에는 과목 내내 쓰는 '우리 카페' 운영 매뉴얼 여섯 개가 들어 있어요.

```
llm-cafe/
├── pyproject.toml
├── data/
│   └── manual/            매뉴얼 여섯 개
│       ├── allergy.md
│       └── …
└── src/
    ├── common.py
    ├── keyword_search.py
    ├── no_rag.py
    └── stuff_all.py
```

`llm-cafe` 폴더에서 자리를 확인해요. `.md` 파일 여섯 개와 `.py` 파일 네 개가 보이면 돼요.

```bash
ls src data/manual
```

`data/manual`이 없다고 나오면 `data` 안에 `data`가 한 번 더 들어 있는지 봐요. 그럴 때는 안쪽 `data`를 `llm-cafe`로 옮겨요.

- 명령은 `src` 안으로 들어가지 않고 `llm-cafe` 폴더에서 `uv run src/파일.py`로 쳐요.
- 파이썬 파일만 `llm-cafe`에 꺼내 놓지 않아요. `common.py`가 자기 폴더(`src`)의 한 칸 위에서 `data/manual`을 찾아서, 꺼내 놓으면 매뉴얼을 하나도 못 읽어요.
- 2강부터도 강의마다 받은 파이썬 파일을 `src`에 넣어요. 같은 이름의 파일이 있으면 새 강의 것으로 덮어써요. `data`는 여덟 강의가 똑같아서 한 번만 받아요.

매뉴얼 여섯 개의 내용이에요.

| 파일 | 내용 |
| --- | --- |
| `hours.md` | 영업시간과 휴무 |
| `refund.md` | 환불과 교환 |
| `allergy.md` | 알레르기 안내 |
| `points.md` | 적립과 쿠폰 |
| `seats.md` | 자리와 편의 시설 |
| `groups.md` | 단체 주문과 예약 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 두 번 지어낸 영업시간, 생일 할인, 붙이는 자료만 바꾸는 오늘의 실험 |
| 2 · 그냥 묻기 | 6~7 | `common.py`의 `ask()`와 `no_rag.py`, 유모차 규칙을 만들어 낸 답 |
| 3 · 통째로 붙이기 | 8~12 | 매뉴얼 여섯 파일, `<manual>` 태그, 맞는 답, 38토큰에서 828토큰, 열 벌이면 컨텍스트 4096 초과 오류 |
| 4 · 낱말로 찾기 | 13~17 | 낱말 세기 코드와 출력, "생일인"과 "생일이", "애기"와 "유모차", 찾은 파일 하나만 붙이면 178토큰 |
| 5 · RAG 큰 그림 | 18~19 | 미리 해 두기와 질문마다 하기, RAG 2~8강 지도 |
| 6 · 비교와 오류 | 20~21 | 파인튜닝·통째로 붙이기와 비교, `keyword.py` 이름 때문에 나는 `ImportError` |
| 7 · 실제 상황 | 22~23 | 사내 규정, 제품 설명서, 고객 문의 기록, 문서 양과 바뀌는 횟수로 고르기 |
| 정리 | 24~26 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    subgraph P["미리 해 두기"]
        direction LR
        D["매뉴얼"] -->|"나누기"| C["조각"] -->|"숫자로"| V[("벡터 저장소")]
    end
    subgraph Q["질문이 올 때마다"]
        direction LR
        U["질문"] -->|"숫자로"| F["가까운 조각<br/>3개 찾기"]:::hot --> R["프롬프트<br/>지시, #lt;context#gt; 조각 3개,<br/>질문"] --> M["모델"] --> A["출처 달린 답"]
    end
    P -->|"저장해 둔 조각에서"| Q
```

- **RAG**(Retrieval-Augmented Generation)는 "찾아서 붙여 주고 답하게 하기"예요. 모델을 다시 학습시키지 않고, 질문할 때마다 필요한 자료를 프롬프트에 넣어요.
- 통째로 붙이기는 문서가 적을 때만 돼요. 문서가 늘면 컨텍스트 창을 넘고, 느리고, 클라우드 API라면 매번 그만큼 돈이 들어요.
- 낱말 검색은 글자가 같아야 찾아요. 한국어는 조사와 어미가 붙어 같은 뜻도 글자가 달라지고, "아기"와 "유모차"처럼 뜻만 가까운 낱말은 못 이어요. 2강의 임베딩이 이 문제를 풀어요.

### `load_manual()`이 매뉴얼을 찾는 법

`src/common.py`에는 매뉴얼을 읽는 함수 `load_manual()`이 있어요. 자기 파일이 있는 자리에서 출발해 매뉴얼 폴더를 찾아요. 파일 경로를 다루는 파이썬 표준 모듈 `pathlib`을 써요.

```python
from pathlib import Path

MANUAL = Path(__file__).resolve().parent.parent / "data" / "manual"


def load_manual() -> dict[str, str]:
    """매뉴얼 폴더의 .md 파일을 {파일 이름: 내용}으로 읽어요."""
    docs = {}
    for path in sorted(MANUAL.glob("*.md")):
        docs[path.name] = path.read_text(encoding="utf-8")
    return docs
```

`common.py`에서 위로 두 칸 올라갔다가 `data/manual`로 내려가요.

```
llm-cafe/                  2. 한 번 더 올라가면 llm-cafe
├── data/
│   └── manual/            3. data, manual로 내려가요
│       ├── allergy.md     4. .md 파일을 모두 읽어요
│       └── …
└── src/                   1. 한 칸 올라가면 src
    └── common.py          여기서 출발해요
```

| 코드 | 하는 일 |
| --- | --- |
| `Path(__file__).resolve()` | `__file__`은 이 코드가 적힌 파일이에요. `resolve()`는 맨 위 폴더부터 다 적은 경로로 바꿔요. 여기서는 `…/llm-cafe/src/common.py`예요 |
| `.parent` | 한 칸 위 폴더예요. 두 번 쓰면 `src`를 지나 `llm-cafe`까지 올라가요 |
| `/ "data" / "manual"` | 그 아래 폴더로 내려가요. `Path`에서는 `/`가 나누기가 아니라 경로 잇기예요 |
| `MANUAL.glob("*.md")` | 이름이 `.md`로 끝나는 파일을 모두 모아요. `sorted()`로 이름 순서를 맞춰요 |
| `path.name` | 폴더를 뺀 파일 이름이에요. `hours.md`처럼 나와요 |
| `path.read_text(encoding="utf-8")` | 파일을 열어 내용을 읽고 닫아요. FastAPI 1강의 `open()`과 `read()`를 한 번에 해요 |

`common.py`만 `llm-cafe`에 꺼내 놓으면 두 칸 위가 `llm-cafe` 바깥이 돼서 `data`를 못 찾아요. `glob()`은 폴더가 없어도 오류 없이 빈 결과를 줘요. 그래서 여기서는 조용히 지나가고, 나중에 낱말을 세다가 `max()`에서 오류가 나요.

## 실습

'시작하기 전에'대로 `src`와 `data`를 `llm-cafe` 안에 두고, `llm-cafe` 폴더에서 명령을 쳐요. `src/common.py`에는 매뉴얼을 읽는 `load_manual()`과 질문을 보내는 `ask()`가 있어요. `load_manual()`은 [핵심 개념](#load_manual이-매뉴얼을-찾는-법)에서 한 줄씩 풀었어요.

### 1. 그냥 묻기

```bash
uv run src/no_rag.py
```

```
질문: 생일인 달에 할인이 있나요?
답: 물론입니다! 😊  
생일인 달에 할인이 있습니다!  
매월 생일이 되는 달(예: 4월 생일이면 4월)에는 카페에서 생일 고객을 위한 특별 할인을 제공합니다.  
생일이 되는 달에 방문하시면, **생일 기념 20% 할인** 또는 **무료 커피 1잔 증정** 같은 혜택을 받을 수 있어요!  

생일이 언제인지 알려주시면 더 정확한 정보를 드릴 수 있어요.  
또는 카페에 방문 전에 전화로 문의해 보시면, 생일 기념 이벤트의 세부 내용을 확인하실 수 있습니다! 🎉🎂  

생일 축하합니다! 🎂✨
[읽은 토큰 38]

질문: 아기랑 가려는데 유모차 끌고 들어가도 돼요?
답: 물론입니다! 아래는 카페 손님의 질문에 자연스럽고 따뜻한 답변 예시입니다:

---

아기랑 함께 오시는 분들께 정말 반갑습니다!  
유모차를 끌고 들어오셔도 괜찮아요. 카페 내부는 넓고 안전하게 설계되어 있어 유모차를 안전하게 놓을 수 있는 공간이 마련되어 있습니다. 다만, 유모차를 끌고 들어오시면 편안하게 자리 잡을 수 있도록 앞쪽이나 외부 공간에서 놓아주시면 되고, 필요 시 도와드릴 수 있어요.  

아기의 편안한 시간을 위해 카페 내부에서 유모차를 놓을 수 있도록 도와드릴게요.  
아기와 함께 즐거운 시간 되세요! 😊

---

이 답변은 친근하면서도 실용적인 정보를 제공하며, 손님의 불안을 해소하는 데 도움이 됩니다.
[읽은 토큰 46]
```

두 답 모두 자신 있게 말하지만 지어낸 거예요. 생일 할인은 '20% 할인 또는 무료 커피 1잔'이라고 했는데, 우리 카페는 케이크 한 조각 20% 할인이고 회원 앱에 생일을 등록해야 해요. 유모차는 '앞쪽이나 외부 공간에 놓아 달라'고 했는데, 매뉴얼은 1층 어디든 들어올 수 있다고 해요. 손님이 이 말을 믿고 오면 곤란해져요.

### 2. 매뉴얼 통째로 붙이기

```bash
uv run src/stuff_all.py
```

```
질문: 생일인 달에 할인이 있나요?
답: 예, 생일이 있는 달에는 케이크 한 조각을 20% 할인해 드려요. 회원 앱에 생일을 등록해 두셔야 해요.
[읽은 토큰 828]

질문: 아기랑 가려는데 유모차 끌고 들어가도 돼요?
답: 유모차는 1층 어디든 들어올 수 있어요. 아기랑 가려면 유모차 끌고 들어가도 돼요.
[읽은 토큰 836]
```

이번엔 두 답 모두 매뉴얼과 같아요. 대신 `[읽은 토큰 …]`이 38에서 828로 스무 배 넘게 늘었어요. 파일 여섯 개, 1,050자쯤인데도 질문마다 이만큼을 읽어요. 매뉴얼이 600개면 질문 하나에 수만 토큰을 읽어야 해요. 느리고, 클라우드 API라면 돈이 들고, 모델이 한 번에 읽을 수 있는 양을 넘기 쉬워요.

### 3. 낱말로 찾기

질문을 띄어쓰기로 자르고, 그 낱말이 든 파일을 세요. 모델을 부르지 않으니 누구나 같은 결과가 나와요.

```bash
uv run src/keyword_search.py
```

```
질문: 생일인 달에 할인이 있나요?
가장 많이 겹친 파일: points.md (겹친 낱말 1개: ['달에'])

질문: 아기랑 가려는데 유모차 끌고 들어가도 돼요?
가장 많이 겹친 파일: seats.md (겹친 낱말 1개: ['유모차'])

질문: 애기 데리고 가도 되나요?
겹친 낱말이 있는 파일이 없어요.
```

첫 질문은 "생일인"이 매뉴얼의 "생일이"와 글자가 달라서 "달에" 하나로 겨우 찾았어요. 세 번째 질문은 뜻이 같은데도 아무 파일도 못 찾았어요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `Path(__file__).resolve().parent` | 지금 파일이 있는 폴더 |
| `폴더.glob("*.md")` | 폴더에서 `.md` 파일만 모아요 |
| `load_manual()` | 매뉴얼 파일을 `{파일 이름: 내용}`으로 읽어요 |
| `"\n\n".join(manual.values())` | 모든 파일 내용을 한 글로 이어요 |
| `[w for w in words if w in text]` | 질문 낱말 중 파일에 든 것만 골라요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ImportError: cannot import name 'load_manual' from 'common' (consider renaming '…/common.py' if it has the same name as a library you intended to import)` | 내 파일 이름이 파이썬 표준 모듈과 같아요. 처음에 `keyword.py`로 만들었더니 파이썬이 표준 `keyword` 대신 내 파일을 불러왔어요 | `keyword_search.py`처럼 겹치지 않는 이름으로 바꾸고 `src/__pycache__` 폴더를 지워요 |
| `ValueError: max() iterable argument is empty` | `data` 폴더가 `src` 옆에 없어서 매뉴얼을 하나도 못 읽었어요. 2번 실습(`stuff_all.py`)은 이때도 오류 없이 빈 매뉴얼을 보내요 | `ls src data/manual`로 자리를 확인하고, `src`와 `data`를 `llm-cafe` 안에 나란히 둬요 |
| ``error: Failed to spawn: `keyword_search.py` `` 아래에 `No such file or directory (os error 2)` | 명령에서 `src/`를 뺐어요. `src/keyword_search.py`라고 쳤는데도 나오면 지금 있는 폴더가 `llm-cafe`가 아니에요 | `llm-cafe` 폴더로 가서 `uv run src/keyword_search.py`로 쳐요 |
| `ModuleNotFoundError: No module named 'ollama'` | 새로 만든 프로젝트에 `ollama` 패키지를 안 넣었어요 | `uv add ollama` |
| `request (7740 tokens) exceeds the available context size (4096 tokens)` | 붙인 글이 컨텍스트 창보다 길어요. 창의 기본 크기는 그래픽 메모리가 24GiB보다 작으면 4K, 24~48GiB면 32K, 48GiB부터는 256K예요([Ollama 문서](https://docs.ollama.com/context-length), 확인일 2026-12-22). 큰 컴퓨터에서는 같은 글을 보내도 오류가 안 나요 | 모델을 부른 뒤 `ollama ps`의 `CONTEXT`에서 내 창 크기를 봐요. 넘으면 필요한 파일만 붙여요 |
| 통째로 붙였는데 다른 파일 내용을 섞어 답해요 | 붙인 글이 길어 모델이 헷갈려요 | 문서가 늘수록 심해져요. 필요한 조각만 붙이는 것이 RAG예요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with ollama tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 145-why-rag
```

슬라이드에만 쓰는 출력(영업시간 질문 두 방법, `points.md` 하나만 붙이기, 매뉴얼 열 벌의 컨텍스트 오류, `keyword.py` 이름 오류)은 `tools/gen_slides_extra.py`가 `tools/out/145-03.txt`~`145-06.txt`로 받아요. 145-05는 창 크기가 다른 컴퓨터에서도 같은 오류가 나게 그 요청에만 `num_ctx`를 4096으로 줘요. 2026-12-23에 기본 창이 32768인 M1 Max에서도 같은 오류(7740토큰, 4096토큰)를 받았어요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides why-rag-slides.html
node ../tools/export.js slides why-rag-slides.pdf
```

- `keyword_search.py` 출력과 `ImportError` 문구는 모델을 부르지 않아서 클라우드 작업 컴퓨터(Python 3.13)에서 직접 실행해 옮겼어요(2026-12-21).
- `data/manual`은 이 과목 2~8강이 모두 같이 써요. 고치면 뒤 강의의 응답도 다시 만들어요.
- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요.
- 임베딩은 Docker Hub `ai/qwen3-embedding:0.6b-q8_0` GGUF로 만든 `qwen3-embedding:0.6b`로 받았어요. 라이브러리 모델과 숫자가 조금 다를 수 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 모델 골라 쓰기 4강 · 온디바이스 AI](../187-on-device-ai) · [커리큘럼](../README.md) · [다음: RAG 2강 · 임베딩과 유사도 →](../146-embeddings)

<!-- /curriculum:nav -->
