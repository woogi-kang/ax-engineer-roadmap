# 터미널과 Git 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| 터미널 기본 명령어 (`training/01-linux-terminal`) | 일부 | 0 | 3 | 3 | 보강 |
| Git 시작하기 (`training/02-git-basics`) | 일부 | 4 | 2 | 6 | 보강 |
| 브랜치 만들고 합치기 (`training/03-git-branch`) | 일부 | 2 | 3 | 6 | 보강 |
| 변경 내용 비교하기 (diff) (`training/04-git-diff`) | 전부 | 2 | 2 | 2 | 보강 |
| 커밋 기록 한눈에 보기 (`training/05-git-graph`) | 일부 | 3 | 1 | 5 | 보강 |
| 함께 작업하고 충돌 해결하기 (`training/06-team-repo`) | 일부 | 1 | 1 | 1 | 보강 |
| 변경 취소와 임시 저장 (restore, stash) (`training/07-git-restore-stash`) | 전부 | 2 | 1 | 3 | 보강 |
| merge와 rebase 비교 (`training/08-git-merge-ways`) | 일부 | 1 | 2 | 2 | 보강 |
| 파이썬 개발 환경 만들기 (uv) (`training/09-python-uv`) | 일부 | 2 | 0 | 2 | 보강 |
| Jupyter 노트북 사용하기 (`training/10-vscode-jupyter`) | 일부 | 0 | 1 | 1 | 보강 |
| GitHub CLI 사용하기 (`training/11-gh-cli`) | 일부 | 2 | 1 | 3 | 보강 |
| 팀 저장소 처음 설정하기 (`training/121-team-repo-setup`) | 일부 | 2 | 4 | 0 | 다시 쓰기 |
| 코드 리뷰와 PR 병합 (`training/122-pr-review`) | 일부 | 0 | 2 | 2 | 보강 |
| 이슈로 업무 나누기 (`training/123-issue-planning`) | 일부 | 1 | 3 | 2 | 보강 |
| pull 후 실행 오류 해결하기 (`training/124-after-pull`) | 일부 | 2 | 4 | 0 | 다시 쓰기 |
| API 키와 환경 변수 관리 (`training/125-secrets-sharing`) | 일부 | 2 | 3 | 1 | 보강 |
| 푸시한 커밋 되돌리기 (`training/126-undo-after-push`) | 일부 | 3 | 0 | 3 | 보강 |
| 변경 이력 추적하기 (log, blame) (`training/127-history-search`) | 일부 | 0 | 2 | 3 | 보강 |
| Windows·Mac 혼합 팀 설정 (`training/128-mixed-os-team`) | 일부 | 3 | 1 | 3 | 보강 |

## 터미널 기본 명령어

`training/01-linux-terminal` · 판정 `보강` · 실행 확인 `일부`

실행 메모: macOS 26.6.2, zsh, git 2.54.0, 새 홈 폴더와 작업 폴더용 git 설정으로 실행했어요. README 실습(주석 뺀 것)과 슬라이드 명령을 zsh와 bash에서 모두 순서대로 쳤어요. rm -rf ~, rm -rf / 같은 위험한 예시는 치지 않았어요. 리눅스 출력(GNU coreutils)과 Windows Git Bash는 이 컴퓨터에 없어서 못 돌렸어요.

공통 문제 표시: R1, R2, R3, R8

### 큼 · 01-1 · `training/01-linux-terminal/README.md:41`

- 원문: `Git Bash (Git을 설치하면 함께 설치)`
- 문제: Windows 수강생은 이 강의를 Git Bash로 시작해야 하는데, 어디서 무엇을 받아 설치하는지 강의 화면에 없어요. 맥도 28쪽에서 git init을 치니 Git이 있어야 하는데 안내가 없어요. 설치 링크는 사이트 밖 커리큘럼 문서에만 있어서, 첫 강의에서 바로 멈춰요.
- 근거(원문대조): training 전체에서 git-scm, brew install git, xcode-select를 찾았어요. training/README.md:271(Windows 링크 한 줄)과 124, 126, 127, 128강에만 나오고 01~11강 README와 사이트 /start에는 없어요.
- 고칠 방법: "시작하기 전에"에 운영체제별 설치 순서를 넣어요. Windows는 Git for Windows 받는 곳과 설치 화면에서 그대로 둘 것, 맥은 git --version을 쳤을 때 나오는 설치 창, 끝으로 git --version 출력으로 확인하는 줄까지 적어요.
- 작업 크기: 중

### 큼 · R8-01 · `training/01-linux-terminal/README.md:93`

- 원문: `pwd # 지금 위치`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 93, 94, 96, 112, 113, 114, 115, 122, 123, 124, 125, 126, 133, 134. 오류 없이 다른 결과가 나오는 줄: 95. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 88행에 '`#` 뒤는 설명이라 치지 않아도 돼요'라는 안내가 있지만, 쳐도 괜찮다는 말로 읽히고 실패한다는 경고는 없어요. 복사 버튼은 설명까지 복사해요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). 93행 pwd: too many arguments, 96행 cd: too many arguments, 122행 mv: 옮기기 is not a directory. README 88행 '`#` 뒤는 설명이라 치지 않아도 돼요.'가 실습 탭 첫 코드 칸 바로 위에 보여요. 사이트 복사 버튼은 # 설명까지 복사해요(LessonTools.tsx:46-50, 01·03·06·125·128강 화면에서 눌러 클립보드로 확인).
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각에서 큼으로 바꿈. zsh에서 pwd와 cd가 too many arguments로 실패해 practice에 못 들어가고, 이어서 치면 memo.md가 홈에 생겨 4번 실습이 모두 실패해요. 다만 바로 위 88행에 '# 뒤는 치지 않아도 돼요'가 있어서 손으로 치는 사람은 피해요.

### 큼 · 01-2 · `training/01-linux-terminal/README.md:133`

- 원문: `ls -a # 점(.)으로 시작하는 숨김 파일까지`
- 문제: 실습 5 제목은 "숨김 파일 보기"인데 숨김 파일을 만드는 줄이 없어요. 실습 4 끝에서 notes를 지워 폴더가 비었기 때문에 ls -a를 쳐도 .와 ..만 나와요. 무엇이 숨김 파일인지 볼 수 없고, 왜 비었는지도 설명하지 않아요.
- 근거(실행): 주석을 뺀 README 실습 1~5를 새 홈에서 zsh로 순서대로 실행했어요. ls -a 출력은 ".", ".." 두 줄이에요. 슬라이드 28~29쪽에는 git init과 touch README.md가 있어서 .git이 보여요.
- 고칠 방법: ls -a 앞에 touch .secret.md(또는 28쪽처럼 git init)와 ls 한 줄을 넣고, ls와 ls -a의 결과가 어떻게 다른지 먼저 예상하게 해요.
- 작업 크기: 소

### 작음 · 01-4 · `training/01-linux-terminal/README.md:44`

- 원문: `명령은 세 운영체제에서 똑같이 동작해요`
- 문제: 맥에서 치면 오류 문장과 ls 모양이 슬라이드와 달라요. 처음 배우는 사람은 오류 문장이 다르면 잘못 친 줄 알아요. 28쪽 git init도 설정 전이라 힌트가 먼저 여러 줄 나와요.
- 근거(실행): zsh와 git 2.54.0에서 실행했어요. "zsh: command not found: sl", "cd: no such file or directory: notse", "rm: notes: is a directory"처럼 순서와 글자가 달라요. git init은 "hint: Using 'master' as the name for the initial branch" 등 힌트를 먼저 보여 줘요.
- 고칠 방법: 이 줄 아래에 맥(zsh)과 Git Bash의 같은 오류를 나란히 놓은 표를 세 줄로 넣고, git init 힌트는 2강에서 없앤다고 한 문장 적어요.
- 작업 크기: 소

### 작음 · 01-5 · `training/01-linux-terminal/README.md:103`

- 원문: `echo "# hello" > memo.md`
- 문제: 학습 목표에 "마크다운 파일을 만들고 기본 기호를 써요"가 있는데, 직접 쓰는 것은 # 한 줄뿐이에요. 목록, 굵은 글씨, 코드 칸은 12쪽에서 보기만 하고 써 볼 자리가 없어요.
- 근거(원문대조): README 실습 1~5와 practice.json 23칸을 모두 봤어요. 마크다운 기호를 쓰는 명령은 이 줄과 그 변형뿐이고, 확인 문제도 f3 하나예요.
- 고칠 방법: 편집기로 memo.md에 제목, 목록 두 줄, 굵은 글씨를 적고 cat으로 확인하는 실습을 한 칸 넣어요.
- 작업 크기: 소

### 작음 · 01-3 · `training/01-linux-terminal/slides/err-cd.html:9`

- 원문: `notes&#160;&#160;todo.md`
- 문제: 31~33쪽 오류 장면의 ls가 앞에서 이미 지운 notes와 todo.md를 다시 보여 줘요. 2쪽 노트는 6~33쪽이 practice 폴더 하나로 이어진다고 했는데, 따라 친 폴더에는 README.md와 .git만 있어요. 33쪽 마지막 ls도 바로 위에서 만든 folder와 my가 빠지고 my folder만 나와요.
- 근거(실행): 슬라이드 명령을 6쪽부터 순서대로 실행하면 30쪽 뒤의 ls에 notes와 todo.md가 없어요. mkdir my folder 뒤 ls는 README.md, folder, my예요. 이 둘을 지우고 mkdir "my folder"를 해야 my folder만 남아요(README.md도 같이 보여요).
- 고칠 방법: 오류 장면 앞에 mkdir notes와 touch todo.md를 넣거나, 노트에 "예시로 새로 만든 폴더"라고 밝혀요. 33쪽은 folder와 my를 지우는 줄을 넣어요.
- 작업 크기: 소

## Git 시작하기

`training/02-git-basics` · 판정 `보강` · 실행 확인 `일부`

실행 메모: macOS 26.6.2, zsh, git 2.54.0, 새 홈 폴더와 작업 폴더용 git 설정으로 실행했어요. GitHub 원격은 로컬 bare 저장소로 대신해 슬라이드와 README 명령을 모두 쳤어요. 실제 GitHub push, 저장소 만들기, 로그인은 계정이 필요해서 실행하지 않았고 공식 문서로 확인했어요. Windows Git Bash는 못 돌렸어요.

공통 문제 표시: R1, R2, R3, R8

### 심각 · 02-2 · `training/02-git-basics/README.md:107`

- 원문: `git push origin main`
- 문제: GitHub에 처음 push할 때 하는 로그인을 가르치지 않아요. 21쪽 노트에 "GitHub 로그인이나 토큰 입력 창이 뜰 수 있어요"라고만 있어요. 맥은 Username과 Password를 물어보는데 GitHub 비밀번호를 넣으면 거절돼요. 계정 만들기, 로그인 방법, 거절됐을 때 나오는 문장과 해결이 없어서 push, pull, clone 실습 전체가 여기서 멈춰요. 로그인 방법은 11강에서야 나와요.
- 근거(공식문서): GitHub 문서 docs.github.com/en/get-started/git-basics/about-remote-repositories(2026-12-22 확인)는 HTTPS로 물어보는 비밀번호 자리에 개인 액세스 토큰을 넣으라고 해요. caching-your-github-credentials-in-git 문서를 보면 Git for Windows에는 Git Credential Manager가 들어 있고 맥은 따로 준비해야 해요. 19쪽 노트는 github.com에 로그인하라고만 하고, 01~10강 README와 슬라이드에서 가입과 git 로그인 방법을 찾지 못했어요. 처음 나오는 곳은 11-gh-cli/README.md의 gh auth login이에요. 실제 push는 계정이 필요해 실행하지 않았어요.
- 고칠 방법: 실습 3 앞에 "GitHub 계정과 첫 로그인" 절을 넣어요. Windows는 브라우저 로그인 창 순서, 맥은 gh auth login(11강 방식)을 먼저 하도록 하고, 비밀번호가 거절될 때의 실제 문장과 해결을 문제 해결 표에 더해요. 11강까지 gh를 쓰지 않는 규칙과 부딪히니 규칙 예외를 정해야 해요.
- 작업 크기: 중
- 재확인: 심각 그대로. GitHub 문서(about-remote-repositories, 2026-12-22 확인)는 git의 비밀번호 인증이 없어졌고 비밀번호 자리에 토큰을 넣으라고 해요. README 실습 3과 문제 해결 표에는 안내가 없고, 사이트에서 접혀 있는 21쪽 노트의 한 줄에도 토큰을 만드는 방법은 없어서 Git Credential Manager가 없는 맥(이 맥의 기본값은 osxkeychain)에서는 여기서 멈춰요.

### 심각 · R8-02 · `training/02-git-basics/README.md:116`

- 원문: `git fetch origin # 받아만 오기`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 116, 117, 118. 오류 없이 다른 결과가 나오는 줄: 94, 96. 네트워크나 설치가 필요해 확인하지 않은 줄: 113. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): macOS zsh를 설정 없이(zsh -f -i) 켜고 임시 저장소에서 줄마다 붙여 넣어 주석을 뺀 명령과 비교(2026-12-22). 116줄 → fatal: couldn't find remote ref #; 117줄 → fatal: ambiguous argument '#': unknown revision or path not in the working tree.; 94줄 → On branch main
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 소
- 재확인: 심각 그대로. fetch, log, pull 세 줄이 모두 fatal로 끝나고, git status는 파일이 있는데도 nothing to commit이라고 나와요. 이 강의에는 #를 빼라는 말이 없어요.

### 심각 · 02-1 · `training/02-git-basics/slides/s11-ahead.html:28`

- 원문: `$ git add hello.md`
- 문제: 22쪽은 hello.md를 고치는 명령 없이 add부터 시작해요. 21쪽까지 따라 온 폴더에는 바뀐 것이 없어서 커밋이 만들어지지 않고, 23쪽 push도 보낼 것이 없어요. 이 파트의 핵심인 "커밋은 했는데 GitHub에는 없는 상태"를 못 봐요. 노트와 실습 칸 s11-ahead-1에도 고치는 명령이 없어요.
- 근거(실행): 1~21쪽을 순서대로 친 저장소에서 실행했어요. git commit -m "feat: 끝인사 추가" → "nothing to commit, working tree clean", 이어서 git push origin main → "Everything up-to-date".
- 고칠 방법: git add 앞에 echo "bye" >> hello.md를 넣어요. 화면, 노트, practice.json의 s11-ahead-1을 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. 21쪽까지 친 저장소에서 22쪽(실습 11)을 그대로 치면 `nothing to commit, working tree clean`이고, 23쪽 push는 `Everything up-to-date`예요. 고치는 명령은 화면, 노트, 실습 칸 어디에도 없어요.

### 심각 · 02-3 · `training/02-git-basics/slides/s13-clone.html:31`

- 원문: `$ cd ~/projects`
- 문제: 받아 오기 실습을 혼자 따라 할 수 없어요. 24쪽 cd ~/projects는 만든 적 없는 폴더라 실패해요. README:113은 위치를 옮기라는 말 없이 hello-git 안에서 clone하게 되어 저장소 안에 저장소가 생겨요. 25~26쪽에서 받아 올 팀원 커밋은 노트에만 말로 있고 명령이 없어서, fetch와 pull을 쳐도 화면과 같은 결과가 나오지 않아요.
- 근거(실행): 처음에는 24쪽의 cd 한 줄만 보고 큼으로 적었어요. clone은 그대로 되고 뒤의 reset 실습도 이어지기 때문이에요. 25~26쪽까지 이어서 다시 보니 화면의 `3f9a2c1..e73617d main -> origin/main`과 `README.md | 1 +`가 나올 수 없었어요. 두 번째 폴더(hello-git-lee)에서 README.md를 커밋하고 push하게 하면 fetch와 pull이 화면과 같은 모양으로 나와요(직접 실행).
- 고칠 방법: 같은 컴퓨터에 두 번째 폴더를 만들어 팀원 역할을 하게 해요. cd ~, git clone 주소 hello-git-lee, README.md 만들고 add, commit, push까지 명령으로 적고, 원래 폴더로 돌아와 fetch와 pull을 치게 해요. 24쪽의 ~/projects도 같은 이름으로 바꿔요.
- 작업 크기: 중
- 재확인: 심각 그대로. `cd ~/projects`는 실패하고 clone은 hello-git 안에 또 생겨요. 25~26쪽에 필요한 팀원 push는 접힌 24쪽 노트에 말로만 있어서, 이어 치면 fetch는 출력이 없고 pull은 `Already up to date.`예요.

### 큼 · 02-4 · `training/02-git-basics/slides/s18-revert.html:35`

- 원문: `$ git revert HEAD`
- 문제: git revert를 치면 메시지를 고치는 편집기(보통 vim)가 열려요. 화면은 바로 커밋된 결과만 보여 주고 노트와 README 135줄에도 말이 없어요. vim을 처음 보는 수강생은 나가는 법을 몰라 터미널을 닫고, 커밋은 만들어지지 않아요. 닫는 방법은 3강 24쪽에서 처음 나와요.
- 근거(실행): 진짜 터미널(pty, TERM=vt100)에서 git revert HEAD를 치면 vi가 열리고, :wq와 Enter를 쳐야 [main ...] Revert 줄이 나와요.
- 고칠 방법: 34쪽 화면에 "편집기가 열리면 Esc, :wq, Enter" 줄을 넣고 README의 되돌리기 표 아래에도 적어요. 수업에서 편집기를 피하고 싶으면 git revert --no-edit HEAD를 쓰고 뜻을 한 줄로 풀어요.
- 작업 크기: 소

### 큼 · 02-5 · `training/02-git-basics/slides/s5-edit.html:20`

- 원문: `$ echo "world" >> hello.md`
- 문제: 14, 15, 30쪽이 >>를 설명 없이 써요. 1강은 >가 "지우고 새로 써요"라고만 가르쳤어요. >로 잘못 치면 앞 줄이 지워져서 뒤 화면의 내용과 달라지는데 까닭을 알 수 없어요. README 91줄과 10쪽의 &&도 처음 나오는 기호인데 설명이 없어요.
- 근거(원문대조): 01~03강 README, 슬라이드, 노트와 번외 terminal-path-help에서 >>와 &&의 뜻을 적은 문장을 찾지 못했어요. 1강 11쪽 노트는 >만 다뤄요.
- 고칠 방법: 14쪽 노트와 README 실습 2에 ">>는 끝에 한 줄 더하기, >는 지우고 새로 쓰기"를 두 줄로 견줘요. &&는 두 줄로 나눠 쓰거나 "앞이 성공하면 이어서"라고 풀어요. 1강에 >>를 넣는 쪽이 더 나아요.
- 작업 크기: 소

### 작음 · 02-7 · `training/02-git-basics/README.md:32`

- 원문: `문제 해결`
- 문제: 덱이 44장이라 40장 규칙을 넘어요. 나누지 않고 줄이는 쪽을 권해요. 문제 해결 7장(37~43쪽)은 README 문제 해결 표와 내용이 겹치고, index.lock과 push 거절은 증상과 해결이 두 장씩이에요.
- 근거(원문대조): deck.json의 order가 44장이에요. err-lock과 err-lock-fix, err-rejected와 err-rejected-fix가 짝이고, terms와 terms2, reset-modes와 reset-vs-revert도 이어 붙일 수 있어요.
- 고칠 방법: err 짝 두 묶음을 한 장씩으로 합치고 용어 두 장을 한 장으로 줄이고 status-table을 README로 옮기면 40장이에요. 나눠야 한다면 1~28쪽을 02에 두고 되돌리기와 문제 해결(29~43쪽)을 새 챕터로 떼요.
- 작업 크기: 중

### 작음 · 02-8 · `training/02-git-basics/README.md:39`

