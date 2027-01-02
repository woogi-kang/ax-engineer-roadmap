"""159강 슬라이드에만 쓰는 실제 출력을 받아요. README에 넣는 출력은 gen_responses.py가 받아요.

    uv run --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py

결과는 tools/out/159-05.txt~159-14.txt에 저장돼요. 모델은 08, 09, 10에서 한 번씩만 호출해요.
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


# 05 template.py의 템플릿을 채운 결과 (모델은 호출하지 않아요)
TEMPLATE = (SRC / "template.py").read_text(encoding="utf-8")
ns = {}
exec(TEMPLATE.split("filled = ")[0], ns)  # model과 prompt만 만들어요.
prompt = ns["prompt"]
filled = prompt.invoke({"review": "스프링노트는 튼튼한데 배송이 너무 느려요."})
lines = []
for m in filled.to_messages():
    lines.append(f"[{m.type}]")
    lines += m.content.split("\n")
save("159-05", "\n".join(lines))

# 06 변수 이름이 틀렸을 때 (첫 줄만)
try:
    prompt.invoke({"text": "스프링노트는 튼튼한데 배송이 너무 느려요."})
except KeyError as err:
    save("159-06", f"KeyError: {err.args[0].splitlines()[0]}")

# 07 템플릿에 JSON 예시를 그대로 넣었을 때, 중괄호를 두 번 쓴 템플릿
bad = ChatPromptTemplate.from_messages([("human", '리뷰를 나눠요. 예: {"분류": "좋음"}\n<review>{review}</review>')])
try:
    bad.invoke({"review": "상담원이 친절해요!"})
except KeyError as err:
    first = err.args[0].splitlines()[0]
good = ChatPromptTemplate.from_messages([("human", '리뷰를 나눠요. 예: {{"분류": "좋음"}}\n<review>{review}</review>')])
save("159-07", f"KeyError: {first}\n---\n" + good.invoke({"review": "상담원이 친절해요!"}).to_messages()[0].content)

model = init_chat_model(MODEL, temperature=0, seed=7)

# 08 chat_basics.py와 같은 질문을 보내고 받은 response_metadata의 항목
reply = model.invoke([SystemMessage("당신은 '우리 문구'의 주문 도우미예요. 해요체로 한 문장만 답해요."), HumanMessage("스프링노트를 소개해 주세요.")])
meta = reply.response_metadata
save("159-08", "\n".join(f"{k}: {meta[k]}" for k in meta if k != "message"))

# 09 stream.py와 같은 질문을 보내고 받은 조각 더하기
chunks = list(model.stream("형광펜, 스프링노트, 볼펜을 쉼표로 이어 한 줄로 적어 주세요."))
total = chunks[0]
for c in chunks[1:]:
    total = total + c
save("159-09", f"조각 수: {len(chunks)}\n첫 조각: {type(chunks[0]).__name__}\n더한 글자: {total.content}\n더한 토큰: {total.usage_metadata}")

# 10 범위를 넘는 주문 (qty는 1~20)
ns = {}
exec((SRC / "structured.py").read_text(encoding="utf-8").split("order = ")[0], ns)
try:
    order = ns["reader"].invoke("스프링노트 서른 개 주세요.")
    save("159-10", f"{type(order).__name__} {order}")
except (OutputParserException, ValidationError) as err:
    save("159-10", "\n".join(str(err).splitlines()[:3]))

# 11 langchain-openai를 설치하지 않고 OpenAI 모델을 만들 때
save("159-11", last_line("from langchain.chat_models import init_chat_model\ninit_chat_model('openai:gpt-6.1-terra')"))

# 12 prompt | model의 종류
save("159-12", f">>> type(prompt | model).__name__\n'{type(prompt | model).__name__}'")

# 13 모델 이름을 환경 변수로 받는 코드를 값만 바꿔 두 번 실행하기 (모델은 호출하지 않아요)
CONFIG = '''import os
from langchain.chat_models import init_chat_model

model = init_chat_model(os.environ["LLM_MODEL"])
print(type(model).__name__, model.model)'''
out = []
for value in ("ollama:qwen3:4b-instruct-2507-q4_K_M", "anthropic:claude-sonnet-4-6"):
    done = subprocess.run([sys.executable, "-c", CONFIG], capture_output=True, text=True, cwd=SRC, timeout=120,
                          stdin=subprocess.DEVNULL, env={**__import__("os").environ, "LLM_MODEL": value})
    out.append(f"# LLM_MODEL={value}")
    out.append((done.stdout + done.stderr).strip().splitlines()[-1])
save("159-13", "\n".join(out))

# 14 템플릿이 받는 변수 이름
save("159-14", f">>> prompt.input_variables\n{prompt.input_variables}")
