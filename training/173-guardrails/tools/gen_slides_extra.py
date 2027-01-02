"""173강 슬라이드에만 쓰는 출력을 받는 스크립트예요. 모델은 호출하지 않아요.

이 폴더에서 실행해요.

    uv run --with langchain tools/gen_slides_extra.py

173-05: 이메일 패턴에 \\w를 쓰면 한글 "이에요"까지 지우는 것을 보고, guard.py의 영문·숫자 패턴과 비교해요.
173-06: PIIMiddleware의 기본 이메일 찾기(detect_email)에 한국어 문장과 영어 문장을 넣어 보고, 그 패턴을 출력해요.
173-07: 전화번호 미들웨어를 detector 없이 만들 때 나오는 오류 메시지예요.
결과는 tools/out/173-05.txt~173-07.txt에만 저장해요. README의 출력(173-01~04)은 바꾸지 않아요.
"""

import inspect
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "src"))

from guard import EMAIL_PATTERN  # noqa: E402
from langchain.agents.middleware import PIIMiddleware  # noqa: E402
from langchain.agents.middleware.pii import detect_email  # noqa: E402

W_PATTERN = r"[\w.%+-]+@[\w-]+(?:\.[\w-]+)+"
text = "메일은 minji@example.com이에요."
lines = [f"\\w 패턴:      {re.sub(W_PATTERN, '<이메일>', text)}", f"영문·숫자 패턴: {re.sub(EMAIL_PATTERN, '<이메일>', text)}"]
(OUT / "173-05.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))

lines = []
for sentence in ["주문 내역은 minji@example.com으로 보내 주세요.", "Send the order details to minji@example.com please."]:
    found = [m["value"] for m in detect_email(sentence)]
    lines.append(f"{sentence}  → {found}")
pattern = re.search(r'pattern = r"(.*?)"', inspect.getsource(detect_email)).group(1)
lines.append(f"기본 패턴: {pattern}")
(OUT / "173-06.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))

try:
    PIIMiddleware("phone", strategy="mask")
except ValueError as error:
    line = f"ValueError: {error}"
(OUT / "173-07.txt").write_text(line + "\n", encoding="utf-8")
print(line)
