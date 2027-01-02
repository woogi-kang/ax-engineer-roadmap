"""166강 슬라이드에만 쓰는 출력을 받아요. 모델은 호출하지 않아요.

이 폴더에서 실행해요.

    python3 tools/gen_slides_extra.py

7파트 '이 레포의 규칙 파일' 장에 쓰는 줄 수, 바이트 수, 글자 수를 레포 맨 위에서 재서 tools/out/166-09.txt에 저장해요.
"""

import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = HERE / "out"


def run(cmd: str) -> str:
    done = subprocess.run(cmd, shell=True, cwd=REPO, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return (done.stdout + done.stderr).rstrip()


chars = {name: len((REPO / name).read_text(encoding="utf-8")) for name in ("AGENTS.md", "training/CLAUDE.md")}
text = (run("wc -l -c AGENTS.md training/CLAUDE.md") + "\n" + "\n".join(f"{n:>9} {name} (글자 수)" for name, n in chars.items())
        + "\n" + run("grep '^## ' training/CLAUDE.md"))
(OUT / "166-09.txt").write_text(text + "\n", encoding="utf-8")
print(text)
