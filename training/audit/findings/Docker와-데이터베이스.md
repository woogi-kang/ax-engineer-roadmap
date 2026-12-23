# Docker와 데이터베이스 결함 기록

교안 전체 조사 1단계 기록이에요. 등급과 판정 기준은 [판정 기준](../RUBRIC.md)에 있어요. 줄 번호는 조사를 시작한 커밋(fc011d4a) 기준이에요.

| 교안 | 실행 확인 | 심각 | 큼 | 작음 | 판정 |
| --- | --- | ---: | ---: | ---: | --- |
| 컨테이너 실행하기 (`training/29-docker-basics`) | 미실행 | 1 | 3 | 7 | 보강 |
| 볼륨과 Docker Compose (`training/30-docker-image`) | 일부 | 1 | 1 | 3 | 보강 |
| 웹 서버와 리버스 프록시 (nginx) (`training/31-nginx-basics`) | 미실행 | 0 | 2 | 3 | 보강 |
| 데이터베이스 기초 (`training/32-database-basics`) | 일부 | 1 | 0 | 5 | 보강 |
| MySQL 컨테이너 실행하기 (`training/33-docker-mysql`) | 일부 | 0 | 3 | 4 | 보강 |
| PostgreSQL 컨테이너 사용하기 (`training/34-docker-postgres`) | 일부 | 1 | 3 | 5 | 보강 |
| Docker 명령어 정리 (`training/35-docker-cli`) | 일부 | 0 | 3 | 5 | 보강 |

## 컨테이너 실행하기

`training/29-docker-basics` · 판정 `보강` · 실행 확인 `미실행`

실행 메모: Docker 명령은 돌리지 않았어요(이 컴퓨터의 Docker에 다른 사람의 컨테이너가 돌고 있어요). Windows 전용 명령과 설치도 못 했어요. 대신 tools/demo-output.txt를 슬라이드와 대조했고, 설치 조건, WSL, 마크 이름, cask와 winget 이름, 이미지 태그를 공식 문서와 Docker Hub에서 확인했어요. 6번 파이썬 코드는 로컬 3.11.15와 3.14에서 돌려 적힌 SyntaxError와 '라떼: 4500원'을 확인했고, 실습 칸은 빌드된 사이트에서 눌러 봤어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 29-1 · `training/29-docker-basics/practice.json:544`

- 원문: `docker run python:3.11 python -c menu = {\"latte\": 4500};`
- 문제: 실습 칸 python에 38쪽 명령을 그대로 치면 "수업에서 친 명령과 달라요"가 나오고 0/3에서 못 넘어가요. 저장된 정답에 작은따옴표가 빠져 있어요. '명령 보기'도 따옴표 없는 줄을 채워 줘서, 그 줄을 진짜 터미널에 옮기면 문법 오류로 멈춰요. foreground 칸(120줄)도 원인이 같아요. 정답이 `docker run nginx   (3초 뒤 Ctrl+C)`라서 맞는 명령 `docker run nginx`가 틀렸다고 나와요.
- 근거(실행): 빌드된 사이트(/chapters/29-docker-basics/)의 바로 쳐 보기에서 Playwright로 쳤어요. 38쪽 명령은 0/3과 '수업에서 친 명령과 달라요', `docker run nginx`도 0/2와 같은 문구였어요. '명령 보기'로 채워진 줄을 파일에 넣고 `bash -n`을 돌리면 "syntax error near unexpected token `f"라떼: ..."'", `zsh -n`은 parse error예요. 작은따옴표가 있는 줄은 둘 다 통과해요. 원인은 tools/demo.sh의 run()이 `$*`로 명령을 찍어 따옴표를 잃는 것과, 26줄에서 괄호 설명을 명령 줄에 붙인 것이에요.
- 고칠 방법: practice.json의 두 python 명령에 작은따옴표를 되살리고, foreground는 `docker run nginx`만 남긴 뒤 Ctrl+C 설명은 칸 제목이나 안내로 옮겨요. demo.sh의 run()은 `printf '%q '` 대신 원래 명령 글자를 따로 받아 찍게 해요. 실습 칸의 명령을 `bash -n`으로 훑는 검사를 practice-check에 넣으면 다시 안 생겨요.
- 작업 크기: 소
- 재확인: 심각 그대로. 빌드된 사이트에서 README:209의 맞는 명령을 치니 '수업에서 친 명령과 달라요'(0/3)였고, 칸이 알려 주는 명령은 zsh와 bash 모두 구문 오류로 끝났어요. foreground 칸도 `docker run nginx`를 0/2로 거절했고, 이 칸들에는 바로잡는 안내가 없어요.

### 큼 · 29-2 · `training/29-docker-basics/README.md:98`

- 원문: `Windows는 관리자 PowerShell에서 WSL을 먼저 켜고 컴퓨터를 다시 시작해요.`
- 문제: `wsl --install`은 우분투도 같이 설치해요. 우분투가 처음 열리면 영어로 사용자 이름과 비밀번호를 새로 만들라고 하고, 비밀번호는 쳐도 화면에 안 보여요. 해설과 10쪽은 다시 시작하라고만 해서 처음 하는 사람은 무엇을 적을지 모르고 고장으로 여겨요. Windows 수강생이 이 강의에서 처음 만나는 화면이에요.
- 근거(공식문서): https://learn.microsoft.com/en-us/windows/wsl/setup/environment (확인일 2026-12-22): 배포판을 열면 User Name과 Password를 만들라고 하고, 비밀번호를 칠 때 화면에 아무것도 나오지 않는다고 적혀 있어요. https://learn.microsoft.com/en-us/windows/wsl/basic-commands 에는 자동으로 열지 않게 하는 `--no-launch`, 배포판 없이 설치하는 `--no-distribution`이 따로 있어요. 29강 README와 슬라이드, 노트에서 '사용자 이름', 'UNIX', '비밀번호'를 찾으면 0건이에요. Windows에서 직접 돌려 보지는 못했어요.
- 고칠 방법: 10쪽과 README 1번에 '우분투 창이 열리면 새 이름과 비밀번호를 정해요. 비밀번호는 쳐도 안 보여요. Windows 비밀번호와 달라도 돼요' 세 줄과 화면 그림을 넣어요. Docker Desktop만 쓸 거라면 `wsl --install --no-distribution`으로 이 단계를 없앨 수도 있어요. Windows에서 한 번 해 보고 정해요.
- 작업 크기: 소

### 큼 · 29-3 · `training/29-docker-basics/README.md:262`

- 원문: `메뉴가 회사마다 달라서 강사와 같이 해요`
- 문제: 가상화가 '사용 안 함'으로 나오면 해결이 '강사와 같이 해요'에서 끝나요. 혼자 보는 사람은 여기서 멈춰요. BIOS에 들어가는 방법(어느 키, Windows 설정의 고급 시작), 찾을 이름, 바꾼 뒤 다시 볼 곳이 없어요. 8쪽(slides/win-check.html:13)과 노트('수업 시간에 같이 봐요')도 같아요. VT-x와 SVM이라는 이름은 접힌 노트에만 있어요.
- 근거(원문대조): README:262, slides/win-check.html:13~14를 대조했어요. Microsoft는 제조사별 안내로 이어지는 문서를 두고 있어요: https://support.microsoft.com/en-us/windows/experience/enable-virtualization-on-windows (확인일 2026-12-22, 200 응답과 제목 'Enable Virtualization on Windows' 확인).
- 고칠 방법: 설정 > 시스템 > 복구 > 고급 시작으로 UEFI 설정에 들어가는 순서, 찾을 이름(Intel VT-x, Intel Virtualization Technology, SVM Mode), 저장하고 나온 뒤 작업 관리자에서 다시 확인하기를 적고 Microsoft 문서를 걸어요. '강사와 같이 해요'는 빼요.
- 작업 크기: 소

### 큼 · 29-4 · `training/29-docker-basics/slides/port.html:14`

