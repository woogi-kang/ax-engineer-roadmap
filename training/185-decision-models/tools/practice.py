"""이 강의의 "직접 해 보기"예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델을 실행하지 않아요. 화면에 보이지 않는 첫 코드가 ollama와 이름이 같은 모듈을 만들고, tools/out과 src/answers.json에 저장한 실제 확률을 반환해요.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

P3, P4, P5, P6 = "3 · 파이썬으로 분류하기", "4 · 애매한 문의 넘기기", "5 · 사진으로 질문하기", "6 · 비교와 틀린 답"
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


out = lambda n: (HERE / "out" / f"185-{n}.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")  # noqa: E731
rec, five = {}, out("05")
for k in range(0, 8, 2):
    w = five[k + 1].split()
    rec[five[k]] = {w[i]: float(w[i + 1]) for i in range(2, 10, 2)}
REFUND = float(out("14")[1].split()[1])
rows = json.loads((HERE.parent / "src" / "answers.json").read_text(encoding="utf-8"))
rows = [{**r, "p": round(r["p"], 3)} for r in rows]
CARD = five[0]

FAKE = f'''
import types

RECORD = {rec!r}
REFUND = {REFUND!r}


class Answer:
    def __init__(self, **values):
        self.__dict__.update(values)


def systemone(model, state, questions):
    if state not in RECORD:
        raise ValueError("여기에는 수업에서 받아 둔 문의만 있어요")
    answers = {{}}
    for name, question in questions.items():
        if question["type"] == "choice":
            probs = RECORD[state]
            answers[name] = Answer(choice=max(probs, key=probs.get), probabilities=probs)
        elif question["type"] == "noul":
            answers[name] = Answer(noul=REFUND)
    return Answer(answers=answers)


ollama = types.ModuleType("ollama")
ollama.systemone = systemone
CARD = {CARD!r}
SHIP = {five[6]!r}
LABELS = {{
    "배송": "배송 상태, 도착 예정일, 배송지 변경, 배송 지연이나 분실",
    "교환": "받은 물건을 다른 물건이나 새 물건으로 바꾸고 싶음",
    "결제": "결제 오류, 이중 결제, 환불, 영수증, 할인과 쿠폰",
    "기타": "위 셋에 해당하지 않는 문의",
}}
'''
cell("a0", "a", 11, P3, "준비", FAKE, hidden=True)
ONE = '''
response = ollama.systemone(
    model="d3:2b",
    state=CARD,
    questions={
        "label": {
            "type": "choice",
            "instructions": "이 손님 문의는 어느 분류에 맞나요?",
            "criteria": LABELS,
        }
    },
)
print(response.answers["%s"].choice)
'''
cell("a1", "a", 11, P3, "질문의 이름으로 답 꺼내기", ONE % "분류", fix=ONE % "label", wrong=[ONE % "choice"],
     hint="`questions`에 적은 질문의 이름과 `answers`에서 꺼내는 이름이 달라서 오류가 나요. 꺼내는 이름을 고쳐 보세요.")
TWO = '''
answer = ollama.systemone(
    model="d3:2b",
    state=SHIP,
    questions={"label": {"type": "choice", "instructions": "어느 분류에 맞나요?", "criteria": LABELS}},
).answers["label"]

for name, p in answer.probabilities.items():
    if p >= %s:
        print(name, p)
'''
cell("a2", "a", 12, P3, "확률이 나뉜 두 선택지 찾기", TWO % "0.0", fix=TWO % "0.1", wrong=[TWO % "0.5"],
     hint="지금은 배송비 문의의 확률 네 개가 모두 나와요. 확률이 0.1 이상인 선택지 두 개만 출력되게 숫자를 고쳐 보세요.")
THREE = '''
response = ollama.systemone(
    model="d3:2b",
    state=CARD,
    questions={
        "label": {"type": "choice", "instructions": "어느 분류에 맞나요?", "criteria": LABELS},
        "refund": {"type": "noul", "instructions": "손님이 돈을 돌려받고 싶어 하나요?"},
    },
)
print(%s)
'''
cell("a3", "a", 13, P3, "예, 아니요 질문의 확률 꺼내기", THREE % 'response.answers["label"].choice', fix=THREE % 'round(response.answers["refund"].noul, 2)',
     wrong=[THREE % 'response.answers["refund"].choice'],
     hint="지금은 분류를 출력해요. `refund` 질문의 확률이 나오게 고쳐 보세요. 종류가 `noul`인 답은 `.noul`로 꺼내고, `round`로 소수 둘째 자리까지 반올림해요.")

DATA = "import random\n\nrows = [\n" + "".join(f"    {r!r},\n" for r in rows) + "]\n"
cell("b0", "b", 15, P4, "준비", DATA, hidden=True)
B1 = '''
cut = %s
kept = [row for row in rows if row["p"] >= cut]
right = [row for row in kept if row["model"] == row["answer"]]
print("맡긴 문의", len(kept))
print("맞힌 문의", len(right))
print("직원에게", len(rows) - len(kept))
'''
cell("b1", "b", 15, P4, "기준을 0.8로 올리기", B1 % "0.0", fix=B1 % "0.8", wrong=[B1 % "0.6", B1 % "0.9"],
     hint="기준이 0이라서 40개를 모두 모델에 맡겨요. 0.8로 올리고 세 숫자가 어떻게 달라지는지 확인해 보세요.")
B2 = '''
kept = [row for row in rows if row["p"] >= 0.8]
right = [row for row in kept if row["model"] == row["answer"]]
print(f"맡긴 문의에서 맞힌 비율: {len(right) / len(%s):.1%%}")
'''
cell("b2", "b", 15, P4, "맡긴 문의에서 맞힌 비율 계산하기", B2 % "rows", fix=B2 % "kept", wrong=[B2 % "right"],
     hint="지금은 직원에게 넘긴 9개까지 포함한 40으로 나눠요. 모델에 맡긴 문의 수로만 나누게 고쳐 보세요.")
B3 = '''
goal = %s
for cut in [0.0, 0.6, 0.8, 0.9, 0.95]:
    kept = [row for row in rows if row["p"] >= cut]
    right = [row for row in kept if row["model"] == row["answer"]]
    if len(right) / len(kept) >= goal:
        print("고른 기준", cut, "직원에게", len(rows) - len(kept))
        break
'''
cell("b3", "b", 16, P4, "목표에 맞는 가장 낮은 기준 찾기", B3 % "0.8", fix=B3 % "0.9", wrong=[B3 % "0.85", B3 % "0.93"],
     hint="목표가 80%라서 40개를 모두 맡겨도 통과해요. 맡긴 문의의 90% 이상을 맞히도록 목표를 올려 보세요.")
B4 = '''
CUT = 0.8


def route(label, p):
    if p %s CUT:
        return "직원 확인"
    return label


print(route("배송", 0.987))
print(route("기타", 0.649))
print(route("결제", 0.366))
'''
cell("b4", "b", 17, P4, "확률이 낮은 문의만 직원에게 보내기", B4 % ">", fix=B4 % "<", wrong=[B4 % "!="],
     hint="지금은 확률이 높은 문의가 직원에게 가고, 낮은 문의는 분류대로 가요. 비교 연산자를 고쳐 보세요.")
B5 = '''
def rate(part, cut):
    kept = [row for row in part if row["p"] >= cut]
    if not kept:
        return None
    return sum(row["model"] == row["answer"] for row in kept) / len(kept)


gaps = []
for seed in range(200):
    mixed = rows[:]
    random.Random(seed).shuffle(mixed)
    choose, check = mixed[:20], mixed[20:]
    for cut in [0.0, 0.6, 0.8, 0.9, 0.95]:
        score = rate(choose, cut)
        if score and score >= 0.9:
            again = rate(%s, cut)
            if again is not None:
                gaps.append(score - again)
            break
print(f"{len(gaps)}번 평균: 고른 쪽이 {sum(gaps) / len(gaps):.1%%}p 높아요")
'''
cell("b5", "b", 19, P4, "남겨 둔 문의로 채점하기", B5 % "choose", fix=B5 % "check", wrong=[B5 % "rows"],
     hint="`choose`로 기준을 고르고 같은 `choose`로 채점해서 차이가 0이에요. 남겨 둔 `check`로 채점하게 고쳐 보세요.")

shots = [(l.split(" · ")[0].split("img/")[1], float(l.split()[0])) for l in out("08")]
C1 = f'''
photos = {shots!r}
for name, p in photos:
    if p >= %s:
        print(name, p)
'''
cell("c1", "c", 21, P5, "답이 예일 확률이 높은 그림 찾기", C1 % "0.001", fix=C1 % "0.5", wrong=[C1 % "0.99"],
     hint="지금은 네 그림이 모두 출력돼요. 확률이 0.5 이상인 그림 두 개만 나오게 숫자를 고쳐 보세요.")
cell("d1", "d", 25, P6, "합계를 파이썬으로 계산하기", 'coffee, cookie = 4500, 3000\nprint(f"{coffee + cookie * 2:,}원")', fix='coffee, cookie = 4500, 3000\nprint(f"{coffee * 2 + cookie:,}원")',
     wrong=['coffee, cookie = 4500, 3000\nprint(f"{(coffee + cookie) * 2:,}원")'],
     hint="커피가 두 잔이고 쿠키가 한 개인데 반대로 계산했어요. 식을 고쳐 보세요.")
build(HERE, "tools/gen_responses.py로 d3:2b(Ollama 0.40.25)에서 받은 확률(사진은 2027-01-02, 나머지는 2026-12-23)과 시험 기록 src/answers.json. 여기서는 모델을 실행하지 않아요", C)
