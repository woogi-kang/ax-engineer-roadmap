"""End-to-end tests for AX DocOps Workbench (capstone Phase 1)."""

from __future__ import annotations

import base64
import sys
from pathlib import Path

from fastapi.testclient import TestClient

CAPSTONE_DIR = Path(__file__).resolve().parents[1]
if str(CAPSTONE_DIR) not in sys.path:
    sys.path.insert(0, str(CAPSTONE_DIR))

from app.main import create_app  # noqa: E402
from app.skill_bridge import get_hwpx_tool  # noqa: E402


def test_acl_and_latest_version_governance_in_cross_review(tmp_path: Path) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)

    # 1) Staff role should NOT see legal-only contract risk policy, and v1.0 must be excluded
    staff_res = client.post(
        "/api/review",
        json={
            "question": "시방서 지체상금률과 열람 권한 기준 검토해줘",
            "role": "staff",
            "public_api_mode": "replay",
            "vendor_biz_no": "211-88-12345",
        },
    )
    assert staff_res.status_code == 200
    staff_data = staff_res.json()
    assert staff_data["governance"]["excluded_superseded_chunks"] >= 1
    assert staff_data["governance"]["excluded_acl_chunks"] >= 1
    assert all(c["version"] != "v1.0" or c["doc_family_id"] != "SPEC-AX-PORTAL" for c in staff_data["matched_clauses"])
    assert all("POLICY-CONTRACT-RISK" != c["doc_family_id"] for c in staff_data["matched_clauses"])

    # 2) Legal role CAN see the restricted policy and detects the 0.15% > 0.10% conflict
    legal_res = client.post(
        "/api/review",
        json={
            "question": "시방서 지체상금률과 열람 권한 기준 검토해줘",
            "role": "legal",
            "public_api_mode": "replay",
            "vendor_biz_no": "314-86-54321",  # 폐업자 테스트
        },
    )
    assert legal_res.status_code == 200
    legal_data = legal_res.json()
    assert legal_data["governance"]["excluded_acl_chunks"] == 0
    high_findings = [f for f in legal_data["findings"] if f["severity"] == "HIGH"]
    # Both contract penalty conflict (0.15% > 0.10%) and closed vendor (폐업자) should be HIGH
    assert len(high_findings) >= 2
    assert any("0.15%" in f["detail"] and "0.10%" in f["detail"] for f in high_findings)
    assert any("폐업자" in f["detail"] for f in high_findings)
    # Also includes kr_law and kr_bizinfo public API cross-references
    assert {"kr_g2b", "kr_nts_biz", "kr_law", "kr_bizinfo"}.issubset(
        legal_data["public_api_results"].keys()
    )
    assert any("법제처" in c for c in legal_data["citations"])
    assert any("기업마당 지원사업" in c for c in legal_data["citations"])


def test_hwpx_upload_supersedes_previous_version(tmp_path: Path) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)
    hwpx_tool = get_hwpx_tool()

    new_hwpx = hwpx_tool.create_hwpx_bytes(
        title="공공 AX 문서 포털 구축 시방서",
        paragraphs=[
            "제1조 (개정) 지체상금률 0.09%로 완화 조정한다.",
        ],
    )
    upload_res = client.post(
        "/api/documents/upload",
        json={
            "doc_family_id": "SPEC-AX-PORTAL",
            "title": "공공 AX 문서 포털 구축 시방서",
            "version": "v2.1",
            "effective_date": "2026-04-20",
            "acl_roles": ["staff", "legal", "exec"],
            "filename": "spec_v2.1.hwpx",
            "content_base64": base64.b64encode(new_hwpx).decode("ascii"),
            "actor_role": "legal",
        },
    )
    assert upload_res.status_code == 200
    assert upload_res.json()["version"] == "v2.1"

    latest_docs = client.get("/api/documents?role=staff&include_superseded=false").json()
    spec_docs = [d for d in latest_docs if d["doc_family_id"] == "SPEC-AX-PORTAL"]
    assert len(spec_docs) == 1
    assert spec_docs[0]["version"] == "v2.1"


def test_report_generation_hitl_approval_and_hwpx_download(tmp_path: Path) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)
    hwpx_tool = get_hwpx_tool()

    create_res = client.post(
        "/api/reports",
        json={
            "title": "공공 AX 입찰 검토서",
            "question": "시방서 지체상금률 리스크 검토",
            "role": "legal",
            "public_api_mode": "replay",
            "vendor_biz_no": "314-86-54321",
        },
    )
    assert create_res.status_code == 200
    report = create_res.json()
    report_id = report["id"]
    assert report["status"] == "DRAFT"

    # Download draft HWPX and verify it parses cleanly
    dl_draft = client.get(f"/api/reports/{report_id}/download")
    assert dl_draft.status_code == 200
    parsed_draft = hwpx_tool.parse_hwpx(dl_draft.content)
    assert "초안(HITL 승인 대기)" in parsed_draft.title

    # Staff cannot approve
    denied = client.post(
        f"/api/reports/{report_id}/decision",
        json={"decision": "APPROVED", "approver_name": "김담당", "approver_role": "staff"},
    )
    assert denied.status_code == 403

    # Exec approves and regenerated HWPX reflects final approved status
    approved = client.post(
        f"/api/reports/{report_id}/decision",
        json={"decision": "APPROVED", "approver_name": "박임원", "approver_role": "exec"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "APPROVED"

    dl_final = client.get(f"/api/reports/{report_id}/download")
    assert dl_final.status_code == 200
    parsed_final = hwpx_tool.parse_hwpx(dl_final.content)
    assert "승인 완료(최종본)" in parsed_final.title
    assert "박임원 (exec)" in parsed_final.markdown

    # Audit logs recorded both draft creation and approval
    logs = client.get("/api/audit-logs?limit=20").json()
    actions = {log["action"] for log in logs}
    assert {"REPORT_DRAFT_CREATED", "REPORT_APPROVED"}.issubset(actions)
