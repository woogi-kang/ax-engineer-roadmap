"""CLAUDE.md 끝에 메뉴 설명 300줄을 붙여요. 규칙 파일이 길 때의 토큰 수를 보려는 거예요."""

with open("CLAUDE.md", "a", encoding="utf-8") as f:
    f.write("\n## 메뉴 설명\n\n")
    for n in range(1, 301):
        f.write(f"- 메뉴 {n}번: 계절 한정 음료예요. 우유와 시럽 양을 손님이 고를 수 있어요.\n")
