# 내 개발 서버 한 벌 띄우기

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| Docker와 데이터베이스 | 기초 | 2.5시간 | Docker와 데이터베이스 1~7강 |

<!-- /curriculum:top -->

> `compose.yaml` 하나로 웹 서버(nginx), PostgreSQL, 데이터베이스 관리 화면(adminer)을 한 번에 켜고, 지웠다 다시 켜도 산행 기록이 남게 해요. Docker와 데이터베이스 과목에서 배운 `docker run`, 볼륨, 리버스 프록시, psql, compose 명령을 등산 모임 개발 서버 하나에 모아서 다시 써요.

## 완성하면

브라우저는 web(nginx) 하나에만 들어가요. nginx가 80번에서는 홈페이지를 직접 보여 주고, 8081번으로 온 요청은 adminer에게 넘기고, adminer는 db(PostgreSQL)에 붙어요.

![연결 구조: 브라우저의 localhost와 localhost:8081이 web(nginx)의 80번과 8081번으로 들어가고, web이 adminer:8080에, adminer가 db에 이어지며, db 아래에 pgdata 볼륨, web 아래에 html과 conf 폴더가 붙은 모습](./img/docker-dev-server-architecture.png)

**기대 결과**
- `docker compose up -d` 한 번으로 서비스 셋이 켜지고, `docker compose ps`의 PORTS 칸에서 `->`로 이어진 포트는 web 줄에만 있어요(아래 출력).
- `curl localhost`가 `html/index.html`의 네 줄을 그대로 돌려줘요. 첫 제목은 `<h1>주말 등산 모임</h1>`이에요.
- 브라우저에서 `localhost:8081`을 열면 adminer 로그인 화면이 나오고, 로그인하면 `hiking`의 `trips` 표에 북한산, 관악산, 도봉산 세 줄이 보여요.
- `docker compose down` 뒤 다시 켜도 `SELECT * FROM trips;`가 `(3 rows)`이고, `docker compose down -v` 뒤에는 `relation "trips" does not exist`가 나와요.
- `cheatsheet.md`에 이번에 쓴 명령을 네 묶음 표로 정리해 뒀어요.

**결과물**

| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `compose.yaml` | `hiking/` | 서비스 셋(web, db, adminer)과 볼륨 `pgdata` |
| `index.html` | `hiking/html/` | 등산 모임 홈페이지 (받은 세 줄에 관리 화면 링크 한 줄을 더해요) |
| `default.conf` | `hiking/conf/` | nginx `server` 상자 두 개(80번 홈페이지, 8081번 관리 화면) |
| `cheatsheet.md` | `hiking/` | 쓴 명령과 하는 일을 내 말로 적은 표 |

```text
hiking/
├── compose.yaml
├── cheatsheet.md
├── html/
│   └── index.html
└── conf/
    └── default.conf
```

다 만든 뒤 `docker compose up -d`로 켜고 `docker compose ps`를 치면 이렇게 나와요. 시간 칸은 사람마다 달라요. PORTS에 `[::]:80->80/tcp`가 하나 더 나오는 컴퓨터도 있어요.

```text
$ docker compose ps
NAME               IMAGE         COMMAND                  SERVICE   CREATED         STATUS         PORTS
hiking-adminer-1   adminer       "entrypoint.sh docke…"   adminer   6 seconds ago   Up 6 seconds   8080/tcp
hiking-db-1        postgres:18   "docker-entrypoint.s…"   db        6 seconds ago   Up 6 seconds   5432/tcp
hiking-web-1       nginx         "/docker-entrypoint.…"   web       6 seconds ago   Up 6 seconds   0.0.0.0:80->80/tcp, 127.0.0.1:8081->8081/tcp
```

adminer의 `8080/tcp`와 db의 `5432/tcp`는 컨테이너끼리만 쓰는 문이에요. 내 컴퓨터와 이어진 문은 web의 80번과 8081번뿐이에요. 앞에 `0.0.0.0`이 붙은 80번은 같은 와이파이의 다른 기기에서도 들어올 수 있고, `127.0.0.1`이 붙은 8081번은 내 컴퓨터에서만 들어와요.

## 준비

