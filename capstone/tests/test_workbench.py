"""End-to-end and security regression tests for AX DocOps Workbench (capstone Phase 1)."""

from __future__ import annotations

import base64
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from fastapi.testclient import TestClient

CAPSTONE_DIR = Path(__file__).resolve().parents[1]
if str(CAPSTONE_DIR) not in sys.path:
    sys.path.insert(0, str(CAPSTONE_DIR))

from app.main import MAX_UPLOAD_BYTES, create_app  # noqa: E402
from app.skill_bridge import get_hwpx_tool  # noqa: E402


def test_acl_and_latest_version_governance_in_cross_review(tmp_path: Path) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)

    # 1) Staff role should NOT see legal-only contract risk policy, and v1.0 must be excluded
    staff_res = client.post(
        "/api/review",
        headers={"X-AX-Role": "staff"},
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
    assert all(
        c["version"] != "v1.0" or c["doc_family_id"] != "SPEC-AX-PORTAL"
        for c in staff_data["matched_clauses"]
    )
    assert all(
        "POLICY-CONTRACT-RISK" != c["doc_family_id"]
        for c in staff_data["matched_clauses"]
    )

    # 2) Legal role CAN see the restricted policy and detects the 0.15% > 0.10% conflict
    legal_res = client.post(
        "/api/review",
        headers={"X-AX-Role": "legal"},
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
        headers={"X-AX-Role": "legal"},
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
        headers={"X-AX-Role": "legal"},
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

    # Download draft HWPX with authorized legal role and verify it parses cleanly
    dl_draft = client.get(
        f"/api/reports/{report_id}/download",
        headers={"X-AX-Role": "legal"},
    )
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
        headers={"X-AX-Role": "exec"},
        json={"decision": "APPROVED", "approver_name": "박임원", "approver_role": "exec"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "APPROVED"

    dl_final = client.get(
        f"/api/reports/{report_id}/download?role=exec",
    )
    assert dl_final.status_code == 200
    parsed_final = hwpx_tool.parse_hwpx(dl_final.content)
    assert "승인 완료(최종본)" in parsed_final.title
    assert "박임원 (exec)" in parsed_final.markdown

    # Audit logs recorded both draft creation and approval (accessible to legal/exec)
    logs_res = client.get("/api/audit-logs?limit=20", headers={"X-AX-Role": "legal"})
    assert logs_res.status_code == 200
    actions = {log["action"] for log in logs_res.json()}
    assert {"REPORT_DRAFT_CREATED", "REPORT_APPROVED"}.issubset(actions)


def test_path_traversal_blocked_and_filename_sanitized(tmp_path: Path) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)
    hwpx_tool = get_hwpx_tool()
    valid_hwpx = hwpx_tool.create_hwpx_bytes(title="테스트 문서", paragraphs=["제1조 본문"])
    b64 = base64.b64encode(valid_hwpx).decode("ascii")

    # 1) Path traversal via doc_family_id is blocked with HTTP 400
    bad_family = client.post(
        "/api/documents/upload",
        headers={"X-AX-Role": "legal"},
        json={
            "doc_family_id": "../../evil",
            "title": "악성 경로 테스트",
            "version": "v1.0",
            "acl_roles": ["legal"],
            "filename": "test.hwpx",
            "content_base64": b64,
            "actor_role": "legal",
        },
    )
    assert bad_family.status_code == 400
    assert not list(tmp_path.parent.glob("*evil*"))
    assert not list(tmp_path.glob("*evil*"))

    # 2) Path traversal inside filename is sanitized strictly inside uploads/
    nested_filename = client.post(
        "/api/documents/upload",
        headers={"X-AX-Role": "legal"},
        json={
            "doc_family_id": "SAFE-DOC",
            "title": "파일명 정규화 테스트",
            "version": "v1.0",
            "acl_roles": ["legal"],
            "filename": "../../evil/../../payload.hwpx",
            "content_base64": b64,
            "actor_role": "legal",
        },
    )
    assert nested_filename.status_code == 200
    uploads_dir = (tmp_path / "uploads").resolve()
    saved_files = list(uploads_dir.glob("SAFE-DOC_v1.0_*"))
    assert len(saved_files) == 1
    assert saved_files[0].resolve().is_relative_to(uploads_dir)
    assert ".." not in saved_files[0].name


def test_rbac_blocks_unauthorized_audit_logs_and_restricted_reports(tmp_path: Path) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)

    # Create a legal-role report containing restricted policy findings
    create_res = client.post(
        "/api/reports",
        headers={"X-AX-Role": "legal"},
        json={
            "title": "법무 전용 리스크 보고서",
            "question": "시방서 지체상금률 검토",
            "role": "legal",
            "public_api_mode": "replay",
        },
    )
    assert create_res.status_code == 200
    report_id = create_res.json()["id"]

    # Audit logs: missing role and staff role MUST be denied (403)
    assert client.get("/api/audit-logs").status_code == 403
    assert client.get("/api/audit-logs?role=staff").status_code == 403
    assert (
        client.get("/api/audit-logs", headers={"X-AX-Role": "staff"}).status_code == 403
    )
    assert (
        client.get("/api/audit-logs", headers={"X-AX-Role": "legal"}).status_code == 200
    )
    assert (
        client.get("/api/audit-logs", headers={"X-AX-Role": "admin"}).status_code == 200
    )

    # Restricted report list & download: staff or missing role cannot see or download
    staff_reports = client.get("/api/reports?role=staff").json()
    assert all(r["id"] != report_id for r in staff_reports)
    assert client.get(f"/api/reports/{report_id}/download").status_code == 403
    assert (
        client.get(
            f"/api/reports/{report_id}/download", headers={"X-AX-Role": "staff"}
        ).status_code
        == 403
    )
    assert (
        client.get(
            f"/api/reports/{report_id}/download", headers={"X-AX-Role": "legal"}
        ).status_code
        == 200
    )


def test_malformed_hwpx_returns_400_and_oversized_upload_returns_413(
    tmp_path: Path,
) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)

    # 1) Malformed ZIP masquerading as .hwpx -> HTTP 400 (NOT 500)
    malformed = client.post(
        "/api/documents/upload",
        headers={"X-AX-Role": "staff"},
        json={
            "doc_family_id": "BAD-HWPX",
            "title": "손상된 파일",
            "version": "v1.0",
            "acl_roles": ["staff"],
            "filename": "corrupt.hwpx",
            "content_base64": base64.b64encode(b"not-a-valid-zip").decode("ascii"),
            "actor_role": "staff",
        },
    )
    assert malformed.status_code == 400

    # 2) Oversized upload (> 10 MiB decoded) -> HTTP 413
    oversized_bytes = b"A" * (MAX_UPLOAD_BYTES + 1024)
    oversized = client.post(
        "/api/documents/upload",
        headers={"X-AX-Role": "staff"},
        json={
            "doc_family_id": "HUGE-DOC",
            "title": "대용량 파일",
            "version": "v1.0",
            "acl_roles": ["staff"],
            "filename": "huge.txt",
            "content_base64": base64.b64encode(oversized_bytes).decode("ascii"),
            "actor_role": "staff",
        },
    )
    assert oversized.status_code == 413