- 원문: `앞에서 -p 없이 만든 web은 지우고 새로 켰어요. 지우는 과정은 5파트에서 봐요.`
- 문제: 슬라이드를 따라 치면 23쪽에서 만든 web이 아직 있어서 29쪽의 `docker run -d --name web -p 8080:80 nginx`가 이름 겹침 오류로 멈춰요. 화면에는 먼저 지우라는 말이 없고 접힌 노트에만 있어요. 지우는 명령 `docker rm`은 34쪽에서 처음 나와요. README 실습 4번은 stop, rm을 먼저 적어서 괜찮아요.
- 근거(원문대조): tools/demo.sh는 29쪽 앞에서 `docker rm web`, `docker stop web`, `docker rm web`(error-rm-running)을 먼저 돌렸어요. web이 있는 채로 같은 명령을 친 실제 기록은 demo-output.txt의 error-name과 35쪽의 `Conflict. The container name "/web" is already in use`예요. Docker는 직접 돌리지 않았어요.
- 고칠 방법: 29쪽 앞에 '포트는 만들 때 정해요. 끄고 지운 뒤 새로 만들어요'와 `docker stop web`, `docker rm web` 두 줄을 넣거나, 34쪽(켜진 채 rm)을 28쪽 앞으로 옮겨요.
- 작업 크기: 소

### 작음 · 29-11 · `training/29-docker-basics/README.md:24`

- 원문: `` `-it`로 우분투 컨테이너 안에 들어가 리눅스 명령을 치고 `exit`로 나와요. ``
- 문제: 이 목표와 Mac 칩에 맞는 설치 파일 고르기(20줄)를 확인하는 문제가 없어요. `exit` 뒤 컨테이너가 꺼진다는 핵심도 묻지 않아요. 우분투 실습 칸은 들어가는 명령 한 줄만 쳐요.
- 근거(원문대조): 확인 문제 17개와 실습 칸 17개를 목표 9개와 대조했어요.
- 고칠 방법: `exit`로 나온 뒤 `docker ps`에 my-server가 보이는지 묻는 문제와 '이 Mac에 관하여' 그림을 보고 설치 파일을 고르는 문제를 넣어요. i2나 w3와 바꿔도 돼요.
- 작업 크기: 소

### 작음 · 29-7 · `training/29-docker-basics/README.md:74`

- 원문: `컨테이너는 상태가 세 가지예요.`
- 문제: 36쪽에서는 포트가 겹쳐 실패한 web2가 `Created` 상태로 남는다고 해요. 세 가지에 없는 상태라 `docker ps -a`를 보고 헷갈려요.
- 근거(원문대조): README:74~80과 slides/err-port.html:9 '실패해도 web2가 Created 상태로 남아서'를 대조했어요. demo-output.txt의 error-port 기록에도 Created가 나와요.
- 고칠 방법: '자주 보는 상태는 세 가지예요'로 바꾸고, 만들었지만 켜지 못한 `Created`를 한 줄 더해요.
- 작업 크기: 소

### 작음 · 29-9 · `training/29-docker-basics/README.md:113`

- 원문: `약관에 Accept를 누른 뒤`
- 문제: Docker Desktop은 직원 250명 초과이거나 연 매출 1천만 달러 초과인 회사에서 업무로 쓰면 유료 구독이 필요해요. 회사 노트북으로 배우는 사람에게 알려 주지 않고 Accept만 누르게 해요. winget으로 설치하면 약관에 자동으로 동의해서 약관 창이 안 뜰 수도 있어요.
- 근거(공식문서): https://docs.docker.com/desktop/setup/install/windows-install/ (확인일 2026-12-22) 맨 위 Docker Desktop terms. winget-pkgs의 Docker.DockerDesktop 4.103.0 설치 목록에 `--accept-license`가 있어요. README 36줄은 관리자 권한만 말해요.
- 고칠 방법: 시작하기 전에 목록에 '개인 학습은 무료예요. 큰 회사에서 업무로 쓰면 유료 구독이 필요해요' 한 줄과 문서 링크를 넣어요.
- 작업 크기: 소

### 작음 · 29-10 · `training/29-docker-basics/README.md:193`

- 원문: `cat /etc/os-release | head -2`
- 문제: '터미널과 Git 1강에서 배운 리눅스 명령을 쳐 보고'라고 했는데 예시에 나온 `|`, `head`, `whoami`는 1강에 없어요. 32쪽 화면도 같아요.
- 근거(원문대조): 01~28강 README와 슬라이드에서 `| head`, `whoami`, '파이프'(셸)를 찾으면 0건이에요. 01강 명령표는 pwd, ls, cd, mkdir, touch, echo, cat, mv, cp, rm뿐이에요.
- 고칠 방법: `cat /etc/os-release`와 `ls`로 바꾸거나, `| head -2`는 앞의 두 줄만 보는 표시라고 한 줄 적어요.
- 작업 크기: 소

### 작음 · 29-6 · `training/29-docker-basics/README.md:227`

- 원문: `docker rmi nginx ubuntu:24.04`
- 문제: 치우기 단계가 6번에서 받은 `python:3.11`, `python:3.12`(하나에 1.62GB)와 그 컨테이너, hello-world를 빼먹었어요. 실습 탭만 보고 끝낸 사람은 3GB 넘게 남아요. 38쪽은 지우라고 말해요.
- 근거(원문대조): README 204~230줄과 slides/x-python.html:9, 11, 12(각 1.62GB, '다 쓰면 docker rmi로 지워요')를 대조했어요.
- 고칠 방법: 6번에서 `--name py311`, `--name py312`를 붙이고 7번에 `docker rm py311 py312`, `docker rmi python:3.11 python:3.12`를 더해요.
- 작업 크기: 소

### 작음 · 29-5 · `training/29-docker-basics/practice.json:7`

- 원문: `"id": "daemon-off"`
- 문제: 실습 칸이 엉뚱한 쪽 제목을 달고 있어요. 엔진 꺼짐 오류(33쪽)가 표지 제목으로 들어가기 파트의 첫 칸에 나오고, restart(25쪽)는 23쪽, `-p 8080:80` 켜기(29쪽)는 35쪽 이름 겹침, `-p 8081:80`(30쪽)은 36쪽 포트 겹침, 기록(31쪽)은 39쪽에 있어요. `docker rm flamboyant_thompson`, `docker stop web web2`, 아직 안 배운 `curl -sS ...`처럼 수업에 없는 명령도 '수업에서 친 명령'으로 물어요.
- 근거(실행): 사이트에서 칸 17개를 열어 쪽 표시를 읽고, practice.json의 명령을 슬라이드 40장의 글자와 하나씩 견줬어요. 수업 화면에 없는 명령이 6가지예요. site/scripts/practice/build_replay_out.py가 명령이 처음 보이는 쪽을 그대로 칸의 자리로 써서 생겨요.
- 고칠 방법: 칸마다 쪽을 직접 적을 수 있게 demo.sh의 step 이름에 슬라이드 이름을 붙이고, 만드는 스크립트가 그 값을 먼저 쓰게 해요. 수업에 없는 뒷정리 명령은 칸에서 빼요.
- 작업 크기: 중

### 작음 · 29-8 · `training/29-docker-basics/quiz.json:131`

- 원문: `` 태그를 안 쓰면 가장 최신인 `latest`를 받아요. ``
- 문제: `latest`는 태그를 안 썼을 때 붙는 기본 이름이지 '가장 최신'이라는 보장이 아니에요. 전에 받아 둔 `nginx:latest`가 있으면 새 버전이 나와도 `docker run nginx`는 옛것을 써요. 19쪽도 `latest (최신)`이라고 적었어요.
- 근거(공식문서): https://docs.docker.com/docker-hub/image-library/trusted-content/ (확인일 2026-12-22): 만든 쪽이 기본으로 쓰라고 권하는 이미지에 `latest`를 붙인다고 설명해요. 최신이라고 하지 않아요. slides/hub-tags.html:12도 대조했어요.
- 고칠 방법: '태그를 안 쓰면 기본 태그 `latest`를 받아요. 받아 둔 latest는 저절로 새 버전이 되지 않아요'로 바꾸고 19쪽의 '(최신)'은 '(기본)'으로 바꿔요.
- 작업 크기: 소

## 볼륨과 Docker Compose

`training/30-docker-image` · 판정 `보강` · 실행 확인 `일부`

실행 메모: 5번의 git 세 줄과 `cd cafe`는 작업 폴더에서 그대로 쳐서 실패를 재현했고, compose.yaml은 YAML로 읽히는지 확인했어요. 실습 칸 16개와 '직접 해 보기'는 사이트에서 봤어요. docker 명령은 다른 사람의 컨테이너 때문에 돌리지 않고 tools/out.json 기록과 공식 문서로 대조했어요. GitHub 레포를 만들고 push하는 것은 계정이 필요해서 안 했어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 30-1 · `training/30-docker-image/README.md:199`

