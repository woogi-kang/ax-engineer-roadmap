**만든 파일**
- `training/site/components/AxAgentLab.tsx`, `AxAgentLab.module.css`: 07강 실습입니다. 상황 6개를 고르고 장치 4개(허용 목록·중복 차단·예산·구조화 인계)를 켜고 끄며 결과를 확인합니다.
- `training/site/components/AxWorkflowLab.tsx`, `AxWorkflowLab.module.css`: 08강 실습입니다. Tier 1 상황 3개에서 다음 행동을 고르고, 하네스 `check()` 승인 대조를 직접 해 봅니다.
- `training/site/public/ax/tools/lesson.md`, `guard.py`: 07강 실습 본문과 내려받을 파일입니다.
- `training/site/public/ax/approval/lesson.md`, `approval.py`: 08강 실습 본문과 내려받을 파일입니다.

**고친 파일**
- `lib/ax.ts`: 프로젝트 `tools`·`approval`를 추가했습니다. agents·workflow 강의의 `project`를 새 실습으로 바꿔 강의–실습 매핑을 연결했습니다.
- `app/ax/projects/[slug]/page.tsx`: 새 실습 컴포넌트 2개를 연결했습니다. approval 실습의 "함께 볼 수업"에 하네스 workflow를 추가했습니다.
- `app/ax/page.tsx`: 실습이 5개로 늘어 설계 시뮬레이터 번호 "04"가 겹칩니다. 그래서 `axNumber(projects.length)`(06)로 바꿨습니다.
- `content/ax/agents.md`, `content/ax/workflow.md`: Tier 1 실습 링크만 바꿨습니다.

**확인이 필요한 점**
1. `lib/study.ts`의 `projectText`가 `public/ax/{slug}/lesson.md`를 `<!-- practice -->` 기준으로 나눈다고 가정했습니다. 원문은 받지 못했습니다.
2. 새 CSS 모듈은 `composes`로 `AxReportLab.module.css`의 `lab`·`options`·`result` 클래스를 가져다 씁니다. `data-blocked` 스타일도 그 파일에 있다고 가정했습니다. 사용 중인 빌더(Turbopack 등)가 다른 파일에서 `composes`를 가져오는 방식을 지원하는지 확인이 필요합니다.
3. 07강 "예산 초과" 상황의 세 번째 호출(`list_returns · O-17`)은 화면 진행을 위해 정한 것입니다. 본문에는 호출 순서가 없습니다. 스텝·비용 수치(2/2, $0.0100)는 본문과 같습니다.
4. 장치를 꺼서 나오는 결과 중 일부는 장치 수치(호출당 $0.005)로 계산한 값이고, 본문 표에는 없습니다. 쓰기 실행, 5회 반복($0.0250), 중복 접수 2회가 여기에 해당합니다.
5. 아래 두 곳은 계획서 2번 작업(하네스 재배치·워크벤치 이동)과 겹쳐 그대로 두었습니다.
   - 허브 Phase 3 카드의 연계 실습은 아직 워크벤치입니다.
   - 하네스 페이지에서 새 실습으로 가는 링크는 추가하지 않았습니다.
6. `basics`에 넣은 챕터 디렉터리(`15-python-dict`, `19-python-functions`, `36-sql-basics`)는 기존 프로젝트가 쓰던 값을 재사용했습니다.

---FILES---
