"""슬라이드와 교안에 나오는 터미널 출력을 실제로 실행해서 tools/out/에 남겨요.

    python3 tools/demo.py 작업폴더          uv(PATH)와 파이썬으로 새 프로젝트를 만들어 모든 장면을 실행해요
    python3 tools/demo.py 작업폴더 --check  실행한 결과가 tools/out/과 같은지만 봐요

작업 폴더는 비어 있거나 없어야 해요. 가짜 터미널(pty, 80칸)에서 bash로 실행해서 화면에 나오는 순서 그대로 담고,
색 코드는 빼요. 작업 폴더의 경로는 /Users/haneul로 바꿔 적어요.
"""
import fcntl
import os
import pathlib
import pty
import re
import struct
import subprocess
import sys
import termios

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stages import BARS, KEY_CHECK, ORDERS, STAGES, TRY_MIN  # noqa: E402

ROOT = pathlib.Path(sys.argv[1]).resolve()
CHECK = "--check" in sys.argv
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
ROOT.mkdir(parents=True, exist_ok=True)
if any(ROOT.iterdir()):
    raise SystemExit(f"작업 폴더가 비어 있지 않아요: {ROOT}")
PROJ = ROOT / "cafe-report"
ENV = {**os.environ, "HOME": str(ROOT), "TERM": "xterm-256color", "LANG": "ko_KR.UTF-8", "UV_PYTHON": "3.15",
       "GIT_CONFIG_GLOBAL": "/dev/null", "PS1": ""}
for k in ("REPORT_MIN", "CAFE_API_KEY", "COLUMNS", "NO_COLOR", "PYTHONUTF8", "VIRTUAL_ENV"):
    ENV.pop(k, None)
MARK = "\x1e"
bad = []


def session(cmds, cwd):
    """명령을 한 셸에서 차례로 실행하고 명령마다 화면에 나온 줄을 돌려줘요. 앞 명령의 $?와 export가 이어져요."""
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
    # uv의 돌아가는 표시처럼 지우고 다시 쓴 줄은 마지막에 남은 글자만 담아요
    text = "\n".join(re.split(r"\r|\x1b\[2K", t)[-1] for t in text.split("\n"))
    text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", text).replace(str(ROOT), "/Users/haneul")
    return [t.rstrip("\n") for t in text.split(MARK)[: len(cmds)]]


def save(name, cmds, cwd=PROJ):
    lines = []
    for c, o in zip(cmds, session(cmds, cwd)):
        lines.append("$ " + c)
        if o:
            lines += o.split("\n")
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


def stage(name):
    put("report.py", STAGES[name])


save("init", ["uv init --no-package cafe-report", "cd cafe-report", "uv run main.py", "ls"], ROOT)
save("orders", [f'echo "{l}" {">" if i == 0 else ">>"} {n}' for n, ls in ORDERS.items() for i, l in enumerate(ls)] + ["cat mon.txt"])

stage("hard")
save("hard-mon", ["uv run report.py"])
put("report.py", STAGES["hard"].replace("mon.txt", "tue.txt"))
save("hard-tue", ["uv run report.py", "uv run report.py"])

put("show.py", "import sys\n\nprint(sys.argv)\n")
save("show", ["uv run show.py mon.txt 10000", "uv run show.py"])
(PROJ / "show.py").unlink()
stage("argv")
save("argv", ["uv run report.py mon.txt", "uv run report.py tue.txt"])
save("argv-miss", ["uv run report.py"])

stage("file")
save("ap-file", ["uv run report.py tue.txt"])
save("ap-miss", ["uv run report.py"])
save("ap-help1", ["uv run report.py --help"])
stage("min")
save("ap-min", ["uv run report.py tue.txt --min 10000", "uv run report.py tue.txt"])
save("ap-type", ["uv run report.py tue.txt --min 만원"])
stage("total")
save("ap-total", ["uv run report.py tue.txt --total", "uv run report.py tue.txt --min 10000 --total"])
save("ap-help", ["uv run report.py --help"])
save("ap-typo", ["uv run report.py tue.txt --totla"])
put("try_min.py", TRY_MIN)
save("try-bad", ["uv run try_min.py"])
stage("main")
save("try-good", ["uv run try_min.py", "uv run report.py tue.txt --total"])

