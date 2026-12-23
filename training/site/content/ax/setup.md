## API 키도 GPU도 없는데 코드 랩을 돌릴 수 있을까요?

돌릴 수 있어요. 코드 랩 10개는 Python 3.11 이상의 표준 라이브러리와 `pytest`만 써요. 기본값이 `mock` 모드라 외부 모델을 부르지 않아요. 코드를 설치하지 않는 수강생은 강의마다 있는 Tier 1 과제와 브라우저 실습으로 같은 판단을 연습해요.

<!-- visual -->

위에서 랩을 하나 골라 보세요. 어느 강의와 이어지는지, 테스트가 몇 개인지, 어떤 명령으로 실행하는지 보여 줘요. PowerShell은 ‘직접 구현’ 명령의 모양이 달라서 따로 보여 줘요. 까닭은 2절에 있어요.

---

## 1. 두 가지 트랙

| 트랙 | 대상 | 하는 일 | 필요한 것 |
| :--- | :--- | :--- | :--- |
| Tier 1 · 실무 설계 | 기획자, PM, 운영 담당자, 입문자 | 강의 도해, 브라우저 실습, 설계 질문지 | 브라우저 |
| Tier 2 · 엔지니어링 | 백엔드·풀스택·데이터·AI 엔지니어 | `labs/`의 `starter/`를 구현하고 `pytest` 통과 | Git, uv(파이썬 3.11 이상과 `pytest`를 준비해 줘요) |

두 트랙은 같은 가상 업무(AX Desk 반품 문의와 사내 규정)를 써요. Tier 1만 해도 과정을 따라갈 수 있어요.

---

## 2. 코드 랩을 한 번 통과시켜요

터미널이 처음이면 [터미널 기본 명령어](/chapters/01-linux-terminal/), Git이 처음이면 [Git 시작하기](/chapters/02-git-basics/)를 먼저 봐요. 파이썬은 [파이썬 개발 환경 만들기](/chapters/09-python-uv/)에서 깐 uv로 돌려요.

저장소를 받고 `labs` 폴더에서 `uv run pytest`를 쳐요.

```bash
git clone --depth 1 https://github.com/woogi-kang/ax-engineer-roadmap.git
cd ax-engineer-roadmap/labs
uv run pytest
```

`--depth 1`은 지난 기록을 빼고 지금 파일만 받는 옵션이에요. 그래도 200MB쯤 돼서 느린 인터넷에서는 오래 걸려요(2026-12-22 기준).

`uv run`은 3.11 이상인 파이썬을 찾아 `labs/.venv`에 가상 환경(프로젝트마다 따로 쓰는 파이썬 설치 공간)을 만들고, 그 안에 `pytest`를 깔아 실행해요.

레퍼런스 구현(`solution/`)을 대상으로 116개 테스트가 실행돼요. 끝에 `116 passed`가 나오면 준비가 끝난 거예요. 테스트 수는 2026-12-23에 저장소 테스트 코드로 셌어요.

### 가상 환경 켜기

아래 절부터 뒤 강의까지 명령은 `pytest`나 `python3`로 시작해요. `labs` 폴더에서 가상 환경을 켜 두면 그대로 칠 수 있어요. 지금 창에서는 둘째 줄만 치면 돼요. 터미널을 새로 열면 다시 꺼져 있으니, 저장소를 받은 자리에서 두 줄을 모두 쳐요.

```bash
cd ax-engineer-roadmap/labs
source .venv/bin/activate
```

프롬프트 앞에 `(ax-desk-labs)`가 보이면 켜진 거예요. 켜지 않고 `uv run pytest 01-discovery/tests`처럼 명령 앞에 `uv run`을 붙여도 돼요.

Windows에서는 Git Bash(Git을 설치하면 함께 깔리는 터미널)를 열고 `source .venv/Scripts/activate`로 켜요. 뒤 강의에 나오는 `python3`는 Windows에서 `python`으로 쳐요.

<details>
<summary>uv를 쓸 수 없는 컴퓨터라면</summary>

회사 컴퓨터처럼 uv를 깔 수 없으면 파이썬 3.11 이상으로 가상 환경을 직접 만들어요. macOS의 Homebrew 파이썬처럼 시스템 전체에 패키지를 설치하지 못하게 막아 둔 환경이 있어서 가상 환경을 먼저 만들어요.

```bash
cd ax-engineer-roadmap/labs
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pytest
pytest
```

Windows Git Bash에서는 `python3 -m venv .venv`를 `python -m venv .venv`로, 켜는 명령을 `source .venv/Scripts/activate`로 바꿔 쳐요.

</details>

### `starter/`로 바꿔 시험하기