- 도구: Docker Desktop을 켜고 Engine running을 확인해요. `docker --version`과 `docker compose version`이 버전 번호를 찍으면 돼요. 터미널은 macOS 터미널이나 Windows Git Bash를 써요.
- Windows Git Bash에서는 새 창마다 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요.
- 폴더: `mkdir ~/hiking`으로 폴더를 만들고 그 안에 `html`, `conf` 폴더를 만들어요. 명령은 모두 `~/hiking`에서 쳐요.
- 시작 파일: [index.html](./starter/index.html)을 받아 `html/index.html`로 넣어요. 등산 모임 홈페이지 세 줄이에요.
- Dockerfile과 `docker build`는 쓰지 않아요. Docker Hub의 공식 이미지 세 개(`nginx`, `postgres:18`, `adminer`)만 써요.
- 포트: 1·2단계는 8080번, 완성본은 80번과 8081번을 써요. 다른 컨테이너가 이 셋 중 하나를 쓰고 있으면 `docker ps`로 찾아 먼저 꺼요. 목록에 없는데도 포트를 이미 쓴다는 오류가 나면 Docker 밖의 프로그램이 쓰는 거예요. 그 프로그램을 끄거나 `8082:80`처럼 왼쪽 번호를 바꿔요. 바꾼 뒤에는 주소도 그 번호로 적어요.

## 단계

### 1. 이미지를 받고 nginx를 켰다 지워요

**목표**: 쓸 이미지 세 개가 내 컴퓨터에 있고, 컨테이너를 켜고 끄고 지우는 순서를 손에 익혀요.

**할 일**
1. Docker Hub에서 `adminer`, `nginx`, `postgres`를 검색해 Docker Official Image 마크를 확인해요.
2. `docker pull`로 `nginx`, `postgres:18`, `adminer`를 받아요.
3. `docker images`를 쳐요.
4. `docker run -d --name web -p 8080:80 nginx`로 켜고 브라우저에서 `localhost:8080`을 열어요.
5. `docker ps`와 `docker logs web`으로 상태와 요청 기록을 봐요.
6. `docker stop web`, `docker rm web`으로 지우고 `docker ps -a`를 쳐요.

**꼭 지킬 것**
- 컨테이너 이름은 `web`이에요. 지울 때는 `stop` 다음 `rm` 순서예요.

**완료 기준**
- `docker images`의 IMAGE 칸에 `adminer:latest`, `nginx:latest`, `postgres:18` 세 줄이 있어요.
- `localhost:8080`에 Welcome to nginx!가 나와요.
- 지운 뒤 `docker ps -a`에 `web`이 없어요.

<details><summary>힌트</summary>

켜진 컨테이너는 바로 `rm`할 수 없어요. `stop`을 먼저 해요. 같은 이름으로 다시 켤 때 `Conflict`가 나면 꺼진 `web`이 아직 남아 있는 거예요.

</details>

다시 볼 강의: [컨테이너 실행하기](../../29-docker-basics), [Docker 명령어 정리](../../35-docker-cli)

### 2. 내 홈페이지를 붙이고 compose로 옮겨요

**목표**: 내 `html` 폴더를 nginx에 붙인 홈페이지가 `compose.yaml`의 `web` 서비스로 80번에서 열려요.

**할 일**
1. `~/hiking`에서 `docker run -d --name web -p 8080:80 -v ./html:/usr/share/nginx/html nginx`로 다시 켜요.
2. `curl localhost:8080`을 쳐요.
3. `html/index.html`의 글자 하나를 고치고 저장한 뒤 `curl localhost:8080`을 다시 쳐요. 확인했으면 원래대로 돌려놔요.
4. `docker stop web`, `docker rm web`으로 지워요.
5. 같은 내용을 `compose.yaml`의 `web` 서비스로 옮겨요. 이미지 `nginx`, 포트 `"80:80"`, 볼륨 `./html:/usr/share/nginx/html`이에요.
6. `docker compose up -d` 뒤 `curl localhost`와 `docker compose ps`를 쳐요.

**꼭 지킬 것**
- 서비스 이름은 `web`, 폴더 연결은 `./html`처럼 `./`로 시작해요.
- 포트는 `"80:80"`처럼 따옴표로 감싸요.

**완료 기준**
- `curl localhost:8080`과 `curl localhost`가 `index.html`의 세 줄을 그대로 돌려줘요. 둘째 줄이 `<h1>주말 등산 모임</h1>`이에요.
- 3번에서 고친 글자가 컨테이너를 다시 켜지 않아도 `curl`에 바로 나와요.
- `docker compose ps`에 NAME이 `hiking-web-1`인 줄 하나가 있고, PORTS가 `0.0.0.0:80->80/tcp`예요. 뒤에 `, [::]:80->80/tcp`가 더 붙어도 같은 80번이에요.

