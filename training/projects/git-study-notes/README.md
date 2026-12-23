# 스터디 노트 레포 둘이서 만들기

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| 터미널과 Git | 기초 | 3시간 | 터미널과 Git 1~20강 |

<!-- /curriculum:top -->

> 스터디 모임이 함께 쓰는 노트 레포를 처음부터 만들어요. 터미널로 폴더를 꾸리고, 첫 커밋과 GitHub 레포를 만들고, 이슈로 일을 나눈 뒤 브랜치와 PR로 합쳐요. 같은 줄을 둘이 고쳐 충돌도 풀고, 잘못 올린 커밋을 되돌리고, 줄 하나의 이력을 따라가요. 터미널과 Git 과목에서 배운 명령을 한 레포에서 모두 다시 써요.

## 완성하면

kim과 lee가 같은 GitHub 레포를 각자 clone해서, 이슈마다 이름표(브랜치)에서 일하고 PR로 main에 합쳐요. main은 보호 규칙을 켜 두어서 레포 주인도 PR로만 바꿔요.

![브랜치 흐름: main 선에서 이름표 여러 개가 갈라졌다가 PR로 합쳐지고, 네 번째 합치기에서 충돌, 끝 쪽에 revert 커밋](./img/git-study-notes-branch-flow.png)

**기대 결과**
- `gh pr list --state merged`에 합친 PR이 3개 이상 있어요. 단계대로 하면 7개예요(노트 2, 모임 시간 2, 장소, 되돌리기, 기록).
- `gh issue list --state closed`에 PR로 닫힌 이슈가 3개 있어요.
- `git log --oneline`에 커밋이 8개 이상이고, 그중 `fix: 모임 시간 충돌 해결`과 `Revert "docs: 모임 장소 적기"`가 있어요.
- GitHub 레포의 Settings › Branches에 `main` 보호 규칙이 있고, main에 바로 push하면 `GH006`이 들어간 오류로 거절돼요.
- `git blame README.md`가 모임 시간 줄을 처음 적은 커밋을 보여 줘요.

**결과물**

| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `README.md` | 레포 맨 위 | 제목, 모임 시간 한 줄, 이 레포에서 한 일 기록 |
| `.gitignore` | 레포 맨 위 | `.env` 한 줄 |
| `.env.example` | 레포 맨 위 | 값 없이 설명 주석만 |
| `python/note.md` | `python/` | 파이썬 노트 첫 장 |
| `git/note.md` | `git/` | Git 노트 첫 장 |
| GitHub 레포 `study-notes` | 내 GitHub 계정 | 공개 레포, main 보호 규칙, 이슈 3개, 합친 PR |

## 준비

- 도구: git과 gh를 써요. `git --version`과 `gh --version`이 버전 번호를 찍고, `gh auth status`에 내 GitHub 아이디가 보이면 돼요. 아니면 `gh auth login`부터 해요.
- 설정: `git config --global pull.rebase false`와 `git config --global init.defaultBranch main`을 해 둬요. 뒤의 것은 [Git 시작하기](../../02-git-basics)에서 이미 했다면 건너뛰어요.
- 사람: 짝이 있으면 둘이 kim과 lee를 나눠 맡아요. 1단계와 2단계는 kim의 컴퓨터에서 하고, lee는 2단계 끝에서 초대를 받아요. 혼자라면 4단계에서 컴퓨터 한 대에 `kim` 폴더와 `lee` 폴더를 만들고, 각 폴더에 레포를 따로 clone해서 두 사람처럼 번갈아 일해요. 같은 레포를 두 사람이 각자 받은 상황을 흉내 내는 거예요.
- 혼자 할 때는 내 PR을 내가 승인할 수 없어요. main 보호 규칙의 승인 수는 켜지 않고, 리뷰는 의견 댓글(`gh pr review 번호 --comment -b "..."`)로 남겨요.
- 시작 파일은 없어요. 빈 폴더에서 시작해요.

