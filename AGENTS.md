# 프로젝트 작업 지침

## 범위와 기존 변경

현재 사용자 요청을 기준으로 작업한다. 기존 미커밋 변경과 연구 근거를 보존하고, 파일 수정 전에 현재 내용을 읽는다. 구현·문서 수정 승인을 커밋·푸시·배포 승인으로 해석하지 않는다. 새 웹사이트는 별도 요청이 있을 때 만든다.

## 한국어 문장 작성

새 한국어 내용을 추가하거나 기존 한국어 문장을 고칠 때마다 `humanizer-kr` 스킬을 사용한다. 이 스킬은 [hjongc/humanizer-kr](https://github.com/hjongc/humanizer-kr)이다. 세션에 등록된 스킬의 `SKILL.md`를 읽고 전체 지침을 확인한다. 등록돼 있지 않으면 저장소의 `SKILL.md`와 `references/`를 읽고 적용한다. 사이트에 올리는 강의, 슬라이드, 실습, 문제, 미니 프로젝트, 설명 글도 모두 대상이다. 버전과 실행 방법은 [강의 제작 순서](training/COURSE-WORKFLOW.md#한국어-검토)에 적었다. 스킬 위치가 없거나 지침을 읽지 못했다면 그 상태를 알리고, 적용을 완료했다고 표시하지 않는다.

1. 먼저 출처와 범위를 확인하고 내용을 작성한다. 이 단계에서 사실·수치·날짜와 구현 여부를 정한다.
2. 추가하거나 고친 한국어 문장을 대상으로 번역체, 과장, 추상적인 표현, 반복되는 문장 구조를 찾는다.
3. 이미 올라간 글을 조금 고칠 때는 발견한 부분만 다듬고, 멀쩡한 기존 문장은 문체 통일을 이유로 다시 쓰지 않는다. 새로 쓴 글이나 전체를 다시 다듬기로 한 글은 어색한 문장이 있는 문단을 통째로 다시 쓴다. 기술 문서의 담백한 문체를 유지한다.
4. 윤문 전후의 고유명사, 수치, 날짜, 인용, 기술 약어와 근거 링크를 대조한다. 의미나 주장 범위가 바뀌면 해당 수정을 되돌린다.
5. 영어판이 같은 책임, 절차, 통과 기준과 한계를 설명하는지 확인한다.
6. `training/` 아래의 글은 쓰지 않은 세션이 처음부터 읽고 `training/korean-reviews/`에 기록을 남긴다. PR 양식에 체크만 한 글은 검토한 것으로 보지 않는다.

스킬의 변경률 기준은 내용 보강을 마친 초안과 윤문 결과 사이에 적용한다. 근거를 추가하는 작업과 문장을 다듬는 작업을 섞어 계산하지 않는다. 신규 내용이 길다는 이유로 필요한 근거를 지우지 않는다. 설치된 다른 스킬이나 시스템 설정을 일괄 갱신하는 행동은 문장 정리 작업에 포함하지 않는다.

## 근거와 검증

발표일, 실제 관측기간, 확인일을 구분한다. 접근하지 못한 출처, 자기보고 성과, 과거 공고를 현재 검증된 사실처럼 쓰지 않는다. 실습 지침을 추가한 것과 실행 코드를 구현한 것을 구분하며, 근거 없이 사례의 실행 단계나 성과 등급을 올리지 않는다.

변경한 부분에 맞는 문서·사례·실습 검사를 한 번 실행하고, 마칠 때 전체 검사(`npm run validate`)를 한 번 돌린다. 통과한 검사를 이유 없이 되풀이하거나 요청받지 않은 벤치마크를 돌리지 않는다. 공용 도구나 배포 설정처럼 영향이 넓은 변경은 더 확인한다. 자동 검사는 한영 문장의 의미나 사실 정확성을 보장하지 않으므로 본문을 별도로 검토한다. 완료 보고에는 실제 검사 결과와 남은 한계를 적는다. 요청 범위 밖에서 찾은 문제는 고치지 않고 목록으로 알린다.

다른 에이전트나 리뷰 봇의 지적은 코드와 출처에서 직접 확인한 뒤 반영한다. 틀린 지적이면 이유를 적고 넘어간다.

## 학습 자료(`training/`)

`training/` 아래 파일을 고치기 전에 [training/CLAUDE.md](training/CLAUDE.md)를 읽는다. 폴더, 수업 내용, 말투 규칙이 거기에 있고, 도구에 따라 하위 폴더의 `CLAUDE.md`를 자동으로 읽지 않는다.

## 브랜치와 스테이징 배포 흐름

웹페이지(`training/site/`)나 서비스 변경은 바로 `main`에 합치지 않고 스테이징을 거쳐 확인한다.

1. 작업은 피처 브랜치(`feat/*`, `fix/*` 등)에서 진행하고, 먼저 `dev` 브랜치로 PR을 열어 머지한다.
2. `dev` 브랜치에 반영되면 스테이징 환경(`dev.axroadmap.com`)에서 실화면과 동작을 확인한다. 스테이징 도메인에는 `training/site/functions/_middleware.js`를 통해 `X-Robots-Tag: noindex, nofollow`가 유지되어야 한다.
3. 스테이징 확인이 끝난 뒤에만 `dev` → `main` PR을 열어 운영(`axroadmap.com`)에 반영한다. 커밋·푸시·머지는 사용자 승인이 있을 때 실행한다.

## English Summary (for Codex and International Contributors)

Full English instructions live in [en/AGENTS.md](en/AGENTS.md). Key rules for agents working in this repository:

- **Scope & safety**: Work strictly within the user's request. Preserve uncommitted changes and research evidence. Never commit, push, or deploy unless explicitly asked.
- **Branching & staging**: Merge feature branches (`feat/*`, `fix/*`) into `dev` first, verify the live UI on `dev.axroadmap.com` (kept `noindex, nofollow` via `training/site/functions/_middleware.js`), and only then promote `dev` → `main` with user approval.
- **Evidence boundaries**: Distinguish publication dates, observation periods, and verification dates. Never upgrade a case's implementation stage or claim verified outcomes without evidence.
- **Bilingual parity**: Keep Korean (`README.ko.md`, root roadmap docs) and English (`README.md`, `en/`) editions aligned on scope, responsibilities, exit criteria, and limitations.
- **Verification commands**:
  - Docs, links, research registries, case boundaries, README rendering, and VOC Python tests: `npm run validate`
  - 10-stage AX Desk Python labs (116 tests): `cd labs && pytest`
  - Korean AX skills & capstone workbench tests (39 tests): `pytest skills/tests capstone/tests`
  - Browser practice engine smoke test (Node.js 26): `node --test training/site/engines/smoke.test.mjs`
  - Learning site TypeScript check: `cd training/site && npm run typecheck`
