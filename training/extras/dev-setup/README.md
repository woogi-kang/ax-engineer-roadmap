# 번외 · 개발 환경 한 번에 준비하기

> 강의마다 흩어진 설치를 한 자리에 모았어요. 점검 스크립트 `check.sh`를 받아서 읽고 돌려 본 뒤, 빠진 것을 하나씩 채워요. 하루에 다 깔지 않아요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 관련 챕터 | 번외 목록 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/extras/dev-setup/dev-setup-slides.html) · [PDF 받기](https://axroadmap.com/decks/extras/dev-setup/dev-setup-slides.pdf) | [터미널과 Git 1강 · 터미널 기본 명령어](../../01-linux-terminal), [터미널과 Git 2강 · Git 시작하기](../../02-git-basics), [터미널과 Git 6강 · 커밋 기록 한눈에 보기](../../05-git-graph), [React 1강 · Node.js와 npm 설치](../../80-nvm-npm), [Firebase 1강 · Firebase 소개와 요금제](../../117-firebase-intro) | [번외 목록](../README.md) |

<!-- /curriculum:top -->

## 다 깔아야 시작할 수 있나요?

아니에요. 첫날에는 Git과 VS Code만 있으면 돼요. 나머지는 표에 적힌 강의를 시작하기 전에 하나씩 채워요. 듣지 않는 과목의 프로그램은 깔지 않아도 돼요.

| 언제까지 | 준비할 것 | 이 번외에서 | 자세한 강의 |
| --- | --- | --- | --- |
| 첫날 | Git, VS Code | 실습 1, 2 | [터미널과 Git 1강](../../01-linux-terminal), [6강](../../05-git-graph) |
| 첫 push 전 | GitHub 계정, 이름과 메일, 브라우저 로그인 | 실습 3 | [터미널과 Git 2강](../../02-git-basics) |
| 터미널과 Git 10강 전 | uv | 강의에서 | [터미널과 Git 10강](../../09-python-uv) |
| 터미널과 Git 12강 전 | gh | 강의에서 | [터미널과 Git 12강](../../11-gh-cli) |
| 자바스크립트 1강 전 | Node.js | 강의에서 | [자바스크립트 1강](../../66-js-values) |
| React 1강 전 | nvm과 Node 26 | 실습 5 | [React 1강](../../80-nvm-npm) |
| Firebase 1강 전 | JDK 25 | 실습 6 | [Firebase 1강](../../117-firebase-intro) |

[Docker 1강](../../29-docker-basics)의 Docker Desktop과 [LLM API와 프롬프팅 1강](../../138-llm-how-it-works)의 Ollama는 그 강의에서 설치해요.

## 학습 목표

- Git, VS Code, Node, JDK를 깔고 버전을 확인해요.
- GitHub에 가입하고, 첫 push에서 브라우저 로그인을 마쳐요.
- `~/.zshrc`가 언제 읽히는 파일인지 말하고, 설치한 뒤 터미널을 새로 여는 까닭을 설명해요.
- 인터넷에서 받은 스크립트를 열어서 읽은 뒤 실행해요.

## 시작하기 전에

- 인터넷과 컴퓨터만 있으면 돼요. 앞 강의는 필요하지 않아요.
- Mac은 `터미널` 앱에서 쳐요. Windows는 Git Bash에서 쳐요. Git Bash는 Git과 같이 깔리니, Windows는 [실습 1](#실습-1-git)의 Windows 부분부터 하고 실습 0으로 와요.
- 명령은 한 줄씩 치고 Enter를 눌러요. 화면에 나오는 `$`나 `%`는 치지 않아요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | :---: | --- |
| 들어가기 | 1–2 | 표지, 준비하는 순서 |
| 1. 언제 무엇을 준비하나 | 3–5 | `command not found`의 까닭 세 가지, 첫날에 필요한 두 가지 |
| 2. 받은 스크립트를 읽고 실행하기 | 6–9 | 스크립트란, 받기와 읽기와 실행하기, 점검 결과 읽기 |
| 3. 첫날: Git과 VS Code | 10–13 | Mac과 Windows 설치, 다시 점검하기 |
| 4. GitHub 첫 로그인 | 14–18 | 비밀번호가 거절되는 까닭, 이름과 메일, GCM, 첫 push |
| 5. ~/.zshrc, Node, JDK | 19–27 | 켤 때 읽는 파일, nvm 설치 줄 풀어 보기, JDK 25, 다 채운 결과 |
| 정리 | 28–29 | 막힐 때 보는 표, 한 장 요약 |

## 핵심 개념

### command not found는 무슨 뜻인가요?

터미널은 컴퓨터 전체를 뒤지지 않아요. 미리 정해 둔 폴더 몇 개에서만 이름을 찾아요. 이 폴더 목록을 PATH라고 불러요. 목록에 있는 폴더 어디에도 없으면 `command not found`가 나와요.

철자가 맞는데도 나오면 까닭은 셋 가운데 하나예요.

| 까닭 | 할 일 |
| --- | --- |
| 아직 설치하지 않았어요 | 설치하고 다시 쳐요 |
| 설치하기 전에 열어 둔 터미널이에요 | 터미널을 닫고 새로 열어요 |
| 터미널이 켤 때 읽는 설정 파일에 줄이 없어요 | 설정 파일을 만들고 다시 설치해요(실습 5) |

### ~/.zshrc는 무슨 파일인가요?

Mac 터미널을 새로 열 때마다 읽는 글자 파일이에요. 안에 적힌 명령을 위에서부터 실행한 다음 프롬프트가 나와요. 새 Mac에는 이 파일이 없어요. 이미 열려 있던 터미널은 새로 더한 줄을 몰라서, 설치한 뒤에는 터미널을 새로 열어요. Windows의 nvm은 이 파일을 쓰지 않아요.

### 받은 스크립트를 왜 먼저 읽나요?

스크립트는 칠 명령을 차례로 적어 둔 파일이에요. 실행하면 내가 직접 친 것과 똑같은 힘으로 움직여요. 파일을 지우는 줄이 있으면 정말 지워요. 그래서 받기, 읽기, 실행하기를 따로 해요.

## 실습

### 실습 0. 점검 스크립트를 읽고 돌리기

연습 폴더를 만들고 스크립트를 받아요. `mkdir -p`는 폴더 만들기, `cd`는 들어가기, `curl -O`(대문자 오)는 주소의 파일을 같은 이름으로 받기예요.

```bash
mkdir -p ~/setup
cd ~/setup
curl -O https://axroadmap.com/decks/extras/dev-setup/examples/check.sh
```

아직 받기만 했어요. 내용을 화면에 띄워서 읽어요.

```bash
cat check.sh
```

나온 글자의 앞부분에 Git을 보는 줄이 있어요. `git --version`은 버전만 물어요.

```
if [ $git = yes ]; then
  show "있음" "Git" "$(git --version | cut -d ' ' -f 3)"
else
  show "없음" "Git" "실습 1에서 준비해요"
fi
```

백 줄을 다 이해하지 않아도 돼요. 관리자 권한(`sudo`)과 설치(`install`)가 든 줄이 있는지부터 세요.

```bash
grep -c sudo check.sh
grep -c install check.sh
```

```
0
0
```

둘 다 0줄이에요. 이제 실행해요. 내 컴퓨터에는 무엇이 없음일지 먼저 맞혀 봐요.

```bash
bash check.sh
```

Git이 없는 Mac에서는 이렇게 나와요. 버전과 있음, 없음은 컴퓨터마다 달라요.

```
[첫날] Git과 VS Code
  없음  Git        실습 1에서 준비해요
  있음  VS Code    응용 프로그램 폴더에 있어요

[첫 push 전] 터미널과 Git 2강
  없음  user.name  실습 3에서 준비해요
  없음  GCM        실습 3에서 준비해요

[나중에] 적힌 강의를 시작하기 전까지
  없음  uv         터미널과 Git 10강에서 설치해요
  없음  gh         터미널과 Git 12강에서 설치해요
  없음  Node       자바스크립트 1강에서 설치해요
  없음  nvm        React 1강 전까지, 실습 5
  낮음  JDK        지금 1.8.0_511, 25 이상이 필요해요, 실습 6

첫날 준비에서 1개가 빠졌어요. [첫날]의 없음부터 채워요.
```

오늘 볼 곳은 맨 위 `[첫날]` 묶음뿐이에요. 낮음은 있지만 필요한 버전보다 낮다는 뜻이에요.

### 실습 1. Git

**Windows** [Git for Windows](https://git-scm.com/install/windows)에서 설치 파일을 받아 실행해요. 설치 화면은 기본값 그대로 두고 `Next`를 눌러요. 끝나면 시작 메뉴에서 `Git Bash`를 찾아 열어요.

**macOS** 터미널에서 아래 `git --version`을 쳐요. Git이 없으면 설치할지 묻는 창이 떠요. 설치를 누르고 끝날 때까지 기다려요.

**Linux** Ubuntu는 `sudo apt install git`, Fedora는 `sudo dnf install git`을 쳐요.

설치가 끝나면 터미널을 새로 열고 버전을 확인해요. `git version 2.54.0 (Apple Git-157)`처럼 나오면 돼요. 숫자와 괄호 안 글자는 달라도 돼요. Windows에서 여기부터 했다면 확인한 뒤 실습 0으로 가요.

```bash
git --version
```

### 실습 2. VS Code

[code.visualstudio.com](https://code.visualstudio.com)에서 내 컴퓨터에 맞는 파일을 받아요. Mac은 받은 `.dmg`를 열고 `Visual Studio Code`를 Applications(응용 프로그램) 폴더로 끌어요. `.dmg` 창 안에서 바로 열지 않아요. Windows는 받은 `.exe`를 실행하고 안내대로 넘겨요.

`~/setup`에서 `bash check.sh`를 다시 쳐서 처음 결과와 견줘요. `[첫날]` 묶음에서 달라진 줄이 방금 채운 것이에요.

| | 처음 | 지금 |
| --- | --- | --- |
| Git 줄 | `없음  Git        실습 1에서 준비해요` | `있음  Git        2.54.0` |
| 맨 아래 줄 | `첫날 준비에서 1개가 빠졌어요.` | `첫날 준비가 끝났어요.` |

두 줄 다 있음이면 첫날 준비는 끝이에요. [터미널과 Git 1강](../../01-linux-terminal)을 시작해요. 설치했는데 그대로 없음이면 터미널을 새로 열고 다시 돌려요.

### 실습 3. GitHub 가입과 첫 push

[터미널과 Git 2강](../../02-git-basics) 전까지 하면 돼요. 명령의 뜻은 2강에서 하나씩 봐요.

**1. 가입하기** [github.com/signup](https://github.com/signup)에서 계정을 만들고, GitHub이 보낸 메일로 주소를 확인해요.

**2. 이름과 메일 적기** 커밋마다 남을 이름과 메일이에요. 내 이름과 가입한 메일로 바꿔서 쳐요. 공개 저장소에서는 이 메일이 다른 사람에게도 보여요.

```bash
git config --global user.name "홍길동"
git config --global user.email "gildong@example.com"
git config --global init.defaultBranch main
```

**3. 로그인 창 준비하기** GitHub은 push를 받을 때 누가 보냈는지 확인해요. 이때 GitHub 비밀번호는 통하지 않아요. Git Credential Manager(GCM)라는 프로그램이 브라우저 로그인 창을 띄우고, 한 번 로그인하면 기억해 둬요.

- **Windows** Git for Windows에 들어 있어서 따로 설치하지 않아요.
- **macOS** `uname -m`을 쳐요. `arm64`가 나오면 [GCM 배포 페이지](https://github.com/git-ecosystem/git-credential-manager/releases/latest)의 Assets에서 이름이 `gcm-osx-arm64`로 시작하는 `.pkg` 파일을 받아 두 번 눌러 설치해요. `x86_64`가 나오는 인텔 Mac은 `gcm-osx-x64`로 시작하는 파일이에요.
- **Linux** [GCM 설치 문서](https://github.com/git-ecosystem/git-credential-manager/blob/main/docs/install.md)를 따라요.

새 터미널에서 확인해요. 번호가 나오면 준비됐어요.

```bash
git credential-manager --version
```

**4. 커밋 하나 만들기** `echo ... > 파일`은 글자를 파일로 저장해요.

```bash
mkdir -p ~/first-push
cd ~/first-push
git init
echo "hello" > hello.md
git add hello.md
git commit -m "feat: 인사 파일 추가"
```

`1 file changed`가 든 줄이 나오면 커밋됐어요.

**5. 올리기** GitHub 오른쪽 위 `+`에서 `New repository`를 골라 `first-push`라는 빈 저장소를 만들어요. README 추가는 고르지 않아요. `kim` 자리에 내 GitHub 아이디를 넣어요.

```bash
git remote add origin https://github.com/kim/first-push.git
git push origin main
```

`Connect to GitHub` 창이 뜨면 `Sign in with your browser`를 누르고, 브라우저에서 로그인한 뒤 허용해요. 터미널로 돌아오면 push가 이어져 있어요. 창이 뜨지 않고 바로 올라가면 이 컴퓨터에 이미 로그인 정보가 있는 거예요. `Enumerating objects`로 시작하는 진행 상황이 몇 줄 지나가요. 마지막 두 줄이 이렇게 나오면 올라간 거예요.

```
To https://github.com/kim/first-push.git
 * [new branch]      main -> main
```

GitHub의 `first-push` 페이지를 새로 고치면 `hello.md`가 보여요. `Username for 'https://github.com':`가 나오면 Ctrl+C로 나와서 3번을 다시 봐요.

### 실습 4. ~/.zshrc가 언제 읽히는지 보기 (Mac)

Windows는 건너뛰어요. 설정 파일 맨 끝에 인사말을 찍는 줄을 더해요. 꺾쇠는 꼭 두 개(`>>`)를 쳐요. 하나만 치면 원래 있던 줄이 모두 지워져요.

```bash
touch ~/.zshrc
echo "echo 안녕하세요" >> ~/.zshrc
cat ~/.zshrc
```

지금 이 터미널에 인사말이 찍혔을까요? 새 터미널을 열면 어떨까요? 맞혀 본 다음 새 터미널을 열어 봐요.

| 터미널 | 예상 | 실제 |
| --- | --- | --- |
| 열려 있던 터미널 | 내 답 | `cat`이 보여 준 `echo 안녕하세요`라는 글자뿐이에요. 인사말은 없어요 |
| 새로 연 터미널 | 내 답 | 첫 줄에 `안녕하세요`가 나와요 |

차이를 만든 것은 터미널을 켠 때예요. 파일은 켤 때만 읽어요. 이제 더한 줄을 지워요. VS Code로 파일을 열어 `echo 안녕하세요` 줄만 지우고 저장해요.

```bash
open -a "Visual Studio Code" ~/.zshrc
```

새 터미널을 한 번 더 열어요. 인사말이 나오지 않으면 끝이에요.

### 실습 5. nvm과 Node 26

[React 1강](../../80-nvm-npm) 전까지 하면 돼요. Node를 여러 버전 두고 바꿔 쓰게 해 주는 프로그램이에요.

**macOS** 공식 설치 스크립트를 먼저 받아서 봐요. `-o`(소문자)는 내가 정한 이름으로 저장하는 옵션이에요.

```bash
cd ~/setup
curl -o nvm-install.sh https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh
grep -c sudo nvm-install.sh
grep -n "Appending nvm" nvm-install.sh
```

```
0
566:      nvm_echo "=> Appending nvm source string to $NVM_PROFILE"
```

관리자 권한은 쓰지 않고, 설정 파일에 nvm을 부르는 줄을 더해요. 확인했으니 공식 문서의 설치 줄을 쳐요. `| bash`는 받은 글자를 저장하지 않고 바로 실행하라는 뜻이에요.

```bash
touch ~/.zshrc
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.42.0/install.sh | bash
```

첫 줄의 `touch`를 빼먹지 않아요. 새 Mac에는 `~/.zshrc`가 없어서 nvm이 줄을 적을 곳을 못 찾아요. 터미널을 닫고 새로 연 뒤 Node를 받아요.

```bash
nvm -v
nvm install 26
node -v
```

`nvm -v`는 `0.42.0`, `node -v`는 `v26`으로 시작하는 번호가 나와요.

**Windows** 이름이 같은 다른 프로그램 nvm-windows를 써요. 자바스크립트 1강에서 깐 Node.js가 남아 있으면 먼저 지워요. 깐 적이 없으면 첫 줄은 건너뛰어요.

```bash
winget uninstall OpenJS.NodeJS.LTS
winget install nvm-windows
```

Git Bash를 닫고 새로 열어 확인해요. 관리자 권한으로 열지 않아도 돼요. `nvm env`의 `Version` 줄에 2로 시작하는 번호가 보이면 돼요.

```bash
nvm env
nvm install 26
nvm use 26
node -v
```

버전을 바꾸는 연습은 React 1강에서 해요. 그 강의의 실습 1은 설치가 끝났으니 건너뛰고, 실습 2의 `nvm install 18`부터 그대로 쳐요. Mac은 여기서 26을 먼저 받아 두어서 `default`와 새 터미널의 `node -v`가 18이 아니라 26으로 나와요. 틀린 게 아니니 이어서 따라가요.

### 실습 6. JDK 25

[Firebase 1강](../../117-firebase-intro) 전까지 하면 돼요. Firebase 에뮬레이터가 Java로 돌아요.

Mac은 Homebrew로 설치해요. `brew --version`에 버전이 나오지 않으면 [brew.sh](https://brew.sh)의 설치 명령으로 Homebrew부터 설치해요.

| 컴퓨터 | 명령 |
| --- | --- |
| macOS | `brew install --cask temurin@25` |
| Windows | `winget install --id EclipseAdoptium.Temurin.25.JDK -e` |

도중에 컴퓨터 암호를 물을 수 있어요. 새 터미널에서 확인해요.

```bash
java -version
```

첫 줄이 `openjdk version "25.0.5.1"`처럼 25 이상이면 돼요. `1.8`로 시작하면 예전 Java 8이에요. 다른 프로그램이 쓰는 Java일 수 있으니 지우지 말고 25를 하나 더 깔아요.

### 실습 7. 새 강의 전에 다시 점검하기

새 과목을 시작하기 전에 한 번 돌려요. 스크립트는 몇 번을 돌려도 아무것도 바꾸지 않아요.

```bash
cd ~/setup
bash check.sh
```

이제 시작할 강의 이름이 적힌 줄만 봐요. 그 줄이 없음이나 낮음이면 오늘 채워요. 다 채우면 맨 아래에 `모두 준비됐어요.`가 나와요. 다 채운 화면은 슬라이드 27쪽에 있어요.

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `bash check.sh` | 무엇이 있고 없는지 보기 |
| `cat check.sh` | 파일 내용을 화면에 띄우기 |
| `grep -c sudo check.sh` | `sudo`가 든 줄 세기 |
| `curl -O 주소` | 같은 이름으로 파일 받기 |
| `command -v git` | 터미널이 그 이름을 찾은 자리 보기 |
| `git --version` | Git 버전 |
| `git credential-manager --version` | GCM 버전 |
| `touch ~/.zshrc` | 설정 파일이 없으면 빈 파일 만들기 |
| `nvm install 26` | Node 26 받기 |
| `java -version` | Java 버전 |

## 문제 해결

| 메시지 | 원인 | 해결 |
| --- | --- | --- |
| `command not found: nvm` | 설치 전에 열어 둔 터미널이거나 `~/.zshrc`에 줄이 없어요 | 터미널을 새로 열어요. 그래도 나오면 `touch ~/.zshrc` 뒤에 설치 줄을 다시 쳐요 |
| `=> Profile not found.` | nvm이 줄을 적을 설정 파일이 없었어요 | `touch ~/.zshrc`를 치고 설치 줄을 한 번 더 쳐요 |
| `check.sh: No such file or directory` | 파일이 다른 폴더에 있어요 | `cd ~/setup` 뒤에 다시 쳐요 |
| `Username for 'https://github.com':` | 브라우저 로그인 준비가 안 됐어요 | Ctrl+C로 나와서 실습 3의 GCM 준비부터 해요 |
| `Password authentication is not supported for Git operations.` | 비밀번호 자리에 GitHub 비밀번호를 넣었어요 | GCM을 준비하고 다시 push해요 |
| `firebase-tools no longer supports Java version before 25` | Java가 낮아요 | 실습 6대로 25를 깔고 새 터미널을 열어요 |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
examples/check.sh      수강생이 받는 점검 스크립트 (읽기만 해요)
slides/                한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/demo.py          출력을 실제로 실행해 out/에 남겨요
tools/gen.py           모든 장 생성 (out/의 출력을 읽어요)
dev-setup-slides.html  배포용 HTML
```

공용 도구는 맨 위 [tools/](../../tools)에 있어요. 명령은 이 폴더에서 쳐요.

```bash
python3 tools/demo.py /tmp/dev-setup-lab
python3 tools/gen.py slides
node ../../tools/build_player.js slides dev-setup-slides.html
```

출력은 2026-12-23에 macOS에서 `HOME`과 `PATH`를 작업 폴더로 바꿔 실행했어요. `check.sh`는 bash 3.2.57과 zsh에서 같은 결과가 나와야 통과해요.

- 새로 설치하지 않으려고 GCM 3.0.2와 JDK 25.0.5.1은 버전만 답하는 가짜 명령으로 돌렸어요. Git이 없는 경우는 `xcode-select`가 실패하게 바꿔 만들었어요.
- push는 이 컴퓨터의 빈 저장소로, 비밀번호 거절은 같은 답을 돌려주는 로컬 서버로 돌리고 주소만 `github.com`으로 맞췄어요.
- Windows는 영어 Windows Server 2025의 Git Bash에서 `check.sh`와 실습 5, 6의 `winget` 줄을 돌려 확인했어요. Mac의 설치 명령과 GitHub 로그인은 실행하지 않고 공식 문서와 각 강의의 글자를 따랐어요.

2026-12-23에 확인한 버전은 Git for Windows 2.56.1, VS Code 1.151, GCM 3.0.2, nvm 0.42.0, nvm-windows 2.1.0, Node 26.15.1(LTS)이에요. 확인한 문서는 [Git](https://git-scm.com/install), [VS Code](https://code.visualstudio.com/docs/setup/setup-overview), [Node.js](https://nodejs.org/en/download), [nvm](https://github.com/nvm-sh/nvm), [nvm-windows](https://docs.nvm-windows.com/install/installers), [Firebase 에뮬레이터](https://firebase.google.com/docs/emulator-suite/install_and_configure), [GitHub 로그인 기억](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git)이에요.

</details>

---

<!-- curriculum:nav -->

[커리큘럼](../../README.md) · [번외 목록](../README.md)

<!-- /curriculum:nav -->
