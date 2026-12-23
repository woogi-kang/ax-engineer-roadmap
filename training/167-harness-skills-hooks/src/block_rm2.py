"""block_rm.py의 둘째 판이에요. 글자 대신 낱말로 나눠서 rm에 r 옵션이 붙었는지 봐요."""

import json
import shlex
import sys

event = json.load(sys.stdin)
command = event.get("tool_input", {}).get("command", "")
lexer = shlex.shlex(command, posix=True, punctuation_chars=True)  # ;와 &&도 따로 떼요.
lexer.whitespace_split = True
words = list(lexer)  # 따옴표로 묶은 글은 낱말 하나로 남아요.

for i, word in enumerate(words):
    if word != "rm":
        continue
    short = [w for w in words[i + 1 :] if w.startswith("-") and not w.startswith("--")]
    if any("r" in w.lower() for w in short) or "--recursive" in words[i + 1 :]:
        print(f"막음: '{command}'은 폴더를 통째로 지워요. 지울 파일을 사람에게 확인받아요.", file=sys.stderr)
        sys.exit(2)

sys.exit(0)
