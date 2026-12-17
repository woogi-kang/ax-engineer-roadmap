"""FastAPI application for AX DocOps Workbench (Phase 1 capstone service).

NOTE ON AUTHENTICATION BOUNDARY:
Role enforcement via ``X-AX-Role`` header or ``role`` query/body parameter is a local
demonstration RBAC boundary for illustrating pre-retrieval ACL, report scoping, and HITL
approval separation. It is NOT a substitute for production SSO/OIDC/JWT authentication.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import os
import threading
import zipfile
import xml.etree.ElementTree as ET
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Query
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

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MiB decoded file size limit
MAX_BASE64_CHARS = (MAX_UPLOAD_BYTES * 4 // 3) + 64

VALID_ROLES = frozenset({"staff", "legal", "exec", "admin"})
PRIVILEGED_ROLES = frozenset({"legal", "exec", "admin"})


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
    approver_role: str = Field(..., description="legal, exec, or admin")


def _resolve_role(
    header_role: str | None,
    param_role: str | None,
    *,
    default: str | None = None,
) -> str | None:
    raw = (header_role or "").strip() or (param_role or "").strip() or (default or "")
    if not raw:
        return None
    normalized = raw.lower()
    if normalized not in VALID_ROLES:
        raise HTTPException(
            status_code=403,
            detail=f"허용되지 않은 역할입니다: '{raw}' (사용 가능: staff, legal, exec, admin)",
        )
    return normalized


class _WorkbenchRuntime:
    """Lazy, thread-safe runtime holder so importing app.main performs zero disk I/O."""

    def __init__(self, data_dir: Path | None = None) -> None:
        self._explicit_data_dir = data_dir
        self._lock = threading.Lock()
        self._db: WorkbenchDB | None = None
        self._uploads_dir: Path | None = None
        self._reports_dir: Path | None = None
        self._template_path: Path | None = None

    def ensure_ready(self) -> tuple[WorkbenchDB, Path, Path, Path]:
        if self._db is None:
            with self._lock:
                if self._db is None:
                    env_data_dir = os.getenv("AX_WORKBENCH_DATA_DIR", "").strip()
                    runtime_dir = (
                        self._explicit_data_dir
                        if self._explicit_data_dir is not None
                        else (Path(env_data_dir) if env_data_dir else BASE_DIR / ".runtime")
                    )
                    db = WorkbenchDB(runtime_dir / "workbench.db")
                    uploads_dir = runtime_dir / "uploads"
                    reports_dir = runtime_dir / "reports"
                    repo_sample_dir = BASE_DIR / "sample_data"
                    sample_dir = (
                        repo_sample_dir
                        if repo_sample_dir.is_dir()
                        else runtime_dir / "sample_data"
                    )
                    template_path = seed_workbench(
                        db, sample_dir=sample_dir, uploads_dir=uploads_dir
                    )
                    self._db = db
                    self._uploads_dir = uploads_dir
                    self._reports_dir = reports_dir
                    self._template_path = template_path
        assert self._db is not None
        assert self._uploads_dir is not None
        assert self._reports_dir is not None
        assert self._template_path is not None
        return self._db, self._uploads_dir, self._reports_dir, self._template_path


def create_app(data_dir: Path | None = None) -> FastAPI:
    runtime = _WorkbenchRuntime(data_dir=data_dir)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        runtime.ensure_ready()
        yield

    app = FastAPI(
        title="AX DocOps Workbench",
        version="0.2.0",
        description=(
            "한국형 사내 문서(HWPX) · 버전/ACL · PMS/ERP · 공공 Open API 교차 검토 준서비스 "
            "(로컬 데모 RBAC 경계: X-AX-Role 헤더 또는 role 파라미터 사용, 운영 SSO/JWT 대체 불가)"
        ),
        lifespan=lifespan,
    )

    @app.get("/", response_class=HTMLResponse)
    def serve_ui() -> HTMLResponse:
        return HTMLResponse(STATIC_INDEX.read_text(encoding="utf-8"))

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {"status": "ok", "service": "ax-docops-workbench", "version": "0.2.0"}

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
        except RuntimeError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.get("/api/documents")
    def list_documents(
        role: str | None = Query(default=None),
        include_superseded: bool = Query(default=True),
        x_ax_role: str | None = Header(default=None, alias="X-AX-Role"),
    ) -> list[dict[str, Any]]:
        effective_role = _resolve_role(x_ax_role, role, default="staff")
        db, _, _, _ = runtime.ensure_ready()
        return db.list_documents(
            include_superseded=include_superseded, role=effective_role
        )

    @app.post("/api/documents/upload")
    def upload_document(
        payload: DocumentUploadPayload,
        x_ax_role: str | None = Header(default=None, alias="X-AX-Role"),
    ) -> dict[str, Any]:
        actor_role = _resolve_role(x_ax_role, payload.actor_role, default="staff")
        assert actor_role is not None

        if len(payload.content_base64) > MAX_BASE64_CHARS:
            raise HTTPException(
                status_code=413,
                detail=f"업로드 파일 크기가 제한({MAX_UPLOAD_BYTES // (1024 * 1024)} MiB)을 초과했습니다.",
            )
        try:
            raw_bytes = base64.b64decode(payload.content_base64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise HTTPException(
                status_code=400, detail="유효하지 않은 base64 파일 데이터입니다."
            ) from exc

        if len(raw_bytes) > MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"업로드 파일 크기가 제한({MAX_UPLOAD_BYTES // (1024 * 1024)} MiB)을 초과했습니다.",
            )

        db, uploads_dir, _, _ = runtime.ensure_ready()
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
                actor_role=actor_role,
                storage_dir=uploads_dir,
            )
        except (zipfile.BadZipFile, ET.ParseError) as exc:
            raise HTTPException(
                status_code=400,
                detail=f"손상되었거나 유효하지 않은 HWPX/XML 파일입니다: {exc}",
            ) from exc
        except (KeyError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/pms/projects")
    def list_pms_projects(
        role: str | None = Query(default=None),
        x_ax_role: str | None = Header(default=None, alias="X-AX-Role"),
    ) -> list[dict[str, Any]]:
        effective_role = _resolve_role(x_ax_role, role, default="staff")
        db, _, _, _ = runtime.ensure_ready()
        return db.list_pms_projects(role=effective_role)

    @app.post("/api/review")
    def cross_review(
        payload: CrossReviewPayload,
        x_ax_role: str | None = Header(default=None, alias="X-AX-Role"),
    ) -> dict[str, Any]:
        effective_role = _resolve_role(x_ax_role, payload.role, default="staff")
        assert effective_role is not None
        db, _, _, _ = runtime.ensure_ready()
        try:
            return run_cross_review(
                db,
                question=payload.question,
                role=effective_role,
                public_api_mode=payload.public_api_mode,
                vendor_biz_no=payload.vendor_biz_no,
            )
        except (zipfile.BadZipFile, ET.ParseError, KeyError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.get("/api/reports")
    def list_reports(
        role: str | None = Query(default=None),
        x_ax_role: str | None = Header(default=None, alias="X-AX-Role"),
    ) -> list[dict[str, Any]]:
        effective_role = _resolve_role(x_ax_role, role, default="staff")
        db, _, _, _ = runtime.ensure_ready()
        return db.list_reports(role=effective_role)

    @app.post("/api/reports")
    def generate_report(
        payload: CreateReportPayload,
        x_ax_role: str | None = Header(default=None, alias="X-AX-Role"),
    ) -> dict[str, Any]:
        effective_role = _resolve_role(x_ax_role, payload.role, default="legal")
        assert effective_role is not None
        db, _, reports_dir, template_path = runtime.ensure_ready()
        try:
            review = run_cross_review(
                db,
                question=payload.question,
                role=effective_role,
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
        except (zipfile.BadZipFile, ET.ParseError, KeyError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    @app.post("/api/reports/{report_id}/decision")
    def report_decision(
        report_id: int,
        payload: ReportDecisionPayload,
        x_ax_role: str | None = Header(default=None, alias="X-AX-Role"),
    ) -> dict[str, Any]:
        approver_role = _resolve_role(x_ax_role, payload.approver_role, default=None)
        if approver_role is None:
            raise HTTPException(status_code=403, detail="승인자 역할이 필요합니다.")
        db, _, reports_dir, template_path = runtime.ensure_ready()
        try:
            return decide_report(
                db,
                template_path=template_path,
                output_dir=reports_dir,
                report_id=report_id,
                decision=payload.decision,
                approver_name=payload.approver_name,
                approver_role=approver_role,
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        except (zipfile.BadZipFile, ET.ParseError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/reports/{report_id}/download")
    def download_report(
        report_id: int,
        role: str | None = Query(default=None),
        x_ax_role: str | None = Header(default=None, alias="X-AX-Role"),
    ) -> FileResponse:
        effective_role = _resolve_role(x_ax_role, role, default=None)
        if effective_role is None:
            raise HTTPException(
                status_code=403,
                detail="보고서 다운로드를 위해 X-AX-Role 헤더 또는 role 파라미터가 필요합니다.",
            )
        db, _, reports_dir, _ = runtime.ensure_ready()
        report = db.get_report(report_id)
        if not report:
            raise HTTPException(status_code=404, detail="보고서를 찾을 수 없습니다.")
        if (
            report["reviewer_role"] in PRIVILEGED_ROLES
            and effective_role not in PRIVILEGED_ROLES
        ):
            raise HTTPException(
                status_code=403,
                detail="현재 역할은 이 보고서를 다운로드할 권한이 없습니다.",
            )
        STATUS_SUFFIX = {
            "DRAFT": "draft",
            "APPROVED": "approved",
            "REJECTED": "rejected",
        }
        suffix = STATUS_SUFFIX.get(str(report.get("status", "")).upper())
        if not suffix:
            raise HTTPException(
                status_code=404, detail="생성된 HWPX 파일을 찾을 수 없습니다."
            )
        expected_name = f"review_report_{int(report_id)}_{suffix}.hwpx"
        file_path = reports_dir.resolve() / expected_name
        if not file_path.exists():
            raise HTTPException(
                status_code=404, detail="생성된 HWPX 파일을 찾을 수 없습니다."
            )
        return FileResponse(
            path=file_path,
            media_type="application/hwp+zip",
            filename=expected_name,
        )

    @app.get("/api/audit-logs")
    def get_audit_logs(
        limit: int = Query(default=20, ge=1, le=100),
        role: str | None = Query(default=None),
        x_ax_role: str | None = Header(default=None, alias="X-AX-Role"),
    ) -> list[dict[str, Any]]:
        effective_role = _resolve_role(x_ax_role, role, default=None)
        if effective_role not in PRIVILEGED_ROLES:
            raise HTTPException(
                status_code=403,
                detail="감사 로그는 'legal', 'exec' 또는 'admin' 권한만 조회할 수 있습니다.",
            )
        db, _, _, _ = runtime.ensure_ready()
        return db.list_audit_logs(limit=limit)

    return app


def cli() -> None:
    """CLI entry point (`ax-docops`) to run AX DocOps Workbench with uvicorn."""
    import uvicorn

    parser = argparse.ArgumentParser(description="Run AX DocOps Workbench server")
    parser.add_argument("--host", default=os.getenv("AX_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.getenv("AX_PORT", "8000")))
    parser.add_argument("--reload", action="store_true")
    args = parser.parse_args()
    uvicorn.run("app.main:app", host=args.host, port=args.port, reload=args.reload)


# Lazy ASGI app instance: importing this module does not touch .runtime/ on disk.
app = create_app()
