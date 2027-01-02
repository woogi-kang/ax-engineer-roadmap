"""140강 슬라이드에만 쓰는 실제 출력을 받아요. README에 싣는 답(gen_responses.py)과 따로 저장해서 그 결과를 덮지 않아요.

    uv run --with ollama tools/gen_slides_extra.py

src/chat.py의 SYSTEM, trim(), talk()를 그대로 가져다 쓰고, 결과는 tools/out/140-05.txt~140-09.txt에 저장해요. 이미 있는 파일은 건너뛰어요. 다시 받으려면 그 파일을 지우고 실행해요.
"""

import contextlib
import io
import sys
from pathlib import Path

import ollama

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "src"))
from chat import MODEL, SYSTEM, talk  # noqa: E402


def save(case_id: str, text: str) -> None:
    (OUT / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def todo(case_id: str) -> bool:
    return not (OUT / f"{case_id}.txt").exists()


def printed(fn) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn()
    return buf.getvalue()


# 1. 역할 이름 오타: user 대신 "bot"
if todo("140-05"):
    r = ollama.chat(model=MODEL, messages=[{"role": "system", "content": SYSTEM}, {"role": "bot", "content": "스프링노트 두 개 주세요."}],
                    options={"temperature": 0, "seed": 7})
    save("140-05", f"[이번에 읽은 토큰 {r.prompt_eval_count}]\n도우미: {r.message.content}")


# 2. assistant 답을 쌓지 않은 talk()
def talk_no_answer(history: list[dict], text: str) -> str:
    history.append({"role": "user", "content": text})
    response = ollama.chat(model=MODEL, messages=history, options={"temperature": 0, "seed": 7})
    answer = response.message.content
    # history.append({"role": "assistant", "content": answer})  <- 이 줄을 뺐어요
    print(f"고객: {text}")
    print(f"도우미: {answer}")
    print(f"[이번에 읽은 토큰 {response.prompt_eval_count}]")
    print()
    return answer


def no_answer():
    history = [{"role": "system", "content": SYSTEM}]
    talk_no_answer(history, "안녕하세요, 저는 지민이에요. 스프링노트 두 개 주세요.")
    talk_no_answer(history, "하나는 볼펜으로 바꿀게요. 모두 얼마예요?")
    talk_no_answer(history, "제 이름이 뭐였죠?")
    print("보낸 역할:", " ".join(m["role"] for m in history))


if todo("140-06"):
    save("140-06", printed(no_answer))


# 3. 상품 목록에 없는 것을 물었을 때
def not_on_product():
    history = [{"role": "system", "content": SYSTEM}]
    talk(history, "미니 스프링노트 한 개 주세요.")
    talk(history, "그럼 형광펜으로 할게요. 얼마예요?")


if todo("140-07"):
    save("140-07", printed(not_on_product))

# 4. 대화를 요약해서 줄이기 (맛보기): 140-02에서 실제로 받은 세 턴을 그대로 쌓아 둔 리스트로 시작해요.
if todo("140-08"):
    turns = (OUT / "140-02.txt").read_text(encoding="utf-8").strip().split("\n\n")
    history = [{"role": "system", "content": SYSTEM}]
    for t in turns[:2]:
        lines = t.split("\n")
        history.append({"role": "user", "content": lines[0].removeprefix("고객: ")})
        history.append({"role": "assistant", "content": lines[1].removeprefix("도우미: ")})
    talk_text = "\n".join(f"{m['role']}: {m['content']}" for m in history[1:])
    s = ollama.chat(model=MODEL, messages=[{"role": "user", "content": "아래 대화를 고객 이름과 주문 내용만 남겨 한 문장으로 요약해 주세요.\n\n" + talk_text}],
                    options={"temperature": 0, "seed": 7})
    summary = s.message.content.strip()
    short = [{"role": "system", "content": SYSTEM + "\n지금까지 대화 요약: " + summary}, {"role": "user", "content": "제 이름이 뭐였죠?"}]
    r = ollama.chat(model=MODEL, messages=short, options={"temperature": 0, "seed": 7})
    long_ = history + [{"role": "user", "content": "제 이름이 뭐였죠?"}]
    save("140-08", f"요약: {summary}\n고객: 제 이름이 뭐였죠?\n도우미: {r.message.content}\n[이번에 읽은 토큰 {r.prompt_eval_count}]\n"
                   f"(요약 없이 보낸 리스트는 말 {len(long_)}개, 요약한 리스트는 말 {len(short)}개)")

# 5. 같은 말을 user로 보낼 때와 system만 보낼 때 읽는 토큰 (답은 한 토큰만 받아요)
if todo("140-09"):
    rows = []
    for name, msgs in (("user로 보냄", [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "스프링노트 두 개 주세요."}]),
                       ("system만 보냄", [{"role": "system", "content": SYSTEM}])):
        r = ollama.chat(model=MODEL, messages=msgs, options={"temperature": 0, "seed": 7, "num_predict": 1})
        rows.append(f"{name}: [이번에 읽은 토큰 {r.prompt_eval_count}]")
    save("140-09", "\n".join(rows))
