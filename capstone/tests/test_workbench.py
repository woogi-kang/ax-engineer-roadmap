"""End-to-end and security regression tests for AX DocOps Workbench (capstone Phase 1)."""

from __future__ import annotations

import base64
import re
import sqlite3
import subprocess
import sys
import threading
import time
import zipfile
import xml.etree.ElementTree as ET
from contextlib import closing
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

CAPSTONE_DIR = Path(__file__).resolve().parents[1]
if str(CAPSTONE_DIR) not in sys.path:
    sys.path.insert(0, str(CAPSTONE_DIR))

from app import report_service  # noqa: E402
from app.db import WorkbenchDB  # noqa: E402
from app.main import MAX_UPLOAD_BYTES, create_app  # noqa: E402
from app.retrieval import search_documents  # noqa: E402
from app.seed import seed_workbench  # noqa: E402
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
            "vendor_biz_no": "314-86-54320",  # 폐업자 테스트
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
            "vendor_biz_no": "314-86-54320",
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


def _create_draft(client: TestClient) -> int:
    res = client.post(
        "/api/reports",
        json={"title": "승인 상태 검토서", "question": "시방서 지체상금률 검토", "role": "legal"},
    )
    assert res.status_code == 200
    assert res.json()["status"] == "DRAFT"
    return int(res.json()["id"])


def _decide(client: TestClient, report_id: int, decision: str, name: str, role: str) -> Any:
    return client.post(
        f"/api/reports/{report_id}/decision",
        json={"decision": decision, "approver_name": name, "approver_role": role},
    )


def _report_and_decision_logs(
    client: TestClient, report_id: int
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    reports = client.get("/api/reports?role=legal").json()
    logs = client.get("/api/audit-logs?role=legal&limit=100").json()
    return (
        next(r for r in reports if r["id"] == report_id),
        [
            log
            for log in logs
            if log["target_id"] == str(report_id)
            and log["action"] in {"REPORT_APPROVED", "REPORT_REJECTED"}
        ],
    )


@pytest.mark.parametrize("first, second", [("APPROVED", "REJECTED"), ("REJECTED", "APPROVED")])
def test_decided_report_cannot_be_decided_again(tmp_path: Path, first: str, second: str) -> None:
    client = TestClient(create_app(data_dir=tmp_path))
    report_id = _create_draft(client)
    assert _decide(client, report_id, first, "박임원", "exec").status_code == 200
    before = _report_and_decision_logs(client, report_id)
    file_before = client.get(f"/api/reports/{report_id}/download?role=legal").content

    # Neither the opposite decision nor the same decision by another person is accepted
    for decision in (second, first):
        again = _decide(client, report_id, decision, "이법무", "legal")
        assert again.status_code == 400
        assert first in again.json()["detail"]

    # The first decision stays as it was: status, approver, audit log, and HWPX file
    assert _report_and_decision_logs(client, report_id) == before
    report, logs = before
    assert (report["status"], report["approved_by"]) == (first, "박임원 (exec)")
    assert [log["detail"]["approver"] for log in logs] == ["박임원"]
    assert client.get(f"/api/reports/{report_id}/download?role=legal").content == file_before


def _decide_at_once(
    app: FastAPI, db_file: Path, report_id: int, calls: list[tuple[str, str, str]]
) -> list[tuple[str, int]]:
    """Send every decision while all of them can still read the report as DRAFT."""
    outcomes: list[tuple[str, int]] = []

    def run(decision: str, name: str, role: str) -> None:
        res = _decide(TestClient(app), report_id, decision, name, role)
        outcomes.append((name, res.status_code))

    threads = [threading.Thread(target=run, args=call) for call in calls]
    with closing(sqlite3.connect(db_file, isolation_level=None)) as blocker:
        blocker.execute("BEGIN IMMEDIATE")  # readers pass, writers wait
        for thread in threads:
            thread.start()
        time.sleep(0.3)
        blocker.execute("ROLLBACK")
    for thread in threads:
        thread.join(timeout=30)
    return outcomes


@pytest.mark.parametrize("rival", ["REJECTED", "APPROVED"])
def test_only_one_of_two_simultaneous_decisions_wins(tmp_path: Path, rival: str) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)
    report_id = _create_draft(client)

    outcomes = _decide_at_once(
        app,
        tmp_path / "workbench.db",
        report_id,
        [("APPROVED", "박임원", "exec"), (rival, "이법무", "legal")],
    )
    assert sorted(code for _, code in outcomes) == [200, 400]
    winner = next(name for name, code in outcomes if code == 200)
    loser = next(name for name, code in outcomes if code == 400)

    report, logs = _report_and_decision_logs(client, report_id)
    assert report["approved_by"].startswith(winner)
    assert [log["detail"]["approver"] for log in logs] == [winner]
    assert logs[0]["action"] == f"REPORT_{report['status']}"

    # Two approvals share one file name, so the late one must not write the file either
    dl = client.get(f"/api/reports/{report_id}/download?role=legal")
    markdown = get_hwpx_tool().parse_hwpx(dl.content).markdown
    assert winner in markdown
    assert loser not in markdown