- 원문: `Git의 모든 명령은 파일을 아래 네 칸 사이로 옮기는 일이에요.`
- 문제: 바로 이 강의에 나오는 status, log, config, remote는 아무것도 옮기지 않아요. 모든 명령이라는 말을 믿으면 log를 칠 때도 무엇이 옮겨졌는지 찾게 돼요.
- 근거(원문대조): 같은 README의 명령어 요약에 git status, git log --oneline, git remote -v가 "보기" 명령으로 적혀 있어요.
- 고칠 방법: "add, commit, push, pull은 파일을 네 칸 사이로 옮기는 명령이에요"로 줄여요.
- 작업 크기: 소

### 작음 · 02-9 · `training/02-git-basics/README.md:91`

- 원문: `mkdir hello-git && cd hello-git`
- 문제: 어느 폴더에서 시작하는지 적지 않았어요. 1강 끝은 git init을 한 ~/practice라서, 그대로 치면 저장소 안에 저장소가 생겨요. "시작하기 전에" 절도 없고, 홈 경로는 1강이 /home/kim, 2강이 /Users/kim이에요.
- 근거(원문대조): 1강 28쪽의 git init과 2강 README, 10쪽 화면을 견줬어요. 2강 README에는 cd ~ 줄이 없어요.
- 고칠 방법: 실습 2 첫 줄에 cd ~를 넣고 "시작하기 전에" 절에 시작 위치와 GitHub 계정을 적어요. 홈 경로는 한쪽으로 맞춰요.
- 작업 크기: 소

### 작음 · 02-11 · `training/02-git-basics/README.md:94`

- 원문: `git add hello.md`
- 문제: Windows에서 Git을 기본값으로 설치하면 첫 git add에서 줄 끝 문자 경고가 나와요. 설명이 없어서 처음 배우는 사람은 실패한 줄 알아요. 이 경고는 19강(128)에서야 다뤄요.
- 근거(실행): Git for Windows 설치 스크립트(build-extra의 install.iss, 2026-12-22 확인)의 기본값은 core.autocrlf true예요. 맥에서 core.autocrlf를 true로 두고 git add를 치면 "warning: in the working copy of 'hello.md', LF will be replaced by CRLF the next time Git touches it"이 나와요. Windows에서 직접 돌리지는 못했어요.
- 고칠 방법: 12쪽 노트와 문제 해결 표에 "경고일 뿐이고 add는 됐어요. 자세한 것은 19강"이라고 한 줄 넣어요.
- 작업 크기: 소

### 작음 · 02-6 · `training/02-git-basics/slides/reflog.html:29`

- 원문: `그 해시로 reset --hard 하면 main이 다시 그 커밋을 가리켜요`
- 문제: 같은 노트가 reflog 기록이 기본 90일 정도 남는다고 해요. reset으로 어느 이름표에서도 떨어진 커밋은 기본이 30일이에요. 되찾으려는 커밋이 바로 이 경우예요.
- 근거(공식문서): git-scm.com/docs/git-gc(2026-12-22 확인): gc.reflogExpire 90일, gc.reflogExpireUnreachable 30일. 40일 전 날짜로 커밋하고 reset한 저장소에서 git gc를 돌리면 reflog가 비었어요.
- 고칠 방법: "보통 90일, reset으로 떨어진 커밋은 30일"로 고쳐요.
- 작업 크기: 소

### 작음 · 02-10 · `training/site/content/experiments/02-git-basics.json:17`

- 원문: `"run": "git commit -m \"할인\""`
- 문제: 직접 해 보기의 커밋 메시지가 "메뉴판 만들기", "할인", "다시 할인"이에요. 같은 강의가 feat:, fix:로 쓰라고 가르치는데 바로 옆 예시가 다르게 써요.
- 근거(원문대조): 02 README 학습 목표 21줄(Conventional Commits)과 이 파일 7, 17, 29줄을 견줬어요.
- 고칠 방법: "feat: 메뉴판 추가", "feat: 아메리카노 할인"처럼 바꾸고 문제 글의 명령도 같이 고쳐요.
- 작업 크기: 소

## 브랜치 만들고 합치기

`training/03-git-branch` · 판정 `보강` · 실행 확인 `일부`

실행 메모: macOS 26.6.2, zsh, git 2.54.0, 새 홈 폴더와 작업 폴더용 git 설정으로 실행했어요. 슬라이드 4~71쪽 명령을 화면 그대로 한 번, 노트대로 파일을 고쳐 넣어 한 번 쳤어요. 충돌 시나리오 6가지와 오류 장면도 모두 재현했어요. PR 합치기는 다른 폴더에서 --no-ff merge로 흉내 냈고, GitHub 웹의 PR 화면(49, 50, 66쪽)은 계정이 필요해 미실행이에요.

공통 문제 표시: R1, R2, R8

### 심각 · R8-03 · `training/03-git-branch/README.md:105`

- 원문: `git branch # 브랜치 목록, * 가 지금 있는 곳`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 105, 106, 107, 120, 138, 139, 140, 141, 142. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): macOS zsh를 설정 없이(zsh -f -i) 켜고 임시 저장소에서 줄마다 붙여 넣어 주석을 뺀 명령과 비교(2026-12-22). 105줄 → usage: git branch [<options>] [-r | -a] [--merged] [--no-merged]; 106줄 → usage: git branch [<options>] [-r | -a] [--merged] [--no-merged]
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. 브랜치 만들기와 옮겨 가기가 실패해서 커밋이 main에 쌓이고, 다음 단계 merge가 not something we can merge로 멈춰요. 안내가 없어요.

### 심각 · 03-1 · `training/03-git-branch/slides/p0-branch.html:5`

- 원문: `$ git checkout -b feature/login-button`
- 문제: 14쪽에서 git switch -c feature/login-button으로 이미 만든 이름이라 47쪽에서 만들기가 실패해요. 노트에 checkout 출력을 뺐다고만 적혀 있어 실패한 줄 모르고 계속 치게 돼요. 그러면 로그인 버튼 커밋은 main에 들어가고, 48쪽에서 올린 브랜치에는 새 커밋이 없어서 PR을 만들 수 없어요.
- 근거(실행): 1쪽부터 순서대로 치면 "fatal: a branch named 'feature/login-button' already exists"가 나와요. 이어서 커밋하면 [main 084ed8c]에 들어가고, 올린 뒤 git log --oneline origin/main..origin/feature/login-button은 비어 있어요. 실습 칸 switch-1과 p0-branch-1도 같은 이름을 써요.
- 고칠 방법: 14쪽 예시 이름을 뒤에서 안 쓰는 것(예: feature/signup-form)으로 바꾸고, 바로 git switch main과 git branch -d로 정리하는 줄을 넣어요.
- 작업 크기: 소
- 재확인: 심각 그대로. 1쪽부터 이어 치면 47쪽에서 `fatal: a branch named 'feature/login-button' already exists`가 나오고 커밋은 main에 들어가요. 48쪽에서 올린 브랜치는 `git log origin/main..origin/feature/login-button`이 비어 있어 PR을 만들 수 없어요. README 실습만 따라 하면 이 문제는 없어요.

### 큼 · 03-4 · `training/03-git-branch/practice.json:741`

- 원문: `"cmd": "git commit -m",`
- 문제: 65쪽 실습 칸이 메시지 없는 git commit -m만 정답으로 받아요. 배운 대로 메시지까지 한 줄로 치면 "수업에서 친 명령과 달라요"가 나와요. 화면에서 줄이 넘어간 것을 명령과 출력으로 잘못 옮긴 거예요.
- 근거(실행): site/components/practice/ReplayCell.tsx의 same()은 cmd 전체가 같아야 통과시켜요(코드로 확인, 눌러 보지는 않았어요). git 2.54.0에서 git commit -m만 치면 "error: switch `m' requires a value"예요.
- 고칠 방법: cmd를 git commit -m "fix: 팀원과 로그인 제목 충돌 해결"로 합치고 출력 줄에서 메시지를 빼요. 65쪽 화면도 한 명령으로 보이게 $ 줄 하나로 고쳐요.
- 작업 크기: 소

### 큼 · 03-2 · `training/03-git-branch/slides/b4-commit.html:5`

- 원문: `$ git add login.md`
- 문제: 파일을 고치는 명령이 화면과 실습 칸에 하나도 없어요. 10쪽을 그대로 치면 login.md가 없다고 멈추고, 11, 21, 23, 27, 40, 41, 44, 47쪽도 무엇을 적는지 노트에만 말로 있어요. README 실습은 1~3부와 7부만 다뤄서 갈라진 merge, reset, 충돌(목표 4, 5)을 직접 만들어 볼 명령이 어디에도 없어요. README 108줄의 printf도 처음 나오는 명령인데 설명이 없어요.
- 근거(실행): 10쪽 그대로 → "fatal: pathspec 'login.md' did not match any files", 이어서 "nothing to commit". 노트대로 파일을 만들어 넣으면 나머지는 화면과 같은 결과가 나왔어요(branch -d 거절 문장의 모양만 새 git에서 조금 달라요). README 실습 절(100~145줄)과 practice.json 45칸에서 reset과 충돌 앞의 파일 고치기 명령을 찾지 못했어요.
- 고칠 방법: README에 "갈라진 길 합치기", "reset 세 가지", "충돌 만들고 풀기" 실습을 echo와 printf까지 포함한 명령으로 넣어요. 화면에는 고치는 명령을 한 줄씩 더하고 실습 칸에도 넣어요.
- 작업 크기: 중

### 큼 · 03-3 · `training/03-git-branch/slides/u1-oops.html:39`

- 원문: `다음 세 장은 모두 이 상태에서 옵션만 바꿔 실행한 결과예요`
- 문제: 되돌리기 세 가지를 견주는데, 한 가지를 해 본 뒤 처음 상태로 돌아가는 방법이 없어요. 28~30쪽이나 32~34쪽을 화면 순서대로 치면 커밋이 하나씩 더 지워져요. 27쪽 노트의 "다시 커밋하고"를 merge에 쓰면 부모가 하나인 보통 커밋이 돼서 38쪽 브랜치 지우기까지 막혀요.
- 근거(실행): 27~34쪽을 화면 순서대로 치면 두 번째 reset에서 README.md와 hello.md가 함께 빠지고, 끝에는 main이 "feat: 인사말 추가"까지 내려가요. 35쪽 merge는 "untracked working tree files would be overwritten"으로 멈춰요. merge를 --soft로 되돌린 뒤 다시 커밋하면 git branch -d docs/login-guide가 "not fully merged"로 거절돼요. git reset --hard HEAD~1 뒤 git merge docs/login-guide는 됐어요.
- 고칠 방법: 각 장 끝에 "처음으로 돌아가기" 줄을 넣어요. 일반 커밋은 add와 commit, merge는 git reset --hard 뒤 git merge docs/login-guide예요. 세 옵션을 나란히 놓고 한 번에 바꿔 보는 장면으로 만들면 이 문제가 없어져요.
- 작업 크기: 중

### 작음 · 03-7 · `training/03-git-branch/README.md:35`

- 원문: `| 5. 되돌리기 | 26–38 |`
- 문제: 덱이 72장, 파트가 10개라 40장, 6파트 규칙을 크게 넘어요. 나누는 것이 맞아요. 6강 덱도 같은 줄 충돌, 충돌 표시, pull 설정, PR 케이스를 다시 다뤄요.
- 근거(원문대조): deck.json의 order가 72장이에요. 06 README 구성표의 3부(18~23쪽), 5부(26~39쪽)와 03의 6~8부가 겹쳐요.
- 고칠 방법: 1~5부(1~38쪽, 브랜치, 합치기, 되돌리기)를 03에 남겨요. 충돌 풀기, GitHub에서 함께, 충돌 시나리오(39~68쪽)는 새 챕터로 떼고, 그중 pull과 PR 충돌(63~67쪽)은 6강에 합쳐 줄여요. 문제 해결 3장은 README 표로 옮겨요.
- 작업 크기: 대

### 작음 · 03-5 · `training/03-git-branch/README.md:84`

- 원문: `` 일반 커밋을 `--hard`로 지우면 그 변경은 남는 곳이 없어요. ``
- 문제: 36쪽 화면도 같은 말을 해요. 그런데 30쪽 노트와 2강 33쪽은 reflog로 해시를 찾아 되돌릴 수 있다고 가르쳐요. 이 줄만 읽으면 되찾기를 포기해요.
- 근거(실행): --hard로 지운 뒤 git reflog에 지운 커밋 해시가 남아 있는 것을 실행해 봤어요. 02 README 136줄도 reflog로 돌아가라고 해요.
- 고칠 방법: "브랜치에는 남지 않아요. 급하면 2강의 git reflog로 해시를 찾아요"로 고쳐요. 커밋하지 않은 변경은 되찾을 수 없다는 주의는 그대로 둬요.
- 작업 크기: 소

### 작음 · 03-8 · `training/03-git-branch/slides/p0-branch.html:39`

- 원문: `충돌을 푼 main을 git push origin main으로 올려 둔 상태예요`
- 문제: 앞 화면과 README 어디에도 이 push가 없어요. README 실습 2에서 3으로 넘어가면 PR에 "로그인 화면 추가" 커밋까지 같이 올라가요. 46쪽의 "main에는 직접 push하지 않아요"와도 부딪혀 보여요.
- 근거(실행): README 실습 1~3을 순서대로 치면 origin/main은 첫 커밋 자리에 있고, 올린 브랜치에는 로그인 화면과 로그인 버튼 커밋 두 개가 들어 있어요.
- 고칠 방법: 실습 2 끝에 git push origin main을 넣고, "여기까지는 혼자 쓰던 저장소라 직접 올려요. 이제부터는 PR로 합쳐요"라고 경계를 적어요.
- 작업 크기: 소

### 작음 · 03-6 · `training/03-git-branch/slides/sc-pull.html:10`

- 원문: `git 2.27부터 이렇게 물어봐요`
- 문제: 2.27은 경고만 하고 합쳤어요. fatal로 멈추는 것은 2.33.1부터예요.
- 근거(공식문서): git 소스 builtin/pull.c를 태그별로 봤어요(2026-12-22). v2.33.0에는 "Need to specify how to reconcile divergent branches"가 없고 v2.33.1에는 있어요. 2.27.0 릴리스 노트는 경고를 낸다고 적었어요.
- 고칠 방법: "git 2.33.1부터 이렇게 멈춰요"로 고쳐요.
- 작업 크기: 소

### 작음 · 03-10 · `training/03-git-branch/slides/switch.html:16`

- 원문: `하는 일과 출력은 같아요`
- 문제: 성공했을 때만 같아요. 없는 브랜치로 옮기면 switch는 다른 문장이 나오는데, 69쪽과 문제 해결에는 checkout 문장만 있어요. switch로 치는 수강생은 자기 오류를 못 찾아요.
- 근거(실행): git checkout feature/nope → "error: pathspec 'feature/nope' did not match any file(s) known to git", git switch feature/nope → "fatal: invalid reference: feature/nope".
- 고칠 방법: 69쪽과 README 문제 해결 표에 invalid reference 문장을 같이 적어요.
- 작업 크기: 소

### 작음 · 03-9 · `training/03-git-branch/slides/toc.html:15`

- 원문: `7부는 충돌이 나는 다른`
- 문제: 노트가 말하는 충돌 시나리오는 8부예요. 7부는 GitHub에서 함께예요. 45쪽은 57쪽에서 만드는 feature/login-email을 먼저 써요.
- 근거(원문대조): README 구성표 37~38줄과 toc 노트, 45쪽과 57쪽 화면을 견줬어요.
- 고칠 방법: 7부를 8부로 고치고, 45쪽은 앞 장의 feature/login-title 충돌로 바꿔요.
- 작업 크기: 소

## 변경 내용 비교하기 (diff)

`training/04-git-diff` · 판정 `보강` · 실행 확인 `전부`

실행 메모: macOS 26.6.2, zsh, git 2.54.0, 새 홈 폴더와 작업 폴더용 git 설정으로 실행했어요. README 실습 1~4를 3강이 끝난 저장소에서 이어서 쳤고, 슬라이드 명령도 모두 쳤어요. 준비가 맞으면 diff 출력은 해시까지 화면과 같아요. Windows Git Bash는 못 돌렸어요.

공통 문제 표시: R1, R2, R3, R7, R8

### 심각 · R8-04 · `training/04-git-diff/README.md:72`

- 원문: `git diff main feature/login # main에 들어올 변경`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 72, 73, 82, 84, 85, 87, 99, 108, 111. 오류 없이 다른 결과가 나오는 줄: 109, 119, 121. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): macOS zsh를 설정 없이(zsh -f -i) 켜고 임시 저장소에서 줄마다 붙여 넣어 주석을 뺀 명령과 비교(2026-12-22). 72줄 → fatal: ambiguous argument '#': unknown revision or path not in the working tree.; 73줄 → fatal: ambiguous argument '#': unknown revision or path not in the working tree.; 109줄 → On branch main
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. git diff, git diff --staged, git show가 모두 fatal이고, .env를 만든 뒤 git status도 nothing to commit이라고 나와요. 커밋은 되지만 이 강의가 보여 주려는 비교 결과를 하나도 못 봐요.

### 심각 · 04-1 · `training/04-git-diff/README.md:147`

- 원문: `` | `git diff main 브랜치` | merge하면 main에 들어올 변경 보기 | ``
- 문제: git diff main 브랜치는 두 브랜치의 지금 모습을 견줄 뿐, merge로 들어올 변경이 아니에요. main에 새 커밋이 있으면 main에만 있는 파일이 "지워질 것"처럼 나와요. 23쪽과 확인 문제 r1은 -와 + 줄이 같은 자리면 충돌이 난다고 가르치는데, 14쪽도 같은 모양이지만 충돌 없이 합쳐져요. 이 방법으로는 충돌을 미리 알 수 없어요. 위치: README 20, 72줄, 14, 19, 23, 27쪽, quiz b2와 r1.
- 근거(실행): README 실습 1~4를 순서대로 친 뒤 git diff main feature/login을 치면 .gitignore와 signup.md가 "deleted file"로 나와요. 다른 저장소에서 main에만 notice.md를 더하면 diff는 "notice.md | 1 -"인데, merge하면 notice.md는 그대로 있어요. 14쪽 상태에서 merge하면 "Fast-forward"예요. git diff main...feature/login은 브랜치에서 바뀐 줄만 보여 줬어요.
- 고칠 방법: merge 전 확인은 점 세 개(git diff main...feature/login)로 바꾸고, 점 두 개는 "두 브랜치가 지금 어떻게 다른지"로 설명해요. 충돌 미리 보기는 git diff main...feature/login과 git diff feature/login...main을 둘 다 보고 같은 줄이 양쪽에 있는지 찾게 해요. 14쪽과 23쪽을 나란히 놓으면 차이가 보여요. quiz r1의 보기와 해설도 고쳐요.
- 작업 크기: 중
- 재확인: 심각 그대로. README 실습 4까지 친 저장소에서 `git diff --stat main feature/login`은 .gitignore와 signup.md가 지워진다고 나오지만, 비슷한 저장소에서 실제로 merge하니 두 파일은 그대로였어요. 바로잡는 말은 접힌 23쪽 노트뿐이고, 확인 문제 b2와 r1도 틀린 설명을 정답으로 삼아요.

### 큼 · 04-3 · `training/04-git-diff/README.md:3`

