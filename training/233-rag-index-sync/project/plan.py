from common import EMBED_MODEL, connect
from source import read_docs

FIELDS = ("title", "scope", "starts_on", "ends_on", "hash")


def read_index(conn, model: str) -> dict[tuple, dict]:
    """색인도 원본과 같은 {(문서, 번호): 조각} 모양으로 읽어요."""
    rows = conn.execute(
        "SELECT doc, no, title, scope, starts_on, ends_on, hash FROM help_chunks WHERE model = %s", (model,)
    ).fetchall()
    return {(doc, no): dict(zip(FIELDS, values)) for doc, no, *values in rows}


def make_plan(source: dict, index: dict) -> dict[str, list]:
    """원본과 색인을 비교해서 조각의 위치를 네 묶음으로 나눠요."""
    plan = {"새것": [], "바뀐 것": [], "그대로": [], "지워진 것": []}
    for key, chunk in source.items():
        if key not in index:
            plan["새것"].append(key)
        elif any(chunk[name] != index[key][name] for name in FIELDS):
            plan["바뀐 것"].append(key)
        else:
            plan["그대로"].append(key)
    plan["지워진 것"] = [key for key in index if key not in source]
    return plan


def show(plan: dict[str, list]) -> str:
    return ", ".join(f"{name} {len(keys)}" for name, keys in plan.items())


if __name__ == "__main__":
    with connect() as conn:
        plan = make_plan(read_docs(), read_index(conn, EMBED_MODEL))
    print(show(plan))
    for name in ("새것", "바뀐 것", "지워진 것"):
        for doc, no in plan[name]:
            print(f"  {name}: {doc}#{no}")