![두 폴더 구조: GitHub 레포 study-notes 하나를 kim 폴더와 lee 폴더가 각각 clone해서 push와 pull을 주고받는 모습](./img/git-study-notes-two-folders.png)

## 단계

### 1. 터미널로 노트 폴더를 꾸려요

**목표**: `study-notes` 폴더 안에 노트 폴더 두 개와 노트 파일 두 개가 제자리에 있어요.

**할 일**
1. `mkdir study-notes`로 폴더를 만들고 `cd study-notes`로 들어가요.
2. `mkdir python git`으로 노트 폴더 두 개를 만들어요.
3. `touch git/note.md`로 Git 노트 파일을 만들어요.
4. 파이썬 노트를 일부러 엉뚱한 곳에 만들어요. `touch git/python.md`예요.
5. `mv git/python.md python/note.md`로 제자리에 옮기면서 이름도 바꿔요.
6. 연습용 파일 `touch memo.txt`를 만들고 `rm memo.txt`로 지워요.
7. 명령을 칠 때마다 `pwd`와 `ls`로 위치와 파일을 확인해요.

**꼭 지킬 것**
- 노트 파일 이름은 두 폴더 모두 `note.md`예요. 4단계에서 이 이름으로 PR을 열어요.

**완료 기준**
- `study-notes`에서 `ls`를 치면 `git`과 `python` 두 폴더만 보여요. `memo.txt`는 없어요.
- `ls python git`을 치면 두 폴더에 `note.md`가 하나씩 있고, `git` 폴더에 `python.md`는 남아 있지 않아요.

<details><summary>힌트</summary>

`git`은 빈 폴더를 기록하지 않아요. 폴더마다 파일이 하나는 있어야 GitHub에 올라가요.

</details>

다시 볼 강의: [터미널 기본 명령어](../../01-linux-terminal)

### 2. 첫 커밋 전에 레포 규칙부터 맞춰요

**목표**: 설정 파일이 든 첫 커밋이 GitHub에 올라가고, 레포 주인도 main에 바로 push할 수 없어요.

**할 일**
1. `study-notes`에 `README.md`를 만들고 첫 줄에 `# 스터디 노트`를 적고 줄 끝에서 Enter를 한 번 쳐요.
2. `.gitignore`를 만들고 `.env` 한 줄을 적어요.
3. `.env.example`을 만들고 `# 이름만 적고 값은 비워 둬요` 한 줄을 적어요. 이 레포는 아직 비밀 값이 없어서 이름도 없어요.
4. `git init` 뒤 다섯 파일을 `git add`하고 `git commit -m "chore: 첫 설정 파일 추가"`로 첫 커밋을 만들어요.
5. `gh repo create study-notes --public --source=. --remote=origin`으로 레포를 만들어요.
6. `git push origin main`으로 올려요.
7. GitHub 레포의 Settings › Branches › Add classic branch protection rule에서 Branch name pattern에 `main`을 적어요. Require a pull request before merging과 Do not allow bypassing the above settings를 켜고 저장해요.
8. 규칙이 정말 막는지 봐요. `python/note.md`에 아무 말이나 한 줄 적고 `git add python/note.md`, `git commit -m "docs: 보호 규칙 확인"`으로 커밋한 뒤 `git push origin main`을 쳐요. 거절되면 `git status`가 `working tree clean`인 것을 보고 `git reset --hard HEAD~1`로 이 연습 커밋을 지워요. 커밋하지 않은 변경이 있으면 함께 지워져요.
9. 짝이 있으면 kim이 Settings › Collaborators › Add people로 lee를 초대해요. lee는 메일이나 `github.com/아이디/study-notes/invitations`에서 Accept invitation을 눌러요. `아이디`는 kim의 GitHub 아이디예요. 혼자라면 건너뛰어요.

