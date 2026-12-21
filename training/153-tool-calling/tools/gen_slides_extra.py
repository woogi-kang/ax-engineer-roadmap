"""153강 슬라이드에만 쓰는 실제 출력을 받아요. README 응답 칸(gen_responses.py)과 따로 둬요.

    uv run --with ollama tools/gen_slides_extra.py

src/ 코드는 바꾸지 않고 불러다 써요. 결과는 tools/out/153-04.txt~153-12.txt에 저장돼요. 번호를 주면 그 칸만 다시 받아요(Ollama가 붐빌 때).

    uv run --with ollama tools/gen_slides_extra.py 153-12
"""

import json
import sys
import traceback
from pathlib import Path

import ollama
from ollama._utils import convert_function_to_tool

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from cafe_tools import TOOLS, get_hours, get_price  # noqa: E402

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
OPT = {"temperature": 0, "seed": 7}
OUT = HERE / "out"
ONLY = sys.argv[1:]


def want(case_id):
    return not ONLY or case_id in ONLY


def save(case_id, text):
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def last_error():
    return traceback.format_exc().strip().splitlines()[-1]


# 04: 도구 없이 물으면 가격을 지어내요.
if want("153-04"):
    r = ollama.chat(model=MODEL, messages=[{"role": "user", "content": "우리 카페 라떼 한 잔 얼마예요? 한 문장으로 답해 주세요."}], options=OPT)
    save("153-04", r.message.content.strip())


# 05: get_hours의 스키마 (모델 호출 없음)
if want("153-05"):
    save("153-05", json.dumps(convert_function_to_tool(get_hours).model_dump(exclude_none=True), ensure_ascii=False, indent=2))


# 06: one_step의 응답 메시지를 통째로
if want("153-06"):
    r = ollama.chat(model=MODEL, messages=[{"role": "user", "content": "라떼 얼마예요?"}], tools=list(TOOLS.values()), options=OPT)
    save("153-06", json.dumps(r.message.model_dump(exclude_none=True), ensure_ascii=False, indent=2))


# 07: 루프가 끝난 뒤 대화 리스트 (agent_loop.run과 같은 코드, messages를 돌려받으려고 여기 다시 적어요)
def loop(question, tools_table, max_steps=5, check=True, sent=None):
    messages = [{"role": "user", "content": question}]
    log = []
    for step in range(1, max_steps + 1):
        response = ollama.chat(model=MODEL, messages=messages, tools=sent or list(tools_table.values()), options=OPT)
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content, messages, log
        for call in response.message.tool_calls:
            name, args = call.function.name, call.function.arguments
            if check and name not in tools_table:
                result = f"{name}이라는 도구는 없어요."
            else:
                result = tools_table[name](**args)
            log.append(f"  [{step}단계] {name}({args}) → {result}")
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "도구를 너무 많이 불러서 멈췄어요.", messages, log


if want("153-07"):
    answer, msgs, _ = loop("라떼 두 잔이면 얼마예요?", TOOLS)
    lines = []
    for m in msgs:
        if isinstance(m, dict):
            lines.append(f"{m['role']:9} | {m.get('tool_name', '')} | {m['content']}")
        else:
            calls = ", ".join(f"{c.function.name}({c.function.arguments})" for c in (m.tool_calls or []))
            lines.append(f"{m.role:9} | {calls} | {m.content!r}")
    save("153-07", "\n".join(lines))


# 08: max_steps=1이면 도구 결과를 받고 다시 묻지 못한 채 멈춰요.
if want("153-08"):
    answer, _, log = loop("라떼 두 잔이면 얼마예요?", TOOLS, max_steps=1)
    save("153-08", "\n".join(log + ["답: " + answer]))


# 09: 모델에게는 두 도구를 알려 줬는데 내 표(TOOLS)에는 get_price만 있을 때
if want("153-09"):
    only_price = {"get_price": get_price}
    q = "토요일엔 몇 시까지 해요?"
    answer, _, log = loop(q, only_price, sent=[get_price, get_hours])
    out = ["확인할 때:"] + log + ["답: " + answer, "", "확인하지 않을 때:"]
    try:
        loop(q, only_price, sent=[get_price, get_hours], check=False)
    except Exception:
        out.append(last_error())
    save("153-09", "\n".join(out))


# 10: 인자 이름이 다르게 오면 (모델 호출 없음, 모델이 {"name": "라떼"}로 보냈다고 치고 파이썬에서 실행)
if want("153-10"):
    out = []
    try:
        get_price(**{"name": "라떼"})
    except Exception:
        out.append(last_error())
    save("153-10", "\n".join(out))


# 11: docstring이 없는 함수의 스키마와, 그 도구만 줬을 때의 답
def price(x: str) -> str:
    if x not in {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}:
        return f"'{x}'은(는) 메뉴에 없어요."
    return f"{x}은(는) {({'아메리카노': 4000, '라떼': 4500, '레몬 에이드': 5000})[x]}원이에요."


if want("153-11"):
    schema = json.dumps(convert_function_to_tool(price).model_dump(exclude_none=True), ensure_ascii=False)
    r = ollama.chat(model=MODEL, messages=[{"role": "user", "content": "우리 카페 라떼 한 잔 얼마예요?"}], tools=[price], options=OPT)
    calls = [f"{c.function.name}({c.function.arguments})" for c in (r.message.tool_calls or [])]
    save("153-11", "\n".join([schema, "부르고 싶은 도구: " + (", ".join(calls) or "없음"), "답 글자: " + repr(r.message.content)]))


# 12: 실제 상황, 합계 계산도 도구로
def get_total(menu: str, count: int) -> str:
    """메뉴 이름과 잔 수를 받아 합계 금액을 계산해요. 여러 잔의 값을 물으면 이 도구를 써요.

    Args:
        menu: 메뉴 이름. 아메리카노, 라떼, 레몬 에이드 중 하나예요.
        count: 잔 수
    """
    prices = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}
    if menu not in prices:
        return f"'{menu}'은(는) 메뉴에 없어요."
    return f"{menu} {count}잔은 {prices[menu] * count}원이에요."


if want("153-12"):
    table = dict(TOOLS, get_total=get_total)
    answer, _, log = loop("라떼 3잔이랑 아메리카노 2잔이면 각각 얼마예요?", table)
    save("153-12", "\n".join(log + ["답: " + answer]))
