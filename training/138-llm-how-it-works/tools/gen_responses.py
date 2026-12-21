"""138강 README의 응답 칸을 실제로 실행해서 만들어요.

Ollama 서버가 켜져 있고 qwen3:4b를 받아 둔 컴퓨터에서, 이 강의 폴더를 현재 위치로 두고 실행해요.

    uv run --with ollama tools/gen_responses.py

결과는 tools/out/138-NN.txt에 저장돼요. 모델 호출과 이 폴더에 쓰는 일 말고는 하지 않아요.
"""

import json
import os
import subprocess
from pathlib import Path

import ollama

MODEL = "qwen3:4b"
OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(exist_ok=True)


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def sh(cmd: str, env: dict | None = None) -> str:
    """터미널에서 친 것처럼 실행하고 화면에 나온 글자(표준 출력과 오류)를 돌려줘요."""
    run_env = dict(os.environ, **(env or {}))
    done = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=run_env)
    return (done.stdout + done.stderr).strip()


def last_lines(text: str, n: int) -> str:
    # pull의 진행 막대는 한 줄을 계속 덮어쓰므로 마지막 몇 줄만 남겨요.
    lines = [l for l in text.replace("\r", "\n").splitlines() if l.strip()]
    return "\n".join(lines[-n:])


ASK = 'ollama run {m} "아메리카노와 라떼의 차이를 두 문장으로 알려 주세요."'.format(m=MODEL)

save("138-01", sh("ollama --version") + "\n" + last_lines(sh(f"ollama pull {MODEL}"), 4))
save("138-02", sh(ASK))
save("138-03", sh(ASK))
save("138-04", sh(f'ollama run {MODEL} --verbose "라떼 한 잔 얼마예요?"'))
save("138-05", sh(f'ollama run {MODEL} --verbose "How much is a cup of latte?"'))

curl_body = {
    "model": MODEL,
    "messages": [{"role": "user", "content": "우리 카페 새 메뉴 이름을 하나만 지어 주세요. 이름만 답하세요."}],
    "think": False,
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
        r = ollama.chat(model=MODEL, messages=curl_body["messages"], think=False,
                        options={"temperature": temp})
        lines.append(f"temperature {temp} · {i}번째: {r.message.content.strip()}")
save("138-07", "\n".join(lines))

save("138-08", sh(f"ollama run {MODEL} \"합정동 '우리 카페'의 시그니처 메뉴와 가격을 알려 주세요.\""))
# 서버가 꺼진 상황은 아무도 듣지 않는 주소로 흉내 내요.
save("138-09", sh(f'ollama run {MODEL} "안녕"', env={"OLLAMA_HOST": "127.0.0.1:59999"}).splitlines()[-1])
save("138-10", sh('ollama run qwen9:4b "안녕"').splitlines()[-1])
