# 번외 자료

정규 챕터와 따로 두는 보충 자료예요. 수업에서 자주 막히는 곳을 골라 만들어요. 순서가 없어서 필요한 것만 골라 봐요.

<!-- curriculum:extras -->

| 제&#8288;목 | 다루는 내용 | 슬&#8288;라&#8288;이&#8288;드 | P&#8288;D&#8288;F |
| --- | --- | --- | --- |
| [터미널 환경에 적응하기](./terminal-path-help) | 탐색기와 터미널 맞춰 보기(`cd ..` `cd -` `cd ~`), 위치에 따라 달라지는 명령, `-h`와 `--help`, origin과 main 이름의 관례, git과 uv 도움말 읽기 | [열&#8288;기](https://axroadmap.com/decks/extras/terminal-path-help/terminal-path-help-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/terminal-path-help/terminal-path-help-slides.pdf) |
| [AI 에이전트 하네스 만들기](./agent-harness) | Claude Code로 보는 규칙 파일(CLAUDE.md, AGENTS.md), 도구와 MCP, 권한과 훅, 검사, 스킬, 서브에이전트. 프롬프트, 컨텍스트, 루프, 그래프로 넓어진 AI 엔지니어링의 흐름 | [열&#8288;기](https://axroadmap.com/decks/extras/agent-harness/agent-harness-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/agent-harness/agent-harness-slides.pdf) |
| [팀 레포 첫 세팅](./team-repo-setup) | 공개 레포로 만들기, `.gitignore`에 `.env*` `!.env.example` `certs/`, `.env.example`과 README와 PR 템플릿, 첫 `git push origin main`, main 보호(PR과 승인 1명, GH006), 합치기 버튼 하나와 자동 삭제, 팀원 clone 확인 | [열&#8288;기](https://axroadmap.com/decks/extras/team-repo-setup/team-repo-setup-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/team-repo-setup/team-repo-setup-slides.pdf) |
| [PR 리뷰하고 합치기](./pr-review) | 리뷰어 지정(`gh pr create --reviewer`), Files changed의 줄 댓글과 제안(suggestion), Comment·Approve·Request changes, `gh pr checkout`과 `gh pr review`, 같은 이름표에 push해서 반영하기, 승인 1개 규칙과 초안 PR | [열&#8288;기](https://axroadmap.com/decks/extras/pr-review/pr-review-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/pr-review/pr-review-slides.pdf) |
| [이슈로 일 나누기](./issue-planning) | 할 일을 이슈로 나누기(제목, 할 일 체크박스, 완료 조건, 이슈 템플릿), `--assignee`와 `@me`, 라벨 두 개, 번호를 넣은 브랜치와 PR 본문의 `Closes #3`, main이 아닌 브랜치로 합칠 때, Projects 보드, 큰 이슈 쪼개기와 버그 제보 | [열&#8288;기](https://axroadmap.com/decks/extras/issue-planning/issue-planning-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/issue-planning/issue-planning-slides.pdf) |
| [pull 받은 뒤 프로젝트가 안 돌아갈 때](./after-pull) | pull로 바뀐 파일 읽기(`git diff --stat HEAD@{1}`), `Module not found`와 `npm install`·`npm ci`, package-lock.json 충돌을 npm install로 다시 만들기, `.env.example`과 `.env.local`, `.nvmrc`와 `nvm use`, 포트와 `.next` 캐시 | [열&#8288;기](https://axroadmap.com/decks/extras/after-pull/after-pull-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/after-pull/after-pull-slides.pdf) |
| [비밀 값 나누기와 새어 나갔을 때](./secrets-sharing) | 비밀 값 가려내기와 `NEXT_PUBLIC_`, `.env.example`과 팀 공유 볼트, Vercel 환경 변수, GitHub push protection(GH013)과 그 한계, 새어 나갔을 때 키 바꾸기, 새 값 나누기, `git rm --cached` 순서 | [열&#8288;기](https://axroadmap.com/decks/extras/secrets-sharing/secrets-sharing-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/secrets-sharing/secrets-sharing-slides.pdf) |
| [push한 뒤 되돌리기](./undo-after-push) | push 전과 뒤의 되돌리기 비교, `git revert`와 `--no-edit`, 여러 커밋과 충돌(`--continue` `--abort`), merge 커밋의 `-m 1`과 GitHub PR Revert 버튼, reset 뒤 push 거절과 `--force`가 지우는 팀원 커밋, revert의 revert, 비밀 값을 push했을 때 | [열&#8288;기](https://axroadmap.com/decks/extras/undo-after-push/undo-after-push-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/undo-after-push/undo-after-push-slides.pdf) |
| [기록 거슬러 보기](./history-search) | 파일 하나의 기록(`git log -- 파일`, `-p`), 글자로 찾기(`git log -S`), 줄의 마지막 커밋(`git blame`, `-L`, `-w`), `git show`로 이유 읽기, Merge 줄과 GitHub 검색으로 PR 찾기, GitHub의 History와 Blame | [열&#8288;기](https://axroadmap.com/decks/extras/history-search/history-search-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/history-search/history-search-slides.pdf) |
| [Windows와 Mac이 섞인 팀](./mixed-os-team) | 줄 끝 문자 LF와 CRLF, `core.autocrlf`(Windows `true`, Mac `input`), 레포의 `.gitattributes`(`* text=auto eol=lf`)와 `git add --renormalize .`, 대소문자만 바꾼 파일 이름과 `git mv`, Linux 빌드의 Module not found, 경로와 `git update-index --chmod=+x` | [열&#8288;기](https://axroadmap.com/decks/extras/mixed-os-team/mixed-os-team-slides.html) | [받&#8288;기](https://axroadmap.com/decks/extras/mixed-os-team/mixed-os-team-slides.pdf) |

<!-- /curriculum:extras -->

새 번외는 `extras/주제` 폴더에 만들고 맨 위 `curriculum.json`의 `extras`에 한 줄 더한 뒤 `python3 tools/build_readme.py`를 쳐요.

---

[커리큘럼](../README.md)
