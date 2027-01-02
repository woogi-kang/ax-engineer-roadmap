"""FastAPI 카페 앱을 이미지로 묶는 5강의 명령을 실제로 돌리고 출력을 tools/out/에 남겨요.

    python3 tools/demo.py

- 임시 폴더에 start/를 cafe-api로 복사하고, 장면마다 파일을 고쳐요. 경로는 /Users/kim으로 바꿔 적어요.
- 8000번과 9000번 포트를 쓰고, cafe, cafe-api라는 이름의 컨테이너와 이미지를 만들고 지워요. 끝나면 모두 지워요.
- HTTPS_PROXY가 있으면 빌드할 때만 넘겨요. 화면에 적는 명령에는 넣지 않아요.
- docker build 화면은 터미널에 마지막으로 남는 모습이에요.
"""
import fcntl
import os
import pathlib
import pty
import re
import secrets
import shutil
import struct
import subprocess
import tempfile
import termios
import time

CH = pathlib.Path(__file__).resolve().parent.parent
OUT = CH / "tools" / "out"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="l196-")).resolve()
APP = WORK / "cafe-api"
PROXY = os.environ.get("HTTPS_PROXY")
ENV = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()} | {"TERM": "xterm", "COMPOSE_PROJECT_NAME": "cafe-lab"}
EXTRA = f" --network host --build-arg HTTPS_PROXY={PROXY}" if PROXY else ""


def sh(cmd, tty=False):
    if not tty:
        r = subprocess.run(cmd, shell=True, cwd=APP, env=ENV, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        return r.stdout
    m, s = pty.openpty()
    fcntl.ioctl(s, termios.TIOCSWINSZ, struct.pack("HHHH", 60, 110, 0, 0))
    p = subprocess.Popen(cmd, shell=True, cwd=APP, env=ENV, stdin=s, stdout=s, stderr=s)
    os.close(s)
    buf = b""
    while True:
        try:
            d = os.read(m, 65536)
        except OSError:
            break
        if not d:
            break
        buf += d
    p.wait()
    t = buf.decode("utf-8", "replace").replace("\r", "")
    t = re.split(r"(?:\x1b\[\d*A)+", t)[-1]
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", t)


def save(name, *cmds, tty=False, keep=None):
    out = []
    for c in cmds:
        real = c.replace("docker build", "docker build" + EXTRA) if c.startswith("docker build") else c
        t = sh(real, tty).replace(str(WORK), "/Users/kim").replace(KEY, "여러분이_만든_64글자").rstrip()
        if keep:
            t = "\n".join(x.rstrip() for x in t.split("\n") if re.search(keep, x))
        out.append(f"$ {c}\n{t}")
    text = "\n".join(out) + "\n"
    (OUT / f"196-{name}.txt").write_text(text, encoding="utf-8")
    print(f"--- {name}\n{text}")


def up(cmd="docker run -d --name cafe -p 8000:8000 cafe-api"):
    sh("docker rm -f cafe")
    sh(cmd)
    for _ in range(40):
        if "Application startup complete" in sh("docker logs cafe"):
            break
        time.sleep(0.25)
    else:
        raise SystemExit("서버가 켜지지 않았어요\n" + sh("docker logs cafe"))


V1 = """FROM astral/uv:python3.15-trixie-slim
WORKDIR /app
COPY . .
RUN uv sync --locked --no-dev
CMD ["uv", "run", "--no-dev", "fastapi", "dev", "main.py"]
"""
OUT.mkdir(exist_ok=True)
shutil.copytree(CH / "start", APP)
KEY = secrets.token_hex(32)
(APP / ".env").write_text(f'''DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"
SECRET_KEY={KEY}
ALLOW_ORIGIN=http://localhost:5173
''')
D = APP / "Dockerfile"
try:
    D.write_text(V1)
    save("01-build", "docker build -t cafe-api .", tty=True)
    save("02-image", "docker image ls cafe-api")
    up()
    save("03-dev", "curl http://localhost:8000/", "docker logs cafe", keep=r"curl:|Uvicorn running|message")
    D.write_text(V1.replace('"dev"', '"run"'))
    sh("docker build -t cafe-api ." .replace("docker build", "docker build" + EXTRA))
    up()
    save("04-run", "curl -s http://localhost:8000/", "docker logs cafe", keep=r"Uvicorn running|message")
    save("05-db", "curl -s http://localhost:8000/menus", "docker logs cafe", keep=r"Internal|OperationalError: .*failed")
    save("06-files", "docker run --rm cafe-api ls -A")
    save("07-secret", "docker run --rm cafe-api cat .env")
    m = APP / "main.py"
    t = m.read_text()
    m.write_text(t.replace("우리 카페 API예요", "우리 카페 API예요. 어서 오세요"))
    save("08-slow", "docker build -t cafe-api .", tty=True, keep=r"^ => (CACHED )?\[\d|Building")
    m.write_text(t)
    for f in ("Dockerfile", ".dockerignore", "compose.yaml"):
        shutil.copy(CH / "project" / f, APP / f)
    sh("docker build -t cafe-api .".replace("docker build", "docker build" + EXTRA))
    t = m.read_text()
    m.write_text(t.replace("우리 카페 API예요", "우리 카페 API예요. 어서 오세요"))
    save("09-fast", "docker build -t cafe-api .", tty=True, keep=r"^ => (CACHED )?\[\d|Building")
    m.write_text(t)
    sh("docker build -t cafe-api .".replace("docker build", "docker build" + EXTRA))
    save("10-ignore", "docker run --rm cafe-api ls -A")
    sh("docker rm -f cafe")
    save("10b-noenv", "docker run --rm cafe-api", keep=r"^ValidationError|^dsn|^secret_key|^  Field required")
    (APP / "api.env").write_text(f"DSN=host=db dbname=shop_demo user=postgres password=cafe1234\nSECRET_KEY={KEY}\n")
    (APP / "db.env").write_text("POSTGRES_DB=shop_demo\nPOSTGRES_PASSWORD=cafe1234\n")
    save("11-compose", "docker compose up -d", "docker compose ps --format 'table {{.Service}}\\t{{.Status}}\\t{{.Ports}}'")
    for _ in range(40):
        if sh("curl -s http://localhost:8000/").startswith("{"):
            break
        time.sleep(0.25)
    save("12-menus", "curl -s http://localhost:8000/menus")
    sh("docker compose down -v")
    up("docker run -d --name cafe -p 9000:8080 -e PORT=8080 --env-file api.env cafe-api")
    save("13-port", "docker logs cafe", "curl -s http://localhost:9000/", keep=r"Uvicorn running|message")
    save("14-arch", "docker image inspect cafe-api --format '{{.Os}}/{{.Architecture}}'")
    save("99-versions", "docker version --format '{{.Client.Version}}'", "docker compose version", "docker run --rm cafe-api uv --version")
finally:
    sh("docker compose down -v")
    sh("docker rm -f cafe")
    sh("docker image rm cafe-api")
    shutil.rmtree(WORK)