def test_report_stays_draft_when_hwpx_rendering_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = TestClient(create_app(data_dir=tmp_path))
    report_id = _create_draft(client)

    def broken_render(**_: Any) -> Path:
        raise ValueError("템플릿 오류")

    with monkeypatch.context() as patched:
        patched.setattr(report_service, "_render_report_hwpx", broken_render)
        assert _decide(client, report_id, "APPROVED", "박임원", "exec").status_code == 400
    report, logs = _report_and_decision_logs(client, report_id)
    assert (report["status"], report["approved_by"], logs) == ("DRAFT", "", [])
    assert _decide(client, report_id, "APPROVED", "박임원", "exec").status_code == 200


def test_decision_during_draft_rendering_is_not_reset_to_draft(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = TestClient(create_app(data_dir=tmp_path))
    render = report_service._render_report_hwpx

    def decide_while_rendering(**kwargs: Any) -> Path:
        path = render(**kwargs)
        if not kwargs["approved_by"]:  # the draft row is already listed while its file is written
            report_id = client.get("/api/reports?role=legal").json()[0]["id"]
            assert _decide(client, report_id, "APPROVED", "박임원", "exec").status_code == 200
        return path

    monkeypatch.setattr(report_service, "_render_report_hwpx", decide_while_rendering)
    created = client.post(
        "/api/reports",
        json={"title": "승인 상태 검토서", "question": "시방서 지체상금률 검토", "role": "legal"},
    ).json()
    assert (created["status"], created["approved_by"]) == ("APPROVED", "박임원 (exec)")


def test_path_traversal_blocked_and_uuid_storage_used(tmp_path: Path) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)
    hwpx_tool = get_hwpx_tool()
    valid_hwpx = hwpx_tool.create_hwpx_bytes(title="테스트 문서", paragraphs=["제1조 본문"])
    b64 = base64.b64encode(valid_hwpx).decode("ascii")

    # 1) Path traversal via doc_family_id or version is blocked with HTTP 400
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

    bad_version = client.post(
        "/api/documents/upload",
        headers={"X-AX-Role": "legal"},
        json={
            "doc_family_id": "SAFE-DOC",
            "title": "악성 버전 경로 테스트",
            "version": "../v1.0",
            "acl_roles": ["legal"],
            "filename": "test.hwpx",
            "content_base64": b64,
            "actor_role": "legal",
        },
    )
    assert bad_version.status_code == 400

    # 2) Uploaded bytes are stored under server-generated UUID + allowlisted extension (never user input)
    uploads_dir = (tmp_path / "uploads").resolve()
    before_files = set(uploads_dir.iterdir()) if uploads_dir.exists() else set()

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
    after_files = set(uploads_dir.iterdir())
    new_files = list(after_files - before_files)
    assert len(new_files) == 1
    saved = new_files[0]
    assert saved.resolve().is_relative_to(uploads_dir)
    assert re.fullmatch(r"[0-9a-f]{32}\.hwpx", saved.name)
    assert "SAFE-DOC" not in saved.name
    assert "payload" not in saved.name
    assert "evil" not in saved.name

    # 3) Unknown extensions fall back to '.bin' under a UUID filename
    before_unknown = set(uploads_dir.iterdir())
    unknown_ext = client.post(
        "/api/documents/upload",
        headers={"X-AX-Role": "legal"},
        json={
            "doc_family_id": "SAFE-UNKNOWN",
            "title": "미등록 확장자 테스트",
            "version": "v1.0",
            "acl_roles": ["legal"],
            "filename": "script.sh",
            "content_base64": base64.b64encode("제1조 테스트 메모".encode("utf-8")).decode("ascii"),
            "actor_role": "legal",
        },
    )
    assert unknown_ext.status_code == 200
    new_unknown = list(set(uploads_dir.iterdir()) - before_unknown)
    assert len(new_unknown) == 1
    assert re.fullmatch(r"[0-9a-f]{32}\.bin", new_unknown[0].name)