직접 구현할 때는 환경 변수 `AX_LAB_TARGET=starter`를 붙여요. 같은 테스트가 `starter/` 코드를 대상으로 돌아가요. `starter/`에는 직접 채울 자리가 `TODO` 주석으로 비어 있어서, 처음에는 테스트가 실패하는 게 정상이에요.

```bash
AX_LAB_TARGET=starter pytest 01-discovery/tests
```

맨 앞에 붙인 값은 그 명령 한 번에만 쓰여요. 다음에 `pytest`만 치면 다시 `solution/`이 대상이에요.

### Windows PowerShell을 쓴다면

가상 환경은 `labs` 폴더에서 `.venv\Scripts\Activate.ps1`로 켜요.

`AX_LAB_TARGET=starter pytest 01-discovery/tests`는 PowerShell에 그대로 치면 돌아가지 않아요. PowerShell에는 명령 앞에 `이름=값`을 붙이는 문법이 없어서, 환경 변수를 먼저 정하고 `pytest`를 쳐요.

```powershell
$env:AX_LAB_TARGET = "starter"
pytest 01-discovery/tests
Remove-Item Env:AX_LAB_TARGET
```

첫 줄에서 정한 값은 PowerShell 창을 닫을 때까지 남아요. 마지막 줄로 지우지 않으면 다음에 치는 `pytest`도 `starter/`를 대상으로 돌아서 `116 passed`가 나오지 않아요.

뒤 강의에서 `AX_LAB_TARGET=starter`로 시작하는 명령을 만나면 여기처럼 세 줄로 나눠 쳐요. `AX_PROVIDER=ollama AX_MODEL=...`처럼 값이 둘이면 한 줄에 하나씩 정하고, 끝나면 하나씩 지워요.

이 절의 PowerShell 문법은 2026-12-22에 Microsoft와 파이썬 공식 문서로 확인했어요. 2026-12-23에는 영어 Windows Server 2025의 Git Bash, Windows PowerShell 5.1, PowerShell 7.6에서 이 절의 명령을 돌려 봤어요.

### 스킬과 캡스톤 테스트

한국형 스킬과 캡스톤 테스트는 저장소 맨 위 폴더에서 실행해요. 39개예요. 캡스톤은 FastAPI 앱이라 코드 랩과 달리 외부 패키지가 필요해요. 가상 환경을 켠 `labs` 폴더에서 이어서 쳐요.

```bash
uv pip install fastapi uvicorn httpx
cd ..
pytest skills/tests capstone/tests
```

끝에 `39 passed`가 나오면 돼요. uv 없이 준비했다면 첫 줄을 `python -m pip install fastapi uvicorn httpx`로 바꿔 쳐요.

---

## 3. 랩과 강의 대응표

| 랩 | 이어지는 강의 | 테스트 수 |
| :--- | :--- | ---: |
| `01-discovery` | [문제 발견과 실행 계약](/ax/contract/) | 8 |
| `02-process-redesign` | [업무 분석과 재설계](/ax/analysis/) | 24 |
| `03-reliable-automation` | [업무 자동화](/ax/automation/) | 9 |
| `04-llm-engineering-eval` | [LLM 엔지니어링](/ax/models/) | 9 |
| `05-local-llm-serving` | [로컬 LLM과 인프라](/ax/local/) | 9 |
| `06-enterprise-rag` | [사내 지식 시스템](/ax/knowledge/) | 10 |
| `07-agents-and-mcp` | [AI 에이전트와 도구 호출](/ax/agents/) | 9 |
| `08-hitl-workflows` | [워크플로우 설계](/ax/workflow/) | 11 |
| `09-enterprise-security` | [기업 환경과 보안](/ax/enterprise/) | 14 |
| `10-llmops-operations` | [AX 서비스 운영](/ax/operations/) | 13 |

`02-process-redesign`의 24개 중 15개는 한 테스트에 값만 바꿔 넣는 매개변수 테스트예요. 빈 값, `system`, 모델 이름처럼 승인을 막아야 할 행위자 값 15개를 하나씩 넣어 봐요. `04-llm-engineering-eval`은 한 테스트를 개발용 평가셋(`golden`)과 최종 확인용으로 떼어 둔 평가셋(`holdout`)에 한 번씩 돌려요.

---

## 4. 막혔을 때

