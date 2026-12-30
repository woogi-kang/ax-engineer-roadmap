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
    print("안쪽 파일이 바깥을 불러와요. AGENTS.md의 자리를 보고 다시 고쳐요.", file=sys.stderr)
    sys.exit(2)
