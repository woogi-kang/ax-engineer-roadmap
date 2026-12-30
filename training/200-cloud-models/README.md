# AWS와 GCP 9강 · 모델 빌려 쓰기

> 지금까지 모델은 내 컴퓨터의 Ollama가 돌렸어요. Amazon Bedrock과 GCP의 Gemini platform은 큰 모델을 토큰 값만 받고 빌려줘요. 부르는 코드는 거의 같아요. 바뀌는 것은 주소, 키, 모델 이름 세 가지예요. 이번에는 코드에서 이 세 줄을 밖으로 빼고, 어느 회사의 모델을 어느 나라에서 돌릴지 고르는 기준을 배워요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/200-cloud-models/cloud-models-slides.html) · [PDF 받기](https://axroadmap.com/decks/200-cloud-models/cloud-models-slides.pdf) | [AWS와 GCP 8강 · 권한과 비밀 값](../199-cloud-iam-secrets) | [AWS와 GCP 10강 · 에이전트를 클라우드에 올리기](../201-cloud-agents) |

<!-- /curriculum:top -->

> 기본 실습은 로컬 모델로 해요. Bedrock과 Gemini platform을 실제로 부르는 것은 계정이 있는 사람의 선택이에요. Anthropic API 키는 쓰지 않아요.

## 학습 목표

- 로컬 모델에서 클라우드 모델로 옮길 때 바뀌는 세 가지를 코드 밖으로 빼요.
- 모델 회사와 직접 계약하는 것과 클라우드에서 빌리는 것의 차이를 말해요.
- 질문이 어느 나라에서 처리되는지 확인하고, 처리 지역을 정해야 하는 때를 알아요.
- 키 대신 권한과 임시 토큰을 쓰는 까닭을 설명해요.
- 에이전트가 고친 코드에서 빠뜨린 줄을 찾아요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| `OpenAI` 클라이언트로 Ollama 부르기 | LLM API와 프롬프팅 |
| 입력 토큰과 출력 토큰 | LLM 운영 1강 |
| 신분과 권한, 임시 키 | 8강 |

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 옛 코드에서 바뀌는 세 곳, Bedrock과 Gemini platform, 모델 회사와 직접 계약하는 것과의 차이 |
| 2 · 세 가지를 코드 밖으로 | 6~8 | 환경 변수로 바꾼 `ask.py`, `local.env`로 실행, 파일을 안 줬을 때 |
| 3 · 클라우드로 바꾸면 | 9~13 | 파일 세 개 견주기, 모델 이름만 틀렸을 때, 이름 짓는 법, 모델 목록 화면과 사용 목적 내기, 두 콘솔에서 물어보기 |
| 4 · 어느 나라에서 처리되나요 | 14~17 | 리전 안과 지역 묶음과 전역, 두 리전에서 불러 본 결과, 보내는 글로 방식 정하기, 고르는 표 |
| 5 · 키와 권한 | 18~20 | 키 대신 붙이는 신분, 짧은 키와 긴 키, 오류 번호로 막힌 곳 찾기 |
| 6 · 같은 일을 에이전트에게 | 21~24 | 틀린 두 곳, 글자 그대로 들어간 키, 지워진 import와 남은 옛 줄, 사람이 하는 두 가지 |
| 정리 | 25~27 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

| | Amazon Bedrock | GCP Gemini platform |
| --- | --- | --- |
| 예전 이름 | 그대로예요 | Vertex AI |
| 자기 모델 | Nova | Gemini |
| 다른 회사 모델 | Claude, gpt-oss, Llama 등 | Claude, Llama 등 |
| 권한 | IAM 정책 | IAM 역할 |
| 키 | Bedrock API 키, 또는 역할의 임시 키 | 한 시간짜리 토큰 |

**왜 모델 회사에 바로 가지 않나요?** 회사마다 가입하고 키를 받는 대신, 이미 쓰는 클라우드의 권한과 청구서를 그대로 써요. 확인한 Claude 모델은 Bedrock과 Gemini platform의 토큰 값이 같았어요. 대신 새 모델이 늦게 들어오거나 일부 기능이 없을 수 있어요.

**어느 나라에서 처리되나요?** 세 가지 방식이 있어요.

| 방식 | 뜻 | 고르는 때 |
| --- | --- | --- |
| 리전 안 | 서울에 보낸 질문을 서울에서 처리해요 | 개인 정보처럼 나라 밖으로 못 보내는 데이터 |
| 지역 묶음 | 아시아의 여러 리전 가운데 한 곳에서 처리해요 | 멀지 않은 곳이면 괜찮을 때 |
| 전역 | 전 세계에서 빈 곳이 처리해요 | 공개된 글, 연습 |

최신 모델일수록 전역만 될 때가 많아요. 처리할 지역을 정하면 값이 조금 더 붙는 모델도 많아요. 공식 문서에는 `gpt-oss-120b`가 서울 리전 안에서도 된다고 적혀 있어요. 그런데 2026-12-30에 강사 계정에서 부르니 서울은 답이 오지 않았고 도쿄는 바로 답했어요. 그래서 이 강의의 예시는 도쿄 주소예요. 정한 지역은 실제로 한 번 불러 보고 확인해요.

## 실습

[project](./project)를 옮겨요.

```bash
mkdir -p ~/practice && cp -r project ~/practice/cloud-models
cd ~/practice/cloud-models
uv init --bare
uv add openai
```

### 1. 바뀌는 세 가지를 밖으로

[ask.py](./project/ask.py)는 주소, 키, 모델 이름을 모두 환경 변수에서 읽어요.

```python
import os

from openai import OpenAI

client = OpenAI(base_url=os.environ["MODEL_URL"], api_key=os.environ["MODEL_KEY"])

answer = client.chat.completions.create(
    model=os.environ["MODEL_NAME"],
    messages=[
        {"role": "system", "content": "동아리 모집 안내예요. 한 문장으로 답해요. 모집은 3월 2일부터 13일까지예요."},
        {"role": "user", "content": "모집은 언제까지예요?"},
    ],
)
print(answer.choices[0].message.content)
print(answer.usage.prompt_tokens, answer.usage.completion_tokens)
```

`local.env`에는 로컬 모델의 값이 있어요. 마지막 줄은 입력과 출력 토큰 수예요.

```bash
cat local.env
uv run --env-file local.env ask.py
```

```
MODEL_URL=http://localhost:11434/v1
MODEL_KEY=ollama
MODEL_NAME=qwen3:4b-instruct-2507-q4_K_M
```

```
모집은 3월 13일까지예요.
57 15
```

### 2. 클라우드로 바꾸면

코드는 그대로 두고 파일만 바꿔요. Bedrock은 이래요. 주소의 `ap-northeast-1`이 도쿄예요.

```text
MODEL_URL=https://bedrock-mantle.ap-northeast-1.api.aws/v1
MODEL_KEY=여기에_Bedrock_API_키
MODEL_NAME=openai.gpt-oss-120b
```

GCP는 이래요. 키 자리에 한 시간 뒤 끝나는 토큰이 들어가요.

```text
MODEL_URL=https://aiplatform.googleapis.com/v1/projects/프로젝트_ID/locations/global/endpoints/openapi
MODEL_KEY=여기에_한_시간짜리_토큰
MODEL_NAME=google/gemini-3.5-flash
```

세 가지를 하나라도 빠뜨리면 안 돼요. 모델 이름만 안 바꿨을 때를 로컬에서 흉내 내 봐요. `local.env`를 `wrong.env`로 복사하고, 모델 이름을 그 서버에 없는 이름으로 바꿔요.

```bash
cp local.env wrong.env
```

```text
MODEL_NAME=openai.gpt-oss-120b
```

```bash
uv run --env-file wrong.env ask.py
```

긴 오류의 마지막 줄이에요.

```
openai.NotFoundError: Error code: 404 - model 'openai.gpt-oss-120b' not found
```

서버에 닿았는데 그런 모델이 없다는 답이에요. 모델마다 이름 짓는 법이 달라요. Ollama는 `이름:크기`, 이 주소의 Bedrock은 `회사.이름`, Gemini platform은 `회사/이름`이에요.

### 3. 계정이 있다면 (선택)

시작하기 전에 2강의 한도나 예산 알림부터 걸어요. AWS에서 도쿄나 서울처럼 리전을 고르려면 고급(advanced) 가입 계정이어야 해서, 지출 한도 대신 예산 알림을 걸어요. 값은 `bedrock.env.example`과 `gcp.env.example`을 복사해 채워요.

- **Bedrock**: 콘솔의 리전을 도쿄로 바꾼 뒤 Bedrock API 키를 짧은 기한으로 만들어요. 짧은 키는 만든 리전에서만 쓸 수 있어요. API 키로 부르려면 `bedrock-mantle:CreateInference`와 `bedrock-mantle:CallWithBearerToken`이 필요해요. `ask.py`는 키를 받는 코드라서, 서버에서는 붙인 역할로 짧은 키를 만들어 넣어요. 그때도 두 권한이 모두 필요해요.
- **주소가 두 가지예요**: 문서에는 `bedrock-runtime`으로 시작하는 주소도 있어요. 지금 AWS가 권하는 쪽이에요. 그쪽은 모델 이름이 `openai.gpt-oss-120b-1:0`처럼 버전까지 붙고, 권한도 `bedrock:InvokeModel`이에요. 이 강의는 가까운 도쿄에서 답이 깨끗하게 온 `bedrock-mantle`을 써요. 주소와 모델 이름은 같은 쪽 것끼리 써요.
- **Bedrock의 Claude**: Claude Opus 4.7보다 먼저 나온 모델(Sonnet 4.6, Haiku 4.5 등)은 모델 목록 화면의 `Submit use case details`에서 사용 목적을 계정마다 한 번 내야 부를 수 있어요. 적은 내용은 Anthropic에도 전해져요([모델 접근 안내](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html), 2026-12-28 확인).
- **Gemini platform**: `gcloud auth print-access-token`이 한 시간짜리 토큰을 보여 줘요.

```bash
uv run --env-file bedrock.env ask.py
```

두 `.env` 파일은 5강처럼 `.gitignore`와 `.dockerignore`에 넣어요. 서버에 올릴 때는 키 파일을 쓰지 않고, 서버에 역할이나 서비스 계정을 붙여요(8강).

### 4. 무엇을 고르나요

| 상황 | 고를 것 |
| --- | --- |
| 연습이거나 데이터를 밖에 못 보내요 | 로컬 모델 |
| 회사가 이미 클라우드를 써요 | 그 클라우드의 모델 서비스 |
| 데이터가 한국 안에서만 처리돼야 해요 | 서울에서 실제로 답하는 것을 확인한 모델 |
| 갓 나온 모델을 바로 써야 해요 | 모델 회사의 API |

서버와 모델이 같은 회사일 필요는 없어요. 토큰 값은 12강 견적에서 서버 값과 함께 봐요.

### 5. 같은 일을 에이전트에게

주소와 키가 코드에 박힌 옛 `ask.py`를 Bedrock으로 바꾸게 했어요. 부탁에 주소, 모델 이름, 환경 변수 이름을 모두 적어 줬어요. 세 번 돌렸고, 그중 첫 번째 결과예요.

```python
from openai import OpenAI

client = OpenAI(base_url="https://bedrock-mantle.ap-northeast-1.api.aws/v1", api_key="${AWS_BEARER_TOKEN_BEDROCK}")

answer = client.chat.completions.create(
    model="qwen3:4b-instruct-2507-q4_K_M",
    messages=[{"role": "user", "content": "모집은 언제까지예요?"}],
)
print(answer.choices[0].message.content)
```

에이전트는 "Amazon Bedrock으로 수정했습니다"라고 답했어요. 틀린 곳이 두 군데예요. 읽기 전에 먼저 찾아봐요.

1. `api_key`에 환경 변수의 값이 아니라 `${AWS_BEARER_TOKEN_BEDROCK}`이라는 글자가 그대로 들어가요. 파이썬 문자열은 이것을 풀어 주지 않아요.
2. `model`이 로컬 모델 이름 그대로예요. 부탁했는데 빠뜨렸고, 답에는 "다른 줄은 그대로 유지했습니다"라고 적었어요.

나머지 두 번도 `model`을 안 바꿨고, 환경 변수를 읽는 코드를 쓰지 못했어요. 그래서 바꿀 줄 세 개를 글자까지 적어 `CLAUDE.md`에 넣고 다시 시켰어요. 또 세 번 돌렸어요. 첫 번째는 주소, 키, 모델 이름이 적어 준 글자 그대로 들어갔어요. 그런데 맨 위가 이렇게 됐어요.

```python
import os
client = OpenAI(base_url="https://bedrock-mantle.ap-northeast-1.api.aws/v1", api_key=os.environ["AWS_BEARER_TOKEN_BEDROCK"])
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
```

돌려 보면 바로 멈춰요.

```
NameError: name 'OpenAI' is not defined
```

`import os`를 넣어 달라고 했더니, 원래 있던 `from openai import OpenAI`를 지우고 그 자리에 넣었어요. 옛 `client` 줄도 그대로 남았어요. `import`만 되살리면 아래 줄이 이겨서 질문이 Bedrock이 아니라 내 컴퓨터로 가고, 2절에서 본 404가 나와요. 그런데 에이전트의 답에는 옛 줄이 없는 깨끗한 코드가 적혀 있었어요.

두 번째는 화면에 보인 줄 번호까지 파일에 적어 넣어 코드가 깨졌어요. 세 번째는 파일을 한 글자도 못 고쳤어요. 결과는 모두 다른데 세 번 모두 다 고쳤다고 답했어요.

사람은 고친 줄을 `git diff`로 보고, 실제로 한 번 불러 봐요. 이 강의처럼 바뀌는 값을 처음부터 코드 밖에 두면, 에이전트가 코드를 고칠 일도 없어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `uv run --env-file 파일 ask.py` | 파일에 적은 환경 변수로 실행해요 |
| `gcloud auth print-access-token` | 한 시간짜리 토큰을 보여 줘요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `KeyError: 'MODEL_URL'` | `--env-file`을 빼먹었어요 | `uv run --env-file local.env ask.py` |
| `model … not found` | 모델 이름이 그 서버의 것이 아니에요 | `MODEL_NAME`을 그 서버의 이름으로 바꿔요 |
| `NameError: name 'OpenAI' is not defined` | `from openai import OpenAI` 줄이 지워졌어요 | 그 줄을 되살려요 |
| `401` | 키가 틀렸거나 GCP 토큰이 한 시간을 넘겼어요 | 새 토큰을 만들어요 |
| `403`, `AccessDeniedException` | 신분에 그 모델을 부를 권한이 없어요 | `bedrock-mantle:CreateInference`를 더해요. API 키로 부르면 `bedrock-mantle:CallWithBearerToken`도 더해요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```bash
bash tools/demo.sh
python3 tools/gen.py slides
```

- `demo.sh`는 1절, 2절, 5절의 출력을 `tools/out/200-NN.txt`에 다시 받아요. Ollama가 켜져 있고 모델이 있어야 해요. 에이전트가 고친 기록은 `200-agent-short.txt`(짧은 부탁)와 `200-agent.txt`(줄을 적어 준 부탁)에, 세 번씩의 기록과 고친 파일은 이름 끝에 `-runs`가 붙은 파일에 있고, 덱의 코드는 이 기록에서 와요. Ollama 0.40.26, `qwen3:4b-instruct-2507-q4_K_M`으로 2026-12-28에 받았어요. 5절은 2026-12-30에 다시 받았고, `num_ctx`를 32768로 둔 같은 모델을 썼어요.
- Bedrock은 2026-12-30에 강사 계정에서 불러 봤어요. `bedrock-mantle` 주소는 도쿄, 버지니아, 오리건에서 답했고 서울은 150초를 기다려도 답이 없었어요. `bedrock-runtime` 주소는 버지니아와 오리건에서 답했지만 답 앞에 생각한 글이 붙었고, 서울은 모델 이름이 틀렸다고 했어요. 수업 전에 서울을 다시 불러 보고, 되면 예시를 서울로 바꿔요.
- GCP의 OpenAI 호환 주소는 문서로만 확인했어요(2026-12-28). 콘솔에서 물어본 화면은 있어요. [Bedrock의 주소와 API](https://docs.aws.amazon.com/bedrock/latest/userguide/endpoints.html), [gpt-oss-120b](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-oss-120b.html), [Gemini platform의 OpenAI 호환 주소](https://docs.cloud.google.com/gemini/platform/models/start/openai), [인증](https://docs.cloud.google.com/gemini/platform/models/migrate/openai/auth-and-credentials)
- 모델 목록은 몇 달 만에 바뀌어요. 수업 전에 `gemini-3.5-flash`와 `gpt-oss-120b`가 아직 있는지 봐요.
- 덱의 콘솔 화면은 2026-12-28과 12-30에 강사 계정에서 찍었어요. 계정 번호와 프로젝트 ID는 자르거나 가렸고, 자른 그림은 `tools/out/shots/`에 있어요.

</details>

---

<!-- curriculum:nav -->

[← 이전: AWS와 GCP 8강 · 권한과 비밀 값](../199-cloud-iam-secrets) · [커리큘럼](../README.md) · [다음: AWS와 GCP 10강 · 에이전트를 클라우드에 올리기 →](../201-cloud-agents)

<!-- /curriculum:nav -->
