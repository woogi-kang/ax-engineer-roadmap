# AX 과정 재설계 진행 상황

기준 문서: `plan.md`. 브랜치: `feat/ax-redesign`. 시작일: 2026-12-19.

## 작업 순서

- [x] 1. 오리엔테이션 강의와 P1–P5 프로젝트 연결 (계획 A 포함)
  - 새 강의 `orientation`(과정 지도와 증거 기반 평가), `setup`(실습 환경 준비)
  - `lib/ax.ts`에 여섯 파트(`parts`)와 여러 문항 확인 문제(`quizzes`) 구조 도입, 허브를 파트별로 재구성
- [x] 2. 링크·표기 불일치: PR 112 반영분 확인, 남은 것만 처리 (knowledge의 FIN-01은 유지)
  - PR 112 브랜치가 이 브랜치에 없어 본문 수정(n8n 범위, 시나리오 수, 확인일, 하네스 연결)을 손으로 다시 반영
  - Tier 2 테스트 수를 labs/*/tests 실제 수로 정정(02: 24, 03: 9, 04: 9, 06: 10, 07: 9, 08: 9, 09: 10, 10: 9)
  - 강의 번호로 부르던 문구를 강의 제목으로 바꿈, 워크벤치 이전 링크를 마지막 강의로 연결
- [x] 3. 07 agents, 08 workflow 강의에 브라우저 전용 실습 분리 (AxAgentLab, AxWorkflowLab)
  - 새 실습 `/ax/projects/tools/`(도구 호출을 멈추고 인계하기, `guard.py`)와 `/ax/projects/approval/`(승인과 재시도 안전하게 처리하기, `approval.py`)
  - 브라우저 안에서만 도는 시뮬레이션: 예산·허용 목록·중복·인계(AxAgentLab), 재시도·버전·스냅샷(AxWorkflowLab)
  - 파이썬 파일은 이 환경에서 실행하지 못해서 lesson.md에 출력 예시를 적지 않고 확인할 점만 적음
- [x] 4. 새 강의 C: 사용자 정착과 구 프로세스 폐기
  - `/ax/adoption/`: 수용 테스트, 쓰지 않는 이유 네 가지, 수정 권한 표, 이중 운영과 옛 절차 종료 조건
  - 도해 `Adoption`(쓰지 않는 이유 분류, 누가 고칠까 두 보기), 파트 5에 배치
- [x] 5. 전 강의 퀴즈 보강(3~5문항), 문체 통일(해요체)
  - 기존 열 강의 본문과 슬라이드를 해요체로 바꾸고 영어 용어를 처음 나올 때 풀어 씀
  - 강의마다 확인 문제 4문항(계산형, 상황 판단형, 어디서 고칠까형)
  - 슬라이드의 활성화 여유를 본문과 같은 1.5GB로 바로잡음(기존 오류)
  - 커밋 순서: 공용 파일(lib/ax.ts, lib/ax-slides.ts) 때문에 3 → 5 → 4 → 6 → 7 → 8 → 9 순으로 커밋
- [x] 6. 새 강의 B, D, E, F (우선순위 상)
  - `/ax/discovery/`(업무 발견 인터뷰와 기준선 측정), `/ax/evaluation/`(평가 설계 심화), `/ax/data-contract/`(데이터 계약과 업무 용어), `/ax/integration/`(시스템 통합: 인증·권한·시크릿)
  - 기존 `role`을 둘로 나눔: `/ax/role/`(AX 엔지니어의 역할과 경계, 도해 RoleBoundary)과 `/ax/contract/`(문제 발견과 실행 계약, 랩 01-discovery 연결)
  - ROI 계산은 `analysis` 강의로 옮김. 가상 인터뷰·가상 예시 수치는 본문에 가상 예시라고 밝힘
- [x] 7. 새 강의 G, H, I, J, K, L (중)
  - 파트 2: `/ax/prompting/`(프롬프트·컨텍스트 설계 기초), `/ax/ingestion/`(문서 수집·파싱과 인덱스 갱신)
  - 파트 4: `/ax/threat-model/`(위협 모델과 권한 매트릭스), `/ax/cost-control/`(비용 한도와 사용량 통제)
  - 파트 5: `/ax/reuse/`(두 번째 업무로 재사용하기), `/ax/evidence/`(캡스톤 증거 패키지 작성, 오리엔테이션 자기 진단표와 연결)
  - 랩·캡스톤 코드에 대한 설명은 실제 코드와 대조함. 금액·시간 예시는 가상 예시라고 밝힘
- [x] 8. 새 강의 M (하)
  - `/ax/org-model/`(조직 운영 모델과 확장 판단): 세 운영 모델, 병목 신호, 확장·개선·유지·중단 기록, 채용 공고 평가
  - 역할 강의의 운영 모델 문단에서 이 강의로 연결
- [x] 9. /ax/ 허브, /ax/lab, /ax/workbench, /tips/ 목록·순서·링크 정리 (lib/ax.ts 포함)
  - 강의 순서: 파트 0~5에 25강. 설계 시뮬레이터는 로컬 LLM 강의 뒤, 워크벤치는 증거 패키지 강의 앞(이전·다음 링크 포함)
  - 허브: 파트 3 연계 실습을 도구 호출·승인 실습으로, 파트 5 캡스톤을 워크벤치와 증거 패키지로, 실습 번호를 강의 번호와 구분
  - /tips/: 코드 랩 카드와 P1~P5 칸을 실습 환경 준비·오리엔테이션으로 넘기고 안내 문단만 남김(#labs, #gates 주소 유지)
  - 하네스 operations의 운영 기록 양식과 이미 나간 답변 분리를 운영 강의 ‘실전 심화’로 옮김. 하네스 security 추적 과제에 풀이 추가
  - 파트별 산출물에 새 강의 산출물(업무 발굴 카드, 데이터 계약서, 연결 명세서, 위협 모델, 비용 한도 정책서) 반영
- [x] 10. 벡터 RAG·그래프 RAG 강의 추가 (브랜치 `feat/ax-rag-vector-graph`)
  - 파트 2의 문서 수집 강의 뒤에 `/ax/vector-rag/`(벡터 RAG와 벡터 DB 고르기, 도해 VectorRag)와 `/ax/graph-rag/`(그래프 RAG, 도해 GraphRag)를 둠. 과정은 27강
  - 사내 지식 강의가 이미 키워드·벡터·하이브리드 비교를, 문서 수집 강의가 청킹을 다뤄서 겹치지 않게 벡터 DB 운영(근사 인덱스와 필터 순서, 저장소 고르기)과 그래프 RAG(관계·전체 요약, 색인 비용, 권한)로 나눔
  - 수치는 GraphRAG 논문·Microsoft Research 글·pgvector 등 공식 문서에서 확인한 것만 쓰고, 도구 사용 순위와 GraphRAG 문서 단위 권한 기능은 "확인 필요"로 표시함
  - 파트 2 산출물에 "검색 방식 선택 기록"을 더함
- [x] 11. 에이전트 개발 실무 강의 추가와 보강 (브랜치 `feat/ax-agent-dev`)
  - 겹침 확인: 툴 콜링 API 루프·LangChain·LangGraph·LangSmith·멀티 에이전트는 빈 곳, 구조화 출력(models)·MCP(agents, integration)·사람 승인(workflow)·비용(cost-control)은 이미 있음
  - 새 강의 셋을 파트 3에 둠: `/ax/tool-calling/`(integration 뒤, agents 앞, 도해 ToolCalling), `/ax/agent-frameworks/`(workflow 뒤, 도해 AgentFrameworks), `/ax/multi-agent/`(파트 3 끝, 도해 MultiAgent). 과정은 30강
  - 보강: agents에 MCP 2026-07-28판(`_meta`, 세 기능, 전송, 오류 두 종류, 주석, Python SDK), models에 공급사별 구조화 출력 위치, cost-control에 프롬프트 캐싱·스트리밍·모델 나눠 쓰기·배치, workflow에서 LangGraph 비교로 연결
  - 근거는 Anthropic·OpenAI·LangChain·MCP 공식 문서와 PyPI(확인일 2026-12-19). 문서에 모델 이름은 적지 않고 `MODEL` 자리로 둠. 코드 예시는 실행하지 않았다고 본문에 밝힘
  - 파트 3 산출물에 도구 정의서와 프레임워크 선택 기록을 더함

## 메모

- 검사 명령: `npm run validate`(저장소 루트), `npm --prefix training/site run typecheck`, `npm --prefix training/site run build`
