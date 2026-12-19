# AX 과정 재설계 작업 보고

- 기준 문서: `plan.md`(저장소에 커밋하지 않은 작업 메모)
- 브랜치: `feat/ax-redesign`
- 작업일: 2026-12-19
- 진행 기록: [PROGRESS.md](PROGRESS.md)

## 요약

`/ax/` 과정을 10강에서 25강으로 늘리고 여섯 파트(0~5)로 다시 묶었어요.

- 기존 10강은 해요체로 고치고 확인 문제를 강의마다 4문항으로 늘렸어요.
- 새 강의 15개를 더했어요. 기존 역할 강의를 둘로 나눈 1개가 포함돼요.
- 에이전트·워크플로 강의에는 브라우저 전용 실습 두 개를 붙였어요.
- 허브, 설계 시뮬레이터, 워크벤치, `/tips/`의 목록과 이전·다음 링크를 새 순서에 맞췄어요.

사이트 빌드 뒤 검사 결과:

- 강의 페이지 41개
- 내부 링크 6,770개
- 확인 문제 98개
- 색인 페이지 289개

## 항목별로 한 일

| 항목 | 커밋 | 한 일 |
| --- | --- | --- |
| 1. 오리엔테이션과 P1–P5 연결 | `15926d74` | `orientation`, `setup` 강의를 추가하고 `lib/ax.ts`에 파트 구조(`parts`)와 여러 문항 확인 문제(`quizzes`)를 넣었어요. 허브를 파트별로 다시 짰어요. |
| 2. 링크·표기 불일치 | `19e2b2f9` | PR 112 수정분을 다시 반영했어요. 각 Tier 2의 테스트 수를 `labs/*/tests`의 실제 수로 고쳤어요. FIN-01은 그대로 뒀어요. |
| 3. 07·08 브라우저 실습 | `8146ec84` | `/ax/projects/tools/`(AxAgentLab, `guard.py`)와 `/ax/projects/approval/`(AxWorkflowLab, `approval.py`)를 추가했어요. |
| 5. 퀴즈 보강과 문체 통일 | `0dae2aac` | 기존 10강의 본문과 슬라이드를 해요체로 바꾸고, 영어 용어는 처음 나올 때 풀어 썼어요. 확인 문제는 강의마다 4문항이에요. 슬라이드의 활성화 여유 수치를 1.5GB로 바로잡았어요(기존 오류). |
| 4. 새 강의 C | `8e0ecc36` | `/ax/adoption/` 사용자 정착과 구 프로세스 폐기 |
| 6. 새 강의 B, D, E, F | `7cf81bab` | `discovery`, `evaluation`, `data-contract`, `integration`을 추가했어요. `role`을 역할과 경계(`role`), 문제 발견과 실행 계약(`contract`)으로 나누고 ROI 예시는 `analysis`로 옮겼어요. |
| 7. 새 강의 G~L | `e5842eaf` | `prompting`, `ingestion`, `threat-model`, `cost-control`, `reuse`, `evidence` |
| 8. 새 강의 M | `45d4ebd9` | `org-model` |
| 9. 허브·실습·워크벤치·/tips/ 정리 | `709171ee` | 시뮬레이터는 `local` 뒤, 워크벤치는 `evidence` 앞에 두고 이전·다음 링크를 맞췄어요. `/tips/`의 코드 랩 카드와 P1~P5 칸은 강의 쪽 안내로 바꿨어요. 하네스 `operations`의 운영 기록 양식은 운영 강의로 옮기고, 하네스 `security`의 추적 과제에 풀이를 달았어요. |

공용 파일인 `lib/ax.ts`, `lib/ax-slides.ts` 때문에 커밋 순서를 3 → 5 → 4 → 6 → 7 → 8 → 9로 바꿨어요. 항목마다 리뷰 서브에이전트가 계획 대비 누락, 링크, 근거 없는 사실, 문체를 검토했고, 지적받은 곳을 고친 뒤 커밋했어요.

## 새로 만든 페이지