- 원문: `` 3강에서 쓰던 `hello-git` 저장소와 `login.md`를 그대로 써요 ``
- 문제: 시작 상태가 맞지 않아요. 3강은 feature/login-error 브랜치에서 끝나고 login.md 내용도 달라요. 그대로 실습 1을 치면 커밋이 main이 아니라 feature/login-error에 들어가고, 배우려던 -와 + 짝도 안 나와요. 5, 14, 23, 25쪽은 파일을 어떻게 고치는지 노트에만 있고, README 94줄도 "바꾸고 더해요"라는 말뿐이에요.
- 근거(실행): 3강 README를 끝낸 저장소에서 실습 1을 치면 diff에 "+비밀번호 (8자 이상)" 한 줄만 나오고 "[feature/login-error 74ca283]"에 커밋돼요. 새 저장소에 demo.sh처럼 login.md 세 줄을 먼저 커밋하면 화면과 똑같이 나왔어요.
- 고칠 방법: "시작하기 전에"를 넣고 git checkout main, login.md를 세 줄로 맞추는 printf, add, commit을 적어요. 고치는 자리마다 printf나 echo 한 줄을 넣고, 끝에 git branch -d feature/login으로 정리해 5강과 이어지게 해요.
- 작업 크기: 중

### 큼 · 04-2 · `training/04-git-diff/slides/ig4.html:4`

- 원문: `$ git rm --cached app.log`
- 문제: 22쪽은 app.log를 먼저 커밋하는 단계를 건너뛰어요. 슬라이드를 따라 치는 수강생은 status에서 app.log를 못 보고 `git rm --cached`에서 오류를 만나요. 전제는 제목과 접힌 노트에만 있고 준비 명령은 없어요.
- 근거(실행): 17쪽 뒤 상태에서 22쪽 명령을 모두 쳤어요. `git rm --cached app.log`만 실패하고 `git add .gitignore`, `git commit`은 성공해요(1 file changed). README 137줄의 주의는 같은 내용을 맞게 설명하고, README 실습에는 이 명령이 없어요. app.log를 만들어 커밋하는 단계가 빠진 것이라 RUBRIC의 큼 예시 '단계 건너뜀'에 맞아요.
- 고칠 방법: demo.sh에 있는 세 줄(app.log 만들기, add, commit)을 화면과 실습 칸 맨 앞에 넣어요. README에도 같은 실습을 넣어요.
- 작업 크기: 소
- 재확인: 심각에서 큼으로 바꿈. 그대로 치면 `fatal: pathspec 'app.log' did not match any files`가 맞아요. 다만 제목과 오른쪽 글이 '이미 커밋한 파일'이라는 전제를 화면에서 말하고, 실습이 아닌 '함정' 장이며, 실패해도 남은 두 명령과 23쪽이 그대로 이어져 '다음 단계로 못 감'에는 해당하지 않아요.

### 작음 · 04-5 · `training/04-git-diff/README.md:21`

- 원문: `` 충돌이 났을 때 `git diff`로 충돌 난 곳을 찾아요 ``
- 문제: 이 목표를 확인하는 문제가 없고, README 실습에도 충돌을 만들어 git diff를 쳐 보는 부분이 없어요. 24쪽 재생 칸에서 한 번 따라 치는 것이 전부예요.
- 근거(원문대조): quiz.json 18문제 중 r1은 merge 전, r2는 푼 뒤를 물어요. README 실습 1~4에 충돌이 없어요.
- 고칠 방법: diff --cc 출력을 보여 주고 어느 쪽이 main인지 고르는 문제를 하나 넣고, 실습 2 뒤에 충돌을 만들어 보는 단계를 더해요.
- 작업 크기: 소

### 작음 · 04-4 · `training/04-git-diff/practice.json:15`

- 원문: `어느 파일이 바뀌었는지만 알려 줘요`
- 문제: 실습 칸 14개가 슬라이드 설명 글을 터미널 출력처럼 보여 줘요. 명령을 치기도 전에 "회원가입 파일이 빠졌어요"처럼 답이 먼저 나오는 칸도 있고, "커밋 정보번호"처럼 붙어 버린 글도 있어요.
- 근거(원문대조): cmd가 빈 단계에 설명 글이 들어간 칸을 셌어요. 04에 14칸, 전체로는 11편 106칸이에요(02에 2칸, 06에 24칸). ReplayCell은 cmd가 빈 단계를 저절로 넘기며 out을 그대로 그려요(코드로 확인).
- 고칠 방법: 실습 칸을 만드는 도구에서 말풍선 글을 빼고, 필요한 설명은 단계의 note로 옮겨요. 도구 한 곳을 고치면 11편이 같이 고쳐져요.
- 작업 크기: 중

## 커밋 기록 한눈에 보기

`training/05-git-graph` · 판정 `보강` · 실행 확인 `일부`

실행 메모: macOS 26.6.2, zsh, git 2.54.0, 새 홈 폴더와 작업 폴더용 git 설정으로 실행했어요. README 실습을 4강이 끝난 저장소와 새 저장소에서 각각 쳤어요. VS Code와 Git Graph 화면은 앱을 띄울 수 없어 미실행이고, 확장 소스(mhutchie/vscode-git-graph 1.30.0)의 기본 설정과 견줬어요. 8자리 번호, 색, main과 origin 합쳐 보이기, No Git repositories 문장이 맞아요.

공통 문제 표시: R1, R2, R3, R8

### 심각 · R8-05 · `training/05-git-graph/README.md:68`

- 원문: `git status # Git Graph 맨 위에 Uncommitted Changes (1)`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 68, 70, 71, 72, 73, 77, 81, 82, 84. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): macOS zsh를 설정 없이(zsh -f -i) 켜고 임시 저장소에서 줄마다 붙여 넣어 주석을 뺀 명령과 비교(2026-12-22). 68줄 → zsh: unknown file attribute: 1; 70줄 → error: pathspec '#' did not match any file(s) known to git
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. commit, push, pull, checkout -b가 모두 실패해서 실습을 끝까지 쳐도 새 커밋이 0개예요. bash에서는 merge까지 적힌 대로 돼요.

### 심각 · 05-1 · `training/05-git-graph/README.md:74`

- 원문: `git checkout -b feature/login`
- 문제: 4강 실습 2에서 만든 feature/login이 남아 있어서 이 줄이 실패해요. 4강과 5강 어디에도 지우라는 말이 없어요. 실패한 채로 계속 치면 커밋이 main에 쌓여 갈라진 그림이 안 나오고, merge에서 충돌이 나 실습이 멈춰요. 64줄은 "커밋이 하나 있는 hello-git에서 시작"하라는데 그런 저장소를 만드는 방법도 없어요.
- 근거(실행): 3강, 4강 README를 마친 저장소에서 이어서 쳤어요. "fatal: a branch named 'feature/login' already exists" → git merge feature/login에서 "CONFLICT (content): Merge conflict in login.md" → git branch -d에서 "not fully merged". 커밋 하나만 올린 새 저장소에서는 끝까지 README대로 됐어요.
- 고칠 방법: 실습 앞에 시작 준비를 명령으로 적어요. 새 폴더 graph-practice에 커밋 하나를 만들고 새 원격에 올리게 하거나, 4강 끝에 merge와 git branch -d feature/login을 넣고 5강은 다른 브랜치 이름을 써요.
- 작업 크기: 소
- 재확인: 심각 그대로. 01~04강 README를 순서대로 친 저장소에서 `already exists`로 실패하고, 이어 치면 main에 커밋이 쌓인 뒤 `CONFLICT (content): Merge conflict in login.md`에서 멈춰요. 커밋 하나만 있는 새 저장소에서는 끝까지 되지만 그런 저장소를 만드는 안내가 없어요.

### 심각 · 05-2 · `training/05-git-graph/slides/case1.html:29`

- 원문: `위에 있는 쪽이 앞서요. main이 위면 push, origin/main이 위면 pull이에요.`
- 문제: 둘이 갈라졌을 때는 틀려요. Git Graph는 날짜순으로 쌓으니, 내가 나중에 커밋했으면 main이 위에 있어도 GitHub에는 내가 모르는 커밋이 있어요. 이 규칙대로 push하면 거절돼요. 이 강의 18쪽 그림에서도 main이 feature/login보다 위에 있지만 앞선 것이 아니에요. 6강에서 바로 겪는 상황인데 갈라진 그림이 없어요. 위치: README 48, 56, 57줄, 24쪽, quiz p3 해설.
- 근거(실행): 팀원 커밋(10시)이 GitHub에 있고 내 커밋이 더 늦은 저장소에서 fetch한 뒤 날짜순으로 보면 main이 맨 위, origin/main이 그 아래예요. git push origin main → "! [rejected] main -> main (non-fast-forward)". 확장 소스 package.json(1.30.0)의 git-graph.repository.commits.order 기본값은 date예요. Git Graph 화면은 띄우지 않고 git log --date-order로 견줬어요.
- 고칠 방법: '한 줄로 이어져 있을 때만 위가 앞서요'라고 조건을 붙이고, 두 선이 갈라진 그림과 칠 명령(pull로 합친 뒤 push)을 넣어요. pull 설정이 없으면 여기서 pull도 멈추니 `git config --global pull.rebase false`(2강 문제 해결 표, 6강)를 같이 적어요. p3에도 갈라진 그림을 고르는 문제를 더해요.
- 작업 크기: 중
- 재확인: 심각 그대로. 두 쪽이 갈라진 저장소에서 날짜순으로 main이 위인데 push는 `! [rejected] (non-fast-forward)`였고, origin/main이 위일 때 pull은 `Need to specify how to reconcile divergent branches`로 멈췄어요. 이 강의에는 갈라진 경우가 없고 README, 24쪽, p3 해설이 모두 같은 규칙을 말해요.

### 큼 · 05-3 · `training/05-git-graph/README.md:34`

- 원문: `VS Code 왼쪽 막대에서 확장 아이콘을 눌러요`
- 문제: VS Code가 이미 있다고 보고 시작해요. 1~4강은 터미널만 썼고, 어디서도 VS Code를 받아 설치하는 방법을 알려 주지 않아요. 처음 배우는 사람은 첫 줄에서 멈춰요.
- 근거(원문대조): training 전체에서 VS Code 받는 곳이나 설치 순서를 찾지 못했어요. 1강 12쪽과 3강 43쪽은 VS Code 화면을 말로만 언급해요.
- 고칠 방법: 1번 앞에 받는 곳(code.visualstudio.com), 맥은 응용 프로그램 폴더로 옮기기, 한국어 화면에서 메뉴 이름을 넣어요. 01-1과 묶어 "개발 환경 준비" 자료 한 편으로 만들고 두 강의에서 연결하는 방법도 있어요.
- 작업 크기: 중

### 작음 · 05-6 · `training/05-git-graph/README.md:20`

- 원문: `커밋 줄을 눌러 그 커밋에서 바뀐 파일을 봐요.`
- 문제: 이 목표를 확인하는 문제가 없어요. 21쪽에서 보기만 해요.
- 근거(원문대조): quiz.json 11문제(i1~p3)를 모두 읽었어요. 커밋 상세를 묻는 문제가 없어요.
- 고칠 방법: 상세 칸의 (+1|-0)이 무엇인지, 터미널의 어떤 명령과 같은지 묻는 문제를 하나 넣어요.
- 작업 크기: 소

### 작음 · 05-5 · `training/05-git-graph/README.md:32`

- 원문: `## 설치하고 열기`
- 문제: README에 "시작하기 전에", "핵심 개념", "명령어 요약" 절이 없어서 다른 강의와 순서가 달라요. 필요한 준비(VS Code, 저장소 상태)를 적을 자리도 없어요.
- 근거(원문대조): training/CLAUDE.md의 절 순서(학습 목표, 시작하기 전에, 구성, 핵심 개념, 실습, 명령어 요약, 문제 해결, 강사용)와 견줬어요.
- 고칠 방법: "시작하기 전에"를 새로 넣고, "화면 읽기"를 핵심 개념 아래로 옮기고, 명령어 요약 표를 더해요.
- 작업 크기: 소

### 작음 · 05-4 · `training/05-git-graph/README.md:87`

- 원문: `` 팀원이 없으면 `git fetch origin`과 `git pull origin main`은 새로 받을 게 없어서 그림이 그대로예요 ``
- 문제: 혼자 배우는 사람은 목표에 있는 fetch와 pull 뒤의 그림 변화를 못 봐요. 이유는 적혀 있지만 해 볼 방법이 없어요. 직접 해 보기 장면이 한 번 보여 줘서 배우는 데 큰 지장은 없어요.
- 근거(실행): README 실습을 혼자 치면 git fetch origin은 출력이 없고 git pull origin main은 "Already up to date."예요.
- 고칠 방법: GitHub 웹에서 README.md를 연필 버튼으로 고쳐 커밋한 뒤 fetch를 치게 해요. 팀원 없이 같은 그림이 나와요.
- 작업 크기: 소

### 작음 · R11-05 · `training/05-git-graph/practice.json:26`

- 원문: `"id": "bigpic-2"`
- 문제: 4쪽 실습 칸의 첫 정답이 `git commit -m ...`이에요. 앞에서 배운 대로 메시지를 적으면 틀렸다고 나오고, 점 세 개를 그대로 쳐야 넘어가요.
- 근거(원문대조): practice.json의 정답 명령 3,083개를 README의 명령과 기계로 견줬어요(2026-12-22). 이 칸은 정답 명령 안에 줄임표가 들어 있고, ReplayCell.tsx는 글자가 같아야 통과시켜서 진짜 명령을 치면 "수업에서 친 명령과 달라요"가 나와요.
- 고칠 방법: 정답을 실제로 친 명령 전체로 바꾸거나, 칠 수 없는 줄이면 재생 칸에서 빼고 화면만 보여 줘요. practice-check에 명령 속 줄임표를 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 소

### 작음 · 05-7 · `training/05-git-graph/slides/origin.html:19`

- 원문: `git fetch origin을 쳐야 내 컴퓨터로 받아지고 그림에 나타나요.`
- 문제: 움직이던 파란 점이 끝나고도 Git Graph 창의 탭 옆 빈 곳에 남아요. 커밋 점과 색과 모양이 같아서 없는 커밋처럼 보여요.
- 근거(화면): 덱을 열어 10쪽에서 6초 기다린 뒤 찍었어요. 창 제목 줄 오른쪽에 파란 점이 그대로 있어요.
- 고칠 방법: 움직임이 끝나면 점을 숨기거나, 맨 위 커밋 자리에서 멈추게 해요.
- 작업 크기: 소

## 함께 작업하고 충돌 해결하기

`training/06-team-repo` · 판정 `보강` · 실행 확인 `일부`

실행 메모: git 명령은 로컬 bare 저장소를 원격으로 두고 폴더 세 개로 모두 실행했어요. GitHub 화면(레포 만들기, 팀원 초대, 403, PR 버튼)은 계정이 필요해서 미실행이에요.

공통 문제 표시: R1, R2, R3, R8

### 심각 · R8-06 · `training/06-team-repo/README.md:64`

- 원문: `git log --oneline # Initial commit 하나`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 64, 76, 84, 85, 86, 91, 98, 99, 112, 120, 121, 146, 147. 오류 없이 다른 결과가 나오는 줄: 122. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): macOS zsh를 설정 없이(zsh -f -i) 켜고 임시 저장소에서 줄마다 붙여 넣어 주석을 뺀 명령과 비교(2026-12-22). 64줄 → fatal: ambiguous argument '#': unknown revision or path not in the working tree.; 76줄 → error: src refspec # does not match any; 122줄 → On branch main
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. push는 no matches found: [rejected], pull은 unknown file attribute로 git이 실행되지도 않아요. 합치기와 충돌 실습을 시작할 수 없어요.

### 큼 · 06-1 · `training/06-team-repo/README.md:49`

- 원문: `팀원 이름을 kim, lee, park 자리에 넣어요. 2인 팀이면 park 차례는 건너뛰어요.`
- 문제: 혼자 배우는 사람은 첫 실습부터 할 수 없어요. 3줄도 "2~3명이 팀을 짜서"로 시작하고, 혼자일 때 하는 방법은 어디에도 없어요. push 거절과 충돌은 다른 사람이 먼저 push해야 겪는 장면이라, 팀원이 없으면 이 강의의 실습 전체를 건너뛰게 돼요. 7강 README 103줄과 9강 README 170줄에는 혼자 하는 길이 적혀 있어요.
- 근거(실행): 로컬 bare 저장소 하나를 폴더 kim, lee, park 세 곳에 clone하고 이름만 다르게 두고 README 실습 1~3을 순서대로 돌렸어요. rejected (fetch first), fatal: Need to specify how to reconcile, Merge made by the ort strategy, Fast-forward, CONFLICT까지 적힌 대로 나왔어요. 폴더 세 개로 혼자서도 재현돼요.
- 고칠 방법: 실습 앞에 "혼자라면" 칸을 넣어요. 빈 폴더 kim, lee, park에 같은 레포를 clone하고 폴더마다 git config user.name(--global 없이)을 다르게 적은 뒤, 차례마다 그 폴더로 cd 해서 쳐요. 초대와 403은 화면으로만 본다고 밝혀요.
- 작업 크기: 중

### 작음 · 06-2 · `training/06-team-repo/slides/c3.html:19`

- 원문: `Merge pull request #1 from lee/feature/lee-intro`
- 문제: 팀 레포 하나를 같이 쓰는데 PR 합치기 메시지가 "from lee/..."로 나와요. 32쪽(c4.html 16~17줄)과 practice.json 605, 641, 865줄 근처도 같아요. 같은 레포의 브랜치로 연 PR은 앞에 레포 주인 이름이 붙어서 수강생 화면에는 "from kim/feature/lee-intro"가 나와요. lee라고 나오면 lee가 포크한 레포에서 온 PR이에요.
- 근거(공식문서): GitHub 공개 API로 cli/cli의 최근 커밋을 봤어요(https://api.github.com/repos/cli/cli/commits, 2026-12-22 확인). 다른 사람이 만든 PR도 같은 레포 브랜치면 "from cli/브랜치"로 적혀 있어요. 화면 글자는 tools/cases.sh가 흉내 내어 만든 메시지예요.
- 고칠 방법: tools/cases.sh와 슬라이드, 재생 칸의 lee/ 를 kim/ 으로 바꾸고 다시 만들어요. 앞 이름은 레포 주인이라고 노트에 한 줄 적어요.
- 작업 크기: 소

## 변경 취소와 임시 저장 (restore, stash)

`training/07-git-restore-stash` · 판정 `보강` · 실행 확인 `전부`

공통 문제 표시: R1, R2, R8

### 심각 · 07-1 · `training/07-git-restore-stash/README.md:43`

- 원문: `` | `git restore 파일` | ① 작업 폴더를 마지막 커밋 모습으로 | 그대로 | 고친 게 필요 없을 때 | ``
- 문제: git restore 파일은 마지막 커밋이 아니라 대기실(②) 모습으로 되돌려요. 잘못 고친 파일을 git add까지 했다면 git restore를 쳐도 아무것도 돌아오지 않아요. 그런데 이 표, 4쪽 그림, 11쪽 표(③에서 ①)는 마지막 커밋에서 온다고 가르쳐요. 11쪽 화면의 '--staged를 빼면 이 줄까지 사라져요'와 확인 문제 s2 해설(quiz.json 75줄)도 add한 뒤 장면에서는 틀려요. 7쪽 노트와 '직접 해 보기'는 대기실에서 온다고 해서 한 강의 안에서 서로 달라요.
- 근거(실행): 실행: echo "로그인 버튼" > login.md; git add login.md; git restore login.md; cat login.md 결과가 "로그인 버튼" 한 줄 그대로예요. 커밋된 세 줄은 안 돌아왔어요. git restore --staged login.md를 먼저 치고 git restore login.md를 치니 세 줄이 돌아왔어요. 7쪽 r3.html 노트도 "정확히는 ② 대기실의 모습으로 돌아가요"라고 적었어요.
- 고칠 방법: "① 작업 폴더를 대기실 모습으로 (add한 게 없으면 마지막 커밋과 같아요)"로 고치고, 4쪽과 11쪽 화살표를 ②에서 ①, --staged는 ③에서 ②로 바꿔요. 11쪽의 '--staged를 빼면 이 줄까지 사라져요'와 s2 해설은 "--staged로 내린 뒤 git restore login.md를 한 번 더 치면 사라져요"로 바꿔요. add까지 한 파일은 --staged를 먼저 친다는 줄과 그 실습 한 칸을 더해요.
- 작업 크기: 중
- 재확인: 심각 그대로. add까지 한 파일에 git restore를 치면 마지막 커밋이 아니라 대기실 모습으로 돌아가요. 11쪽 장면 그대로 add한 뒤 --staged를 빼고 쳐 보니 '아이디 저장' 줄이 그대로 남아서, 맞는 설명이 7쪽 접힌 노트와 '직접 해 보기'에 있어도 표, 그림, 문제 해설이 틀린 예측을 시켜요.

### 심각 · R8-07 · `training/07-git-restore-stash/README.md:80`

- 원문: `cat login.md # 한 줄만 남았어요`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 80, 82, 84, 92, 94, 107, 108, 110, 111, 112, 113. 오류 없이 다른 결과가 나오는 줄: 79, 81, 95, 106, 109. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): macOS zsh를 설정 없이(zsh -f -i) 켜고 임시 저장소에서 줄마다 붙여 넣어 주석을 뺀 명령과 비교(2026-12-22). 80줄 → cat: #: No such file or directory; 82줄 → fatal: ambiguous argument '#': unknown revision or path not in the working tree.
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. 첫 줄이 `대신`과 `를`이라는 파일을 만들고, git add .가 실패해서 커밋과 push까지 안 돼요. git status는 고친 파일이 있는데도 working tree clean이라고 나와요.

