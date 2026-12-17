"""Document ingestion pipeline with native HWPX parsing and pluggable conversion adapters."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Callable

from .db import WorkbenchDB
from .skill_bridge import get_hwpx_tool

_UNSAFE_STORAGE_CHAR_RE = re.compile(r"[^A-Za-z0-9._-]")

ALLOWED_STORAGE_EXTS: dict[str, str] = {
    ".hwpx": ".hwpx",
    ".md": ".md",
    ".txt": ".txt",
    ".pdf": ".pdf",
    ".png": ".png",
    ".jpg": ".jpg",
    ".jpeg": ".jpeg",
    ".hwp": ".hwp",
    ".dwg": ".dwg",
}


def _sanitize_component(value: str, fallback: str) -> str:
    cleaned = _UNSAFE_STORAGE_CHAR_RE.sub("_", value)
    while ".." in cleaned:
        cleaned = cleaned.replace("..", "_")
    cleaned = cleaned.strip("._-")
    return cleaned or fallback


def _sanitize_filename(filename: str) -> str:
    base = filename.replace("\\", "/").rsplit("/", 1)[-1]
    pure = PurePosixPath(base)
    stem = _sanitize_component(pure.stem, "upload")
    ext_clean = re.sub(r"[^A-Za-z0-9]", "", pure.suffix.lstrip("."))
    return f"{stem}.{ext_clean.lower()}" if ext_clean else stem


def _validate_identifier(field_name: str, value: str) -> None:
    if (
        not value.strip()
        or ".." in value
        or "/" in value
        or "\\" in value
        or "\x00" in value
    ):
        raise ValueError(
            f"유효하지 않은 {field_name} 값입니다(빈 값, 경로 구분자 또는 '..'는 허용되지 않습니다)."
        )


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
    ext = PurePosixPath(filename).suffix.lstrip(".").lower() or "txt"
    return ConvertedDocument(
        source_format=ext,
        markdown=text,
        clauses=clauses,
        conversion_note=f"{ext.upper()} 텍스트 직접 추출 완료",
    )


def _convert_binary_adapter_placeholder(raw_bytes: bytes, filename: str) -> ConvertedDocument:
    """Adapter boundary for legacy .hwp, scanned PDFs, and CAD/blueprint images.

    In production, register an OCR/VLM or HWP→HWPX conversion adapter (e.g., Upstage Document Parse) here.
    """
    ext = PurePosixPath(filename).suffix.lstrip(".").lower() or "binary"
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
        ext = PurePosixPath(filename).suffix.lower()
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
    _validate_identifier("doc_family_id", doc_family_id)
    _validate_identifier("version", version)
    if "\x00" in filename or not filename.strip():
        raise ValueError("유효하지 않은 filename 값입니다.")

    safe_file = _sanitize_filename(filename)
    converted = converter_registry.convert(raw_bytes, safe_file)
    raw_path = ""
    if storage_dir is not None:
        resolved_storage = storage_dir.resolve()
        resolved_storage.mkdir(parents=True, exist_ok=True)
        raw_ext = f".{safe_file.rsplit('.', 1)[-1].lower()}" if "." in safe_file else ""
        storage_ext = ALLOWED_STORAGE_EXTS.get(raw_ext, ".bin")
        stored_filename = f"{uuid.uuid4().hex}{storage_ext}"
        target = resolved_storage / stored_filename
        target.write_bytes(raw_bytes)
        raw_path = stored_filename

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
