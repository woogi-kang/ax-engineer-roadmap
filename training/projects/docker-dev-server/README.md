# 내 개발 서버 한 벌 띄우기

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| Docker와 데이터베이스 | 기초 | 2.5시간 | Docker와 데이터베이스 1~7강 |

<!-- /curriculum:top -->

> `compose.yaml` 하나로 웹 서버(nginx), PostgreSQL, 데이터베이스 관리 화면(adminer)을 한 번에 켜고, 지웠다 다시 켜도 산행 기록이 남게 해요. Docker와 데이터베이스 과목에서 배운 `docker run`, 볼륨, 리버스 프록시, psql, compose 명령을 등산 모임 개발 서버 하나에 모아서 다시 써요.

## 완성하면

`hiking` 폴더에 아래 파일이 생기고, `docker compose up -d` 한 번으로 서비스 셋이 같이 켜져요.

```text
hiking/
├── compose.yaml
├── cheatsheet.md
├── html/
│   └── index.html
└── conf/
    └── default.conf
```

- 브라우저에서 `localhost`를 열면 등산 모임 홈페이지가 나와요.
- `localhost:8081`을 열면 관리 화면에 로그인해서 `trips` 표를 볼 수 있어요.
- 밖과 이어진 포트는 web(nginx) 하나뿐이에요. PostgreSQL과 관리 화면은 nginx 뒤에 있어요.
- `docker compose down` 뒤 다시 켜도 `trips` 표가 그대로 있고, `docker compose down -v` 뒤에는 사라져요.
- `cheatsheet.md`에는 이번에 쓴 명령을 내 말로 정리해 둬요.

## 준비

- Docker Desktop을 켜고 Engine running을 확인해요. 터미널은 macOS 터미널이나 Windows Git Bash를 써요.
- Windows Git Bash에서는 새 창마다 `export MSYS_NO_PATHCONV=1`을 먼저 쳐요.
- `mkdir ~/hiking`으로 폴더를 만들고 그 안에 `html`, `conf` 폴더를 만들어요.
- 시작 파일 [index.html](./starter/index.html)을 받아 `html/index.html`로 넣어요. 등산 모임 홈페이지 세 줄이에요.
- Dockerfile과 `docker build`는 쓰지 않아요. Docker Hub의 공식 이미지 세 개(`nginx`, `postgres:18`, `adminer`)만 써요.
- 80번이나 8081번을 다른 프로그램이 쓰고 있으면 `docker ps`로 찾아 먼저 꺼요.

## 단계

### 1. 이미지를 받고 nginx를 켰다 지워요

- Docker Hub에서 `adminer`를 검색해 Docker Official Image 마크가 붙어 있는지 봐요. `nginx`, `postgres`도 같은 마크예요.
- `docker pull`로 `nginx`, `postgres:18`, `adminer`를 받고 `docker images`로 세 개가 있는지 봐요.
- `docker run -d --name web -p 8080:80 nginx`로 켜고, 브라우저에서 `localhost:8080`에 Welcome to nginx!가 나오는지 봐요.
- `docker ps`, `docker logs web`으로 상태와 요청 기록을 보고, `docker stop web`, `docker rm web`으로 지워요. `docker ps -a`에 `web`이 남지 않았는지도 봐요.

<details><summary>힌트</summary>

켜진 컨테이너는 바로 `rm`할 수 없어요. `stop`을 먼저 해요. 같은 이름으로 다시 켤 때 `Conflict`가 나면 꺼진 `web`이 아직 남아 있는 거예요.

</details>

다시 볼 강의: [컨테이너 실행하기](../../29-docker-basics), [Docker 명령어 정리](../../35-docker-cli)

### 2. 내 홈페이지를 붙이고 compose로 옮겨요

- `~/hiking`에서 `-v ./html:/usr/share/nginx/html`을 붙여 nginx를 `-p 8080:80`으로 다시 켜요.
- `curl localhost:8080`에 `index.html`의 글자가 그대로 나오는지 봐요. `index.html`을 고치고 저장한 뒤 다시 쳐서 바로 바뀌는지도 봐요.
- 확인했으면 `web`을 지우고, 같은 내용을 `compose.yaml`의 `web` 서비스로 옮겨요. 이번에는 포트를 `"80:80"`으로 적어요.
- `docker compose up -d` 뒤 `curl localhost`로 같은 글자가 나오는지 보고, `docker compose ps`로 컨테이너 이름을 확인해요.

