"""이 강의의 "직접 해 보기"예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델을 실행하지 않아요. 화면에 보이지 않는 첫 코드가 ollama와 이름이 같은 모듈을 만들고, tools/out/184-11~13에 저장한 실제 답을 반환해요.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

out = lambda n: (HERE / "out" / f"184-{n}.txt").read_text(encoding="utf-8").strip()  # noqa: E731
P2, P4, P5 = "2 · 모델 종류", "4 · 파이썬으로 영수증 읽기", "5 · 오류와 틀린 값"
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


CAPS = {n: [l.strip() for l in out(k).split("\n") if l.strip() in ("completion", "vision", "embedding", "decision")]
        for n, k in (("qwen3:4b", "09"), ("qwen3.5:2b", "02"), ("qwen3-embedding:0.6b", "06"), ("d3:2b", "15"))}
A = f'''
models = {CAPS!r}
for name, can in models.items():
    if %s:
        print(name)
'''
cell("k1", "k", 7, P2, "사진을 입력받고 글로 답하는 모델 고르기", A % '"vision" in can', fix=A % '"vision" in can and "completion" in can', wrong=[A % '"completion" in can'],
     hint="`d3:2b`는 사진을 입력받지만 글로 답하지 않아요. `completion`도 있는 모델만 출력되게 조건을 고쳐 보세요.")

FAKE = f'''
import json
import types

RECORD = {{
    "img/receipt_shop.png": {out("11")!r},
    "img/receipt_refund.png": {out("12")!r},
    "img/receipt_wrong.png": {out("13")!r},
}}


def chat(model, messages, format=None, think=None, options=None):
    images = messages[-1].get("images")
    if not images:
        content = "사진이 없어서 읽을 수 없어요"
    elif images[0] not in RECORD:
        raise ValueError(f"File {{images[0]}} does not exist")
    else:
        content = RECORD[images[0]]
    return types.SimpleNamespace(message=types.SimpleNamespace(content=content))


ollama = types.ModuleType("ollama")
ollama.chat = chat
PROMPT = "영수증에 적힌 가게 이름, 날짜, 품목, 합계를 그대로 옮겨 주세요. amount는 그 줄의 금액이에요."


def read(path):
    message = {{"role": "user", "content": PROMPT, "images": [path]}}
    return json.loads(ollama.chat(model="qwen3.5:2b", messages=[message]).message.content)
'''
cell("r0", "r", 12, P4, "준비", FAKE, hidden=True)
R1 = '''
path = "img/receipt_shop.png"
response = ollama.chat(
    model="qwen3.5:2b",
    messages=[{"role": "user", "content": PROMPT%s}],
    think=False,
)
print(response.message.content)
'''
cell("r1", "r", 12, P4, "메시지에 사진 넣기", R1 % "", fix=R1 % ', "images": [path]', wrong=[R1 % ', "image": [path]'],
     hint="메시지에 프롬프트만 있고 사진이 없어요. `images`를 추가하고 사진 경로를 리스트로 넣어 보세요. 답은 수업에서 미리 받아 둔 결과예요.")
R4 = '''
for name in ["shop", "wrong"]:
    receipt = read(f"img/receipt_{name}.png")
    print(name, receipt["date"]%s)
'''
cell("r4", "r", 13, P4, "날짜가 비어 있을 때 알려 주기", R4 % "", fix=R4 % ' or "날짜 없음"', wrong=[R4 % ' and "날짜 없음"'],
     hint="날짜가 없는 영수증은 이름만 출력돼요. 날짜가 빈 글자이면 `날짜 없음`이 나오게 `or`를 써서 고쳐 보세요.")

R2 = '''
for name in ["shop", "wrong"]:
    receipt = read(f"img/receipt_{name}.png")
    added = sum(item["%s"] for item in receipt["items"])
    print(name, "적힌 합계", receipt["total"], "더한 합계", added)
'''
cell("r2", "r", 14, P4, "품목 금액 더하기", R2 % "qty", fix=R2 % "amount", wrong=[R2.replace('sum(item["%s"] for item in receipt["items"])', 'receipt["total"]')],
     hint="`read`는 사진 한 장을 읽고 딕셔너리를 반환하는 함수예요. 지금은 수량을 더하고 있어요. 금액을 더하게 고쳐 보세요.")
R3 = '''
for name in ["shop", "refund", "wrong"]:
    receipt = read(f"img/receipt_{name}.png")
    added = sum(item["amount"] for item in receipt["items"])
    if added %s receipt["total"]:
        print(name, "저장해요")
    else:
        print(name, "사람이 다시 봐요")
'''
cell("r3", "r", 15, P4, "합계가 다른 영수증만 사람에게 넘기기", R3 % "!=", fix=R3 % "==", wrong=[R3 % "<="],
     hint="지금은 합계가 맞는 영수증을 사람에게 넘기고, 틀린 영수증을 저장해요. 비교 연산자를 고쳐 보세요.")
lines = [l.strip().split(" / ") for l in out("16").split("\n")]
after = [{"name": n, "qty": int(q[:-1])} for n, q in lines[5:8]]
N1 = f'''
items = {after!r}
for item in items:
    if item["qty"] %s 20:
        print("수량을 확인해요:", item["name"], item["qty"])
'''
cell("n1", "n", 17, P5, "수량이 이상한 품목 찾기", N1 % "<", fix=N1 % ">", wrong=[N1 % "=="],
     hint="프롬프트를 고친 뒤 점토 1개를 200개로 읽었어요. 수량이 20보다 큰 품목만 출력되게 고쳐 보세요. 20은 이 강의에서 정한 값이에요.")
S1 = f'''
names = {[l[0] for l in lines[1:4]]!r}
for name in names:
    head, _, last = name.rpartition(" ")
    qty = %s
    print(head, "/", qty)
'''
cell("n2", "s", 17, P5, "이름 끝의 수량을 코드로 나누기", S1 % "1", fix=S1 % "int(last)", wrong=[S1 % "len(last)"],
     hint="모델은 `스프링노트 2`를 통째로 이름에 넣고 수량을 1로 답했어요. `last`에는 이름의 마지막 낱말이 들어 있어요. 이 값을 정수로 바꿔 `qty`에 넣어 보세요.")
build(HERE, "tools/gen_responses.py로 qwen3.5:2b(Ollama 0.40.25)에서 받은 답(2027-01-02). 여기서는 모델을 실행하지 않아요", C)