def test_download_report_ignores_tampered_db_hwpx_path(tmp_path: Path) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)

    create_res = client.post(
        "/api/reports",
        headers={"X-AX-Role": "legal"},
        json={
            "title": "경로 하드닝 검증 보고서",
            "question": "시방서 지체상금률 검토",
            "role": "legal",
            "public_api_mode": "replay",
        },
    )
    assert create_res.status_code == 200
    report_id = create_res.json()["id"]

    # Even if the stored hwpx_path column were tampered to an external path,
    # download_report derives the filename solely from report_id + validated status enum.
    secret_file = tmp_path / "secret.txt"
    secret_file.write_text("TOP_SECRET_DATA", encoding="utf-8")
    with sqlite3.connect(tmp_path / "workbench.db") as conn:
        conn.execute(
            "UPDATE review_reports SET hwpx_path = ? WHERE id = ?",
            (str(secret_file), report_id),
        )

    dl_res = client.get(
        f"/api/reports/{report_id}/download",
        headers={"X-AX-Role": "legal"},
    )
    assert dl_res.status_code == 200
    assert b"TOP_SECRET_DATA" not in dl_res.content
    assert dl_res.content[:2] == b"PK"  # Valid HWPX ZIP from reports_dir


def test_bm25_tfidf_hybrid_retrieval_ranks_relevant_and_drops_zero_scores(
    tmp_path: Path,
) -> None:
    db = WorkbenchDB(tmp_path / "workbench.db")
    seed_workbench(
        db,
        sample_dir=CAPSTONE_DIR / "sample_data",
        uploads_dir=tmp_path / "uploads",
    )

    # 1) Completely unrelated Korean & English queries return [] (no score=0.0 dump)
    ko_unrelated = search_documents(
        db, query="우주정거장 로켓 추진 연료 궤도", role="legal", top_k=5
    )
    assert ko_unrelated.hits == []
    assert ko_unrelated.excluded_superseded >= 1

    en_unrelated = search_documents(
        db, query="completely unrelated banana smoothie recipe", role="legal", top_k=5
    )
    assert en_unrelated.hits == []

    # 2) Empty query still returns eligible latest clauses with score=1.0
    empty_res = search_documents(db, query="   ", role="legal", top_k=5)
    assert len(empty_res.hits) == 5
    assert all(hit["score"] == 1.0 for hit in empty_res.hits)

    # 3) Targeted query ranks the most relevant clause #1 with descending positive scores
    penalty_res = search_documents(
        db, query="지체상금률 상한 발주처 질의 임원 승인", role="legal", top_k=5
    )
    assert len(penalty_res.hits) >= 2
    assert all(hit["score"] > 0 for hit in penalty_res.hits)
    scores = [hit["score"] for hit in penalty_res.hits]
    assert scores == sorted(scores, reverse=True)
    assert penalty_res.hits[0]["doc_family_id"] == "POLICY-CONTRACT-RISK"
    assert "지체상금" in penalty_res.hits[0]["heading"]

    acl_res = search_documents(
        db, query="보안 열람 권한 부서 직급 검색 이전 단계 최신본", role="staff", top_k=5
    )
    assert len(acl_res.hits) >= 1
    assert acl_res.hits[0]["doc_family_id"] == "SPEC-AX-PORTAL"
    assert "열람 권한" in acl_res.hits[0]["heading"]

    table_res = search_documents(
        db, query="Pre-Retrieval ACL 캐시 격리", role="staff", top_k=5
    )
    assert len(table_res.hits) >= 1
    assert table_res.hits[0]["doc_family_id"] == "SPEC-AX-PORTAL"
    assert "제3조" in table_res.hits[0]["heading"]