**꼭 지킬 것**
- 첫 커밋에 `.gitignore`와 `.env.example`이 같이 들어가요.
- Do not allow bypassing the above settings를 빠뜨리지 않아요. 보호 규칙은 기본으로 레포 주인에게 걸리지 않아서, 이 칸이 꺼져 있으면 주인의 push는 그대로 올라가요.
- 혼자 할 때는 Require approvals를 꺼요. 내 PR은 내가 승인할 수 없어서, 켜 두면 합치지 못해요. 짝이 있어서 켰다면 1로 두고, 4~6단계에서 PR마다 합치기 전에 상대가 `gh pr review 번호 --approve`를 쳐요.
- `gh repo create`에 `--push`는 붙이지 않고, push는 따로 쳐요. `git push -u`도 쓰지 않아요.

**완료 기준**
- 첫 커밋 출력이 `[main (root-commit) 해시] chore: 첫 설정 파일 추가`로 시작하고 `5 files changed`예요.
- GitHub 레포의 Settings › Branches에 `main` 규칙이 하나 보여요.
- 8번의 `git push origin main`이 `GH006`이 들어간 오류로 거절돼요.
- 8번을 마친 뒤 `git log --oneline`이 `chore: 첫 설정 파일 추가` 한 줄이에요.
- 짝이 있으면 lee가 초대를 수락했어요. 수락해야 3단계에서 담당자로 고르고, 4단계에서 push할 수 있어요.

<details><summary>힌트</summary>

무료 플랜에서는 공개 레포만 main 보호 규칙이 돼요. `gh repo create`에 `--push`는 붙이지 않고 push는 따로 쳐요.

8번의 push가 거절되지 않고 올라갔다면 Do not allow bypassing the above settings가 꺼져 있는 거예요. 규칙을 고쳐 저장하고 8번을 다시 해요. 먼저 올라간 한 줄은 4단계에서 노트를 쓸 때 지워요.

</details>

다시 볼 강의: [Git 시작하기](../../02-git-basics), [함께 작업하고 충돌 해결하기](../../06-team-repo), [GitHub CLI 사용하기](../../11-gh-cli), [팀 저장소 처음 설정하기](../../121-team-repo-setup)

### 3. 할 일을 이슈로 나눠요

**목표**: 이 프로젝트에서 할 일 세 가지가 담당자가 붙은 이슈로 GitHub에 있어요.

**할 일**
1. `gh issue create`로 이슈 3개를 만들어요. 제목은 아래 셋이에요.
   - `파이썬 노트 첫 장 쓰기` (담당 kim)
   - `Git 노트 첫 장 쓰기` (담당 lee)
   - `모임 규칙 적기` (담당 lee)
2. 담당자는 `--assignee 아이디`로 붙여요. 혼자라면 모두 `--assignee @me`예요.
3. 본문은 `--body`로 한 줄 적어요. 내용은 자유예요.

**완료 기준**
- `gh issue list`에 열린 이슈가 3개 보여요. 번호는 #1, #2, #3이에요(레포에 이슈나 PR을 먼저 만들지 않았다면).
- `gh issue list --assignee @me`에 내가 맡은 이슈가 보여요. 혼자라면 3개 모두예요.

다시 볼 강의: [이슈로 업무 나누기](../../123-issue-planning)

### 4. 브랜치에서 일하고 PR로 합쳐요

**목표**: 노트 이슈 두 개가 각자의 이름표에서 쓴 PR로 합쳐지고, 이슈가 저절로 닫혀요.