stage("stdin")
put("bars.py", BARS)
save("cat", ["cat mon.txt tue.txt"])
save("pipe-in", ["cat mon.txt tue.txt | uv run report.py -", "cat mon.txt tue.txt | uv run report.py - --total"])
save("pipe-bars", ["uv run report.py mon.txt | uv run bars.py"])
save("pipe-three", ["cat mon.txt tue.txt | uv run report.py - | uv run bars.py"])
save("pipe-sort", ["uv run report.py mon.txt | sort -k2 -n"])
save("bad-crash", ["uv run report.py wed.txt"])
save("bad-crash-file", ["uv run report.py wed.txt > wed-report.txt", "cat wed-report.txt"])

stage("badout")
save("badout", ["uv run report.py wed.txt"])
save("badout-pipe", ["uv run report.py wed.txt | uv run bars.py"])
save("badout-file", ["uv run report.py wed.txt > wed-report.txt", "cat wed-report.txt"])

stage("stderr")
save("stderr", ["uv run report.py wed.txt"])
save("stderr-pipe", ["uv run report.py wed.txt | uv run bars.py"])
save("stderr-file", ["uv run report.py wed.txt > wed-report.txt", "cat wed-report.txt"])
save("stderr-total", ["uv run report.py wed.txt --total > wed-total.txt", "cat wed-total.txt"])
save("miss-crash", ["uv run report.py sun.txt", "echo $?"])
save("miss-crash-and", ['uv run report.py sun.txt > sun-report.txt && echo "보고서를 보냈어요"'])

stage("return")
save("return", ["uv run report.py sun.txt", "echo $?"])
save("return-and", ['uv run report.py sun.txt > sun-report.txt && echo "보고서를 보냈어요"', "cat sun-report.txt"])

stage("exit")
save("exit", ["uv run report.py sun.txt", "echo $?"])
save("exit-and", ['uv run report.py sun.txt > sun-report.txt && echo "보고서를 보냈어요"',
                  'uv run report.py mon.txt > mon-report.txt && echo "보고서를 보냈어요"'])
save("exit-three", ["uv run report.py mon.txt --total", "echo $?", "uv run report.py sun.txt --total", "echo $?", "uv run report.py --total", "echo $?"])
save("exit-pipe", ["uv run report.py sun.txt | uv run bars.py", "echo $?"])

stage("env")
save("env-one", ["REPORT_MIN=10000 uv run report.py mon.txt", "uv run report.py mon.txt"])
save("env-export", ["export REPORT_MIN=10000", "uv run report.py mon.txt", "uv run report.py tue.txt", "uv run report.py mon.txt --min 5500",
                    "unset REPORT_MIN", "uv run report.py mon.txt"])
save("env-type", ["REPORT_MIN=만원 uv run report.py mon.txt"])

put("key_check.py", KEY_CHECK)
save("key-miss", ["uv run key_check.py", "echo $?"])
save("key-ignore", ['echo ".env*" >> .gitignore', "echo '!.env.example' >> .gitignore", 'echo "CAFE_API_KEY=" > .env.example'])
put(".env", "CAFE_API_KEY=demo-secret-123\n")
save("key-status", ["git check-ignore -v .env", "git status --short"])
save("key-env", ["uv run --env-file .env key_check.py", "echo $?", "uv run key_check.py"])
save("final", ["cat mon.txt tue.txt wed.txt | REPORT_MIN=20000 uv run report.py - | uv run bars.py"])
save("final-code", ["cat mon.txt tue.txt wed.txt | REPORT_MIN=20000 uv run report.py - > sum.txt", "echo $?", "cat sum.txt"])

want = HERE.parent / "examples" / "cafe-report"
files = {"report.py": STAGES["env"], "bars.py": BARS, "key_check.py": KEY_CHECK, "try_min.py": TRY_MIN,
         **{n: "\n".join(ls) + "\n" for n, ls in ORDERS.items()}}
for n, t in files.items():
    if CHECK:
        if (want / n).read_text("utf-8") != t:
            bad.append(f"examples/{n}")
    else:
        want.mkdir(parents=True, exist_ok=True)
        (want / n).write_text(t, "utf-8")
    if n.endswith(".txt") and (PROJ / n).read_text("utf-8") != t:
        bad.append(f"echo로 만든 {n}")
ver = subprocess.run("uv --version; uv run python --version", shell=True, cwd=PROJ, env=ENV, capture_output=True, text=True).stdout
print(ver.strip().replace("\n", ", "), "/ 장면", len(list(OUT.glob("*.txt"))), "개", "/ 다름 " + ", ".join(bad) if bad else "/ 모두 같음" if CHECK else "")
sys.exit(1 if bad else 0)
