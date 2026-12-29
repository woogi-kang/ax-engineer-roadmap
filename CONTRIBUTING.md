# 기여 안내

AX Engineer Roadmap은 기술 이름을 늘리는 것보다 현장에서 검증할 수 있는 판단 기준, 결과물, 운영 기록을 보강하는 기여를 우선한다.

## 기여할 수 있는 내용

- 빠진 역량·단계·실패 패턴
- 오래됐거나 본문 주장과 맞지 않는 출처
- 특정 산업에서 달라지는 제약과 반례
- 조직과 개인을 식별할 수 없게 정리한 배포 사례
- 템플릿 개선
- 오탈자, 깨진 링크, 접근성 개선
- 블로그에 올릴 뉴스, 팁, 후기

## 작은 수정은 바로 보내도 된다

오탈자, 깨진 링크, 어색한 문장 같은 작은 수정은 별도 준비 없이 보낼 수 있다.

- GitHub 화면에서 파일을 고쳐 Pull Request를 연다. Node.js와 Python을 설치하지 않아도 된다. 검사는 CI가 실행한다.
- 한국어판이나 영어판 중 한쪽만 고쳐도 된다. 다른 언어판은 메인테이너가 병합 전에 맞춘다.
- `korean-humanizer`를 적용하지 못했다면 PR에 그렇게 적는다. 메인테이너가 병합 전에 문장을 확인한다.
- 고칠 곳만 알리려면 [Issue](https://github.com/woogi-kang/ax-engineer-roadmap/issues/new/choose)로 남긴다.

새 사례와 역량 항목, 출처·수치 변경, 스크립트 수정은 아래 절차를 따른다.

## 기여 전에 확인할 것

1. [출처 정책](research/source-policy.md)을 읽는다.
2. 기존 Issue와 Pull Request를 검색한다.
3. 내용이 크게 달라지면 먼저 Issue에서 범위를 합의한다.
4. 회사·고객·동료의 비공개 정보가 없는지 확인한다.

## 로컬 준비와 전체 검사

작은 수정이 아니라면 로컬에서 검사한다. Node.js `22.23.4` 이상과 Python `3.11.18` 이상이 필요하다. 새로 복제한 저장소에서 CI와 같은 검사를 실행한다.

```bash
npm run verify
```

`verify`는 README 렌더링 검사에 필요한 의존성을 설치한 뒤 내부 링크, 한국어·영어 문서, 사례 메타데이터, 공개 사례·실패 사례·채용 기록 JSON, 버전이 서로 맞는지 검사한다. 이어 README 렌더링, 출처 기록 검사의 회귀 테스트, Beauty/D2C Python 테스트와 커밋 산출물 재현, npm 보안 감사를 확인한다. 외부 링크 전체 상태 검사는 네트워크에 의존하므로 `npm run check:external`과 GitHub Actions의 주간 검사에서 따로 실행한다.

## 웹사이트와 실습 엔진·Python 코드 랩

- 10단계 AX Desk 코드 랩을 확인하려면 `cd labs && pytest`를 실행한다. 한국형 AX 스킬과 캡스톤 서비스는 저장소 루트에서 `pytest skills/tests capstone/tests`로 검사한다.
- 실습 엔진만 확인하려면 저장소 루트에서 Node.js 26으로 `node --test training/site/engines/smoke.test.mjs`를 실행한다. 별도 설치나 수업 데이터가 필요 없다.
- 사이트를 고쳤다면 [실행 안내](training/site/README.md)에 따라 타입 검사와 정적 빌드를 실행한다. AX 프로젝트의 예제는 `python3 training/site/scripts/test_ax_projects.py`로 확인한다.
- 교안 목록이나 이동 링크를 고쳤다면 `training/`에서 `python3 tools/build_readme.py --check`를 실행한다. 학생이 쓰는 기존 주소는 유지한다.
- 실습 버그를 제보할 때는 챕터 주소와 실습 제목, 브라우저, 재현 단계, 예상한 결과와 실제 결과를 적는다. 실명이나 실제 고객 데이터는 예제에 넣지 않는다.

## 블로그 글

강의와 이어지지 않는 뉴스, 팁, 후기는 [블로그](https://axroadmap.com/blog/)에 올린다.

- 새 글은 [글감 제안](https://github.com/woogi-kang/ax-engineer-roadmap/issues/new?template=blog-proposal.yml)에서 주제를 먼저 맞춘다. 오탈자와 깨진 링크는 제안 없이 고쳐서 보낸다.
- 글 하나는 `training/blog/<영문-이름>/README.md` 하나이고, `dev`로 PR을 연다. 양식과 받는 기준은 [블로그 글 쓰는 법](training/blog/README.md)을 따른다.
- 뉴스에는 공식 발표 링크와 확인일을, 후기에는 직접 써 본 버전·기간·범위를 적는다. 이해관계와 제공받은 것은 글에 밝힌다.
- 블로그는 한국어로만 운영한다. 영어판은 만들지 않아도 된다.

## 로드맵 항목 형식

새 역량 항목에는 가능한 한 다음 내용을 포함한다.

```markdown
## 역량 이름

### 왜 필요한가
### 알아야 할 것
### 선택할 조건
### 직접 해볼 것
### 확인할 결과
### 실패 패턴
### 함께 합의할 사람
### 출처
```

도구나 강의를 추가할 때는 목록에 이름만 넣지 말고, 어떤 역량을 어떤 방식으로 연습하는 데 필요한지 설명한다.

한국어 로드맵 문서를 추가하면 같은 경로의 `en/` 문서도 함께 갱신한다. 영어판은 요약본이 아니라 같은 판단·실습·산출물 범위를 제공해야 한다.

## 한국어 문장과 용어

한국어 내용을 새로 추가하거나 문장을 고칠 때마다 `korean-humanizer` 스킬로 문장을 정돈한다. 이 스킬은 [hjongc/humanizer-kr](https://github.com/hjongc/humanizer-kr)이다. 설치하지 않았다면 저장소의 `SKILL.md`를 읽고 최소 수정 절차를 따른다. 출처를 확인해 초안을 쓴 뒤, 추가·수정한 구간에서 어색한 표현을 찾고 다듬은 다음 의미가 유지됐는지 다시 읽는다. 자세한 작업 순서는 [프로젝트 작업 지침](AGENTS.md)을 따른다.

- 사실·수치·날짜·고유명사·인용·기술 약어와 근거 링크를 윤문 때문에 바꾸지 않는다.
- 기술 문서는 담백한 설명체를 유지하고 기존의 자연스러운 문장을 일괄 치환하지 않는다.
- 영어판의 책임 범위와 검증 기준을 함께 대조한다. 자동 검사만으로 한영 의미가 같다고 판단하지 않는다.
- AX 엔지니어를 주 독자로 두고 다른 역할은 협업 책임을 설명할 때 등장시킨다.
- 승인·검수·운영 책임은 '사람'이라고만 쓰지 않고 역할이나 담당자를 적는다.
- 번역투와 추상어를 줄여 실제 업무에서 하는 행동으로 설명한다. 데이터 계약·API 계약처럼 통용되는 기술 용어는 유지한다.
- 코드 식별자, 상태값, 파일 경로와 명령은 번역하지 않는다.
- 새 용어는 첫 등장에 설명하고 관련 한국어·영어 문서를 함께 갱신한다.

## 사례 형식

사례에는 최소한 다음 내용이 필요하다.

- 문제와 사용자
- 기존 업무 흐름
- 제약과 이번 범위에서 제외한 목표
- 가설과 선택
- 구현·배포 범위
- 평가와 실패 처리
- 현업 적용·인수인계
- 결과와 한계
- 재사용할 패턴

새 사례는 사례 디렉터리에 `case.json`을 추가하고 [`case.schema.json`](case-studies/_schema/case.schema.json)을 따른다. `status`는 문서 준비 상태, `evidence_stage`는 실제로 확인한 근거 수준으로 나눠 기록한다.

현재 공개 결과와 목표 설계를 섞지 않는다. `current_write_impact`, `current_autonomy`, `implemented_project_stages`에는 공개 코드와 산출물이 실제로 입증한 범위만 기록한다. `implemented_project_stages`는 해당 단계의 기능 구현을 가리킨다. 최소 평가 수, 독립 검수 등 모든 통과 조건의 완료 기록은 아니다. 더 넓게 설계한 목표는 `designed_write_impact`, `designed_autonomy`, `designed_project_stages`에 둔다. `case.json`을 바꾸면 `npm run generate:cases`로 한국어·영어 사례 문서의 현재 범위와 설계 목표 표를 다시 생성하고 함께 커밋한다.

공개 조직 사례를 추가하거나 바꿀 때는 [`public-ax-cases.json`](research/public-ax-cases.json)을 고친다. 사례 본문은 각 사례의 `catalog`에 적는다. `claims`에 이미 있는 문장은 다시 적지 않고 주장 ID로 가리킨다. 한국어·영어 카탈로그의 한눈에 보기 표와 사례별 본문은 `npm run generate:public-cases`로 다시 생성한다. 이 구간은 직접 고치지 않는다. 문서 첫머리의 사례 수와 원문 URL 수는 문서에서 함께 고친다. 출처 유형, 도입 단계, 성과 검증을 서로 다른 필드로 유지한다.

실패·중단 사례는 성공 카탈로그와 분리해 [`ax-failure-cases.json`](research/ax-failure-cases.json)에 추가한다. 한국어·영어 문서의 요약표와 사례별 기록은 `npm run generate:failure-cases`로 다시 생성한다. 이 구간은 직접 고치지 않는다. 문서 첫머리의 건수와 원인별 표는 문서에서 함께 고친다. `related_case_studies`를 바꾸면 `npm run generate:failure-links`로 사례 문서의 `실패 사례 점검`과 사례 목록의 연결표를 다시 생성한다.

공고 기록은 [`hiring-signals.json`](research/hiring-signals.json)에 추가한다. 한국어·영어 해설의 기록 목록과 기록별 내용은 `npm run generate:hiring-signals`로 다시 생성한다. 이 구간은 직접 고치지 않는다. 문서 첫머리의 집계 문장은 문서에서 함께 고친다. 월간 목록은 [수집 기준](research/hiring-monthly/README.md)의 절차대로 JSON을 만든 뒤 `npm run generate:hiring-monthly`로 문서와 README 요약을 갱신한다.

직접 측정한 성과를 주장하려면 기간·표본·계산 방법을 제공한다. 공개할 수 없다면 해당 수치를 지우고 관찰 가능한 상태만 남긴다. 외부 조직이 발표한 수치를 인용할 때는 발표 주체와 미공개 조건을 명시하고 자체 발표와 독립 검증을 구분한다. 세부 기준은 [출처 정책](research/source-policy.md)을 따른다.

## Pull Request

- 한 PR에는 하나의 논점만 담는다.
- 변경 이유와 독자에게 미치는 영향을 설명한다.
- 새 링크에는 확인일과 출처 유형을 기록한다.
- 작은 수정이 아니라면 `npm run verify`를 실행한다.
- 자동 생성한 초안이라도 제출자가 사실, 책임 주체, 한국어 문장을 직접 검토한다.
- 한국어 추가·수정 구간에 `korean-humanizer`를 적용하고 의미 보존을 확인한다. 적용하지 못했다면 PR에 적는다.

## 라이선스

로드맵, 플랫폼 코드, 코드 랩, 스킬, 캡스톤, 교안·퀴즈·실습 데이터 등 이 저장소에 대한 모든 기여는 [MIT License](LICENSE)로 배포한다. 외부 글꼴·아이콘·라이브러리 등 제3자 자산 기준은 [NOTICE.md](NOTICE.md)를 따른다. 타인의 문서·표·그림을 그대로 복제하지 않는다.
