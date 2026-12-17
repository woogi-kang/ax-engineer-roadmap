"""Seed realistic Korean .hwpx sample documents, report template, and Mock PMS/ERP records."""

from __future__ import annotations

from pathlib import Path

from .db import WorkbenchDB
from .ingest import ingest_document
from .skill_bridge import get_hwpx_tool


def ensure_sample_hwpx_files(sample_dir: Path, *, force: bool = False) -> dict[str, Path]:
    """Create valid OWPML .hwpx sample documents and a review report template if missing (or force=True)."""
    sample_dir.mkdir(parents=True, exist_ok=True)
    hwpx_tool = get_hwpx_tool()

    paths = {
        "spec_v1": sample_dir / "spec_ax_portal_v1.0.hwpx",
        "spec_v2": sample_dir / "spec_ax_portal_v2.0.hwpx",
        "policy_legal": sample_dir / "company_contract_risk_policy_v1.0.hwpx",
        "report_template": sample_dir / "review_report_template.hwpx",
    }

    if force or not paths["spec_v1"].exists():
        hwpx_tool.create_hwpx(
            paths["spec_v1"],
            title="공공 AX 문서 포털 구축 시방서 (구버전)",
            paragraphs=[
                "제1조 (목적) 본 시방서는 사내 문서 검색 포털 시범 구축 기준을 정한다.",
                "제2조 (지체상금) 구버전 기준 지체상금률 0.08%를 적용한다.",
            ],
            tables=[
                [
                    ["항목", "구버전 기준", "비고"],
                    ["지체상금률", "지체일수당 0.08%", "v2.0에서 개정됨"],
                ]
            ],
        )

    if force or not paths["spec_v2"].exists():
        hwpx_tool.create_hwpx(
            paths["spec_v2"],
            title="공공 AX 문서 포털 구축 시방서",
            paragraphs=[
                "제1조 (목적) 본 시방서는 사내 HWPX·PDF 문서 활용 AI 검색 및 보고서 자동화 포털 구축 요구사항을 정의한다.",
                "제2조 (보안 및 열람 권한) 모든 검색 결과는 사용자 부서·직급 열람 권한(ACL)을 검색 이전 단계에서 반영하고 최신본 문서만 노출해야 한다.",
                "제3조 (계약 특수조건) 납품 지연 시 지체상금률 0.15%를 부과하며, 하자보수 기간은 검수일로부터 24개월로 한다.",
            ],
            tables=[
                [
                    ["항목", "요구 기준", "비고"],
                    ["지체상금률", "지체일수당 0.15%", "특수조건 제3조"],
                    ["열람 권한", "Pre-Retrieval ACL 필수", "캐시 격리 포함"],
                    ["보고서 출력", "표준 HWPX 양식 자동 생성", "HITL 승인 후 확정"],
                ]
            ],
        )

    if force or not paths["policy_legal"].exists():
        hwpx_tool.create_hwpx(
            paths["policy_legal"],
            title="사내 공공입찰 계약 리스크 검토 기준 (법무·임원 전용)",
            paragraphs=[
                "제1조 (적용 범위) 본 기준은 공공 입찰 시방서 및 계약서 검토 시 법무팀과 임원진만 열람한다.",
                "제2조 (지체상금 상한) 사내 표준 계약 기준상 허용 가능한 최대 지체상금률 0.10%를 초과하는 공고는 반드시 발주처 질의 또는 임원 예외 승인을 거쳐야 한다.",
                "제3조 (협력사 검증) 계약 체결 전 국세청 사업자등록 상태조회를 통해 계속사업자 여부를 필수 확인하며, 휴·폐업 사업자는 계약을 보류한다.",
            ],
            tables=[
                [
                    ["검토 항목", "사내 허용 상한", "초과 시 조치"],
                    ["지체상금률", "0.10% 이하", "발주처 질의 및 임원 승인 필수"],
                    ["협력사 상태", "계속사업자(01)", "휴·폐업 시 계약 보류"],
                ]
            ],
        )

    if force or not paths["report_template"].exists():
        hwpx_tool.create_hwpx(
            paths["report_template"],
            title="{{report_title}} [{{approval_status}}]",
            paragraphs=[
                "1. 검토 개요",
                "{{summary}}",
                "2. 근거 출처 목록",
                "{{citations}}",
                "3. 상세 교차 검토 결과 (아래 표 참조)",
            ],
            tables=[
                [
                    ["문서 상태", "{{approval_status}}"],
                    ["작성 역할", "{{reviewer_role}}"],
                    ["최종 승인자", "{{approved_by}}"],
                ]
            ],
        )

    return paths


def seed_workbench(db: WorkbenchDB, sample_dir: Path, uploads_dir: Path) -> Path:
    """Populate initial HWPX documents and Mock PMS/ERP projects if DB is empty."""
    paths = ensure_sample_hwpx_files(sample_dir)

    if not db.list_documents(include_superseded=True):
        # 1) Ingest v1.0 first, then v2.0 of the same family so v1.0 becomes superseded
        ingest_document(
            db,
            doc_family_id="SPEC-AX-PORTAL",
            title="공공 AX 문서 포털 구축 시방서",
            version="v1.0",
            effective_date="2026-01-10",
            acl_roles=["staff", "legal", "exec"],
            filename=paths["spec_v1"].name,
            raw_bytes=paths["spec_v1"].read_bytes(),
            actor_role="system",
            storage_dir=uploads_dir,
        )
        ingest_document(
            db,
            doc_family_id="SPEC-AX-PORTAL",
            title="공공 AX 문서 포털 구축 시방서",
            version="v2.0",
            effective_date="2026-04-01",
            acl_roles=["staff", "legal", "exec"],
            filename=paths["spec_v2"].name,
            raw_bytes=paths["spec_v2"].read_bytes(),
            actor_role="system",
            storage_dir=uploads_dir,
        )
        # 2) Ingest legal/exec restricted contract risk policy
        ingest_document(
            db,
            doc_family_id="POLICY-CONTRACT-RISK",
            title="사내 공공입찰 계약 리스크 검토 기준",
            version="v1.0",
            effective_date="2026-03-01",
            acl_roles=["legal", "exec"],
            filename=paths["policy_legal"].name,
            raw_bytes=paths["policy_legal"].read_bytes(),
            actor_role="system",
            storage_dir=uploads_dir,
        )

    if not db.list_pms_projects():
        db.upsert_pms_project(
            {
                "project_code": "PRJ-2025-04",
                "project_name": "공공 문서 AI 검색 시범사업 (1차)",
                "client_name": "한국디지털행정진흥원",
                "vendor_name": "(주)한빛시스템즈",
                "vendor_biz_no": "211-88-12345",
                "budget_krw": 320000000,
                "status": "완료",
                "risk_notes": "스캔 PDF 표 인식률 저하로 일정 2주 지연 이력 있음(HWPX 원본 확보 권장)",
                "acl_roles": ["staff", "legal", "exec"],
            }
        )
        db.upsert_pms_project(
            {
                "project_code": "PRJ-2025-11",
                "project_name": "건설 도면·시방서 전처리 외주 용역",
                "client_name": "국토인프라안전관리공단",
                "vendor_name": "(주)구일엔지니어링",
                "vendor_biz_no": "314-86-54321",
                "budget_krw": 180000000,
                "status": "정산 보류",
                "risk_notes": "협력사 폐업 주의 — 국세청 사업자 상태 재확인 및 대체 협력사 검토 필요",
                "acl_roles": ["legal", "exec"],
            }
        )

    return paths["report_template"]