<details><summary>힌트</summary>

`./`를 빼고 `-v html:...`로 적으면 오류 없이 새 볼륨이 생기고 nginx 환영 페이지가 나와요. `docker run`의 `-p`는 `ports`, `-v`는 `volumes` 칸으로 가요. 들여쓰기는 띄어쓰기 2칸씩이고, 포트는 `"80:80"`처럼 따옴표로 감싸요.

</details>

다시 볼 강의: [볼륨과 Docker Compose](../../30-docker-image), [웹 서버와 리버스 프록시 (nginx)](../../31-nginx-basics)

### 3. PostgreSQL을 더하고 표를 만들어요

**목표**: `db` 서비스가 볼륨 `pgdata`에 데이터를 담고, `trips` 표에 산행 세 줄이 들어 있어요.

**할 일**
1. `compose.yaml`에 `db` 서비스를 더해요. 이미지는 `postgres:18`, `environment`에 `POSTGRES_PASSWORD: hike1234`와 `POSTGRES_DB: hiking`을 적어요.
2. 이름 붙은 볼륨 `pgdata`를 `/var/lib/postgresql`에 붙이고, 파일 맨 아래에 `volumes:`와 `pgdata:`를 적어요.
3. `docker compose config`로 파일을 검사해요.
4. `docker compose up -d`로 켜고 `docker compose logs db`를 봐요. 처음 켤 때는 `ready to accept connections`가 두 번 나와요. 두 번째 줄이 보이면 다음으로 가요.
5. `docker compose exec db psql -U postgres -d hiking`으로 들어가요.
6. 아래 표를 만들고 산행 세 번을 넣어요.
   - 표 이름 `trips`, 열은 `id`(정수, 기본 키), `mountain`(글자 20자까지), `km`(정수)
   - 1번 북한산 8km, 2번 관악산 6km, 3번 도봉산 9km
7. `SELECT * FROM trips;`와 `\dt`를 친 뒤 `\q`로 나와요.

**꼭 지킬 것**
- `db`에는 `ports`를 적지 않아요. psql은 컨테이너 안에서 쓰니까 밖으로 5432번을 열 필요가 없어요.
- 비밀번호 `hike1234`와 데이터베이스 이름 `hiking`은 그대로 써요. 4단계 로그인에 같은 값을 넣어요.

**완료 기준**
- `docker compose config`가 오류 없이 설정 전체를 찍어요. 맨 아래에 `name: hiking_pgdata`가 보여요.
- `docker compose logs db`에 `database system is ready to accept connections`가 있어요.
- `SELECT * FROM trips;`가 북한산 8, 관악산 6, 도봉산 9 세 줄과 `(3 rows)`를 보여 줘요.
- `\dt`의 표 목록에 `trips` 한 줄이 있어요.

<details><summary>힌트</summary>

맨 아래 `volumes:`를 빠뜨리면 `docker compose config`가 `service "db" refers to undefined volume pgdata`라고 알려 줘요. PostgreSQL 18은 볼륨 자리가 `/var/lib/postgresql`이에요. 예전 글의 `/var/lib/postgresql/data`에 붙이면 켜지자마자 꺼져요.

</details>

다시 볼 강의: [데이터베이스 기초](../../32-database-basics), [MySQL 컨테이너 실행하기](../../33-docker-mysql), [PostgreSQL 컨테이너 사용하기](../../34-docker-postgres)

### 4. 관리 화면을 nginx 뒤에 붙여요

**목표**: `localhost:8081`로 들어온 요청을 nginx가 adminer에게 넘기고, 관리 화면에서 `trips` 표가 보여요.