<details><summary>힌트</summary>

`./`를 빼고 `-v html:...`로 적으면 오류 없이 새 볼륨이 생기고 nginx 환영 페이지가 나와요. `docker run`의 `-p`는 `ports`, `-v`는 `volumes` 칸으로 가요. 들여쓰기는 띄어쓰기 2칸씩이고, 포트는 `"80:80"`처럼 따옴표로 감싸요.

</details>

다시 볼 강의: [볼륨과 Docker Compose](../../30-docker-image), [웹 서버와 리버스 프록시 (nginx)](../../31-nginx-basics)

### 3. PostgreSQL을 더하고 표를 만들어요

- `compose.yaml`에 `db` 서비스를 더해요. 이미지는 `postgres:18`, `environment`에 `POSTGRES_PASSWORD: hike1234`와 `POSTGRES_DB: hiking`을 적어요.
- 이름 붙은 볼륨 `pgdata`를 `/var/lib/postgresql`에 붙이고, 파일 맨 아래에 `volumes:`와 `pgdata:`를 적어요.
- `db`에는 `ports`를 적지 않아요. psql은 컨테이너 안에서 쓰니까 밖으로 5432번을 열 필요가 없어요.
- `docker compose config`로 파일을 검사한 뒤 `docker compose up -d`로 켜요. `docker compose logs db`에서 `ready to accept connections`를 보고 다음으로 가요.
- `docker compose exec db psql -U postgres -d hiking`으로 들어가서 아래 표를 만들고 산행 세 번을 넣어요. `SELECT * FROM trips;`로 세 줄을 보고 `\dt`로 표 목록도 봐요.
  - 표 이름 `trips`, 열은 `id`(정수, 기본 키), `mountain`(글자 20자까지), `km`(정수)
  - 1번 북한산 8km, 2번 관악산 6km, 3번 도봉산 9km

<details><summary>힌트</summary>

맨 아래 `volumes:`를 빠뜨리면 `docker compose config`가 `service "db" refers to undefined volume pgdata`라고 알려 줘요. PostgreSQL 18은 볼륨 자리가 `/var/lib/postgresql`이에요. 예전 글의 `/var/lib/postgresql/data`에 붙이면 켜지자마자 꺼져요.

</details>

다시 볼 강의: [데이터베이스 기초](../../32-database-basics), [MySQL 컨테이너 실행하기](../../33-docker-mysql), [PostgreSQL 컨테이너 사용하기](../../34-docker-postgres)

### 4. 관리 화면을 nginx 뒤에 붙여요

- `compose.yaml`에 `adminer` 서비스를 더해요. `image: adminer`만 적고 `ports`는 적지 않아요. `db`를 먼저 켜도록 `depends_on`을 붙여요.
- `conf/default.conf`를 만들어요. 위에는 3강처럼 `listen 80;`과 `location /`(`root`, `index`) 상자가 든 `server` 상자를 적어요.
- 그 아래 `server` 상자를 하나 더 적어요. `listen 8081;`로 기다리고, `location /`에서 `proxy_pass`로 `adminer`에 넘겨요.
- `web`에 `./conf:/etc/nginx/conf.d` 볼륨, `"8081:8081"` 포트, `depends_on: adminer`를 더해요.
- `docker compose up -d` 뒤 `docker compose exec web nginx -t`로 설정을 검사해요.
- 브라우저에서 `localhost:8081`을 열고 PostgreSQL을 골라 로그인해요. 서버는 `db`, 사용자는 `postgres`, 비밀번호는 `hike1234`, 데이터베이스는 `hiking`이에요. `trips` 표를 열어 3단계에서 넣은 세 줄이 보이는지 봐요.
- `html/index.html` 맨 아래에 관리 화면으로 가는 링크(`http://localhost:8081/`)를 한 줄 더해요.

<details><summary>힌트</summary>