def test_index_html_uses_escape_html_for_dynamic_fields() -> None:
    html = (CAPSTONE_DIR / "app" / "static" / "index.html").read_text(encoding="utf-8")
    assert "function escapeHtml(" in html
    for expected in (
        "escapeHtml(d.title)",
        "escapeHtml(d.version)",
        "escapeHtml(d.doc_family_id)",
        "escapeHtml(f.detail)",
        "escapeHtml(f.citation)",
        "escapeHtml(r.title)",
        "escapeHtml(r.approved_by",
        "escapeHtml(l.actor_role)",
        "escapeHtml(l.action)",
        "escapeHtml(data.detail",
    ):
        assert expected in html, f"Missing XSS escaping in index.html: {expected}"


def test_import_app_main_has_no_runtime_disk_side_effects(tmp_path: Path) -> None:
    isolated_data = tmp_path / "should_not_exist"
    env = {"AX_WORKBENCH_DATA_DIR": str(isolated_data)}
    proc = subprocess.run(
        [
            sys.executable,
            "-c",
            f"import sys; sys.path.insert(0, {str(CAPSTONE_DIR)!r}); import app.main",
        ],
        env={**__import__("os").environ, **env},
        capture_output=True,
        text=True,
        check=True,
    )
    assert proc.returncode == 0
    assert not isolated_data.exists()


def test_sample_hwpx_files_conform_to_owpml_structure() -> None:
    sample_dir = CAPSTONE_DIR / "sample_data"
    hwpx_files = sorted(sample_dir.glob("*.hwpx"))
    assert len(hwpx_files) == 4
    for path in hwpx_files:
        with zipfile.ZipFile(path, "r") as zf:
            names = set(zf.namelist())
            assert zf.infolist()[0].filename == "mimetype"
            assert zf.infolist()[0].compress_type == zipfile.ZIP_STORED
            assert "version.xml" in names
            hpf = ET.fromstring(zf.read("Contents/content.hpf"))
            hrefs = {
                el.attrib["id"]: el.attrib["href"]
                for el in hpf.iter()
                if el.tag.endswith("}item") or el.tag == "item"
            }
            assert hrefs["header"] == "header.xml"
            assert hrefs["section0"] == "section0.xml"
            header = ET.fromstring(zf.read("Contents/header.xml"))
            assert any(el.tag.endswith("}refList") for el in header.iter())
            sec = ET.fromstring(zf.read("Contents/section0.xml"))
            assert any(el.tag.endswith("}secPr") for el in sec.iter())