def test_generalized_policy_vs_spec_cross_review_custom_documents(
    tmp_path: Path,
) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)
    hwpx_tool = get_hwpx_tool()

    # Upload a brand-new policy covering all 4 structured clause rules
    custom_policy_bytes = hwpx_tool.create_hwpx_bytes(
        title="차세대 시스템 보안 및 계약 정책",
        paragraphs=[
            "제1조 (지체상금 상한) 모든 ERP 구축 계약의 지체상금률은 최대 0.12% 이하로 제한한다.",
            "제2조 (하자보수 최소 기준) 하자담보 및 하자보수 기간은 최소 12개월 이상 확보해야 한다.",
            "제3조 (선급금 상한) 선급금 지급 비율은 계약금액의 30% 이하를 상한으로 한다.",
            "제4조 (데이터 보안 및 재위탁) 개인정보의 외부 전송은 금지하며, 업무 재위탁은 발주처 사전 서면 승인이 필수이다.",
        ],
    )
    pol_res = client.post(
        "/api/documents/upload",
        headers={"X-AX-Role": "legal"},
        json={
            "doc_family_id": "POLICY-CUSTOM-SEC",
            "title": "차세대 시스템 보안 및 계약 정책",
            "version": "v1.0",
            "effective_date": "2026-04-20",
            "acl_roles": ["legal", "exec"],
            "filename": "policy_custom_sec.hwpx",
            "content_base64": base64.b64encode(custom_policy_bytes).decode("ascii"),
            "actor_role": "legal",
        },
    )
    assert pol_res.status_code == 200

    # Upload a brand-new spec that violates liquidated damages, warranty floor, advance payment, and security/subcontracting
    custom_spec_bytes = hwpx_tool.create_hwpx_bytes(
        title="차세대 ERP 구축 시방서",
        paragraphs=[
            "제1조 (납품 및 대금 조건) 납품 지연 시 지체상금률 0.20%를 적용하며, 선급금은 계약금액의 40%를 지급한다.",
            "제2조 (하자보수) 본 ERP 시스템의 하자보수 기간은 검수일로부터 6개월로 한다.",
            "제3조 (운영 및 외주) 분석 편의를 위해 고객 개인정보를 별도 승인 없이 외부 전송할 수 있으며, 일부 모듈은 승인 없이 재위탁을 허용한다.",
        ],
    )
    spec_res = client.post(
        "/api/documents/upload",
        headers={"X-AX-Role": "staff"},
        json={
            "doc_family_id": "SPEC-CUSTOM-ERP",
            "title": "차세대 ERP 구축 시방서",
            "version": "v1.0",
            "effective_date": "2026-04-21",
            "acl_roles": ["staff", "legal", "exec"],
            "filename": "spec_custom_erp.hwpx",
            "content_base64": base64.b64encode(custom_spec_bytes).decode("ascii"),
            "actor_role": "staff",
        },
    )
    assert spec_res.status_code == 200

    # 1) Legal role sees all generalized rule violations for SPEC-CUSTOM-ERP vs POLICY-CUSTOM-SEC
    review_res = client.post(
        "/api/review",
        headers={"X-AX-Role": "legal"},
        json={
            "question": "차세대 ERP 구축 시방서의 지체상금률, 하자보수 기간, 선급금, 개인정보 외부 전송 및 재위탁 기준을 검토해줘",
            "role": "legal",
            "public_api_mode": "replay",
            "vendor_biz_no": "211-88-12345",
        },
    )
    assert review_res.status_code == 200
    data = review_res.json()
    findings = data["findings"]

    # Rule 1: Liquidated damages (HIGH: 0.20% > 0.12%)
    assert any(
        f["severity"] == "HIGH"
        and "차세대 ERP 구축 시방서" in f["detail"]
        and "0.20%" in f["detail"]
        and "0.12%" in f["detail"]
        for f in findings
    )
    # Rule 2: Warranty period floor (MEDIUM: 6개월 < 12개월)
    assert any(
        f["severity"] == "MEDIUM"
        and "차세대 ERP 구축 시방서" in f["detail"]
        and "6개월" in f["detail"]
        and "12개월" in f["detail"]
        for f in findings
    )
    # Rule 3: Advance payment cap (MEDIUM: 40.0% > 30.0%)
    assert any(
        f["severity"] == "MEDIUM"
        and "차세대 ERP 구축 시방서" in f["detail"]
        and "40.0%" in f["detail"]
        and "30.0%" in f["detail"]
        for f in findings
    )
    # Rule 4: External transmission & subcontracting governance (MEDIUM)
    assert any(
        f["severity"] == "MEDIUM"
        and "외부 전송" in f["category"]
        and "차세대 ERP 구축 시방서" in f["detail"]
        for f in findings
    )
    assert any(
        f["severity"] == "MEDIUM"
        and "재위탁" in f["category"]
        and "차세대 ERP 구축 시방서" in f["detail"]
        for f in findings
    )

    # 2) Staff role gets ACL boundary INFO finding for custom SPEC-CUSTOM-ERP (not just SPEC-AX-PORTAL)
    staff_review = client.post(
        "/api/review",
        headers={"X-AX-Role": "staff"},
        json={
            "question": "차세대 ERP 구축 시방서의 선급금과 하자보수 조건 검토",
            "role": "staff",
            "public_api_mode": "replay",
            "vendor_biz_no": "211-88-12345",
        },
    )
    assert staff_review.status_code == 200
    staff_data = staff_review.json()
    assert staff_data["governance"]["excluded_acl_chunks"] >= 1
    assert any(
        f["severity"] == "INFO"
        and "ACL 경계" in f["category"]
        and "차세대 ERP 구축 시방서" in f["detail"]
        for f in staff_data["findings"]
    )
    assert all(
        c["doc_family_id"] != "POLICY-CUSTOM-SEC"
        for c in staff_data["matched_clauses"]
    )