adminer 이미지는 컨테이너 안에서 80번이 아니라 8080번으로 기다려요. 그래서 3강의 `proxy_pass http://menu/;`와 달리 서비스 이름 뒤에 포트를 붙여 `proxy_pass http://adminer:8080/;`로 적어요. `server` 상자 하나가 웹사이트 하나라서, 상자를 하나 더 쓰면 nginx가 8081번에서 사이트를 하나 더 받아요.

관리 화면 같은 앱은 3강의 `/menu/`처럼 하위 주소에 붙이면 링크가 어긋날 수 있어요. 이 프로젝트는 포트를 하나 더 열어 주소 맨 앞(`/`)에 붙여요.

서버 칸에 `localhost`를 적으면 접속이 안 돼요. 컨테이너 안의 localhost는 adminer 자신이에요. 서비스 이름 `db`를 적어요. 컨테이너 밖에서 붙는 셈이라 6강처럼 비밀번호를 물어요.

설정만 고쳤을 때는 `docker compose exec web nginx -s reload`로 다시 읽혀요.

</details>

다시 볼 강의: [웹 서버와 리버스 프록시 (nginx)](../../31-nginx-basics), [PostgreSQL 컨테이너 사용하기](../../34-docker-postgres)

### 5. 지웠다 켜도 데이터가 남는지 봐요

- `docker compose down`으로 지우고 `docker compose ps -a`와 `docker volume ls`를 봐요. 컨테이너는 없고 `hiking_pgdata` 볼륨은 남아 있어요.
- `docker compose up -d`로 다시 켜고 `docker compose exec db psql -U postgres -d hiking -c "SELECT * FROM trips;"`로 세 줄이 그대로인지 봐요.
- 이번에는 `docker compose down -v`로 지우고 `docker volume ls`에서 `hiking_pgdata`가 없어졌는지 봐요.
- 다시 켜서 같은 `SELECT`를 치면 `relation "trips" does not exist`가 나와요. 데이터베이스 `hiking`은 `POSTGRES_DB`로 새로 생겼지만 표는 없어요.
- 본 것을 `cheatsheet.md` 맨 아래에 "down과 down -v의 차이"로 두세 줄 적어요.

<details><summary>힌트</summary>

볼륨 이름 앞의 `hiking_`은 compose가 폴더 이름을 붙인 거예요. `docker compose down -v`가 지운 볼륨은 되돌릴 수 없어요. 연습이 아닌 데이터라면 `-v`를 붙이기 전에 한 번 더 생각해요.

</details>

다시 볼 강의: [볼륨과 Docker Compose](../../30-docker-image), [Docker 명령어 정리](../../35-docker-cli)

### 6. 내 치트시트 한 장으로 정리해요

- `cheatsheet.md`에 이번에 친 명령을 표로 적어요. 칸은 명령과 하는 일 두 개예요.
- 이미지와 컨테이너(`pull`, `run`, `ps`, `logs`, `stop`, `rm`), compose(`config`, `up -d`, `ps`, `exec`, `logs`, `down`, `down -v`), 볼륨(`volume ls`), nginx(`nginx -t`, `nginx -s reload`)로 나눠 적어요.
- 하는 일은 강의 문장을 옮기지 말고 내 말로 한 줄씩 써요.
- 다 쓰면 `docker compose down -v`로 정리해요. 이미지도 지우려면 `docker rmi nginx postgres:18 adminer`를 쳐요.

다시 볼 강의: [Docker 명령어 정리](../../35-docker-cli)

## 마무리 체크리스트

- [ ] `docker compose ps`에 web, db, adminer 셋이 보이고, 밖과 이어진 포트는 web에만 있어요
- [ ] `localhost`에 등산 모임 홈페이지, `localhost:8081`에 관리 화면이 열려요
- [ ] 관리 화면에서 `hiking`의 `trips` 표를 열면 psql로 넣은 세 줄이 보여요
- [ ] `docker compose down` 뒤 다시 켜도 `trips`가 남고, `down -v` 뒤에는 없어요
- [ ] Dockerfile 없이 공식 이미지 세 개만 썼어요
- [ ] `cheatsheet.md`에 쓴 명령과 하는 일을 내 말로 적었어요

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
      - "8081:8081"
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
