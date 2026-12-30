"""Checks slides, README, quiz, practice and the handed-out files without a browser. start/ must be what tools/start.py makes.
Usage: python3 tools/verify.py [~/cafe-msa]   (a project folder after the README is compared with s218)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools")]
from lessoncheck import verify
from start import CH, END, files, read

want = files()
have = {os.path.relpath(os.path.join(r, f), os.path.join(CH, "start")) for r, _, fs in os.walk(os.path.join(CH, "start")) for f in fs}
bad = sorted(have ^ set(want)) + [k for k in want if k in have and read(CH, "start", k) != want[k]]
if len(sys.argv) > 1:
    mine = os.path.expanduser(sys.argv.pop(1))
    for r, _, fs in os.walk(END):
        for f in fs:
            k = os.path.relpath(os.path.join(r, f), END)
            if f != "uv.lock" and "__pycache__" not in k and (not os.path.exists(os.path.join(mine, k)) or read(mine, k).rstrip() != read(END, k).rstrip()):
                bad.append("project differs: " + k)
print("start/ and project problems:", len(bad), *bad)
code = [l for f in ("main.py", "models.py", "settings.py", "board.py") for l in read(END, "apps", "cafe-api", f).split("\n")]
verify(__file__, end="s218", ports=(8068, 8069, 8168, 55416, 56416), extra_code=code)
