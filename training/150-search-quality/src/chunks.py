from pathlib import Path

MANUAL = Path(__file__).resolve().parent.parent / "data" / "manual"


def split_paragraphs(path: Path) -> list[dict]:
    """3강과 같아요. 빈 줄로 나눈 문단 하나를 조각 하나로 만들고, 파일 이름과 제목을 붙여요."""
    text = path.read_text(encoding="utf-8")
    blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
    title = blocks[0].replace("# ", "")
    chunks = []
    for i, block in enumerate(blocks[1:], start=1):
        chunks.append({"source": path.name, "title": title, "no": i, "content": block})
    return chunks


def all_chunks() -> list[dict]:
    chunks = []
    for path in sorted(MANUAL.glob("*.md")):
        chunks += split_paragraphs(path)
    return chunks
