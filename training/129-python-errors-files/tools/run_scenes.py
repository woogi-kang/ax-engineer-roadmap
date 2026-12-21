"""Runs each scene of scenes.py in a fresh copy of the uv project at ROOT/cafe-orders and saves the outputs.
Usage (from demo.sh): python3 -I run_scenes.py ROOT OUT.json"""
import json, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import SCENES  # noqa: E402

root, out_path = sys.argv[1], sys.argv[2]
base, proj = os.path.join(root, "base"), os.path.join(root, "cafe-orders")
out = {}
for name, sc in SCENES.items():
    shutil.rmtree(proj, ignore_errors=True)
    shutil.copytree(base, proj, symlinks=True)
    for f, text in sc["files"].items():
        with open(os.path.join(proj, f), "w", encoding="utf-8") as fh:
            fh.write(text)
    runs = []
    for cmd in sc["cmds"]:
        r = subprocess.run(cmd, shell=True, cwd=proj, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           env={**os.environ, "PYTHONUNBUFFERED": "1"})
        text = r.stdout.rstrip("\n")
        runs.append({"cmd": cmd, "out": text.split("\n") if text else []})
        print(f"=== {name}\n$ {cmd}\n{text}\n")
    files = {}
    for f in sc["after"]:
        with open(os.path.join(proj, f), encoding="utf-8") as fh:
            files[f] = fh.read()
    out[name] = {"runs": runs, "files": files}
with open(out_path, "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
