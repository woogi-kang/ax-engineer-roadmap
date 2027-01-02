"""슬라이드와 교안에 나오는 터미널 출력을 실제로 실행해서 tools/out/에 남겨요.

    python3 tools/demo.py 작업폴더          uv(PATH)로 새 프로젝트를 만들고 pytest를 넣어 모든 장면을 실행해요
    python3 tools/demo.py 작업폴더 --check  실행한 결과가 tools/out/과 같은지만 봐요

작업 폴더는 비어 있거나 없어야 해요. 가짜 터미널(pty, 80칸)에서 bash로 실행해서 화면에 나오는 순서대로 저장하고,
색 코드는 빼요. 작업 폴더의 경로는 /Users/haneul로 바꿔 적고, pytest가 재는 시간은 실행할 때마다 달라서 0.01s로 맞춰요.
이 컴퓨터에 따로 깔린 pytest가 끼어들지 않게 PATH에는 uv, git, 기본 명령만 둬요.
"""
import fcntl
import os
import pathlib
import pty
import re
import shutil
import struct
import subprocess
import sys
import termios

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stages import ASSERT, EXAMPLES, LOOK, ORDERS, PRICE, REPORT, TEAM, TEST, TEST_REPORT  # noqa: E402

ROOT = pathlib.Path(sys.argv[1]).resolve()
CHECK = "--check" in sys.argv
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
ROOT.mkdir(parents=True, exist_ok=True)
if any(ROOT.iterdir()):
    raise SystemExit(f"작업 폴더가 비어 있지 않아요: {ROOT}")
PROJ = ROOT / "shop-report"
BIN = ROOT / ".bin"
BIN.mkdir()
(BIN / "uv").symlink_to(shutil.which("uv"))
ENV = {k: v for k, v in os.environ.items() if k.startswith("UV_") or k in ("TMPDIR",)}
ENV |= {"HOME": str(ROOT), "PATH": f"{BIN}:/usr/bin:/bin", "TERM": "xterm-256color", "LANG": "ko_KR.UTF-8", "UV_PYTHON": os.environ.get("DEMO_PYTHON", "3.15"), "PS1": "", "GIT_PAGER": "cat",
        # 같은 크기의 파일을 1초 안에 바꿔 쓰면 파이썬이 옛 .pyc를 그대로 읽어요. 장면을 이어서 실행하는 여기서는 .pyc를 만들지 않아요
        "PYTHONDONTWRITEBYTECODE": "1",
        "GIT_CONFIG_GLOBAL": str(ROOT / ".gitconfig"), "GIT_AUTHOR_DATE": "2026-12-23T10:00:00+09:00", "GIT_COMMITTER_DATE": "2026-12-23T10:00:00+09:00"}
(ROOT / ".gitconfig").write_text("[user]\n\tname = haneul\n\temail = haneul@example.com\n[init]\n\tdefaultBranch = main\n", "utf-8")
MARK = "\x1e"
bad = []


def session(cmds, cwd):
    """명령을 한 셸에서 차례로 실행하고 명령마다 화면에 나온 줄을 반환해요. 앞 명령의 $?가 이어져요."""
    script = "".join(f"{c}\n__r=$?; printf '{MARK}'; (exit $__r)\n" for c in cmds)
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(cwd)
        os.execvpe("bash", ["bash", "--norc", "--noprofile", "-c", script], ENV)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 80, 0, 0))
    raw = b""
    while True:
        try:
            chunk = os.read(fd, 65536)
        except OSError:
            break
        if not chunk:
            break
        raw += chunk
    os.waitpid(pid, 0)
    text = raw.decode().replace("\r\n", "\n")
    # uv의 진행 표시처럼 지우고 다시 쓴 줄은 마지막에 남은 글자만 저장해요
    text = "\n".join(re.split(r"\r|\x1b\[2K", t)[-1] for t in text.split("\n"))
    text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", text).replace(str(ROOT), "/Users/haneul")
    text = re.sub(r"[^\s']*(/lib/python3\.\d+/)", r"...\1", text)  # uv가 파이썬을 설치한 경로는 컴퓨터마다 달라요
    # 걸린 시간의 자릿수가 바뀌면 = 줄 길이도 바뀌어요. 0.01s로 맞춰요
    text = re.sub(r"^(=+) (.* in )\d+\.\d+s (=+)$", clock, text, flags=re.M)
    text = re.sub(r"^(\d+ (?:passed|failed|error).* in )\d+\.\d+s$", r"\g<1>0.01s", text, flags=re.M)
    text = re.sub(r"^((?:Resolved|Prepared|Installed|Audited|Checked) .* in )[\d.]+m?s$", r"\g<1>10ms", text, flags=re.M)
    return [t.rstrip("\n") for t in text.split(MARK)[: len(cmds)]]


def clock(m):
    body = f" {m[2]}0.01s "
    left = (80 - len(body)) // 2
    return "=" * left + body + "=" * (80 - len(body) - left)


