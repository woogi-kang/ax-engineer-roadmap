"""외부 연결 없이 가상 규정만 검색합니다. 역할 선택은 인증을 흉내 낸 실습 입력입니다."""

import argparse
import json
from datetime import date
from pathlib import Path


DATA = Path(__file__).with_name("policies.json")
TODAY = "2026-07-01"  # 재현할 수 있도록 기준일 고정
HOLD = "답변 보류 · 담당자에게 문의하세요."


def retrieve(docs, role, query, day):
    # 이 단계의 실제 서비스 구현은 인증 서버에서 확인한 권한을 사용합니다.
    visible = [doc for doc in docs if role in doc["readers"]]
    candidates = [
        doc for doc in visible
        if doc["question"] == query and doc["effective"] <= day
    ]
    if not candidates:
        return None

    # 개정판이 시행되면 구판은 폐기합니다. 개정판 만료 후에도 구판을 되살리지 않습니다.
    latest = max(doc["effective"] for doc in candidates)
    matches = [
        doc for doc in candidates
        if doc["effective"] == latest and day <= doc["through"]
    ]
    if len(matches) != 1:
        return None
    return matches[0]


def answer(docs, role, query, day):
    evidence = retrieve(docs, role, query, day)
    if evidence is None:
        return HOLD
    # 생성 모델 없이 원문을 인용합니다. 출처는 검색 결과에서 직접 가져옵니다.
    return f'{evidence["text"]} [{evidence["id"]} · {evidence["effective"]} 시행]'


def check(docs):
    cases = [
        ("staff", "출장 식비 한도", "2026-05-31", "국내 출장 식비는 하루 2만 원까지입니다. [TR-01 · 2026-01-01 시행]"),
        ("staff", "출장 식비 한도", "2026-06-01", "국내 출장 식비는 하루 3만 원까지입니다. [TR-02 · 2026-06-01 시행]"),
        ("staff", "출장 식비 한도", "2027-01-01", "국내 출장 식비는 하루 4만 원까지입니다. [TR-03 · 2027-01-01 시행]"),
        ("staff", "정산 예외 처리", TODAY, HOLD),
        ("finance", "정산 예외 처리", TODAY, "재무팀은 한도를 넘긴 내역을 월말 정산 전에 검토함에 등록합니다. [FI-01 · 2026-01-01 시행]"),
        ("staff", "숙박비 한도", TODAY, HOLD),
        ("staff", "택시비 마감일", TODAY, HOLD),
        ("staff", "식대 얼마예요?", TODAY, HOLD),
    ]
    passed = 0
    for role, query, day, expected in cases:
        result = answer(docs, role, query, day)
        ok = result == expected
        passed += int(ok)
        print("통과" if ok else "실패", role, day, query, "→", result)
    print(f"{passed}/{len(cases)} 통과")
    return 0 if passed == len(cases) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=["staff", "finance"], nargs="?")
    parser.add_argument("query", nargs="?")
    parser.add_argument("--on", type=date.fromisoformat, default=TODAY)
    parser.add_argument("--check", action="store_true", help="기본 자료로 결과 대조")
    args = parser.parse_args()
    if not args.check and not (args.role and args.query):
        parser.error('역할과 질문을 적으세요. 예) staff "출장 식비 한도"')
    try:
        docs = json.loads(DATA.read_text(encoding="utf-8-sig"))
        for doc in docs:
            # ISO 형식으로 통일하면 날짜 문자열을 순서대로 비교할 수 있습니다.
            for field in ("effective", "through"):
                doc[field] = date.fromisoformat(doc[field]).isoformat()
            if not isinstance(doc["readers"], list) or doc["effective"] > doc["through"]:
                raise ValueError
            if not all(isinstance(doc[key], str) and doc[key].strip()
                       for key in ("id", "question", "text")):
                raise ValueError
    except (OSError, ValueError, TypeError, KeyError):
        parser.error("policies.json 파일의 위치와 내용을 확인하세요.")
    if args.check:
        return check(docs)
    print(answer(docs, args.role, args.query.strip(), args.on.isoformat()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
