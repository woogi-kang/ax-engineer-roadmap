"""LLM 강의 README의 응답 자리를 실제 모델 응답으로 채워요.

응답 자리는 README의 출력 칸에 한 줄로, 또는 표 칸 안에 적어 둬요.

    ⟦응답 대기: 138-01⟧

각 강의의 tools/gen_responses.py가 tools/out/138-01.txt처럼 같은 이름의 파일을 만들면,
이 스크립트가 그 표시를 파일 내용으로 바꿔요. 응답 안에 백틱 세 개가 있으면 바깥 칸의 백틱을 하나 더 길게 써요. 표 칸 안의 자리(줄이 | 로 시작)는 파일의 첫 줄만 `…`로 감싸 넣어요. 파일이 없는 자리는 그대로 두고 목록만 알려 줘요.

    python3 tools/fill_llm_responses.py 138-llm-how-it-works
    python3 tools/fill_llm_responses.py --check 138-llm-how-it-works   # 남은 자리만 세기
"""

import re
import sys
from pathlib import Path

MARK = re.compile(r"⟦응답 대기: ([0-9a-z-]+)⟧")
FENCED = re.compile(r"^(`{3,})(.*)\n⟦응답 대기: ([0-9a-z-]+)⟧\n\1$", re.M)


def fill(lesson: Path, check_only: bool) -> int:
    readme = lesson / "README.md"
    out_dir = lesson / "tools" / "out"
    text = readme.read_text(encoding="utf-8")
    missing = []

    def swap(m: re.Match) -> str:
        path = out_dir / f"{m.group(1)}.txt"
        if check_only or not path.exists():
            missing.append(m.group(1))
            return m.group(0)
        body = path.read_text(encoding="utf-8").strip("\n")
        line_start = text.rfind("\n", 0, m.start()) + 1
        if text.startswith("|", line_start):
            first = body.splitlines()[0].strip()
            if first.startswith("`"):
                return first
            return f"`` {first} ``" if "`" in first else f"`{first}`"
        return body

    def swap_fenced(m: re.Match) -> str:
        path = out_dir / f"{m.group(3)}.txt"
        if check_only or not path.exists():
            return m.group(0)
        body = path.read_text(encoding="utf-8").strip("\n")
        fence = "`" * max([len(m.group(1))] + [len(run) + 1 for run in re.findall(r"`{3,}", body)])
        return f"{fence}{m.group(2)}\n{body}\n{fence}"

    text = FENCED.sub(swap_fenced, original := text)
    new = MARK.sub(swap, text)
    if not check_only and new != original:
        readme.write_text(new, encoding="utf-8")
    print(f"{lesson.name}: 남은 응답 자리 {len(missing)}개", *missing)
    return len(missing)


if __name__ == "__main__":
    args = sys.argv[1:]
    check = "--check" in args
    lessons = [a for a in args if a != "--check"]
    if not lessons:
        sys.exit(__doc__)
    root = Path(__file__).resolve().parent.parent
    left = sum(fill(root / name, check) for name in lessons)
    sys.exit(1 if check and left else 0)