| 증상 | 원인 | 해결 |
| :--- | :--- | :--- |
| `pytest: command not found` | 가상 환경이 꺼져 있어요. 터미널을 새로 열 때마다 꺼진 채로 시작해요 | `labs` 폴더에서 `source .venv/bin/activate`를 쳐요 |
| `source: no such file or directory: .venv/bin/activate` | 지금 폴더에 `.venv`가 없어요 | `pwd`로 `labs` 폴더인지 봐요. `labs`인데도 없으면 `uv run pytest`를 한 번 쳐서 만들어요 |
| `ModuleNotFoundError: No module named 'shared'` | 저장소 맨 위 폴더에서 `pytest`를 쳤어요 | `cd labs`로 옮겨 다시 쳐요. `shared`는 `labs` 안에 있는 폴더라 따로 설치하지 않아요 |
| `cd: no such file or directory: labs` | 앞 강의에 이어서 이미 `labs` 폴더에 있어요. AX 강의의 명령은 저장소 맨 위 폴더에서 시작해요 | `pwd`로 `labs`인지 보고, 맞으면 `cd labs` 줄만 건너뛰어요 |
| `No module named pip` | uv로 만든 가상 환경에는 pip이 없어요 | `python -m pip install` 자리에 `uv pip install`을 쳐요 |
| `externally-managed-environment` | 시스템 파이썬에 직접 설치하려 했어요 | `labs/.venv`를 켜고 그 안에 설치해요 |
| 가상 환경에서 `python3 --version`이 3.11보다 낮게 나와요 | uv 없이 낮은 버전으로 가상 환경을 만들었어요. 3.9에서도 랩 테스트는 통과해서 알아차리기 어려워요 | 3.11 이상을 설치하고 `.venv`를 지운 뒤 다시 만들어요. 이 과정은 3.11 이상을 기준으로 해요 |
| PowerShell이 `AX_LAB_TARGET=starter`를 명령으로 알아듣고 멈춰요 | PowerShell에는 명령 앞에 `이름=값`을 붙이는 문법이 없어요 | 2절의 PowerShell 명령 세 줄로 나눠 쳐요 |
| PowerShell에서 `Activate.ps1` 실행이 막혔다고 나와요 | Windows의 스크립트 실행 정책이 막았어요 | Git Bash에서 켜요. PowerShell을 계속 쓰려면 `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process`를 친 뒤 다시 켜요. 이 설정은 지금 창에만 적용돼요 |
| `pytest`만 쳤는데 `starter/` 코드로 돌아서 실패해요 | `AX_LAB_TARGET`이 `starter`로 남아 있어요 | PowerShell은 `Remove-Item Env:AX_LAB_TARGET`, 다른 터미널은 `unset AX_LAB_TARGET`을 쳐요 |
| starter에서 테스트가 실패해요 | TODO가 아직 비어 있어요 | 정상이에요. 실패 메시지를 보고 함수를 하나씩 채워요 |

`04-llm-engineering-eval`은 `mock` 말고도 Ollama(내 컴퓨터에서 모델을 돌리는 도구)나 상용 API를 고를 수 있어요. 이때만 키나 로컬 모델이 필요해요. 이 과정의 다른 실습은 키 없이 끝나요.

---

## Tier 1 · 실무 설계 트랙 (코드 설치 없이 진행)

1. [고객 문의 처리 실습](/ax/projects/support/#practice)을 열어 처리 방식을 한 번 바꿔 보세요. 화면이 바뀌면 브라우저 실습 준비가 끝난 거예요.
2. 앞 강의에서 채운 자기 진단표 옆에 ‘이번 과정에서 할 트랙’을 적어요. Tier 1만 할지, 어느 강의부터 Tier 2를 할지 정해요.
3. 다음 강의 [AX 엔지니어의 역할과 경계](/ax/role/)로 넘어가요.

---

## Tier 2 · 엔지니어링 트랙

1. ‘이론 정리’ 탭 2절의 명령으로 `116 passed`를 확인해요.
2. `AX_LAB_TARGET=starter pytest 01-discovery/tests`를 실행하고(PowerShell은 2절의 세 줄), 실패한 테스트 이름 8개를 기록해요. [문제 발견과 실행 계약](/ax/contract/)에서 함수를 채우며 이 목록을 하나씩 지워요.

---

## 공식 문서

- [pytest 시작하기](https://docs.pytest.org/en/stable/getting-started.html)
- [uv로 프로젝트 명령 실행하기(uv run)](https://docs.astral.sh/uv/concepts/projects/run/)
- [Python 다운로드](https://www.python.org/downloads/)
- [파이썬 가상 환경(venv)](https://docs.python.org/ko/3/library/venv.html)
- [PowerShell 환경 변수](https://learn.microsoft.com/ko-kr/powershell/module/microsoft.powershell.core/about/about_environment_variables)
- [PowerShell 실행 정책](https://learn.microsoft.com/ko-kr/powershell/module/microsoft.powershell.core/about/about_execution_policies)
- [AX Desk Labs 안내 (GitHub)](https://github.com/woogi-kang/ax-engineer-roadmap/tree/main/labs)
