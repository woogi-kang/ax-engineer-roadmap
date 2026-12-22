# RAG 2강 · 임베딩과 유사도

> 1강의 낱말 검색은 "애기 데리고 가도 되나요?"에서 아무 파일도 못 찾았어요. 이번에는 문장을 숫자 1,024개로 바꾸는 임베딩 모델을 써서, 글자가 아니라 뜻이 가까운 문장을 찾아요. 두 벡터가 얼마나 같은 쪽을 가리키는지(코사인 유사도)를 직접 계산해요. 1강의 매뉴얼과 파이썬 프로그래밍의 `for`, `range`, `sorted`를 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/146-embeddings/embeddings-slides.html) · [PDF 받기](https://axroadmap.com/decks/146-embeddings/embeddings-slides.pdf) | [RAG 1강 · 왜 RAG인가](../145-why-rag) | [RAG 3강 · 문서 나누기](../147-chunking) |

<!-- /curriculum:top -->

> 모델 응답 칸은 Ollama 0.40.25와 Qwen3 4B Instruct 2507(Q4_K_M)로 실제로 받은 결과예요. 같은 모델이라도 버전과 컴퓨터에 따라 답 글자는 조금씩 달라요.

## 학습 목표

- 임베딩 모델(`qwen3-embedding:0.6b`)을 받아 `ollama.embed()`로 문장을 숫자 목록(벡터)으로 바꿔요.
- 벡터가 숫자 1,024개짜리 리스트라는 것을 `len()`으로 확인해요.
- 코사인 유사도를 `for`와 `math.sqrt`로 직접 계산하고, 1에 가까울수록 뜻이 가깝다는 것을 설명해요.
- 질문마다 가장 가까운 문장 세 개를 골라, 1강의 낱말 검색이 놓친 질문을 찾아내요.
- 임베딩도 틀릴 수 있다는 것(비슷한 주제지만 답이 아닌 문장)을 결과에서 찾아요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `for i in range(len(a))`, 합 쌓기 | 파이썬 프로그래밍 7강 |
| `sorted(…, reverse=True)`, 튜플 비교 | 파이썬 프로그래밍 11강 |
| `sum(x * x for x in a)` (컴프리헨션과 같은 결과) | 파이썬 프로그래밍 12·17강 |
| 낱말 검색의 한계 | 1강 |

파일은 [1강](../145-why-rag#파일을-놓는-자리)에서 정한 대로 둬요. `llm-cafe` 안에 `src`와 `data`를 나란히 두고, `llm-cafe` 폴더에서 `uv run src/파일.py`로 쳐요.

임베딩 모델을 받아요. `qwen3-embedding:0.6b`는 한국어를 포함한 여러 언어를 다루는 임베딩 모델이에요(약 640MB). LLM API와 프롬프팅 과목에서 쓴 대화 모델과 같은 Qwen3 집안이지만 하는 일이 달라요.

```bash
ollama pull qwen3-embedding:0.6b
```

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~4 | 낱말 검색이 놓친 애기와 강아지 질문, 문장에서 숫자 1,024개와 코사인까지 큰 그림 |
| 2 · 임베딩 만들기 | 5~8 | `ollama pull`과 `ollama show`의 `embedding length 1024`, `ollama.embed()`와 `embeddings[0]`, 앞 다섯 개, 대화 모델과 비교 |
| 3 · 가깝다는 뜻 | 9~12 | 2차원 화살표 네 쌍(1, 0.96, 0, -1), `cosine()` 한 줄씩, 길이가 1인 qwen3 벡터, 실제 점수가 몰리는 곳 |
| 4 · 문장 찾기 | 13~15 | `similarity.py`의 줄 세우기, 질문 세 개의 위에서 세 개, 애기 질문의 1등과 2등 0.013 차이 |
| 5 · 낱말 검색과 비교 | 16~17 | 같은 질문 세 개를 두 방법으로, 강아지와 반려동물 |
| 6 · 함정과 오류 | 18~19 | "달"만 닮은 휴무 문장 2등, 이름 오타 404와 대화 모델 501 |
| 7 · 실제 상황 | 20~21 | 자주 묻는 질문 연결, 비슷한 리뷰 묶기, 중복 문의 찾기, 3·4강으로 가는 길 |
| 정리 | 22~24 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```
"애기 데리고 가도 되나요?"           ──qwen3-embedding:0.6b──▶ [숫자 1,024개]  ─┐
"유모차는 1층 어디든 들어올 수 있어요." ──qwen3-embedding:0.6b──▶ [숫자 1,024개]  ─┤
                                                                   ▼
                       코사인 유사도 = (같은 자리끼리 곱해서 더한 값) ÷ (두 길이의 곱)
                                                                   ▼
                                       다른 문장들보다 점수가 높으면 → 뜻이 가까워요
```

- **임베딩**은 문장의 뜻을 숫자 목록으로 바꾼 것이에요. 뜻이 비슷한 문장은 비슷한 숫자 목록이 나오도록 학습된 모델이 만들어요.
- **코사인 유사도**는 두 벡터가 같은 방향을 가리키는 정도예요. 1이면 같은 방향, 0이면 상관없는 방향이에요. 점수 자체보다 순위가 중요해요.
- 임베딩 모델(`qwen3-embedding:0.6b`)과 대화 모델(`qwen3:4b-instruct-2507-q4_K_M`)은 다른 모델이에요. 임베딩 모델은 답을 쓰지 않고 숫자만 돌려줘요.
- 저장한 벡터와 질문 벡터는 같은 임베딩 모델로 만들어야 해요. 모델을 바꾸면 저장한 벡터를 모두 다시 만들어요.

## 실습

[src/embed.py](./src/embed.py)와 [src/similarity.py](./src/similarity.py)를 받아 `llm-cafe`의 `src` 폴더에 넣어요.

### 1. 문장 하나를 벡터로

```python
import ollama

response = ollama.embed(model="qwen3-embedding:0.6b", input=["유모차는 1층 어디든 들어올 수 있어요."])
vector = response.embeddings[0]
print("숫자 개수:", len(vector))
print("앞 다섯 개:", vector[:5])
```

```bash
uv run src/embed.py
```

```
숫자 개수: 1024
앞 다섯 개: [0.0010394772, 0.005784007, 0.0012353593, -0.05843273, 0.006602904]
```

### 2. 코사인 유사도 직접 계산하기

```python
def cosine(a: list[float], b: list[float]) -> float:
    dot = 0.0
    for i in range(len(a)):
        dot += a[i] * b[i]
    size_a = math.sqrt(sum(x * x for x in a))
    size_b = math.sqrt(sum(x * x for x in b))
    return dot / (size_a * size_b)
```

`src/similarity.py`에 들어 있는 함수예요. 문장을 넣기 전에 숫자 두 개짜리 벡터로 먼저 재 봐요. `src` 폴더에 `try_cosine.py`를 만들어요.

```python
from similarity import cosine

print(cosine([3, 4], [6, 8]))
print(cosine([3, 4], [4, 3]))
print(cosine([1, 0], [0, 1]))
print(cosine([1, 0], [-1, 0]))
```

실행하기 전에 네 값이 1, 0, -1 중 어디에 가까울지 골라 보고 돌려요. 모델을 부르지 않아서 바로 끝나요.

```bash
uv run src/try_cosine.py
```

```
1.0
0.96
0.0
-1.0
```

- `[6, 8]`은 `[3, 4]`를 두 배로 늘인 화살표예요. 길이가 달라도 같은 쪽을 가리켜서 1이에요.
- `[4, 3]`은 조금 벌어져서 0.96이에요.
- `[1, 0]`과 `[0, 1]`은 직각이라 0, `[-1, 0]`은 반대쪽이라 -1이에요.

`similarity.py`에서 모델을 부르는 줄은 `if __name__ == "__main__":` 아래에 있어요. 그래서 `cosine()`만 불러와 쓸 때는 실행되지 않아요(파이썬 프로그래밍 17강).

### 3. 질문마다 가까운 문장 세 개

```bash
uv run src/similarity.py
```

```
질문: 애기 데리고 가도 되나요?
  0.319  도장 열 개를 모으면 아메리카노 한 잔을 무료로 드려요.
  0.306  유모차는 1층 어디든 들어올 수 있어요.
  0.283  반려동물은 1층 테라스 자리에서만 함께하실 수 있어요.

질문: 생일인 달에 할인이 있나요?
  0.623  생일이 있는 달에는 케이크 한 조각을 20% 할인해 드려요.
  0.446  매달 첫째 월요일은 정기 휴무예요.
  0.243  도장 열 개를 모으면 아메리카노 한 잔을 무료로 드려요.

질문: 강아지랑 같이 가도 돼요?
  0.449  반려동물은 1층 테라스 자리에서만 함께하실 수 있어요.
  0.284  치즈 케이크와 스콘에는 밀과 달걀이 들어가요.
  0.275  유모차는 1층 어디든 들어올 수 있어요.
```

- **생일:** "생일인"과 "생일이"처럼 글자가 달라도 생일 할인 문장이 0.623으로 크게 앞서요.
- **강아지:** 같은 낱말이 하나도 없는데 "반려동물" 문장을 1등으로 찾았어요. 뜻이 가까우면 숫자도 가까워요.
- **애기:** 1강의 낱말 검색은 아무것도 못 찾았어요. 임베딩은 유모차 문장을 0.306으로 찾았지만, 1등은 도장 문장(0.319)이에요. 차이가 아주 작아요. 임베딩도 틀릴 수 있어서, 1등 하나만 쓰지 않고 몇 개를 가져와 모델에게 넘겨요.

## 명령어 요약

| 코드 | 하는 일 |
| --- | --- |
| `ollama pull qwen3-embedding:0.6b` | 임베딩 모델을 받아요 |
| `ollama.embed(model="qwen3-embedding:0.6b", input=[문장, …])` | 문장 여러 개를 한 번에 벡터로 |
| `response.embeddings[0]` | 첫 문장의 벡터(숫자 리스트) |
| `cosine(a, b)` | 두 벡터의 코사인 유사도 |
| `from similarity import cosine` | 만들어 둔 함수만 불러다 써요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `ollama._types.ResponseError: model 'qwen9-embedding:0.6b' not found (status code: 404)` | 모델 이름을 잘못 쳤거나 모델을 받지 않았어요. 여기서는 `qwen3`을 `qwen9`로 쳤어요 | 코드의 이름을 `ollama list`에 나온 이름과 맞춰 봐요. 이름이 맞는데 목록에 없으면 `ollama pull qwen3-embedding:0.6b`로 받아요 |
| `` ollama._types.ResponseError: This server does not support embeddings. Start it with `--embeddings` (status code: 501) `` | 대화 모델(`qwen3:4b-instruct-2507-q4_K_M`)에 `embed()`를 불렀어요 | 임베딩은 `qwen3-embedding:0.6b`로 만들어요 |
| 저장해 둔 벡터와 점수가 이상하게 낮아요 | 저장할 때와 질문할 때 임베딩 모델이 달라요 | 같은 모델로 다시 만들어요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

```bash
uv run --with ollama tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 146-embeddings
```

슬라이드에만 쓰는 출력(`ollama show`, 2차원 벡터의 `cosine()`, 애기 질문의 중간값, 여섯 문장 점수 전부, 같은 문장에 낱말 검색, `ollama list`)은 `tools/gen_slides_extra.py`가 `tools/out/146-05.txt`~`146-10.txt`로 받아요. 슬라이드 원본은 `tools/gen.py`가 만들어요. 공용 그리기 도구는 `../tools/llmdeck.py`예요.

```bash
uv run --with ollama tools/gen_slides_extra.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides   # 브라우저 없이 겹침을 어림으로 봐요
node ../tools/build_player.js slides embeddings-slides.html
node ../tools/export.js slides embeddings-slides.pdf
```

- 146-04는 `qwen3:4b-instruct-2507-q4_K_M`가 임베딩을 지원하면 오류 대신 벡터가 나올 수 있어요. 그때는 이 줄을 "대화 모델의 벡터는 검색에 맞게 학습되지 않았어요"로 바꾸고, 같은 질문의 순위를 두 모델로 비교해요.
- 버전: `qwen3-embedding:0.6b`(Ollama 라이브러리), 숫자 개수 1,024는 Mac에서 `len()`으로 확인해 고쳐요.
- 응답은 2026-12-21 클라우드 작업 컴퓨터의 Ollama 0.40.25 컨테이너에서 받았어요. 모델 파일은 Ollama 라이브러리 대신 Docker Hub `ai/qwen3:4b-instruct-2507-q4_K_M`(같은 Qwen3 4B Instruct 2507 Q4_K_M GGUF)이에요. Mac에서 라이브러리 모델로 다시 돌리면 답 글자가 조금 다를 수 있어요.
- 임베딩은 Docker Hub `ai/qwen3-embedding:0.6b-q8_0` GGUF로 만든 `qwen3-embedding:0.6b`로 받았어요. 라이브러리 모델과 숫자가 조금 다를 수 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: RAG 1강 · 왜 RAG인가](../145-why-rag) · [커리큘럼](../README.md) · [다음: RAG 3강 · 문서 나누기 →](../147-chunking)

<!-- /curriculum:nav -->
