# 터미널과 Git 20강 · Windows·Mac 혼합 팀 설정

> 한 줄만 고쳤는데 파일 전체가 바뀐 것으로 나올 때, 파일 이름 대소문자 하나로 배포가 멈출 때, 받은 스크립트가 실행되지 않을 때 팀 전체가 무엇을 맞추면 되는지 봐요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/128-mixed-os-team/mixed-os-team-slides.html) · [PDF 받기](https://axroadmap.com/decks/128-mixed-os-team/mixed-os-team-slides.pdf) | [터미널과 Git 19강 · 변경 이력 추적하기 (log, blame)](../127-history-search) | [파이썬 프로그래밍 1강 · 변수와 자료형, 연산자](../12-python-basics) |

<!-- /curriculum:top -->

1강, 2강, 7강을 마친 뒤에 봐요. 7강에서 만든 `team-intro` 레포를 kim은 Mac 터미널에서, lee는 Windows Git Bash에서 같이 써요. 대소문자 장면은 Next.js로 만든 `cafe-app`을 쓰지만 React와 Next.js를 몰라도 돼요. 파일 이름 한 글자만 봐요.

## 이런 분께 맞아요

- `git diff`를 보니 한 줄만 고쳤는데 파일 전체가 지워지고 다시 쓰여 있어요.
- `git add`를 하면 `LF will be replaced by CRLF the next time Git touches it` 경고가 떠요.
- 내 컴퓨터에서는 잘 되는데 배포 서버에서 `Module not found: Can't resolve`가 나요.
- 팀원이 올린 `.sh` 파일을 실행하면 `Permission denied`가 나요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 3 | 한 줄을 고쳤는데 다섯 줄이 바뀐 `git diff`, `git add`의 LF/CRLF 경고 |
| 1. 줄 끝 문자 LF와 CRLF | 4–7 | 숨은 CR(`file`, `cat -A`), `core.autocrlf` Windows `true`와 Mac `input`, 경고 읽기, VS Code 상태 막대 |
| 2. 레포에서 줄 끝 맞추기 | 8–10 | `.gitattributes`의 `* text=auto eol=lf`, `git add --renormalize .`, 팀원은 pull만 |
| 3. 파일 이름 대소문자 | 11–13 | `core.ignorecase`, Linux 빌드의 `Module not found`, `git mv` |
| 4. 경로와 실행 권한 | 14–15 | `/`와 `\`, Windows가 못 쓰는 글자, `git update-index --chmod=+x` |
| 정리 | 16 | 팀 점검표 |

## 핵심 개념

### 줄 끝 문자

엔터를 치면 파일에 줄 바꿈 글자가 들어가요. 화면에는 보이지 않아요.

| 운영체제 | 줄 끝 | 이름 |
| --- | --- | --- |
| Mac, Linux | `LF` (`\n`) | Line Feed, 다음 줄로 |
| Windows | `CR` `LF` (`\r\n`) | Carriage Return, 줄 맨 앞으로 + Line Feed |

Windows 편집기가 저장한 파일은 줄마다 `CR`이 하나 더 있어요. git은 글자 하나만 달라도 다른 줄로 보니까 모든 줄이 바뀐 것으로 나와요.

### core.autocrlf

내 컴퓨터에서 git이 줄 끝을 바꿔 주는 설정이에요. 목표는 저장소에 늘 `LF`만 넣는 거예요.

| 값 | add·commit할 때 | checkout·pull할 때 | 누가 |
| --- | --- | --- | --- |
| `true` | CRLF → LF | LF → CRLF | Windows |
| `input` | CRLF → LF | 바꾸지 않아요 | Mac, Linux |
| `false` (설정 없음) | 바꾸지 않아요 | 바꾸지 않아요 | 이 자료에서는 쓰지 않아요 |

Git for Windows 설치 화면의 기본 선택 `Checkout Windows-style, commit Unix-style line endings`가 `true`예요. 이 값은 설치 폴더의 설정에 들어가서 `git config --global core.autocrlf`로는 안 보이고 `git config core.autocrlf`로 보여요.

### .gitattributes

레포 맨 위에 두는 규칙 파일이에요. 커밋해서 올리니까 clone한 사람 모두 같은 규칙을 받아요. `eol` 규칙이 있으면 git은 각자의 `core.autocrlf`보다 이 규칙을 먼저 따라요.

```gitattributes
* text=auto eol=lf
*.bat text eol=crlf
*.png binary
```

| 줄 | 뜻 |
| --- | --- |
| `* text=auto eol=lf` | 텍스트 파일은 저장소와 작업 폴더 모두 LF |
| `*.bat text eol=crlf` | Windows 배치 파일만 작업 폴더에서 CRLF |
| `*.png binary` | 그림은 줄 끝을 건드리지 않아요 |

규칙을 넣기 전에 올라간 파일은 그대로라서 `git add --renormalize .`로 한 번 다시 add해요.

### 대소문자를 가리지 않는 디스크

Mac의 기본 디스크(APFS)와 Windows의 NTFS는 `Menu.tsx`와 `menu.tsx`를 같은 파일로 봐요. 그래서 git clone이 `core.ignorecase`를 `true`로 켜 두고, Finder나 탐색기에서 대소문자만 바꾸면 git은 이름이 바뀐 줄 몰라요. 내 디스크의 파일은 `menu.tsx`인데 레포에는 `Menu.tsx`로 남아요.

이때 `import` 줄도 `menu`로 고치면 내 폴더에서는 이름이 맞아서 빌드돼요. 레포를 새로 받은 배포 서버와 팀원의 폴더에는 `Menu.tsx`가 오니 `Module not found`가 나요. Next.js는 `import`에 적은 이름을 디스크의 이름과 대소문자까지 비교해서, 새로 받은 Mac에서도 똑같이 멈춰요. 대소문자를 바꿀 때는 `git mv`를 써요.

### 실행 권한

Windows 디스크에는 실행 권한 칸이 없어서 git clone이 `core.filemode`를 `false`로 켜요. Windows에서 올린 스크립트는 `100644`(실행 안 됨)로 들어가요. `git update-index --chmod=+x 파일`로 git에 직접 `100755`를 적어 줘요.

## 실습

7강의 `team-intro`를 새 폴더에 하나 더 받아서 해요. `내아이디`는 레포를 만든 사람의 GitHub 아이디로 바꿔요. 마지막 줄이 GitHub과의 연결을 끊어서 연습 커밋이 팀 레포에 올라가지 않아요.

```bash
cd ~/practice
git clone https://github.com/내아이디/team-intro.git eol-test
cd eol-test
git remote remove origin
```

### 1. 내 설정과 레포 상태 보기

먼저 줄 끝 설정이 없는 팀원 park이 CRLF 파일을 올린 상황을 만들어요. 첫 줄과 마지막 줄은 이 폴더에서만 설정을 껐다가 되돌리는 명령이에요.

```bash
git config core.autocrlf false
printf '# 공지\r\n- 월요일 10시에 만나요\r\n' > notice.md
git add notice.md
git commit -m "docs: 공지 추가"
git config --unset core.autocrlf
```

이제 설정과 레포 상태를 봐요.

```bash
git config core.autocrlf
git config core.ignorecase
git ls-files --eol
file notice.md
```

| 명령 | 볼 것 |
| --- | --- |
| `git config core.autocrlf` | Windows는 `true`, Mac은 `input` |
| `git config core.ignorecase` | Mac과 Windows 모두 `true` |
| `git ls-files --eol` | `notice.md` 줄에 `i/crlf`. 저장소에 CRLF가 들어갔다는 뜻이에요 |
| `file notice.md` | `with CRLF line terminators` |

`core.autocrlf`가 비어 있거나 다르면 한 번만 맞춰요. Windows는 이 명령이에요.

```bash
git config --global core.autocrlf true
```

Mac은 이 명령이에요.

```bash
git config --global core.autocrlf input
```

### 2. 레포에 줄 끝 규칙 넣기

```bash
printf '* text=auto eol=lf\n*.bat text eol=crlf\n*.png binary\n' > .gitattributes
git add .gitattributes
git add --renormalize .
git status
git commit -m "chore: 줄 끝을 LF로 맞추기"
git ls-files --eol
```

`git status`에는 새 `.gitattributes`와 `modified: notice.md`가 보여요. 글자는 그대로고 줄 끝만 바뀌었어요. 커밋한 뒤에는 모든 줄이 `i/lf`예요.

`notice.md`의 `w/crlf`는 그대로예요. 저장소는 LF가 됐지만 내 폴더의 파일은 git이 다시 꺼낼 때 바뀌어요. 지우고 다시 꺼내면 바로 맞춰져요.

```bash
rm notice.md
git restore notice.md
git ls-files --eol
```

이제 `notice.md`도 `w/lf`예요.

팀 레포에는 한 명만 `~/practice/team-intro`에서 `git pull origin main`을 하고 위 명령을 친 뒤 `git push origin main`으로 올려요. 나머지 팀원은 pull만 하면 돼요. 줄 끝만 바꾼 커밋이라 다른 작업과 섞지 않아요.

### 3. 파일 이름 대소문자 바꾸기

```bash
mkdir components
echo "export default function Menu() { return <p>메뉴</p>; }" > components/Menu.tsx
git add components/Menu.tsx
git commit -m "feat: Menu 컴포넌트 추가"
```

Finder나 탐색기에서 `Menu.tsx`를 `menu.tsx`로 바꾸고, git이 아는 이름과 비교해요.

```bash
ls components
git status
git ls-files components
```

`ls`는 `menu.tsx`인데 `git status`는 `working tree clean`이고 `git ls-files`는 `components/Menu.tsx`예요. 이 레포를 새로 받으면 어떤 이름으로 오는지 봐요.

```bash
cd ~/practice
git clone eol-test eol-test-new
ls eol-test-new/components
```

새 폴더에는 `Menu.tsx`가 와요. 코드가 `@/components/menu`를 불러온다면 내 폴더에서는 빌드되고, 새로 받은 팀원과 배포 서버에서는 `Module not found`가 나요. Finder나 탐색기에서 이름을 `Menu.tsx`로 돌려놓고 `git mv`로 다시 바꿔요.

```bash
cd ~/practice/eol-test
git mv components/Menu.tsx components/menu.tsx
git status
git ls-files components
git commit -m "fix: Menu.tsx 이름을 menu.tsx로 바꾸기"
```

이번에는 `git status`에 `renamed`가 나오고 `git ls-files`도 `components/menu.tsx`예요.

> **주의** `git ls-files`에 보이는 이름과 `import` 경로의 이름이 글자 하나까지 같아야 해요. 앱이라면 push하기 전에 새 폴더에 clone해서 `npm install`과 `npm run build`를 돌려 봐요. 내 폴더에서 놓친 이름 차이가 여기서 나와요.

### 4. 스크립트에 실행 권한 주기

```bash
printf '#!/bin/bash\necho "설치를 시작해요"\n' > setup.sh
git add setup.sh
git commit -m "chore: 설치 스크립트 추가"
git ls-files -s setup.sh
./setup.sh
```

`git ls-files -s`의 맨 앞이 `100644`면 실행 권한이 없어요. Mac에서는 `./setup.sh`가 `permission denied`로 멈춰요. 권한을 주는 명령은 운영체제마다 달라요. Mac은 파일에 권한을 주고 다시 add해요.

```bash
chmod +x setup.sh
git add setup.sh
```

Windows는 디스크에 실행 권한 칸이 없어서 git에 직접 적어요.

```bash
git update-index --chmod=+x setup.sh
```

그다음은 같아요.

```bash
git commit -m "fix: setup.sh에 실행 권한 주기"
git ls-files -s setup.sh
./setup.sh
```

커밋 결과에 `mode change 100644 => 100755 setup.sh`가 나오면 돼요. 실습이 끝나면 `eol-test`와 `eol-test-new` 폴더는 지워도 돼요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `git config --global core.autocrlf true` / `input` | 줄 끝 바꾸기 설정 (Windows / Mac) |
| `git ls-files --eol` | 파일마다 저장소(`i/`)와 작업 폴더(`w/`)의 줄 끝 |
| `file 파일` | 그 파일의 줄 끝 종류 (`with CRLF line terminators`) |
| `cat -A 파일` | 숨은 글자 보기, `^M`이 CR (Mac은 `cat -e`) |
| `git add --renormalize .` | 이미 올라간 파일을 새 규칙으로 다시 add |
| `git mv 옛이름 새이름` | 이름 바꾸기, 대소문자만 바꿀 때도 |
| `git ls-files` | git이 기억하는 파일 이름 |
| `git update-index --chmod=+x 파일` | git에 실행 권한 적기 |
| `git ls-files -s 파일` | 파일 모드 보기 (`100644`, `100755`) |

## 문제 해결

| 메시지 | 원인과 해결 |
| --- | --- |
| `git diff --stat`에 `README.md \| 10 +++++-----`처럼 모든 줄이 바뀜 | Windows 편집기가 줄마다 CR을 넣었어요. `core.autocrlf`를 맞추고 레포에 `.gitattributes`를 둬요 (슬라이드 3–5, 8쪽) |
| `warning: in the working copy of 'lee.md', LF will be replaced by CRLF the next time Git touches it` | 오류가 아니에요. add는 끝났고 저장소에는 LF로 들어가요. 이 파일을 다음에 꺼낼 때 CRLF로 바꾸겠다는 알림이에요 (6쪽) |
| `warning: in the working copy of 'menu.txt', CRLF will be replaced by LF the next time Git touches it` | 위와 같은 알림이에요. CRLF 파일을 저장소에는 LF로 넣어요. `.gitattributes`가 있어도 떠요. VS Code에서 파일을 LF로 저장하면 안 떠요 (7쪽) |
| `Error: Module not found: Can't resolve '@/components/menu'` | 레포에는 `Menu.tsx`, 코드는 `menu`를 찾아요. 내 폴더에서만 빌드된다면 `git ls-files`로 레포의 이름을 보고 `git mv`로 맞춰요 (12–13쪽) |
| `git status`에 이름 바꾼 파일이 안 보여요 | 대소문자만 바꿨어요. `git mv`로 다시 바꿔요 |
| `bash: ./setup.sh: Permission denied` (Mac zsh는 `zsh: permission denied: ./setup.sh`) | 실행 권한 없이 올라갔어요. Mac은 `chmod +x setup.sh`와 `git add setup.sh`, Windows는 `git update-index --chmod=+x setup.sh`를 친 뒤 커밋해요. 급하면 `bash setup.sh` (15쪽) |
| Windows에서 clone하면 파일 하나가 안 받아져요 | 파일 이름에 `\ / : * ? " < > \|` 중 하나가 있어요. Mac에서 그 파일을 `git mv`로 바꿔 올려요 (14쪽) |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
slides/
  deck.json        슬라이드 순서와 파트 구분
  *.html           한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  gen.py           모든 장 생성 (터미널, 줄 끝 그림, VS Code 상태 막대, 점검표)
  demo.sh          슬라이드에 넣은 출력을 임시 폴더에서 실제로 실행
  demo-output.txt  demo.sh가 남긴 출력. gen.py가 읽어요
mixed-os-team-slides.html  배포용 HTML
mixed-os-team-slides.pdf   슬라이드 PDF
```

장 배치는 Stageshow 원칙을 따라요. 장마다 주인공(터미널, 줄 끝 그림, 다시 그린 VS Code 창) 하나를 크게 두고, 설명은 카드 대신 지시선과 밑줄로 그 위에 붙여요. 강조는 `tools/HIGHLIGHT.md` 표에서 장마다 골라요. 표지는 제목이 내려앉고 경고 창에 빛이 지나가요. 터미널 장은 동그라미, 밑줄, 줄 스포트라이트, 실행 막대로 한 줄씩 읽어 줘요. VS Code 장은 상태 막대를 확대한 뒤 커서가 CRLF를 눌러 LF로 바뀌어요. 빌드 실패 장에서만 터미널이 한 번 흔들려요. 글자가 한 자씩 찍히는 효과와 글자 닦아 내기는 쓰지 않아요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
bash tools/demo.sh              # 출력을 tools/demo-output.txt에 저장 (약 15초)
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/build_player.js slides mixed-os-team-slides.html
node ../tools/export.js slides mixed-os-team-slides.pdf
```

`demo.sh`는 `mktemp -d`로 만든 임시 폴더에 사람마다 다른 `HOME`(kim, lee)과 bare 레포(GitHub 대신)를 만들고 끝나면 지워요. 출력에 찍힌 임시 경로는 `https://github.com/kim/...`과 `./app/...`으로 바꿔 저장해요. Next.js 빌드는 `training/site/node_modules`의 Next.js를 링크해서 돌리니, 그 폴더에 `npm install`이 되어 있어야 해요.

이 환경(Linux)에서 Windows와 Mac을 그대로 돌릴 수 없어서 아래처럼 흉내 냈어요. 노트의 회색 칸에도 같은 내용을 적었어요.

| 장면 | 재현한 방법 |
| --- | --- |
| Windows 편집기가 저장한 CRLF 파일 | `printf '...\r\n'`으로 같은 바이트를 만들어요 |
| lee(Windows)의 경고 | Linux에서 `core.autocrlf true`. 경고 문장은 운영체제와 상관없이 git이 같게 출력해요 |
| Mac의 대소문자 무시 | `core.ignorecase true`만으로는 Linux 디스크가 `Menu.tsx`를 `deleted`로 보여서, 하드 링크(`ln components/menu.tsx components/Menu.tsx`)로 두 이름이 한 파일을 가리키게 만들었어요. 그러면 Mac처럼 `git status`에 `app/page.tsx`만 나와요. 하드 링크라서 `git mv` 뒤 `ls`에 두 이름이 다 보이므로 그 출력은 넣지 않았어요 |
| Mac에서 빌드가 통과하는 장면 | Mac(APFS)에서 Next.js 16.5.1로 따로 확인했어요. 디스크 이름을 `menu.tsx`로 바꾼 폴더에서는 빌드가 통과하고, 그 레포를 같은 Mac의 새 폴더에 clone하면 `Module not found`로 멈춰요. Windows는 확인하지 못했어요 |
| Windows의 실행 권한 없음 | `core.filemode false`로 커밋. `Permission denied` 줄은 `bash -i`로 실행한 출력이에요 |
| Windows가 못 쓰는 파일 이름 | 재현 못 했어요(Linux에서는 clone이 돼요). Microsoft 문서만 근거로 그렸어요 |
| VS Code 상태 막대 | 다시 그린 화면이에요. 문구와 `files.eol` 기본값은 VS Code 소스로 확인했어요 |

출력은 git 2.43.0, bash 5.2, GNU coreutils `cat`, `file`, Node.js 22, Next.js 16.4.6(Turbopack, `training/site`에 설치된 것)으로 실제로 실행했어요. 수업의 Next.js는 16.5.1이고, 빌드 로그 가운데 줄은 빼고 옮겼어요. 긴 경고 줄은 화면 폭에 맞춰 나눠 적었어요. 확인한 문서는 2026년 12월 기준이에요.

- git `core.autocrlf`, `core.ignoreCase`, `core.fileMode`: https://git-scm.com/docs/git-config (내용은 git v2.43.0 `Documentation/config/core.txt`로 읽었어요)
- git `eol`, `text=auto`: https://git-scm.com/docs/gitattributes
- git `--renormalize`: https://git-scm.com/docs/git-add
- git `--chmod=(+|-)x`: https://git-scm.com/docs/git-update-index
- GitHub, 줄 끝 설정(Windows `true`, Mac `input`, `.gitattributes` 예시): https://docs.github.com/en/get-started/git-basics/configuring-git-to-handle-line-endings
- Git for Windows 설치 화면 기본값: https://github.com/git-for-windows/build-extra/blob/main/installer/install.iss
- Microsoft, 파일 이름에 못 쓰는 글자와 대소문자: https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file
- Apple, APFS와 APFS(대소문자 구분): https://support.apple.com/guide/disk-utility/file-system-formats-dsku19ed921c/mac
- VS Code `files.eol` 기본값 `auto`와 `Select End of Line Sequence`: https://github.com/microsoft/vscode/blob/main/src/vs/workbench/contrib/files/browser/files.contribution.ts

</details>

---

<!-- curriculum:nav -->

[← 이전: 터미널과 Git 19강 · 변경 이력 추적하기 (log, blame)](../127-history-search) · [커리큘럼](../README.md) · [다음: 파이썬 프로그래밍 1강 · 변수와 자료형, 연산자 →](../12-python-basics)

<!-- /curriculum:nav -->