- 원문: `git add compose.yaml site`
- 문제: `~/cafe`는 `mkdir`로 만든 보통 폴더예요. `git init`도, GitHub 레포 만들기도, `git remote add origin`도 한 적이 없어서 적힌 세 줄이 첫 줄부터 실패해요. 레포가 안 만들어지니 다음의 친구 `git clone`도 못 해요. 학습 목표 'compose 폴더를 GitHub에 올려'를 이대로는 이룰 수 없어요. 20쪽도 add, commit, push 세 단계만 적고 '2강에서 배운 그대로'라고 해요.
- 근거(실행): 작업 폴더에 `mkdir cafe`, compose.yaml, site/index.html을 만들고 README 199~201줄을 순서대로 쳤어요. 세 줄 모두 `fatal: not a git repository (or any of the parent directories): .git`, 종료 코드 128이에요. `git init`만 더 하면 push에서 `fatal: 'origin' does not appear to be a git repository`가 나와요. 30강 README와 슬라이드에서 `git init`, `git remote`, '레포 만들기'를 찾으면 0건이에요.
- 고칠 방법: 5번 앞부분에 GitHub에서 빈 레포 `cafe` 만들기, `git init`, `git remote add origin https://github.com/kim/cafe.git`를 넣고 02강 해당 절을 걸어요. gh를 배웠으니 `gh repo create cafe --public --source=. --remote=origin`도 돼요. 혼자 하는 사람은 `~/friend` 같은 다른 폴더에 clone하고, 켜기 전에 `docker compose down`으로 8080을 비우라고 적어요.
- 작업 크기: 소
- 재확인: 심각 그대로. 빈 폴더에서 README 199~201줄을 치니 세 줄 모두 `fatal: not a git repository`(128)였고, `git init` 뒤에도 push가 origin이 없다며 멈췄어요. README, 덱, 문제, 실습 칸 어디에도 init, remote, 레포 만들기가 없어서 학습 목표 하나를 적힌 대로는 못 이뤄요.

### 큼 · 30-2 · `training/30-docker-image/README.md:95`

- 원문: `cd cafe`
- 문제: 실습의 첫 명령인데 `cafe` 폴더를 만드는 줄이 README 어디에도 없어요. 실습 탭만 보고 따라 하면 첫 줄에서 막혀요. `mkdir cafe`는 5쪽 슬라이드에만 있어요. 154줄은 '`cafe` 폴더 안에'라고 이미 있는 것처럼 말해요.
- 근거(실행): 새 폴더에서 `cd cafe`를 치면 `cd: no such file or directory: cafe`가 나와요. README에서 `mkdir`를 찾으면 0건이고 slides/ready.html:4에만 있어요.
- 고칠 방법: 1번 맨 앞에 `mkdir cafe`, `cd cafe`, `mkdir site`를 넣고 154줄에서 site 폴더 만들기를 빼요.
- 작업 크기: 소

### 작음 · 30-3 · `training/30-docker-image/README.md:226`

- 원문: `docker volume rm cafe-html site`
- 문제: README 실습만 따라 하면 `site` 볼륨이 없어요. 18쪽의 `./` 빼먹기를 따라 친 사람에게만 있어서, 없는 이름을 지우라는 명령이 돼요.
- 근거(원문대조): README 실습 1~5번에 `-v site:`가 없어요. 229줄은 '오류 장에서 생긴 볼륨'이라고만 해요. Docker는 돌리지 않아서 메시지는 확인하지 못했어요.
- 고칠 방법: `docker volume rm cafe-html`만 두고, `docker volume ls`에 site가 보이면 같이 지우라고 적어요. 실습에 `./` 빼먹기를 한 단계로 넣으면 더 좋아요.
- 작업 크기: 소

### 작음 · 30-5 · `training/30-docker-image/practice.json:35`

- 원문: `"id": "port-busy"`
- 문제: 실습 칸이 다른 쪽에 붙었어요. 6쪽에서 `docker run -d --name web ...`이 성공한 바로 다음 칸이 같은 명령인데 포트 겹침 오류(17쪽)가 나오고 설명이 없어요. 꺼진 컨테이너 exec(17쪽)는 9쪽, `no configuration file provided`(17쪽)는 16쪽, 친구 예제(20쪽)는 18쪽, `docker compose ps`(16쪽)는 23쪽에 있어요.
- 근거(실행): 사이트에서 칸 16개를 열어 쪽 표시와 출력을 읽고 practice.json, 슬라이드 글자와 견줬어요.
- 고칠 방법: 29-5와 같은 방법으로 장면마다 쪽을 직접 정해요.
- 작업 크기: 중

### 작음 · 30-4 · `training/30-docker-image/slides/v-bind.html:13`

- 원문: `VS Code로 site/index.html에 카페라테 한 줄을 더하고 저장해요.`
- 문제: 슬라이드에는 `site/index.html`을 새로 만들라는 장이 없어요. 5쪽에서 빈 site 폴더만 만들고 13쪽에서 한 줄을 더하라고 해요. 빈 폴더를 연결하면 이미지에 있던 환영 페이지도 가려져 볼 파일이 없는데, 볼륨은 비어 있으면 기본 파일이 복사돼요. 이 차이가 해설과 슬라이드에 없어요.
- 근거(공식문서): https://docs.docker.com/engine/storage/bind-mounts/ 는 폴더를 연결하면 컨테이너에 있던 파일이 가려진다고, https://docs.docker.com/engine/storage/volumes/ 는 빈 볼륨이면 그 파일이 볼륨으로 복사된다고 해요(확인일 2026-12-22). slides/ready.html, v-bind.html과 README 154~161줄도 대조했어요. 빈 폴더일 때 화면은 Docker를 돌리지 않아 확인하지 못했어요.
- 고칠 방법: 13쪽 왼쪽에 '먼저 VS Code로 site/index.html을 만들어요'를 넣고, 14쪽 비교표에 '비어 있을 때: 볼륨은 기본 파일이 복사돼요 / 내 폴더는 빈 채로 보여요' 한 줄을 더해요.
- 작업 크기: 소

## 웹 서버와 리버스 프록시 (nginx)

`training/31-nginx-basics` · 판정 `보강` · 실행 확인 `미실행`

실행 메모: docker 명령은 돌리지 않았어요. nginx를 공식 소스로 작업 폴더에만 빌드해 설정을 돌려 보려 했지만 도구 권한 검사에서 막혀서 하지 않았어요. 대신 location, proxy_pass의 /, 301, 제한 시간을 nginx.org 문서와 대조했고, 404, 502, 504, nginx -t 출력은 tools/out.json 기록과 대조했어요. compose.yaml 두 개는 YAML로 읽히는지 확인했고, 실습 칸 32개는 사이트에서 봤어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 큼 · 31-2 · `training/31-nginx-basics/README.md:350`

