from pathlib import Path

MANUAL = Path(__file__).resolve().parent.parent / "data" / "manual"


def split_fixed(text: str, size: int, overlap: int) -> list[str]:
    """글자 수로 자르기: size글자씩, 앞 조각과 overlap글자를 겹쳐요."""
    pieces = []
    start = 0
    while start < len(text):
        pieces.append(text[start:start + size])
        start += size - overlap
    return pieces


def split_paragraphs(path: Path) -> list[dict]:
    """빈 줄로 나눈 문단 하나를 조각 하나로 만들고, 파일 이름과 제목을 붙여요."""
    text = path.read_text(encoding="utf-8")
    blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
    title = blocks[0].replace("# ", "")
    chunks = []
    for i, block in enumerate(blocks[1:], start=1):
        chunks.append({"source": path.name, "title": title, "no": i, "content": block})
    return chunks


if __name__ == "__main__":
    text = (MANUAL / "shipping.md").read_text(encoding="utf-8")

    print("== 글자 수로 60자씩, 겹침 없이 ==")
    for piece in split_fixed(text, 60, 0):
        print(repr(piece))
    print()

    print("== 글자 수로 60자씩, 15자 겹치기 ==")
    for piece in split_fixed(text, 60, 15)[:3]:
        print(repr(piece))
    print()

    print("== 문단으로 나누고 제목 붙이기 ==")
    all_chunks = []
    for path in sorted(MANUAL.glob("*.md")):
        all_chunks += split_paragraphs(path)
    for chunk in all_chunks[:4]:
        print(chunk)
    print("조각 수:", len(all_chunks))