**할 일**
1. `cd ..`로 `study-notes` 밖으로 나와 `mkdir kim lee`로 폴더 두 개를 만들어요. 짝이 있으면 각자 자기 이름의 폴더만 만들어요. 1단계에서 만든 `study-notes` 폴더는 이제 쓰지 않아요.
2. `kim` 폴더와 `lee` 폴더에서 각각 `gh repo clone 아이디/study-notes`로 레포를 받아요. `아이디`는 레포를 만든 사람(kim)의 아이디예요.
3. 혼자라면 `lee/study-notes`에서 `git config user.name lee`를 쳐요. 이 폴더에서 만든 커밋에만 lee라는 이름이 붙어서, 6단계에서 누가 쓴 줄인지 구별돼요.
4. kim 폴더의 `study-notes`에서 `git checkout -b docs/python-note`로 이름표를 만들어요.
5. `python/note.md`에 노트를 쓰고, `git diff`로 바뀐 내용을 본 뒤 `git add python/note.md`, `git commit -m "docs: 파이썬 노트 첫 장"`으로 커밋해요.
6. `git push origin docs/python-note`로 올리고, `gh pr create`로 PR을 열어요. 본문에 `Closes #1`을 적어요.
7. lee 폴더에서 같은 순서로 `docs/git-note` 이름표에 `git/note.md`를 쓰고, 본문에 `Closes #2`를 적어 PR을 열어요.
8. 상대 역할로 PR마다 `gh pr review 번호 --comment -b "..."`로 의견을 남기고, 고칠 곳이 있으면 같은 이름표에서 고쳐 다시 push해요.
9. `gh pr merge 번호 --merge`로 두 PR을 합쳐요.
10. 두 폴더 모두 `git checkout main` 뒤 `git pull origin main`으로 최신을 받아요.

**꼭 지킬 것**
- 이름표 이름은 `docs/짧은-이름` 모양이에요. 이 단계는 `docs/python-note`, `docs/git-note`예요. 4~6단계의 흐름은 완성하면의 브랜치 그림을 봐요.
- PR 본문에 `Closes #번호`를 적어요. 노트 내용은 마음대로 써도 돼요.
- 커밋은 `git add 파일` 뒤 `git commit -m`으로 해요. `git commit -am`은 쓰지 않아요.

**완료 기준**
- `gh pr list --state merged`에 PR 2개가 보여요.
- `gh issue list --state closed`에 #1과 #2가 보이고, `gh issue list`에는 #3만 남아요.
- 두 폴더에서 `cat python/note.md git/note.md`를 치면 kim과 lee가 쓴 노트가 모두 나와요.

<details><summary>힌트</summary>

`Closes #번호`는 PR이 main으로 갈 때만 이슈를 닫아요. 합친 뒤에는 각 폴더에서 `git pull origin main`으로 최신을 받아요.

</details>

다시 볼 강의: [브랜치 만들고 합치기](../../03-git-branch), [충돌 풀고 Pull Request로 합치기](../../188-git-conflicts), [변경 내용 비교하기](../../04-git-diff), [코드 리뷰와 PR 병합](../../122-pr-review)

### 5. 같은 줄을 둘이 고쳐 충돌을 풀어요

**목표**: 같은 줄을 다르게 고친 두 PR 중 뒤에 합치는 쪽에서 충돌을 풀고, 모임 시간 한 줄만 남겨 합쳐요.

**할 일**
1. 두 폴더 모두 main에서 `git pull origin main`으로 최신을 받은 뒤 이름표를 만들어요. kim은 `docs/meeting-time-kim`, lee는 `docs/meeting-time-lee`예요.
2. kim은 `README.md` 둘째 줄에 `매주 화요일 저녁 8시에 모여요`를 적고 줄 끝에서 Enter를 한 번 친 뒤 저장해요. `docs: 모이는 시간 적기`로 커밋해 push하고 PR을 열어요.
3. lee는 같은 둘째 줄에 `매주 수요일 저녁 7시에 모여요`를 적고, 역시 Enter를 한 번 친 뒤 저장해요. `docs: 모임 시간 추가`로 커밋해 push하고 PR을 열어요. 본문에 `Closes #3`을 적어요.
4. kim의 PR을 먼저 `gh pr merge 번호 --merge`로 합쳐요.
5. lee 폴더에서 `docs/meeting-time-lee` 이름표에 있는 채로 `git pull origin main`을 쳐요. 충돌이 나요.
6. `README.md`를 열어 두 시간 가운데 한 줄만 남기고 충돌 표시 세 줄을 모두 지워요.
7. `git add README.md` 뒤 `git commit -m "fix: 모임 시간 충돌 해결"`로 마무리해요.
8. `git push origin docs/meeting-time-lee`로 올리고 lee의 PR을 합쳐요.