def test_warranty_cap_policy_flags_high_for_excessive_vendor_warranty(
    tmp_path: Path,
) -> None:
    app = create_app(data_dir=tmp_path)
    client = TestClient(app)

    pol_md = "제1조 (보증기간 상한) 무상 하자보수 기간은 최대 1년 이하로 제한한다."
    spec_md = "제1조 (유지보수) 수행사는 검수 완료 후 하자보수 기간을 2년으로 보장한다."

    assert (
        client.post(
            "/api/documents/upload",
            headers={"X-AX-Role": "legal"},
            json={
                "doc_family_id": "POLICY-WARRANTY-CAP",
                "title": "무상 하자보수 상한 지침",
                "version": "v1.0",
                "acl_roles": ["legal", "exec"],
                "filename": "warranty_cap.md",
                "content_base64": base64.b64encode(pol_md.encode("utf-8")).decode("ascii"),
                "actor_role": "legal",
            },
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/documents/upload",
            headers={"X-AX-Role": "legal"},
            json={
                "doc_family_id": "CONTRACT-CLOUD-MIG",
                "title": "클라우드 전환 용역 계약서",
                "version": "v1.0",
                "acl_roles": ["staff", "legal", "exec"],
                "filename": "cloud_contract.md",
                "content_base64": base64.b64encode(spec_md.encode("utf-8")).decode("ascii"),
                "actor_role": "legal",
            },
        ).status_code
        == 200
    )

    res = client.post(
        "/api/review",
        headers={"X-AX-Role": "legal"},
        json={
            "question": "클라우드 전환 용역 계약서의 하자보수 기간 상한 검토",
            "role": "legal",
            "public_api_mode": "replay",
        },
    )
    assert res.status_code == 200
    findings = res.json()["findings"]
    assert any(
        f["severity"] == "HIGH"
        and "클라우드 전환 용역 계약서" in f["detail"]
        and "24개월" in f["detail"]
        and "12개월" in f["detail"]
        for f in findings
    )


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
