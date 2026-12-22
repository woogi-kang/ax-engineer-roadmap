"""164강 실습 칸을 만들어요. 표준 라이브러리만 쓰고 모델과 LangSmith는 부르지 않아요.

    python3 tools/gen_practice.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "162-langgraph-state" / "tools"))

from practice_cells import build  # noqa: E402

TOKENS = '''# 할 일: total_tokens가 안쪽 실행의 토큰까지 모두 더하게 고쳐요.
def run(name: str, tokens: int = 0, children: list | None = None) -> dict:
    return {"name": name, "tokens": tokens, "children": children or []}


# 수업에서 받은 실행 기록 두 개예요. 토큰은 입력과 출력을 더한 수예요.
good = run("LangGraph", children=[
    run("classify", children=[run("RunnableSequence", children=[run("ChatOllama", 77), run("PydanticOutputParser")])]),
    run("thank"),
])
bad = run("LangGraph", children=[
    run("classify", children=[run("RunnableSequence", children=[run("ChatOllama", 80), run("PydanticOutputParser")])]),
    run("apologize", children=[run("ChatOllama", 161)]),
])


def total_tokens(run: dict) -> int:
    return run["tokens"]


print("좋은 리뷰:", total_tokens(good))
print("나쁜 리뷰:", total_tokens(bad))
'''

ENV = '''# 할 일: 보낼 곳이 둘 다 적힌 설정을 where_to가 알려 주게 고쳐요.
def read_env(text: str) -> dict:
    return dict(line.split("=", 1) for line in text.strip().splitlines())


def where_to(env: dict) -> str:
    if env.get("LANGSMITH_TRACING") != "true":
        return "안 보내요"
    if "LANGSMITH_API_KEY" not in env:
        return "키가 없어서 거절돼요"
    # 여기에 검사를 더해요.
    if "LANGSMITH_AGENT_ID" in env:
        return f"{env['LANGSMITH_AGENT_ID']} 에이전트로 가요"
    return f"{env.get('LANGSMITH_PROJECT', 'default')} 프로젝트로 가요"


ENVS = {
    "수업 설정": """LANGSMITH_TRACING=true
LANGSMITH_API_KEY=practice
LANGSMITH_PROJECT=cafe-review""",
    "에이전트만": """LANGSMITH_TRACING=true
LANGSMITH_API_KEY=practice
LANGSMITH_AGENT_ID=cafe-agent
LANGSMITH_AGENT_ENVIRONMENT=local""",
    "수업 설정에 에이전트를 더함": """LANGSMITH_TRACING=true
