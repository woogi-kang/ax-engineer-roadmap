from pathlib import Path

MANUAL = Path(__file__).resolve().parent.parent / "data" / "manual"
SIZE = 60


def split_fixed(text: str, size: int, overlap: int) -> list[str]:
    """글자 수로 자르기: size글자씩, 앞 조각과 overlap글자를 겹쳐요."""
    pieces = []
    # 1단계: size글자씩 잘라 pieces에 담아요
    return pieces


def fixed_chunks(path: Path) -> list[dict]:
    """파일 하나를 SIZE글자씩 겹치지 않게 잘라요. 조각마다 파일 이름, 제목, 번호를 붙여요."""
    text = path.read_text(encoding="utf-8")
    title = text.splitlines()[0].replace("# ", "")
    chunks = []
    for i, piece in enumerate(split_fixed(text, SIZE, 0), start=1):
        chunks.append({"source": path.name, "title": title, "no": i, "content": piece})
    return chunks


def split_paragraphs(path: Path) -> list[dict]:
    """빈 줄로 나눈 문단 하나를 조각 하나로 만들어요. 제목 줄은 조각으로 세지 않아요."""
    text = path.read_text(encoding="utf-8")
    chunks = []
    # 1단계: 문단마다 fixed_chunks()와 같은 꼬리표(source, title, no, content)를 붙여 담아요
    return chunks


# 저장할 때 쓸 자르는 법이에요. 6단계에서 split_paragraphs로 바꿔요.
SPLIT = fixed_chunks


def all_chunks(split) -> list[dict]:
    """매뉴얼 파일을 이름 순서대로 split으로 잘라 리스트 하나에 모아요."""
    chunks = []
    for path in sorted(MANUAL.glob("*.md")):
        chunks += split(path)
    return chunks


# 여기부터는 받은 그대로 써요. 자른 결과를 확인하는 코드예요.
def sentences() -> list[str]:
    """매뉴얼 본문의 문장을 모아요. 이 매뉴얼의 문장은 모두 "요."로 끝나요."""
    found = []
    for path in sorted(MANUAL.glob("*.md")):
        body = path.read_text(encoding="utf-8").split("\n\n", 1)[1]
        found += [s.strip() for s in body.replace("요.", "요.\n").splitlines() if s.strip()]
    return found


if __name__ == "__main__":
    print("겹쳐 자르기:", split_fixed("가나다라마바사아자차", 4, 1))
    total = sentences()
    for name, split in [("60자씩", fixed_chunks), ("문단", split_paragraphs)]:
        chunks = all_chunks(split)
        whole = [s for s in total if [c for c in chunks if s in c["content"]]]
        print(f"{name}: 조각 {len(chunks)}개, 통째로 든 문장 {len(whole)}/{len(total)}")
        print("  둘째 조각:", chunks[1] if len(chunks) > 1 else "(없음)")
    print("저장할 조각:", len(all_chunks(SPLIT)))
