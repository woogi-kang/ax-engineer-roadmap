# 목표
training/site의 /ax/ 강의와 /tips/(harness) 글을 plan.md 계획대로 전부 다시 설계하고, 빠진 강의를 새로 만든다. 사람에게 묻지 말고 끝까지 진행한다.

# 시작 전에 읽을 것
- plan.md (전체 분석과 계획. 이 계획이 기준)
- fix-notes.md (있으면)
- training/CLAUDE.md, training/COURSE-WORKFLOW.md (레포 규칙. 여기 규칙을 따른다)
- PROGRESS.md (있으면 이어서 하기. 없으면 아래 목록으로 새로 만든다)

# 작업 순서 (PROGRESS.md에 체크리스트로 적고, 끝낼 때마다 체크)
1. 오리엔테이션 강의와 P1–P5 프로젝트 연결 (계획의 A 포함)
2. 링크·표기 불일치: 이미 PR 112로 끝남. 남은 것만 확인. knowledge의 FIN-01은 06 실습 데이터와 맞으니 그대로 둔다
3. 07 agents, 08 workflow 강의에 브라우저 전용 실습 분리 (components/AxAgentLab, AxWorkflowLab 등. 커밋 d1ce69da에 이전 시안이 있으니 참고만 하고 계획에 맞게 다시 만든다)
4. 새 강의 C: 도입과 기존 프로세스 정리
5. 전 강의 퀴즈 보강, 문체 통일
6. 새 강의 B, D, E, F (우선순위 높음)
7. 새 강의 G, H, I, J, K, L (중간)
8. 새 강의 M (낮음)
9. /ax/ 허브, /ax/lab, /ax/workbench, /tips/ 페이지의 목록·순서·링크를 새 구성에 맞게 정리 (lib/ax.ts 포함)

# 항목마다 반드시
- 기존 강의와 같은 파일 구조·컴포넌트·데이터 형식을 따른다. 새 라이브러리 추가 금지
- 실습은 브라우저에서만 돌아가야 한다 (서버·API 키 불필요)
- 사실을 지어내지 않는다. 확인이 필요한 도구·가격·버전은 "확인일: 2026-12-19"를 붙이거나 일반론으로 쓴다
- 해요체. 문체는 https://raw.githubusercontent.com/hjongc/humanizer-kr/main/SKILL.md 를 WebFetch로 읽고 그 기준으로 점검한다 (주소가 안 열리면 github.com/hjongc/humanizer-kr 에서 SKILL.md를 찾는다)
- 다음 검사를 모두 통과시킨다:
  npm --prefix training/site run validate
  npm --prefix training/site run typecheck
  npm --prefix training/site run build
- Task 도구로 리뷰 서브에이전트를 띄워 계획 대비 누락, 잘못된 링크, 지어낸 사실, 문체를 검토받고 지적사항을 고친다
- 통과하면 그 항목만 git add 해서 커밋한다 (git add training/ 처럼 통째로 넣지 말고 바뀐 경로만). 커밋 후 git push -u origin feat/ax-redesign
- PROGRESS.md 체크 갱신

# 금지
- dev나 main에 직접 push, merge 금지
- plan.md에 없는 큰 기능 추가 금지
- 파일을 통째로 다시 쓸 때 기존 내용이 잘리지 않았는지 git diff로 확인

# 마지막
- REPORT.md에 항목별로 한 일, 새로 만든 페이지 목록, 확인하지 못한 것, 남은 과제를 적고 커밋, push
- gh pr create --base dev --head feat/ax-redesign 로 PR을 올린다. 본문은 REPORT.md 요약
