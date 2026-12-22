## API 키도 GPU도 없는데 코드 랩을 돌릴 수 있을까요?

돌릴 수 있어요. 코드 랩 10개는 Python 3.11 이상의 표준 라이브러리와 `pytest`만 써요. 기본값이 `mock` 모드라 외부 모델을 부르지 않아요. 코드를 설치하지 않는 수강생은 강의마다 있는 Tier 1 과제와 브라우저 실습으로 같은 판단을 연습해요.

<!-- visual -->

위에서 랩을 하나 골라 보세요. 어느 강의와 이어지는지, 테스트가 몇 개인지, 어떤 명령으로 실행하는지 보여 줘요. ‘직접 구현’ 명령은 macOS, Linux, Windows Git Bash에서 치는 모양이에요. PowerShell에서는 2절처럼 나눠 쳐요.

---

## 1. 두 가지 트랙

| 트랙 | 대상 | 하는 일 | 필요한 것 |
| :--- | :--- | :--- | :--- |
| Tier 1 · 실무 설계 | 기획자, PM, 운영 담당자, 입문자 | 강의 도해, 브라우저 실습, 설계 질문지 | 브라우저 |
| Tier 2 · 엔지니어링 | 백엔드·풀스택·데이터·AI 엔지니어 | `labs/`의 `starter/`를 구현하고 `pytest` 통과 | Python 3.11 이상, `pytest`, Git |

두 트랙은 같은 가상 업무(AX Desk 반품 문의와 사내 규정)를 써요. Tier 1만 해도 과정을 따라갈 수 있어요.

---

## 2. 코드 랩을 한 번 통과시켜요

저장소를 받아 가상 환경(프로젝트마다 따로 쓰는 파이썬 설치 공간)을 만들고, `labs` 폴더에서 `pytest`를 실행해요. macOS의 Homebrew 파이썬처럼 시스템 전체에 패키지를 설치하지 못하게 막아 둔 환경이 있어서 가상 환경을 먼저 만들어요.

```bash
git clone https://github.com/woogi-kang/ax-engineer-roadmap.git
cd ax-engineer-roadmap
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pytest
cd labs
pytest
```

Windows에서는 Git Bash(Git을 설치하면 함께 깔리는 터미널)를 열고, 위 명령 가운데 두 줄만 바꿔 쳐요. 뒤 강의에 나오는 `python3`도 Windows에서는 `python`으로 쳐요.

| 위 명령 | Windows Git Bash |
| :--- | :--- |
| `python3 -m venv .venv` | `python -m venv .venv` |
| `source .venv/bin/activate` | `source .venv/Scripts/activate` |

레퍼런스 구현(`solution/`)을 대상으로 105개 테스트가 실행돼요. 끝에 `105 passed`가 나오면 준비가 끝난 거예요. 테스트 수는 2026-12-19에 저장소 테스트 코드로 셌어요.

직접 구현할 때는 환경 변수 `AX_LAB_TARGET=starter`를 붙여요. 같은 테스트가 `starter/` 코드를 대상으로 돌아가요. `starter/`에는 직접 채울 자리가 `TODO` 주석으로 비어 있어서, 처음에는 테스트가 실패하는 게 정상이에요.

```bash
AX_LAB_TARGET=starter pytest 01-discovery/tests
```

맨 앞에 붙인 값은 그 명령 한 번에만 쓰여요. 다음에 `pytest`만 치면 다시 `solution/`이 대상이에요.

### Windows PowerShell을 쓴다면

가상 환경은 `python -m venv .venv`로 만들고 `.venv\Scripts\Activate.ps1`로 켜요.

`AX_LAB_TARGET=starter pytest 01-discovery/tests`는 PowerShell에 그대로 치면 돌아가지 않아요. PowerShell에는 명령 앞에 `이름=값`을 붙이는 문법이 없어서, 환경 변수를 먼저 정하고 `pytest`를 쳐요.

```powershell
$env:AX_LAB_TARGET = "starter"
pytest 01-discovery/tests
Remove-Item Env:AX_LAB_TARGET
```

첫 줄에서 정한 값은 PowerShell 창을 닫을 때까지 남아요. 마지막 줄로 지우지 않으면 다음에 치는 `pytest`도 `starter/`를 대상으로 돌아서 `105 passed`가 나오지 않아요.

