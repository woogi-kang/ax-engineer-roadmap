# 스터디 노트 레포 둘이서 만들기

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| 터미널과 Git | 기초 | 3시간 | 터미널과 Git 1~19강 |

<!-- /curriculum:top -->

> 스터디 모임이 함께 쓰는 노트 레포를 처음부터 만들어요. 터미널로 폴더를 꾸리고, 첫 커밋과 GitHub 레포를 만들고, 이슈로 일을 나눈 뒤 브랜치와 PR로 합쳐요. 같은 줄을 둘이 고쳐 충돌도 풀고, 잘못 올린 커밋을 되돌리고, 줄 하나의 이력을 따라가요. 터미널과 Git 과목에서 배운 명령을 한 레포에서 모두 다시 써요.

## 완성하면

GitHub 레포 하나에 아래 기록이 남아요.

- 합친 PR 3개, 그 PR로 닫힌 이슈 2개 이상
- 충돌을 풀고 만든 커밋 1개와 `git revert`로 만든 커밋 1개
- `git log --oneline`에 커밋 8개 이상, `README.md`에는 이 레포에서 무엇을 했는지 적은 기록

## 준비

- 짝이 있으면 둘이 kim과 lee를 나눠 맡아요. 혼자라면 컴퓨터 한 대에 `kim` 폴더와 `lee` 폴더를 만들고, 각 폴더에 레포를 따로 clone해서 두 사람처럼 번갈아 일해요.
- 혼자 할 때는 내 PR을 내가 승인할 수 없어요. main 보호 규칙의 승인 수는 켜지 않고, 리뷰는 줄 댓글(`gh pr review --comment`)로 남겨요.
- git과 gh가 설치돼 있고 `gh auth login`을 마쳤어야 해요. pull 설정은 `git config --global pull.rebase false` 하나예요.
- 시작 파일은 없어요. 빈 폴더에서 시작해요.

## 단계

### 1. 터미널로 노트 폴더를 꾸려요

`study-notes` 폴더 안에 `python`, `git` 폴더를 만들고, 각 폴더에 빈 노트 파일을 하나씩 만들어요. 일부러 엉뚱한 폴더에 파일을 하나 만든 뒤 `mv`로 옮기고, 필요 없는 파일은 `rm`으로 지워요. `pwd`와 `ls`로 그때마다 위치를 확인해요.

<details><summary>힌트</summary>

`git`은 빈 폴더를 기록하지 않아요. 폴더마다 파일이 하나는 있어야 GitHub에 올라가요.

</details>

다시 볼 강의: [터미널 기본 명령어](../../01-linux-terminal)

### 2. 첫 커밋 전에 레포 규칙부터 맞춰요

- `git init` 뒤 첫 커밋에 `README.md`, `.gitignore`, `.env.example`을 같이 넣어요. `.gitignore`에는 `.env`를 적어요.
- `gh repo create study-notes --public --source=. --remote=origin`으로 레포를 만들고 `git push origin main`으로 올려요.
- GitHub의 Settings › Branches에서 main 보호 규칙을 만들어 main이 PR로만 바뀌게 해요.

<details><summary>힌트</summary>

무료 플랜에서는 공개 레포만 main 보호 규칙이 돼요. `gh repo create`에 `--push`는 붙이지 않고 push는 따로 쳐요.

</details>

다시 볼 강의: [Git 시작하기](../../02-git-basics), [GitHub CLI 사용하기](../../11-gh-cli), [팀 저장소 처음 설정하기](../../121-team-repo-setup)

### 3. 할 일을 이슈로 나눠요

`gh issue create`로 이슈 3개를 만들어요. 예를 들어 "파이썬 노트 첫 장 쓰기", "Git 노트 첫 장 쓰기", "모임 규칙 적기"처럼요. 담당자를 kim과 lee에게 나눠 붙여요(혼자라면 모두 나에게).

다시 볼 강의: [이슈로 업무 나누기](../../123-issue-planning)

### 4. 브랜치에서 일하고 PR로 합쳐요

- kim 폴더와 lee 폴더에 각각 레포를 clone해요.
- 이슈마다 이름표(브랜치)를 만들어 노트를 쓰고, `git diff`로 바뀐 내용을 본 뒤 커밋해요.
- `git push origin 이름표`로 올리고, 본문에 `Closes #번호`를 적어 PR을 열어요.
- 다른 사람 역할로 줄 댓글을 남기고, 고친 뒤 `gh pr merge 번호 --merge`로 합쳐요. 이슈가 저절로 닫혔는지 `gh issue list --state closed`로 봐요.