| 파트 | 주소 | 제목 |
| --- | --- | --- |
| 0 | `/ax/orientation/` | 과정 지도와 증거 기반 평가 |
| 0 | `/ax/setup/` | 실습 환경 준비 |
| 1 | `/ax/discovery/` | 업무 발견 인터뷰와 기준선 측정 |
| 1 | `/ax/contract/` | 문제 발견과 실행 계약(기존 `role`에서 분리) |
| 2 | `/ax/prompting/` | 프롬프트·컨텍스트 설계 기초 |
| 2 | `/ax/evaluation/` | 평가 설계 심화: 평가셋·판정·운영 평가 |
| 2 | `/ax/ingestion/` | 문서 수집·파싱과 인덱스 갱신 |
| 3 | `/ax/data-contract/` | 데이터 계약과 업무 용어 |
| 3 | `/ax/integration/` | 시스템 통합: 인증·권한·시크릿 |
| 3 | `/ax/projects/tools/` | 도구 호출을 멈추고 인계하기(브라우저 실습) |
| 3 | `/ax/projects/approval/` | 승인과 재시도 안전하게 처리하기(브라우저 실습) |
| 4 | `/ax/threat-model/` | 위협 모델과 권한 매트릭스 |
| 4 | `/ax/cost-control/` | 비용 한도와 사용량 통제 |
| 5 | `/ax/adoption/` | 사용자 정착과 구 프로세스 폐기 |
| 5 | `/ax/reuse/` | 두 번째 업무로 재사용하기 |
| 5 | `/ax/org-model/` | 조직 운영 모델과 확장 판단 |
| 5 | `/ax/evidence/` | 캡스톤 증거 패키지 작성 |

`/ax/role/`은 주소를 유지하고 내용을 「AX 엔지니어의 역할과 경계」로 바꿨어요. 코드 랩 01의 대응 강의 링크는 `/ax/contract/`로 옮겼어요.

## 실행한 검사

- `npm --prefix training/site run typecheck`: 매 항목 통과
- `npm --prefix training/site run build`: 매 항목 통과. postbuild 검사(check-build, check-quiz, practice-check, check-ax, check-seo)를 포함해요.

## 확인하지 못한 것

- **`npm --prefix training/site run validate`** 는 사이트에 해당 스크립트가 없어 실행되지 않았어요. 저장소 루트의 `npm run validate`는 이 작업 환경에서 실행 권한을 받지 못했어요. 문서 링크·연구 레지스트리 검사는 돌리지 않은 상태예요.
- **`cd labs && pytest`, `pytest skills/tests capstone/tests`** 를 이 환경에서 실행하지 못했어요. 강의 본문의 테스트 수(105, 33)와 랩별 테스트 수는 테스트 파일을 세어 맞췄을 뿐, 실행 결과로 확인한 값이 아니에요.
- **Python 실습 파일**(`guard.py`, `approval.py`, `run_discovery.py` 등)을 실행하지 못했어요. 그래서 새 실습 문서에는 출력 예시를 적지 않았고, 확인할 점만 적었어요.
- **humanizer-kr 스킬:** 원문 주소(raw.githubusercontent.com)가 404였어요. 설치된 사본의 `SKILL.md` 기준으로 직접 점검했고, 스킬의 자동 점검 스크립트는 돌리지 않았어요.
- **외부 공식 문서 링크:** 새 강의의 참고 자료 링크를 모두 열어 보지는 않았어요. 도구 설정 경로가 들어간 하네스 글에는 확인일 2026-12-18이 붙어 있어요.
- **가상 예시 수치:** 새 강의의 인터뷰 점수, 비용, 시간, 조합 수 같은 수치는 본문과 슬라이드에 가상 예시라고 표시했어요. 실제 조직에서 잰 값이 아니에요.
- **스테이징 화면:** `dev.axroadmap.com`에서 실제 화면과 동작은 아직 확인하지 않았어요. 빌드 검사만 통과한 상태예요.
- **영어판:** `en/`과 `README.md`의 영어 문서는 이번 범위에서 고치지 않았어요. 한국어 과정 구성과 맞는지 다시 봐야 해요.

## 남은 과제

1. `dev`에 머지한 뒤 스테이징에서 새 강의 15개, 두 브라우저 실습, 허브의 이전·다음 링크를 직접 눌러 확인해요.
2. 저장소 루트에서 `npm run validate`, `cd labs && pytest`, `pytest skills/tests capstone/tests`를 실행해요.
3. 새 강의에 맞는 커버 그림을 만들어요. 지금은 기존 커버 10장을 다시 쓰고 있어요.
4. 영어판(`en/`, `README.md`)에 새 강의 구성과 파트 구조를 반영해요.
5. 새 강의 가운데 랩이 없는 강의(discovery, evaluation, data-contract, integration, prompting, ingestion, threat-model, cost-control, reuse, org-model)에 코드 랩이나 브라우저 실습을 더할지 정해요. 지금은 도해, Tier 1 과제, 기존 브라우저 실습 연결만 있어요.