- 원문: `` `proxy_pass`에 `localhost`를 적었어요. 컨테이너 안의 localhost는 nginx 자신이에요 ``
- 문제: 502는 localhost를 적은 것, 504는 앱이 꺼진 것으로 하나씩 못 박았어요. 하지만 `Connection refused`와 502는 그 주소의 포트에서 아무도 기다리지 않으면 늘 나와요. 29쪽 말대로 whoami 자리에 내 앱을 넣고 앱이 80번이 아닌 포트에서 기다리면 `proxy_pass`에 서비스 이름을 바르게 적어도 502예요. 이 표로는 원인을 못 찾아요. 앱을 stop했을 때 1분 뒤 504가 나온 것도 기록한 환경의 결과라, 다른 Docker에서는 몇 초 만에 502가 나올 수 있어요. 22쪽, 28쪽, 확인 문제 e1 해설도 같은 구분을 써요.
- 근거(원문대조): tools/out.json의 x-local 기록은 8001번에서 기다리는 것이 없을 때 502와 111 Connection refused예요. x-502 기록은 stop 뒤 504와 110 timed out이고, nginx 문서의 proxy_connect_timeout 기본값 60초와 맞아요(https://nginx.org/en/docs/http/ngx_http_proxy_module.html, 확인일 2026-12-22). 컨테이너를 없앤 뒤 `113: No route to host`를 본 공개 글이 검색에 나왔지만 본문은 열지 못했어요. Docker와 nginx를 돌리지 못해 다른 환경의 결과는 확인하지 못했어요. 확인되면 심각으로 올릴 수 있어요.
- 고칠 방법: 표를 기록 문구로 나눠요. `Connection refused`는 '주소는 찾았는데 그 포트에서 기다리는 앱이 없어요(localhost로 적음, 앱 포트가 다름, 앱이 죽음)', `timed out`과 `No route to host`는 '앱 컨테이너가 꺼져 있어요'로 적어요. Docker Desktop에서 `docker compose stop menu`를 한 번 돌려 22쪽 출력도 확인해요.
- 작업 크기: 소

### 큼 · 31-3 · `training/31-nginx-basics/practice.json:399`

- 원문: `"id": "p-closed"`
- 문제: 실습 칸 32개 중 10개쯤이 다른 쪽에 붙어 있고, 같은 명령의 결과가 까닭 없이 달라져요. 14쪽에서 `curl localhost:8001`이 성공한 바로 다음 칸(19쪽 내용)은 같은 명령이 연결 실패예요. 24쪽 `/` 비교 칸들 사이에는 502가 나는 `curl localhost/menu/`(22쪽)가 있는데, 설정을 localhost로 바꿨다는 말이 없어요. 첫 파트의 첫 칸 둘은 표지 제목으로 `/order/` 404와 reload(18쪽)를 물어요. 어떤 설정에서 나온 결과인지가 이 강의의 핵심이라 결과만 보면 규칙을 거꾸로 배워요.
- 근거(실행): 사이트에서 칸 32개를 열어 쪽 표시와 출력을 읽었어요. p-order0, p-reload는 1쪽, p-closed는 14쪽, x-local은 24쪽, x-port, x-port2, r-site는 27쪽, x-local-log는 29쪽, p-curl은 19쪽, p-ls는 12쪽에 있어요. 칸에는 그때의 default.conf가 나오지 않아요.
- 고칠 방법: 장면마다 쪽을 직접 정해 제자리로 옮기고, 설정에 따라 결과가 달라지는 칸(p-order0, p-reload, x-local, x-slash, x-slash-ok, p-closed)에는 그때의 `proxy_pass` 줄이나 상태를 칸 위에 보여 줘요.
- 작업 크기: 중

### 작음 · 31-1 · `training/31-nginx-basics/README.md:378`

- 원문: `cafe 폴더의 컨테이너를 지우고 시작해요`
- 문제: 강사용 안내가 지우는 범위를 줄여 적었어요. /home/kim이 있는 리눅스에서 돌리면 cafe만이 아니라 그 컴퓨터의 컨테이너가 전부 강제로 지워지고 안 쓰는 네트워크도 지워져요. 사이트에서 배우는 수강생은 이 안내를 보지 않아요.
- 근거(원문대조): site/lib/markdown.ts:173이 `## 강사용` 뒤를 잘라요. 빌드된 chapters/31-nginx-basics/index.html에서 '지우고 시작해요'를 찾으면 0건이에요. tools/demo.py의 첫 docker 호출은 fresh()의 `sh("docker rm -f $(docker ps -aq)", HOME)`인데 HOME이 /home/kim으로 박혀 있고 그 앞에 폴더를 만드는 줄이 없어요. 이 맥에서 같은 cwd로 echo만 돌려 보니 FileNotFoundError로 시작도 못 했어요. demo.py 자체는 돌리지 않았어요.
- 고칠 방법: README를 29강, 35강처럼 '모든 컨테이너를 지우니 연습용 환경에서만 돌려요'로 고쳐요. 33강 README:366도 db와 cafe-data만 지운다고 적었는데 demo.py는 모든 컨테이너와 모든 볼륨을 지우니 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각에서 작음으로 바꿈. demo.py가 모든 컨테이너를 지우는 것은 맞고 안내가 틀렸지만, 이 절은 사이트 화면에서 잘려 GitHub의 접힌 강사용 칸에만 있어요. /home/kim이 없는 컴퓨터(맥 포함)에서는 docker 명령이 돌기 전에 오류로 멈춰서, 수강생 기준으로는 작음이에요.

### 작음 · 31-4 · `training/31-nginx-basics/slides/x-port.html:8`

- 원문: `주소에 :8080만 붙이면 나머지는 그대로예요.`
- 문제: `8080:80`으로 바꾼 뒤 끝의 `/`를 빼고 `localhost:8080/menu`를 열면 nginx가 `/menu/`로 옮기라고 답해요. 이때 nginx는 자기가 기다리는 80번을 기준으로 주소를 만들어서 8080이 빠지고, 80번을 쓰던 다른 프로그램으로 갈 수 있어요.
- 근거(공식문서): https://nginx.org/en/docs/http/ngx_http_core_module.html (확인일 2026-12-22): proxy_pass를 쓰는 `/menu/` 같은 location은 끝의 `/`가 없는 요청에 301로 `/`를 붙여 돌려주고, absolute_redirect와 port_in_redirect가 기본으로 켜져 있어요. nginx를 돌리지 못해 Location 값은 확인하지 못했어요.
- 고칠 방법: '주소에 :8080을 붙이고 끝의 /까지 적어요'로 바꿔요.
- 작업 크기: 소

### 작음 · 31-5 · `training/31-nginx-basics/slides/x-port.html:10`

- 원문: `menu와 order는 켜졌는데 web만 Starting에서 멈췄어요.`
- 문제: 같은 장 화면은 Starting이 아니라 `✘ Container cafe-web-1 Error response from daemon`이에요.
- 근거(원문대조): slides/x-port.html:4 화면 글자와 10줄 노트, tools/out.json의 x-port 기록을 대조했어요.
- 고칠 방법: 노트를 'web 줄만 ✘로 끝나고 오류가 나와요'로 고쳐요.
- 작업 크기: 소

## 데이터베이스 기초

`training/32-database-basics` · 판정 `보강` · 실행 확인 `일부`

실행 메모: README의 SQL, 실습 members 답, 오류 다섯 가지를 PGlite(PostgreSQL 19)로 돌렸고 PostgreSQL 쪽 값과 오류 문장이 적힌 대로 나왔어요. MySQL 화면은 Docker를 쓸 수 없어 미실행이고 tools/out.json과 대조했어요.

공통 문제 표시: R1, R2, R3, R4, R6

### 심각 · 32-1 · `training/32-database-basics/slides/r-day.html:15`

- 원문: `진동벨 번호를 id로 쓰면 기본 키가 겹치지 않아요.`
- 문제: 진동벨은 돌려받아 다시 쓰는 번호라서 다음 손님이 또 4번을 받아요. 이 강의는 어제 주문도 표에 남는다고 가르치니, 진동벨 번호를 id로 쓰면 두 번째 4번에서 바로 막혀요. 같은 비유가 README:74 "카페 진동벨 번호와 같아요", 10쪽(slides/f-pk.html:10, 11), quiz.json:29 해설에도 있어요. 수강생은 되풀이해서 쓰는 번호를 기본 키로 골라도 된다고 잘못 판단해요.
- 근거(실행): PGlite에서 25쪽 문장 그대로 `INSERT INTO orders VALUES (4, 'latte', 1), (5, 'tea', 2);`를 넣고, 다음 손님이 진동벨 4번을 받은 상황으로 `INSERT INTO orders VALUES (4, 'mocha', 1);`를 보냈어요. 결과: `duplicate key value violates unique constraint "orders_pkey"`, `Key (id)=(4) already exists.`
- 고칠 방법: id를 "주문 번호(영수증 번호처럼 한 번 쓰면 다시 안 쓰는 번호)"로 바꿔요. 진동벨은 반대 예로 써서 "진동벨 4번은 내일 또 나가요. 기본 키로 쓰면 어떻게 될까요?"를 먼저 예상하게 하고 위 오류를 보여 줘요. README:74, 10쪽, 25쪽, quiz 해설, scope를 같이 고쳐요.
- 작업 크기: 소
- 재확인: 심각 그대로. PGlite에서 25쪽 주문을 넣고 진동벨 4번을 다시 쓴 주문을 넣으니 `duplicate key`, `Key (id)=(4) already exists`로 막혔어요. 25쪽 화면도 진동벨 4번을 id 4로 넣고, 기본 키 열 고르기가 학습 목표인데 바로잡는 말이 강의에 없어요.

### 작음 · 32-4 · `training/32-database-basics/README.md:15`

- 원문: `데이터베이스가 파이썬 변수, 엑셀 파일과 무엇이 다른지 말해요.`
- 문제: 이 목표와 "서버 안에 데이터베이스, 그 안에 표" 구조(README:19)를 확인하는 문제가 없어요. 오류 다섯 가지 가운데 데이터베이스를 고르지 않은 오류와 타입이 안 맞는 오류도 문제에 안 나와요.
- 근거(원문대조): quiz.json 11문제(t1~t3, q1~q3, e1~e3, s1, s2)를 학습 목표 8줄과 하나씩 맞춰 봤어요.
- 고칠 방법: "엑셀 파일을 두 명이 동시에 저장하면" 상황 문제, 서버·데이터베이스·표를 순서대로 놓는 문제, 프롬프트가 `postgres=#`인데 `relation "orders" does not exist`가 난 문제를 더해요.
- 작업 크기: 소

### 작음 · 32-5 · `training/32-database-basics/README.md:33`

- 원문: `이 챕터는 설치하거나 칠 것이 없어요.`
- 문제: 바로 위 사이트 화면에는 직접 치는 칸이 32개 있어서 안내가 어긋나요. README 실습(members 표)도 종이로만 하게 되어 있어 답이 맞는지 돌려 볼 곳이 없어요.
- 근거(원문대조): practice.json 32칸과 README:33, README:135 이하 실습을 대조했어요. training/CLAUDE.md:119는 SQL(32~43)을 PGlite로 실행한다고 적었는데 이 강의에는 PGlite 칸이 없어요. 실습 답은 PGlite에서 모두 적힌 대로 나왔어요.
- 고칠 방법: "설치할 것은 없어요. 아래 칸에서 바로 쳐 봐요"로 바꾸고, members 실습 1~4번을 PGlite 칸으로 넣어요.
- 작업 크기: 중

### 작음 · 32-2 · `training/32-database-basics/README.md:70`

- 원문: `표끼리 번호로 이어 쓸 수 있어서 관계형 데이터베이스(RDB)라고 불러요.`
- 문제: 관계형의 '관계(relation)'는 표끼리 잇는다는 뜻이 아니라 표 자체를 가리키는 말이에요. 7쪽도 같은 설명이에요. 바르게 적으면 README:201의 `relation "orders" does not exist`가 "orders 표가 없어요"라는 뜻인 것도 같이 풀려요. 지금은 이 낱말을 어디서도 설명하지 않아요.
- 근거(공식문서): PostgreSQL 18 문서 2.2 Concepts(https://www.postgresql.org/docs/18/tutorial-concepts.html, 확인일 2026-12-22): "Relation is essentially a mathematical term for table."
- 고칠 방법: "표를 수학에서 relation이라고 불러서 관계형이에요. 표끼리 번호로 이어 쓰는 건 뒤 SQL 강의에서 배워요"로 고치고, `relation "orders" does not exist` 줄에 relation은 표라고 덧붙여요.
- 작업 크기: 소

### 작음 · 32-3 · `training/32-database-basics/practice.json:24`

- 원문: `5 rows in set (0.00 sec)`
- 문제: 5쪽 실습 칸(smallest-my, smallest-pg)은 5행을 보여 주는데 5쪽 슬라이드는 3행이에요. 4번과 5번 주문은 25쪽에서야 넣으니, 5쪽에서 치면 아직 안 배운 두 줄이 섞여 나와요.
- 근거(원문대조): practice.json 7~46줄(5 rows)과 5쪽 화면(3 rows)을 대조했어요. tools/demo.py는 smallest를 r-day(4번, 5번 넣기) 뒤에 실행해요.
- 고칠 방법: demo.py에서 smallest를 insert2 바로 뒤에 기록하거나, 칸의 출력을 select 장면 것으로 바꿔요.
- 작업 크기: 소

### 작음 · 32-6 · `training/32-database-basics/slides/s-py.html:5`

- 원문: `파이썬 (15, 23)`
- 문제: 옛 폴더 번호가 화면에 남아 있어요. 사이트에서는 파이썬 프로그래밍 4강, 12강이에요.
- 근거(원문대조): 18쪽 화면과 README:30~32의 강의 번호를 대조했어요.
- 고칠 방법: "파이썬 (4강, 12강)"으로 고쳐요.
- 작업 크기: 소

## MySQL 컨테이너 실행하기

`training/33-docker-mysql` · 판정 `보강` · 실행 확인 `일부`

실행 메모: Docker를 쓰지 않기로 해서 컨테이너 명령과 MySQL SQL은 미실행이에요. README 출력은 tools/out.json과 모두 맞았고, 이미지의 환경 변수와 볼륨은 docker-library 원본과 Docker 문서로 확인했어요. 실습 칸 4개는 사이트에서 Chromium으로 쳤어요.

공통 문제 표시: R1, R2, R3, R4, R6, R7

### 큼 · 33-1 · `training/33-docker-mysql/README.md:213`

- 원문: `` 볼륨 없이 켠 컨테이너를 지우면 `/var/lib/mysql`이 같이 지워져요. ``
- 문제: 학습 목표 '컨테이너를 지우면 표가 왜 사라지는지'의 답이 한 강의 안에서 두 가지예요. README:213, 21쪽 그림 '폴더째 같이 지워져요', quiz.json:150 해설은 지워진다고 하고, 21쪽 아래 글과 README:239는 이름 없는 볼륨에 남는다고 해요. 수강생은 표가 지워진 것인지 못 찾는 것인지 헷갈려요.
- 근거(공식문서): docker-library/mysql 8.4 Dockerfile.oracle 117줄 `VOLUME /var/lib/mysql`, docs.docker.com/engine/storage/volumes/의 이름 없는 볼륨 설명(2026-12-22 확인), tools/out.json `vls`의 긴 이름 볼륨 2개로 사실 관계를 확인했어요. 바로잡는 글은 shots/33-docker-mysql/21.jpg 아래쪽 본문('mysql 이미지는 -v를 안 붙여도 이름 없는 볼륨을 스스로 만들어요. 다만 새 컨테이너는 … 예전 표를 못 찾아요')과 README:226~239(`docker volume ls`를 치게 한 뒤 긴 이름을 설명)에 있어요.
- 고칠 방법: "표는 이름 없는 볼륨에 남아 있지만, 새 컨테이너는 새 볼륨을 받아서 못 찾아요. 그래서 이름을 붙여요"로 고쳐요. 21쪽 왼쪽 그림에도 이름 없는 볼륨 두 개를 그리고, 20쪽 뒤에 `docker volume ls`를 먼저 예상하고 확인하는 장면을 넣어요. 30강의 nginx(컨테이너 안에만 있는 파일)와 다른 점도 한 줄 적어요.
- 작업 크기: 중
- 재확인: 심각에서 큼으로 바꿈. 공식 Dockerfile의 `VOLUME /var/lib/mysql` 때문에 README:213과 quiz.json:150의 설명은 틀렸어요. 다만 21쪽 본문과 노트, README:239가 이름 없는 볼륨이 남는다고 화면에서 바로 말해 줘서, 틀린 예측으로 굳기보다 한 강의 안에서 설명이 어긋나는 문제예요.

### 큼 · 33-3 · `training/33-docker-mysql/README.md:216`

- 원문: `docker stop db`
- 문제: 앞 칸에서 `mysql>` 안에 들어가 있는데 나오라는 말 없이 `docker stop db`를 쳐요. 그대로 치면 mysql이 SQL로 받아 `->`만 나와요. README:221에서 224, 231에서 234, 279의 `docker compose down`, 309의 `docker compose down`도 같아요. 문제 해결 표는 `->`에 `;`를 치라고 해서 ERROR 1064로 이어져요.
- 근거(원문대조): README 201~309줄의 명령 칸을 순서대로 이어 봤어요. 2번과 3번 실습에는 `exit`가 있는데 4~6번에는 없어요. `;` 없이 Enter를 치면 `->`가 나온다는 것은 이 강의 tools/out.json의 `semi` 기록에 있어요. Docker는 돌리지 않았어요.
- 고칠 방법: 4~6번 실습의 mysql 칸 끝마다 `exit`를 넣고, 명령 칸 위에 "내 터미널(`~ $`)에서 쳐요"를 적어요.
- 작업 크기: 소

### 큼 · 33-2 · `training/33-docker-mysql/practice.json:53`

- 원문: `"id": "early"`
- 문제: 바로 쳐 보기 칸이 엉뚱한 쪽에 붙어 제목과 반대 결과를 보여 줘요. 9쪽 "들어가요" 칸은 ERROR 2002, 27쪽 "아직 준비 중이라 접속이 안 돼요" 칸은 접속 성공, 28쪽 "Access denied" 칸은 SHOW DATABASES 성공이에요. 35쪽 요약에는 똑같은 접속 명령만 치는 칸이 여섯 개 있어요. 게다가 접속 명령 한 줄만 치면 SQL까지 다 나와서, 이 강의의 중심인 CREATE, INSERT, SELECT를 직접 칠 칸이 하나도 없고 10~15쪽에는 칸이 없어요.
- 근거(실행): 사이트(127.0.0.1:4178)를 Chromium으로 열어 칸 early, enter, show, dup을 쳤어요. 순서대로 `ERROR 2002 … Can't connect`, `mysql>` 접속 성공, 데이터베이스 목록, 치지도 않은 `INSERT … ERROR 1062`가 나왔어요. 원인은 site/scripts/practice/build_replay_out.py:66이 같은 명령이 적힌 첫 쪽에 칸을 붙이기 때문이에요.
- 고칠 방법: out.json 장면마다 쪽 번호를 적고, mysql 안의 장면은 32강의 build_replay_db.py처럼 `mysql>` 줄마다 나눠 직접 치게 해요. 34, 35강과 같은 생성기라 한 번에 고쳐요.
- 작업 크기: 중

### 작음 · 33-4 · `training/33-docker-mysql/README.md:205`

- 원문: `docker exec -it db mysql -u root -p cafe`
- 문제: `docker run` 바로 다음 줄이 접속이라 칸을 한꺼번에 붙여 넣으면 ERROR 2002가 나요. README:162~164, 267~269, 304~306도 같아요. 기다리라는 말은 README:221에만 있고, 새 볼륨으로 켤 때마다 다시 기다려야 한다는 말은 없어요.
- 근거(원문대조): 이 강의 tools/out.json의 `early` 기록이 켜자마자 들어가서 ERROR 2002가 난 화면이에요. README:334에 해결 방법은 있어요.
- 고칠 방법: 접속 줄 앞에서 칸을 나누고 "`docker logs db`에 `port: 3306`이 보이면"을 넣어요.
- 작업 크기: 소

### 작음 · 33-6 · `training/33-docker-mysql/slides/cmp.html:5`

- 원문: `30, 31 · nginx`
- 문제: 25쪽 표 머리와 README:342 "32에서 봤어요"에 옛 폴더 번호가 남아 있어요.
- 근거(원문대조): 25쪽 화면과 README:342를 과목 안 번호(2강, 3강, 5강, 4강)와 대조했어요.
- 고칠 방법: "2강, 3강 · nginx", "5강 · MySQL", "4강에서 봤어요"로 고쳐요.
- 작업 크기: 소

### 작음 · 33-5 · `training/33-docker-mysql/slides/r-run.html:21`

- 원문: `오늘은 컨테이너 안에서 접속해서 -p가 없어도 되지만, 나중에 내 컴퓨터의 파이썬 앱이 붙을 때 필요해서 미리 열어 둬요.`
- 문제: `-p 3306:3306`은 내 컴퓨터만이 아니라 같은 와이파이의 다른 기기에도 열려요. 비밀번호는 교안에 적힌 cafe1234예요. 필요 없는 문을 미리 열어 두면서 그 범위를 알려 주지 않아요. 29~31강 README에도 이 설명이 없고, 34강과 35강의 5432도 같아요.
- 근거(공식문서): Docker 문서 Port publishing(https://docs.docker.com/engine/network/port-publishing/, 확인일 2026-12-22): "Publishing container ports is insecure by default." `127.0.0.1`을 앞에 붙이면 내 컴퓨터에서만 들어올 수 있다고 적혀 있어요.
- 고칠 방법: 데이터베이스는 `-p 127.0.0.1:3306:3306`으로 적고 "내 컴퓨터에서만 열려요"를 한 줄 넣어요. 33~35강과 뒤 백엔드 강의를 같이 바꿔요.
- 작업 크기: 중

### 작음 · 33-7 · `training/33-docker-mysql/slides/x-port.html:6`

- 원문: `내 컴퓨터에 MySQL을 직접 설치해 둬도 같은 오류가 나요.`
- 문제: 직접 설치한 MySQL과 겹칠 때는 문장이 다를 수 있어요. 교안의 `port is already allocated`만 찾는 수강생은 다른 문장을 보고 막혀요. `docker ps`에도 안 보여요. README:337도 같아요.
- 근거(공식문서): Docker 문서(https://docs.docker.com/desktop/troubleshoot-and-support/troubleshoot/topics/, 확인일 2026-12-22)는 다른 프로그램이 포트를 쓸 때 `Bind for 0.0.0.0:8080 failed: port is already allocated`나 `listen tcp:0.0.0.0:8080: bind: address is already in use`가 나온다고 적어요. 직접 설치한 서버로 재현하지는 않았어요.
- 고칠 방법: "직접 설치한 MySQL이면 `address already in use`로 나오기도 해요. `docker ps`에는 안 보이니 설치한 MySQL을 끄거나 3307을 써요"를 더해요.
- 작업 크기: 소

## PostgreSQL 컨테이너 사용하기

`training/34-docker-postgres` · 판정 `보강` · 실행 확인 `일부`

실행 메모: orders, menu, app 계정 SQL은 PGlite로 돌려 값과 권한 오류를 확인했어요. Docker, psql 백슬래시 명령, 볼륨은 Docker를 쓰지 않기로 해서 미실행이고 tools/out.json과 대조했어요. 이미지의 볼륨 자리와 로그는 docker-library 원본으로 확인했고, 실습 칸 6개는 사이트에서 쳤어요.

공통 문제 표시: R1, R2, R3, R4, R7

### 심각 · 34-1 · `training/34-docker-postgres/slides/v-gone.html:9`

- 원문: `컨테이너를 지우면 그 안의 데이터 폴더도 같이 지워져요.`
- 문제: postgres:18 이미지는 -v가 없어도 /var/lib/postgresql에 이름 없는 볼륨을 만들고 `docker rm`은 그 볼륨을 남겨요. 데이터는 디스크에 있고 새 컨테이너가 새 볼륨을 받아서 안 보이는 거예요. 22쪽 "docker rm 하면 이 폴더도 같이 지워져요"(slides/v-why.html:11)와 노트(16줄)도 같은 말을 해요. 33강과 달리 이름 없는 볼륨 이야기가 README와 슬라이드 어디에도 없어요. 32쪽처럼 `docker volume ls`를 치면 설명 없는 긴 이름이 같이 나와요.
- 근거(공식문서): 1) docker-library/postgres 18/trixie Dockerfile 200줄 `VOLUME /var/lib/postgresql`(https://github.com/docker-library/postgres/blob/master/18/trixie/Dockerfile). 2) Docker 문서 Volumes(https://docs.docker.com/engine/storage/volumes/)는 이름 없는 볼륨이 컨테이너를 지워도 남는다고 적어요. 확인일 2026-12-22. 3) tools/out.json의 `v-anon`은 컨테이너를 지운 뒤 긴 이름의 볼륨 4개를 보여 주고, tools/demo.py:120이 그걸 지운 다음 화면을 찍었어요.
- 고칠 방법: "데이터는 이름 없는 볼륨에 남지만 새 컨테이너는 못 찾아요"로 고치고, 이미 기록해 둔 `v-anon` 화면을 21쪽과 22쪽 사이에 넣어요. README 4번에 긴 이름 볼륨이 무엇이고 어떻게 지우는지 적어요.
- 작업 크기: 중
- 재확인: 심각 그대로. postgres 18 공식 Dockerfile 200줄이 `VOLUME /var/lib/postgresql`이라 `docker rm`으로는 데이터 폴더가 지워지지 않아요. 33강과 달리 바로잡는 말이 없고, 제작 기록 out.json의 `v-anon`에 남은 볼륨 4개는 demo.py가 지운 뒤 화면을 찍어서 수강생에게 안 보여요.

### 큼 · 34-3 · `training/34-docker-postgres/README.md:34`

- 원문: `터미널은 macOS 터미널이나 Windows Git Bash를 써요.`
- 문제: 30강과 33강은 Windows Git Bash에서 새 창마다 `export MSYS_NO_PATHCONV=1`을 먼저 치라고 하는데 34강에는 README와 슬라이드 어디에도 없어요. README:197 `-v pg-data:/var/lib/postgresql`과 22쪽 `ls /var/lib/postgresql`은 Git Bash가 경로를 `C:/Program Files/Git/…`으로 바꿔요. 새 창에서 따라 하는 Windows 수강생은 볼륨 실습에서 이유를 모른 채 막혀요. 문제 해결 표에도 없어요.
- 근거(공식문서): `grep -rn MSYS`로 34강 폴더 전체를 찾으면 0건이에요. 30강 README:34~36, 253과 33강 README:32, 35강 README:33에는 있어요. Docker 문서(https://docs.docker.com/desktop/troubleshoot-and-support/troubleshoot/topics/, 확인일 2026-12-22)의 'Docker commands failing in Git Bash' 항목도 같은 현상과 같은 해결을 적어요. Windows에서 직접 돌려 보지는 못했어요.
- 고칠 방법: README:34에 33강과 같은 한 줄을 넣고, 문제 해결 표에 `C:/Program Files/Git`이 붙는 줄을 더해요.
- 작업 크기: 소

### 큼 · 34-4 · `training/34-docker-postgres/README.md:205`

- 원문: `docker stop pg`
- 문제: 바로 앞 글에서 `docker exec -it pg psql …`로 들어가 SELECT를 쳤는데 `\q`로 나오라는 말 없이 `docker stop pg`를 쳐요. 그대로 치면 psql이 SQL로 받아 `shop-#`만 나와요. README:200의 "주문을 넣은 뒤, `docker stop pg`"와, 237에서 psql에 들어간 뒤 262의 `docker compose down -v`도 같아요.
- 근거(원문대조): README 192~264줄의 명령을 순서대로 이어 봤어요. 2번과 3번 실습 끝에는 `\q`가 있고 4번과 5번에는 없어요. `;` 없이 Enter를 치면 `shop-#`가 되는 것은 tools/out.json의 `s-semi` 기록에 있어요. Docker는 돌리지 않았어요.
- 고칠 방법: 4번과 5번의 psql 단계 끝에 `\q`를 넣고, 다음 칸 위에 "내 터미널에서 쳐요"를 적어요.
- 작업 크기: 소

### 큼 · 34-2 · `training/34-docker-postgres/practice.json:450`

- 원문: `"id": "s-db"`
- 문제: 바로 쳐 보기 칸이 엉뚱한 쪽에 붙어 있어요. 9쪽 "psql을 열어요"의 첫 칸은 접속 실패, 12쪽 "\c shop으로 옮기면"은 shop이 없다는 오류예요. 데이터베이스 만들기, 표 만들기, INSERT, DROP, 계정 만들기 칸은 모두 21쪽 "지우면 같이 사라져요"에 몰려 있어요. 접속 명령 한 줄만 치면 SQL과 백슬래시 명령까지 다 나와서 이 강의의 중심인 psql 안의 명령은 직접 칠 수 없어요.
- 근거(실행): 사이트를 Chromium으로 열어 early, enter, g-gone, g-gone2, s-table, s-drop을 쳤어요. 12쪽 g-gone은 `FATAL:  database "shop" does not exist`, 21쪽 s-table은 치지 않은 CREATE TABLE, \dt, \d orders 결과가 한꺼번에 나왔어요. 원인은 33-2와 같은 build_replay_out.py:66이에요.
- 고칠 방법: 33-2와 같이 장면마다 쪽 번호를 적고, psql 장면은 `postgres=#`, `shop=#` 줄마다 나눠 SQL과 백슬래시 명령을 직접 치게 해요.
- 작업 크기: 중

### 작음 · 34-5 · `training/34-docker-postgres/README.md:115`

- 원문: `` `docker logs pg`의 마지막 줄이 `database system is ready to accept connections`이면 들어가요. ``
- 문제: 8쪽과 확인 문제 k2는 처음 켤 때 첫 번째 ready 줄은 준비용 서버 것이라 두 번째를 기다리라고 해요. README만 보면 첫 번째 줄에 들어갈 수 있어요. README:236~237, 263~264의 compose 칸도 켜자마자 접속해서 27쪽과 같은 connection failed가 날 수 있어요.
- 근거(원문대조): README:115와 quiz.json k2의 정답 보기, tools/out.json의 `logs`(ready 줄 두 번)와 `early`(접속 실패)를 대조했어요.
- 고칠 방법: "처음 켤 때는 ready 줄이 두 번 나와요. 두 번째가 보이면 들어가요"로 고치고, compose 칸은 `docker compose logs pg` 확인 뒤 접속하게 나눠요.
- 작업 크기: 소

### 작음 · 34-6 · `training/34-docker-postgres/slides/e-init.html:11`

- 원문: `앞 장 끝에서 down -v로 볼륨을 지웠으니 데이터 폴더가 비어 있어요.`
- 문제: 32쪽에는 `down -v`를 치는 장면이 없고 "down -v는 연습을 끝낼 때만 쳐요"라고 적혀 있어요. 슬라이드 순서대로 `up -d`만 치면 예전 볼륨이 남아 menu 표가 안 생겨요. README 6번에는 `down -v`가 있어요.
- 근거(원문대조): 32쪽(slides/e-day.html)과 33쪽 화면의 명령을 README:261~265와 대조했어요.
- 고칠 방법: 33쪽 터미널 첫 줄에 `docker compose down -v`를 넣어요. `e-down` 기록이 이미 있어요.
- 작업 크기: 소

### 작음 · 34-9 · `training/34-docker-postgres/slides/r-pull.html:8`

- 원문: `PostgreSQL 팀과 Docker가 함께 관리해요`
- 문제: postgres 공식 이미지는 PostgreSQL 개발팀이 아니라 Docker 쪽 커뮤니티가 관리해요.
- 근거(공식문서): docker-library/docs의 postgres/maintainer.md(https://github.com/docker-library/docs/blob/master/postgres/maintainer.md, 확인일 2026-12-22)에 관리자가 "the PostgreSQL Docker Community"로 적혀 있어요.
- 고칠 방법: "PostgreSQL Docker 커뮤니티가 관리해요"로 고쳐요.
- 작업 크기: 소

### 작음 · 34-7 · `training/34-docker-postgres/slides/u-roles.html:14`

- 원문: `일반 계정에 표를 쓸 권한을 주는 법은 다음에 배워요.`
- 문제: 뒤 강의에 GRANT를 가르치는 곳이 없어요. 여기서 만든 app 계정은 표를 만들지도 읽지도 못해서, "앱이 쓸 계정은 일반 계정으로 만들어요"를 따라 하면 쓸 수 없는 계정이 돼요.
- 근거(실행): PGlite에서 `CREATE USER app …; SET ROLE app;` 뒤 `CREATE TABLE t (id INT);`는 `permission denied for schema public`, `SELECT * FROM orders;`는 `permission denied for table orders`가 났어요. training 전체 README에서 GRANT나 CREATE USER를 다루는 곳은 33, 34강뿐이고 둘 다 scope에서 GRANT를 뺐어요.
- 고칠 방법: "권한 주기(GRANT)는 이 과정에서 다루지 않아요"로 사실대로 고치거나, 데이터베이스 강의 한 곳에 `GRANT` 짧은 절을 만들고 그 강의 번호를 적어요.
- 작업 크기: 소

### 작음 · 34-8 · `training/34-docker-postgres/slides/x-port.html:8`

- 원문: `PostgreSQL을 컴퓨터에 직접 설치해 둔 사람도 같은 오류를 만나요.`
- 문제: 직접 설치한 서버와 겹치면 `address already in use` 계열 문장이 나올 수 있어요. README:320도 `port is already allocated`만 적었어요.
- 근거(공식문서): Docker 문서(https://docs.docker.com/desktop/troubleshoot-and-support/troubleshoot/topics/, 확인일 2026-12-22)는 두 가지 문장을 같이 적어요. 직접 설치한 서버로 재현하지는 않았어요.
- 고칠 방법: 33-7과 같은 문장을 더해요.
- 작업 크기: 소

## Docker 명령어 정리

`training/35-docker-cli` · 판정 `보강` · 실행 확인 `일부`

실행 메모: shop_demo.sql의 표와 INSERT는 PGlite로 돌려 다섯 행과 NOT NULL 오류를 확인했어요. docker와 compose 명령은 Docker를 쓰지 않기로 해서 미실행이고 tools/out.json과 대조했어요. 실습 칸 8개는 사이트에서 쳤어요. shop_demo.sql 내려받기 링크는 200이에요.

공통 문제 표시: R1, R2, R3, R4, R6, R7

### 큼 · 35-2 · `training/35-docker-cli/README.md:33`

- 원문: `` 6강의 `pg` 컨테이너가 켜져 있으면 5432번이 겹치니 `docker stop pg`로 먼저 꺼요. ``
- 문제: 6강 README를 끝까지 따라 하면 남아 있는 것은 `pg`가 아니라 compose로 켠 `cafe-pg-pg-1`이에요. `docker stop pg`는 No such container가 나오고, 다음 `docker run … -p 5432:5432`는 포트 겹침으로 막혀요. 그 컨테이너가 남아 있으면 README:221의 `docker rmi postgres:18`도 거절돼요. 34강 README 6번에는 마무리 `down`이 없어요.
- 근거(원문대조): 34강 README:262~264의 마지막 명령이 `docker compose up -d`와 조회이고 그 뒤에 끄는 명령이 없어요. 컨테이너 이름은 34강 out.json `c-ps`에 `cafe-pg-pg-1`로 찍혀 있어요. 포트 겹침은 34강 `u-port`, 쓰는 이미지 삭제 거절은 35강 `rmi-used` 기록에 있어요. Docker는 돌리지 않았어요.
- 고칠 방법: 34강 README 6번 끝에 `docker compose down -v`를 넣어요. 35강 README:33은 "`docker ps`로 5432를 쓰는 컨테이너를 보고, `pg`면 `docker stop pg`, `cafe-pg-pg-1`이면 `~/cafe-pg`에서 `docker compose down`"으로 고쳐요.
- 작업 크기: 소

### 큼 · 35-3 · `training/35-docker-cli/practice.json:33`

- 원문: `docker run -d --name my-pg -e POSTGRES_PASSWORD=admin1234 -p 5432:5432 postgres:18`
- 문제: 슬라이드와 README의 비밀번호는 cafe1234인데 실습 칸과 quiz.json:9는 예전 값 admin1234예요. 화면 명령을 그대로 치면 "수업에서 친 명령과 달라요"로 거절돼요. 칸 자리도 어긋나요. 5쪽에는 같은 명령 칸이 셋인데 하나는 이름 겹침 오류이고, 33쪽 "compose로 같은 일을 해요"에는 똑같은 `docker compose up -d` 칸이 다섯 개 이어지면서 그중 셋이 이유 없이 YAML 오류를 내요. 24쪽 YAML 오류 장과 7쪽 줄 나누기 장에는 칸이 없어요.
- 근거(실행): 사이트를 Chromium으로 열어 5쪽 칸에 슬라이드 명령(cafe1234)을 쳤더니 0/1에 머물고 "수업에서 친 명령과 달라요. 철자와 띄어쓰기를 확인해 봐요."가 나왔어요. 33쪽 y-tab, y-mix, y-colon은 같은 명령에 go-yaml 오류 세 가지를 냈어요. tools/out.json은 cafe1234라서 practice.json이 옛 기록으로 만들어진 뒤 갱신되지 않은 상태예요.
- 고칠 방법: 지금 out.json으로 practice.json을 다시 만들고 quiz.json:9를 cafe1234로 고쳐요. 장면마다 쪽 번호를 적고(33-2와 같은 도구), YAML 오류 칸은 24쪽에 두고 어떤 파일로 쳤는지 같이 보여 줘요.
- 작업 크기: 중

### 큼 · 35-1 · `training/35-docker-cli/slides/e-clean.html:13`

- 원문: `빈 ps -a, 빈 volume ls, 빈 images가 다 지운 모습이에요.`
- 문제: 따라 하면 `docker volume ls`가 비지 않아요. README 1번에서 -v 없이 켠 my-pg를 3번에서 지우면 이름 없는 볼륨이 남고, 33강과 34강에서 남은 것도 있어요. README:202~204와 219~220, 19쪽, 21쪽, 29쪽, 34쪽 화면은 모두 깨끗하게 나와서, 수강생은 긴 이름들을 보고 덜 지웠다고 생각하거나 무엇인지 모른 채 넘어가요. 10쪽 노트 "안의 데이터도 같이 사라져요"와 20쪽 노트 "볼륨 없이 지우면 shop_demo 데이터베이스도 같이 사라져요"도 33-1과 같은 설명이에요.
- 근거(원문대조): tools/demo.py:162~163에 "-v 없이 켠 것들이 이름 없는 볼륨을 남겼다, 목록이 잘 읽히게 지운다"는 주석과 `docker volume rm $(docker volume ls -q)`가 있어요. 화면을 찍기 전에 지운 거예요. postgres 18 Dockerfile 200줄 `VOLUME /var/lib/postgresql`과 34강 out.json `v-anon`(긴 이름 4개)이 같은 결과를 보여 줘요. Docker는 돌리지 않았어요.
- 고칠 방법: 볼륨 파트 첫 장에 긴 이름이 섞인 실제 `docker volume ls`를 보여 주고, 무엇이 만들었는지와 `docker volume rm 이름`으로 지우는 법을 적어요. 34쪽은 "긴 이름이 남아 있으면 -v 없이 켰던 것"을 덧붙여요.
- 작업 크기: 중

### 작음 · 35-8 · `training/35-docker-cli/README.md:21`

- 원문: `` `docker run`의 옵션을 `compose.yaml`의 칸으로 옮기고 ``
- 문제: 옵션과 칸을 짝짓는 문제와 `docker compose config`를 언제 쓰는지 묻는 문제가 없어요. 25쪽 표를 읽고 끝나서 직접 옮겨 보는 실습도 없어요.
- 근거(원문대조): quiz.json 17문제와 practice.json 81칸을 학습 목표 7줄과 맞춰 봤어요. YAML 문제는 y1, y2이고 compose 문제는 y3, s1, s3뿐이에요.
- 고칠 방법: `docker run -d --name web -p 8080:80 -v ./site:/usr/share/nginx/html nginx`를 주고 compose.yaml 빈칸을 채우는 문제를 넣어요.
- 작업 크기: 소

### 작음 · 35-4 · `training/35-docker-cli/README.md:155`

- 원문: `docker exec -i my-pg psql -U postgres < shop_demo.sql`
- 문제: 새 볼륨으로 켠 바로 다음 줄에 SQL을 넣어요. 칸을 한꺼번에 붙여 넣으면 서버가 준비되기 전이라 접속 오류가 나요. README:190~192의 compose 칸도 같아요. 문제 해결 표에는 이 오류가 없어요. README:105의 "ready가 보이면 준비가 끝났어요"도 처음 켤 때 ready가 두 번 나온다는 34강 설명과 달라요.
- 근거(원문대조): tools/demo.py:168은 같은 자리에서 `ready()`로 준비될 때까지 기다린 뒤 넣어요. 켜자마자 접속해서 실패한 화면은 34강 out.json `early`에 있어요.
- 고칠 방법: `docker run`과 `docker exec` 사이에서 칸을 나누고 `docker logs --tail 3 my-pg`로 확인하게 해요. 문제 해결 표에 `connection to server on socket … failed`를 더해요.
- 작업 크기: 소

### 작음 · 35-5 · `training/35-docker-cli/slides/c-config.html:13`

- 원문: `순서도 이름순으로 바뀌어요.`
- 문제: 같은 쪽 화면은 container_name, environment, image, networks, volumes, ports 순서라 이름순이 아니에요. "내가 적은 칸은 그대로 있고"도 ports와 volumes가 여러 줄로 펼쳐진 화면과 달라요.
- 근거(원문대조): tools/out.json `c-config` 기록과 26쪽 노트를 대조했어요. volumes가 ports보다 먼저 나와요.
- 고칠 방법: "적은 순서와 다르게 나올 수 있고, 짧게 적은 ports와 volumes는 펼쳐서 보여 줘요"로 고쳐요.
- 작업 크기: 소

### 작음 · 35-7 · `training/35-docker-cli/slides/i-state.html:22`

- 원문: `설정을 바꾼 뒤에 다시 읽게 할 때 써요.`
- 문제: compose.yaml이나 `-e`를 고친 뒤 restart를 쳐도 새 값은 적용되지 않아요. 이 강의는 바로 뒤에서 compose.yaml을 고치고 `docker compose restart`를 가르치는데(28쪽, 38쪽) 이 차이를 말하지 않아서, 고친 비밀번호나 포트가 restart로 바뀐다고 생각하기 쉬워요.
- 근거(공식문서): Docker 문서 docker compose restart(https://docs.docker.com/reference/cli/docker/compose/restart/, 확인일 2026-12-22): compose.yml을 바꿔도 이 명령을 실행한 뒤 반영되지 않는다고 적고, 환경 변수를 예로 들어요.
- 고칠 방법: "컨테이너 안 설정 파일(nginx.conf)을 고쳤을 때는 restart, compose.yaml을 고쳤을 때는 `docker compose up -d`"로 나눠 적고 28쪽과 치트시트에도 한 줄 넣어요.
- 작업 크기: 소

### 작음 · 35-6 · `training/35-docker-cli/slides/v-rm.html:6`

- 원문: `-v 뒤에 오는 것 두 가지 (30에서 배웠어요)`
- 문제: 옛 폴더 번호가 화면에 남아 있어요.
- 근거(원문대조): 21쪽 화면과 노트("2강에서 배운")를 대조했어요.
- 고칠 방법: "(2강에서 배웠어요)"로 고쳐요.
- 작업 크기: 소
