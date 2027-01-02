"""로컬 모델에게 규칙 하나를 더해 달라고 하고, 테스트로 채점해요.

    uv run python lab/ask.py mixed mocha 3
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import httpx2
from tasks import TASKS

URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b-instruct-2507-q4_K_M"
LAB = Path(__file__).parent
SKIP = shutil.ignore_patterns(".venv", ".git", "__pycache__", ".pytest_cache", "lab")
TEST = """
import pytest


@pytest.mark.parametrize("menu, qty, status", {cases})
def test_new_rule(client, guest, menu, qty, status):
    res = client.post("/orders", json={{"menuId": menu, "qty": qty}}, headers=guest)
    assert res.status_code == status
"""


def make_prompt(rule, files):
    text = f"FastAPI로 만든 카페 API예요. 이 규칙을 주문 받기에 더해 주세요.\n\n규칙: {rule}\n\n"
    text += "고친 파일만 전체 내용으로 답해요. 파일마다 '### 파일이름' 한 줄을 쓰고 "
    text += "바로 아래에 ```python 코드 칸을 써요. 다른 동작은 바꾸지 않아요.\n"
    for file in files:
        text += f"\n### {file.name}\n```python\n{file.read_text(encoding='utf-8')}```\n"
    return text


def ask(prompt):
    body = {
        "model": MODEL,
        "stream": False,
        "messages": [{"role": "user", "content": prompt}],
        "options": {"num_ctx": 8192},
    }
    res = httpx2.post(URL, json=body, timeout=600)
    res.raise_for_status()
    return res.json()


def grade(shape, cases, answer):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "cafe"
        shutil.copytree(LAB.parent, work, ignore=SKIP)
        for file in (LAB / shape).glob("*.py"):
            shutil.copy(file, work)
        for name, code in re.findall(r"###\s*`?(\w+\.py)`?.*?```python\n(.*?)```", answer, re.S):
            (work / name).write_text(code, encoding="utf-8")
        (work / "test_new_rule.py").write_text(TEST.format(cases=cases), encoding="utf-8")
        run = [sys.executable, "-m", "pytest", "-q", "test_new_rule.py", "test_orders.py"]
        return subprocess.run(run, cwd=work, capture_output=True, text=True)


if __name__ == "__main__":
    shape, task, times = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rule, cases = TASKS[task]
    files = sorted((LAB / shape).glob("*.py"))
    passed = 0
    for n in range(1, times + 1):
        reply = ask(make_prompt(rule, files))
        answer = reply["message"]["content"]
        (LAB / f"answer-{shape}-{task}-{n}.md").write_text(answer, encoding="utf-8")
        result = grade(shape, cases, answer)
        ok = result.returncode == 0
        passed += ok
        mark = "맞음" if ok else "틀림"
        last = (result.stdout or result.stderr).strip().splitlines()[-1]
        print(f"{n}번째 {mark}  건넨 양 {reply['prompt_eval_count']}토큰  {last}", flush=True)
    print(f"{shape} {task}: {times}번 중 {passed}번 맞았어요")
