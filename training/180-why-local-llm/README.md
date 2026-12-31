# 로컬 LLM 시작하기 1강 · 로컬 LLM은 언제 쓰나요

> 언어 모델을 내 컴퓨터에 받아 터미널에서 물어봐요. 와이파이를 끄고도 답이 나오는지 확인한 다음, 어떤 일을 내 컴퓨터에 맡기고 어떤 일을 클라우드에 맡길지 다섯 가지 질문으로 골라요. 터미널과 Git 1강의 터미널, Docker와 데이터베이스 3강의 `curl`을 이어서 써요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/180-why-local-llm/why-local-llm-slides.html) · [PDF 받기](https://axroadmap.com/decks/180-why-local-llm/why-local-llm-slides.pdf) | [FastAPI 31강 · 요청 모델에 규칙 적기](../231-fastapi-request-rules) | [로컬 LLM 시작하기 2강 · 모델은 어디서 찾나요](../181-find-models) |

<!-- /curriculum:top -->

> 터미널 출력은 2026-12-23에 Mac(M1 Max)의 Ollama 0.40.25와 `qwen3:4b-instruct-2507-q4_K_M`으로 실제로 받은 결과예요. 답 글자와 숫자는 컴퓨터마다 조금씩 달라요.

## 학습 목표

- Ollama를 설치하고 모델을 받아 `ollama run`으로 물어봐요.
- 받아 둔 모델과 메모리에 올라온 모델을 `ls`와 `ps`로 구분해요.
- 인터넷을 끊고 물어서, 답을 내 컴퓨터가 만든다는 것을 확인해요.
- 이름에 `cloud`가 붙은 모델은 로컬이 아니라는 것을 알아봐요.
- 다섯 가지 질문으로 모델을 돌릴 자리를 정하고 이유를 말해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 터미널에서 명령 치기 | 터미널과 Git 1강 |
| `curl 주소`로 요청 보내기 | Docker와 데이터베이스 3강 |

디스크에 3GB 넘게 비어 있어야 해요. 모델 파일이 약 2.5GB라 수업 전날 미리 받아 두면 좋아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1 · 들어가기 | 3~5 | 인터넷이 끊겨도 나온 답, 오가는 것의 차이, 모델을 돌리는 다섯 자리 |
| 2 · 설치하고 묻기 | 6~9 | 설치, `pull`, `run`, `ls`와 `ps` |
| 3 · 인터넷 없이 묻기 | 10~12 | 와이파이 끄고 묻기, 인터넷이 필요한 일, `cloud` 모델 |
| 4 · 자리 고르기 | 13~15 | 다섯 가지 질문, 내 PC와 클라우드 비교, 직접 챙길 것 |
| 5 · 오류와 함정 | 16~18 | 뜻이 틀린 안내문, 꺼진 서버, 틀린 이름 |
| 6 · 실제 상황 | 19~21 | 상담 메모, 행사장 계산대, 제안서 초안 |
| 정리 | 22~24 | 막힐 때 보는 표, 언제 쓰나요, 한 장 요약 |

## 핵심 개념

```mermaid
flowchart TB
    subgraph S["챗봇 사이트"]
        direction LR
        A["내 컴퓨터"] -->|"질문"| B["회사 서버의 모델"] -->|"답"| C["내 컴퓨터"]
    end
    subgraph L["로컬 LLM"]
        direction LR
        O["Ollama 라이브러리"] -->|"모델 파일 (한 번)"| P["내 컴퓨터<br/>안에서 질문하고 답해요"]:::hot
    end
    S ~~~ L
```

- **LLM**은 글을 이어 쓰는 모델이에요. 답을 만드는 원리는 다음 과목인 LLM API와 프롬프팅 1강에서 봐요.
- **로컬 LLM**은 모델 파일을 받아 내 컴퓨터에서 돌리는 방식이에요. 질문이 다른 회사 서버로 가지 않아요.
- **Ollama**는 모델 파일을 받고, 메모리에 올리고, 답을 받아 주는 프로그램이에요. 뒤에서 도는 서버와, 그 서버에 부탁하는 `ollama` 명령으로 나뉘어요.

모델을 돌리는 자리는 클라우드 API, 우리 서버, 내 PC, 휴대폰, 브라우저예요. 오늘은 내 PC만 써요.

자리를 고를 때는 위에서부터 차례로 물어요. 앞 질문에서 답이 정해지면 뒤 질문은 보지 않아도 돼요.

| 질문 | 답에 따라 |
| --- | --- |
| 밖에 보내도 되는 자료인가요? | 안 되면 내 PC나 우리 서버 |
| 인터넷이 없어도 돼야 하나요? | 그렇다면 내 PC, 휴대폰, 브라우저 |
| 작은 모델의 답으로 충분한가요? | 모자라면 클라우드 API의 큰 모델 |
| 하루에 몇 번, 몇 명이 쓰나요? | 여러 명이 함께면 우리 서버나 클라우드 |
| 요금과 기기값 중 무엇이 부담인가요? | 가끔 쓰면 요금 쪽이 가벼울 때가 많아요. 온종일 돌리면 기기값과 견줘요 |

로컬이 공짜이거나 저절로 안전한 것은 아니에요. 기기값과 전기료가 들고, 기록 파일과 로그에 남은 고객 정보는 직접 챙겨야 해요.

### 더 깊이 보기

[로컬 LLM과 인프라](https://axroadmap.com/ax/local/) 글에서는 모델 크기와 GPU 메모리, 동시에 들어오는 요청 수로 회사 서버에 모델을 둘지 판단해요.

## 실습

명령은 macOS 터미널에서 친 모양이에요. Windows는 설치만 PowerShell에서 하고, 나머지는 Git Bash나 PowerShell에서 같은 명령을 쳐요.

### 1. 설치하기

macOS는 Homebrew로 설치하고 서버를 켜 둬요.

```bash
brew install ollama
brew services start ollama
```

Windows는 winget으로 설치해요. 설치가 끝나면 서버가 저절로 켜져요.

```powershell
winget install --id Ollama.Ollama -e
```

버전이 나오면 설치된 거예요. 화면의 숫자가 더 높아도 괜찮아요.

```bash
ollama --version
```

```
ollama version is 0.40.25
```

### 2. 모델 받기

이 과정에서 계속 쓸 모델이에요. 처음에는 진행 막대가 나오고 몇 분 걸려요.

```bash
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

이미 받은 컴퓨터에서 다시 치면 마지막 세 줄이 이렇게 나와요.

```
verifying sha256 digest
writing manifest
success
```

### 3. 물어보기

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M "내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요."
```

```
내일은 가게가 쉰다는 안내문을 아래처럼 한 문장으로 쓸 수 있습니다:
"내일은 가게가 쉬어요. 찾아오시면 감사하겠습니다."
```

문장은 매끄러운데 쉬는 날에 찾아와 달라고 해요. 작은 모델은 이런 실수가 잦아서, 손님에게 나가는 글은 사람이 읽고 보내요. 같은 명령을 한 번 더 치면 다른 문장이 나와요.

질문을 빼고 모델 이름까지만 치면 대화 화면이 열려요. 나올 때는 `/bye`를 쳐요.

### 4. 디스크와 메모리 보기

```bash
ollama ls
```

```
NAME                             ID              SIZE      MODIFIED
qwen3:4b-instruct-2507-q4_K_M    0edcdef34593    2.5 GB    3 seconds ago
```

`ls`는 디스크에 받아 둔 모델이에요. `ps`는 지금 메모리에 올라온 모델이에요.

```bash
ollama ps
```

```
NAME                             ID              SIZE      PROCESSOR    CONTEXT    RUNNER      UNTIL
qwen3:4b-instruct-2507-q4_K_M    0edcdef34593    3.2 GB    100% GPU     4096       llamacpp    4 minutes from now
```

메모리에서는 파일보다 커요. 까닭은 3강에서 셈해 봐요. `CONTEXT`와 `SIZE`는 컴퓨터마다 달라요. 5분 동안 안 쓰면 저절로 내려가고, 바로 내리려면 `stop`을 써요.

```bash
ollama stop qwen3:4b-instruct-2507-q4_K_M
```

### 5. 와이파이를 끄고 묻기

모델을 다 받은 뒤에 해요. 먼저 와이파이를 끄고, 랜선이 꽂혀 있으면 빼요. 바깥에 못 나가는지 확인해요.

```bash
curl -sS -m 5 -I https://ollama.com
```

```
curl: (6) Could not resolve host: ollama.com
```

오류가 나와야 제대로 끊긴 거예요. 이제 3번의 질문을 다시 해요.

```bash
ollama run qwen3:4b-instruct-2507-q4_K_M "내일 가게가 쉰다는 안내문을 한 문장으로 써 주세요."
```

```
내일은 가게가 쉰다는 안내문입니다.
```

답이 나왔으니 내 컴퓨터가 만든 거예요. 안내문으로는 어색하지만, 여기서는 인터넷 없이 답했다는 것만 봐요. 아직 안 받은 모델은 받을 수 없어요.

```bash
ollama pull qwen3:0.6b
```

```
Error: pull model manifest: Get "https://registry.ollama.ai/v2/library/qwen3/manifests/0.6b": dial tcp: lookup registry.ollama.ai: no such host
```

끝나면 와이파이를 다시 켜요.

### 6. cloud 모델 구분하기

Ollama 라이브러리에는 `gpt-oss:20b-cloud`처럼 이름에 `cloud`가 붙은 모델이 있어요. 명령은 같아도 질문이 Ollama 회사 서버로 가요. 밖에 보내면 안 되는 자료를 다루는 컴퓨터라면 클라우드 기능을 꺼 둬요. 홈 폴더의 `.ollama/server.json`에 아래 줄을 넣고 Ollama를 다시 켜요. 파일이 이미 있으면 이 줄만 더해요.

```json
{
  "disable_ollama_cloud": true
}
```

끈 뒤에 `cloud` 모델을 부르면 이렇게 막혀요.

```
Error: ollama cloud is disabled: remote model details are unavailable
```

### 7. 내 일의 자리 고르기

지금 하는 일 하나를 골라 핵심 개념의 다섯 질문에 답해 보세요. 어느 질문에서 자리가 정해졌는지도 적어요. 아래는 상담 메모 요약의 예예요.

| 질문 | 답 |
| --- | --- |
| 밖에 보내도 되나요 | 전화번호가 있어 안 돼요 |
| 인터넷 | 있어도 되고 없어도 돼요 |
| 작은 모델로 충분한가요 | 두 줄 요약은 직원이 읽고 고쳐요 |
| 몇 명이 쓰나요 | 상담 직원 한 명 |
| 돈 | 이미 있는 노트북이에요 |
| 고른 자리 | 내 PC. 첫 질문에서 정해졌어요 |

회사 자료라면 회사 규칙이 먼저예요. 개인정보를 다룰 때는 담당자에게 확인하고 시작해요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama --version` | 설치된 버전을 봐요 |
| `ollama pull 모델이름` | 모델 파일을 받아요 |
| `ollama run 모델이름 "질문"` | 한 번 묻고 끝내요 |
| `ollama run 모델이름` | 대화 화면을 열어요. 나올 때 `/bye` |
| `ollama ls` | 디스크에 받아 둔 모델을 봐요 |
| `ollama ps` | 메모리에 올라온 모델을 봐요 |
| `ollama stop 모델이름` | 메모리에서 내려요 |
| `ollama rm 모델이름` | 모델 파일을 지워요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `could not connect to ollama server, run 'ollama serve' to start it` | Ollama 서버가 꺼져 있어요 | macOS는 `brew services start ollama`, Windows는 시작 메뉴에서 Ollama를 실행해요 |
| `pull model manifest: file does not exist` | 그런 이름의 모델이 없어요 | `ollama ls`의 이름을 그대로 복사해요 |
| `dial tcp: lookup registry.ollama.ai: no such host` | 인터넷이 끊긴 채 새 모델을 받으려고 했어요 | 인터넷이 되는 곳에서 미리 받아요 |
| `ollama cloud is disabled` | 클라우드 기능을 끈 채 `cloud` 모델을 불렀어요 | `cloud`가 없는 이름을 써요 |
| `model 'qwen3:4c' not found` | `ollama rm`에 목록에 없는 이름을 적었어요 | `ollama ls`로 이름을 확인해요 |
| 컴퓨터가 느려졌어요 | 모델이 메모리를 몇 GB 쓰고 있어요 | `ollama stop 모델이름` |

## 강사용

<details>
<summary>출력 다시 받기와 파일 구조</summary>

```bash
python3 tools/gen_responses.py
python3 tools/practice.py
python3 tools/gen.py slides
node ../tools/build_player.js slides why-local-llm-slides.html
node ../tools/export.js slides why-local-llm-slides.pdf
```

- 출력은 2026-12-23에 Ollama 0.40.25로 받았어요. 시험용 서버의 컨텍스트를 4,096으로 두어서 `ps`의 숫자가 수강생 화면과 다를 수 있어요.
- 5번과 6번의 출력은 와이파이를 끄는 대신, macOS `sandbox-exec`로 바깥 연결을 막고 `OLLAMA_NO_CLOUD=1`을 준 Ollama 서버에서 받았어요. 막은 서버를 켠 뒤 `python3 tools/gen_responses.py offline`을 쳐요.
- 클라우드 기능을 끄는 설정은 [Ollama FAQ](https://docs.ollama.com/faq)와 [Cloud 문서](https://docs.ollama.com/cloud)에서 2026-12-23에 확인했어요. `server.json`으로 끄는 방법은 직접 실행하지 않았어요.
- Windows 설치와 실행은 직접 돌려 보지 않았어요.
- 대화 기록 파일 `~/.ollama/history`는 macOS에서 확인했어요.
- 여러 사람이 쓰는 서버는 [로컬 LLM 서빙](https://axroadmap.com/ax/local/) 자료로 안내해요.

</details>

---

<!-- curriculum:nav -->

[← 이전: FastAPI 31강 · 요청 모델에 규칙 적기](../231-fastapi-request-rules) · [커리큘럼](../README.md) · [다음: 로컬 LLM 시작하기 2강 · 모델은 어디서 찾나요 →](../181-find-models)

<!-- /curriculum:nav -->