### 큼 · 07-2 · `training/07-git-restore-stash/README.md:76`

- 원문: `` GitHub에 올라간 커밋이 하나 있는 `hello-git` 저장소에서 시작해요. ``
- 문제: 앞 강의를 따라온 사람의 hello-git은 이 모양이 아니에요. 커밋이 여러 개고 login.md 내용도 달라서 뒤에 나오는 diff와 출력이 전부 어긋나요. 이 상태를 만드는 명령은 없어요.
- 근거(실행): 02, 03, 04, 05 README의 실습을 빈 폴더에서 차례로 돌려 보니 커밋이 9개 안팎이고 login.md에는 "비밀번호 (8자 이상)", "회원가입 링크" 같은 줄이 있었어요. 강의가 말하는 세 줄짜리 상태로 시작한 저장소를 따로 만들면 실습 1~4와 슬라이드 출력이 해시까지 같게 나왔어요.
- 고칠 방법: 실습 앞에 연습용 저장소를 새로 만드는 명령 칸(mkdir, git init, login.md 세 줄, add, commit, 원격 연결, push)을 넣어요.
- 작업 크기: 소

### 작음 · 07-3 · `training/07-git-restore-stash/README.md:121`

- 원문: `` 팀원과 내가 같은 줄을 고쳤으면 `git stash pop`에서 충돌이 나요. ``
- 문제: 실습 4는 충돌이 난 다음부터 시작해요. 충돌을 만드는 명령이 없어서 직접 겪어 볼 수 없고 19~20쪽 화면과 재생 칸으로만 봐요.
- 근거(실행): README 119~134줄을 순서대로 쳐 봤어요. 실습 3까지의 상태에서는 충돌이 나지 않아요. 다른 clone에서 같은 줄을 고쳐 push하면 화면과 같은 CONFLICT와 "The stash entry is kept"가 나왔어요.
- 고칠 방법: 다른 폴더의 clone에서 같은 줄을 고쳐 push하는 네 줄을 실습 4 앞에 넣어요.
- 작업 크기: 소

### 작음 · 07-5 · `training/07-git-restore-stash/practice.json:15`

- 원문: `고친 걸 버려요`
- 문제: "바로 쳐 보기" 첫 칸(들어가기 1)에서 git restore login.md를 치면 "고친 걸 버려요"라는 출력이 나와요. 진짜 터미널에서는 아무 글자도 안 나와요. git stash와 git stash pop 칸도 지어낸 글이에요. 칸 위에는 "수업에서 실제로 나온 화면"이라고 적혀 있어요.
- 근거(실행): 실제로 git restore login.md를 치면 출력이 없어요. 표지 그림의 설명 글을 출력으로 옮긴 거예요. 수업 규칙 "지어낸 출력은 넣지 않아요"와도 어긋나요.
- 고칠 방법: cover-1 칸을 지우거나 실제 출력으로 바꿔요. 121-team-repo-setup, 127-history-search의 cover-1도 같은지 봐요.
- 작업 크기: 소

### 작음 · 07-4 · `training/07-git-restore-stash/slides/st0.html:37`

- 원문: `같은 파일을 둘 다 고쳤을 때만 이 메시지가 나와요`
- 문제: 노트는 같은 파일을 둘 다 고쳤을 때만 pull이 막힌다고 해요. 내 브랜치와 원격이 갈라져 있으면, 팀원이 안 건드린 파일을 git add만 해 둬도 같은 메시지로 막혀요.
- 근거(실행): 갈라진 상태에서 memo.md(팀원이 고치지 않은 파일)만 git add 해 두고 pull하니 "error: Your local changes to the following files would be overwritten by merge: memo.md"가 나왔어요(git 2.54.0).
- 고칠 방법: "만"을 빼고, 대기실에 올려 둔 파일이 있어도 막힐 수 있으니 같은 방법(git stash)으로 푼다고 적어요.
- 작업 크기: 소

## merge와 rebase 비교

`training/08-git-merge-ways` · 판정 `보강` · 실행 확인 `일부`

실행 메모: git 명령은 실습과 슬라이드 1~7파트를 모두 실행했어요. GitHub PR 버튼 세 개는 계정이 필요해서 미실행이고, 도구가 만든 커밋으로 결과 모양만 봤어요.

공통 문제 표시: R1, R2, R8

### 심각 · R8-08 · `training/08-git-merge-ways/README.md:119`

- 원문: `cp -r merge-lab ff-lab # 갈라지기 전 모습 복사 (1부용)`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 119, 124, 126, 135, 138, 139, 147, 152, 154, 156, 162, 163. 오류 없이 다른 결과가 나오는 줄: 160. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): macOS zsh를 설정 없이(zsh -f -i) 켜고 임시 저장소에서 줄마다 붙여 넣어 주석을 뺀 명령과 비교(2026-12-22). 119줄 → zsh: unknown file attribute: 1; 124줄 → error: pathspec '#' did not match any file(s) known to git; 160줄 → On branch main
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. 복사 줄 두 개가 괄호 때문에 실행되지 않아 ff-lab과 try-merge가 안 생기고, main의 커밋도 실패해 갈라지지 않아요. 2번 실습의 첫 줄 cd ff-lab부터 막혀요.

### 큼 · 08-2 · `training/08-git-merge-ways/README.md:170`

- 원문: `### 4. rebase 중 충돌이 나면`
- 문제: 학습 목표에 rebase 충돌 풀기가 있는데, 충돌을 만드는 명령이 없고 git rebase --continue를 친 뒤 무엇이 나오는지도 없어요. 수강생은 명령 이름만 읽고 끝나요.
- 근거(실행): README 170~176줄에는 충돌이 난 뒤의 명령만 있어요. merge-lab을 cp -r로 복사해 같은 줄을 고친 브랜치 feature/login-title을 만들면 CONFLICT, --continue, --abort가 모두 재현됐어요. main과 같은 내용으로 풀면 그 커밋이 사라지는 것도 봤어요.
- 고칠 방법: 실습 4 앞에 충돌을 만드는 명령 칸을 넣고, --continue 뒤 실제 출력과 git log --oneline을 붙여요. 재생 칸도 하나 더해요.
- 작업 크기: 중

### 큼 · 08-1 · `training/08-git-merge-ways/README.md:199`

- 원문: `더 치지 말고 강사에게 물어봐요`
- 문제: push한 브랜치를 rebase해서 거절당했을 때 해결이 "강사에게 물어봐요"로 끝나요. 29쪽 노트, 30쪽 표, 퀴즈 x3도 같아요. 강사 없이 배우는 사람은 여기서 멈춰요.
- 근거(실행): 실행: 거절당한 상태에서 git reset --hard origin/feature/login-button(2강에서 배운 reset --hard)을 치고 git pull origin main, git push origin feature/login-button을 치니 거절 없이 올라갔어요. force push 없이도 풀려요.
- 고칠 방법: 문제 해결 표와 30쪽에 위 세 명령을 적어요. reset --hard는 rebase 뒤에 새로 만든 커밋이 없을 때만 친다는 조건을 같이 적어요. x3 해설도 고쳐요.
- 작업 크기: 소

### 작음 · 08-4 · `training/08-git-merge-ways/README.md:18`

- 원문: `합치기 커밋이 생기는지`
- 문제: 3, 5, 6, 7강은 "merge 커밋"이라고 부르다가 8강부터 같은 것을 "합치기 커밋"이라고 불러요. 처음 배우는 사람은 다른 것으로 읽을 수 있어요.
- 근거(원문대조): 꾸러미 글자에서 세어 보니 03, 05, 06, 07은 "merge 커밋"이 41, 9, 17, 3번이고 08은 "합치기 커밋"이 43번, 11은 5번이에요.
- 고칠 방법: 한 가지 말로 맞춰요. 처음 나올 때 "merge 커밋(합치기 커밋)"으로 한 번 이어 줘요.
- 작업 크기: 소

### 작음 · 08-3 · `training/08-git-merge-ways/README.md:168`

- 원문: `네 폴더를 VS Code Git Graph(5강)로 열어`
- 문제: 실습에서 만든 폴더는 다섯 개예요. 어느 네 개를 열라는 건지 알 수 없어요.
- 근거(실행): 실습 1~3을 돌리면 ff-lab, noff-lab, try-merge, try-rebase, try-squash 다섯 폴더가 생겨요.
- 고칠 방법: "다섯 폴더"로 고치거나 폴더 이름을 적어요.
- 작업 크기: 소

## 파이썬 개발 환경 만들기 (uv)

`training/09-python-uv` · 판정 `보강` · 실행 확인 `일부`

실행 메모: uv 0.9.15와 0.14.0(PyPI 최신)으로 README 실습 1~5를 모두 돌리고 ipykernel 커널로 셀도 실행했어요. brew/winget 설치, VS Code 확장과 커널 고르기 화면, 실제 GitHub push(로컬 bare로 대신)는 미실행이에요.

공통 문제 표시: R1, R2, R4, R8

### 심각 · R8-09 · `training/09-python-uv/README.md:115`

- 원문: `ls -a # .git .gitignore .python-version README.md main.py pyproject.toml`
- 문제: 맥 zsh에 붙이면 126, 127, 128, 129, 139, 152, 154, 175, 191, 215, 246, 248행이 실패해요. 115, 117, 138행은 볼 것은 나오지만 오류 줄이 섞이거나 숨김 파일 일부만 보이고, 163행은 늘 빈 결과예요. 116, 118, 151, 153, 155, 176, 227행은 설명이 인자로 넘어갈 뿐 그대로 실행돼요. Windows Git Bash(bash)에서는 주석으로 처리돼요. 이 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). 126행 unknown file attribute: h, 152행 invalid value '#', 154·215행 Failed to parse: `#`, 175행 unexpected argument '#', 191행 no matches found: [dependency-groups] (uv는 오프라인으로 실행)
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. 가상환경 켜기, uv add, uv remove, uv sync가 모두 #에서 실패하는 것을 오프라인으로 확인했어요. 패키지를 넣지 못하니 다음 단계로 못 가고, 안내도 없어요.

### 심각 · 09-1 · `training/09-python-uv/practice.json:115`

- 원문: `"cmd": "uv init hello-uv"`
- 문제: 슬라이드와 README는 --no-package를 꼭 붙이라고 하는데, "바로 쳐 보기"는 옛 명령 uv init hello-uv만 정답으로 받아요. 배운 대로 치면 "수업에서 친 명령과 달라요"가 나와요. 칸이 알려 주는 명령을 내 터미널에 치면 main.py가 안 생겨서 다음 단계 uv run main.py가 멈춰요. 표지 칸(13줄), 14쪽 칸(193줄 uv init --python 3.13 hello-313), 32쪽 칸(438줄 uv init cafe-order)도 같아요. quiz.json 113줄 문제와 297줄 o1 해설도 옛 명령이에요.
- 근거(실행): 사이트 9강의 9쪽 재생 칸에 uv init --no-package hello-uv를 치니 "수업에서 친 명령과 달라요"가 나오고, uv init hello-uv를 치니 통과했어요. uv 0.14.0(PyPI 최신, 2026-12-17 배포, https://pypi.org/project/uv/ 2026-12-22 확인)에서 uv init hello-default를 치면 main.py 대신 src/가 생기고 uv run main.py는 "error: Failed to spawn: main.py"로 끝났어요. git log를 보면 #117에서 README와 슬라이드만 고쳤어요.
- 고칠 방법: practice.json 네 곳, quiz.json k1 문제와 o1 해설을 uv init --no-package로 고쳐요. 덱의 명령과 재생 칸의 cmd가 같은지 보는 검사를 하나 더하면 다시 안 생겨요.
- 작업 크기: 소
- 재확인: 심각 그대로. 사이트의 1, 9, 14, 32쪽 칸에 교안 명령(--no-package 포함)을 치면 모두 '수업에서 친 명령과 달라요'가 나오고, '명령 보기'는 옛 명령을 넣어 줘요. 그 옛 명령을 uv 0.12.0과 0.14.0에서 치면 uv run main.py가 Failed to spawn: main.py로 멈췄어요(교안이 적은 0.11.32에서는 돼요).

### 작음 · 09-3 · `training/09-python-uv/README.md:278`

- 원문: `` 이미 만든 프로젝트 안이에요. `uv init`은 처음 한 번만 쳐요 ``
- 문제: 이 강의에서 배운 모양(이름까지 적는 uv init --no-package 이름)을 프로젝트 안에서 다시 치면 오류가 안 나요. 안쪽에 프로젝트가 하나 더 생기고 바깥 pyproject.toml까지 바뀌어요. 277줄의 해결("만든 폴더를 지우고 다시")을 폴더 안에서 치는 사람이 겪어요.
- 근거(실행): uv 0.14.0: hello-uv 안에서 uv init --no-package hello-uv를 치니 "Adding `hello-uv` as member of workspace"가 나오고 pyproject.toml에 [tool.uv.workspace]가 붙었어요. 이름 없이 uv init만 쳤을 때 already exists 오류가 나요.
- 고칠 방법: 277줄 해결에 "cd ~로 나온 뒤"를 적고, 278줄에 이름을 적으면 오류 없이 안쪽에 새 프로젝트가 생긴다는 줄을 더해요.
- 작업 크기: 소

### 작음 · 09-2 · `training/09-python-uv/practice.json:129`

- 원문: `"cmd": "ls -a"`
- 문제: 재생 칸 세 곳이 진짜 터미널과 달라요. 9쪽 칸은 ls -a를 쳐도 아무것도 안 나와요. 13쪽 칸은 activate 한 줄만 치면 which python, python main.py, deactivate까지 저절로 지나가요. 표지 칸은 main.py를 고치지 않았는데 fastapi 버전이 나와요.
- 근거(실행): uv 0.14.0에서 같은 순서로 치면 ls -a는 .git, .gitignore, .python-version, README.md, main.py, pyproject.toml을 보여 주고, main.py를 고치기 전의 uv run main.py는 "Hello from hello-uv!"를 찍어요. practice.json 129~130줄의 out은 빈 목록이고, 171~178줄은 명령 세 개가 출력으로 들어가 있어요.
- 고칠 방법: ls -a 출력을 채우고, 13쪽 칸은 명령마다 단계로 나눠요. 표지 칸은 지우거나 실제 순서로 바꿔요.
- 작업 크기: 소

## Jupyter 노트북 사용하기

`training/10-vscode-jupyter` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 셀 코드와 SyntaxError 네 가지, type() 출력은 파이썬 3.14.1과 3.15.3, ipykernel 커널로 실행했어요. VS Code 화면 조작은 미실행이고, 단축키는 VS Code 1.151.1 소스와 jupyter-keymap 1.2.0의 키 설정으로 확인했어요.

공통 문제 표시: R1, R2, R4

### 큼 · 10-1 · `training/10-vscode-jupyter/README.md:3`

- 원문: `수업에서 정한 변수 이름 규칙과 컨벤션(표기법)은 마크다운 셀에, 기본 자료형은 코드 셀에 정리하고`
- 문제: 5파트 다섯 장과 학습 목표 두 개가 "수업에서 배운" 변수 이름 규칙을 정리하는 내용이에요. 그런데 강사 없이 순서대로 온 사람은 변수를 배운 적이 없어요. 변수가 무엇인지, 함수가 무엇인지 한 줄 설명도 없이 이름 규칙, 표기법, 자료형, type()으로 들어가요. md-rules.html 24줄 노트도 "수업에서 배운 변수 이름 규칙"이라고 해요.
- 근거(원문대조): 01~09 README에서 "변수"를 찾으면 0번이에요. 변수를 처음 가르치는 곳은 12-python-basics이고("값에 이름을 붙이는 변수 할당"), 그 README 33~34줄은 거꾸로 이 규칙을 10강에서 배웠다고 적었어요.
- 고칠 방법: 24쪽 앞이나 README 94줄 앞에 "변수는 값에 붙이는 이름이에요. x = 10이면 10에 x라는 이름을 붙여요"를 넣어요. "수업에서 배운"은 빼고, 자세한 건 파이썬 1강에서 배운다고 이어 줘요. 다섯 장을 12강으로 옮기는 것도 방법이에요.
- 작업 크기: 소

### 작음 · 10-2 · `training/10-vscode-jupyter/README.md:100`

- 원문: `` `SyntaxError: cannot assign to expression here.` ``
- 문제: "실제 오류" 칸인데 뒤에 붙는 Maybe you meant '==' instead of '='? 를 뺐어요. 실습 5에서 직접 치면 이 힌트가 보이고, 처음 배우는 사람은 = 를 == 로 고쳐 봐요. 뺐다는 말은 강사용 접힌 칸과 25쪽 노트에만 있어요.
- 근거(실행): 파이썬 3.14.1과 3.15.3에서 my-name = "kim"을 실행하니 둘 다 "cannot assign to expression here. Maybe you meant '==' instead of '='?"가 나왔어요. 나머지 세 줄은 적힌 것과 같아요.
- 고칠 방법: 표에 메시지를 끝까지 적고, 힌트대로 ==로 고치지 말고 하이픈을 밑줄로 바꾸라고 한 줄 더해요.
- 작업 크기: 소

## GitHub CLI 사용하기

`training/11-gh-cli` · 판정 `보강` · 실행 확인 `일부`

실행 메모: gh 2.107.0에서 로그인이 필요 없는 것만 돌렸어요: gh --version, gh auth status(로그인 전), gh auth login 질문 화면(코드 발급 전에 멈춤), 명령 15개의 --help, 레포 밖 오류. 실제 로그인, 레포 만들기와 지우기, 이슈, PR은 계정이 필요해서 미실행이에요.

공통 문제 표시: R1, R2, R8

### 심각 · R8-11 · `training/11-gh-cli/README.md:111`

- 원문: `gh auth status # 아직 로그인 전`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 111, 112, 113, 120, 122, 123, 124, 125, 140, 141, 156, 160, 167, 169, 170. 네트워크나 설치가 필요해 확인하지 않은 줄: 108, 109. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): macOS zsh를 설정 없이(zsh -f -i) 켜고 임시 저장소에서 줄마다 붙여 넣어 주석을 뺀 명령과 비교(2026-12-22). 111줄 → accepts … arg(s), received … / unknown arguments; 112줄 → accepts … arg(s), received … / unknown arguments
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. gh auth status, repo view, repo list, repo delete가 인자 개수 오류로, git push와 log는 #에서 실패해요. 안내가 없어요.

### 심각 · 11-1 · `training/11-gh-cli/README.md:174`

