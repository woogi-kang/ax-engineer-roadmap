"""practice.json을 만들어요. 셀마다 맞는 답을 실행해서 기대 출력을 적어요.

    python3 tools/gen.py slides && python3 tools/practice.py
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from practice_cells import build  # noqa: E402

D = json.load(open(os.path.join(HERE, "..", "slides", "deck.json"), encoding="utf-8"))
PAGE = {s: i + 1 for i, s in enumerate(D["order"])}
STARTS = sorted((PAGE[v["start"]], k, v["description"]) for k, v in D["sections"].items())
SAME = ' "수업 출력과 같아요"가 나오면 맞아요.'


def cell(cid, slide, title, code, old, new, hint, wrong=()):
    assert code.count(old) == 1, cid
    _, k, t = [x for x in STARTS if x[0] <= PAGE[slide]][-1]
    return {"id": cid, "chain": cid, "page": PAGE[slide], "title": title, "part": f"{k[1:]} · {t}", "code": code,
            "fix": code.replace(old, new), "wrong": [code.replace(old, w) for w in wrong], "hint": hint + SAME}


CHAIN = '''# 답을 미리 정해 둔 가짜 모델이에요. 호출할 때마다 calls에 기록해요.
calls = []

def ask(system, user):
    calls.append(system)
    if system == "불만 뽑기":
        return "택배가 이틀 늦었어요." if "늦" in user else "없음\\n"
    return "택배가 늦어서 죄송해요."

def answer(review):
    complaint = ask("불만 뽑기", review)
    print("1단계:", repr(complaint))
    if False:  # 불만이 없을 때 참이 되게 고쳐 보세요
        print("불만이 없어서 여기서 멈춰요.")
    else:
        print("2단계:", ask("답글 쓰기", complaint))

for review in ["택배가 이틀 늦었어요. 종이는 두꺼워서 좋아요.", "종이가 두껍고 포장도 깔끔했어요."]:
    calls.clear()
    answer(review)
    print("모델 호출", len(calls), "번")'''

ROUTE = '''KINDS = {
    "주문": "상품을 사겠다는 말",
    "불만": "받은 상품이나 서비스가 나빴다는 말",
    "기타": "그 밖의 질문",
}
HANDLERS = {
    "주문": "상품과 개수를 다시 확인해요",
    "불만": "사과하고 담당자에게 넘겨요",
    "기타": "고객센터 전화번호를 안내해요",
}
# 이 줄 아래에 "배송" 종류를 추가해 보세요

# 답을 미리 정해 둔 가짜 분류예요. KINDS에 없는 종류는 "기타"로 보내요.
def classify(message):
    answers = {
        "스프링노트 두 개 주문할게요.": "주문",
        "스탬프가 부서져 있었어요.": "불만",
        "울릉도에서도 받을 수 있어요?": "배송",
    }
    kind = answers.get(message, "기타")
    return kind if kind in KINDS else "기타"

for message in ["스프링노트 두 개 주문할게요.", "스탬프가 부서져 있었어요.", "울릉도에서도 받을 수 있어요?", "선물 포장도 해 주나요?"]:
    kind = classify(message)
    print(f"[{kind}] {message} → {HANDLERS[kind]}")'''
R0 = '# 이 줄 아래에 "배송" 종류를 추가해 보세요'

CHECK = '''BANNED = ["무료", "환불"]

# (답글, 모델 검사를 통과했는지). 모델의 결과는 미리 정해 둔 값이에요.
replies = [
    ("다음 주문은 무료로 배송해 드릴게요.", True),
    ("주소를 잘못 적은 고객 탓이에요.", False),
    ("다음부터는 완충재를 더 넣을게요.", True),
    ("스탬프 값을 모두 환불해 드릴게요.", True),
]

for reply, model_ok in replies:
    found = [word for word in BANNED if word in reply]
    code_ok = not found
    ok = model_ok  # 두 검사를 모두 통과해야 True가 되게 고쳐 보세요
    print("통과" if ok else "걸림", "|", reply)'''

NAME = '''def rule_check(text):
    problems = []
    for sentence in text.split("."):
        sentence = sentence.strip()
        if sentence.endswith("니다"):
            problems.append("'~니다'로 끝난 문장이 있어요.")  # 걸린 문장을 그대로 적어 보세요
    return problems

for reply in [
    "사과드립니다. 포장 테이프를 적절히 조절해요.",
    "상자를 뜯기 힘들게 포장해서 죄송해요. 다음부터는 테이프를 줄일게요.",
    "죄송해요. 다음 제품에는 테이프를 줄이겠습니다.",
]:
    print(rule_check(reply) or "통과")'''

LOOP = '''# 항상 같은 답만 하는 가짜 모델이에요.
calls = []

def ask(prompt):
    calls.append(prompt)
    return "포장 테이프를 줄이겠습니다."

draft = ask("답글을 써요")
passed = False
for round_no in range(1, 4):
    print(f"[{round_no}회] {draft}")
    if not draft.endswith("니다."):
        passed = True
        break
    print("  고칠 점: '~해요'로 끝내요.")
    draft = ask("고칠 점을 보고 다시 써요")  # 마지막 검사 뒤에는 호출하지 않게 고쳐 보세요

print("통과" if passed else "사람에게 넘겨요.")
print("모델 호출", len(calls), "번")'''
L0 = '    draft = ask("고칠 점을 보고 다시 써요")  # 마지막 검사 뒤에는 호출하지 않게 고쳐 보세요'

CHOOSE = '''# 네 가지 질문 가운데 "예"라고 답한 것만 적었어요.
jobs = {
    "리뷰에 답글 쓰기": ["순서를 미리 적을 수 있어요"],
    "바뀐 코드를 읽고 리뷰하기": ["찾아볼 횟수가 입력마다 달라요"],
    "오류를 찾아 운영 서버 설정 바꾸기": ["찾아볼 횟수가 입력마다 달라요", "틀리면 손해가 커요"],
    "환불 처리하기": ["순서를 미리 적을 수 있어요", "빠뜨리면 안 되는 승인이 있어요"],
}

def choose(yes):
    if "찾아볼 횟수가 입력마다 달라요" in yes:  # 이 조건을 고쳐 보세요
        return "에이전트"
    return "워크플로부터"

for job, yes in jobs.items():
    print(choose(yes), "|", job)'''
C0 = 'if "찾아볼 횟수가 입력마다 달라요" in yes:'

build(HERE, "강의 src의 예제를 줄이고 모델을 정해 둔 답으로 바꾼 코드(브라우저 Python 3.14에서 실행)", [
    cell("r165a", "chain_gate", "불만이 없으면 2단계를 건너뛰기", CHAIN, "if False:", 'if complaint.strip() == "없음":',
         "칭찬만 적힌 두 번째 리뷰에도 사과하는 답글이 나와요. `if False`의 조건을 고쳐서 두 번째 리뷰에서는 모델을 한 번만 호출하게 하세요. 출력된 1단계의 답 끝에 무엇이 붙어 있는지도 보세요.",
         ['if complaint == "없음":']),
    cell("r165b", "route_code", "배송 담당 추가하기", ROUTE, R0, 'KINDS["배송"] = "배송 지역이나 도착 날짜를 묻는 말"\nHANDLERS["배송"] = "배송 지역과 날짜를 확인해요"',
         "울릉도 배송을 묻는 고객이 기타 담당에게 가요. `배송` 종류를 추가해서 \"배송 지역과 날짜를 확인해요\"라고 안내하게 하세요. `KINDS`에만 추가하면 어떤 오류가 나는지도 실행해 보세요.",
         ['KINDS["배송"] = "배송 지역이나 도착 날짜를 묻는 말"']),
    cell("r165c", "par_run", "모델 검사와 낱말 검사 합치기", CHECK, "ok = model_ok  #", "ok = model_ok and code_ok  #",
         "모델이 통과시킨 답글에 \"무료\"와 \"환불\"이 들어 있는데도 모두 통과해요. 두 검사 가운데 하나라도 걸리면 `걸림`이 나오게 `ok`를 고쳐 보세요. 통과하는 답글은 한 줄이에요.",
         ["ok = code_ok  #", "ok = model_ok or code_ok  #"]),
    cell("r165d", "ef_miss", "걸린 문장을 고칠 점에 적기", NAME, "problems.append(\"'~니다'로 끝난 문장이 있어요.\")", "problems.append(f\"'{sentence}'를 '~해요'로 바꿔요.\")",
         "고칠 점만 봐서는 어느 문장을 고쳐야 할지 알 수 없어요. `'사과드립니다'를 '~해요'로 바꿔요.`처럼 걸린 문장이 들어가게 고쳐 보세요."),
    cell("r165e", "ef_limit", "검사하지 않을 답글은 쓰지 않기", LOOP, L0, '    if round_no < 3:\n        draft = ask("고칠 점을 보고 다시 써요")',
         "검사는 세 번인데 모델은 네 번 호출해요. 네 번째로 쓴 답글은 검사도 하지 않고 버려요. 검사는 세 번 그대로 두고 모델 호출을 세 번으로 줄여 보세요.",
         ['    if round_no < 2:\n        draft = ask("고칠 점을 보고 다시 써요")']),
    cell("r165f", "choose", "에이전트를 고르는 조건 좁히기", CHOOSE, C0, 'if yes == ["찾아볼 횟수가 입력마다 달라요"]:',
         "운영 서버의 설정을 바꾸는 일까지 에이전트로 골랐어요. 셋째 질문에만 \"예\"라고 답한 일이 에이전트가 되게 조건을 고쳐 보세요."),
])