<details><summary>힌트</summary>

`Closes #번호`는 PR이 main으로 갈 때만 이슈를 닫아요. 합친 뒤에는 각 폴더에서 `git pull origin main`으로 최신을 받아요.

</details>

다시 볼 강의: [브랜치 만들고 합치기](../../03-git-branch), [변경 내용 비교하기](../../04-git-diff), [코드 리뷰와 PR 병합](../../122-pr-review)

### 5. 같은 줄을 둘이 고쳐 충돌을 풀어요

kim과 lee가 `README.md`의 같은 줄에 모임 시간을 서로 다르게 적어요. 먼저 올린 사람 다음에 pull한 사람에게 충돌이 나요. 둘이 정한 시간 한 줄만 남기고 표시(`<<<<<<<`, `=======`, `>>>>>>>`)를 모두 지운 뒤 커밋해요.

이 단계는 main 보호 규칙 때문에 브랜치에서 해요. 같은 브랜치를 두 폴더에서 고치거나, 두 PR 중 뒤에 합치는 쪽에서 `git pull origin main`을 쳐서 충돌을 만나요.

<details><summary>힌트</summary>

충돌 표시 위쪽(`HEAD`)은 내 것, 아래쪽은 받아 온 것이에요. 고친 파일을 `git add`한 뒤 `git commit -m`으로 마무리해요.

</details>

다시 볼 강의: [함께 작업하고 충돌 해결하기](../../06-team-repo), [pull 후 실행 오류 해결하기](../../124-after-pull)

### 6. 잘못 올린 커밋을 되돌리고 이력을 따라가요

- 모임 장소를 틀리게 적어 올린 커밋을 `git revert --no-edit 해시`로 되돌려요. 이미 올린 커밋이라 reset과 `--force`는 쓰지 않아요. main이 보호돼 있으니 되돌리는 커밋도 이름표에서 만들어 PR로 합쳐요.
- `git blame README.md`로 모임 시간 줄을 누가 어느 커밋에서 적었는지 찾고, 그 커밋이 들어간 PR까지 따라가요.
- 마지막으로 `README.md`에 이 레포에서 한 일을 짧게 적어 PR로 합쳐요.

다시 볼 강의: [푸시한 커밋 되돌리기](../../126-undo-after-push), [변경 이력 추적하기](../../127-history-search)

## 마무리 체크리스트

- [ ] 첫 커밋에 `.gitignore`와 `.env.example`이 들어 있어요
- [ ] main에 바로 push하면 거절되고, PR로만 합쳐져요
- [ ] 합친 PR 3개와 그 PR로 닫힌 이슈가 있어요
- [ ] 충돌을 풀고 만든 커밋과 revert 커밋이 `git log --oneline`에 보여요
- [ ] `git push -u`, `--force`, `git commit -am`을 쓰지 않았어요

## 더 해 보기

- 짝과 Windows와 Mac을 섞어 쓴다면 줄 끝 문자와 파일 이름 대소문자 설정을 맞춰 보세요. ([Windows·Mac 혼합 팀 설정](../../128-mixed-os-team))
- 아직 push하지 않은 연습 브랜치에서 rebase로 커밋을 정리해 보고, merge로 합친 결과와 나란히 비교해 보세요. ([merge와 rebase 비교](../../08-git-merge-ways))
- 작업 중에 급한 일이 생긴 장면을 만들어 `git stash`로 잠깐 치워 두고 돌아와 보세요. ([변경 취소와 임시 저장](../../07-git-restore-stash))

## 예시 답안

5단계와 6단계를 실제 git으로 실행한 기록이에요. 커밋 해시와 시간은 사람마다 달라요.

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

`git blame`은 모임 시간 줄을 lee가 `8e2340ba` 커밋에서 적었다고 알려 줘요. 충돌을 푼 커밋은 내용을 새로 만들지 않고 lee의 줄을 고른 것이라 blame에는 나오지 않아요.

```text
$ git blame README.md
^7287cbb (kim 2026-12-20 10:00:00 +0900 1) # 스터디 노트
8e2340ba (lee 2026-12-20 10:00:00 +0900 2) 매주 수요일 저녁 7시에 모여요
```

GitHub 쪽(레포 만들기, PR, 이슈) 출력은 [GitHub CLI 사용하기](../../11-gh-cli)와 [코드 리뷰와 PR 병합](../../122-pr-review)의 실습 화면과 같아요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