- 원문: `지운 레포는 되돌릴 수 없어요.`
- 문제: GitHub은 지운 레포를 90일 안에 되살리는 화면을 줘요. 교안은 "되돌릴 수 없다", "휴지통이 없다"고 단정해서, 실수로 지운 사람이 되살릴 수 있는데도 포기하게 돼요. 25쪽(del-warn.html 3, 8, 11줄), 37쪽(cheatsheet.html 37줄)도 같은 말이에요. 확인 문제 d1은 "GitHub의 휴지통에 레포가 남아요"를 오답으로 두고 해설(quiz.json 150줄)에서 휴지통이 없다고 해요.
- 근거(공식문서): GitHub 공식 문서 Restoring a deleted repository(https://docs.github.com/en/repositories/creating-and-managing-repositories/restoring-a-deleted-repository, 2026-12-22 확인): 지운 레포는 90일 안에 되살릴 수 있고(Settings, Repositories, Deleted repositories에서 Restore), 포크로 이어진 레포는 안 될 수 있으며 팀 권한은 돌아오지 않는다고 적혀 있어요. 실제 화면은 계정이 필요해서 열어 보지 않았어요.
- 고칠 방법: "90일 안에는 Settings의 Deleted repositories에서 되살릴 수 있어요. 포크가 있으면 안 될 수 있고 팀 권한은 안 돌아와요. 그래도 팀 레포는 지우지 않아요"로 고쳐요. 25쪽 제목과 d1의 1번 보기, 해설도 같이 바꿔요.
- 작업 크기: 중
- 재확인: 심각 그대로. GitHub 문서(2026-12-22 확인)는 지운 레포를 90일 안에 Settings의 Deleted repositories에서 되살릴 수 있다고 해요. 25쪽 제목과 노트, README, 37쪽, d1 해설이 모두 반대로 단정하고 바로잡는 말이 없어서, 잘못 지운 사람이 기한 안에 되살리지 않고 포기해요.

### 큼 · 11-3 · `training/11-gh-cli/README.md:70`

- 원문: `세 번째 질문에서 Yes를 고르면 git도 gh 로그인을 써요.`
- 문제: 지금 설치되는 gh는 질문 순서가 달라요. 첫 질문 다음에 로그인 방법(웹 브라우저)을 먼저 묻고, Yes/no 질문은 마지막이에요. 9쪽 "질문 2 · git은 어떤 주소로"를 보며 따라 하던 사람은 두 번째 화면부터 슬라이드와 달라져요. 15쪽 제목 "질문 3의 Yes 덕분에", 23쪽, 퀴즈 n3(quiz.json 128, 132줄)도 순서 번호로 불러요. 답은 모두 기본값이라 Enter로 끝까지는 가지만, 왜 다른지 알려 주는 곳이 없어요.
- 근거(실행): gh 2.107.0(2026-12-10)에서 빈 설정 폴더로 gh auth login을 실제로 띄웠어요. 순서는 Where do you use GitHub, How would you like to authenticate, What is your preferred protocol, Authenticate Git이고, 사이에 expiring tokens 안내가 한 줄 나와요. 코드 발급 전에 Ctrl+C로 멈췄어요. gh 소스(login_flow.go)를 버전별로 보니 v2.100.0까지는 교안 순서, v2.103.0부터 바뀐 순서예요.
- 고칠 방법: 8~11쪽 순서를 지금 gh에 맞추고, "세 번째 질문", "질문 3"을 "Authenticate Git 질문"처럼 질문 이름으로 불러요. 버전에 따라 순서가 다를 수 있다고 한 줄 적어요. README 표와 a2, n3도 같이 고쳐요.
- 작업 크기: 중

### 작음 · 11-2 · `training/11-gh-cli/README.md:109`

- 원문: `winget install --id GitHub.cli -e # Windows. 설치 뒤 Git Bash를 다시 열어요`
- 문제: 2024년 10월 이전에 깐 Git for Windows(2.46 이하)를 계속 쓰는 사람은 Git Bash 기본 창(MinTTY)에서 gh auth login의 첫 질문이 "Incorrect function"으로 끝날 수 있어요. 문제 해결 표에 이 경우가 없어요. 새로 설치한 Git Bash에서는 pseudo console이 늘 켜져 있어서 해당하지 않아요.
- 근거(공식문서): 소스와 문서만 확인했어요(2026-12-22). ① gh 2.107.0 gh help mintty: 해결책 첫째가 "Enable experimental support for pseudo consoles"를 켜고 다시 설치하기예요. ② git-for-windows/build-extra 커밋 6ef512c(2024-10-03) "stop treating Pseudo Console support as experimental ... turn it on always". main의 installer/release.sh도 MSYS2 runtime 3.5부터 이 선택 칸을 빼요. 출시 노트를 보면 v2.47.0이 runtime 3.5.4를 써요. ③ msys2-runtime의 globals.cc와 environ.cc는 disable_pcon의 기본값이 꺼짐이에요. ④ git-for-windows/git 이슈 6391(2026-08-29, git 2.55.0, 설치 선택은 MinTTY)은 MSYS=disable_pcon을 넣어야 pseudo console이 꺼진다고 적었어요. ⑤ Git for Windows 출시 노트는 python, node용 winpty 별칭이 더는 필요 없어 뺐다고 해요. gh의 cmd.go 안내 문구는 남아 있지만 pseudo console이 없을 때만 나와요. Windows에서 실행한 결과는 없어요. 설치기(install.iss)는 올릴 때 앞 판을 먼저 지우고, 지울 때 etc/git-bash.config도 없애서 옛 disable_pcon 설정이 남지 않아요(소스로만 확인).
- 고칠 방법: 문제 해결 표에 한 줄만 넣어요. "Windows Git Bash에서 Incorrect function이 나와요: Git이 오래된 판이에요. winget upgrade --id Git.Git으로 올리고 Git Bash를 다시 열어요. 당장은 winpty gh auth login으로 칠 수 있어요." 실습 1에 winpty를 기본으로 넣지는 않아요. 고치기 전에 Windows에서 한 번 확인하면 좋아요.
- 작업 크기: 소
- 재확인: 심각에서 작음으로 바꿈. Git for Windows는 2024-10-03 설치기 커밋 6ef512c(v2.47.0부터)로 pseudo console을 늘 켜게 바꿨고, 이건 gh help mintty가 첫째로 권하는 해결책이에요. 그래서 지금 새로 깐 Git Bash에서 막힌다는 근거는 없고 2.46 이하를 쓰는 사람만 막힐 수 있어요. Windows가 없어 실제로 돌려 보지는 못했어요.

### 작음 · 11-5 · `training/11-gh-cli/README.md:120`

- 원문: `gh repo clone kim/team-intro`
- 문제: 103줄은 kim을 내 아이디로 바꾸라고 해요. team-intro는 6강에서 팀장이 만든 레포라서, 팀원이었거나 6강을 혼자 넘어온 사람은 내 아이디로 치면 레포가 없어 멈춰요. 16쪽 노트에만 팀장 아이디를 적으라고 되어 있어요.
- 근거(원문대조): README 103줄과 16쪽 clone.html 노트("kim 자리에 팀장 아이디를 적어요")를 대조했어요. 6강 README에는 혼자 team-intro를 만드는 길이 없어요(06-1). 로그인이 필요해서 실제 오류는 돌려 보지 않았어요.
- 고칠 방법: "team-intro는 팀장 아이디로, 없으면 2강에서 올린 hello-git으로 해요"를 한 줄 넣어요.
- 작업 크기: 소

### 작음 · 11-4 · `training/site/content/experiments/11-gh-cli.json:105`

- 원문: `기본은 fast-forward가 가능해도 합치기 커밋을 하나 만들어요.`
- 문제: "직접 해 보기"는 gh pr merge 7만 치면 저절로 합치기 커밋이 생긴다고 해요(82줄도 같아요). 실제로는 어떤 방식으로 합칠지 gh가 먼저 물어요. 본문은 gh pr merge 2 --merge라고 맞게 적어서 둘이 달라요.
- 근거(공식문서): gh v2.107.0 소스 pkg/cmd/pr/merge/merge.go: 방식 옵션이 없으면 "What merge method would you like to use?"를 묻고, 대화형이 아니면 "--merge, --rebase, or --squash required when not running interactively"로 멈춰요. 실제 PR은 계정이 필요해서 만들지 않았어요.
- 고칠 방법: 장면의 명령을 gh pr merge 7 --merge로 바꾸고 설명에서 "기본"을 빼요.
- 작업 크기: 소

## 팀 저장소 처음 설정하기

`training/121-team-repo-setup` · 판정 `다시 쓰기` · 실행 확인 `일부`

실행 메모: 목표는 README에 학습 목표 절이 없어 curriculum.json의 goal과 구성 표에서 뽑았어요. macOS, git 2.54.0, node 26.14.0, create-next-app 16.5.1에서 돌렸어요. GitHub 대신 로컬 bare 저장소를 insteadOf로 이었어요. 실습 1, 2, 3, 5와 문제 해결 표의 첫 push 거절, 기록 합치기, 이미 커밋한 .env.local을 순서대로 돌렸고, GH006은 강의의 mock_github.py를 작업 폴더에 복사해 포트 5220에서 재현했어요. 미실행: 실제 GitHub 레포 만들기, 초대, main 보호 설정(계정 필요. 메뉴 이름은 docs.github.com에서 확인), tools/demo.sh와 gen.py(localhost:5432 접속과 DROP이 있어 돌리지 않았고 접속한 적도 없어요).

공통 문제 표시: R1, R2, R3, R4, R7: 학습 목표·시작하기 전에 절이 없음, R8

### 심각 · 121-2 · `training/121-team-repo-setup/README.md:113`

- 원문: `` `~/practice/cafe-app`에 Next.js 프로젝트(Next.js 2강의 create-next-app)가 있고 `.env.local`과 `certs/x.cert`가 있다고 생각하고 적었어요. ``
- 문제: 실습 첫 줄 `cd ~/practice/cafe-app`부터 실패해요. 앞 강의에서 만든 폴더는 홈 폴더의 `~/next-cafe`이고, `~/practice/cafe-app`을 만드는 강의는 없어요. `certs/x.cert`는 어느 강의에도 없고 만드는 법도 적혀 있지 않아요. `next-cafe`로 바꿔서 하면 Next.js 10강에서 이미 origin을 연결했으니 3단계 `git remote add origin`에서 멈춰요.
- 근거(실행): 실행: 새 터미널(홈)에서 실습 1을 이어 치면 cd가 실패한 뒤 `git init`이 홈 폴더에 저장소를 만들고 `git status --short`에 `?? .ssh/`, `?? practice/`가 나와요. 121강의 .gitignore를 넣어도 `git add .` 뒤 .ssh가 그대로 남아 있어서 3단계의 공개 레포로 올라갈 수 있는 상태예요. next-cafe에서 하면 `git remote add origin` → `error: remote origin already exists.`(rc 3). git 2.54.0, 임시 홈과 로컬 bare 저장소.
- 고칠 방법: 첫 판정의 고칠 방법(시작 절에서 cafe-app, 가짜 .env.local, certs/x.cert 만들기)을 따르되 적힌 출력도 같이 고쳐요. create-next-app은 .gitignore와 README.md를 이미 만들고 git 저장소도 만들어 두기 때문에, 2단계 `git status --short`는 `?? .gitignore`가 아니라 ` M .gitignore`로 나와요(첫 커밋이 있는 폴더를 흉내 내어 확인).
- 작업 크기: 중
- 재확인: 심각 그대로. 11강까지 순서대로 마친 상태와 Next.js 10강까지 마친 상태를 각각 만들어 돌렸더니 둘 다 첫 줄 cd에서 no such file or directory로 실패했어요. `certs/x.cert`는 정규 과정 어디에서도 만들지 않아요.

### 심각 · 121-1 · `training/121-team-repo-setup/README.md:176`

- 원문: `cp .env.example .env.local # 값은 팀 채널에서 받아 채워요`
- 문제: DB 주소와 비밀번호가 든 `.env.local` 값을 팀 채널로 주고받으라고 안내해요. 그대로 하면 비밀번호가 채널에 남아서 방에 있는 모두와 나중에 들어온 사람이 봐요. 같은 묶음의 125강이 "안 돼요"라고 적은 바로 그 방법이에요. 같은 안내가 14쪽(readme.html:13), 27쪽(new-env.html:8 "값은 팀 채널로 보내요"), 29쪽(checklist.html:10), tools/start/readme.txt:13에도 있어요. 14쪽은 레포 README에 그대로 넣는 글이라 팀 규칙으로 굳어요.
- 근거(원문대조): 원문 대조: 125-secrets-sharing/README.md:53 "단체방, 공개 채널에 붙여넣기 | 안 돼요. 방에 있는 모두와 나중에 들어온 사람이 봐요", :55 "팀 공유 볼트 | 팀 기본". 124강 23쪽 노트(slides/case-mine.html:22)도 채팅방에 붙이지 말라고 해요. 121강 README:191은 값을 나누는 법을 125강에서 보라고 해 놓고, 본문은 반대로 적었어요.
- 고칠 방법: 다섯 곳을 모두 "값은 팀 공유 볼트에서 받아요(터미널과 Git 16강)"로 바꿔요. 인증서 파일도 같은 길로 받는다고 한 줄 더해요. 27쪽의 `MENU_API_URL`처럼 비밀이 아닌 값은 PR 설명에 적어도 된다고 나눠 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. 비밀번호가 든 값을 팀 채널로 받으라고 시키는데, 같은 과목 16강(125 README:53, 정리 장 cases.html)은 단체방에 붙이면 안 되고 붙였으면 비밀번호를 다시 만들라고 해요. README:176, 14쪽, 27쪽, 29쪽, tools/start/readme.txt:13에 같은 말이 있고, 바로잡는 말은 "16강에서 봐요"뿐이라 읽는 사람은 채널에 올리게 돼요.

### 큼 · R8-121 · `training/121-team-repo-setup/README.md:120`

- 원문: `git status --short # .env.local, certs/가 ??로 보이면 아직 위험해요`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 120, 149, 175, 176, 179. 오류 없이 다른 결과가 나오는 줄: 177. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 113행에 '`#` 뒤는 설명이라 치지 않아도 돼요'라는 안내가 있지만, 쳐도 괜찮다는 말로 읽히고 실패한다는 경고는 없어요. 복사 버튼은 설명까지 복사해요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). 120행 zsh: no matches found: ??로, 176행 cp: 채워요: Not a directory, 179행 Invalid project directory provided. README 113행에 '`#` 뒤는 설명이라 치지 않아도 돼요'가 있어요. 사이트 복사 버튼은 # 설명까지 복사해요(LessonTools.tsx:46-50, 01·03·06·125·128강 화면에서 눌러 클립보드로 확인).
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 소
- 재확인: 심각에서 큼으로 바꿈. git status 두 줄은 no matches found, cp는 Not a directory, npm run dev는 Invalid project directory로 실패해요. 실습 첫머리 113행에 # 안내가 있어서 손으로 치면 피해요.

### 큼 · 121-3 · `training/121-team-repo-setup/README.md:149`

- 원문: `git status --short # ?? .env.example, ?? .gitignore는 있고 .env.local은 없어야 해요`
- 문제: create-next-app은 프로젝트를 만들 때 git 저장소와 첫 커밋까지 만들어요. 그래서 1단계 `git init`은 "Reinitialized"라고 나오고, 1단계 `git status`에는 `?? certs/` 한 줄만, 2단계에는 `?? .gitignore`가 아니라 ` M .gitignore`가 나와요. 수강생은 적힌 출력과 다른 까닭을 알 수 없어요. "첫 커밋 전에 맞춰요"라는 목표와 9~12쪽의 `??` 목록, 18쪽의 `root-commit` 장면도 이 순서로는 나오지 않아요. Next.js 2강과 10강 README에도 자동 첫 커밋 이야기가 없어요.
- 근거(실행): 실행: `npx create-next-app@16.5.1 cafe-app --yes` → "Initialized a git repository.", `git log` → `09d285d Initial commit from Create Next App`. `git init` → `Reinitialized existing Git repository`. 파일 네 개를 만든 뒤 `git status --short` → ` M .gitignore`, ` M README.md`, `?? .env.example`, `?? .github/`. 커밋 출력은 `[main 79d6c45]`이고 root-commit이 아니에요.
- 고칠 방법: 자동 첫 커밋이 있다는 사실을 먼저 보여 주고 기대 출력을 ` M .gitignore`로 고쳐요. 핵심 문장은 "첫 push 전에 맞춰요"로 바꿔요. 빈 기록에서 시작하는 장면을 지키려면 시작 절의 명령을 `create-next-app … --disable-git`(16.5.1의 `--help`에 있어요)으로 적어요.
- 작업 크기: 중

### 큼 · 121-5 · `training/121-team-repo-setup/README.md:169`

- 원문: `### 5. 팀원 컴퓨터에서 확인하기 (lee)`
- 문제: 혼자 하는 사람은 이 강의의 핵심인 main 보호가 정말 막는지 볼 수 없어요. 4단계는 설정만 켜고 끝나고 막히는지 확인하는 단계가 없어요. 레포 주인은 관리자라서 규칙을 켜도 main에 그대로 push돼요. 5단계도 두 번째 사람과 컴퓨터를 전제해서, 같은 컴퓨터에서 치면 `git clone`이 실패해요. GH006 장면은 슬라이드와 재생 칸에서만 봐요.
- 근거(실행): 실행: `cafe-app` 폴더가 있는 자리에서 `git clone …/cafe-app.git` → `fatal: destination path 'cafe-app' already exists and is not an empty directory.` 공식 문서: docs.github.com "About protected branches"의 관리자 기본 예외(26쪽 인용문과 같아요, 2026-12-22 확인). 124강 README:78은 `cafe-app-lee`로 나눠 받아서 이 문제를 피해요.
- 고칠 방법: 5단계를 `git clone 주소 cafe-app-lee`로 바꿔 혼자서도 팀원 역할을 하게 해요. 4단계 끝에 "Do not allow bypassing을 잠깐 켜고 main에 push해서 GH006을 직접 봐요. 그다음 이름표로 옮겨 PR을 열어요"를 더해요.
- 작업 크기: 중

### 큼 · 121-4 · `training/121-team-repo-setup/README.md:211`

- 원문: `` 위 경우에 기록이 따로 시작했어요. 이때만 `git pull origin main --allow-unrelated-histories`로 한 번 합치고 push해요 ``
- 문제: GitHub에서 README를 같이 만든 경우의 해결인데, 이 강의는 2단계에서 kim도 README.md를 만들어요. 그래서 이 명령을 치면 합쳐지지 않고 README.md 충돌로 멈춰요. 충돌이 난다는 말도, 어느 쪽을 남길지도 없어요. 바로 위 210줄의 `git pull origin main`은 pull 설정이 없으면 `Need to specify how to reconcile divergent branches`로 멈추는데, 수업 규칙이 함께 보여 주라고 한 이 안내도 빠졌어요(28쪽 표도 같아요).
- 근거(실행): 실행: README.md 커밋이 있는 bare 저장소에 실습 끝 모양을 push → `! [rejected] main -> main (fetch first)`. 설정 없이 pull → `fatal: Need to specify how to reconcile divergent branches.`. `pull.rebase false` 뒤 pull → `fatal: refusing to merge unrelated histories`. `--allow-unrelated-histories` → `CONFLICT (add/add): Merge conflict in README.md`, `Automatic merge failed`. 규칙: training/CLAUDE.md:48.
- 고칠 방법: 표에 "README.md 충돌이 나면 6강처럼 내 README를 남기고 add, commit한 뒤 push해요"를 더하고, 210줄에 `git config --global pull.rebase false`를 같이 적어요. 레포가 비어 있어도 되면 GitHub에서 레포를 지우고 빈 레포로 다시 만드는 길을 먼저 권해요.
- 작업 크기: 소

