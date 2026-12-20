# 내 Docker 치트시트

## 이미지와 컨테이너

| 명령 | 하는 일 |
| --- | --- |
| `docker pull nginx` | Docker Hub에서 이미지를 받아 와요 |
| `docker images` | 받아 둔 이미지를 봐요 |
| `docker run -d --name web -p 8080:80 nginx` | 뒤에서 켜고, 이름을 붙이고, 8080번을 컨테이너 80번에 이어요 |
| `docker run ... -v ./html:/usr/share/nginx/html nginx` | 내 html 폴더를 nginx가 파일을 찾는 폴더에 연결해요 |
| `docker ps` / `docker ps -a` | 켜진 컨테이너 / 꺼진 것까지 봐요 |
| `docker logs web` | 컨테이너 기록을 봐요 |
| `docker stop web` → `docker rm web` | 끄고 나서 지워요. 켜진 채로는 못 지워요 |
| `curl localhost:8080` | 브라우저가 받는 글자를 터미널에서 봐요 |

## compose

| 명령 | 하는 일 |
| --- | --- |
| `docker compose config` | compose.yaml을 읽은 그대로 보여 주고 틀린 곳을 알려 줘요 |
| `docker compose up -d` | 파일에 적은 서비스를 모두 켜요. 바뀐 서비스만 다시 만들어요 |
| `docker compose ps` / `ps -a` | 이 폴더의 컨테이너 / 꺼진 것까지 봐요 |
| `docker compose logs db` | db 서비스 기록을 봐요. `ready to accept connections`를 찾아요 |
| `docker compose exec db psql -U postgres -d hiking` | db 컨테이너 안에서 psql로 hiking에 들어가요 |
| `docker compose exec db psql -U postgres -d hiking -c "SELECT * FROM trips;"` | SQL 한 문장만 실행하고 나와요 |
| `docker compose down` | 컨테이너와 네트워크를 지워요. 볼륨은 남겨요 |
| `docker compose down -v` | 볼륨까지 지워요. 표도 같이 사라져요 |

## 볼륨

| 명령 | 하는 일 |
| --- | --- |
| `docker volume ls` | 볼륨 목록을 봐요. compose가 만든 건 `hiking_pgdata`처럼 폴더 이름이 앞에 붙어요 |

## nginx

| 명령 | 하는 일 |
| --- | --- |
| `docker compose exec web nginx -t` | 설정 파일에 틀린 곳이 없는지 검사해요 |
| `docker compose exec web nginx -s reload` | 끄지 않고 설정을 다시 읽혀요 |

## psql 안에서

| 명령 | 하는 일 |
| --- | --- |
| `\dt` | 표 목록을 봐요 |
| `\q` | psql에서 나와요 |

## down과 down -v의 차이

- `down`은 `hiking_pgdata` 볼륨을 남겨요. 다시 켜면 trips 세 줄이 그대로 있어요.
- `down -v`는 볼륨까지 지워요. 다시 켜면 hiking 데이터베이스는 `POSTGRES_DB`로 새로 생기지만 trips 표는 없어요.