**꼭 지킬 것**
- 충돌은 main이 아니라 lee의 이름표에서 풀어요. main은 보호돼 있어서 바로 push할 수 없어요.
- 충돌 표시 `<<<<<<<`, `=======`, `>>>>>>>`가 한 줄도 남으면 안 돼요.
- 남기는 줄은 글자를 고치지 않아요. 새 시간으로 바꿔 적으면 그 줄은 충돌을 푼 커밋이 쓴 줄이 돼서, 6단계에서 처음 쓴 커밋을 찾을 수 없어요.
- `README.md`의 마지막 줄은 늘 Enter로 끝내요. 줄바꿈이 없으면 다음 줄을 더하는 커밋이 앞줄까지 바꾼 것으로 기록돼서, 6단계의 `git blame`이 다른 커밋을 가리켜요. `git diff`에 `\ No newline at end of file`이 보이면 Enter를 치고 다시 저장해요.

**완료 기준**
- `git pull` 출력에 `CONFLICT (content): Merge conflict in README.md`가 나와요(아래 예시 답안).
- 고친 뒤 `cat README.md`가 `# 스터디 노트`와 모임 시간 한 줄, 두 줄이에요.
- `git log --oneline` 맨 위가 `fix: 모임 시간 충돌 해결`이에요.
- 두 PR이 모두 합쳐지고 `gh issue list --state closed`에 #3까지 3개가 보여요.

![충돌 표시 읽기: HEAD 위쪽은 내 것, 가운데 줄 아래는 받아 온 것, 표시 세 줄은 지울 줄](./img/git-study-notes-conflict.png)

<details><summary>힌트</summary>

충돌 표시 위쪽(`HEAD`)은 내 것, 아래쪽은 받아 온 것이에요. 고친 파일을 `git add`한 뒤 `git commit -m`으로 마무리해요.

</details>

다시 볼 강의: [함께 작업하고 충돌 해결하기](../../06-team-repo), [pull 후 실행 오류 해결하기](../../124-after-pull)

### 6. 잘못 올린 커밋을 되돌리고 이력을 따라가요

**목표**: 이미 합친 실수 커밋을 기록을 지우지 않고 되돌리고, 모임 시간 줄을 누가 어느 PR에서 적었는지 찾아요.

**할 일**
1. 두 폴더 가운데 하나를 골라 `git checkout main`, `git pull origin main`을 쳐요. 5단계가 끝난 폴더는 아직 자기 이름표에 있어서, 그대로 이름표를 만들면 옛 `README.md`에서 시작해 PR이 다시 충돌할 수 있어요.
2. `git checkout -b docs/meeting-place`로 이름표를 만들어요. `README.md` 맨 아래에 모임 장소 한 줄을 틀리게 적고 Enter를 친 뒤 저장해요. `docs: 모임 장소 적기`로 커밋해 PR로 합쳐요. 장소 내용은 자유예요.
3. main으로 돌아와 `git pull origin main`을 치고, `git log --oneline`에서 `docs: 모임 장소 적기` 커밋의 해시를 찾아요.
4. `git checkout -b fix/revert-place`로 되돌리기용 이름표를 만들어요.
5. `git revert --no-edit 해시`로 되돌리는 커밋을 만들어요.
6. `git push origin fix/revert-place`로 올리고 PR로 합쳐요.
7. main으로 돌아와 `git pull origin main` 뒤 `git blame README.md`로 모임 시간 줄을 적은 사람과 커밋 해시를 찾아요.
8. `git log --oneline`에서 그 커밋이 들어온 PR 번호를 찾아요. `Merge pull request #번호` 줄 끝에는 합친 이름표가 적혀 있어요. 바로 위 줄이 다른 PR일 수 있으니, 그 커밋을 만든 이름표가 적힌 줄을 골라요.
9. 마지막으로 main에서 `docs/record` 이름표를 만들고, `README.md`에 이 레포에서 한 일을 세 줄 이상 적어 PR로 합쳐요.

