def check(answer: str, sources: list[str], given: list[str], not_found: str) -> list[str]:
    """RAG 5강의 check()와 같은 네 가지를 봐요. 문제가 없으면 빈 목록이에요."""
    problems = []
    for source in sources:
        if source not in given:
            problems.append(f"가져오지 않은 출처를 적었어요: {source}")
    if not_found in answer and answer != not_found:
        problems.append("없다고 하면서 다른 말도 했어요")
    if answer != not_found and not sources:
        problems.append("출처 없이 답했어요")
    if "sources" in answer:
        problems.append("답 글자에 sources가 섞였어요")
    return problems


if __name__ == "__main__":
    # 모델과 DB 없이, 정해 둔 답으로 검사만 해 봐요.
    given = ["seats.md#1", "seats.md#3", "hours.md#2"]
    not_found = "매뉴얼에 없는 내용이에요. 직원에게 여쭤봐 주세요."
    for answer, sources in [
        ("영수증 아래쪽에 적혀 있어요.", ["seats.md#1"]),
        ("영수증 아래쪽에 적혀 있어요.", ["wifi.md#1"]),
        ("매장 벽에 붙어 있어요.", []),
        (not_found + " 벽도 한번 보세요.", []),
        (not_found, []),
    ]:
        print(answer, sources)
        print("  →", ", ".join(check(answer, sources, given, not_found)) or "통과")