## 코드 리뷰와 PR 병합

`training/122-pr-review` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 목표는 README에 학습 목표 절이 없어 curriculum.json의 goal과 구성 표에서 뽑았어요. git 부분(이름표 push, 웹 커밋 흉내, fetch first 거절, pull로 합치기, echo로 줄 더하기)은 로컬 bare 저장소와 clone 두 개로 돌렸어요. gh 2.107.0은 `--help`로 확인했어요. 미실행: gh pr create, review, merge, ready와 웹의 줄 댓글, 제안, Resolve conversation(GitHub 계정 둘이 필요). 화면 이름은 docs.github.com의 리뷰, 댓글, 제안 반영, 초안 문서에서 2026-12-22에 견줬고 모두 맞았어요.

공통 문제 표시: R1, R2, R3, R4, R7: 학습 목표·시작하기 전에 절이 없음, R8

### 큼 · 122-1 · `training/122-pr-review/README.md:79`

- 원문: `` 두 사람이 짝을 지어 6강의 `~/practice/team-intro`에서 해요. A가 kim, B가 lee 역할이에요. ``
- 문제: 실습 다섯 단계가 모두 GitHub 계정이 둘이어야 해요. 혼자 배우는 사람은 리뷰어를 지정할 수 없고, 자기 PR에는 Approve와 Request changes도 못 해요. "승인을 받은 뒤 합쳐요"라는 목표를 해 볼 길이 없는데, 혼자일 때 무엇을 하면 되는지 한 줄도 없어요. "바로 쳐 보기"는 정해진 명령을 따라 치는 재생이라 줄 댓글과 제안은 못 해 봐요.
- 근거(원문대조): 원문 대조: README:64 "PR을 연 사람은 자기 PR에 Approve와 Request changes를 할 수 없어요". 공식 문서: docs.github.com/en/pull-requests/how-tos/review-pull-requests/reviewing-proposed-changes-in-a-pull-request 의 "Pull request authors cannot approve their own pull requests."(2026-12-22 확인). README 전체에 "혼자"가 없어요.
- 고칠 방법: "혼자 한다면" 길을 더해요. 자기 PR의 Files changed에서 줄 댓글과 제안을 남기고 Commit suggestion을 누르기, Comment로 리뷰 보내기, 초안 PR 열고 ready로 바꾸기까지는 계정 하나로 연습하게 하고, 승인 단계만 재생 칸으로 보게 해요.
- 작업 크기: 중

### 큼 · R8-122 · `training/122-pr-review/README.md:98`

- 원문: `gh pr status # Requesting a code review from you 아래에 PR이 보여요`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 98, 99, 114, 128, 129, 130, 131, 132, 144, 145. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 79행에 '`#` 뒤는 설명이라 치지 않아도 돼요'라는 안내가 있지만, 쳐도 괜찮다는 말로 읽히고 실패한다는 경고는 없어요. 복사 버튼은 설명까지 복사해요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). 98행 unknown arguments ["#" ...], 131행 pathspec '#' did not match, 132행 couldn't find remote ref #. README 79행에 안내가 있어요. 사이트 복사 버튼은 # 설명까지 복사해요(LessonTools.tsx:46-50, 01·03·06·125·128강 화면에서 눌러 클립보드로 확인).
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각에서 큼으로 바꿈. gh pr status는 unknown arguments, git checkout과 pull은 #에서 실패해요. 실습 첫머리 79행에 # 안내가 있어서 손으로 치면 피해요.

### 작음 · 122-2 · `training/122-pr-review/README.md:116`

- 원문: `echo '- 장소는 온라인 회의방이에요.' >> README.md`
- 문제: 1단계에서 편집기로 규칙 세 줄을 적을 때 마지막 줄에서 Enter를 치지 않으면, 이 명령이 새 줄을 만들지 않고 앞줄 끝에 붙여요. 149줄의 "pull 없이 push한" 경우에는 충돌까지 나요. 1단계에서 일부러 넣는 오타가 마지막 줄에 있어도 같은 충돌이 나요. 교안은 받아 합쳐진다고만 적었어요.
- 근거(실행): 실행: 끝 줄바꿈 없는 README.md에서 → `- 회의록은 돌아가며 써요.- 장소는 온라인 회의방이에요.` 이어서 pull → `CONFLICT (content): Merge conflict in README.md`. 끝 줄바꿈이 있고 오타가 마지막 줄일 때도 CONFLICT, 오타가 가운데 줄이면 깨끗하게 합쳐졌어요.
- 고칠 방법: README.md를 편집기로 열어 한 줄 더 적게 하거나, 1단계 주석에 "마지막 줄 끝에서 Enter를 한 번 더 쳐요. 오타는 가운데 줄에 넣어요"를 더해요.
- 작업 크기: 소

### 작음 · 122-3 · `training/122-pr-review/README.md:149`

- 원문: `` 거절되면 `git pull origin feature/meeting-rules`로 받아 합친 뒤 다시 push해요. ``
- 문제: pull 설정이 없는 컴퓨터에서는 이 pull이 합치지 않고 멈춰요. 수업 규칙은 pull이 나오는 덱에서 이 메시지와 해결을 함께 보여 주라고 정했는데, 18쪽과 문제 해결 표(172줄)에 없어요. 6강에서 설정했다면 겪지 않아요.
- 근거(실행): 실행: `pull.rebase` 설정 없이 같은 상황에서 pull → `fatal: Need to specify how to reconcile divergent branches.` 규칙: training/CLAUDE.md:48.
- 고칠 방법: 문제 해결 표에 124강 README:144와 같은 줄을 넣고, 18쪽 노트에 6강 설정을 한 문장으로 되짚어요.
- 작업 크기: 소

## 이슈로 업무 나누기

`training/123-issue-planning` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 목표는 README에 학습 목표 절이 없어 curriculum.json의 goal과 구성 표에서 뽑았어요. 본문 파일 만들기, 폴더 이동, git add 실패 장면을 돌렸고 gh 2.107.0의 issue, pr 옵션은 `--help`로 봤어요. 미실행: gh issue create, list, view, close와 gh pr create, merge, Projects 보드(GitHub 계정과 실제 레포가 필요). 닫는 낱말 아홉 개와 콜론, 기본 브랜치 조건, 기본 라벨 열 개, 이슈 템플릿 자리, Projects 기본 자동화 두 개, project 권한은 docs.github.com과 gh 도움말에서 2026-12-22에 확인했고 모두 맞았어요.

공통 문제 표시: R1, R2, R3, R4, R7: 학습 목표·시작하기 전에 절이 없음, R8

### 심각 · 123-1 · `training/123-issue-planning/README.md:107`

- 원문: `gh issue close 7 --comment "#8, #9로 나눴어요"`
- 문제: 실습 3은 "큰 이슈 쪼개기"인데 쪼갤 큰 이슈를 만드는 단계가 없어요. 실습을 순서대로 하면 이슈 하나와 PR 하나만 있으니 #7은 없는 번호이고, 새로 만든 두 이슈도 #8, #9가 아니에요. 이 명령은 실패하고, 두 이슈 본문의 "#7에서 나눴어요"는 없는 번호를 가리켜요. 실습 2의 `feature/3-menu-list`, `(#3)`, `Closes #3`, `gh pr merge 4`도 번호가 고정이에요. 내 이슈가 #1인데 그대로 치면 합쳐도 이슈가 안 닫혀서 이 강의의 핵심 장면이 어긋나요. 번호를 바꾸라는 말은 86줄 `gh issue view 3` 옆에만 있어요.
- 근거(원문대조): 없는 번호의 오류는 이 강의 tools/demo-output.txt:317~318에 실제 출력으로 있어요. 레포에 7번이 이미 있으면 엉뚱한 것이 닫혀요. gh v2.107.0 소스(pkg/cmd/issue/close/close.go)는 번호가 PR이면 PR도 닫아요. 실제 GitHub 호출은 하지 않았어요.
- 고칠 방법: 실습 3 첫 줄에 `gh issue create --title "장바구니 기능 만들기"`를 넣고, 번호는 전부 `큰이슈번호`, `이슈번호`, `PR번호`처럼 바꿔 쓸 자리로 적어요. 각 명령의 출력 주소 끝 숫자가 번호라는 말을 실습 앞에 한 번 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. 실습에서 이슈를 만드는 줄은 셋(83, 105, 106)뿐이고 쪼갤 큰 이슈를 만들지 않아서, 번호를 바꿔 치려 해도 닫을 대상이 없어요. 번호가 가장 잘 맞는 경우(먼저 있던 PR 둘, 이슈 #3, PR #4)에도 새 이슈는 #5, #6이라 #7은 없는 번호예요.

### 큼 · 123-2 · `training/123-issue-planning/README.md:82`

- 원문: `cd cafe-app`
- 문제: 65줄은 6강 팀 레포나 연습용 레포에서 하라고 하는데 82줄은 `cd cafe-app`이고, 폴더 이름을 바꾸라는 말이 없어요. 6강 레포는 `team-intro`라 그대로 치면 실패하니 스스로 이름을 바꿔야 해요. 93줄의 app/menu/page.tsx도 만들라고만 하고 폴더 만드는 법과 넣을 내용이 없어서, 선수가 6강과 11강뿐인 사람은 무엇을 적을지 몰라요.
- 근거(실행): 실행: ~/practice에서 `gh issue create …` → `open ../menu-list.md: no such file or directory`, `gh issue list` → `failed to run git: fatal: not a git repository`. 레포 밖이라 잘못된 곳에 이슈가 생기지는 않아요(가짜 토큰, 막힌 프록시로 네트워크 없이 실행). team-intro에서는 `git push origin feature/3-menu-list`가 새 브랜치로 올라갔어요.
- 고칠 방법: team-intro로 할 수 있게 작업 파일을 `menu.md` 같은 글 파일로 바꾸거나, 12강의 cafe-app을 선수로 못 박고 `mkdir -p app/menu`와 넣을 코드 몇 줄을 적어요. 65줄의 레포 이름과 82줄의 폴더 이름을 맞춰요.
- 작업 크기: 중
- 재확인: 심각에서 큼으로 바꿈. 6강 레포만 있는 상태에서 `cd cafe-app`은 실패하고 이어지는 gh와 git 명령도 not a git repository로 실패해요. 하지만 바로 위 65줄이 6강 팀 레포나 연습용 레포에서 하라고 알려 주고, `cd team-intro`로만 바꾸니 브랜치, 커밋, push까지 그대로 됐어요.

### 큼 · R8-123 · `training/123-issue-planning/README.md:85`

- 원문: `gh issue list --assignee @me # 맡은 사람이 자기 컴퓨터에서`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 85, 86, 98, 99. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 65행에 '`#` 뒤는 설명이라 치지 않아도 돼요'라는 안내가 있지만, 쳐도 괜찮다는 말로 읽히고 실패한다는 경고는 없어요. 복사 버튼은 설명까지 복사해요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). 85행 unknown arguments ["#" ...], 86행 accepts 1 arg(s), received 6. README 65행에 안내가 있어요. 사이트 복사 버튼은 # 설명까지 복사해요(LessonTools.tsx:46-50, 01·03·06·125·128강 화면에서 눌러 클립보드로 확인).
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 소
- 재확인: 심각에서 큼으로 바꿈. gh issue list와 view가 인자 오류로 실패해요. 실습 첫머리 65행에 # 안내가 있고 해당 줄은 네 줄이에요.

### 큼 · 123-3 · `training/123-issue-planning/README.md:98`

- 원문: `gh pr merge 4 --merge # 레포를 만든 사람이나 리뷰를 마친 팀원이`
- 문제: 바로 앞 12강은 같은 `kim/cafe-app`에 승인 1명 규칙을 걸고 합치기 버튼은 Squash 하나만 켰어요. 그대로 따라온 수강생이 이 명령을 치면 승인이 없어 막히고, 승인을 받아도 합치기 커밋 방식이 꺼져 있어요. 14쪽(merged.html:7)과 16쪽(dev-trap.html:7)도 승인 없이 `--merge`로 바로 합쳐지는 화면을 보여 줘요. 13강에서 배운 리뷰 순서가 한 강의 만에 빠진 셈이에요.
- 근거(원문대조): 원문 대조: 121 README:100~102(승인 수 1), :108과 23쪽(merge-settings.html:18 "예시는 Squash예요"). 122 README:173과 19쪽은 관리자 kim도 `the base branch policy prohibits the merge`로 막힌다고 보여 줘요. 공식 문서: docs.github.com의 protected branches와 about-merge-methods-on-github(2026-12-22 확인). 실제 레포가 필요해서 gh로 합치는 것은 돌리지 않았어요.
- 고칠 방법: 실습 2와 14쪽에 리뷰 요청과 승인을 한 줄씩 넣고, 합치기 옵션은 12강에서 켠 방식에 맞춰요(`--squash`). 12~15강이 같은 레포 설정을 쓰도록 표로 정해 둬요.
- 작업 크기: 중

### 작음 · 123-5 · `training/123-issue-planning/README.md:39`

- 원문: `이슈 번호를 넣은 브랜치에서 작업해요.`
- 문제: 수업 규칙은 브랜치를 가리키는 말을 모든 덱에서 "이름표"로 통일해요. 앞의 12강과 13강은 이름표라고 쓰는데 이 강의만 README 8줄과 슬라이드 전체에서 브랜치라고 써요. 확인 문제 w3은 이름표, c1과 c2는 브랜치라고 써서 한 강의 안에서도 섞여요.
- 근거(원문대조): 원문 대조: training/CLAUDE.md:58. 슬라이드 HTML의 낱말 수는 121강 이름표 22, 122강 이름표 24, 123강 이름표 0·브랜치 32예요(태그와 노트 포함).
- 고칠 방법: "이름표(브랜치)"로 처음 한 번 짝지어 적고 나머지는 이름표로 맞춰요. 규칙을 브랜치로 바꿀 거라면 12~13강 쪽을 고쳐요.
- 작업 크기: 소

### 작음 · 123-4 · `training/123-issue-planning/README.md:71`

- 원문: `cat > menu-list.md << 'EOF'`
- 문제: `<< 'EOF'`로 여러 줄을 파일에 넣는 법은 1~11강에서 가르친 적이 없고 여기서도 설명이 없어요. 한 줄씩 치면 프롬프트가 `heredoc>`나 `>`로 바뀌어 처음 보는 사람은 멈춘 줄 알아요. 통째로 복사하면 지나갈 수는 있어요.
- 근거(원문대조): 원문 대조: 번호가 붙은 강의 README 전체에서 `<< 'EOF'`는 이 줄에만 나와요. 6쪽은 이미 만든 파일을 `cat`으로 보여 줄 뿐이에요.
- 고칠 방법: "VS Code에서 menu-list.md를 만들고 아래 글을 붙여 저장해요"로 바꿔요. 명령을 남기려면 `EOF`가 나올 때까지 받아 적는다는 설명을 한 줄 더해요.
- 작업 크기: 소

## pull 후 실행 오류 해결하기

`training/124-after-pull` · 판정 `다시 쓰기` · 실행 확인 `일부`

실행 메모: 목표는 README에 학습 목표 절이 없어 curriculum.json의 goal과 구성 표에서 뽑았어요. 실습 1~4를 로컬 bare 저장소와 clone 두 개, Next.js 16.5.1, npm 11.21.3, node 26.14.0으로 순서대로 돌렸어요. 슬라이드의 Module not found, npm install, npm ci EUSAGE, 두 파일 충돌과 EJSONPARSE, restore --theirs 뒤 npm install, undefined 주소 오류, Reload env, EBADENGINE 경고와 에러, nvm use, Another next dev server까지 재현됐어요(포트 5221~5225). 미실행: 기본 포트 3000이 쓰이는 중일 때 3001로 넘어가는 장면(다른 작업과 겹칠 수 있어서), Windows의 nvm-windows(README만 확인), 실제 GitHub push.

공통 문제 표시: R1, R2, R3, R4, R6, R7: 학습 목표·시작하기 전에 절이 없음, R8

### 심각 · 124-1 · `training/124-after-pull/README.md:72`

- 원문: `` Next.js 10강에서 GitHub에 올린 `cafe-app`이 `~/practice/cafe-app`에 있다고 생각하고 적었어요. ``
- 문제: Next.js 10강에서 올린 레포는 `cafe-app`이 아니라 `next-cafe`이고, 폴더도 `~/next-cafe`예요. 적힌 대로 `git clone https://github.com/내아이디/cafe-app.git`을 치면 없는 레포라 실패하고, 실습 2의 `cd ~/practice/cafe-app`도 실패해요. 첫 명령에서 막혀 뒤 실습을 못 해요.
- 근거(원문대조): 실행: next-cafe만 있는 로컬 bare 저장소에서 `git clone https://github.com/kim/cafe-app.git cafe-app-lee` → `fatal: Could not read from remote repository.`, `cd ~/practice/cafe-app` → `no such file or directory`. 이름 세 곳을 next-cafe로 바꾸면 실습 2의 pull과 diff는 이어졌어요. 실제 GitHub의 오류 문구는 확인하지 않았어요.
- 고칠 방법: 121강에 `cafe-app`을 만드는 시작 절을 넣고(121-2) 여기는 "12강에서 만든 cafe-app"으로 고쳐요. 12강을 건너뛴 사람을 위해 `next-cafe`를 쓰면 바꿀 두 줄(clone 주소와 cd)을 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. Next.js 10강이 만드는 레포는 `next-cafe`, 폴더는 `~/next-cafe`(103 README:149)라서 전제 문장이 사실과 달라요. 그 상태를 만들어 돌리니 첫 clone은 저장소가 없다며 실패하고, 실습 2의 cd와 pull도 실패했어요.

### 심각 · 124-2 · `training/124-after-pull/README.md:112`

- 원문: `cat .nvmrc`
- 문제: 실습 4는 `.nvmrc`를 읽고 `nvm use`로 맞추는 단계인데, 이 레포에 `.nvmrc`를 만든 적이 없어요. 두 명령 모두 실패해요. `.nvmrc`는 React 1강에서 다른 연습 폴더에 만들었을 뿐이고, `engines`도 넣은 적이 없어서 18쪽의 EBADENGINE 경고도 나오지 않아요. "Node 버전을 맞춰요"라는 목표를 실습에서 해 볼 수 없어요.
- 근거(실행): 실행: `cat .nvmrc` → rc 1, `git ls-files`에 .nvmrc 0개, package.json에 engines 없음. nvm v0.42.0 README(2026-12-22 확인)는 `.nvmrc`를 못 찾으면 127로 끝난다고 적었어요. `nvm use`는 직접 돌리지 못했어요.
- 고칠 방법: 실습 1의 팀원 역할에서 `echo 26 > .nvmrc`와 `engines` 세 줄을 넣고 dayjs와 같이 push하게 해요. 그러면 실습 2의 pull 출력에 `.nvmrc`가 보이고 실습 4가 이어져요. 경고를 보려면 `engines`에 일부러 더 높은 버전을 적었다가 되돌리게 해요.
- 작업 크기: 소
- 재확인: 심각 그대로. 정규 과정에서 `.nvmrc`를 만드는 곳은 React 1강의 `~/npm-practice`(80 README:128)뿐이에요. 124-1의 이름을 고쳐 실습 1~3을 마친 레포에서도 `cat .nvmrc`가 No such file or directory로 실패했고 `engines`도 없어서, 실습 4는 맞출 버전이 없어요.

### 큼 · 124-3 · `training/124-after-pull/README.md:43`

