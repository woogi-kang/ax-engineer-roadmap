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


def cell(cid, slide, title, code, old=None, new=None, hint=None, wrong=()):
    _, k, t = [x for x in STARTS if x[0] <= PAGE[slide]][-1]
    c = {"id": cid, "chain": cid, "page": PAGE[slide], "title": title, "part": f"{k[1:]} · {t}", "code": code}
    if old:
        assert code.count(old) == 1, cid
        c.update(fix=code.replace(old, new), wrong=[code.replace(old, w) for w in wrong], hint=hint + SAME)
    return c


TOOLS = '''main_tools = ["Agent", "Edit"]          # 메인의 --tools에 적은 도구
agents = {
    "price-checker": ["Read"],           # tools: Read
    "log-reader": None,                  # tools 줄이 없어요
}

def tools_of(name):
    """서브에이전트가 실제로 쓸 수 있는 도구를 반환해요."""
    wanted = agents[name]
    if wanted is None:
        return main_tools               # 적지 않으면 메인의 도구를 이어받아요
    return [t for t in wanted if t in main_tools]

for name in agents:
    print(name, tools_of(name) or "쓸 도구가 없어서 실패해요")
print("메인이 파일을 고칠 수 있나요?", "네" if "Edit" in main_tools else "아니요")'''

WHO = '''events = [
    {"tool": "Agent", "parent_tool_use_id": None},
    {"tool": "Read main.py", "parent_tool_use_id": "toolu_01"},
    {"tool": "Read products.md", "parent_tool_use_id": "toolu_01"},
    {"tool": "Edit products.md", "parent_tool_use_id": None},
]

def who(event):
    return "메인"  # 서브에이전트가 한 일이면 "서브"를 반환하게 고쳐 보세요

for event in events:
    print(who(event), "|", event["tool"])
edits = [who(e) for e in events if e["tool"].startswith("Edit")]
print("파일을 고친 쪽:", ", ".join(edits))'''

SIZE = '''# 메인이 모델에 보내는 글자 수를 비교해요. 숫자는 모두 연습용이니 바꿔 보세요.
FILES = 40          # 읽을 파일 수
SIZE = 3000         # 파일 하나의 글자 수
CALLS = 5           # 파일을 읽은 다음 메인이 모델을 호출하는 횟수
AGENT_TOOL = 4000   # Agent 도구의 설명과 안내 글
REPORT = 300        # 서브에이전트의 보고

direct = FILES * SIZE * CALLS
handed = (AGENT_TOOL + REPORT) * CALLS

print(f"직접 하기  {direct:>9,}자")
print(f"맡기기     {handed:>9,}자")
print("메인의 입력이 적은 쪽:", "맡기기" if handed < direct else "직접 하기")'''

SPLIT = '''def should_split(task):
    """서브에이전트에게 맡길 일이면 True를 반환해요."""
    return task["files"] > 1

tasks = [
    {"name": "문서 60개에서 옛 상품 이름 찾기", "files": 60, "needs_detail": False},
    {"name": "두 파일의 스프링노트 가격 비교하기", "files": 2, "needs_detail": False},
    {"name": "오류 로그 30개를 보고 다음에 고칠 곳 정하기", "files": 30, "needs_detail": True},
    {"name": "설정 파일 하나 고치기", "files": 1, "needs_detail": True},
    {"name": "지난달 회의록 25개 요약하기", "files": 25, "needs_detail": False},
]

for task in tasks:
    print("맡기기" if should_split(task) else "직접 하기", "|", task["name"])'''

REPORT = '''# 서브에이전트가 전달한 보고예요. 메인은 파일을 읽지 않고 이 글만 받아요.
reports = {
    "결론만 적은 보고": "스프링노트와 볼펜의 가격이 달라요",
    "값을 적은 보고": "스프링노트: 4500 / 5000\\n볼펜: 5000 / 5000",
}

def check(report):
    """두 가격을 비교해서 정말 다른 상품만 반환해요."""
    found = []
    for line in report.split("\\n"):
        if ":" not in line:
            return "확인할 수 없어요. 원본 파일을 다시 봐요"
        product, prices = line.split(": ")
        left, right = prices.split(" / ")
        found.append(product)  # 두 가격이 다를 때만 추가하게 고쳐 보세요
    return f"가격이 다른 상품: {', '.join(found)} (비교한 상품 {len(report.splitlines())}개)"

for name, report in reports.items():
    print(name, "|", check(report))'''
R0 = "        found.append(product)  # 두 가격이 다를 때만 추가하게 고쳐 보세요"

build(HERE, "강의에서 쓴 서브에이전트 설정, 실행 기록, 보고를 옮긴 코드(브라우저 Python 3.14에서 실행)", [
    cell("r169a", "agent_md", "서브에이전트가 쓸 수 있는 도구 확인하기", TOOLS, 'main_tools = ["Agent", "Edit"]  ', 'main_tools = ["Agent", "Read"]  ',
         "메인에 Read가 없어서 price-checker가 실패해요. 첫 줄의 `main_tools`만 고쳐서 두 서브에이전트가 Read를 쓰고, 메인과 log-reader 모두 파일을 고치지 못하게 하세요.",
         ['main_tools = ["Agent", "Read", "Edit"]  ']),
    cell("r169b", "mark", "누가 파일을 고쳤는지 찾기", WHO, 'return "메인"  # 서브에이전트가 한 일이면 "서브"를 반환하게 고쳐 보세요', 'return "서브" if event["parent_tool_use_id"] else "메인"',
         "지금은 모두 메인이 한 일로 나와요. `parent_tool_use_id`에 값이 있으면 `서브`를 반환하게 `who`를 고쳐 보세요. 고친 다음 마지막 줄에서 상품 목록을 누가 고쳤는지 봐요.",
         ['return "메인" if event["parent_tool_use_id"] else "서브"']),
    cell("r169c", "tokens", "파일 수에 따라 메인의 입력 비교하기", SIZE),
    cell("r169d", "when", "맡길 일과 직접 할 일 나누기", SPLIT, 'return task["files"] > 1', 'return task["files"] > 3 and not task["needs_detail"]',
         "지금은 파일이 두 개만 돼도 맡겨요. 파일 두세 개로 끝나거나 메인이 자세한 내용을 봐야 하는 일(`needs_detail`)은 직접 하도록, 13쪽의 기준에 맞게 고쳐 보세요.",
         ['return task["files"] > 3']),
    cell("r169e", "evidence", "보고에 적힌 가격을 코드로 다시 비교하기", REPORT, R0, "        if left != right:\n            found.append(product)",
         "가격이 같은 볼펜까지 다른 상품으로 나와요. 한 줄에 적힌 두 가격이 다를 때만 `found`에 추가하게 고쳐 보세요. 결론만 적은 보고에는 비교할 가격이 없어서, 코드를 고쳐도 맞는지 확인할 수 없어요."),
])