**꼭 지킬 것**
- 이미 push한 커밋이라 `git reset`과 `--force`는 쓰지 않아요.
- 되돌리는 커밋도 main이 아니라 이름표에서 만들어 PR로 합쳐요.

**완료 기준**
- `git revert` 출력 첫 줄의 대괄호 안이 `main`이 아니라 `fix/revert-place`예요(아래 예시 답안).
- `git log --oneline`에 `Revert "docs: 모임 장소 적기"`가 있고, `README.md`에 장소 줄이 없어요.
- `git blame README.md`의 모임 시간 줄에 충돌을 푼 커밋이 아니라 그 줄을 처음 쓴 커밋(예시에서는 lee의 커밋)이 붙어 있어요.
- 찾은 PR은 lee의 시간을 남겼으면 `docs/meeting-time-lee`를 합친 #7, kim의 시간을 남겼으면 `docs/meeting-time-kim`을 합친 #6이에요(이슈나 PR을 더 만들지 않았다면).
- `gh pr list --state merged`에 PR이 7개예요.

<details><summary>힌트</summary>

`git log --oneline`은 늦게 만든 커밋부터 보여 줘요. lee가 커밋한 뒤에 kim의 PR을 먼저 합쳤으니, lee의 커밋 바로 위에는 kim의 PR을 합친 줄이 와요. 맞게 골랐는지 보려면 `gh pr list --search 해시 --state merged`를 쳐요. 해시는 7자리 이상 적어요.

</details>

다시 볼 강의: [푸시한 커밋 되돌리기](../../126-undo-after-push), [변경 이력 추적하기](../../127-history-search)

## 마무리 체크리스트

- [ ] 첫 커밋에 `.gitignore`와 `.env.example`이 들어 있어요
- [ ] main에 바로 push해 보니 `GH006` 오류로 거절됐고, PR로만 합쳤어요
- [ ] 합친 PR이 3개 이상이고, 그 PR로 닫힌 이슈가 3개예요
- [ ] 충돌을 풀고 만든 커밋과 revert 커밋이 `git log --oneline`에 보여요
- [ ] `git blame README.md`로 모임 시간 줄을 적은 커밋을 찾고, 그 커밋을 만든 이름표의 PR 번호를 찾았어요
- [ ] `git push -u`, `--force`, `git commit -am`을 쓰지 않았어요

## 더 해 보기

- 짝과 Windows와 Mac을 섞어 쓴다면 줄 끝 문자와 파일 이름 대소문자 설정을 맞춰 보세요. ([Windows·Mac 혼합 팀 설정](../../128-mixed-os-team))
- 아직 push하지 않은 연습 브랜치에서 rebase로 커밋을 정리해 보고, merge로 합친 결과와 나란히 비교해 보세요. ([merge와 rebase 비교](../../08-git-merge-ways))
- 작업 중에 급한 일이 생긴 장면을 만들어 `git stash`로 잠깐 치워 두고 돌아와 보세요. ([변경 취소와 임시 저장](../../07-git-restore-stash))

## 예시 답안

5단계와 6단계를 실제 git으로 실행한 기록이에요. 커밋 해시와 시간은 사람마다 달라요. 충돌과 revert 출력 모양을 보려고 보호 규칙이 없는 연습용 로컬 레포의 main에서 바로 친 기록이라, 이름표와 PR을 합친 커밋(`Merge pull request ...`)은 보이지 않아요. 노트 커밋도 빠져 있어서 `git log --oneline`은 여섯 줄만 보여요. 실제 레포에서는 이 명령들을 이름표 위에서 쳐요.

lee 폴더에서 pull했더니 충돌이 났어요.

```text
$ git pull origin main
Auto-merging README.md
CONFLICT (content): Merge conflict in README.md
Automatic merge failed; fix conflicts and then commit the result.
```

