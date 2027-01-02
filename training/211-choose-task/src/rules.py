import re


def by_rule(text: str) -> str:
    """낱말과 숫자만 보고 나눠요. 모델은 호출하지 않아요."""
    if re.search("알레르기|못 만지|취소|환불|바꿔|변경|망가졌|책임자", text):
        return "사람"
    counts = [int(n) for n in re.findall(r"(\d+) ?(?:개|권)", text)]
    if sum(counts) > 30:
        return "사람"
    if "스탬프" in text and re.search("오늘|내일", text):
        return "사람"
    has_day = re.search(r"\d+일|\d+/\d+|내일", text)
    has_time = re.search(r"\d+시", text)
    has_way = re.search("찾|가지러|픽업|방문|퀵", text)
    if counts and has_day and has_time and has_way:
        return "접수"
    return "되묻기"
