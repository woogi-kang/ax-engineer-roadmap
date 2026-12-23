# 180 충돌 풀고 Pull Request로 합치기 범위

180 `git-conflicts`(충돌 풀고 Pull Request로 합치기)는 72장, 9파트이던 03 `git-branch`를 둘로 나눈 뒤쪽이에요. 과목 순서로는 03 바로 뒤, 04 `git-diff` 앞이에요. 폴더 번호가 180이라 `curriculum.json`의 'Git 기본' 묶음에 `also`로 넣었어요. 사이트가 읽는 `site/content/course-display.json`에도 같은 값이 있어요.

## 나눈 자리

- 03에는 브랜치 만들기, 옮기기, fast-forward, merge 커밋, reset, 브랜치 이름, 이름과 커밋하지 않은 변경 때문에 나는 에러가 남아요.
- 180에는 충돌이 나는 때부터 뒤쪽이 와요. 충돌 풀기, `merge --abort`, push와 Pull Request, fetch와 pull, 충돌 시나리오 다섯 가지예요.
- reset은 03에 남겨요. 바로 앞에서 만든 merge 커밋을 되돌렸다가, 남겨 둔 `docs/login-guide`로 다시 합치는 이야기라 떼어 놓을 수 없어요. 충돌 앞에 두면 잘못 합친 것을 되돌릴 줄 아는 채로 충돌을 연습해요.
- "언제 무엇으로 되돌리나" 정리 표는 180에 둬요. `merge --abort`와 push한 뒤의 revert가 같이 나와서 180까지 배워야 읽혀요.
- 지워지지 않는 브랜치(`is not fully merged`)도 180에 둬요. PR로 합치고 아직 pull하지 않은 채 지울 때도 나와서, pull을 배우는 이 강의에 맞아요.

## 이어지는 것

- 저장소는 03이 끝난 `~/hello-git`이에요. main 하나만 있고 `login.md`는 `# 로그인`, `아이디`, `비밀번호` 세 줄이에요.
- 03을 안 했으면 `~/hello-git-conflict`를 새로 만들어요. 04, 05, 07의 준비 명령이 쓰는 `hello-git-4`, `hello-git-5`, `hello-git-7`과 겹치지 않는 이름이에요.
- 그래프의 해시, 브랜치 이름, 색은 03 덱의 마지막 모습에서 이어져요. 03의 `gen_branch.py`에서 이 값을 바꾸면 180도 같이 고쳐요.
- 끝나면 `feature/login-error` 브랜치에 있어요. 04가 이 모습에서 시작해요.
- 실습 3은 `~/conflict-lab`에서 해요. 지우기, 같은 이름 새 파일처럼 `hello-git`에 남기면 다음 강의와 맞지 않는 것들이라 폴더를 따로 써요.

## 다루지 않는 것

- rebase로 합치기, squash. 08이 맡아요.
- 팀원 둘이 직접 만드는 push 거절과 충돌. 06이 맡고, 여기서는 시나리오 5와 6을 보기만 해요.
- `git revert` 실습. 126이 맡아요. 여기서는 push한 뒤에는 revert를 쓴다는 것까지만 적어요.
- `git branch -D`로 합치지 않은 브랜치 버리기.
- VS Code의 병합 화면과 GitHub의 Resolve conflicts 버튼. 노트에서 이름만 말해요.

## 근거

- 옮겨 온 터미널 출력은 git 2.43에서 실행한 것이에요. 2026-12-23에 macOS의 git 2.54로 02가 끝난 모습부터 03, 180의 README 명령을 zsh와 bash에서 처음부터 끝까지 다시 쳤고, GitHub 자리에는 같은 컴퓨터의 bare 저장소를 썼어요. 해시와 GitHub 주소, 아래 두 가지 말고는 같았어요.
- 2.54는 fetch할 때 `origin/HEAD`도 만들어서 17쪽 로그가 `(origin/main, origin/HEAD)`로 나와요. 화면은 2.43 그대로 두고 노트에 적었어요.
- `is not fully merged` 메시지도 달랐어요. 2.54에서는 끝에 마침표가 없고 안내 줄 앞에 `hint:`가 붙어서, 35쪽을 그 모습으로 고쳤어요.
