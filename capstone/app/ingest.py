"""Document ingestion pipeline with native HWPX parsing and pluggable conversion adapters."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from .db import WorkbenchDB
from .skill_bridge import get_hwpx_tool


@dataclass
class ConvertedDocument:
    """Normalized AI-readable output produced by a format converter."""

    source_format: str
    markdown: str
    clauses: list[dict[str, Any]]
    conversion_note: str


ConverterFn = Callable[[bytes, str], ConvertedDocument]


def _convert_hwpx(raw_bytes: bytes, filename: str) -> ConvertedDocument:
    hwpx_tool = get_hwpx_tool()
    parsed = hwpx_tool.parse_hwpx(raw_bytes)
    clauses = [
        {
            "clause_id": c.clause_id,
            "heading": c.heading,
            "content": c.body,
            "tables": c.tables,
        }
        for c in parsed.clauses
    ]
    return ConvertedDocument(
        source_format="hwpx",
        markdown=parsed.markdown,
        clauses=clauses,
        conversion_note="hwpx-kit 네이티브 OWPML 파서로 문단·표·조항 구조 추출 완료",
    )


def _convert_plain_text(raw_bytes: bytes, filename: str) -> ConvertedDocument:
    text = raw_bytes.decode("utf-8", errors="replace").strip()
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    clauses = [
        {
            "clause_id": f"C{idx + 1:02d}",
            "heading": p.splitlines()[0][:60],
            "content": p,
            "tables": [],
        }
        for idx, p in enumerate(paragraphs)
    ] or [{"clause_id": "C01", "heading": filename, "content": text, "tables": []}]
    ext = Path(filename).suffix.lstrip(".").lower() or "txt"
    return ConvertedDocument(
        source_format=ext,
        markdown=text,
        clauses=clauses,
        conversion_note=f"{ext.upper()} 텍스트 직접 추출 완료",
    )


def _convert_binary_adapter_placeholder(raw_bytes: bytes, filename: str) -> ConvertedDocument:
    """Adapter boundary for legacy .hwp, scanned PDFs, and CAD/blueprint images.

    In production, register an OCR/VLM or LibreOffice/Upstage Document Parse adapter here.
    """
    ext = Path(filename).suffix.lstrip(".").lower() or "binary"
    note = (
        f"[변환 어댑터 경계] '{filename}'({ext.upper()}, {len(raw_bytes):,} bytes)는 "
        "외부 OCR/VLM 또는 HWP→HWPX 변환기 플러그인 연동 대상입니다."
    )
    return ConvertedDocument(
        source_format=ext,
        markdown=note,
        clauses=[
            {
                "clause_id": "C01",
                "heading": f"{filename} 전처리 대기",
                "content": note,
                "tables": [],
            }
        ],
        conversion_note=note,
    )


class DocumentConverterRegistry:
    """Pluggable converter registry separating native HWPX from OCR/VLM adapters."""

    def __init__(self) -> None:
        self._converters: dict[str, ConverterFn] = {
            ".hwpx": _convert_hwpx,
            ".md": _convert_plain_text,
            ".txt": _convert_plain_text,
            ".hwp": _convert_binary_adapter_placeholder,
            ".pdf": _convert_binary_adapter_placeholder,
            ".png": _convert_binary_adapter_placeholder,
            ".jpg": _convert_binary_adapter_placeholder,
            ".dwg": _convert_binary_adapter_placeholder,
        }

    def register(self, extension: str, fn: ConverterFn) -> None:
        ext = extension if extension.startswith(".") else f".{extension}"
        self._converters[ext.lower()] = fn

    def convert(self, raw_bytes: bytes, filename: str) -> ConvertedDocument:
        ext = Path(filename).suffix.lower()
        converter = self._converters.get(ext, _convert_plain_text)
        return converter(raw_bytes, filename)


DEFAULT_CONVERTER_REGISTRY = DocumentConverterRegistry()


def ingest_document(
    db: WorkbenchDB,
    *,
    doc_family_id: str,
    title: str,
    version: str,
    effective_date: str,
    acl_roles: list[str],
    filename: str,
    raw_bytes: bytes,
    actor_role: str = "staff",
    storage_dir: Path | None = None,
    converter_registry: DocumentConverterRegistry = DEFAULT_CONVERTER_REGISTRY,
) -> dict[str, Any]:
    """Convert, version-manage, store, and audit-log an uploaded internal document."""
    converted = converter_registry.convert(raw_bytes, filename)
    raw_path = ""
    if storage_dir is not None:
        storage_dir.mkdir(parents=True, exist_ok=True)
        safe_name = f"{doc_family_id}_{version}_{Path(filename).name}"
        target = storage_dir / safe_name
        target.write_bytes(raw_bytes)
        raw_path = safe_name

    doc_id = db.insert_document(
        doc_family_id=doc_family_id,
        title=title,
        version=version,
        effective_date=effective_date,
        acl_roles=acl_roles,
        source_format=converted.source_format,
        markdown_content=converted.markdown,
        raw_path=raw_path,
        chunks=converted.clauses,
    )
    db.add_audit_log(
        actor_role=actor_role,
        action="DOCUMENT_INGEST",
        target_type="document",
        target_id=str(doc_id),
        detail={
            "doc_family_id": doc_family_id,
            "version": version,
            "acl_roles": acl_roles,
            "source_format": converted.source_format,
            "clause_count": len(converted.clauses),
        },
    )
    return {
        "document_id": doc_id,
        "doc_family_id": doc_family_id,
        "title": title,
        "version": version,
        "is_latest": True,
        "acl_roles": acl_roles,
        "source_format": converted.source_format,
        "clause_count": len(converted.clauses),
        "conversion_note": converted.conversion_note,
        "markdown_preview": converted.markdown[:400],
    }
