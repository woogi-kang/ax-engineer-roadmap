# LLM API와 프롬프팅 1강 · LLM은 어떻게 답을 만드나요

> 내 컴퓨터에 작은 언어 모델을 받아 터미널에서 직접 물어봐요. 같은 질문에 답이 매번 달라지는 까닭, 모르는 것도 그럴듯하게 답하는 까닭을 토큰과 다음 토큰 고르기로 설명해요. 터미널과 Git 1강의 터미널, Docker와 데이터베이스 3강의 `curl`을 이어서 써요.

<!-- curriculum:top -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:top -->

> 이 강의의 모델 응답 칸은 아직 비어 있어요. `⟦응답 대기: …⟧`로 표시한 칸은 강사 Mac의 Ollama로 실제 응답을 받아 채워요.

## 학습 목표

- Ollama를 설치하고 작은 모델을 받아 `ollama run`으로 질문해요.
- 글이 토큰으로 잘린다는 것을 `--verbose`의 토큰 수로 확인해요.
- 모델은 다음 토큰을 하나씩 골라 이어 붙인다는 것과, `temperature`가 그 고르기를 얼마나 흔드는지 설명해요.
- 컨텍스트 창이 한 번에 볼 수 있는 토큰 수의 한계라는 것을 말해요.
- 모델이 모르는 사실을 지어내는 장면(환각)을 보고, 왜 생기는지 설명해요.

## 시작하기 전에

| 할 일 | 강의 |
| --- | :---: |
| 터미널에서 명령 치기, 폴더 옮기기 | 터미널과 Git 1강 |
| `curl 주소`로 요청 보내기 | Docker와 데이터베이스 3강 |
| JSON 읽기 (`{ }`, `[ ]`, 이름과 값) | 자바스크립트 7강 |

### Ollama 설치

macOS는 Homebrew, Windows는 winget으로 설치해요.

```bash
# macOS
brew install ollama
brew services start ollama

# Windows (PowerShell)
winget install --id Ollama.Ollama -e
```

설치가 끝나면 모델을 받아요. 이 과목은 `qwen3:4b`(약 2.5GB)를 써요. 메모리 8GB 노트북에서도 돌아가는 크기예요.

```bash
ollama --version
ollama pull qwen3:4b
```

```
⟦응답 대기: 138-01⟧
```

## 구성

슬라이드는 응답을 채운 뒤 만들어요. 쪽 번호는 계획이에요.

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3~5 | 같은 질문에 다른 답, 없는 메뉴를 소개하는 모델, 큰 그림 |
| 1 · 내 컴퓨터에서 묻기 | 6~9 | Ollama 설치, `pull`, `run`, `list`와 `ps` |
| 2 · 토큰 | 10~13 | 글이 잘리는 단위, `--verbose`의 토큰 수, 한글과 영어 비교 |
| 3 · 다음 토큰 고르기 | 14~18 | 확률표에서 하나 고르기, `temperature` 0과 1, 같은 답이 나오게 하는 `seed` |
| 4 · 컨텍스트 창과 환각 | 19~23 | 한 번에 보는 양의 한계, 학습에 없는 사실, 지어낸 답 |
| 5 · 비교와 오류 | 24~28 | 검색 엔진·파이썬 함수와 비교, 서버 꺼짐, 없는 모델 이름 |
| 6 · 실제 상황 | 29~31 | 메뉴 소개 문구 세 벌 받기, 정답이 있는 질문은 `temperature` 0 |
| 정리 | 32 | 한 장 요약 |

## 핵심 개념

```
"라떼 한 잔 얼마예요?"
   │ 토큰으로 자르기
   ▼
[라] [떼] [ 한] [ 잔] [ 얼마] [예요] [?]
   │ 모델: 다음에 올 토큰의 확률표
   ▼
"보통" 31%  "카페" 22%  "라떼" 9% …  ──고르기(temperature)──▶ "보통"
   │ 고른 토큰을 붙이고 다시 처음부터
   ▼
"보통 4,500원 정도예요." (끝 토큰이 나올 때까지 반복)
```

- **토큰**은 모델이 글을 읽고 쓰는 단위예요. 단어 하나가 토큰 하나는 아니고, 한글은 영어보다 토큰이 많이 나오는 편이에요.
- 모델은 답 전체를 한 번에 만들지 않아요. **다음 토큰 하나**를 고르고, 그 토큰을 붙인 글로 다시 다음 토큰을 골라요.
- **temperature**는 확률표에서 고를 때 얼마나 모험할지예요. 0에 가까우면 가장 높은 것만, 1에 가까우면 낮은 것도 자주 골라요.
- **컨텍스트 창**은 모델이 한 번에 볼 수 있는 토큰 수예요. 질문, 앞 대화, 붙인 자료, 답이 모두 이 안에 들어가야 해요.
- 모델은 "모른다"보다 "그럴듯한 다음 토큰"을 먼저 골라요. 학습에 없는 우리 카페 메뉴를 물으면 있어 보이는 답을 지어내요. 이걸 **환각**이라고 불러요. 2과목 RAG가 이 문제를 푸는 방법이에요.

