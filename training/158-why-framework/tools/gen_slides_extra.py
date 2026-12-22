"""158강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬요.

    uv run --with ollama --with langchain==1.7.0 --with langchain-ollama==1.2.0 tools/gen_slides_extra.py

결과는 tools/out/158-04.txt~158-13.txt에 저장돼요. 모델을 부르는 것은 05·06 한 번뿐이에요.
"""

import json
import re
import subprocess
import sys
from importlib.metadata import requires, version
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
sys.path.insert(0, str(SRC))

from langchain.agents import create_agent  # noqa: E402
from langchain.chat_models import init_chat_model  # noqa: E402
from langchain_core.callbacks import BaseCallbackHandler  # noqa: E402
from langchain_core.utils.function_calling import convert_to_openai_tool  # noqa: E402

from cafe_tools import get_hours, get_price  # noqa: E402

MODEL = "ollama:qwen3:4b-instruct-2507-q4_K_M"
QUESTION = "토요일엔 몇 시까지 해요? 레몬 에이드 가격도 알려 주세요."


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def last_line(code):
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=SRC, timeout=120, stdin=subprocess.DEVNULL)
    return (done.stdout + done.stderr).strip().splitlines()[-1]


# 04 docstring으로 만든 도구 설명
save("158-04", json.dumps(convert_to_openai_tool(get_price), ensure_ascii=False, indent=2))


# 05 에이전트 안에서 어떤 칸이 차례로 돌았는지, 06 모델을 부를 때마다 무엇을 보냈는지
class Calls(BaseCallbackHandler):
    def __init__(self):
        self.lines = []

    def on_chat_model_start(self, serialized, messages, **kwargs):
        types = ", ".join(m.type for m in messages[0])
        self.lines.append(f"모델 호출 {len(self.lines) + 1}: [{types}]")


model = init_chat_model(MODEL, temperature=0, seed=7)
agent = create_agent(model, tools=[get_price, get_hours])
calls = Calls()
steps = []
for update in agent.stream({"messages": [{"role": "user", "content": QUESTION}]}, stream_mode="updates", config={"callbacks": [calls]}):
    for node, value in update.items():
        kinds = ", ".join(m.type for m in value["messages"])
        steps.append(f"{node:<6} → [{kinds}]")
save("158-05", "\n".join(steps))
save("158-06", "\n".join(calls.lines))

# 07 create_agent가 만든 그래프의 칸과 길
g = agent.get_graph()
edges = [f"{e.source} → {e.target}" + ("  (조건)" if e.conditional else "") for e in g.edges]
save("158-07", "\n".join(edges))

# 08 모델 회사만 바꿨을 때 (회사 패키지를 아직 안 넣었어요)
save("158-08", last_line("from langchain.chat_models import init_chat_model\ninit_chat_model('anthropic:claude-sonnet-4-6')"))

# 09 Ollama가 꺼진 주소로 부를 때
save("158-09", last_line("from langchain.chat_models import init_chat_model\n"
                         "init_chat_model('ollama:qwen3:4b-instruct-2507-q4_K_M', base_url='http://localhost:11999').invoke('안녕')"))

# 12 같은 오류의 마지막 Traceback 칸 (site-packages 앞 경로와 코드 줄은 뺐어요)
done = subprocess.run([sys.executable, "-c", "from langchain.chat_models import init_chat_model\n"
                       "init_chat_model('ollama:qwen3:4b-instruct-2507-q4_K_M', base_url='http://localhost:11999').invoke('안녕')"],
                      capture_output=True, text=True, cwd=SRC, timeout=120, stdin=subprocess.DEVNULL)
tb = done.stderr.split("The above exception was the direct cause of the following exception:")[-1]
keep = [re.sub(r'"[^"]*site-packages/', '"', l) for l in tb.strip().splitlines() if not l.startswith("    ")]
save("158-12", "\n".join(keep))

# 13 init_chat_model이 돌려준 모델 객체의 종류
save("158-13", f">>> type(model).__name__\n'{type(model).__name__}'")

# 10 설치된 버전, 11 langchain이 같이 받아 오는 패키지
save("158-10", "\n".join(f"{p:<17}{version(p)}" for p in ("langchain", "langchain-core", "langchain-ollama", "langgraph")))
save("158-11", "\n".join(r for r in requires("langchain") if "extra ==" not in r))