LANGSMITH_API_KEY=practice
LANGSMITH_PROJECT=cafe-review
LANGSMITH_AGENT_ID=cafe-agent
LANGSMITH_AGENT_ENVIRONMENT=local""",
}
for name, text in ENVS.items():
    print(f"{name}: {where_to(read_env(text))}")
'''

TWO = '''# 할 일: 답글이 두 문장이면 True, 아니면 False를 돌려주게 two_sentences를 채워요.
def two_sentences(outputs: dict) -> bool:
    """답글 프롬프트에 '두 문장만 써요'라고 적었어요. 지켰는지 봐요."""
    return True


# 오른쪽은 사람이 먼저 매긴 답이에요.
CASES = [
    ("오래 기다리게 해서 죄송해요. 다음에는 진동벨로 알려 드릴게요.", True),
    ("죄송해요! 자리를 넓혀 볼게요!", True),
    ("불편을 드려 죄송해요.", False),
    ("죄송해요. 음악을 줄일게요. 또 오세요.", False),
]
same = 0
for reply, want in CASES:
    got = two_sentences({"reply": reply})
    same += got == want
    print("O" if got else "X", reply)
print(f"사람과 같은 답: {same}/{len(CASES)}")
'''

COMPARE = '''# 할 일: 고친 뒤에 새로 틀린 예를 worse에 모아요.
# 실험 두 개의 label_match예요. 연습하려고 지은 점수예요.
before = {"친절해요": True, "20분 기다렸어요": True, "뷰는 예쁜데 커피가 써요": False, "가격이 비싸네요": True}
after = {"친절해요": True, "20분 기다렸어요": True, "뷰는 예쁜데 커피가 써요": True, "가격이 비싸네요": False}

print(f"점수: {sum(before.values())}/{len(before)} → {sum(after.values())}/{len(after)}")

better = [review for review in before if not before[review] and after[review]]
worse = []

print("좋아진 예:", better)
print("나빠진 예:", worse)
'''

PHONE = '''# 할 일: 세 가지로 쓴 전화번호는 모두 가리고, 주문 번호는 그대로 두게 PHONE을 고쳐요.
import re

PHONE = r"010-\\d{4}-\\d{4}"

LINES = [
    "010-1234-5678로 연락 주세요.",
    "010 1234 5678로 연락 주세요.",
    "01012345678로 연락 주세요.",
    "주문 번호는 2026-1223-0007이에요.",
]
for line in LINES:
    print(re.sub(PHONE, "<전화번호>", line))
'''

SLIM = '''# 할 일: 맨 위뿐 아니라 안쪽 실행에서도 inputs와 outputs를 빼게 slim을 고쳐요.
import json

trace = {
    "name": "LangGraph", "ms": 1607, "inputs": {"question": "010-1234-5678로 연락 주세요."}, "outputs": {},
    "children": [
        {"name": "ChatOllama", "ms": 1602, "inputs": {"prompts": ["Human: 010-1234-5678로 연락 주세요."]},
         "outputs": {"text": "010-1234-5678로 연락드릴게요."}, "children": []},
    ],
}


def slim(run: dict) -> dict:
    """회사 밖으로는 이름과 시간만 보내기로 했어요."""
    small = {key: value for key, value in run.items() if key not in ("inputs", "outputs")}
    return small


sent = slim(trace)
print("보내는 실행:", sent["name"], [child["name"] for child in sent.get("children", [])])
print("남은 전화번호:", json.dumps(sent, ensure_ascii=False).count("010-1234-5678"))
'''

CELLS = [
    {"id": "tokens", "page": 9, "part": "2 · 실행 기록", "title": "나무 안쪽 토큰까지 더하기", "code": TOKENS,
     "goal": "맨 위 실행의 토큰만 읽어서 0이 나와요. children 안의 실행도 같은 함수로 더해서 좋은 리뷰는 77, 나쁜 리뷰는 241이 나오게 고쳐요.",
     "answer": [('    return run["tokens"]\n', '    return run["tokens"] + sum(total_tokens(child) for child in run["children"])\n')],
     "wrong": {"바로 아래만 더함": [('    return run["tokens"]\n', '    return run["tokens"] + sum(child["tokens"] for child in run["children"])\n')]}},
    {"id": "env", "page": 11, "part": "3 · LangSmith로 보내기", "title": "기록이 어디로도 안 가는 설정 찾기", "code": ENV,
     "goal": "LANGSMITH_AGENT_ID와 LANGSMITH_PROJECT가 둘 다 있으면 ‘보낼 곳이 둘이라 아무 데도 안 가요’를 돌려주게 고쳐요. 에이전트만 있는 설정은 그대로 가야 해요.",
     "answer": [("    # 여기에 검사를 더해요.\n", '    if "LANGSMITH_AGENT_ID" in env and "LANGSMITH_PROJECT" in env:\n        return "보낼 곳이 둘이라 아무 데도 안 가요"\n')],
     "wrong": {"에이전트만 봄": [("    # 여기에 검사를 더해요.\n", '    if "LANGSMITH_AGENT_ID" in env:\n        return "보낼 곳이 둘이라 아무 데도 안 가요"\n')],
               "맨 뒤에 넣음": [("    return f\"{env.get('LANGSMITH_PROJECT', 'default')} 프로젝트로 가요\"\n",
                            "    if \"LANGSMITH_AGENT_ID\" in env and \"LANGSMITH_PROJECT\" in env:\n        return \"보낼 곳이 둘이라 아무 데도 안 가요\"\n    return f\"{env.get('LANGSMITH_PROJECT', 'default')} 프로젝트로 가요\"\n")]}},
    {"id": "two", "page": 13, "part": "4 · 평가", "title": "두 문장인지 보는 평가 함수 쓰기", "code": TWO,
     "goal": "지금은 무엇을 넣어도 True예요. 답글을 문장으로 나눠 세어서 사람이 매긴 답과 네 개 모두 같아지게 채워요. 문장은 마침표나 느낌표로 끝나요.",
     "answer": [("    return True\n", '    parts = outputs["reply"].replace("!", ".").split(".")\n    return len([part for part in parts if part.strip()]) == 2\n')],
     "wrong": {"빈 조각도 셈": [("    return True\n", '    return len(outputs["reply"].replace("!", ".").split(".")) == 2\n')],
               "마침표만 셈": [("    return True\n", '    return outputs["reply"].count(".") == 2\n')]}},
    {"id": "worse", "page": 17, "part": "5 · LangSmith로 평가", "title": "점수가 같은 두 실험에서 나빠진 예 찾기", "code": COMPARE,
     "goal": "점수는 둘 다 3/4이라 달라진 게 없어 보여요. 앞에서는 맞고 뒤에서는 틀린 예를 worse에 모아요.",
     "answer": [("worse = []\n", "worse = [review for review in before if before[review] and not after[review]]\n")],
     "wrong": {"달라진 예를 모두 모음": [("worse = []\n", "worse = [review for review in before if before[review] != after[review]]\n")]}},
    {"id": "phone", "page": 20, "part": "6 · 개인정보 가리기", "title": "띄어 쓰거나 붙여 쓴 번호도 가리기", "code": PHONE,
     "goal": "첫 줄만 가려졌어요. 숫자 사이에 하이픈이 있어도, 빈칸이 있어도, 아무것도 없어도 찾게 PHONE을 고쳐요. 주문 번호까지 가리면 안 돼요.",
     "answer": [('r"010-\\d{4}-\\d{4}"', 'r"010[- ]?\\d{4}[- ]?\\d{4}"')],
     "wrong": {"아무 숫자나 찾음": [('r"010-\\d{4}-\\d{4}"', 'r"\\d{3,4}[- ]?\\d{4}[- ]?\\d{4}"')],
               "빈칸만 더함": [('r"010-\\d{4}-\\d{4}"', 'r"010[- ]\\d{4}[- ]\\d{4}"')]}},
    {"id": "slim", "page": 22, "part": "7 · 실제 상황", "title": "안쪽 실행에 남은 번호까지 빼기", "code": SLIM,
     "goal": "맨 위 실행에서는 글자를 뺐는데 번호가 두 번 남아 있어요. children 안의 실행도 같은 함수를 거치게 고쳐요. ChatOllama 실행 자체는 남아 있어야 해요.",
     "answer": [("    return small\n", '    small["children"] = [slim(child) for child in run["children"]]\n    return small\n')],
     "wrong": {"children을 통째로 뺌": [('("inputs", "outputs")', '("inputs", "outputs", "children")')]}},
]

if __name__ == "__main__":
    build(HERE.parent, "tools/gen_practice.py", CELLS, mini=False)
