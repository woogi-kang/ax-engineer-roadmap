"""이 강의의 실습 코드예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 만들어요)

후보와 확률은 tools/out/138-18.txt와 138-11.txt에 적힌 실제 기록이에요. 모델은 호출하지 않아요.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

P3, P4, P5 = "3 · 토큰 세기", "4 · 다음 토큰 고르기", "5 · 컨텍스트 창과 지어낸 답"
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


# 기록 읽기: 토큰마다 고른 것과 후보 세 개
steps = []
for line in (HERE / "out" / "138-18.txt").read_text(encoding="utf-8").split("\n")[1:]:
    if line.strip():
        pick, cands = line[3:].split("후보:")
        steps.append((pick.strip()[1:-1], [(t, int(p) / 100) for t, p in re.findall(r"'((?:[^'\\]|\\.)*)' (\d+)%", cands)]))

# ---- 토큰 세기
JOIN = f'''
pieces = {[t for t, _ in steps]!r}
print(f"토큰 {{len(pieces)}}개")
print(" ".join(pieces))
'''
JOIN_FIX = JOIN.replace('" ".join', '"".join')
cell("k1", "k", 11, P3, "토큰을 이어 붙여 원래 문장 만들기", JOIN, fix=JOIN_FIX, wrong=[JOIN.replace('" ".join', '",".join'), JOIN.replace("print(\" \".join(pieces))", "print(pieces)")],
     hint="띄어쓰기는 ' 한'처럼 토큰 안에 이미 들어 있어요. 둘째 줄이 모델의 답 \"스프링노트 한 개는 보통 5,000~10,000원 정도에요.\"와 같아지게 고치세요.")

# ---- 다음 토큰 고르기
said, table = "", {}
for t, c in steps:
    table[said] = c
    said += t
keep = [k for k in table if k.startswith("스프링노트 한 개는") and len(k) <= len("스프링노트 한 개는 보통 5,000")]
RECORD = "# 모델이 실제로 계산한 후보와 확률이에요. 지금까지 쓴 글을 넣으면 다음 후보를 반환해요.\nRECORD = {\n" + "".join(f"    {k!r}: {table[k]!r},\n" for k in keep) + "}\n\n\ndef model(answer):\n    return RECORD[answer]\n\n\ndef top(cands):\n    return max(cands, key=lambda c: c[1])[0]\n"
cell("m0", "m", 12, P4, "모델이 계산한 후보와 확률 기록", RECORD, hidden=True)

LOOP = '''
answer = "스프링노트 한 개는"
cands = model(answer)
for _ in range(4):
    answer += top(cands)
    print(answer)
'''
LOOP_FIX = '''
answer = "스프링노트 한 개는"
for _ in range(4):
    cands = model(answer)
    answer += top(cands)
    print(answer)
'''
cell("m1", "m", 12, P4, "토큰을 붙일 때마다 후보 다시 계산하기", LOOP, fix=LOOP_FIX, wrong=[
    LOOP.replace("    print(answer)\n", '    print(answer)\ncands = model("스프링노트 한 개는")\n'),
    LOOP.replace("range(4)", "range(1)")],
     hint="model()은 지금까지 쓴 글의 다음 후보를 반환하고, top()은 확률이 가장 높은 토큰을 골라요. 넷째 줄이 \"스프링노트 한 개는 보통 5\"가 되게 고치세요.")

LOGP = '''
import math

# 첫 토큰 후보의 확률에 로그를 씌운 값이에요. logprobs 응답에는 이런 값이 들어 있어요.
cands = [("마", -2.538), ("스", -2.590), ("스타", -2.996)]
for token, logprob in cands:
    print(token, f"{logprob:.1%}")
'''
cell("m2", "m2", 13, P4, "logprob을 퍼센트로 바꾸기", LOGP, fix=LOGP.replace("{logprob:.1%}", "{math.exp(logprob):.1%}"),
     wrong=[LOGP.replace("{logprob:.1%}", "{math.log(-logprob):.1%}"), LOGP.replace("{logprob:.1%}", "{-logprob:.1%}")],
     hint="로그를 다시 확률로 바꾸는 함수는 math.exp예요. 마 7.9%, 스 7.5%, 스타 5.0%가 나오게 고치세요.")

TEMP = '''
# "스프링노트 한 개는" 다음에 올 후보예요. temperature에 따라 확률이 어떻게 바뀌는지 계산해요.
cands = {" 보": 0.54, " 일반": 0.30, " 대": 0.11}
temperature = 1.2

w = {t: p ** (1 / temperature) for t, p in cands.items()}
for t, x in w.items():
    print(repr(t), f"{x / sum(w.values()):.0%}")
'''
cell("m3", "m3", 15, P4, "temperature를 낮춰 1등의 확률 높이기", TEMP, fix=TEMP.replace("temperature = 1.2", "temperature = 0.5"),
     wrong=[TEMP.replace("temperature = 1.2", "temperature = 2"), TEMP.replace("temperature = 1.2", "temperature = 1")],
     hint="후보 셋만 가지고 계산해요. temperature를 0.5로 낮춰서 ' 보'가 74%가 되게 하세요. 2로 올리면 세 후보의 차이가 줄어요.")

SEED = '''
import random

names = ["스마일버킷", "시선을 사로잡는 그림자", "사랑의 풍선", "즐거운 토요일"]
random.seed(7)
for i in range(1, 4):
    print(i, random.choice(names))
'''
SEED_FIX = '''
import random

names = ["스마일버킷", "시선을 사로잡는 그림자", "사랑의 풍선", "즐거운 토요일"]
for i in range(1, 4):
    random.seed(7)
    print(i, random.choice(names))
'''
cell("m4", "m4", 15, P4, "세 번 모두 같은 이름이 나오게 하기", SEED, fix=SEED_FIX,
     wrong=[SEED.replace("seed(7)", "seed(8)"), SEED_FIX.replace("random.seed(7)", "random.seed(i)")],
     hint="지금은 seed를 처음에 한 번만 정했어요. 요청마다 같은 seed를 보낸 것처럼, random.seed(7)을 반복문 안으로 옮겨서 세 줄에 같은 이름이 나오게 하세요.")

# ---- 컨텍스트 창
WINDOW = '''
CONTEXT = 4096
rule, history, docs, question, answer = 120, 1500, 2100, 40, 500

used = rule + history + docs + question
print(used, "토큰")
print("모두 들어가요" if used <= CONTEXT else f"{used - CONTEXT}토큰이 넘쳐요")
'''
cell("w1", "w", 17, P5, "답까지 넣어 토큰 계산하기", WINDOW, fix=WINDOW.replace("docs + question", "docs + question + answer"),
     wrong=[WINDOW.replace("CONTEXT = 4096", "CONTEXT = 3700"), WINDOW.replace("rule + history", "history")],
     hint="규칙, 앞 대화, 자료, 질문의 토큰만 더했어요. 모델이 쓸 답도 컨텍스트 창에 들어가요. 4260 토큰과 \"164토큰이 넘쳐요\"가 나오게 고치세요.")

build(HERE, "토큰과 확률은 Ollama 0.40.25와 qwen3:4b-instruct-2507-q4_K_M으로 받은 실제 기록이에요. 출력은 tools/practice.py의 맞는 답을 CPython 3.13으로 실행한 값이고, 모델은 호출하지 않아요.", C)
