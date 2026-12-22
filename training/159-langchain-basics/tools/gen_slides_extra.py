"""159강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py

결과는 tools/out/159-05.txt~159-14.txt에 저장돼요. 모델을 부르는 것은 08, 09, 10 세 번이에요.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
sys.path.insert(0, str(SRC))

from langchain.chat_models import init_chat_model  # noqa: E402
from langchain.messages import HumanMessage, SystemMessage  # noqa: E402
from langchain_core.prompts import ChatPromptTemplate  # noqa: E402
from langchain_core.exceptions import OutputParserException  # noqa: E402
from pydantic import ValidationError  # noqa: E402

MODEL = "ollama:qwen3:4b-instruct-2507-q4_K_M"


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def last_line(code):
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=SRC, timeout=120, stdin=subprocess.DEVNULL)
    return (done.stdout + done.stderr).strip().splitlines()[-1]


# 05 template.py의 틀을 채운 결과 (모델은 부르지 않아요)
TEMPLATE = (SRC / "template.py").read_text(encoding="utf-8")
ns = {}
exec(TEMPLATE.split("filled = ")[0], ns)  # model과 prompt만 만들어요.
prompt = ns["prompt"]
filled = prompt.invoke({"review": "라떼는 고소한데 자리가 너무 좁아요."})
lines = []
for m in filled.to_messages():
    lines.append(f"[{m.type}]")
    lines += m.content.split("\n")
save("159-05", "\n".join(lines))

# 06 빈칸 이름이 틀렸을 때 (첫 줄만)
try:
    prompt.invoke({"text": "라떼는 고소한데 자리가 너무 좁아요."})
except KeyError as err:
    save("159-06", f"KeyError: {err.args[0].splitlines()[0]}")

# 07 틀에 JSON 예시를 그대로 넣었을 때, 중괄호를 두 번 쓴 틀
bad = ChatPromptTemplate.from_messages([("human", '리뷰를 나눠요. 예: {"분류": "좋음"}\n<review>{review}</review>')])
try:
    bad.invoke({"review": "직원분이 친절해요!"})
except KeyError as err:
    first = err.args[0].splitlines()[0]
good = ChatPromptTemplate.from_messages([("human", '리뷰를 나눠요. 예: {{"분류": "좋음"}}\n<review>{review}</review>')])
save("159-07", f"KeyError: {first}\n---\n" + good.invoke({"review": "직원분이 친절해요!"}).to_messages()[0].content)

model = init_chat_model(MODEL, temperature=0, seed=7)

# 08 chat_basics.py와 같은 질문의 response_metadata 칸 이름
reply = model.invoke([SystemMessage("당신은 '우리 카페'의 주문 도우미예요. 해요체로 한 문장만 답해요."), HumanMessage("라떼를 소개해 주세요.")])
meta = reply.response_metadata
save("159-08", "\n".join(f"{k}: {meta[k]}" for k in meta if k != "message"))

# 09 stream.py와 같은 질문의 조각을 더해 보기
chunks = list(model.stream("아메리카노, 라떼, 레몬 에이드를 쉼표로 이어 한 줄로 적어 주세요."))
total = chunks[0]
for c in chunks[1:]:
    total = total + c
save("159-09", f"조각 수: {len(chunks)}\n첫 조각: {type(chunks[0]).__name__}\n더한 글자: {total.content}\n더한 토큰: {total.usage_metadata}")

# 10 범위를 넘는 주문 (qty는 1~20)
ns = {}
exec((SRC / "structured.py").read_text(encoding="utf-8").split("order = ")[0], ns)
try:
    order = ns["reader"].invoke("라떼 서른 잔 주세요.")
    save("159-10", f"{type(order).__name__} {order}")
except (OutputParserException, ValidationError) as err:
    save("159-10", "\n".join(str(err).splitlines()[:3]))

# 11 회사 패키지를 안 넣고 다른 회사 모델을 만들 때
save("159-11", last_line("from langchain.chat_models import init_chat_model\ninit_chat_model('openai:gpt-6.1-terra')"))

# 12 prompt | model의 종류
save("159-12", f">>> type(prompt | model).__name__\n'{type(prompt | model).__name__}'")

# 13 모델 이름을 환경 변수로 받는 코드를 두 값으로 실행해요 (모델은 부르지 않아요)
CONFIG = '''import os
from langchain.chat_models import init_chat_model

model = init_chat_model(os.environ["LLM_MODEL"], temperature=0)
print(type(model).__name__, model.model)'''
out = []
for value in ("ollama:qwen3:4b-instruct-2507-q4_K_M", "anthropic:claude-sonnet-4-6"):
    done = subprocess.run([sys.executable, "-c", CONFIG], capture_output=True, text=True, cwd=SRC, timeout=120,
                          stdin=subprocess.DEVNULL, env={**__import__("os").environ, "LLM_MODEL": value})
    out.append(f"# LLM_MODEL={value}")
    out.append((done.stdout + done.stderr).strip().splitlines()[-1])
save("159-13", "\n".join(out))

# 14 틀이 받는 빈칸 이름
save("159-14", f">>> prompt.input_variables\n{prompt.input_variables}")
