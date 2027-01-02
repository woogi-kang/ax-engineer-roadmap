"""프롬프트를 바꿔 본 결과를 tools/out/165-05.txt ~ 165-07.txt에 저장해요.

    uv run --with ollama --with pydantic tools/variants.py

165-05: 종류의 뜻을 적지 않은 분류 프롬프트와 지금 프롬프트(12쪽, 실습 2)
165-06: 고칠 점에 검사에 걸린 문장까지 적었을 때와, 답글을 쓰는 프롬프트에 예시를 넣었을 때(실습 4)
165-07: 사과나 고칠 점이 빠진 답글과 둘 다 있는 답글을 모델이 평가한 결과(18쪽 노트)
"""

import contextlib
import io
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
sys.path.insert(0, str(SRC))
sys.dont_write_bytecode = True

from llm import ask  # noqa: E402


def load(name: str, start: str, end: str) -> dict:
    """src 파일을 start부터 end 앞까지만 실행하고, 거기서 만든 변수와 함수를 반환해요."""
    code = (SRC / name).read_text(encoding="utf-8")
    space = {"__name__": name}
    exec(code[code.index(start):code.index(end)], space)
    return space


def save(case_id: str, text: str) -> None:
    (HERE / "out" / f"{case_id}.txt").write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


def vague_router() -> str:
    r = load("route.py", "from typing", "for message in")
    vague = "고객 메시지를 주문, 불만, 기타 중 하나로 나눠요."
    lines = []
    for message in ["선물 포장도 해 주나요?", "울릉도에서도 받을 수 있어요?", "이름 새긴 것도 반품돼요?",
                    "볼펜을 어제 받았는데 다른 색으로 바꿀 수 있어요?", "만년필 팔아요?"]:
        lines.append(message)
        for label, router in (("이름만", vague), ("뜻까지", r["ROUTER"])):
            kind = r["Route"].model_validate_json(ask(router, message, schema=r["Route"])).kind
            lines.append(f"  {label} [{kind}] {ask(r['HANDLERS'][kind], message)}")
    return "\n".join(lines)


def better_fix() -> str:
    code = (SRC / "evaluate_fix.py").read_text(encoding="utf-8")
    old_check = '''    if any(s.strip().endswith("니다") for s in sentences):
        problems.append("'~습니다'가 있어요. 모든 문장을 '~해요'로 끝내요.")'''
    new_check = '''    for s in sentences:
        if s.strip().endswith("니다"):
            problems.append(f"'{s.strip()}'를 '~해요'로 끝나는 문장으로 바꿔요.")'''
    old_writer = '답글을 해요체 두 문장으로 써요."'
    new_writer = '답글을 해요체 두 문장으로 써요. 예: 상자가 찌그러진 채로 가서 죄송해요. 다음부터는 완충재를 한 겹 더 넣어 보낼게요."'
    assert code.count(old_check) == 1 and code.count(old_writer) == 1
    out = []
    for title, changed in (("고칠 점에 걸린 문장 적기", code.replace(old_check, new_check)),
                           ("쓰는 프롬프트에 예시 넣기", code.replace(old_writer, new_writer))):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exec(compile(changed, "evaluate_fix.py", "exec"), {"__name__": "__main__"})
        out.append(f"== {title}\n" + buffer.getvalue().rstrip())
    return "\n".join(out)


def judge() -> str:
    v = load("evaluate_fix.py", "from pydantic", "def rule_check")
    code = (SRC / "evaluate_fix.py").read_text(encoding="utf-8")
    prompt = re.search(r'"(쇼핑몰 답글을 평가해요\..*?)"', code).group(1)
    lines = []
    for label, reply in (("사과 없음", "포장 때문에 불편하셨겠어요. 다음부터는 테이프를 한 줄만 붙일게요."),
                         ("고칠 점 없음", "상자를 뜯기 힘들게 포장해서 죄송해요. 앞으로 더 노력할게요."),
                         ("둘 다 있음", "상자를 뜯기 힘들게 포장해서 죄송해요. 다음부터는 테이프를 한 줄만 붙일게요.")):
        result = v["Review"].model_validate_json(ask(prompt, f"리뷰: {v['review']}\n답글: {reply}", schema=v["Review"]))
        lines.append(f"{label}: {'통과' if result.good else '걸림'} | {reply} | {result.feedback}")
    return "\n".join(lines)


if __name__ == "__main__":
    save("165-05", vague_router())
    save("165-06", better_fix())
    save("165-07", judge())
