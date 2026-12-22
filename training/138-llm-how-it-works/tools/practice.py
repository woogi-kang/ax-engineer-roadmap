"""이 챕터의 실습 칸이에요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

후보와 확률은 tools/out/138-18.txt와 138-11.txt에 적힌 실제 기록이에요. 모델은 부르지 않아요.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

P3, P4, P5 = "3 · 토큰", "4 · 다음 토큰 고르기", "5 · 컨텍스트 창과 환각"
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


# 기록 읽기: 조각마다 고른 것과 후보 세 개
steps = []
for line in (HERE / "out" / "138-18.txt").read_text(encoding="utf-8").split("\n")[1:]:
    if line.strip():
        pick, cands = line[3:].split("후보:")
        steps.append((pick.strip()[1:-1], [(t, int(p) / 100) for t, p in re.findall(r"'((?:[^'\\]|\\.)*)' (\d+)%", cands)]))

# ---- 토큰
JOIN = f'''
pieces = {[t for t, _ in steps]!r}
print(len(pieces), "조각")
print(" ".join(pieces))
'''
JOIN_FIX = JOIN.replace('" ".join', '"".join')
cell("k1", "k", 11, P3, "조각을 이어 붙여 답 되살리기", JOIN, fix=JOIN_FIX, wrong=[JOIN.replace('" ".join', '",".join'), JOIN.replace("print(\" \".join(pieces))", "print(pieces)")],
     hint="고쳐 보는 칸이에요. 띄어쓰기는 이미 ' 한'처럼 조각에 붙어 있어요. 둘째 줄에 \"라떼 한 잔은 보통 3,000~5,000원 정도예요.\"가 나오면 돼요.")

# ---- 다음 토큰 고르기
said, table = "", {}
for t, c in steps:
    table[said] = c
    said += t
keep = [k for k in table if k.startswith("라떼 한 잔은") and len(k) <= len("라떼 한 잔은 보통 3,000")]
RECORD = "# 모델이 실제로 놓은 후보와 확률이에요. 답을 여기까지 썼을 때의 표를 돌려줘요.\nRECORD = {\n" + "".join(f"    {k!r}: {table[k]!r},\n" for k in keep) + "}\n\n\ndef model(answer):\n    return RECORD[answer]\n\n\ndef top(cands):\n    return max(cands, key=lambda c: c[1])[0]\n"
cell("m0", "m", 12, P4, "기록한 후보표", RECORD, hidden=True)

LOOP = '''
answer = "라떼 한 잔은"
cands = model(answer)
for _ in range(4):
    answer += top(cands)
    print(answer)
'''
LOOP_FIX = '''
answer = "라떼 한 잔은"
for _ in range(4):
    cands = model(answer)
    answer += top(cands)
    print(answer)
'''
cell("m1", "m", 12, P4, "후보표를 제때 다시 받기", LOOP, fix=LOOP_FIX, wrong=[
    LOOP.replace("    print(answer)\n", '    print(answer)\ncands = model("라떼 한 잔은")\n'),
    LOOP.replace("range(4)", "range(1)")],
     hint="고쳐 보는 칸이에요. model()은 답을 여기까지 썼을 때의 후보표를 돌려주고, top()은 1등을 골라요. 넷째 줄이 \"라떼 한 잔은 보통 3\"이 되면 돼요.")

LOGP = '''
import math

# 첫 토큰 후보의 확률에 로그를 씌운 값이에요. logprobs 응답이 이 모양이에요.
cands = [("아", -1.245), ("라", -1.248), ("카", -1.537)]
for token, logprob in cands:
    print(token, f"{logprob:.1%}")
'''
cell("m2", "m2", 13, P4, "logprob을 퍼센트로 되돌리기", LOGP, fix=LOGP.replace("{logprob:.1%}", "{math.exp(logprob):.1%}"),
     wrong=[LOGP.replace("{logprob:.1%}", "{math.log(-logprob):.1%}"), LOGP.replace("{logprob:.1%}", "{-logprob:.1%}")],
     hint="고쳐 보는 칸이에요. 로그를 되돌리는 함수는 math.exp예요. 아 28.8%, 라 28.7%, 카 21.5%가 나오면 돼요.")

TEMP = '''
# ' 보' 자리의 후보예요. temperature로 확률이 어떻게 바뀌는지 계산해요.
cands = {" 보": 0.50, " 대": 0.26, " ": 0.11}
temperature = 1.2

w = {t: p ** (1 / temperature) for t, p in cands.items()}
for t, x in w.items():
    print(repr(t), f"{x / sum(w.values()):.0%}")
'''
cell("m3", "m3", 15, P4, "temperature로 1등 밀어주기", TEMP, fix=TEMP.replace("temperature = 1.2", "temperature = 0.5"),
     wrong=[TEMP.replace("temperature = 1.2", "temperature = 2"), TEMP.replace("temperature = 1.2", "temperature = 1")],
     hint="고쳐 보는 칸이에요. 후보 셋만 놓고 계산한 값이에요. temperature를 0.5로 낮춰 ' 보'가 76%로 올라가는지 봐요. 2로 올리면 반대로 셋이 비슷해져요.")

SEED = '''
import random

names = ["바닐리아", "자몽시원", "라벤더 민트", "바나나 브라운지"]
random.seed(7)
for i in range(1, 4):
    print(i, random.choice(names))
'''
SEED_FIX = '''
import random

names = ["바닐리아", "자몽시원", "라벤더 민트", "바나나 브라운지"]
for i in range(1, 4):
    random.seed(7)
    print(i, random.choice(names))
'''
cell("m4", "m4", 15, P4, "세 번 다 같은 이름이 나오게 하기", SEED, fix=SEED_FIX,
     wrong=[SEED.replace("seed(7)", "seed(8)"), SEED_FIX.replace("random.seed(7)", "random.seed(i)")],
     hint="고쳐 보는 칸이에요. 요청을 보낼 때마다 seed를 같이 보내는 것과 같게 만들어요. random.seed(7)의 자리를 옮겨 세 줄이 같은 이름이 되면 돼요.")

# ---- 컨텍스트 창
WINDOW = '''
CONTEXT = 4096
rule, history, docs, question, answer = 120, 1500, 2100, 40, 500

used = rule + history + docs + question
print(used, "토큰")
print("들어가요" if used <= CONTEXT else f"{used - CONTEXT}토큰 넘쳐요")
'''
cell("w1", "w", 17, P5, "창에 함께 들어가는 토큰 세기", WINDOW, fix=WINDOW.replace("docs + question", "docs + question + answer"),
     wrong=[WINDOW.replace("CONTEXT = 4096", "CONTEXT = 3700"), WINDOW.replace("rule + history", "history")],
     hint="고쳐 보는 칸이에요. 모델이 쓸 답도 같은 창에 들어가요. 4260 토큰, 164토큰 넘쳐요가 나오면 돼요.")

build(HERE, "조각과 확률은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받은 실제 기록이에요. 출력은 tools/practice.py의 맞는 답을 실제 파이썬(CPython 3.14)으로 실행했고, 모델은 부르지 않아요.", C)
