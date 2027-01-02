"""138강 README에 넣을 출력을 실제로 실행해서 받아요.

Ollama 서버가 켜져 있고 qwen3:4b-instruct-2507-q4_K_M를 받아 둔 컴퓨터에서, 이 강의 폴더를 현재 위치로 두고 실행해요.

    uv run --with ollama tools/gen_responses.py

결과는 tools/out/138-NN.txt에 저장돼요. 모델 호출과 이 폴더에 쓰는 일 말고는 하지 않아요.
"""

import json
import os
import re
import subprocess
from pathlib import Path

import ollama

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|[\u2800-\u28ff]")


def sh(cmd: str, env: dict | None = None) -> str:
    """터미널에서 친 것처럼 실행하고 화면에 나온 글자(표준 출력과 오류)를 반환해요.
    ollama run이 기다리는 동안 그리는 회전 표시와 화면 제어 문자는 지워요."""
    run_env = dict(os.environ, **(env or {}))
    done = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=run_env)
    text = ANSI.sub("", done.stdout + done.stderr)
    return "\n".join(line.rstrip() for line in text.splitlines()).strip()


def last_lines(text: str, n: int) -> str:
    # pull의 진행 막대는 한 줄을 계속 덮어쓰므로 마지막 몇 줄만 남겨요.
    lines = [l for l in text.replace("\r", "\n").splitlines() if l.strip()]
    return "\n".join(lines[-n:])


ASK = 'ollama run {m} "형광펜과 볼펜의 차이를 두 문장으로 알려 주세요."'.format(m=MODEL)

save("138-01", sh("ollama --version") + "\n" + last_lines(sh(f"ollama pull {MODEL}"), 4))
save("138-02", sh(ASK))
save("138-03", sh(ASK))
save("138-04", sh(f'ollama run {MODEL} --verbose "스프링노트 한 개 얼마예요? 한 문장으로 답해 주세요."'))
save("138-05", sh(f'ollama run {MODEL} --verbose "How much is one spiral notebook? Answer in one sentence."'))

curl_body = {
    "model": MODEL,
    "messages": [{"role": "user", "content": "우리 문구 쇼핑몰 새 상품 이름을 하나만 지어 주세요. 이름만 답하세요."}],
    "stream": False,
    "options": {"temperature": 0, "seed": 7},
}
save("138-06", sh(
    "curl -s http://localhost:11434/api/chat -d " + "'" + json.dumps(curl_body, ensure_ascii=False) + "'"
    + " | python3 -m json.tool --no-ensure-ascii"
))

lines = []
for temp in (0, 1.2):
    for i in range(1, 4):
        r = ollama.chat(model=MODEL, messages=curl_body["messages"],
                        options={"temperature": temp})
        lines.append(f"temperature {temp} · {i}번째: {r.message.content.strip()}")
save("138-07", "\n".join(lines))

save("138-08", sh(f'ollama run {MODEL} "합정동 우리 문구 수령 창구 운영 시간이 몇 시부터 몇 시까지예요? 한 문장으로 답해 주세요."'))
save("138-12", sh(f'ollama run {MODEL} "합정동 우리 문구 수령 창구 운영 시간이 몇 시부터 몇 시까지예요? 모르면 지어내지 말고 모른다고 답해 주세요."'))
# 서버가 꺼진 상황은 아무도 듣지 않는 주소로 흉내 내요.
save("138-09", sh(f'ollama run {MODEL} "안녕"', env={"OLLAMA_HOST": "127.0.0.1:59999"}).splitlines()[-1])
save("138-10", sh('ollama run qwen9:4b "안녕"').splitlines()[-1])

# 다음 토큰 후보: curl로 answer.json을 받고 top_tokens.py로 출력해요.
import shutil  # noqa: E402
import tempfile  # noqa: E402

logprob_body = {
    "model": MODEL,
    "messages": [{"role": "user", "content": "문구 쇼핑몰에서 제일 많이 팔리는 상품 이름 하나만 답하세요."}],
    "stream": False,
    "logprobs": True,
    "top_logprobs": 5,
    "options": {"temperature": 0},
}
work = Path(tempfile.mkdtemp())
try:
    shutil.copy(Path(__file__).resolve().parent.parent / "src" / "top_tokens.py", work / "top_tokens.py")
    sh(f"cd {work} && curl -s http://localhost:11434/api/chat -d '"
       + json.dumps(logprob_body, ensure_ascii=False) + "' > answer.json")
    save("138-11", sh(f"cd {work} && python3 top_tokens.py"))
finally:
    shutil.rmtree(work)