뒤 강의에서 `AX_LAB_TARGET=starter`로 시작하는 명령을 만나면 여기처럼 세 줄로 나눠 쳐요. `AX_PROVIDER=ollama AX_MODEL=...`처럼 값이 둘이면 한 줄에 하나씩 정하고, 끝나면 하나씩 지워요.

이 절의 PowerShell 문법은 2026-12-22에 Microsoft와 파이썬 공식 문서로 확인했어요. Windows에서 직접 돌려 보지는 않았어요.

### 스킬과 캡스톤 테스트

한국형 스킬과 캡스톤 테스트는 저장소 루트에서 실행해요. 33개예요. 캡스톤은 FastAPI 앱이라 `fastapi`, `uvicorn`, `httpx`를 먼저 설치해요. 코드 랩과 달리 이 단계는 외부 패키지가 필요해요.

```bash
cd ..
python -m pip install fastapi uvicorn httpx
pytest skills/tests capstone/tests
```

---

## 3. 랩과 강의 대응표

| 랩 | 이어지는 강의 | 테스트 수 |
| :--- | :--- | ---: |
| `01-discovery` | [문제 발견과 실행 계약](/ax/contract/) | 8 |
| `02-process-redesign` | [업무 분석과 재설계](/ax/analysis/) | 24 |
| `03-reliable-automation` | [업무 자동화](/ax/automation/) | 9 |
| `04-llm-engineering-eval` | [LLM 엔지니어링](/ax/models/) | 9 |
| `05-local-llm-serving` | [로컬 LLM과 인프라](/ax/local/) | 8 |
| `06-enterprise-rag` | [사내 지식 시스템](/ax/knowledge/) | 10 |
| `07-agents-and-mcp` | [AI 에이전트와 도구 호출](/ax/agents/) | 9 |
| `08-hitl-workflows` | [워크플로우 설계](/ax/workflow/) | 9 |
| `09-enterprise-security` | [기업 환경과 보안](/ax/enterprise/) | 10 |
| `10-llmops-operations` | [AX 서비스 운영](/ax/operations/) | 9 |

`02-process-redesign`의 24개 중 15개는 한 테스트에 값만 바꿔 넣는 매개변수 테스트예요. 빈 값, `system`, 모델 이름처럼 승인을 막아야 할 행위자 값 15개를 하나씩 넣어 봐요. `04-llm-engineering-eval`은 한 테스트를 개발용 평가셋(`golden`)과 최종 확인용으로 떼어 둔 평가셋(`holdout`)에 한 번씩 돌려요.

---

## 4. 막혔을 때

| 증상 | 원인 | 해결 |
| :--- | :--- | :--- |
| `pytest: command not found` | 가상 환경을 켜지 않았거나 `pytest`를 설치하지 않았어요 | `source .venv/bin/activate`로 켠 뒤 `python -m pip install pytest`를 실행해요 |
| `externally-managed-environment` | 시스템 파이썬에 직접 설치하려 했어요 | 2절처럼 가상 환경을 만들고 그 안에 설치해요 |
| 문법 오류가 여러 파일에서 나요 | Python 버전이 3.11보다 낮아요 | `python3 --version`으로 확인하고 3.11 이상을 설치해요 |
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

1. 위 2절 명령으로 `105 passed`를 확인해요.
2. `AX_LAB_TARGET=starter pytest 01-discovery/tests`를 실행하고(PowerShell은 2절의 세 줄), 실패한 테스트 이름 8개를 기록해요. 다음 강의에서 이 목록을 하나씩 지워요.

---

## 공식 문서

- [pytest 시작하기](https://docs.pytest.org/en/stable/getting-started.html)
- [Python 다운로드](https://www.python.org/downloads/)
- [파이썬 가상 환경(venv)](https://docs.python.org/ko/3/library/venv.html)
- [PowerShell 환경 변수](https://learn.microsoft.com/ko-kr/powershell/module/microsoft.powershell.core/about/about_environment_variables)
- [PowerShell 실행 정책](https://learn.microsoft.com/ko-kr/powershell/module/microsoft.powershell.core/about/about_execution_policies)
- [AX Desk Labs 안내 (GitHub)](https://github.com/woogi-kang/ax-engineer-roadmap/tree/main/labs)
