# 번외 개발 환경 한 번에 준비하기 범위

번외 `extras/dev-setup`(개발 환경 한 번에 준비하기)은 여러 강의에 흩어진 설치를 한 자리에 모으고, 어느 강의 전에 무엇까지 있으면 되는지 보여 주는 번외예요. 첫 강의를 앞둔 사람이 혼자 따라 하는 자료라서 01~05의 명령을 이미 안다고 보지 않아요. `mkdir` `cd` `cat` `echo` `>>`는 처음 나올 때 한 줄로 뜻을 적고 01로 링크해요.

## 끝나면 할 수 있는 일

- Git, VS Code, Node(nvm), JDK 25를 깔고 버전을 확인해요.
- GitHub에 가입하고 첫 push에서 브라우저 로그인을 마쳐요.
- `~/.zshrc`가 언제 읽히는 파일인지 말하고, 설치한 뒤 터미널을 새로 여는 까닭을 설명해요.
- 받은 스크립트를 열어 읽은 뒤 실행해요. `check.sh`의 결과에서 지금 채울 것과 나중에 채울 것을 가려요.

## 다루는 것

- `command not found`는 터미널이 정해진 폴더(PATH)에서 그 이름을 못 찾았다는 뜻이에요. 설치 안 함, 설치 전에 열어 둔 터미널, 설정 파일에 줄이 없음 세 가지로 나눠요.
- 점검 스크립트 `examples/check.sh`. 받기(`curl -O`), 읽기(`cat`), 실행하기(`bash check.sh`)를 따로 해요. 읽기만 하고 설치나 수정은 하지 않아요. 결과는 있음, 없음, 낮음 세 가지예요.
- 준비 시점은 강의의 실제 준비물에서 가져와요. 첫날 Git(1강)과 VS Code(6강), 첫 push 전 이름과 메일, 브라우저 로그인(2강), uv(10강), gh(12강), Node(자바스크립트 1강, 66), nvm(React 1강, 80), JDK 25(Firebase 1강, 117)예요. Docker Desktop(29)과 Ollama(138)는 그 강의에서 설치한다고 표에만 적어요.
- 설치 명령과 화면 이름은 01, 02, 05, 09, 11, 80, 117과 글자까지 같게 적고 링크해요. 02의 Git Credential Manager, 80의 `touch ~/.zshrc`와 nvm-windows 2.x, 117의 `temurin@25`와 `EclipseAdoptium.Temurin.25.JDK`를 따라요.
- nvm 설치 줄 `curl -o- 주소 | bash`를 받기와 실행으로 풀어 봐요. 실행하기 전에 같은 파일을 받아 `~/.zshrc`에 무엇을 적는지 읽어요.

## 다루지 않는 것

- PATH를 손으로 고치기, `export PATH`, `.zprofile`과 `.zshenv`의 차이, `source`, alias, oh-my-zsh, 셸 스크립트 문법(조건문과 함수는 읽기만 해요).
- SSH 키와 토큰 붙여 넣기, 2단계 인증 설정 방법, `gh auth login`의 질문 순서(11에서 다뤄요).
- Git 명령의 뜻(02), Git Graph와 Python 확장(05, 10), `.nvmrc`와 버전 바꾸기(80), Docker와 WSL 2(29), 에뮬레이터 켜기(117).
- 회사 컴퓨터의 프록시와 관리자 권한 문제, Linux 데스크톱 전체 안내. Linux는 Git과 GCM 문서 링크만 둬요.

## 근거

- `check.sh` 출력은 2026-12-23 macOS에서 `tools/demo.py`로 `HOME`과 `PATH`를 작업 폴더로 바꿔 실제로 돌렸어요. bash 3.2.57과 zsh에서 같은 결과가 나와야 통과예요. Windows는 영어 Windows Server 2025의 Git Bash에서 돌렸어요. 한국어 Windows에서는 돌려 보지 못했어요.
- 모두 갖춘 경우는 이 컴퓨터에 없는 Git Credential Manager와 JDK 25를 버전만 답하는 가짜 명령으로 바꿔 돌렸어요. 새로 설치하지 않으려고 이렇게 했고, 해설의 강사용에 밝혀요.
- 설치 방법은 공식 문서(git-scm.com, code.visualstudio.com, nodejs.org, nvm, docs.nvm-windows.com, adoptium.net, firebase.google.com, docs.github.com, brew.sh)와 winget-pkgs 저장소에서 2026-12-23에 확인했어요. nvm-windows와 JDK 25의 `winget` 줄은 Windows에서 실행했고, Mac의 설치 명령은 실행하지 않았어요.
