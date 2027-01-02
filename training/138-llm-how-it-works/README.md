# LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요

> 터미널에서 질문을 보내면서 언어 모델이 글을 이어 쓰는 과정을 확인해요. 답을 이루는 토큰을 세고, 모델이 다음 토큰으로 고려한 후보와 확률을 꺼내 봐요. 고르는 방식을 바꿔 답을 고정하거나 여러 개 받아 보고, 모르는 사실을 지어낼 때는 어떻게 할지도 정해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/138-llm-how-it-works/llm-how-it-works-slides.html) · [PDF 받기](https://axroadmap.com/decks/138-llm-how-it-works/llm-how-it-works-slides.pdf) | [로컬 LLM 시작하기 4강 · 실행 도구 고르기](../183-local-runtimes) | [LLM API와 프롬프팅 2강 · 파이썬에서 모델 부르기](../139-llm-first-call) |

<!-- /curriculum:top -->

> 모델의 답은 2027년 1월 2일에 CPU 4개짜리 Linux 서버의 Ollama 0.40.25와 `qwen3:4b-instruct-2507-q4_K_M`으로 받은 결과예요. 설치 확인, `ollama ps`, 오류 메시지는 Mac에서 받았어요. 답과 걸린 시간은 컴퓨터마다 달라요.

## 학습 목표

- 같은 질문을 여러 번 보내 답이 달라지는 것을 확인하고, 그 이유를 다음 토큰의 확률로 설명해요.
- `--verbose`로 토큰의 수를 확인하고, `logprobs`로 다음 토큰의 후보와 확률을 꺼내요.
- `temperature`와 `seed`로 답을 고정하거나 여러 가지로 받아요.
- 컨텍스트 창의 크기를 확인하고, 그 안에 무엇이 들어가는지 말해요.
- 모델이 지어낸 답을 찾아내고, 모델에 맡길 일과 코드로 할 일을 나눠요.

## 시작하기 전에

| 필요한 것 | 배운 강의 |
| --- | --- |
| 터미널에서 폴더를 옮기고 명령 실행하기 | [터미널과 Git 1강](../01-linux-terminal) |
| `uv run`으로 파이썬 파일 실행하기 | [터미널과 Git 10강](../09-python-uv) |
| `curl`로 요청 보내기 | [Docker와 데이터베이스 3강](../31-nginx-basics) |
| JSON에서 이름과 값 읽기 | [자바스크립트 7강](../72-js-json) |
| Ollama 설치하고 모델 받기 | [로컬 LLM 시작하기 1강](../180-why-local-llm) |

### Ollama 확인

이 과목에서는 로컬 LLM 시작하기 1강에서 받은 `qwen3:4b-instruct-2507-q4_K_M`(약 2.5GB)을 계속 써요. 아직 설치하지 않았다면 그 강의의 실습 1번과 2번을 먼저 해요.

```bash
ollama --version
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

```
ollama version is 0.40.25
pulling b72accf9724e: 100% ▕██████████████████▏  487 B
verifying sha256 digest
writing manifest
success
```

모델을 이미 받은 Mac에서 다시 실행한 결과예요. 이때 `pull`은 파일이 그대로인지 확인만 하고 끝나요. 모델을 지웠다면 2.5GB를 다시 받느라 몇 분 걸려요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 같은 질문에 다른 답, 지어낸 운영 시간, 답이 만들어지는 순서 |
| 2 · 터미널에서 질문하기 | 6~8 | 설치와 모델 확인, 모델 이름 읽기, 디스크와 메모리에 있는 모델 |
| 3 · 토큰 세기 | 9~11 | 읽은 토큰과 쓴 토큰, 한국어와 영어 비교, 답을 토큰으로 나눈 모습 |
| 4 · 다음 토큰 고르기 | 12~16 | 토큰마다 달라지는 후보, `logprobs`, `temperature`와 `seed`, 0과 1.2 비교, 후보가 하나뿐인 질문 |
| 5 · 컨텍스트 창과 지어낸 답 | 17~18 | 한 번에 읽는 토큰 수, 모른다고 답하게 하기 |
| 6 · 비교와 오류 | 19~21 | 검색 엔진과 파이썬 함수 비교, 꺼진 서버, 잘못 적은 모델 이름 |
| 7 · 업무에 적용하기 | 22~23 | 소개 글 세 개 받아 고르기, 업무에 맞는 방법 정하기 |
| 정리 | 24~26 | 막힐 때 보는 표, 상황별 명령, 한 장 요약 |

## 핵심 개념

### 두 상담원이 같은 질문에 다른 답을 받은 상황 (3~4쪽)

쇼핑몰 "우리 문구"의 상담원 두 명이 답장 초안을 쓰려고 언어 모델에 질문을 보냈어요. "형광펜과 볼펜의 차이를 두 문장으로 알려 주세요."라고 똑같이 물었는데 답은 서로 달랐어요. 한쪽에는 볼펜이 "펜촉에서 물을 뿜어내는 방식"으로 글을 쓴다고 적혀 있었고, 다른 쪽에는 형광펜의 "페인트가 흐르는 방식"이 나왔어요. 둘 다 실제 펜과 맞지 않는 설명이에요.

주문한 상품을 찾아가는 수령 창구의 운영 시간도 물었어요. 모델은 "평일 9시부터 18시까지"라고 답했지만 실제로는 평일 오전 8시부터 오후 9시까지 열어요. 모델에 운영 시간을 알려 준 적이 없는데도 모른다는 말은 없었어요. 이 답을 그대로 보내면 저녁 7시에 올 수 있는 고객에게 창구가 닫혔다고 안내하게 돼요.

### 배우는 내용 (5쪽)

언어 모델은 앞의 글을 읽고 다음에 올 토큰을 하나씩 골라 글을 이어 써요. 토큰은 모델이 글을 읽고 쓰는 단위로, 낱말보다 짧을 때가 많아요. Ollama로 질문을 보내 토큰을 세고, 다음 토큰의 후보와 확률을 직접 꺼내 봐요.

```mermaid
flowchart TB
    Q["질문"] -->|"토큰으로 나누기"| T["지금까지의 글<br/>스프링노트 한 개는"]
    T -->|"확률 계산하기"| P["다음 토큰 후보<br/>#quot; 보#quot; 54%<br/>#quot; 일반#quot; 30%<br/>#quot; 대#quot; 11%"]:::hot
    P -->|"하나 고르기"| N["#quot; 보#quot;"]
    N -->|"글 끝에 붙이고 반복"| T
    N -->|"끝 토큰을 골랐을 때"| A["완성된 답"]
```

"스프링노트 한 개 얼마예요?"라고 물었을 때 실제로 나온 후보예요. 토큰 하나를 쓸 때마다 후보와 확률을 새로 계산해요.

### 필요한 이유 (15~18쪽)

상담 초안처럼 고객에게 나가는 글에 모델을 쓰려면, 어떤 답이 달라지고 어떤 답이 틀리는지 구분해야 해요. 질문 세 가지를 보내 비교했어요.

| 질문 | 설정 | 받은 답 |
| --- | --- | --- |
| 새 상품 이름을 하나 지어 주세요 | `temperature` 0, 세 번 | 세 번 모두 "스마일버킷" |
| 새 상품 이름을 하나 지어 주세요 | `temperature` 1.2, 세 번 | 세 번 모두 다른 이름 |
| 4,500원짜리 스프링노트 3개의 가격은 얼마예요? | `temperature` 1.5, 세 번 | 세 번 모두 13500 |
| 수령 창구의 운영 시간은 언제예요? | 기본값, 한 번 | 실제와 다른 시간 |

상품 이름은 설정에 따라 같은 답으로 고정하거나 여러 가지로 받았어요. 운영 시간은 설정을 바꿔도 모델이 알 수 없으니 자료를 함께 보내야 해요. 이 차이를 모르면 `temperature`만 낮추고 틀린 운영 시간을 계속 안내할 수 있어요.

### 토큰으로 나누어 읽고 쓰기 (9~11쪽)

`--verbose`를 붙여 질문하면 읽은 토큰과 쓴 토큰의 수가 나와요. 스프링노트의 가격을 한국어로 물었을 때는 28개, 영어로 물었을 때는 20개를 읽었어요. 자주 나오는 글자 묶음을 토큰 하나로 정해 두는데, 학습한 글에 영어가 많아서 영어 단어는 통째로 토큰 하나일 때가 많아요. 한국어는 보통 한두 글자씩 나뉘고, 한 글자가 둘로 나뉘기도 해요.

모델이 쓴 "스프링노트 한 개는 보통 5,000~10,000원 정도에요."는 토큰 28개로 나뉘어요. 앞부분은 `스` `프` `링` `노` `트` ` 한` ` 개` `는`이고, 띄어쓰기는 뒤에 오는 낱말에 붙어요. 답이 끝났다는 표시도 토큰 하나로 세어서 `--verbose`에는 29개라고 나와요.

숫자 `5,000`은 `5` `,` `0` `0` `0`이에요. 모델은 금액도 한 자리씩 골라 적으니, 긴 계산에서는 한 자리만 다르게 골라도 금액이 틀려요. 토큰이 늘면 답도 늦어져요. 이 서버에서는 1초에 18개쯤 썼어요. 클라우드 모델은 읽은 토큰과 쓴 토큰으로 요금을 계산하고, 이 계산은 [LLM 운영 1강](../170-llm-cost)에서 해 봐요.

### 다음 토큰 고르기 (12~16쪽)

위의 답을 쓰는 동안 모델이 계산한 후보 가운데 네 곳을 골랐어요.

| 지금까지 쓴 글 | 다음 토큰의 후보와 확률 | 고른 토큰 |
| --- | --- | --- |
| 스프링노트 한 개는 | ` 보` 54%, ` 일반` 30%, ` 대` 11% | ` 보` |
| 스프링노트 한 개는 보 | `통` 100% | `통` |
| 스프링노트 한 개는 보통(뒤의 빈칸까지) | `5` 93%, `1` 5%, `3` 2% | `5` |
| …10,000원 정도 | `에` 42%, `입니다` 33%, `예` 11% | `에` |

둘째 줄은 후보가 사실상 하나라서 몇 번을 물어도 같은 토큰이 나와요. 첫째 줄이나 마지막 줄처럼 확률이 나뉘면 물을 때마다 다른 토큰을 고를 수 있고, 그 뒤의 문장도 달라져요. 두 상담원이 받은 답도 이런 곳에서 갈라졌어요.

마지막 줄에서는 맞춤법에 맞는 "정도예요"로 이어지는 `예`가 11%에 그쳤고, 모델은 `에`를 골라 "정도에요"라고 썼어요. 확률은 학습한 글을 바탕으로 이어질 만한 정도를 계산한 값이라서, 확률이 가장 높은 토큰도 틀린 말일 수 있어요.

확률대로 고를지, 가장 높은 것만 고를지는 `temperature`로 정해요. 0이면 확률이 가장 높은 토큰만 고르고, 값을 올리면 확률이 낮은 토큰도 더 자주 골라요. 값을 정하지 않으면 모델에 적힌 기본값을 써요. 이 모델의 기본값은 0.7이고 `ollama show`로 확인해요. 상담원들이 아무 설정도 바꾸지 않았는데 답이 달랐던 이유예요.

`seed`는 무작위로 고를 때 쓰는 시작 번호예요. 번호가 같으면 `temperature`가 0이 아니어도 [같은 질문에 같은 답을 만들어요](https://github.com/ollama/ollama/blob/v0.40.25/docs/modelfile.mdx). 내 컴퓨터에서 실행하는 Ollama 이야기이고, 클라우드 모델은 `temperature`가 0이어도 [답이 조금 달라질 수 있어요](https://platform.claude.com/docs/en/about-claude/glossary).

### 컨텍스트 창과 지어낸 답 (17~18쪽)

모델이 한 번에 볼 수 있는 토큰 수를 컨텍스트 창이라고 해요. 지켜야 할 규칙, 앞에서 나눈 대화, 함께 보낸 자료, 질문, 모델이 쓸 답까지 모두 이 안에 들어가야 하고, 넘친 글은 모델이 읽지 못해요. 이 모델은 262,144토큰까지 볼 수 있지만, Ollama는 그래픽 메모리가 24GB보다 작으면 [4,096토큰만 열어요](https://docs.ollama.com/context-length). 창을 크게 열수록 메모리를 많이 쓰기 때문이에요.

학습한 글에 없는 사실을 물어도 모델은 그 자리에 어울리는 토큰을 골라 문장을 끝내요. 수령 창구의 운영 시간을 모르면서 "평일 9시부터 18시까지예요"라고 쓴 것도, 운영 시간을 안내하는 글에 흔히 나오는 말을 이어 쓴 거예요. 이렇게 사실과 다른 내용을 그럴듯하게 쓰는 것을 환각이라고 해요.

질문 끝에 "모르면 지어내지 말고 모른다고 답해 주세요."를 더하자 "모릅니다."라는 답이 왔어요. 틀린 안내는 막았지만 고객이 알고 싶은 시간은 여전히 답하지 못해요. 맞게 답하려면 매뉴얼에서 운영 시간을 찾아 질문과 함께 보내야 해요. 이 방법을 RAG라고 하고 [RAG 1강](../145-why-rag)부터 배워요.

### 실무에서 쓰는 방식 (23쪽)

| 연습에서 한 것 | 회사에서 더하는 것 | 없으면 생기는 일 | 직접 해 보기 |
| --- | --- | --- | --- |
| 운영 시간을 모델에 바로 묻기 | 가격, 재고, 운영 시간은 데이터베이스나 문서에서 읽어 질문에 넣어요 | 지어낸 가격과 시간이 고객에게 나가요 | 실습 5번의 질문 앞에 "수령 창구는 평일 오전 8시부터 오후 9시까지 열어요."를 적고 답을 비교해 보세요 |
| 질문을 터미널에 바로 입력하기 | 프롬프트(모델에 보내는 글), 모델 이름, 설정을 파일로 저장하고 Git에 커밋해요 | 답이 나빠져도 무엇을 바꿨는지 찾지 못해요 | 실습 4번의 JSON을 `name.json`에 저장하고 `-d @name.json`으로 보내 보세요 |
| 답을 눈으로 비교하기 | 반드시 들어가야 할 값이 답에 있는지 코드로 검사해요 | 뜻이 같은 답도 글자가 다르다고 실패로 처리해요 | 답이 `answer`에 있을 때 13500이 들어 있는지 확인하는 조건을 적어 보세요 |

모른다고 답해도 된다고 미리 적어 주는 방법은 [Anthropic 문서](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)에도 나와요. 틀린 정보가 크게 줄지만 모두 없어지지는 않으니, 중요한 정보는 따로 확인하라고 안내해요. 프롬프트를 고친 뒤 나아졌는지 재는 방법은 [6강](../143-prompt-eval-injection)에서, 버전을 나눠 배포하는 방법은 [LLM 운영 5강](../174-versioning-deploy)에서 다뤄요.

### 장단점 (19쪽)

| 방법 | 장점 | 단점 |
| --- | --- | --- |
| 검색 엔진 | 답이 적힌 문서와 출처를 볼 수 있어요 | 찾은 문서를 사람이 읽고 골라야 해요 |
| 파이썬 함수 | 같은 값을 넣으면 항상 같은 결과가 나와요 | 미리 코드로 적어 둔 일만 해요 |
| 언어 모델 | 고객이 자유롭게 쓴 글을 읽고, 요약하고, 새 글을 써요 | 답이 달라질 수 있고, 모르는 사실도 지어내요. 쓴 토큰만큼 시간이나 요금이 들어요 |

### 선택 기준 (22~23쪽)

- 주문 금액과 재고 수처럼 틀리면 안 되는 값은 파이썬으로 계산해요. 13500은 여섯 번 물어 모두 맞혔지만, 더 긴 계산도 맞힌다는 보장은 없어요.
- 새 상품 이름이나 소개 글은 `temperature`를 1 안팎으로 두고 여러 개를 받아요. 모델은 공책 소개에 "봄의 첫 향기"라고 쓰기도 하니 사람이 읽고 골라요.
- 리뷰를 좋음과 나쁨으로 나누는 것처럼 정해진 답에서 고르는 일은 `temperature`를 0으로 두어요.
- 운영 시간과 환불 규정처럼 우리 쇼핑몰에만 있는 사실은 자료를 찾아 질문과 함께 보내요.

## 실습

macOS는 터미널, Windows는 Git Bash에서 실행해요. PowerShell에서는 여러 줄로 적은 `curl`이 그대로 실행되지 않아요.

### 1. 같은 질문 두 번 보내기 (3쪽)

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M "형광펜과 볼펜의 차이를 두 문장으로 알려 주세요."
```

```
형광펜은 색이 매우 밝고 눈에 띄게 나타나며, 문서나 그림에 뚜렷한 색상을 강조하는 데 사용됩니다. 반면, 볼펜은 펜촉에서 물을 뿜어내는 방식으로 글을 쓰며, 텍스트나 노트를 자연스럽고 매끄럽게 기록하는 데 적합합니다.
```

같은 명령을 한 번 더 실행해요.

```
형광펜은 색이 강렬하고, 특정 색을 강조해 보이게 하며, 빠르게 펜을 사용할 때 편리하지만, 페인트가 흐르는 방식으로 끝이 날 수 있습니다.
볼펜은 펜촉이 부드럽고, 글씨가 자연스럽게 쓰일 수 있으며, 펜이 오래 지속되며, 페이지에 더 깊이 묻히는 특징이 있습니다.
```

두 답에서 서로 다른 설명과 사실이 아닌 설명을 찾아 표시해 보세요.

### 2. 토큰 수 세기 (9~10쪽)

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M --verbose "스프링노트 한 개 얼마예요? 한 문장으로 답해 주세요."
```

```
스프링노트 한 개는 보통 5,000~10,000원 정도에요.

    total duration:       2.112306664s
load duration:        557.874µs
prompt eval count:    28 token(s)
prompt eval cached:   3 token(s)
prompt eval duration: 447.485ms
prompt eval rate:     55.87 tokens/s
eval count:           29 token(s)
eval duration:        1.653727s
eval rate:            17.54 tokens/s
```

`prompt eval count`가 읽은 토큰, `eval count`가 쓴 토큰이에요. 짧은 질문인데 28개인 것은 대화의 시작과 끝을 알리는 토큰도 함께 들어가기 때문이에요. 같은 뜻의 영어 질문도 보내 보세요.

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M --verbose "How much is one spiral notebook? Answer in one sentence."
```

`prompt eval count`는 20개, `eval count`는 26개가 나왔어요.

### 3. 다음 토큰 후보 꺼내기 (13쪽)

요청에 `"logprobs": true`와 `"top_logprobs": 5`를 넣으면, 답의 토큰마다 확률이 높은 후보 다섯 개가 함께 와요. 연습 폴더부터 만들어요.

```bash
mkdir ~/llm-lab
cd ~/llm-lab
```

폴더에 `top_tokens.py`를 만들고 아래 코드를 넣어요. [완성 파일](./src/top_tokens.py)도 있어요.

```python
import json
import math

# curl로 받은 answer.json에서 첫 토큰의 후보와 확률을 출력해요.
with open("answer.json", encoding="utf-8") as f:
    data = json.load(f)

first = data["logprobs"][0]
print("고른 토큰:", repr(first["token"]))
for cand in first["top_logprobs"]:
    # logprob은 확률에 로그를 씌운 값이에요. math.exp로 다시 확률로 바꿔요.
    print(f"  {repr(cand['token']):>6}  {math.exp(cand['logprob']):.1%}")
```

같은 폴더에서 요청을 보내 답을 `answer.json`에 저장하고 파일을 실행해요.

```bash
curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "문구 쇼핑몰에서 제일 많이 팔리는 상품 이름 하나만 답하세요."}],
  "stream": false,
  "logprobs": true,
  "top_logprobs": 5,
  "options": {"temperature": 0}
}' > answer.json
uv run top_tokens.py
```

```
고른 토큰: '마'
     '마'  7.9%
     '스'  7.5%
    '스타'  5.0%
     '아'  3.6%
     '가'  3.3%
```

상품 이름의 첫 토큰이에요. 답이 될 만한 상품이 많아서 1등도 7.9%이고, 다섯 후보를 모두 더해도 27.3%예요. 나머지 확률은 여기에 나오지 않은 토큰들이 나눠 가졌어요. `temperature`를 0으로 정했으니 차이가 0.4%포인트여도 1등인 '마'를 골라요.

### 4. temperature 바꾸기 (14~15쪽)

`ollama run`에는 `temperature`를 정하는 옵션이 없어서 서버에 직접 요청을 보내요. 뒤에 붙인 `python -m json.tool`은 한 줄로 온 JSON을 여러 줄로 나눠 출력하고, `--no-ensure-ascii`는 한글을 `\uC6B0` 같은 코드로 바꾸지 않게 해요.

```bash
curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b-instruct-2507-q4_K_M",
  "messages": [{"role": "user", "content": "우리 문구 쇼핑몰 새 상품 이름을 하나만 지어 주세요. 이름만 답하세요."}],
  "stream": false,
  "options": {"temperature": 0, "seed": 7}
}' | uv run python -m json.tool --no-ensure-ascii
```

```
{
    "model": "qwen3:4b-instruct-2507-q4_K_M",
    "created_at": "2027-01-02T14:57:14.092011755Z",
    "message": {
        "role": "assistant",
        "content": "스마일버킷"
    },
    "done": true,
    "done_reason": "stop",
    "total_duration": 902165579,
    "load_duration": 908484,
    "prompt_eval_count": 34,
    "prompt_eval_cached_count": 3,
    "prompt_eval_duration": 591191000,
    "eval_count": 6,
    "eval_duration": 305774000
}
```

같은 요청을 세 번 보내 이름이 같은지 확인해요. 그다음 `options` 줄을 아래처럼 바꿔 세 번 더 보내요. `"seed": 7`도 지워요.

```json
  "options": {"temperature": 1.2}
```

두 경우 모두 `seed` 없이 세 번씩 보낸 결과예요.

```
temperature 0 · 1번째: 스마일버킷
temperature 0 · 2번째: 스마일버킷
temperature 0 · 3번째: 스마일버킷
temperature 1.2 · 1번째: 시선을 사로잡는 그림자
temperature 1.2 · 2번째: 사랑의 풍선
temperature 1.2 · 3번째: 즐거운 토요일
```

`"seed": 7`을 남기고 1.2로 세 번 보내면 어떻게 될지 먼저 예상한 다음 확인해 보세요. 시작 번호가 같아서 세 번 모두 같은 이름이 나와요.

### 5. 지어낸 답 확인하기 (4, 18쪽)

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M "합정동 우리 문구 수령 창구 운영 시간이 몇 시부터 몇 시까지예요? 한 문장으로 답해 주세요."
```

```
합정동 우리 문구 수령 창구의 운영 시간은 평일 9시부터 18시까지예요.
```

실제 운영 시간은 평일 오전 8시부터 오후 9시까지예요. 모른다고 답해도 된다고 적어서 다시 물어요.

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M "합정동 우리 문구 수령 창구 운영 시간이 몇 시부터 몇 시까지예요? 모르면 지어내지 말고 모른다고 답해 주세요."
```

```
모릅니다.
```

### 6. 컨텍스트 창 크기 확인하기 (17쪽)

5번을 마치고 5분이 지나기 전에 실행해요. 모델을 한동안 쓰지 않으면 메모리에서 내려가 목록이 비어요.

```bash
ollama ps
```

```
NAME                             ID              SIZE      PROCESSOR          CONTEXT    RUNNER      UNTIL
qwen3:4b-instruct-2507-q4_K_M    7d17a4cf14ec    3.6 GB    29%/71% CPU/GPU    4096       llamacpp    4 minutes from now
```

`CONTEXT`가 지금 열어 둔 컨텍스트 창이에요. 강사의 Mac에서는 4,096이지만 그래픽 메모리가 24GB 이상이면 32,768, 48GB 이상이면 262,144로 열려요. 내 값이 다르면 이 과목에 나오는 4,096을 내 값으로 바꿔 읽어요. 모델이 볼 수 있는 가장 큰 크기와 기본 `temperature`는 `ollama show qwen3:4b-instruct-2507-q4_K_M`에서 확인해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama run 모델 "질문"` | 질문 하나를 보내고 답을 받아요. 질문을 빼면 대화 화면이 열리고 `/bye`로 나가요 |
| `ollama run 모델 --verbose "질문"` | 답과 함께 토큰 수와 속도를 보여 줘요 |
| `ollama list` | 디스크에 받아 둔 모델을 보여 줘요 |
| `ollama ps` | 메모리에 올라온 모델과 컨텍스트 창의 크기를 보여 줘요 |
| `ollama show 모델` | 모델의 크기, 가장 큰 컨텍스트 창, 기본 설정을 보여 줘요 |
| `curl http://localhost:11434/api/chat -d '{…}'` | `temperature` 같은 설정을 넣어 서버에 직접 요청해요 |

## 문제 해결

| 메시지나 증상 | 원인 | 해결 |
| --- | --- | --- |
| `Error: could not connect to ollama server, run 'ollama serve' to start it` | Ollama 서버가 꺼져 있어요 | macOS는 `brew services start ollama`를 실행하고, Windows는 시작 메뉴에서 Ollama를 켜요 |
| `Error: pull model manifest: file does not exist` | 모델 이름이 틀렸거나 아직 받지 않은 모델이에요 | `ollama list`에서 이름을 확인하고, 없으면 `ollama pull`로 받아요 |
| 답이 아주 느려요 | 모델이 메모리에 다 들어가지 않아요 | 다른 프로그램을 닫아요. 그래도 느리면 아래의 작은 모델을 써요 |

더 작은 `qwen3:1.7b`는 답하기 전에 생각하는 글을 먼저 쓰는 모델이에요. `ollama run --think=false qwen3:1.7b "질문"`으로 그 글을 꺼요. 답과 토큰 수는 이 강의와 달라지고, 다음 강의부터 코드의 `MODEL`도 이 이름으로 바꿔야 해요.

## 강사용

<details>
<summary>출력 다시 받기와 파일 구조</summary>

```bash
uv run --with ollama tools/gen_responses.py
uv run --with ollama tools/gen_slides_extra.py
python3 tools/practice.py
python3 tools/gen.py slides
python3 ../tools/blindcheck.py slides
node ../tools/build_player.js slides llm-how-it-works-slides.html
node ../tools/export.js slides llm-how-it-works-slides.pdf
```

- `gen_responses.py`는 README의 출력(`tools/out/138-01`~`138-12`)을, `gen_slides_extra.py`는 슬라이드에서 쓰는 `ollama list`, `ps`, `show`, 소개 글, 계산 질문, 답의 토큰(`138-13`~`138-18`)을 받아요.
- 2027-01-02에 GitHub Actions의 Linux 서버(CPU 4개)에서 Ollama 0.40.25 컨테이너로 받았어요. `138-01`, `138-09`, `138-10`, `138-14`는 2026년 12월에 Mac에서 받은 값을 그대로 두었어요. 다시 받으면 이 네 파일이 바뀌니 `git diff`로 확인해요. 같은 모델이어도 두 컴퓨터의 `ollama list` ID는 달라요.
- 문서는 2027-01-03에 확인했어요. Ollama의 [설정 값](https://github.com/ollama/ollama/blob/v0.40.25/docs/modelfile.mdx)과 [컨텍스트 창](https://docs.ollama.com/context-length), Anthropic의 [용어집](https://platform.claude.com/docs/en/about-claude/glossary)과 [환각 줄이기](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)예요.
- 꺼진 서버의 오류는 서버를 끄는 대신 아무도 쓰지 않는 주소로 요청해서 받아요. Windows에서는 실행해 보지 못했어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: 로컬 LLM 시작하기 4강 · 실행 도구 고르기](../183-local-runtimes) · [커리큘럼](../README.md) · [다음: LLM API와 프롬프팅 2강 · 파이썬에서 모델 부르기 →](../139-llm-first-call)

<!-- /curriculum:nav -->
