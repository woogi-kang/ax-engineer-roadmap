"""CLAUDE.md 끝에 상품 설명 300줄을 붙여요. 규칙 파일이 길 때의 토큰 수를 보려는 거예요."""

with open("CLAUDE.md", "a", encoding="utf-8") as f:
    f.write("\n## 상품 설명\n\n")
    for n in range(1, 301):
        f.write(f"- 상품 {n}번: 계절 한정 노트예요. 표지와 속지 색을 고객이 고를 수 있어요.\n")
