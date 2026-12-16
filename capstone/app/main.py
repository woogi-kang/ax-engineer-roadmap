"""FastAPI application for AX DocOps Workbench (Phase 1 capstone service)."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from .db import WorkbenchDB
from .ingest import ingest_document
from .report_service import create_draft_report, decide_report
from .review_service import run_cross_review
from .seed import seed_workbench
from .skill_bridge import get_public_api_registry

BASE_DIR = Path(__file__).resolve().parents[1]
STATIC_INDEX = Path(__file__).resolve().parent / "static" / "index.html"


class DocumentUploadPayload(BaseModel):
    doc_family_id: str = Field(..., min_length=2)
    title: str = Field(..., min_length=2)
    version: str = Field(..., min_length=1)
    effective_date: str = Field(default="2026-04-15")
    acl_roles: list[str] = Field(default_factory=lambda: ["staff", "legal", "exec"])
    filename: str = Field(..., min_length=1)
    content_base64: str = Field(..., min_length=1)
    actor_role: str = Field(default="staff")


class CrossReviewPayload(BaseModel):
    question: str = Field(..., min_length=2)
    role: str = Field(default="staff")
    public_api_mode: str = Field(default="replay")
    vendor_biz_no: str | None = None


class CreateReportPayload(BaseModel):
    title: str = Field(..., min_length=2)
    question: str = Field(..., min_length=2)
    role: str = Field(default="legal")
    public_api_mode: str = Field(default="replay")
    vendor_biz_no: str | None = None


class ReportDecisionPayload(BaseModel):
    decision: str = Field(..., description="APPROVED or REJECTED")
    approver_name: str = Field(..., min_length=1)
    approver_role: str = Field(..., description="legal or exec")


def create_app(data_dir: Path | None = None) -> FastAPI:
    runtime_dir = data_dir or (BASE_DIR / ".runtime")
    db = WorkbenchDB(runtime_dir / "workbench.db")
    uploads_dir = runtime_dir / "uploads"
    reports_dir = runtime_dir / "reports"
    sample_dir = BASE_DIR / "sample_data"
    template_path = seed_workbench(db, sample_dir=sample_dir, uploads_dir=uploads_dir)

    app = FastAPI(
        title="AX DocOps Workbench",
        version="0.1.0",
        description="한국형 사내 문서(HWPX) · 버전/ACL · PMS/ERP · 공공 Open API 교차 검토 준서비스",
    )

    @app.get("/", response_class=HTMLResponse)
    def serve_ui() -> HTMLResponse:
        return HTMLResponse(STATIC_INDEX.read_text(encoding="utf-8"))

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "service": "ax-docops-workbench", "version": "0.1.0"}

    @app.get("/api/connectors")
    def list_public_connectors() -> list[dict[str, Any]]:
        return get_public_api_registry().list_connectors()

    @app.get("/api/connectors/{connector_id}/query")
    def query_public_connector(
        connector_id: str,
        q: str = Query(default=""),
        mode: str = Query(default="replay"),
        limit: int = Query(default=3, ge=1, le=10),
    ) -> dict[str, Any]:
        try:
            res = get_public_api_registry().query_connector(
                connector_id, query=q, mode=mode, limit=limit
            )
            return res.to_dict()
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/documents")
    def list_documents(
        role: str = Query(default="staff"),
        include_superseded: bool = Query(default=True),
    ) -> list[dict[str, Any]]:
        return db.list_documents(include_superseded=include_superseded, role=role)

    @app.post("/api/documents/upload")
    def upload_document(payload: DocumentUploadPayload) -> dict[str, Any]:
        try:
            raw_bytes = base64.b64decode(payload.content_base64)
        except Exception as exc:
            raise HTTPException(status_code=400, detail="유효하지 않은 base64 파일 데이터입니다.") from exc
        try:
            return ingest_document(
                db,
                doc_family_id=payload.doc_family_id,
                title=payload.title,
                version=payload.version,
                effective_date=payload.effective_date,
                acl_roles=payload.acl_roles,
                filename=payload.filename,
                raw_bytes=raw_bytes,
                actor_role=payload.actor_role,
                storage_dir=uploads_dir,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/pms/projects")
    def list_pms_projects(role: str = Query(default="staff")) -> list[dict[str, Any]]:
        return db.list_pms_projects(role=role)

    @app.post("/api/review")
    def cross_review(payload: CrossReviewPayload) -> dict[str, Any]:
        try:
            return run_cross_review(
                db,
                question=payload.question,
                role=payload.role,
                public_api_mode=payload.public_api_mode,
                vendor_biz_no=payload.vendor_biz_no,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/reports")
    def list_reports() -> list[dict[str, Any]]:
        return db.list_reports()

    @app.post("/api/reports")
    def generate_report(payload: CreateReportPayload) -> dict[str, Any]:
        review = run_cross_review(
            db,
            question=payload.question,
            role=payload.role,
            public_api_mode=payload.public_api_mode,
            vendor_biz_no=payload.vendor_biz_no,
        )
        return create_draft_report(
            db,
            template_path=template_path,
            output_dir=reports_dir,
            title=payload.title,
            review_result=review,
        )

    @app.post("/api/reports/{report_id}/decision")
    def report_decision(
        report_id: int, payload: ReportDecisionPayload
    ) -> dict[str, Any]:
        try:
            return decide_report(
                db,
                template_path=template_path,
                output_dir=reports_dir,
                report_id=report_id,
                decision=payload.decision,
                approver_name=payload.approver_name,
                approver_role=payload.approver_role,
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/reports/{report_id}/download")
    def download_report(report_id: int) -> FileResponse:
        report = db.get_report(report_id)
        if not report:
            raise HTTPException(status_code=404, detail="보고서를 찾을 수 없습니다.")
        file_path = Path(report["hwpx_path"])
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="생성된 HWPX 파일을 찾을 수 없습니다.")
        return FileResponse(
            path=file_path,
            media_type="application/hwp+zip",
            filename=file_path.name,
        )

    @app.get("/api/audit-logs")
    def get_audit_logs(limit: int = Query(default=20, ge=1, le=100)) -> list[dict[str, Any]]:
        return db.list_audit_logs(limit=limit)

    return app


app = create_app()
