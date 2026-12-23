"""이 챕터의 실습 칸이에요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델은 부르지 않아요. 모델 답과 토큰 수가 필요한 칸은 tools/out에 적힌 실제 기록을 써요.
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
    return re.findall(r"도우미: (.*)", text), [int(n) for n in re.findall(r"읽은 토큰 (\d+)", text)]


ANSWERS, KEEP6 = record("140-02.txt")
_, KEEP2 = record("140-04.txt")

# ---- 세 역할
TALK = f'''
# 모델 대신, 수업에서 받은 답을 차례로 돌려줘요.
answers = {ANSWERS[:2]!r}


def talk(history, text):
    history.append({{"role": "user", "content": text}})
    answer = answers[len([m for m in history if m["role"] == "user"]) - 1]
    return answer


history = [{{"role": "system", "content": "우리 카페 주문 도우미예요."}}]
talk(history, "저는 지민이에요. 라떼 두 잔 주세요.")
talk(history, "하나는 레몬 에이드로 바꿀게요.")
print(*(m["role"] for m in history))
'''
ADD = '    history.append({"role": "assistant", "content": answer})\n    return answer'
cell("s1", "s1", 6, P2, "모델 답도 리스트에 쌓기", TALK, fix=TALK.replace("    return answer", ADD),
     wrong=[TALK.replace("    return answer", ADD.replace("assistant", "user")), TALK.replace("    return answer", "    return answer\n" + ADD.split("\n")[0])],
     hint="고쳐 보는 칸이에요. 지금은 손님 말만 쌓여요. 받은 답도 쌓아서 system user assistant user assistant가 나오면 돼요.")

RULE = '''
history = [
    {"role": "user", "content": "저는 지민이에요. 라떼 두 잔 주세요."},
    {"role": "assistant", "content": "지민이, 라떼 두 잔이에요."},
]
rule = {"role": "system", "content": "우리 카페 주문 도우미예요."}

history.append(rule)
print(*(m["role"] for m in history))
'''
cell("s2", "s2", 9, P2, "규칙을 맨 앞에 두기", RULE, fix=RULE.replace("history.append(rule)", "history.insert(0, rule)"),
     wrong=[RULE.replace("history.append(rule)", "history = rule + history"), RULE.replace("history.append(rule)", "history.insert(1, rule)")],
     hint="고쳐 보는 칸이에요. append는 맨 끝에 붙여요. system user assistant 순서가 되게 고쳐요. 답은 여러 가지예요.")

# ---- 쌓을수록 늘어나는 토큰
SUM = f'''
# 수업에서 턴마다 읽은 토큰 수예요.
keep6 = {KEEP6}
keep2 = {KEEP2}

saved = keep6[-1] - keep2[-1]
print("세 턴에서 아낀 토큰", saved)
'''
cell("k1", "k1", 10, P3, "세 턴을 모두 더해 비교하기", SUM, fix=SUM.replace("keep6[-1] - keep2[-1]", "sum(keep6) - sum(keep2)"),
     wrong=[SUM.replace("keep6[-1] - keep2[-1]", "sum(keep6)"), SUM.replace("keep6[-1] - keep2[-1]", "keep6[1] - keep2[1]")],
     hint="고쳐 보는 칸이에요. 지금은 마지막 턴만 비교해요. 읽은 토큰은 보낼 때마다 드니까 세 턴을 모두 더해서 빼요. 106이 나오면 돼요.")

# ---- 잘라 내기
TRIM = '''
KEEP = 3


def trim(history):
    return history[-KEEP:]


print(trim(["규칙", "손님 1"]))
print(trim(["규칙", "손님 1", "답 1", "손님 2", "답 2", "손님 3"]))
'''
cell("t1", "t1", 13, P4, "규칙은 남기고 최근 말만 자르기", TRIM, fix=TRIM.replace("return history[-KEEP:]", "return [history[0]] + history[1:][-KEEP:]"),
     wrong=[TRIM.replace("return history[-KEEP:]", "return [history[0]] + history[-KEEP:]"), TRIM.replace("return history[-KEEP:]", "return history[:KEEP + 1]")],
     hint="고쳐 보는 칸이에요. 둘째 줄은 규칙과 최근 말 세 개, 모두 네 칸이 나와야 해요. 첫째 줄에 규칙이 두 번 들어가지 않는지도 봐요.")

NAME = f'''
KEEP = 2

history = [
    "규칙",
    "안녕하세요, 저는 지민이에요. 라떼 두 잔 주세요.",
    {ANSWERS[0]!r},
    "하나는 레몬 에이드로 바꿀게요. 모두 얼마예요?",
    {ANSWERS[1]!r},
    "제 이름이 뭐였죠?",
]
sent = [history[0]] + history[1:][-KEEP:]
print("KEEP", KEEP, "/ 보낸 말", len(sent), "개")
print("이름이 있어요" if any("지민" in m for m in sent) else "이름이 없어요")
'''
cell("t2", "t2", 14, P4, "이름이 남는 가장 작은 KEEP 찾기", NAME, fix=NAME.replace("KEEP = 2\n", "KEEP = 4\n"),
     wrong=[NAME.replace("KEEP = 2\n", "KEEP = 3\n"), NAME.replace("KEEP = 2\n", "KEEP = 5\n")],
     hint="고쳐 보는 칸이에요. KEEP만 바꿔서 \"이름이 있어요\"가 나오는 가장 작은 수를 찾아요. 이름은 손님 말에만 있지 않아요.")

# ---- 비교와 오류
ROLE = '''
def check(history):
    for i, m in enumerate(history):
        if m["role"] in ("system", "user", "assistant"):
            print(i, "번째 말의 역할이 틀렸어요:", m["role"])


check([
    {"role": "system", "content": "우리 카페 주문 도우미예요."},
    {"role": "bot", "content": "라떼 두 잔 주세요."},
    {"role": "user", "content": "얼마예요?"},
])
'''
cell("e1", "e1", 17, P5, "없는 역할 이름을 보내기 전에 찾기", ROLE, fix=ROLE.replace('m["role"] in (', 'm["role"] not in ('),
     wrong=[ROLE.replace('m["role"] in ("system", "user", "assistant")', 'm["role"] != "user"'), ROLE.replace('("system", "user", "assistant")', '("bot", "user")')],
     hint="고쳐 보는 칸이에요. Ollama는 없는 역할을 알려 주지 않으니 우리가 먼저 봐요. 1 번째 말의 bot만 찍히면 돼요.")

build(HERE, "모델 답과 토큰 수는 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받은 실제 기록이에요. 출력은 tools/practice.py의 맞는 답을 실제 파이썬(CPython 3.14)으로 실행했고, 모델은 부르지 않아요.", C)
