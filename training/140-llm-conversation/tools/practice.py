"""이 강의의 "직접 해 보기"예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델은 호출하지 않아요. 모델의 답과 토큰 수가 필요한 문제는 tools/out에 저장한 실제 결과를 써요.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

P2, P3, P4, P5 = "2 · 세 역할", "3 · 쌓을수록 늘어나는 토큰", "4 · 잘라 내기", "5 · 비교와 오류"
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


def record(name):
    text = (HERE / "out" / name).read_text(encoding="utf-8")
    return [a.strip() for a in re.findall(r"도우미: (.*)", text)], [int(n) for n in re.findall(r"읽은 토큰 (\d+)", text)]


ANSWERS, KEEP6 = record("140-02.txt")
_, KEEP2 = record("140-04.txt")

# ---- 세 역할
TALK = f'''
# 모델을 호출하지 않고, 수업에서 받은 답을 차례로 써요.
answers = {ANSWERS[:2]!r}


def talk(history, text):
    history.append({{"role": "user", "content": text}})
    answer = answers[len([m for m in history if m["role"] == "user"]) - 1]
    return answer


history = [{{"role": "system", "content": "우리 문구 주문 도우미예요."}}]
talk(history, "저는 지민이에요. 스프링노트 두 개 주세요.")
talk(history, "하나는 볼펜으로 바꿀게요.")
print(*(m["role"] for m in history))
'''
ADD = '    history.append({"role": "assistant", "content": answer})\n    return answer'
cell("s1", "s1", 6, P2, "모델의 답도 리스트에 넣기", TALK, fix=TALK.replace("    return answer", ADD),
     wrong=[TALK.replace("    return answer", ADD.replace("assistant", "user")), TALK.replace("    return answer", "    return answer\n" + ADD.split("\n")[0])],
     hint="지금은 고객의 메시지만 쌓여요. 받은 답도 리스트에 넣어서 system user assistant user assistant가 출력되게 고쳐 보세요.")

RULE = '''
history = [
    {"role": "user", "content": "저는 지민이에요. 스프링노트 두 개 주세요."},
    {"role": "assistant", "content": "지민이, 스프링노트 두 개예요."},
]
rule = {"role": "system", "content": "우리 문구 주문 도우미예요."}

history.append(rule)
print(*(m["role"] for m in history))
'''
cell("s2", "s2", 9, P2, "규칙을 맨 앞에 두기", RULE, fix=RULE.replace("history.append(rule)", "history.insert(0, rule)"),
     wrong=[RULE.replace("history.append(rule)", "history = rule + history"), RULE.replace("history.append(rule)", "history.insert(1, rule)")],
     hint="append를 쓰면 규칙이 맨 끝에 들어가요. system user assistant 순서로 출력되게 고쳐 보세요. 방법은 여러 가지예요.")

# ---- 쌓을수록 늘어나는 토큰
SUM = f'''
# 수업에서 턴마다 읽은 토큰 수예요.
keep6 = {KEEP6}
keep2 = {KEEP2}

saved = keep6[-1] - keep2[-1]
print("세 턴에서 줄어든 토큰", saved)
'''
cell("k1", "k1", 10, P3, "세 턴을 모두 더해 비교하기", SUM, fix=SUM.replace("keep6[-1] - keep2[-1]", "sum(keep6) - sum(keep2)"),
     wrong=[SUM.replace("keep6[-1] - keep2[-1]", "sum(keep6)"), SUM.replace("keep6[-1] - keep2[-1]", "keep6[1] - keep2[1]")],
     hint="지금은 마지막 턴끼리만 비교해요. 요금은 요청마다 나오니, KEEP마다 세 턴을 모두 더한 다음 빼 보세요. 156이 나오면 맞아요.")

# ---- 잘라 내기
TRIM = '''
KEEP = 3


def trim(history):
    return history[-KEEP:]


print(trim(["규칙", "질문 1"]))
print(trim(["규칙", "질문 1", "답 1", "질문 2", "답 2", "질문 3"]))
'''
cell("t1", "t1", 13, P4, "규칙과 최근 메시지만 남기기", TRIM, fix=TRIM.replace("return history[-KEEP:]", "return [history[0]] + history[1:][-KEEP:]"),
     wrong=[TRIM.replace("return history[-KEEP:]", "return [history[0]] + history[-KEEP:]"), TRIM.replace("return history[-KEEP:]", "return history[:KEEP + 1]")],
     hint="둘째 줄에는 규칙과 최근 메시지 세 개, 모두 네 개가 나와야 해요. 첫째 줄에 규칙이 두 번 들어가지 않는지도 확인해 보세요.")

NAME = f'''
KEEP = 2

history = [
    "규칙",
    "안녕하세요, 저는 지민이에요. 스프링노트 두 개 주세요.",
    {ANSWERS[0]!r},
    "하나는 볼펜으로 바꿀게요. 모두 얼마예요?",
    {ANSWERS[1]!r},
    "제 이름이 뭐였죠?",
]
sent = [history[0]] + history[1:][-KEEP:]
print(f"KEEP {{KEEP}} / 보낸 메시지 {{len(sent)}}개")
print("이름이 있어요" if any("지민" in m for m in sent) else "이름이 없어요")
'''
cell("t2", "t2", 14, P4, "이름이 남는 가장 작은 KEEP 찾기", NAME, fix=NAME.replace("KEEP = 2\n", "KEEP = 4\n"),
     wrong=[NAME.replace("KEEP = 2\n", "KEEP = 3\n"), NAME.replace("KEEP = 2\n", "KEEP = 5\n")],
     hint="KEEP만 바꿔서 \"이름이 있어요\"가 나오는 가장 작은 수를 찾아보세요. 이름은 고객의 메시지에만 있지 않아요.")

# ---- 비교와 오류
ROLE = '''
def check(history):
    for i, m in enumerate(history):
        if m["role"] in ("system", "user", "assistant"):
            print(f"{i}번 메시지의 역할이 틀렸어요: {m['role']}")


check([
    {"role": "system", "content": "우리 문구 주문 도우미예요."},
    {"role": "bot", "content": "스프링노트 두 개 주세요."},
    {"role": "user", "content": "얼마예요?"},
])
'''
cell("e1", "e1", 17, P5, "없는 역할 이름을 보내기 전에 찾기", ROLE, fix=ROLE.replace('m["role"] in (', 'm["role"] not in ('),
     wrong=[ROLE.replace('m["role"] in ("system", "user", "assistant")', 'm["role"] != "user"'), ROLE.replace('("system", "user", "assistant")', '("bot", "user")')],
     hint="없는 역할을 적어도 Ollama에서는 오류가 나지 않으니 보내기 전에 검사해요. 1번 메시지의 bot만 출력되게 고쳐 보세요.")

build(HERE, "모델의 답과 토큰 수는 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받은 실제 결과예요. 출력은 tools/practice.py의 맞는 답을 CPython으로 실행해 얻었고, 모델은 호출하지 않아요.", C)
