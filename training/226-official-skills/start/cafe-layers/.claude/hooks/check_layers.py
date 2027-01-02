import json
import subprocess
import sys

event = json.load(sys.stdin)
if not event["tool_input"]["file_path"].endswith(".py"):
    sys.exit(0)

run = [sys.executable, "-m", "pytest", "-q", "--noconftest", "--tb=line", "test_layers.py"]
test = subprocess.run(run, capture_output=True, text=True)
if test.returncode != 0:
    print(test.stdout, file=sys.stderr)
    print("방향 시험이 실패했어요. 위의 까닭과 AGENTS.md를 보고 다시 고쳐요.", file=sys.stderr)
    sys.exit(2)
