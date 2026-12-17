"""OWPML (.hwpx, KS X 6101) pure-Python toolkit."""

from .hwpx_tool import (
    MAX_ZIP_ENTRY_BYTES,
    MAX_ZIP_TOTAL_BYTES,
    DocumentClause,
    ParsedHwpx,
    create_hwpx,
    create_hwpx_bytes,
    fill_hwpx_template,
    fill_hwpx_template_bytes,
    parse_hwpx,
)

__all__ = [
    "DocumentClause",
    "MAX_ZIP_ENTRY_BYTES",
    "MAX_ZIP_TOTAL_BYTES",
    "ParsedHwpx",
    "create_hwpx",
    "create_hwpx_bytes",
    "fill_hwpx_template",
    "fill_hwpx_template_bytes",
    "parse_hwpx",
]
