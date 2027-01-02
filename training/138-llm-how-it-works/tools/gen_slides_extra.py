"""138강 슬라이드에만 쓰는 실제 출력을 받아요. README에 넣는 출력(gen_responses.py)과 따로 둬서, 다시 돌려도 Mac에서 받은 두 출력을 덮어쓰지 않아요.

    uv run --with ollama tools/gen_slides_extra.py

결과는 tools/out/138-NN.txt(13~17)에 저장돼요.
"""

import os
import re
import subprocess
from pathlib import Path

import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
OUT = Path(__file__).resolve().parent / "out"
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|[\u2800-\u28ff]")


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def sh(cmd):
    done = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=dict(os.environ), stdin=subprocess.DEVNULL)
    text = ANSI.sub("", done.stdout + done.stderr)
    return "\n".join(line.rstrip() for line in text.splitlines()).strip()


def only_model(table):
    # 강사 컴퓨터에 받아 둔 다른 모델 줄은 빼고, 머리글과 이 과목 모델 줄만 남겨요.
    lines = table.splitlines()
    return "\n".join([lines[0]] + [l for l in lines[1:] if l.startswith(MODEL)])


save("138-13", only_model(sh("ollama list")))
sh(f'ollama run {MODEL} "안녕"')
save("138-14", sh("ollama ps"))
save("138-15", sh(f"ollama show {MODEL}"))

ask = [{"role": "user", "content": "우리 문구 쇼핑몰의 벚꽃 스프링노트 소개 글을 한 문장으로 써 주세요."}]
lines = []
for i in range(1, 4):
    r = ollama.chat(model=MODEL, messages=ask, options={"temperature": 1.0})
    lines.append(f"{i}번째: {r.message.content.strip()}")
save("138-16", "\n".join(lines))

ask = [{"role": "user", "content": "스프링노트가 한 개에 4500원이에요. 3개면 얼마예요? 숫자만 답하세요."}]
lines = []
for temp in (1.5, 0):
    for i in range(1, 4):
        r = ollama.chat(model=MODEL, messages=ask, options={"temperature": temp})
        lines.append(f"temperature {temp} · {i}번째: {r.message.content.strip()}")
save("138-17", "\n".join(lines))

# 답의 토큰 조각: logprobs로 받은 답의 토큰을 차례로 적어요. 한글 한 글자가 두 조각으로 나뉘면 앞 조각은 ''로 보여요.
import json  # noqa: E402

body = {"model": MODEL, "messages": [{"role": "user", "content": "스프링노트 한 개 얼마예요? 한 문장으로 답해 주세요."}],
        "stream": False, "logprobs": True, "top_logprobs": 3, "options": {"temperature": 0}}
r = sh("curl -s http://localhost:11434/api/chat -d '" + json.dumps(body, ensure_ascii=False) + "'")
data = json.loads(r)
rows = [data["message"]["content"]]
for k, t in enumerate(data["logprobs"]):
    cands = ", ".join(f"{c['token']!r} {__import__('math').exp(c['logprob']):.0%}" for c in t["top_logprobs"])
    rows.append(f"{k + 1:>2} {t['token']!r:<10} 후보: {cands}")
save("138-18", "\n".join(rows))