**할 일**
1. `compose.yaml`에 `adminer` 서비스를 더해요. `image: adminer`와 `depends_on`(`db`)만 적어요.
2. `conf/default.conf`를 만들어요. 위에는 `listen 80;`과 `location /`(`root /usr/share/nginx/html;`, `index index.html;`) 상자가 든 `server` 상자를 적어요. [웹 서버와 리버스 프록시](../../31-nginx-basics) 강의의 첫 `server` 상자와 같은 모양이에요.
3. 그 아래 `server` 상자를 하나 더 적어요. `listen 8081;`로 기다리고, `location /`에서 `proxy_pass http://adminer:8080/;`로 넘겨요.
4. `web`에 볼륨 `./conf:/etc/nginx/conf.d`, 포트 `"127.0.0.1:8081:8081"`, `depends_on`(`adminer`)을 더해요.
5. `docker compose up -d` 뒤 `docker compose exec web nginx -t`로 설정을 검사해요.
6. 브라우저에서 `localhost:8081`을 열고 맨 위 칸에서 PostgreSQL을 골라요. 칸 이름은 한국어 화면에서 `데이터베이스 형식`, 영어 화면에서 `System`이에요. 서버 `db`, 사용자이름 `postgres`, 비밀번호 `hike1234`, 데이터베이스 `hiking`을 적고 로그인해요.
7. 왼쪽 표 목록에서 `trips` 앞의 `선택`(영어 화면은 `select`)을 눌러 세 줄을 봐요. 표 이름을 누르면 열 구조가 나와요.
8. `html/index.html` 맨 아래에 관리 화면으로 가는 링크 한 줄을 더해요. 주소는 `http://localhost:8081/`이에요.

**꼭 지킬 것**
- `adminer`에는 `ports`를 적지 않아요. 밖과 이어진 포트는 web에만 둬요.
- 8081번 앞에는 `127.0.0.1:`을 붙여요. `"8081:8081"`로만 적으면 같은 와이파이의 다른 기기도 관리 화면을 열 수 있어요. 비밀번호 `hike1234`는 이 글에 공개돼 있으니 그렇게 열어 두면 안 돼요.
- 로그인 서버 칸에는 `localhost`가 아니라 서비스 이름 `db`를 적어요.

**완료 기준**
- `nginx -t`가 `syntax is ok`와 `test is successful` 두 줄을 찍어요.
- `docker compose ps`에 서비스 셋이 `Up`이고, PORTS가 완성하면의 출력과 같은 모양이에요.
- 관리 화면의 `trips` 표에 3단계에서 넣은 세 줄이 보여요.
- `curl localhost`의 마지막 줄이 `<p><a href="http://localhost:8081/">산행 기록 관리 화면</a></p>`처럼 관리 화면 링크예요(링크 글자는 자유예요).

<details><summary>힌트</summary>

adminer 이미지는 컨테이너 안에서 80번이 아니라 8080번으로 기다려요. 그래서 3강의 `proxy_pass http://menu/;`와 달리 서비스 이름 뒤에 포트를 붙여 `proxy_pass http://adminer:8080/;`로 적어요. `server` 상자 하나가 웹사이트 하나라서, 상자를 하나 더 쓰면 nginx가 8081번에서 사이트를 하나 더 받아요.

관리 화면 같은 앱은 3강의 `/menu/`처럼 하위 주소에 붙이면 링크가 어긋날 수 있어요. 이 프로젝트는 포트를 하나 더 열어 주소 맨 앞(`/`)에 붙여요.

서버 칸에 `localhost`를 적으면 접속이 안 돼요. 컨테이너 안의 localhost는 adminer 자신이에요. 서비스 이름 `db`를 적어요. 컨테이너 밖에서 붙는 셈이라 6강처럼 비밀번호를 물어요.

`docker compose exec web nginx -t`가 `service "web" is not running`으로 끝나면 nginx가 설정을 읽다가 멈춘 거예요. `docker compose logs web`에서 `[emerg]` 줄을 찾아요. 틀린 곳과 줄 번호가 적혀 있어요. 고친 뒤 `docker compose up -d`로 다시 켜요.

web이 켜진 채로 설정만 고쳤을 때는 `docker compose exec web nginx -s reload`로 다시 읽혀요.

</details>

다시 볼 강의: [웹 서버와 리버스 프록시 (nginx)](../../31-nginx-basics), [PostgreSQL 컨테이너 사용하기](../../34-docker-postgres)

### 5. 지웠다 켜도 데이터가 남는지 봐요

**목표**: `down`과 `down -v`가 볼륨을 어떻게 다루는지 직접 보고, 차이를 치트시트에 적어요.

**할 일**
1. `docker compose down`으로 지우고 `docker compose ps -a`와 `docker volume ls`를 쳐요.
2. `docker compose up -d`로 다시 켜고, `docker compose logs db`에 `ready to accept connections`가 나오면 `docker compose exec db psql -U postgres -d hiking -c "SELECT * FROM trips;"`를 쳐요.
3. `docker compose down -v`로 지우고 `docker volume ls`를 쳐요.
4. `docker compose up -d`로 다시 켜요. 볼륨을 새로 만드니 3단계처럼 `ready to accept connections`가 두 번 나온 뒤에 같은 `SELECT`를 쳐요.
5. 본 것을 `cheatsheet.md` 맨 아래에 "down과 down -v의 차이"로 두세 줄 적어요.