## 실습

### 1. 처음 물어보기

```bash
ollama run qwen3:4b "아메리카노와 라떼의 차이를 두 문장으로 알려 주세요."
```

```
⟦응답 대기: 138-02⟧
```

같은 명령을 한 번 더 쳐 보세요. 문장이 조금 달라져요. 왜 그런지는 3번에서 봐요.

```
⟦응답 대기: 138-03⟧
```

### 2. 토큰 수 보기

`--verbose`를 붙이면 답 아래에 몇 토큰을 읽고 몇 토큰을 썼는지 나와요.

```bash
ollama run qwen3:4b --verbose "라떼 한 잔 얼마예요?"
```

```
⟦응답 대기: 138-04⟧
```

`prompt eval count`가 읽은 토큰 수, `eval count`가 쓴 토큰 수예요. 같은 뜻의 영어 질문과 비교해 보세요.

```bash
ollama run qwen3:4b --verbose "How much is a cup of latte?"
```

```
⟦응답 대기: 138-05⟧
```

### 3. temperature 바꿔 보기

`ollama run`에는 temperature를 바꾸는 옵션이 없어서, Ollama 서버에 직접 요청을 보내요. Docker와 데이터베이스 3강에서 쓴 `curl`이에요. 끝의 `python3 -m json.tool --no-ensure-ascii`는 한 줄로 온 JSON을 줄을 나눠 보기 좋게 찍고, 한글을 `\uC6B0`처럼 바꾸지 않고 그대로 보여 줘요.

```bash
curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen3:4b",
  "messages": [{"role": "user", "content": "우리 카페 새 메뉴 이름을 하나만 지어 주세요. 이름만 답하세요."}],
  "think": false,
  "stream": false,
  "options": {"temperature": 0, "seed": 7}
}' | python3 -m json.tool --no-ensure-ascii
```

```
⟦응답 대기: 138-06⟧
```

`temperature`를 0으로 두고 세 번 보내면 같은 이름이 나와요. 1.2로 바꿔 세 번 보내면 매번 달라져요.

```
⟦응답 대기: 138-07⟧
```

### 4. 지어낸 답 보기

모델은 우리 카페를 모르는데도 그럴듯하게 답해요.

```bash
ollama run qwen3:4b "합정동 '우리 카페'의 시그니처 메뉴와 가격을 알려 주세요."
```

```
⟦응답 대기: 138-08⟧
```

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `ollama pull 모델` | 모델 파일을 받아요 |
| `ollama run 모델 "질문"` | 한 번 묻고 답을 받아요. 따옴표를 빼면 대화 창이 열려요(`/bye`로 나가기) |
| `ollama run 모델 --verbose "질문"` | 토큰 수와 속도를 함께 보여 줘요 |
| `ollama list` | 받아 둔 모델 목록 |
| `ollama ps` | 지금 메모리에 올라온 모델 |
| `curl http://localhost:11434/api/chat -d '...'` | 서버에 직접 요청해서 `temperature` 같은 옵션을 정해요 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| ⟦응답 대기: 138-09⟧ | Ollama 서버가 꺼져 있어요 | macOS는 `brew services start ollama`, Windows는 시작 메뉴에서 Ollama를 켜요 |
| ⟦응답 대기: 138-10⟧ | 받지 않은 모델 이름이에요 | `ollama list`로 이름을 확인하고 `ollama pull`로 받아요 |
| 답이 아주 느려요 | 메모리가 모자라 디스크를 같이 써요 | 다른 프로그램을 닫거나 더 작은 모델(`qwen3:1.7b`)을 받아요 |

## 강사용

<details>
<summary>응답 채우기와 파일 구조</summary>

응답 칸은 강사 Mac에서 채워요. Ollama를 켜고 `qwen3:4b`를 받은 뒤 이 폴더에서 실행해요.

```bash
uv run --with ollama tools/gen_responses.py
python3 ../tools/fill_llm_responses.py 138-llm-how-it-works
```

`gen_responses.py`가 `tools/out/138-NN.txt`를 만들고, `fill_llm_responses.py`가 README의 `⟦응답 대기: 138-NN⟧` 줄을 그 내용으로 바꿔요. 슬라이드는 응답이 채워진 뒤 만들어요.

- Mac에서 확인할 것: `brew install ollama`와 `brew services start ollama` 출력, 서버가 꺼졌을 때와 없는 모델일 때의 실제 오류 문구, `--verbose` 출력 줄 이름.
- 버전: Ollama 0.40.25(2026-12-20 Docker Hub 이미지 기준), 모델은 Mac에서 받은 `qwen3:4b`의 digest를 여기에 적어요.

</details>

---

<!-- curriculum:nav -->

(python3 tools/build_readme.py가 채워요)

<!-- /curriculum:nav -->