```text
$ cat README.md
# 스터디 노트
<<<<<<< HEAD
매주 수요일 저녁 7시에 모여요
=======
매주 화요일 저녁 8시에 모여요
>>>>>>> 5bf46e6cdf7663decb8d2b4743b81c533bdad918
```

수요일 줄만 남기고 표시를 지운 뒤 `git add README.md`, `git commit -m "fix: 모임 시간 충돌 해결"`로 마무리했어요. 그다음 장소를 잘못 적은 커밋을 되돌렸어요.

```text
$ git revert --no-edit HEAD
[main b0db2b8] Revert "docs: 모임 장소 적기"
 Date: Sun Dec 20 11:30:00 2026 +0900
 1 file changed, 1 deletion(-)
```

```text
$ git log --oneline
b0db2b8 Revert "docs: 모임 장소 적기"
ad9abd4 docs: 모임 장소 적기
c045576 fix: 모임 시간 충돌 해결
8e2340b docs: 모임 시간 추가
5bf46e6 docs: 모이는 시간 적기
7287cbb chore: 첫 설정 파일 추가
```

6단계처럼 이름표를 만들고 되돌리면 첫 줄의 대괄호 안에 이름표 이름이 찍혀요. 다른 연습 레포에서 친 기록이라 해시가 위와 달라요.

```text
$ git checkout -b fix/revert-place
Switched to a new branch 'fix/revert-place'
$ git revert --no-edit 4a89e81
[fix/revert-place d45ba98] Revert "docs: 모임 장소 적기"
 Date: Mon Dec 21 14:54:10 2026 +0900
 1 file changed, 1 deletion(-)
```

`git blame`은 모임 시간 줄을 lee가 `8e2340ba` 커밋에서 적었다고 알려 줘요. 충돌을 푼 커밋은 내용을 새로 만들지 않고 lee의 줄을 고른 것이라 blame에는 나오지 않아요.

```text
$ git blame README.md
^7287cbb (kim 2026-12-20 10:00:00 +0900 1) # 스터디 노트
8e2340ba (lee 2026-12-20 10:00:00 +0900 2) 매주 수요일 저녁 7시에 모여요
```

6단계의 PR 번호는 1단계부터 이름표마다 따로 합친 연습 레포에서 찾아봤어요. GitHub 대신 내 컴퓨터의 레포에 올리고, 합치는 커밋의 메시지는 GitHub가 적는 모양으로 직접 적었어요.

```text
$ git blame README.md
^7ba3758 (kim 2026-12-22 22:23:17 +0900 1) # 스터디 노트
869bb555 (lee 2026-12-22 22:23:28 +0900 2) 매주 수요일 저녁 7시에 모여요
```

`git log --oneline`에서 이 커밋이 있는 다섯 줄이에요.

```text
a01fe6b Merge pull request #7 from kim/docs/meeting-time-lee
46dd145 fix: 모임 시간 충돌 해결
2c966a4 Merge pull request #6 from kim/docs/meeting-time-kim
869bb55 docs: 모임 시간 추가
52d10bb docs: 모이는 시간 적기
```

`869bb55` 바로 위 줄은 #6이지만, 끝에 적힌 이름표가 `docs/meeting-time-kim`이에요. lee의 커밋은 `docs/meeting-time-lee`에서 만들었으니 답은 #7이에요. 이름표 앞의 `kim`은 PR을 연 사람이 아니라 레포 주인이에요.

GitHub 쪽(레포 만들기, 보호 규칙의 거절, PR, 이슈)은 이 연습 레포로 볼 수 없어요. 보호 규칙이 push를 거절하는 화면은 [팀 저장소 처음 설정하기](../../121-team-repo-setup)의 GitHub 설정 파트에 있어요. 그 레포는 승인 수를 1로 둬서 둘째 줄은 내 화면과 다를 수 있어요. 나머지 출력은 [GitHub CLI 사용하기](../../11-gh-cli)와 [코드 리뷰와 PR 병합](../../122-pr-review)의 실습 화면과 같아요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