- 원문: `` `HEAD@{1}`은 pull 바로 전의 내 main이라서, 지금과 비교하면 pull로 들어온 것만 보여요. ``
- 문제: `HEAD@{1}`은 HEAD가 마지막으로 움직이기 바로 전 자리예요. pull이 마지막 움직임일 때만 pull 전의 main이에요. 6강이 정한 작업 순서(06-team-repo/README.md:168)대로 pull한 뒤 새 이름표로 옮겨 가면 같은 명령이 아무것도 안 보여 줘서, 바뀐 설정 파일이 없다고 잘못 판단해요. pull 뒤에 커밋하면 내 커밋만 나와요. 커밋하지 않은 내 변경이 있으면 pull로 들어온 것에 섞여 나와요. 이 강의는 "출력이 지나갔으면" 이 명령을 쓰라고 해서 pull과 떨어져 쓸 일이 많고, 진단 순서 1번이 여기에 기대요. 5쪽(read-pull.html:22~23)과 명령어 요약(126줄)도 조건 없이 적었어요.
- 근거(실행): 실행(git 2.54.0): pull 직후 → package.json 1개. pull 뒤 `git checkout -b feature/x` → 출력 없음. pull 뒤 내 커밋 하나 → 내 파일만. 커밋 안 한 수정이 있는 채 pull → 내 파일이 섞임. 갈라진 뒤 merge로 pull → 들어온 것만 나와서 맞음. 공식 문서(git-scm.com/docs/gitrevisions, 2026-12-22 확인)는 `@{n}`을 그 ref의 n번째 이전 값으로 정의해요. 5쪽 노트에는 "HEAD가 바로 전에 있던 곳"이라는 맞는 정의가 있지만 언제 어긋나는지는 없어요. 첫 판정이 고칠 방법으로 적은 `git diff --stat HEAD@{2} HEAD@{1}`은 checkout -b를 한 번 한 경우에 맞게 나왔어요.
- 고칠 방법: "pull 바로 다음에 칠 때만 맞아요"라는 조건을 붙이고, 다른 일을 한 뒤라면 `git reflog`에서 `pull` 줄 바로 아래 번호를 골라 `git diff --stat HEAD@{2} HEAD@{1}`처럼 두 자리를 비교하게 해요. reflog 그림에 pull, checkout, commit이 쌓이며 번호가 밀리는 장면을 더해요.
- 작업 크기: 중
- 재확인: 심각에서 큼으로 바꿈. pull 직후 커밋하지 않은 수정이 없을 때는 맞는 말이고, 이 강의 실습 2, 3도 적힌 대로 나와요. 그래서 틀린 사실보다는 조건이 빠진 설명이지만, 6강 순서대로 pull 뒤 `git checkout -b`를 하면 출력이 비고 커밋 안 한 내 수정도 섞이는데 어디에도 알려 주지 않아서 큼이에요.

### 큼 · 124-4 · `training/124-after-pull/README.md:81`

- 원문: `npm install dayjs # 팀원이 패키지를 넣어요`
- 문제: 실습에서는 이 강의가 고치려는 오류를 하나도 겪지 않아요. dayjs를 받기만 하고 쓰는 코드가 없어서, pull 뒤 `npm install`을 빼먹어도 앱이 잘 떠요. 실습 3의 `.env.example` 비교는 바뀐 적이 없어 빈 출력이에요. 파트 2의 `package-lock.json` 충돌은 네 쪽을 쓰는데 실습은 없고 118줄 주의 문구뿐이에요. 막히는 장면은 슬라이드로만 보고, 손으로는 이미 되는 앱에 명령만 쳐요.
- 근거(실행): 실행: 실습 1, 2를 순서대로 하고 `npm install` 전에 `npm run dev` → `GET / 200`. `git diff HEAD@{1} -- .env.example` → 0줄. 견줘 보려고 zustand를 불러오는 파일을 넣고 켜니 `Module not found: Can't resolve 'zustand'`와 `GET / 500`이 나와 3쪽과 같았어요. lock 충돌도 두 clone에서 따로 패키지를 넣어 12~14쪽 그대로 재현됐어요. 혼자서도 할 수 있는 실습이에요.
- 고칠 방법: 팀원 역할에서 dayjs를 화면에 쓰는 줄, `.env.example`에 새 이름 한 줄, 그 값을 읽는 코드를 같이 커밋하게 해요. 실습 2는 먼저 `npm run dev`로 500을 본 뒤 원인을 고르게 해요. lock 충돌 실습을 한 절 새로 넣어요(두 폴더에서 다른 패키지를 넣고 pull).
- 작업 크기: 중

### 큼 · 124-5 · `training/124-after-pull/README.md:84`

- 원문: `git push origin main`
- 문제: 팀원 lee가 main에 바로 push해요. 12강은 같은 `kim/cafe-app`에서 main을 보호해 PR로만 바꾸게 했으니, 팀 레포에서 그대로 치면 거절돼요. 14쪽(lock-fix.html:9)은 충돌을 main에서 풀고 `git push origin main`이 성공하는 화면이라, 실제 팀에서 충돌을 다 풀고 나서 막혀요. 이름표에서 일할 때 lock 충돌을 어디서 어떻게 푸는지는 다루지 않아요. 혼자 하는 실습은 레포 주인이라 지나가서 어긋난 것을 알기도 어려워요.
- 근거(실행): 실행: 121강 tools/mock_github.py를 작업 폴더에 복사해 main 보호를 켠 가짜 서버로 띄우고 main에 push → `remote: error: GH006: Protected branch update failed for refs/heads/main.`, `! [remote rejected] main -> main (protected branch hook declined)`. 원문 대조: 121 README:104 "이제 팀원은 PR로만 main을 바꿔요."
- 고칠 방법: 충돌 장면을 이름표 기준으로 바꿔요. `git checkout feature/…`, `git pull origin main`, 충돌 풀기, `git push origin feature/…` 순서로 적고, 실습 1도 팀원 이름표를 PR로 합친 뒤 pull하게 해요. main에 바로 올리는 장면을 남기려면 보호를 안 켠 연습 레포라고 적어요.
- 작업 크기: 중

### 큼 · R8-124 · `training/124-after-pull/README.md:92`

- 원문: `git diff --stat HEAD@{1} # package.json, package-lock.json이 보여요`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 92, 94, 104, 106. 네트워크나 설치가 필요해 확인하지 않은 줄: 81, 95, 114. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 72행에 '`#` 뒤는 설명이라 치지 않아도 돼요'라는 안내가 있지만, 쳐도 괜찮다는 말로 읽히고 실패한다는 경고는 없어요. 복사 버튼은 설명까지 복사해요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). 92행 fatal: ambiguous argument '#', 95행 npm error Invalid tag name "#"(오프라인), 104행 cp: 더해요: Not a directory. README 72행에 안내가 있어요. 사이트 복사 버튼은 # 설명까지 복사해요(LessonTools.tsx:46-50, 01·03·06·125·128강 화면에서 눌러 클립보드로 확인).
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각에서 큼으로 바꿈. npm install이 Invalid tag name "#"로 실패해 dayjs가 안 깔리고, cp와 npm run dev도 실패해요. 실습 첫머리 72행에 # 안내가 있어서 손으로 치면 피해요.

## API 키와 환경 변수 관리

`training/125-secrets-sharing` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 학습 목표 절이 없어서 curriculum.json의 goal과 README 구성 표에서 뽑았어요. tools/demo.sh와 실습 1~3을 로컬 저장소로 돌렸어요. 미실행: 실제 GitHub의 GH013 거절, Supabase 비밀번호 재설정, Vercel 환경 변수와 Redeploy(모두 계정이 필요해요). 이 셋은 공식 문서와 대조했어요.

공통 문제 표시: R1, R2, R4, R6, R8, R7: 실습이 앞 강의 끝 모양에 없는 커밋이나 파일을 그대로 불러요, R7: 팀 프로젝트 실전 묶음이 필요한 과목보다 앞에 있어요

### 심각 · 125-1 · `training/125-secrets-sharing/README.md:80`

- 원문: `git rm --cached .env.local`
- 문제: 실습 1은 ".env.local이 이미 커밋된 레포라고 해 볼게요"라고만 하고 그 상태를 만드는 명령이 없어요. 12강에서 만든 cafe-app은 .env.local이 처음부터 무시돼서 첫 줄이 실패하고, 실습 2(README:95~96)도 볼 커밋이 없어요. 바로 다음 줄(81줄)의 `>`는 12강에서 만든 .gitignore를 두 줄로 덮어써요. 그러면 node_modules, .next, certs, *.pem이 무시 대상에서 풀려요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). 12강 끝 모양의 cafe-app에서 그대로 치면 `fatal: pathspec '.env.local' did not match any files`(rc 128). 81~87줄을 마저 치면 `2 files changed, 3 insertions(+), 25 deletions(-)`이고, git status에 `?? .next/`, `?? certs/`, `?? node_modules/`, `?? server.pem`이 나와요. 이어서 `git add .`을 하면 인증서와 pem 파일이 올라갈 목록에 들어가요. 실습 2는 log가 비고 `git show HEAD~1:.env.local`은 `fatal: path '.env.local' exists on disk, but not in 'HEAD~1'`이에요.
- 고칠 방법: 연습용 새 폴더(예: secrets-lab)를 만들고 가짜 값이 든 .env.local을 일부러 커밋하는 명령부터 넣어요. .gitignore는 덮어쓰지 말고 `>>`로 더하거나 편집기로 두 줄을 넣게 해요.
- 작업 크기: 중
- 재확인: 심각 그대로. create-next-app의 .gitignore가 있는 저장소에서 첫 줄은 `fatal: pathspec '.env.local' did not match any files`, 실습 2의 `git show HEAD~1:.env.local`도 실패해요. .gitignore를 두 줄로 덮어쓴 뒤에는 node_modules, .next, my.pem이 `??`로 나오고 `git add .`에 그대로 담겼어요.

### 심각 · R8-125 · `training/125-secrets-sharing/README.md:106`

- 원문: `cp .env.example .env.local # [YOUR-PASSWORD] 자리에 볼트의 값을 넣어요`
- 문제: 맥 zsh에 붙이면 106행 cp는 no matches found로 실패해요. 107행은 오류 없이 빈 결과가 나오는데, 설명이 '아무것도 안 나오면 .env.local이 무시되고 있어요'라서 무시되지 않은 때에도 안전하다고 믿게 돼요. Windows Git Bash(bash)에서는 주석으로 처리돼요. 이 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). .gitignore가 없는 저장소에서 107행 → zsh는 출력 없음(rc=0), bash는 ?? .env.local이 보임. 106행 → zsh: no matches found: [YOUR-PASSWORD]
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 소
- 재확인: 심각 그대로. .env.local이 무시되지 않는 저장소에서도 107행이 아무것도 안 보여 줘서, 교안 설명대로면 안전하다고 잘못 판단해요. 106행 cp도 no matches found로 실패하고, 안내가 없어요.

### 큼 · 125-4 · `training/125-secrets-sharing/README.md:13`

- 원문: `` Next.js 9강의 `.env.local`과 `NEXT_PUBLIC_`, Next.js 10강의 Vercel 환경 변수, Supabase 2강의 `DATABASE_URL`을 본 뒤에 봐요 ``
- 문제: 이 강의는 첫 과목인 터미널과 Git의 16강인데, 먼저 보라는 강의 셋은 훨씬 뒤 과목인 Next.js와 Supabase에 있어요. 순서대로 온 사람은 .env.local, next build, Vercel, Redeploy, DATABASE_URL, npm run dev를 배운 적이 없는 채로 본문과 실습을 만나요.
- 근거(원문대조): curriculum.json의 stages에서 "팀 프로젝트 실전"(121~128)은 첫 과목 "터미널과 Git"의 마지막 묶음이고, Next.js(94~112)와 Supabase(113~116)는 뒤 과목이에요. 사이트의 course-display.json도 같은 순서예요.
- 고칠 방법: 묶음을 Next.js와 Supabase 뒤로 보내거나, 첫 화면에 "Next.js 10강까지 마친 뒤 돌아와요"와 돌아올 자리를 뚜렷하게 보여 줘요. 폴더 번호는 바꾸지 않아도 돼요.
- 작업 크기: 중

### 큼 · 125-3 · `training/125-secrets-sharing/README.md:55`

- 원문: `| 팀 공유 볼트 | 팀 기본. 볼트 한 곳만 고치면 모두 새 값을 받아요 |`
- 문제: 목표의 앞 절반이 "비밀 값을 팀원과 나누기"인데, 기본 방법으로 권하는 볼트를 어떻게 만들고, 팀원을 부르고, 값을 넣고 꺼내는지가 없어요. 쓸 수 있는 도구 이름도 하나도 없고(5쪽 노트 "특정 제품을 정하지 않았어요"), 해 볼 실습도 없어요. 혼자 배우는 사람은 "팀 기본"이라는 말만 듣고 끝나요. 12강은 거꾸로 "값은 팀 채널에서 받아 채워요"(121 README:176, 14쪽과 29쪽 점검표)라고 해서 두 강의 말도 어긋나요.
- 근거(원문대조): README, 슬라이드 20장, 노트, 문제, 실습 칸을 모두 읽고 `1Password`, `Bitwarden`, `비밀번호 관리`로 검색했어요. 이 강의에는 도구 이름과 만드는 순서가 없어요. 121의 README:176과 이 강의의 53줄("단체방, 공개 채널에 붙여넣기 안 돼요")을 나란히 대조했어요.
- 고칠 방법: 무료로 시작할 수 있는 도구 한두 개를 공식 문서로 확인해 볼트 만들기, 초대, 값 넣기, 꺼내기를 화면으로 보여 줘요. 121의 "팀 채널" 표현은 볼트로 맞춰요.
- 작업 크기: 중

### 큼 · 125-2 · `training/125-secrets-sharing/README.md:65`

- 원문: `` 2. 새 값을 나눠요. 볼트, 각자 `.env.local`, Vercel 환경 변수에 넣어요. ``
- 문제: 순서대로 하면 .env.local이 아직 git 기록 대상일 때(3번 전) 팀원 모두가 새 비밀번호를 그 파일에 적어요. 이 사이에 누가 평소처럼 `git add .`을 치면 방금 바꾼 새 값이 다시 올라가요. 3번 커밋을 pull할 때도 고친 파일이라 막혀요. 13쪽, 15쪽, 문제 l1이 같은 순서를 가르치는데 이 틈을 알려 주는 곳이 없어요. 17쪽은 고치지 않은 팀원이 pull하는 장면이라 2번을 이미 한 팀원의 모습과도 달라요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). .env.local이 커밋된 레포를 만들고 lee가 새 값을 적은 뒤 `git add .`, 커밋을 하니 `git show HEAD:.env.local`에 new-pass-2222가 나왔어요. kim이 3번을 push한 뒤 lee가 pull하면 `error: Your local changes to the following files would be overwritten by merge: .env.local`로 멈춰요. 이 오류 안내(README:129)는 있어서 심각이 아니라 큼으로 봤어요.
- 고칠 방법: 1번(키 바꾸기)은 그대로 맨 앞에 둬요. 그다음은 볼트와 Vercel에 새 값 넣기, 기록에서 빼기와 push, 팀원이 pull한 뒤 .env.local을 새로 만들기 순서로 나눠요. 13쪽, 15쪽, 17쪽, l1도 같이 고쳐요.
- 작업 크기: 중

### 작음 · 125-5 · `training/125-secrets-sharing/README.md:129`

- 원문: `다른 이름으로 옮겨 두고 pull한 뒤`
- 문제: 옛 .env.local을 아무 이름으로 옮기면 .gitignore의 `.env*`에 안 걸려서 다음 `git add .`에 같이 올라가요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). env-old.txt로 옮기고 pull하면 git status에 `?? env-old.txt`가 나와요. .env.local.old로 옮기면 안 나와요.
- 고칠 방법: `.env.local.old`처럼 `.env`로 시작하는 이름을 그대로 적어 줘요. 키를 바꿨으면 지워도 된다고 해요.
- 작업 크기: 소

## 푸시한 커밋 되돌리기

`training/126-undo-after-push` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 학습 목표 절이 없어서 curriculum.json의 goal과 README 구성 표에서 뽑았어요. tools/demo.sh를 다시 돌려 슬라이드 출력을 재현했고, 실습 1~4를 6강 끝 모양의 레포에서 쳐 봤어요. 미실행: GitHub의 Revert 버튼과 PR 화면(계정이 필요해요). Revert 버튼 설명은 GitHub 문서와 맞아요.

공통 문제 표시: R1, R2, R4, R8, R7: 실습이 앞 강의 끝 모양에 없는 커밋이나 파일을 그대로 불러요

### 심각 · 126-2 · `training/126-undo-after-push/README.md:39`

- 원문: `` `git reset --hard HEAD~1` 뒤 다시 커밋 (2강) ``
- 문제: push 전 실수를 `reset --hard`로 지우고 "다시 커밋"하라고 하는데, `--hard`는 커밋한 내용과 작업 중이던 변경을 폴더에서 같이 지워서 다시 커밋할 것이 남지 않아요. 2강이 가르친 명령은 내용이 남는 `git reset HEAD~1`이고(02 README:134), `--hard`는 조심하라고 했어요(02 README:138). 이 강의에는 경고가 한 줄도 없어요. 4쪽, 22쪽 노트, 23쪽도 같은 명령이에요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). menu.md를 커밋하고 README.md를 고치던 중에 `git reset --hard HEAD~1`을 치니 menu.md와 README.md의 고친 내용이 모두 사라졌어요. 이어서 `git add menu.md`는 `fatal: pathspec 'menu.md' did not match any files`, 커밋은 `nothing to commit`이에요. `git reset HEAD~1`로 하면 ` M README.md`, `?? menu.md`로 남아 다시 커밋돼요.
- 고칠 방법: 혼자 쓰는 레포의 push 전 칸을 `git reset HEAD~1`로 바꿔요. 팀 레포 칸의 `--hard` 옆에는 git status가 깨끗한지 먼저 보라는 6강의 경고를 붙여요. 4, 22, 23쪽도 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. `git reset --hard HEAD~1`을 치니 커밋한 내용과 커밋 안 한 수정이 폴더에서 같이 사라져 다시 커밋할 것이 없었고, 2강이 가르친 `git reset HEAD~1`로는 내용이 남았어요. 커밋했던 내용은 2강의 reflog로 찾을 수 있지만 커밋 안 한 수정은 되찾을 수 없는데, 126강에는 경고가 없어요.

### 심각 · R8-126 · `training/126-undo-after-push/README.md:68`

- 원문: `git log --oneline # 되돌릴 커밋의 해시를 찾아요`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 68, 69, 70, 71, 80, 81, 85, 86, 92, 93, 95, 104. 오류 없이 다른 결과가 나오는 줄: 82. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 교안에는 `#` 뒤를 빼고 치라는 안내가 없어요.
- 근거(실행): macOS zsh를 설정 없이(zsh -f -i) 켜고 임시 저장소에서 줄마다 붙여 넣어 주석을 뺀 명령과 비교(2026-12-22). 68줄 → fatal: ambiguous argument '#': unknown revision or path not in the working tree.; 69줄 → fatal: ambiguous argument '#': unknown revision or path not in the working tree.; 82줄 → On branch main
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. git log, show, revert가 모두 #에서 멈춰 되돌리는 커밋이 생기지 않아요. 안내가 없어요.

### 심각 · 126-1 · `training/126-undo-after-push/README.md:80`

