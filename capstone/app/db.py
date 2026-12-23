"""SQLite persistence layer for AX DocOps Workbench."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class WorkbenchDB:
    """Thin SQLite store for documents, chunks, Mock PMS/ERP, reports, and audit logs."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            with conn:
                yield conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    doc_family_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    version TEXT NOT NULL,
                    effective_date TEXT NOT NULL,
                    is_latest INTEGER NOT NULL DEFAULT 1,
                    acl_roles TEXT NOT NULL,
                    source_format TEXT NOT NULL,
                    markdown_content TEXT NOT NULL,
                    raw_path TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS document_chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL,
                    clause_id TEXT NOT NULL,
                    heading TEXT NOT NULL,
                    content TEXT NOT NULL,
                    tables_json TEXT NOT NULL DEFAULT '[]',
                    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS pms_projects (
                    project_code TEXT PRIMARY KEY,
                    project_name TEXT NOT NULL,
                    client_name TEXT NOT NULL,
                    vendor_name TEXT NOT NULL,
                    vendor_biz_no TEXT NOT NULL,
                    budget_krw INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    risk_notes TEXT NOT NULL,
                    acl_roles TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS review_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    question TEXT NOT NULL,
                    reviewer_role TEXT NOT NULL,
                    status TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    findings_json TEXT NOT NULL,
                    citations_json TEXT NOT NULL,
                    hwpx_path TEXT NOT NULL,
                    approved_by TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    actor_role TEXT NOT NULL,
                    action TEXT NOT NULL,
                    target_type TEXT NOT NULL,
                    target_id TEXT NOT NULL,
                    detail_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    @staticmethod
    def _row_to_report(r: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": r["id"],
            "title": r["title"],
            "question": r["question"],
            "reviewer_role": r["reviewer_role"],
            "status": r["status"],
            "summary": r["summary"],
            "findings": json.loads(r["findings_json"]),
            "citations": json.loads(r["citations_json"]),
            "hwpx_path": r["hwpx_path"],
            "approved_by": r["approved_by"],
            "created_at": r["created_at"],
            "updated_at": r["updated_at"],
        }

    def add_audit_log(
        self,
        actor_role: str,
        action: str,
        target_type: str,
        target_id: str,
        detail: dict[str, Any],
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs (actor_role, action, target_type, target_id, detail_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    actor_role,
                    action,
                    target_type,
                    target_id,
                    json.dumps(detail, ensure_ascii=False),
                    utc_now(),
                ),
            )

    def list_audit_logs(self, limit: int = 30) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM audit_logs ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [
            {
                "id": r["id"],
                "actor_role": r["actor_role"],
                "action": r["action"],
                "target_type": r["target_type"],
                "target_id": r["target_id"],
                "detail": json.loads(r["detail_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]

    def insert_document(
        self,
        *,
        doc_family_id: str,
        title: str,
        version: str,
        effective_date: str,
        acl_roles: list[str],
        source_format: str,
        markdown_content: str,
        raw_path: str,
        chunks: list[dict[str, Any]],
    ) -> int:
        now = utc_now()
        with self._connect() as conn:
            # Mark prior versions of the same document family as superseded
            conn.execute(
                "UPDATE documents SET is_latest = 0 WHERE doc_family_id = ?",
                (doc_family_id,),
            )
            cur = conn.execute(
                """
                INSERT INTO documents (
                    doc_family_id, title, version, effective_date, is_latest,
                    acl_roles, source_format, markdown_content, raw_path, created_at
                ) VALUES (?, ?, ?, ?, 1, ?, ?, ?, ?, ?)
                """,
                (
                    doc_family_id,
                    title,
                    version,
                    effective_date,
                    json.dumps(acl_roles, ensure_ascii=False),
                    source_format,
                    markdown_content,
                    raw_path,
                    now,
                ),
            )
            doc_id = int(cur.lastrowid)
            for chunk in chunks:
                conn.execute(
                    """
                    INSERT INTO document_chunks (document_id, clause_id, heading, content, tables_json)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        doc_id,
                        chunk["clause_id"],
                        chunk["heading"],
                        chunk["content"],
                        json.dumps(chunk.get("tables", []), ensure_ascii=False),
                    ),
                )
        return doc_id

    def list_documents(
        self, *, include_superseded: bool = True, role: str | None = None
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM documents"
        if not include_superseded:
            query += " WHERE is_latest = 1"
        query += " ORDER BY doc_family_id ASC, id DESC"
        with self._connect() as conn:
            rows = conn.execute(query).fetchall()
        results: list[dict[str, Any]] = []
        for r in rows:
            roles = json.loads(r["acl_roles"])
            if role is not None and role not in roles:
                continue
            results.append(
                {
                    "id": r["id"],
                    "doc_family_id": r["doc_family_id"],
                    "title": r["title"],
                    "version": r["version"],
                    "effective_date": r["effective_date"],
                    "is_latest": bool(r["is_latest"]),
                    "acl_roles": roles,
                    "source_format": r["source_format"],
                    "markdown_preview": r["markdown_content"][:320],
                    "created_at": r["created_at"],
                }
            )
        return results

    def get_all_chunks_with_docs(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT
                    c.id AS chunk_id,
                    c.document_id,
                    c.clause_id,
                    c.heading,
                    c.content,
                    c.tables_json,
                    d.doc_family_id,
                    d.title AS doc_title,
                    d.version,
                    d.effective_date,
                    d.is_latest,
                    d.acl_roles
                FROM document_chunks c
                JOIN documents d ON d.id = c.document_id
                """
            ).fetchall()
        return [
            {
                "chunk_id": r["chunk_id"],
                "document_id": r["document_id"],
                "clause_id": r["clause_id"],
                "heading": r["heading"],
                "content": r["content"],
                "tables": json.loads(r["tables_json"]),
                "doc_family_id": r["doc_family_id"],
                "doc_title": r["doc_title"],
                "version": r["version"],
                "effective_date": r["effective_date"],
                "is_latest": bool(r["is_latest"]),
                "acl_roles": json.loads(r["acl_roles"]),
            }
            for r in rows
        ]

    def upsert_pms_project(self, project: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO pms_projects (
                    project_code, project_name, client_name, vendor_name,
                    vendor_biz_no, budget_krw, status, risk_notes, acl_roles
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    project["project_code"],
                    project["project_name"],
                    project["client_name"],
                    project["vendor_name"],
                    project["vendor_biz_no"],
                    int(project["budget_krw"]),
                    project["status"],
                    project["risk_notes"],
                    json.dumps(project["acl_roles"], ensure_ascii=False),
                ),
            )

    def list_pms_projects(self, role: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM pms_projects ORDER BY project_code ASC"
            ).fetchall()
        out: list[dict[str, Any]] = []
        for r in rows:
            roles = json.loads(r["acl_roles"])
            if role is not None and role not in roles:
                continue
            out.append(
                {
                    "project_code": r["project_code"],
                    "project_name": r["project_name"],
                    "client_name": r["client_name"],
                    "vendor_name": r["vendor_name"],
                    "vendor_biz_no": r["vendor_biz_no"],
                    "budget_krw": r["budget_krw"],
                    "status": r["status"],
                    "risk_notes": r["risk_notes"],
                    "acl_roles": roles,
                }
            )
        return out

    def insert_report(
        self,
        *,
        title: str,
        question: str,
        reviewer_role: str,
        summary: str,
        findings: list[dict[str, Any]],
        citations: list[str],
        hwpx_path: str,
    ) -> int:
        now = utc_now()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO review_reports (
                    title, question, reviewer_role, status, summary,
                    findings_json, citations_json, hwpx_path, approved_by,
                    created_at, updated_at
                ) VALUES (?, ?, ?, 'DRAFT', ?, ?, ?, ?, '', ?, ?)
                """,
                (
                    title,
                    question,
                    reviewer_role,
                    summary,
                    json.dumps(findings, ensure_ascii=False),
                    json.dumps(citations, ensure_ascii=False),
                    hwpx_path,
                    now,
                    now,
                ),
            )
            return int(cur.lastrowid)

    def get_report(self, report_id: int) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM review_reports WHERE id = ?", (report_id,)
            ).fetchone()
        if not r:
            return None
        return self._row_to_report(r)

    def list_reports(self, *, role: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if role is not None and role not in ("legal", "exec", "admin"):
                rows = conn.execute(
                    "SELECT * FROM review_reports WHERE reviewer_role = ? ORDER BY id DESC",
                    (role,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM review_reports ORDER BY id DESC"
                ).fetchall()
        return [self._row_to_report(r) for r in rows]

    def set_draft_path(self, report_id: int, hwpx_path: str) -> None:
        """Store the draft file path. A report decided in the meantime stays as decided."""
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE review_reports SET hwpx_path = ?, updated_at = ?
                WHERE id = ? AND status = 'DRAFT'
                """,
                (hwpx_path, utc_now(), report_id),
            )

    @contextmanager
    def deciding_report(
        self, report_id: int, *, status: str, approved_by: str, hwpx_path: str
    ) -> Iterator[None]:
        """Move a ``DRAFT`` report to ``status`` and run the caller's block before committing.

        The status check and the change are one ``UPDATE``, so only one of two simultaneous
        decisions reaches the block. If the block fails, the report stays ``DRAFT``.
        """
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE review_reports
                SET status = ?, approved_by = ?, hwpx_path = ?, updated_at = ?
                WHERE id = ? AND status = 'DRAFT'
                """,
                (status, approved_by, hwpx_path, utc_now(), report_id),
            )
            if cur.rowcount != 1:
                current = conn.execute(
                    "SELECT status FROM review_reports WHERE id = ?", (report_id,)
                ).fetchone()
                raise ValueError(
                    "초안(DRAFT) 상태의 보고서만 승인하거나 반려할 수 있습니다. "
                    f"현재 상태: {current['status'] if current else '없음'}"
                )
            yield