def save(name, cmds, cwd=PROJ, drop=()):
    lines = []
    for c, o in zip(cmds, session(cmds, cwd)):
        lines.append("$ " + c)
        if o:
            lines += [t for t in o.split("\n") if not t.strip().startswith(tuple(drop))] if drop else o.split("\n")
    text = "\n".join(lines) + "\n"
    f = OUT / f"{name}.txt"
    if CHECK:
        if not f.exists() or f.read_text("utf-8") != text:
            bad.append(name)
            print(f"--- {name}\n{text}")
    else:
        f.write_text(text, "utf-8")
    return text


def put(name, text):
    (PROJ / name).write_text(text, "utf-8")


def price(name):
    put("price.py", PRICE[name])


def test(name):
    put("test_price.py", TEST[name])


RUN = "uv run pytest"

save("init", ["uv init --no-package shop-report", "cd shop-report", "uv run main.py"], ROOT)
for n, t in {"report.py": REPORT, **ORDERS}.items():
    put(n, t)

# ---- 1. 첫 테스트 작성하기
price("bug")
put("try_price.py", LOOK)
save("look", ["uv run try_price.py"])
put("try_price.py", LOOK + "print(pay(10000))\n")
save("look3", ["uv run try_price.py"])
put("try_price.py", ASSERT.replace("assert pay(10000) == 9000\n", ""))
save("assert-ok", ["uv run try_price.py", "echo $?"])
put("try_price.py", ASSERT)
save("assert-bad", ["uv run try_price.py"])
save("nopytest", [RUN])
save("add", ["uv add --dev pytest"], drop=("Downloading", "Downloaded", "Prepared"))
save("pyproject", ["cat pyproject.toml"])
test("one")
save("one", [RUN])
test("noname")
save("noname", [RUN, "echo $?"])

# ---- 2. 실패 화면 읽기
test("two")
save("fail", [RUN])
save("fail-q", [RUN + " -q"])
price("fixed")
save("fixed", [RUN])
save("fixed-q", [RUN + " -q"])
test("wrong")
save("wrong", [RUN + " -q"])

# ---- 3. 여러 값으로 실행하기
price("order")
test("two")
save("order-old", [RUN + " -q"])
test("loop")
save("loop", [RUN + " -q"])
test("param")
save("param", [RUN + " -q"])
save("param-one", [RUN + ' "test_price.py::test_pay[50000-45000]" -q'])
price("two")
save("param-ok", [RUN + " -q", RUN + " -v"])

# ---- 4. 오류가 나는지 확인하기
put("try_price.py", "from price import pay\n\nprint(pay(-500))\n")
save("minus", ["uv run try_price.py"])
price("raise")
save("minus-raise", ["uv run try_price.py"])
test("plain")
save("plain", [RUN + " -q"])
test("raises")
save("raises", [RUN + " -q"])
price("two")
save("didnot", [RUN + " -q"])
price("raise")
test("wide")
save("wide", [RUN + " -q"])
test("typo")
save("typo", [RUN + " -q"])
test("raises")
(PROJ / "try_price.py").unlink()

# ---- 5. 잘못 고친 코드 찾기
put("test_report.py", TEST_REPORT)
save("report-ok", [RUN + " -q", "uv run report.py tue.txt"])
save("commit0", ["git add .", 'git commit -q -m "test: 할인과 매출 계산 테스트 추가"', "git log --oneline"])
put("report.py", TEAM["both"])
save("team-look", ["uv run report.py tue.txt"])
save("team-mon", ["uv run report.py mon.txt"])
save("team", [RUN + " -q", "echo $?"])
GATE = [RUN + ' -q && git commit -q -m "docs: report.py에 주석 추가"', "git log --oneline"]
save("team-gate", ["git add report.py"] + GATE)
put("report.py", TEAM["half"])
save("team-half", [RUN + " -q"])
put("report.py", TEAM["ok"])
save("team-ok", [RUN + " -q", "echo $?"])
save("gate-ok", ["git add report.py"] + GATE)

# ---- 막힐 때
put("test_price.py", TEST["raises"].replace("import pay\n", "import pya\n"))
save("import", [RUN + " -q", "echo $?"])
test("raises")
(PROJ / "tests").mkdir()
for n in ("test_price.py", "test_report.py"):
    (PROJ / n).rename(PROJ / "tests" / n)
save("tests-dir", [RUN + " -q"])
save("tests-dir-m", ["uv run python -m pytest -q"])
for n in ("test_price.py", "test_report.py"):
    (PROJ / "tests" / n).rename(PROJ / n)
shutil.rmtree(PROJ / "tests")
save("final", [RUN])

want = HERE.parent / "examples"
for d, fs in EXAMPLES.items():
    for n, t in fs.items():
        f = want / d / n
        if CHECK:
            if f.read_text("utf-8") != t:
                bad.append(f"examples/{d}/{n}")
        else:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(t, "utf-8")
        if d == "shop-report" and (PROJ / n).read_text("utf-8") != t:
            bad.append(f"작업 폴더의 {n}")
ver = subprocess.run("uv --version; uv run python --version; uv run pytest --version", shell=True, cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
print(ver.strip().replace("\n", ", "), "/ 장면", len(list(OUT.glob("*.txt"))), "개", "/ 다름 " + ", ".join(bad) if bad else "/ 모두 같음" if CHECK else "")
sys.exit(1 if bad else 0)