- 원문: `git revert --no-edit 32e9d32 e062c30 # 새것부터 차례로 적어요`
- 문제: 실습 2, 3에 필요한 커밋(공지 커밋 두 개, 같은 줄을 또 고친 커밋, PR을 합친 merge 커밋)을 만드는 명령이 없어요. 6강 README를 마친 team-intro에는 이런 커밋이 없어서 적힌 해시를 내 해시로 바꿔도 적힌 결과가 나오지 않아요. 실습 1에는 '되돌릴 커밋의 해시를 찾아요'라는 말이 있어 내 해시로 할 수 있지만, 실습 2, 3에는 해시를 바꾸라는 말도 없어요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). 6강 실습 2, 3을 그대로 해서 만든 team-intro에서 치면 다섯 해시가 모두 `fatal: bad revision '32e9d32'` 같은 오류로 끝나요. `git revert --continue`와 `--abort`는 `error: no cherry-pick or revert in progress`예요. 데모(tools/demo.sh)로 만든 레포에서는 슬라이드 출력이 모두 재현됐어요.
- 고칠 방법: 연습 레포를 만드는 명령을 실습마다 앞에 붙여요(실수 커밋, 공지 커밋 두 개, 같은 줄 고치기, `git merge --no-ff`로 만든 merge 커밋). 해시 자리는 `해시`로 적고 내 화면 값으로 바꾸라고 해요.
- 작업 크기: 중
- 재확인: 심각 그대로. 6강 README를 마친 team-intro에서 적힌 해시는 모두 `bad revision`이고, 내 해시로 바꿔도 실습 2의 충돌은 나지 않고 실습 3에 쓸 PR merge 커밋이 없어요. 실습 1은 log에서 찾은 해시로 바꾸면 돼요.

### 작음 · 126-4 · `training/126-undo-after-push/README.md:125`

- 원문: `CONFLICT (content): Merge conflict in README.md`
- 문제: 되돌릴 파일을 고치던 중에 revert를 치면 충돌이 아니라 다른 오류로 멈추는데, 문제 해결 표와 24쪽에 없어요. 처음 하는 사람이 자주 만나는 상태예요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). README.md를 고친 채로 revert하면 `error: Your local changes to the following files would be overwritten by merge: README.md ... fatal: revert failed`(rc 128)예요.
- 고칠 방법: 표에 한 줄을 더해 커밋하거나 stash(7강)로 치운 뒤 다시 치라고 해요.
- 작업 크기: 소

### 작음 · 126-3 · `training/126-undo-after-push/quiz.json:58`

- 원문: `` `git reset --hard HEAD~2` ``
- 문제: c1 문제에 push했다는 말이 없어요. 이 강의 표대로면 push 전에는 reset이 맞아서 보기 4도 답이 될 수 있고, 해설은 그 보기를 다루지 않아요.
- 근거(원문대조): c1의 문제 글, 보기, 해설과 README:37~40의 표를 대조했어요.
- 고칠 방법: 문제에 "둘 다 push했어요"를 넣고, 해설에 reset이 안 되는 까닭을 한 줄 더해요.
- 작업 크기: 소

### 작음 · 126-5 · `training/126-undo-after-push/slides/secret.html:5`

- 원문: `delete mode 100644 .env`
- 문제: 비밀 값을 push한 장면에서 revert로 빼면 내 컴퓨터의 .env까지 지워져요. 화면의 `ls -a`에도 .env가 없는데 설명이 없어요. 바로 앞 16강은 파일을 남기는 `git rm --cached`와 .gitignore를 가르쳤고, 이 장면은 .gitignore를 노트에서만 말해요.
- 근거(원문대조): 21쪽 화면과 노트를 125의 README:80, 16쪽과 대조했어요. tools/demo.sh를 다시 돌려도 revert 뒤 .env가 폴더에서 사라져요.
- 고칠 방법: 키 교체, `git rm --cached .env`, .gitignore 순서로 16강과 맞추거나, revert하면 내 파일도 지워진다고 화면에 적어요.
- 작업 크기: 소

## 변경 이력 추적하기 (log, blame)

`training/127-history-search` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 학습 목표 절이 없어서 curriculum.json의 goal과 README 구성 표에서 뽑았어요. tools/demo.sh로 예제 레포를 다시 만들어 출력이 해시까지 같은 것을 봤고, 실습 1~4를 6강 끝 모양의 team-intro에서 했어요(주석은 떼고). 미실행: GitHub의 History, Blame 버튼과 PR 검색(계정과 실제 레포가 필요해요). 해시 7자리 검색은 GitHub 문서와 맞아요.

공통 문제 표시: R1, R2, R4, R6, R8, R7: 실습이 앞 강의 끝 모양에 없는 커밋이나 파일을 그대로 불러요

### 큼 · 127-1 · `training/127-history-search/README.md:57`

- 원문: `` 그 커밋 바로 위에 `Merge pull request #15 from ...` 줄이 생겨요 ``
- 문제: 위에 보이는 Merge 줄이 그 커밋의 PR이라고 읽게 되는데, main에 바로 올린 커밋에는 맞지 않아요. 11쪽 노트는 "다른 사람의 커밋이 끼면 몇 줄 위로 밀려나요"라고 하고, 실습 4(README:90)도 위에 Merge 줄이 있는지 보라고만 해요. 이 강의의 예제에서 들여쓰기 커밋 79e8147을 이렇게 따라가면 #15가 나오지만, 그 커밋은 PR 없이 올린 것이에요. 8강에서 배운 Squash and merge로 합친 레포에는 Merge 줄이 아예 없고 제목 끝에 (#번호)가 붙는데, 그 말도 없어요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). tools/demo.sh로 예제 레포를 다시 만들어 `git log --oneline 8fbc9d7^1..8fbc9d7`을 치니 #15에 든 커밋은 dbe17f0 하나예요. 79e8147과 d2379c9는 main에 바로 올린 커밋인데 목록에서는 #15 아래에 있어요. squash로 합친 레포의 log에는 `feat: 가격 (#1)` 한 줄만 남아요.
- 고칠 방법: 커밋이 정말 그 PR에 들었는지 `git log --oneline 머지해시^1..머지해시`나 GitHub 커밋 화면의 PR 번호로 확인하게 해요. 79e8147을 반대 예로 보여 주고, squash일 때는 제목 끝의 (#번호)를 보라고 더해요.
- 작업 크기: 중

### 큼 · R8-127 · `training/127-history-search/README.md:67`

- 원문: `git log --oneline # 레포 전체 기록 (2강)`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 67, 75, 81, 82, 83, 89, 90. 오류 없이 다른 결과가 나오는 줄: 69. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 61행에 '`#` 뒤는 설명이라 치지 않아도 돼요'라는 안내가 있지만, 쳐도 괜찮다는 말로 읽히고 실패한다는 경고는 없어요. 복사 버튼은 설명까지 복사해요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). 67행 zsh: unknown file attribute: 2, 81행 fatal: bad revision 'README.md'. README 61행에 안내가 있어요. 사이트 복사 버튼은 # 설명까지 복사해요(LessonTools.tsx:46-50, 01·03·06·125·128강 화면에서 눌러 클립보드로 확인).
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각에서 큼으로 바꿈. git log는 unknown file attribute, git blame은 bad revision으로 실패해요. 실습 첫머리 61행에 # 안내가 있고, 조회 명령뿐이라 망가지는 것은 없어요.

### 작음 · 127-3 · `training/127-history-search/README.md:49`

- 원문: `글자 수가 그대로예요`
- 문제: `-S`가 세는 것은 찾는 글자가 나온 횟수인데 "글자 수"라고 적어서 글자 개수로 읽혀요. 들여쓰기를 바꾸면 파일의 글자 개수는 늘어나니 더 헷갈려요. 6쪽 노트도 같아요.
- 근거(원문대조): README:49와 6쪽 노트를 대조했어요. 예제 레포의 79e8147은 줄마다 공백 두 칸이 늘어난 커밋이에요.
- 고칠 방법: "4500이 나온 횟수가 그대로예요"로 바꿔요.
- 작업 크기: 소

### 작음 · 127-4 · `training/127-history-search/README.md:90`

- 원문: `그 커밋 위에 Merge pull request #번호 줄이 있는지 보기`
- 문제: 실습 레포로 정한 6강의 team-intro는 모두 main에 바로 push한 레포라 PR이 하나도 없어요. 실습 4에서는 Merge pull request 줄도, GitHub에서 찾을 PR도 나오지 않아서 목표의 "PR까지 따라가기"를 직접 해 볼 수 없어요. 확인 문제 p2, t2로는 연습할 수 있어요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). 6강 실습 2, 3을 그대로 해서 만든 team-intro에서 `git log --oneline -8`을 치니 Merge pull request 줄은 0개이고, pull이 만든 `Merge branch` 줄만 있어요. 06 README:160에도 "오늘은 모두 main에 바로 push했어요"라고 적혀 있어요.
- 고칠 방법: PR로 합친 레포(3강 7부나 13강의 레포)를 실습 자리로 정하거나, 예제 cafe-app을 만드는 준비 명령을 줘요.
- 작업 크기: 소

### 작음 · 127-2 · `training/127-history-search/slides/case2.html:4`

- 원문: `^6b14726`
- 문제: 첫 커밋이 쓴 줄에는 blame 해시 앞에 `^`가 붙는데 화면에 보여 주기만 하고 뜻을 말하지 않아요. README:89는 "blame에서 본 8자리를 그대로 넣어도 돼요"라고 해서, `^`까지 복사하면 아무것도 안 나와요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). 첫 커밋 줄이 남은 레포에서 `git show ^95b12c0`은 오류도 출력도 없이 끝나요(rc 0). `^`를 빼면 나와요. 6강 끝 모양의 team-intro README는 첫 줄이 바뀌어 있어서 이 실습에서 바로 만나지는 않아요.
- 고칠 방법: 15쪽과 README:89에 "`^`는 레포의 첫 커밋이라는 표시예요. 빼고 넣어요"를 한 줄 더해요.
- 작업 크기: 소

## Windows·Mac 혼합 팀 설정

`training/128-mixed-os-team` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 학습 목표 절이 없어서 curriculum.json의 goal과 README 구성 표에서 뽑았어요. 줄 끝 장면과 실습 1~4, 대소문자 장면을 맥에서 실행했고, Next.js 16.5.1로 build(Turbopack, webpack)와 dev를 돌렸어요. 미실행: 진짜 Windows와 Git Bash(컴퓨터가 없어 autocrlf, filemode 설정으로 흉내만 냈어요), Linux 배포 서버 빌드, Windows에서 못 쓰는 파일 이름 받기.

공통 문제 표시: R1, R2, R4, R8, R7: 실습이 앞 강의 끝 모양에 없는 커밋이나 파일을 그대로 불러요

### 심각 · R8-128 · `training/128-mixed-os-team/README.md:92`

- 원문: `git config core.autocrlf # Windows는 true, Mac은 input이 나와야 해요`
- 문제: 맥 기본 셸(zsh)에 복사해 붙이면 `#` 뒤 글자까지 명령에 넘어가요. 명령이 실패하는 줄: 92, 93, 101, 102, 112, 140. 오류 없이 다른 결과가 나오는 줄: 94, 95, 113, 115, 127. 127줄은 `->` 때문에 components/menu.tsx의 코드를 git status 출력으로 덮어쓰는데 화면에는 아무 말도 안 나와요. 커밋에는 원래 내용이 들어가서 `git restore`로 되찾을 수 있지만 교안은 알려 주지 않아요. Windows Git Bash(bash)에서는 주석으로 처리돼 괜찮아요. 86행에 '`#` 뒤는 설명이라 치지 않아도 돼요'라는 안내가 있지만, 쳐도 괜찮다는 말로 읽히고 실패한다는 경고는 없어요. 복사 버튼은 설명까지 복사해요.
- 근거(실행): 맥 zsh 5.9를 대화형으로 켜서 README 줄을 그대로 넣음, 같은 줄을 bash 3.2 대화형에도 넣어 비교(2026-12-22). 127행은 rc=0에 화면 출력이 없고, 그 뒤 components/menu.tsx를 열면 `export const Menu = 1` 대신 'On branch main / Changes to be committed: ...'가 들어 있어요. bash에서는 파일이 그대로예요. 140행은 `100755`라는 파일을 만들고 커밋이 실패해요. 사이트 복사 버튼은 # 설명까지 복사해요(LessonTools.tsx:46-50, 01·03·06·125·128강 화면에서 눌러 클립보드로 확인).
- 고칠 방법: 설명을 코드 칸 밖의 글이나 표로 빼고, 명령 칸에는 칠 글자만 남겨요. 칸 안의 윗줄로 옮기면 그 줄도 zsh에서 `command not found: #`가 나요. check-markdown에 bash 칸의 `# 설명`을 막는 검사를 더하면 다시 생기지 않아요.
- 작업 크기: 중
- 재확인: 심각 그대로. 127행의 `->`를 zsh가 출력 보내기로 읽어서, 오류 없이 components/menu.tsx 내용을 git status 출력으로 덮어써요. 86행의 '치지 않아도 돼요'로는 이 위험을 알 수 없고 복사 버튼도 그대로 복사해서 심각을 유지해요.

### 심각 · 128-1 · `training/128-mixed-os-team/README.md:139`

- 원문: `git update-index --chmod=+x setup.sh`
- 문제: 실습 4의 setup.sh를 만드는 단계가 없어서 첫 줄은 아무것도 안 나오고 둘째 줄은 실패해요. 파일을 만들어 맥에서 따라 해도 문제가 풀리지 않아요. update-index는 git 기록만 바꾸고 맥 폴더의 권한은 그대로라서, 커밋한 뒤에도 실행이 안 되고 다음 `git add .`에서 되돌아가요. 문제 해결 표(167줄)는 Permission denied를 만난 맥 사용자에게 이 명령을 권해요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). 파일이 없을 때 `error: setup.sh: does not exist and --remove not passed`, `fatal: Unable to process path setup.sh`(rc 128). 파일을 100644로 만들고 따라 하면 커밋 뒤에도 git status에 ` M setup.sh`(old mode 100755, new mode 100644)가 남고 `./setup.sh`는 여전히 permission denied예요. 다음 `git add .` 커밋에서 `mode change 100755 => 100644`가 됐어요. `chmod +x setup.sh` 뒤 `git add`는 됐어요.
- 고칠 방법: setup.sh를 만드는 명령을 넣고 두 갈래로 나눠요. 맥은 `chmod +x setup.sh` 뒤 add, Windows는 `git update-index --chmod=+x`예요. 167줄도 같이 나눠요.
- 작업 크기: 소
- 재확인: 심각 그대로. setup.sh가 없어 `does not exist and --remove not passed`로 실패해요. 파일을 만들어 맥에서 따라 해도 내 파일은 644로 남아 `./setup.sh`가 계속 permission denied이고, status에는 755를 644로 되돌리는 변경이 남아요.

### 심각 · 128-2 · `training/128-mixed-os-team/slides/deploy-fail.html:9`

- 원문: `같은 파일로 찾아서 통과`
- 문제: 맥 디스크가 Menu.tsx와 menu.tsx를 같은 파일로 찾아 줘서 빌드가 통과한다고 설명하는데, 수업에서 쓰는 Next.js는 맥에서도 대소문자가 다르면 멈춰요. kim의 맥에서 통과한 까닭은 Finder로 바꿔서 디스크 이름이 이미 menu.tsx였기 때문이에요. 이 설명대로면 맥에서 새로 clone한 팀원도 통과한다고 예상하지만, 그 팀원은 바로 Module not found를 봐요. 12쪽 노트와 문제 i2의 해설(quiz.json:120)도 같은 설명이에요.
- 근거(실행): 대소문자를 안 가리는 맥 디스크에서 Next.js 16.5.1로 실행(2026-12-22). 디스크 이름 Menu.tsx, import는 `@/components/menu`일 때 `next build`(Turbopack)와 `next dev` 모두 `Module not found: Can't resolve '@/components/menu'`예요. `next build --webpack`은 컴파일은 되지만 타입 검사에서 TS1261(only in casing)로 멈춰요. 디스크 이름이 menu.tsx면 통과해요. Windows는 확인하지 못했어요.
- 고칠 방법: "kim의 디스크에는 이미 menu.tsx로 바뀌어 있어서 통과, 레포에는 Menu.tsx라서 새로 받은 곳에서는 멈춤"으로 그림과 노트, i2 해설을 고쳐요. 확인 방법으로 새 폴더에 clone해서 빌드해 보기를 넣어요.
- 작업 크기: 중
- 재확인: 심각 그대로. 맥(APFS)에서 Next.js 16.5.1로 디스크 `Menu.tsx`와 `import "@/components/menu"`를 돌리니 build와 dev 모두 `Module not found`예요. 11쪽처럼 디스크 이름까지 menu.tsx로 바꾼 경우만 통과했고, 그 레포를 같은 맥에서 새로 clone해 빌드하면 다시 멈춰요.

### 큼 · 128-3 · `training/128-mixed-os-team/README.md:86`

- 원문: `레포를 망가뜨리고 싶지 않다면`
- 문제: eol-test로 하나 더 clone해도 origin은 같은 팀 레포예요. 실습 2, 3, 4가 모두 `git push origin main`으로 끝나서, 안전하게 하려던 사람이 연습 커밋을 팀 main에 올려요. 실습 1, 2의 첫 줄은 `cd ~/practice/team-intro`라서 받아 둔 eol-test가 아니라 원래 폴더로 돌아가기도 해요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). eol-test로 clone해서 실습 2와 3을 하니 GitHub 대신 쓴 레포의 main이 85bd432에서 d37a45f까지 두 커밋 나아갔고, team-intro에서 pull하니 kim.md가 Kim.md로 바뀌었어요. 되돌릴 수 있는 변경이라 큼으로 봤어요.
- 고칠 방법: 연습용 레포를 GitHub에 따로 만들게 하거나, clone한 뒤 `git remote remove origin`을 하고 push 줄은 건너뛰라고 해요. 실습의 cd 줄도 그 폴더로 맞춰요.
- 작업 크기: 소

### 작음 · 128-6 · `training/128-mixed-os-team/quiz.json:56`

- 원문: `` 가 있으면 `core.autocrlf`를 지워도 돼서요 ``
- 문제: a1의 오답 1번은 `eol=lf` 규칙이 있으면 사실에 가까워요. a3이 "레포 규칙을 각자의 설정보다 먼저 따라요"라고 가르쳐서 더 헷갈려요. 해설도 이 보기를 다루지 않아요.
- 근거(원문대조): a1의 보기, 해설과 a3의 해설, README:60을 대조했어요.
- 고칠 방법: 보기를 분명히 틀린 말(예: "편집기가 저장할 때 LF로 바꿔 줘서요")로 바꾸거나 해설에 까닭을 더해요.
- 작업 크기: 소

### 작음 · 128-4 · `training/128-mixed-os-team/slides/renorm.html:18`

- 원문: `다음 checkout이나 pull 때 LF로 꺼내져요`
- 문제: renormalize한 사람의 폴더는 아무 checkout이나 pull로 바뀌지 않아요. 그 파일이 바뀌는 커밋을 받을 때만 LF가 돼요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). 다른 이름표로 옮겼다 와도, 다른 파일만 바뀐 pull을 받아도 README.md는 `w/crlf` 그대로였어요. README.md가 바뀐 pull 뒤에 `w/lf`가 됐어요.
- 고칠 방법: "이 파일이 다시 꺼내질 때"로 고치고, 바로 맞추려면 `rm README.md` 뒤 `git restore README.md`를 쳐요(이렇게 하니 `w/lf`가 됐어요).
- 작업 크기: 소

### 작음 · 128-5 · `training/128-mixed-os-team/slides/warn.html:14`

- 원문: `경고 자체를 없애려면 2파트의 .gitattributes로 팀 규칙을 정해요`
- 문제: .gitattributes를 넣어도 CRLF 파일을 add하면 같은 경고가 떠요. 10쪽 화면 맨 위에도 그 경고가 나와서 노트끼리 어긋나요.
- 근거(실행): 맥(APFS), git 2.54.0에서 실행(2026-12-22). `* text=auto eol=lf`를 넣은 레포에서 CRLF로 된 새 파일을 add하니 `CRLF will be replaced by LF the next time Git touches it`가 나왔어요.
- 고칠 방법: "편집기를 LF로 맞추면(7쪽) 경고가 안 떠요"로 바꿔요.
- 작업 크기: 소