**꼭 지킬 것**
- `down -v`는 이 연습 폴더에서만 쳐요. 지운 볼륨은 되돌릴 수 없어요.

**완료 기준**
- `down` 뒤 `docker compose ps -a`는 제목 줄만 있고, `docker volume ls`에는 `hiking_pgdata`가 남아 있어요.
- 다시 켠 뒤 `SELECT`가 세 줄과 `(3 rows)` 그대로예요.
- `down -v` 뒤 `docker volume ls`에 `hiking_pgdata`가 없어요.
- 다시 켠 뒤 `SELECT`가 `ERROR:  relation "trips" does not exist`를 찍어요. 데이터베이스 `hiking`은 `POSTGRES_DB`로 새로 생겼지만 표는 없어요.

![down과 down -v 비교: down은 컨테이너만 지워 pgdata 볼륨과 표가 남고, down -v는 볼륨까지 지워 표도 사라져요](./img/docker-dev-server-down-vs-v.png)

<details><summary>힌트</summary>

4번에서 `ERROR:  relation "trips" does not exist`가 나오면 확인이 끝났어요. `connection to server on socket … failed`가 나오면 아직 켜지는 중이에요. `docker compose logs db`를 다시 보고 쳐요.

볼륨 이름 앞의 `hiking_`은 compose가 폴더 이름을 붙인 거예요. `docker compose down -v`가 지운 볼륨은 되돌릴 수 없어요. 연습이 아닌 데이터라면 `-v`를 붙이기 전에 한 번 더 생각해요.

</details>

다시 볼 강의: [볼륨과 Docker Compose](../../30-docker-image), [Docker 명령어 정리](../../35-docker-cli)

### 6. 내 치트시트 한 장으로 정리해요

**목표**: 이번에 친 명령을 다음에 혼자 찾아 쓸 수 있게 `cheatsheet.md` 한 장으로 정리해요.

**할 일**
1. `cheatsheet.md`에 이번에 친 명령을 표로 적어요. 칸은 명령과 하는 일 두 개예요.
2. 표를 네 묶음으로 나눠요.
   - 이미지와 컨테이너: `pull`, `images`, `run`, `ps`, `logs`, `stop`, `rm`
   - compose: `config`, `up -d`, `ps`, `exec`, `logs`, `down`, `down -v`
   - 볼륨: `volume ls`
   - nginx: `nginx -t`, `nginx -s reload`
3. 하는 일은 강의 문장을 옮기지 말고 내 말로 한 줄씩 써요.
4. 다 쓰면 `docker compose down -v`로 정리해요. 이미지도 지우려면 `docker rmi nginx postgres:18 adminer`를 쳐요.

**꼭 지킬 것**
- 묶음 제목은 위의 네 이름을 써요. psql 안의 명령(`\dt`, `\q`)처럼 더 적고 싶은 묶음은 마음대로 더해도 돼요.

**완료 기준**
- `cheatsheet.md`에 네 묶음 표가 있고, 2번 목록의 명령 17개가 하나도 빠지지 않았어요.
- 5단계의 "down과 down -v의 차이"가 맨 아래에 있어요.
- 정리한 뒤 `docker ps -a`와 `docker volume ls`에 이 프로젝트의 컨테이너와 볼륨이 없어요.

다시 볼 강의: [Docker 명령어 정리](../../35-docker-cli)

## 마무리 체크리스트

- [ ] 4단계에서 `docker compose ps`에 web, db, adminer 셋이 보였고, `->`로 이어진 포트는 web 줄에만 있었어요
- [ ] 4단계에서 `localhost`에 등산 모임 홈페이지, `localhost:8081`에 관리 화면이 열렸어요
- [ ] 4단계에서 관리 화면의 `trips` 표에 psql로 넣은 세 줄이 보였어요
- [ ] 5단계에서 `docker compose down` 뒤 다시 켜도 `trips`가 남았고, `down -v` 뒤에는 `relation "trips" does not exist`가 나왔어요
- [ ] Dockerfile 없이 공식 이미지 세 개만 썼어요
- [ ] `cheatsheet.md`에 네 묶음 명령과 하는 일을 내 말로 적었어요

## 더 해 보기

