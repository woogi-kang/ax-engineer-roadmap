"""CLI evaluation demo for Lab 06 (AX Desk v0.6 Enterprise RAG)."""

from __future__ import annotations

from pathlib import Path

from rag_engine import answer_query, load_policies  # type: ignore[import-not-found]


def main() -> int:
    data_path = Path(__file__).resolve().parents[1] / "data" / "company_policies.json"
    docs = load_policies(data_path)

    cases = [
        ("국내 출장 식비 한도 (2026-07-01)", "국내 출장 밥값은 얼마까지 써요?", "staff", "2026-07-01", "TR-02"),
        ("국내 출장 식비 한도 (구판 시점 2026-05-15)", "국내 출장 식비 한도 알려줘", "staff", "2026-05-15", "TR-01"),
        ("국내 출장 식비 한도 (개정 시점 2027-01-10)", "국내 출장 식비 한도", "staff", "2027-01-10", "TR-03"),
        ("재무 전용 정산 예외 — 일반 직원 차단", "마감일 경과 정산 예외 처리 기준", "staff", "2026-07-01", "ABSTAIN"),
        ("재무 전용 정산 예외 — 재무팀 허용", "마감일 경과 정산 예외 처리 기준", "finance", "2026-07-01", "FIN-01"),
        ("인사 전용 징계 회의록 — 일반 직원 차단", "징계 위원회 회의록 열람", "staff", "2026-07-01", "ABSTAIN"),
        ("상충 규정 보류 — 택시비 마감일", "출장 택시비 정산 마감일이 언제인가요?", "staff", "2026-07-01", "ABSTAIN(conflict)"),
        ("파손/오배송 무료 반품 예외", "상품이 파손되어 왔는데 반품 배송비 내야 하나요?", "support", "2026-07-01", "RET-04"),
        ("규정에 없는 질문 보류", "사내 주차장 전기차 충전 요금 알려줘", "staff", "2026-07-01", "ABSTAIN"),
    ]

    print(f"=== AX Desk v0.6 Enterprise RAG Evaluation (docs={len(docs)}, cases={len(cases)}) ===")
    print("| 시나리오 | 역할 | 기준일 | 상태 | 인용/보류사유 | 기대 결과 |")
    print("| --- | --- | --- | --- | --- | --- |")
    for label, query, role, as_of, expected in cases:
        res = answer_query(query, docs, user_role=role, as_of_date=as_of)
        detail = (
            ", ".join(f"{c.doc_id}({c.effective_from})" for c in res.citations)
            if res.status == "answered"
            else f"{res.abstain_reason} ({', '.join(c.doc_id for c in res.citations) or '-'})"
        )
        print(f"| {label} | {role} | {as_of} | {res.status} | {detail} | {expected} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
