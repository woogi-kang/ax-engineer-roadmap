from datetime import date
from hashlib import sha256
from pathlib import Path

from users import SCOPES

DOCS = Path(__file__).resolve().parent / "docs"


def read_doc(path: Path) -> list[dict]:
    """빈 줄로 나눈 문단 하나가 조각 하나예요. 머리말의 값은 조각마다 붙여요."""
    text = path.read_text(encoding="utf-8")
    title, head, *blocks = [b.strip() for b in text.split("\n\n") if b.strip()]
    info = dict(line.split(": ", 1) for line in head.splitlines())
    if info["공개 범위"] not in SCOPES["관리자"]:
        raise ValueError(f"{path.name}의 공개 범위를 확인해 주세요: {info['공개 범위']}")
    ends_on = info.get("종료일")
    return [
        {
            "doc": path.name,
            "no": no,
            "title": title.removeprefix("# "),
            "scope": info["공개 범위"],
            "starts_on": date.fromisoformat(info["시행일"]),
            "ends_on": date.fromisoformat(ends_on) if ends_on else None,
            "content": block,
            "hash": sha256(block.encode()).hexdigest(),
        }
        for no, block in enumerate(blocks, start=1)
    ]


def read_docs(folder: Path = DOCS) -> dict[tuple, dict]:
    """모든 문서를 읽어 {(문서, 번호): 조각}으로 모아요."""
    return {(c["doc"], c["no"]): c for path in sorted(folder.glob("*.md")) for c in read_doc(path)}
