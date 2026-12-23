# 터미널과 Git 1강 · 터미널 기본 명령어

> 명령을 칠 때마다 폴더 지도가 어떻게 바뀌는지 보며 터미널을 익혀요. 홈 폴더에 `practice` 폴더를 만들고, 그 안에서 파일을 만들고 옮기고 지우는 데까지 이어서 해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/01-linux-terminal/linux-terminal-slides.html) · [PDF 받기](https://axroadmap.com/decks/01-linux-terminal/linux-terminal-slides.pdf) | 없음 | [터미널과 Git 2강 · Git 시작하기](../02-git-basics) |

<!-- /curriculum:top -->

## 학습 목표

이 챕터를 마치면 다음을 할 수 있어요.

- `pwd`, `ls`, `cd`로 지금 위치를 확인하고 폴더 사이를 옮겨 다녀요.
- 절대 경로와 상대 경로를 구분하고 `.`, `..`, `~`, `/`를 써요.
- `mkdir`, `touch`, `echo`, `mv`, `cp`, `rm`으로 파일과 폴더를 관리해요.
- 마크다운(`.md`) 파일을 만들고 기본 기호를 써요.
- 자주 나는 에러 메시지를 읽고 스스로 고쳐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 1. 개념 잡기 | 3–5 | 터미널, 프롬프트, 폴더 트리 |
| 2. 둘러보기 | 6–9 | `pwd` `ls` `mkdir` `cd` |
| 3. 파일 만들기 | 10–13 | `touch` `echo` `cat`, 마크다운 |
| 4. 경로 | 14–19 | 절대 경로와 상대 경로, `cd ..`, `cd ~` |
| 5. 옮기고 지우기 | 20–27 | `mv` `cp` `rm` `rm -r` `rm -rf` |
| 6. 더 편하게 | 28–30 | `ls -a` `ls -al`, Tab, 위 화살표, Ctrl + C, `clear` |
| 7. 문제 해결 | 31–33 | 자주 보는 에러 3가지 |
| 요약 | 34 | 한 장 요약 |

## 시작하기 전에

설치가 처음이면 번외 [개발 환경 한 번에 준비하기](../extras/dev-setup)를 먼저 봐요. 첫날에 무엇까지 깔면 되는지 점검 스크립트로 알려 줘요.

| 운영체제 | 여는 프로그램 | 홈 폴더 경로 |
| --- | --- | --- |
| macOS | 터미널 앱 | `/Users/내이름` |
| Windows | Git Bash (Git을 설치하면 같이 깔려요) | `/c/Users/내이름` |
| Linux | 터미널 | `/home/내이름` |

슬라이드는 Linux 기준이라 홈 폴더가 `/home/kim`으로 나와요. 명령은 세 운영체제에서 똑같이 동작해요.

### Git 설치하기

Windows는 Git을 설치해야 Git Bash를 쓸 수 있어요. Mac과 Linux도 28쪽에서 `git init`을 치니 지금 같이 준비해요.

| 운영체제 | 설치 |
| --- | --- |
| Windows | [Git for Windows](https://git-scm.com/install/windows)에서 설치 파일을 받아 실행해요. 설치 화면은 기본값 그대로 두고 `Next`를 눌러요. 끝나면 시작 메뉴에서 `Git Bash`를 찾아 열어요 |
| macOS | 터미널에서 아래 `git --version`을 쳐요. Git이 없으면 설치할지 묻는 창이 떠요. 설치를 누르고 끝날 때까지 기다려요 |
| Linux | Ubuntu는 `sudo apt install git`, Fedora는 `sudo dnf install git`을 쳐요 |

설치가 끝나면 터미널을 새로 열고 확인해요. `git version`으로 시작하는 줄이 나오면 준비됐어요.

```bash
git --version
```

설치 방법은 [Git 공식 안내](https://git-scm.com/install/)에서 확인했어요(2026-12-22).

### 맥에서 다르게 보이는 문장

맥 터미널은 bash 대신 zsh를 써서 오류 문장의 순서와 글자가 조금 달라요. 뜻은 같아요. Git Bash는 슬라이드와 같은 bash예요.

| 이렇게 쳤을 때 | 슬라이드(bash) | 맥(zsh) |
| --- | --- | --- |
| `sl` | `bash: sl: command not found` | `zsh: command not found: sl` |
| `cd notse` | `bash: cd: notse: No such file or directory` | `cd: no such file or directory: notse` |
| `rm notes`(폴더) | `rm: cannot remove 'notes': Is a directory` | `rm: notes: is a directory` |

28쪽 `git init`은 `hint:`로 시작하는 줄이 먼저 여러 줄 나올 수 있어요. 기본 브랜치 이름을 정하라는 안내이고 폴더는 잘 만들어졌어요. 2강의 첫 설정을 마치면 나오지 않아요.

## 핵심 개념

### 경로 기호

| 기호 | 뜻 |
| :---: | --- |
| `.` | 지금 폴더 |
| `..` | 한 칸 위 폴더 |
| `~` | 내 홈 폴더 |
| `/` | 맨 위 폴더 (루트) |

`/`로 시작하는 경로는 절대 경로라서 어디서 쳐도 같은 곳을 가리켜요. 그 밖의 경로는 지금 위치에서 출발하는 상대 경로예요.

### 마크다운

실습 파일은 `.md`(마크다운)로 만들어요. 마크다운은 기호 몇 개로 꾸미는 텍스트 파일이에요. GitHub과 VS Code 미리보기에서 꾸며진 모습으로 보여요. 이 README도 마크다운이에요.

| 이렇게 쓰면 | 이렇게 보여요 |
| --- | --- |
| `# 제목` | 큰 제목 |
| `## 작은 제목` | 작은 제목 |
| `- 항목` | 점 목록 |
| `1. 항목` | 번호 목록 |
| `**굵게**` | **굵게** |
| 백틱 세 개(```` ``` ````)로 위아래 감싸기 | 코드 블록 |
| `[글자](주소)` | 링크 |

기호 뒤에는 띄어쓰기를 한 칸 넣어요. `#제목`처럼 붙이면 제목이 되지 않아요.

코드 블록은 첫 줄 백틱 뒤에 `bash`처럼 언어 이름을 적으면 GitHub이 색을 입혀 줘요.

````markdown
```bash
cd ~/practice
ls -al
```
````

백틱(`` ` ``)은 한글 키보드에서 숫자 1 왼쪽의 ₩ 키예요. 한/영을 영문으로 바꾸고 눌러요.

## 실습

터미널을 열고 한 줄씩 쳐요. 무엇이 나올지 먼저 떠올려 보고 Enter를 눌러요.

### 1. 둘러보기

```bash
pwd
ls
mkdir practice
cd practice
pwd
```

| 명령 | 하는 일 |
| --- | --- |
| `pwd` | 지금 위치를 봐요. 처음에는 홈 폴더예요 |
| `ls` | 지금 폴더 안에 든 것을 봐요 |
| `mkdir practice` | 폴더를 만들어요. 성공하면 아무 말도 나오지 않아요 |
| `cd practice` | 그 폴더로 들어가요. 두 번째 `pwd`는 `/practice`로 끝나요 |

### 2. 파일 만들기

```bash
touch memo.md
echo "# hello" > memo.md
cat memo.md
mkdir notes
ls
```

`touch`는 빈 파일을 만들고, `echo`와 `>`는 그 파일에 글을 써요. 마지막 `ls`에는 `memo.md`와 `notes`가 나와요.

### 3. 마크다운 쓰기

제목 한 줄과 목록 두 줄이 있는 장보기 메모를 만들어요.

```bash
echo "# 장보기" > shopping.md
echo "- 우유" >> shopping.md
echo "- **달걀**" >> shopping.md
cat shopping.md
```

```
# 장보기
- 우유
- **달걀**
```

| 기호 | 하는 일 |
| :---: | --- |
| `>` | 파일을 비우고 새로 써요 |
| `>>` | 원래 내용은 두고 맨 끝에 한 줄을 더해요 |

이제 `>`로 한 줄을 더 써 봐요. 파일에 몇 줄이 남을까요?

```bash
echo "- 빵" > shopping.md
cat shopping.md
```

`- 빵` 한 줄만 남아요. 앞에 쓴 세 줄은 되돌릴 수 없으니, 원래 내용을 남기려면 `>>`를 써요. 마크다운이 꾸며진 모습은 5강에서 VS Code를 설치한 뒤 미리보기로 볼 수 있어요.

### 4. 경로

```bash
cd notes
cd ..
cd ~/practice/notes
cd ~
cd practice
```

| 명령 | 하는 일 |
| --- | --- |
| `cd notes` | 지금 폴더 안의 notes로 들어가요(상대 경로) |
| `cd ..` | 한 칸 위로 올라가요 |
| `cd ~/practice/notes` | 홈 폴더에서 출발해요. 어디서 쳐도 같은 곳이에요 |
| `cd ~` | 홈 폴더로 가요 |

### 5. 옮기고 지우기

```bash
mv memo.md notes/
cp notes/memo.md plan.md
mv plan.md todo.md
rm todo.md
rm -r notes
ls
```

| 명령 | 하는 일 |
| --- | --- |
| `mv memo.md notes/` | 파일을 notes 안으로 옮겨요 |
| `cp notes/memo.md plan.md` | 복사본을 만들어요. 원본은 남아요 |
| `mv plan.md todo.md` | 이름을 바꿔요 |
| `rm todo.md` | 파일을 지워요 |
| `rm -r notes` | 폴더와 그 안의 memo.md까지 지워요 |

마지막 `ls`에는 실습 3에서 만든 `shopping.md`만 남아요.

### 6. 숨김 파일 보기

이름이 점(.)으로 시작하는 파일을 하나 만들고 `ls`와 `ls -a`를 견줘요. `.secret.md`는 어느 쪽에 나올까요?

```bash
touch .secret.md
ls
ls -a
ls -al
```

| 명령 | 볼 것 |
| --- | --- |
| `ls` | `shopping.md`만 나와요 |
| `ls -a` | `.`, `..`, `.secret.md`, `shopping.md`가 나와요 |
| `ls -al` | 한 줄에 하나씩 자세히 나와요. 맨 앞 글자가 `d`면 폴더, `-`면 파일이에요 |

> **주의** `rm`은 휴지통을 거치지 않아요. 지우기 전에 `pwd`와 `ls`로 위치와 이름을 확인해요.
>
> `rm -rf`는 폴더 안까지 묻지 않고 지우고, 없는 이름을 지워도 에러가 나지 않아요. `rm -rf ~`, `rm -rf /`, `rm -rf *`는 홈 폴더, 컴퓨터 전체, 지금 폴더 안을 통째로 지우니 치지 않아요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `pwd` | 지금 위치 보기 |
| `ls` / `ls -al` | 목록 보기 / 숨김 파일까지 자세히 |
| `cd 경로` | 옮겨 가기 |
| `mkdir 이름` | 폴더 만들기 |
| `touch 이름` | 빈 파일 만들기 |
| `echo "글" > 파일` | 파일을 비우고 글 쓰기 |
| `echo "글" >> 파일` | 파일 끝에 한 줄 더하기 |
| `cat 파일` | 파일 내용 보기 |
| `mv 원래 새것` | 옮기기, 이름 바꾸기 |
| `cp 원래 새것` | 복사하기 |
| `rm 파일` / `rm -r 폴더` | 파일 지우기 / 폴더 지우기 |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `No such file or directory` | 이름 오타이거나 지금 위치에 없어요. `pwd`, `ls`로 확인하고 이름은 Tab으로 자동 완성 |
| `command not found` | 명령 이름 오타예요. 철자가 맞으면 그 프로그램이 설치되지 않은 거예요 |
| `Is a directory` | 폴더에 `rm`을 쳤어요. 폴더는 `rm -r` |
| 폴더가 두 개 생김 | 이름에 띄어쓰기를 넣었어요. `"my folder"`처럼 따옴표로 묶거나 `my-folder`로 지어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen_scenes.py    터미널과 폴더 지도 장면 생성
  gen_pages.py     목차, 왜, 프롬프트, 경고, 단축키, 요약 장 생성
linux-terminal-slides.html  배포용 HTML
linux-terminal-slides.pdf   슬라이드 PDF
```

폴더 지도가 나오는 장면(`tree-map`, `s*`, `paths`, `special`, `err-*`)은 `gen_scenes.py`, 목차·왜·프롬프트·경고·단축키·요약 장(`toc`, `why`, `prompt`, `warn`, `warn-rf`, `keys`, `cheatsheet`)은 `gen_pages.py`를 고친 뒤 다시 만들어요. 표지(`cover`)와 마크다운 장(`markdown`)은 `slides/`에서 바로 고쳐요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요. `check.js`는 Playwright가 필요하고, 끝에 장 이름을 붙이면 그 장만 검사해요.

```bash
python3 tools/gen_scenes.py slides
python3 tools/gen_pages.py slides
node ../tools/check.js slides shots
node ../tools/check.js slides shots s12-mv
node ../tools/build_player.js slides linux-terminal-slides.html
node ../tools/export.js slides linux-terminal-slides.pdf
```

터미널 출력은 bash 5.2, GNU coreutils 9.4에서 실제로 실행해 확인했어요. 프롬프트는 화면을 아끼려고 `~/practice $`처럼 위치만 남겼어요.

</details>

---

<!-- curriculum:nav -->

[커리큘럼](../README.md) · [다음: 터미널과 Git 2강 · Git 시작하기 →](../02-git-basics)

<!-- /curriculum:nav -->