- `~/hiking/init/trips.sql`에 `trips` 표와 산행 세 줄을 적고 `./init:/docker-entrypoint-initdb.d`로 붙여 보세요. `down -v` 뒤 다시 켜면 표가 저절로 생기는지 확인해요. ([PostgreSQL 컨테이너 사용하기](../../34-docker-postgres))
- `docker compose stop adminer`로 관리 화면만 끄고 `localhost:8081`을 열어 보세요. 홈페이지는 그대로인지, `docker compose logs web`에 어떤 기록이 남는지 봐요. ([웹 서버와 리버스 프록시 (nginx)](../../31-nginx-basics))
- `cheatsheet.md` 옆에 `docker run` 옵션과 `compose.yaml` 칸을 짝지은 표를 만들어 보세요. `web`, `db`, `adminer`를 각각 `docker run` 한 줄로 쓰면 어떻게 되는지 적어요. ([Docker 명령어 정리](../../35-docker-cli))

## 예시 답안

다 해 본 뒤에 비교해 보세요. 서비스 순서나 줄 순서가 달라도 `docker compose config`가 오류 없이 지나가고 체크리스트를 모두 채웠다면 괜찮아요. 파일은 [solution](./solution) 폴더에도 있어요. `solution`의 `index.html`은 `html/index.html`, `default.conf`는 `conf/default.conf`로 가요.

`compose.yaml`

```yaml
services:
  web:
    image: nginx
    ports:
      - "80:80"
      - "127.0.0.1:8081:8081"
    volumes:
      - ./html:/usr/share/nginx/html
      - ./conf:/etc/nginx/conf.d
    depends_on:
      - adminer
  db:
    image: postgres:18
    environment:
      POSTGRES_PASSWORD: hike1234
      POSTGRES_DB: hiking
    volumes:
      - pgdata:/var/lib/postgresql
  adminer:
    image: adminer
    depends_on:
      - db

volumes:
  pgdata:
```

`conf/default.conf`

```nginx
server {
    listen 80;

    location / {
        root /usr/share/nginx/html;
        index index.html;
    }
}

server {
    listen 8081;

    location / {
        proxy_pass http://adminer:8080/;
    }
}
```

`html/index.html`

```html
<meta charset="utf-8">
<h1>주말 등산 모임</h1>
<p>매달 첫째 주 토요일 아침 7시에 모여요</p>
<p><a href="http://localhost:8081/">산행 기록 관리 화면</a></p>
```

3단계 psql에서 친 SQL이에요.

```sql
CREATE TABLE trips (id INT PRIMARY KEY, mountain VARCHAR(20), km INT);
INSERT INTO trips VALUES (1, '북한산', 8);
INSERT INTO trips VALUES (2, '관악산', 6);
INSERT INTO trips VALUES (3, '도봉산', 9);
SELECT * FROM trips;
```

`docker compose config`로 검사한 결과예요(Docker Compose v5.8.1). 서비스 셋, 볼륨 `hiking_pgdata`, 네트워크 `hiking_default`가 보여요. `source` 경로는 내 `hiking` 폴더 위치로 나와요(여기서는 `/home/kim/hiking`).

```text
$ docker compose config
name: hiking
services:
  adminer:
    image: adminer
    networks:
      default: null
    depends_on:
      db:
        condition: service_started
        required: true
  db:
    environment:
      POSTGRES_DB: hiking
      POSTGRES_PASSWORD: hike1234
    image: postgres:18
    networks:
      default: null
    volumes:
      - type: volume
        source: pgdata
        target: /var/lib/postgresql
        volume: {}
  web:
    image: nginx
    networks:
      default: null
    volumes:
      - type: bind
        source: /home/kim/hiking/html
        target: /usr/share/nginx/html
        bind: {}
      - type: bind
        source: /home/kim/hiking/conf
        target: /etc/nginx/conf.d
        bind: {}
    depends_on:
      adminer:
        condition: service_started
        required: true
    ports:
      - mode: ingress
        target: 80
        published: "80"
        protocol: tcp
      - mode: ingress
        host_ip: 127.0.0.1
        target: 8081
        published: "8081"
        protocol: tcp
networks:
  default:
    name: hiking_default
volumes:
  pgdata:
    name: hiking_pgdata
```

맨 아래 `volumes:`와 `pgdata:`를 빼고 검사하면 이렇게 나와요.

```text
$ docker compose config
service "db" refers to undefined volume pgdata: invalid compose project
```

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
