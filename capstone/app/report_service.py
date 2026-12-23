"""HWPX review report generation and HITL approval workflow."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .db import WorkbenchDB
from .skill_bridge import get_hwpx_tool

APPROVER_ROLES = ("legal", "exec", "admin")
REPORT_STATUS_SUFFIX: dict[str, str] = {
    "DRAFT": "draft",
    "APPROVED": "approved",
    "REJECTED": "rejected",
}


def _render_report_hwpx(
    *,
    template_path: Path,
    output_path: Path,
    title: str,
    approval_status_label: str,
    reviewer_role: str,
    approved_by: str,
    summary: str,
    findings: list[dict[str, Any]],
    citations: list[str],
) -> Path:
    hwpx_tool = get_hwpx_tool()
    findings_table: list[list[str]] = [["구분", "위험도", "검토 내용", "근거 출처"]]
    for f in findings:
        findings_table.append(
            [
                str(f.get("category", "")),
                str(f.get("severity", "")),
                str(f.get("detail", "")),
                str(f.get("citation", "")),
            ]
        )

    replacements = {
        "report_title": title,
        "approval_status": approval_status_label,
        "reviewer_role": reviewer_role,
        "approved_by": approved_by or "승인 대기",
        "summary": summary,
        "citations": ", ".join(citations),
    }
    return hwpx_tool.fill_hwpx_template(
        template_path=template_path,
        output_path=output_path,
        replacements=replacements,
        append_tables=[findings_table],
    )


def create_draft_report(
    db: WorkbenchDB,
    *,
    template_path: Path,
    output_dir: Path,
    title: str,
    review_result: dict[str, Any],
) -> dict[str, Any]:
    """Generate a DRAFT .hwpx review report from a cross-review result."""
    output_dir.mkdir(parents=True, exist_ok=True)
    # Create DB record first to get report_id
    temp_path = output_dir / "pending.hwpx"
    report_id = db.insert_report(
        title=title,
        question=review_result["question"],
        reviewer_role=review_result["role"],
        summary=review_result["summary"],
        findings=review_result["findings"],
        citations=review_result["citations"],
        hwpx_path=str(temp_path),
    )

    final_path = (
        output_dir.resolve()
        / f"review_report_{int(report_id)}_{REPORT_STATUS_SUFFIX['DRAFT']}.hwpx"
    )
    _render_report_hwpx(
        template_path=template_path,
        output_path=final_path,
        title=title,
        approval_status_label="초안(HITL 승인 대기)",
        reviewer_role=review_result["role"],
        approved_by="",
        summary=review_result["summary"],
        findings=review_result["findings"],
        citations=review_result["citations"],
    )
    db.set_draft_path(report_id, str(final_path))
    db.add_audit_log(
        actor_role=review_result["role"],
        action="REPORT_DRAFT_CREATED",
        target_type="report",
        target_id=str(report_id),
        detail={"title": title, "hwpx_path": str(final_path)},
    )
    return db.get_report(report_id) or {}


def decide_report(
    db: WorkbenchDB,
    *,
    template_path: Path,
    output_dir: Path,
    report_id: int,
    decision: str,
    approver_name: str,
    approver_role: str,
) -> dict[str, Any]:
    """Decide a report once: ``DRAFT -> APPROVED`` or ``DRAFT -> REJECTED``.

    Both results are final. A rejected review starts over as a new draft report.
    """
    report = db.get_report(report_id)
    if not report:
        raise KeyError(f"보고서를 찾을 수 없습니다: {report_id}")
    if approver_role not in APPROVER_ROLES:
        raise PermissionError(
            "보고서 최종 승인/반려는 'legal', 'exec' 또는 'admin' 권한만 수행할 수 있습니다."
        )
    normalized = decision.upper()
    if normalized not in ("APPROVED", "REJECTED"):
        raise ValueError("decision은 APPROVED 또는 REJECTED여야 합니다.")

    status_label = "승인 완료(최종본)" if normalized == "APPROVED" else "반려(재검토 필요)"
    suffix = REPORT_STATUS_SUFFIX[normalized]
    out_path = output_dir.resolve() / f"review_report_{int(report['id'])}_{suffix}.hwpx"
    approved_by = f"{approver_name} ({approver_role})"
    # Two approvals write to the same file name, so render only after winning the transition.
    with db.deciding_report(
        report_id, status=normalized, approved_by=approved_by, hwpx_path=str(out_path)
    ):
        _render_report_hwpx(
            template_path=template_path,
            output_path=out_path,
            title=report["title"],
            approval_status_label=status_label,
            reviewer_role=report["reviewer_role"],
            approved_by=approved_by,
            summary=report["summary"],
            findings=report["findings"],
            citations=report["citations"],
        )
    db.add_audit_log(
        actor_role=approver_role,
        action=f"REPORT_{normalized}",
        target_type="report",
        target_id=str(report_id),
        detail={"approver": approver_name, "hwpx_path": str(out_path)},
    )
    return db.get_report(report_id) or {}
