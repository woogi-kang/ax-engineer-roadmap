"""Pure-Python OWPML (.hwpx, KS X 6101) parser and template generator.

Works with Python 3.11+ standard library only (zipfile + xml.etree.ElementTree).
Designed for both CLI invocation (Agent Skill) and direct Python import (Capstone backend).
"""

from __future__ import annotations

import argparse
import io
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

NS_HP = "http://www.hancom.co.kr/hwpml/2011/paragraph"
NS_HS = "http://www.hancom.co.kr/hwpml/2011/section"
NS_HH = "http://www.hancom.co.kr/hwpml/2011/head"
NS_HC = "http://www.hancom.co.kr/hwpml/2011/core"
NS_HV = "http://www.hancom.co.kr/hwpml/2011/version"
NS_OPF = "http://www.idpf.org/2007/opf/"
NS_OCF = "urn:oasis:names:tc:opendocument:xmlns:container"

for _ns_prefix, _ns_uri in (
    ("hp", NS_HP),
    ("hs", NS_HS),
    ("hh", NS_HH),
    ("hc", NS_HC),
    ("hv", NS_HV),
    ("opf", NS_OPF),
    ("ocf", NS_OCF),
):
    ET.register_namespace(_ns_prefix, _ns_uri)

MAX_ZIP_ENTRY_BYTES = 20 * 1024 * 1024  # 20 MiB uncompressed per ZIP entry
MAX_ZIP_TOTAL_BYTES = 50 * 1024 * 1024  # 50 MiB uncompressed across all entries

ARTICLE_PATTERN = re.compile(
    r"^(?P<heading>제\s*\d+\s*조(?:\s*\([^)]+\))?|\d+\.\s+[^.\n]+|\[[^\]]+\])(?:\s+(?P<body>.+))?$"
)
PLACEHOLDER_PATTERN = re.compile(r"\{\{\s*([a-zA-Z0-9_.-]+)\s*\}\}")


@dataclass
class DocumentClause:
    """Logical section/clause extracted from an HWPX document for citation-ready RAG."""

    clause_id: str
    heading: str
    body: str
    tables: list[list[list[str]]] = field(default_factory=list)


@dataclass
class ParsedHwpx:
    """Structured representation of a parsed HWPX document."""

    title: str
    paragraphs: list[str]
    tables: list[list[list[str]]]
    clauses: list[DocumentClause]
    markdown: str
    metadata: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _local_name(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def _validate_zip_declared_limits(
    zf: zipfile.ZipFile,
    *,
    max_entry_bytes: int = MAX_ZIP_ENTRY_BYTES,
    max_total_bytes: int = MAX_ZIP_TOTAL_BYTES,
) -> None:
    total_declared = 0
    for info in zf.infolist():
        if info.file_size > max_entry_bytes:
            raise ValueError(
                f"HWPX ZIP 항목 크기가 제한({max_entry_bytes:,} bytes)을 초과했습니다: {info.filename}"
            )
        total_declared += info.file_size
        if total_declared > max_total_bytes:
            raise ValueError(
                f"HWPX ZIP 전체 압축 해제 크기가 제한({max_total_bytes:,} bytes)을 초과했습니다."
            )


def _read_zip_entry_limited(
    zf: zipfile.ZipFile,
    info: zipfile.ZipInfo,
    *,
    max_entry_bytes: int = MAX_ZIP_ENTRY_BYTES,
    remaining_total_bytes: int = MAX_ZIP_TOTAL_BYTES,
) -> bytes:
    if info.file_size > max_entry_bytes:
        raise ValueError(
            f"HWPX ZIP 항목 크기가 제한({max_entry_bytes:,} bytes)을 초과했습니다: {info.filename}"
        )
    if info.file_size > remaining_total_bytes:
        raise ValueError(
            f"HWPX ZIP 전체 압축 해제 크기가 제한({MAX_ZIP_TOTAL_BYTES:,} bytes)을 초과했습니다."
        )

    chunks: list[bytes] = []
    read_total = 0
    with zf.open(info, "r") as fp:
        while True:
            chunk = fp.read(65536)
            if not chunk:
                break
            read_total += len(chunk)
            if read_total > max_entry_bytes:
                raise ValueError(
                    f"HWPX ZIP 항목 압축 해제 크기가 제한({max_entry_bytes:,} bytes)을 초과했습니다: {info.filename}"
                )
            if read_total > remaining_total_bytes:
                raise ValueError(
                    f"HWPX ZIP 전체 압축 해제 크기가 제한({MAX_ZIP_TOTAL_BYTES:,} bytes)을 초과했습니다."
                )
            chunks.append(chunk)
    return b"".join(chunks)


def _collect_element_text(elem: ET.Element, parts: list[str]) -> None:
    name = _local_name(elem.tag)
    if name == "tbl":
        return
    if name == "t":
        if elem.text:
            parts.append(elem.text)
        for child in elem:
            cname = _local_name(child.tag)
            if cname == "lineBreak":
                parts.append("\n")
            elif cname == "tab":
                parts.append("\t")
            else:
                _collect_element_text(child, parts)
            if child.tail:
                parts.append(child.tail)
        return
    if name == "lineBreak":
        parts.append("\n")
        return
    if name == "tab":
        parts.append("\t")
        return
    for child in elem:
        _collect_element_text(child, parts)


def _extract_text_from_element(elem: ET.Element) -> str:
    parts: list[str] = []
    _collect_element_text(elem, parts)
    return "".join(parts).strip(" \r\n")


def _extract_table(tbl_elem: ET.Element) -> list[list[str]]:
    rows: list[list[str]] = []
    for child in tbl_elem:
        if _local_name(child.tag) != "tr":
            continue
        row: list[str] = []
        for cell in child:
            if _local_name(cell.tag) != "tc":
                continue
            cell_lines: list[str] = []
            for p_node in cell.iter():
                if _local_name(p_node.tag) == "p":
                    txt = _extract_text_from_element(p_node)
                    if txt:
                        cell_lines.append(txt)
            row.append(" ".join(cell_lines).strip(" \r\n"))
        if any(cell for cell in row):
            rows.append(row)
    return rows


def _table_to_markdown(table: list[list[str]]) -> str:
    if not table:
        return ""
    col_count = max(len(r) for r in table)
    normalized = [r + [""] * (col_count - len(r)) for r in table]

    def _fmt_cell(cell: str) -> str:
        return cell.replace("|", "\\|").replace("\n", "<br>")

    header = normalized[0]
    sep = ["---"] * col_count
    lines = [
        "| " + " | ".join(_fmt_cell(c) for c in header) + " |",
        "| " + " | ".join(sep) + " |",
    ]
    for row in normalized[1:]:
        lines.append("| " + " | ".join(_fmt_cell(c) for c in row) + " |")
    return "\n".join(lines)


def _group_into_clauses_from_blocks(
    blocks: list[tuple[str, Any]],
) -> list[DocumentClause]:
    clauses: list[DocumentClause] = []
    current_heading = "개요"
    current_lines: list[str] = []
    current_tables: list[list[list[str]]] = []
    clause_idx = 1
    seen_first_para = False

    for kind, payload in blocks:
        if kind == "table":
            current_tables.append(payload)
            continue

        para = str(payload)
        if not seen_first_para:
            seen_first_para = True
            if not ARTICLE_PATTERN.match(para) and len(para) <= 80:
                current_heading = para
                continue

        match = ARTICLE_PATTERN.match(para)
        if match:
            if current_lines or current_tables:
                clauses.append(
                    DocumentClause(
                        clause_id=f"C{clause_idx:02d}",
                        heading=current_heading,
                        body="\n".join(current_lines).strip() or current_heading,
                        tables=current_tables,
                    )
                )
                clause_idx += 1
                current_lines = []
                current_tables = []
            current_heading = match.group("heading").strip()
            inline_body = (match.group("body") or "").strip()
            if inline_body:
                current_lines.append(inline_body)
        else:
            current_lines.append(para)

    if current_lines or current_tables or not clauses:
        clauses.append(
            DocumentClause(
                clause_id=f"C{clause_idx:02d}",
                heading=current_heading,
                body="\n".join(current_lines).strip() or current_heading,
                tables=current_tables,
            )
        )

    return clauses


def _group_into_clauses(
    paragraphs: list[str], tables: list[list[list[str]]]
) -> list[DocumentClause]:
    blocks: list[tuple[str, Any]] = [("paragraph", p) for p in paragraphs]
    blocks.extend(("table", t) for t in tables)
    return _group_into_clauses_from_blocks(blocks)


def _emit_paragraph_blocks(
    p_elem: ET.Element,
    *,
    paragraphs: list[str],
    tables: list[list[list[str]]],
    blocks: list[tuple[str, Any]],
    md_blocks: list[str],
) -> None:
    pending_text: list[str] = []

    def _flush_text() -> None:
        text = "".join(pending_text).strip(" \r\n")
        pending_text.clear()
        if not text:
            return
        paragraphs.append(text)
        blocks.append(("paragraph", text))
        if ARTICLE_PATTERN.match(text):
            md_blocks.append(f"### {text}")
        else:
            md_blocks.append(text)

    def _walk(node: ET.Element) -> None:
        name = _local_name(node.tag)
        if name == "tbl":
            _flush_text()
            parsed_tbl = _extract_table(node)
            if parsed_tbl:
                tables.append(parsed_tbl)
                blocks.append(("table", parsed_tbl))
                md_blocks.append(_table_to_markdown(parsed_tbl))
            return
        if name in ("t", "lineBreak", "tab"):
            _collect_element_text(node, pending_text)
            return
        for child in node:
            _walk(child)

    for child in p_elem:
        _walk(child)
    _flush_text()


def parse_hwpx(
    source: str | Path | bytes,
    *,
    max_entry_bytes: int = MAX_ZIP_ENTRY_BYTES,
    max_total_bytes: int = MAX_ZIP_TOTAL_BYTES,
) -> ParsedHwpx:
    """Parse an HWPX file path or raw bytes into structured paragraphs, tables, clauses, and Markdown."""
    if isinstance(source, (str, Path)):
        raw_bytes = Path(source).read_bytes()
        source_name = Path(source).name
    else:
        raw_bytes = source
        source_name = "<memory.hwpx>"

    with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as zf:
        _validate_zip_declared_limits(
            zf, max_entry_bytes=max_entry_bytes, max_total_bytes=max_total_bytes
        )
        entries = zf.namelist()
        section_files = sorted(
            name
            for name in entries
            if name.startswith("Contents/section") and name.endswith(".xml")
        )
        if not section_files:
            raise ValueError(
                f"유효한 HWPX 구조가 아닙니다(Contents/section*.xml 없음): {source_name}"
            )

        paragraphs: list[str] = []
        tables: list[list[list[str]]] = []
        blocks: list[tuple[str, Any]] = []
        md_blocks: list[str] = []
        remaining_total = max_total_bytes

        for sec_file in section_files:
            info = zf.getinfo(sec_file)
            xml_bytes = _read_zip_entry_limited(
                zf,
                info,
                max_entry_bytes=max_entry_bytes,
                remaining_total_bytes=remaining_total,
            )
            remaining_total -= len(xml_bytes)
            root = ET.fromstring(xml_bytes)

            # Walk top-level children of section root in exact document order
            for child in list(root):
                tag_name = _local_name(child.tag)
                if tag_name == "p":
                    _emit_paragraph_blocks(
                        child,
                        paragraphs=paragraphs,
                        tables=tables,
                        blocks=blocks,
                        md_blocks=md_blocks,
                    )
                elif tag_name == "tbl":
                    parsed_tbl = _extract_table(child)
                    if parsed_tbl:
                        tables.append(parsed_tbl)
                        blocks.append(("table", parsed_tbl))
                        md_blocks.append(_table_to_markdown(parsed_tbl))

    title = paragraphs[0] if paragraphs else source_name
    clauses = _group_into_clauses_from_blocks(blocks)
    markdown = "\n\n".join(block for block in md_blocks if block).strip()

    return ParsedHwpx(
        title=title,
        paragraphs=paragraphs,
        tables=tables,
        clauses=clauses,
        markdown=markdown,
        metadata={
            "source": source_name,
            "section_count": len(section_files),
            "paragraph_count": len(paragraphs),
            "table_count": len(tables),
            "clause_count": len(clauses),
            "char_count": len(markdown),
            "entries": entries,
        },
    )


def _format_t_content(text: str) -> str:
    """Escape text for <hp:t> while encoding newlines and tabs as OWPML inline tags."""
    segments = re.split(r"(\n|\t)", text)
    rendered: list[str] = []
    for seg in segments:
        if seg == "\n":
            rendered.append("<hp:lineBreak/>")
        elif seg == "\t":
            rendered.append("<hp:tab/>")
        elif seg:
            rendered.append(escape(seg))
    return "".join(rendered)


def _build_sec_pr_xml() -> str:
    return (
        '      <hp:secPr id="" textDirection="HORIZONTAL" spaceColumns="1134" tabStop="8000" '
        'textVerticalWidthHead="0" masterPageCnt="0">\n'
        '        <hp:grid lineGrid="0" charGrid="0" wonggojiFormat="0"/>\n'
        '        <hp:startNum pageStartsOn="BOTH" page="0" pic="0" tbl="0" equation="0"/>\n'
        '        <hp:visibility hideFirstHeader="0" hideFirstFooter="0" hideFirstMasterPage="0" '
        'border="SHOW_ALL" fill="SHOW_ALL" hideFirstPageNum="0" hideFirstEmptyLine="0" showLineNumber="0"/>\n'
        '        <hp:pagePr landscape="WIDELY" width="59528" height="84188" gutterType="LEFT_ONLY">\n'
        '          <hp:margin header="4252" footer="4252" gutter="0" left="8504" right="8504" top="5668" bottom="4252"/>\n'
        "        </hp:pagePr>\n"
        "      </hp:secPr>\n"
    )


def _build_paragraph_xml(text: str, para_id: int, *, include_sec_pr: bool = False) -> str:
    content = _format_t_content(text)
    if include_sec_pr:
        return (
            f'  <hp:p id="{para_id}" paraPrIDRef="0" styleIDRef="0" pageBreak="0" columnBreak="0">\n'
            f'    <hp:run charPrIDRef="0">\n'
            f"{_build_sec_pr_xml()}"
            f"      <hp:t>{content}</hp:t>\n"
            f"    </hp:run>\n"
            f"  </hp:p>"
        )
    return (
        f'  <hp:p id="{para_id}" paraPrIDRef="0" styleIDRef="0" pageBreak="0" columnBreak="0">\n'
        f'    <hp:run charPrIDRef="0"><hp:t>{content}</hp:t></hp:run>\n'
        f"  </hp:p>"
    )


def _build_table_xml(rows: list[list[str]], start_id: int) -> tuple[str, int]:
    """Build OWPML table paragraph XML with strictly unique numeric IDs and return (xml, next_id)."""
    row_count = len(rows)
    col_count = max((len(r) for r in rows), default=1)
    para_id = start_id
    tbl_id = start_id + 1
    next_id = start_id + 2

    tr_xml: list[str] = []
    for r_idx, row in enumerate(rows):
        padded = row + [""] * (col_count - len(row))
        tc_xml: list[str] = []
        for c_idx, cell_text in enumerate(padded):
            content = _format_t_content(cell_text)
            cell_p_id = next_id
            next_id += 1
            tc_xml.append(
                f'        <hp:tc borderFillIDRef="1">\n'
                f'          <hp:cellAddr colAddr="{c_idx}" rowAddr="{r_idx}"/>\n'
                f'          <hp:cellSpan colSpan="1" rowSpan="1"/>\n'
                f"          <hp:subList>\n"
                f'            <hp:p id="{cell_p_id}" paraPrIDRef="0" styleIDRef="0">\n'
                f'              <hp:run charPrIDRef="0"><hp:t>{content}</hp:t></hp:run>\n'
                f"            </hp:p>\n"
                f"          </hp:subList>\n"
                f"        </hp:tc>"
            )
        tr_xml.append("      <hp:tr>\n" + "\n".join(tc_xml) + "\n      </hp:tr>")

    xml_str = (
        f'  <hp:p id="{para_id}" paraPrIDRef="0" styleIDRef="0">\n'
        f'    <hp:run charPrIDRef="0">\n'
        f'      <hp:tbl id="{tbl_id}" rowCnt="{row_count}" colCnt="{col_count}" borderFillIDRef="1">\n'
        + "\n".join(tr_xml)
        + "\n      </hp:tbl>\n"
        f"    </hp:run>\n"
        f"  </hp:p>"
    )
    return xml_str, next_id


def _build_table_element(rows: list[list[str]], start_id: int) -> tuple[ET.Element, int]:
    """Build an ElementTree <hp:p> element wrapping an OWPML table with unique IDs."""
    xml_str, next_id = _build_table_xml(rows, start_id)
    wrapped = f'<wrapper xmlns:hp="{NS_HP}">\n{xml_str}\n</wrapper>'
    elem = ET.fromstring(wrapped)[0]
    return elem, next_id


def _build_version_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<hv:HCFVersion xmlns:hv="{NS_HV}" tagetApplication="WORDPROCESSOR" '
        'major="5" minor="1" micro="1" buildNumber="0" os="1" xmlVersion="1.4" '
        'application="ax-hwpx-kit" appVersion="0.2.0"/>\n'
    )


def _build_container_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<ocf:container xmlns:ocf="{NS_OCF}">\n'
        "  <ocf:rootfiles>\n"
        '    <ocf:rootfile full-path="Contents/content.hpf" media-type="application/hwpml-package+xml"/>\n'
        "  </ocf:rootfiles>\n"
        "</ocf:container>\n"
    )


def _build_content_hpf(title: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<opf:package xmlns:opf="{NS_OPF}" version="" unique-identifier="">\n'
        "  <opf:metadata>\n"
        f"    <opf:title>{escape(title)}</opf:title>\n"
        "    <opf:language>ko</opf:language>\n"
        "  </opf:metadata>\n"
        "  <opf:manifest>\n"
        '    <opf:item id="header" href="header.xml" media-type="application/xml"/>\n'
        '    <opf:item id="section0" href="section0.xml" media-type="application/xml"/>\n'
        "  </opf:manifest>\n"
        "  <opf:spine>\n"
        '    <opf:itemref idref="section0" linear="yes"/>\n'
        "  </opf:spine>\n"
        "</opf:package>\n"
    )


def _build_header_xml() -> str:
    font_langs = ("HANGUL", "LATIN", "HANJA", "JAPANESE", "OTHER", "SYMBOL", "USER")
    fontfaces_xml = "\n".join(
        f'      <hh:fontface lang="{lang}" fontCnt="1">\n'
        '        <hh:font id="0" face="함초롬바탕" type="TTF" isEmbedded="0"/>\n'
        "      </hh:fontface>"
        for lang in font_langs
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<hh:head xmlns:hh="{NS_HH}" xmlns:hc="{NS_HC}" version="1.4" secCnt="1">\n'
        '  <hh:beginNum page="1" footnote="1" endnote="1" pic="1" tbl="1" equation="1"/>\n'
        "  <hh:refList>\n"
        f'    <hh:fontfaces itemCnt="{len(font_langs)}">\n'
        f"{fontfaces_xml}\n"
        "    </hh:fontfaces>\n"
        '    <hh:borderFills itemCnt="2">\n'
        '      <hh:borderFill id="1" threeD="0" shadow="0" centerLine="NONE" breakCellSeparateLine="0">\n'
        '        <hh:slash type="NONE" Crooked="0" isCounter="0"/>\n'
        '        <hh:backSlash type="NONE" Crooked="0" isCounter="0"/>\n'
        '        <hh:leftBorder type="SOLID" width="0.12 mm" color="#000000"/>\n'
        '        <hh:rightBorder type="SOLID" width="0.12 mm" color="#000000"/>\n'
        '        <hh:topBorder type="SOLID" width="0.12 mm" color="#000000"/>\n'
        '        <hh:bottomBorder type="SOLID" width="0.12 mm" color="#000000"/>\n'
        '        <hh:diagonal type="SOLID" width="0.1 mm" color="#000000"/>\n'
        "      </hh:borderFill>\n"
        '      <hh:borderFill id="2" threeD="0" shadow="0" centerLine="NONE" breakCellSeparateLine="0">\n'
        '        <hh:slash type="NONE" Crooked="0" isCounter="0"/>\n'
        '        <hh:backSlash type="NONE" Crooked="0" isCounter="0"/>\n'
        '        <hh:leftBorder type="NONE" width="0.1 mm" color="#000000"/>\n'
        '        <hh:rightBorder type="NONE" width="0.1 mm" color="#000000"/>\n'
        '        <hh:topBorder type="NONE" width="0.1 mm" color="#000000"/>\n'
        '        <hh:bottomBorder type="NONE" width="0.1 mm" color="#000000"/>\n'
        '        <hh:diagonal type="SOLID" width="0.1 mm" color="#000000"/>\n'
        "      </hh:borderFill>\n"
        "    </hh:borderFills>\n"
        '    <hh:charProperties itemCnt="1">\n'
        '      <hh:charPr id="0" height="1000" textColor="#000000" shadeColor="none" '
        'useFontSpace="0" useKerning="0" symMark="NONE" borderFillIDRef="2">\n'
        '        <hh:fontRef hangul="0" latin="0" hanja="0" japanese="0" other="0" symbol="0" user="0"/>\n'
        '        <hh:ratio hangul="100" latin="100" hanja="100" japanese="100" other="100" symbol="100" user="100"/>\n'
        '        <hh:spacing hangul="0" latin="0" hanja="0" japanese="0" other="0" symbol="0" user="0"/>\n'
        '        <hh:relSz hangul="100" latin="100" hanja="100" japanese="100" other="100" symbol="100" user="100"/>\n'
        '        <hh:offset hangul="0" latin="0" hanja="0" japanese="0" other="0" symbol="0" user="0"/>\n'
        "      </hh:charPr>\n"
        "    </hh:charProperties>\n"
        '    <hh:tabProperties itemCnt="1">\n'
        '      <hh:tabPr id="0" autoTabLeft="0" autoTabRight="0"/>\n'
        "    </hh:tabProperties>\n"
        '    <hh:paraProperties itemCnt="1">\n'
        '      <hh:paraPr id="0" tabPrIDRef="0" condense="0" fontLineHeight="0" '
        'snapToGrid="1" suppressLineNumbers="0" checked="0">\n'
        '        <hh:align horizontal="JUSTIFY" vertical="BASELINE"/>\n'
        '        <hh:heading type="NONE" idRef="0" level="0"/>\n'
        '        <hh:breakSetting breakLatinWord="KEEP_WORD" breakNonLatinWord="KEEP_WORD" '
        'widowOrphan="0" keepWithNext="0" keepLines="0" pageBreakBefore="0" lineWrap="BREAK"/>\n'
        "        <hh:margin>\n"
        '          <hc:intent value="0" unit="HWPUNIT"/>\n'
        '          <hc:left value="0" unit="HWPUNIT"/>\n'
        '          <hc:right value="0" unit="HWPUNIT"/>\n'
        '          <hc:prev value="0" unit="HWPUNIT"/>\n'
        '          <hc:next value="0" unit="HWPUNIT"/>\n'
        "        </hh:margin>\n"
        '        <hh:lineSpacing type="PERCENT" value="160" unit="HWPUNIT"/>\n'
        '        <hh:border borderFillIDRef="2" offsetLeft="0" offsetRight="0" '
        'offsetTop="0" offsetBottom="0" connect="0" ignoreMargin="0"/>\n'
        "      </hh:paraPr>\n"
        "    </hh:paraProperties>\n"
        '    <hh:styles itemCnt="1">\n'
        '      <hh:style id="0" type="PARA" name="바탕글" engName="Normal" '
        'paraPrIDRef="0" charPrIDRef="0" nextStyleIDRef="0" langID="1042" lockForm="0"/>\n'
        "    </hh:styles>\n"
        "  </hh:refList>\n"
        "</hh:head>\n"
    )


def create_hwpx_bytes(
    title: str,
    paragraphs: list[str],
    tables: list[list[list[str]]] | None = None,
) -> bytes:
    """Create an OWPML (KS X 6101) .hwpx document and return raw bytes."""
    body_parts: list[str] = [_build_paragraph_xml(title, 1, include_sec_pr=True)]
    next_id = 2
    for para in paragraphs:
        body_parts.append(_build_paragraph_xml(para, next_id))
        next_id += 1
    for tbl in tables or []:
        if tbl:
            tbl_xml, next_id = _build_table_xml(tbl, next_id)
            body_parts.append(tbl_xml)

    section_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<hs:sec xmlns:hs="{NS_HS}" xmlns:hp="{NS_HP}" xmlns:hc="{NS_HC}">\n'
        + "\n".join(body_parts)
        + "\n</hs:sec>\n"
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        # OWPML / OCF spec requires 'mimetype' as the first uncompressed entry
        zf.writestr("mimetype", "application/hwp+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr(
            "version.xml",
            _build_version_xml(),
            compress_type=zipfile.ZIP_DEFLATED,
        )
        zf.writestr(
            "META-INF/container.xml",
            _build_container_xml(),
            compress_type=zipfile.ZIP_DEFLATED,
        )
        zf.writestr(
            "Contents/content.hpf",
            _build_content_hpf(title),
            compress_type=zipfile.ZIP_DEFLATED,
        )
        zf.writestr(
            "Contents/header.xml",
            _build_header_xml(),
            compress_type=zipfile.ZIP_DEFLATED,
        )
        zf.writestr(
            "Contents/section0.xml",
            section_xml,
            compress_type=zipfile.ZIP_DEFLATED,
        )
    return buf.getvalue()


def create_hwpx(
    output_path: str | Path,
    title: str,
    paragraphs: list[str],
    tables: list[list[list[str]]] | None = None,
) -> Path:
    """Create a .hwpx file on disk."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(create_hwpx_bytes(title=title, paragraphs=paragraphs, tables=tables))
    return out


def _collect_paragraph_slot_groups(p_elem: ET.Element) -> list[list[tuple[ET.Element, str]]]:
    """Collect contiguous mutable text slots (element, 'text'|'tail') within a paragraph's direct runs.

    Nested tables are skipped because their cells contain their own <hp:p> elements.
    Contiguous runs are broken across explicit <hp:lineBreak/> and <hp:tab/> nodes.
    """
    groups: list[list[tuple[ET.Element, str]]] = []
    current: list[tuple[ET.Element, str]] = []

    def _break_group() -> None:
        nonlocal current
        if current:
            groups.append(current)
            current = []

    def _visit(node: ET.Element) -> None:
        name = _local_name(node.tag)
        if name == "tbl":
            _break_group()
            return
        if name == "t":
            current.append((node, "text"))
            for child in node:
                cname = _local_name(child.tag)
                if cname in ("lineBreak", "tab"):
                    _break_group()
                else:
                    _visit(child)
                if child.tail is not None:
                    current.append((child, "tail"))
            return
        if name in ("lineBreak", "tab"):
            _break_group()
            return
        for child in node:
            _visit(child)

    for child in p_elem:
        _visit(child)
    _break_group()
    return groups


def _replace_placeholders_in_slot_group(
    slots: list[tuple[ET.Element, str]],
    replacements: dict[str, str],
) -> None:
    if not slots:
        return
    texts = [getattr(el, attr) or "" for el, attr in slots]
    spans: list[tuple[int, int]] = []
    pos = 0
    for txt in texts:
        end = pos + len(txt)
        spans.append((pos, end))
        pos = end

    full_text = "".join(texts)
    matches = [
        m for m in PLACEHOLDER_PATTERN.finditer(full_text) if m.group(1) in replacements
    ]
    if not matches:
        return

    # Apply replacements from right to left so earlier slot offsets remain valid.
    for match in reversed(matches):
        m_start, m_end = match.span()
        replacement = str(replacements[match.group(1)])

        first_idx: int | None = None
        last_idx: int | None = None
        for idx, (s_start, s_end) in enumerate(spans):
            if s_end <= m_start:
                continue
            if s_start >= m_end:
                break
            if first_idx is None:
                first_idx = idx
            last_idx = idx

        if first_idx is None or last_idx is None:
            continue

        s_first, _ = spans[first_idx]
        s_last, _ = spans[last_idx]

        if first_idx == last_idx:
            cur = texts[first_idx]
            texts[first_idx] = (
                cur[: m_start - s_first] + replacement + cur[m_end - s_first :]
            )
        else:
            texts[first_idx] = texts[first_idx][: m_start - s_first] + replacement
            for mid in range(first_idx + 1, last_idx):
                texts[mid] = ""
            texts[last_idx] = texts[last_idx][m_end - s_last :]

    for (el, attr), new_text in zip(slots, texts):
        setattr(el, attr, new_text)


def _find_max_numeric_id(root: ET.Element) -> int:
    max_id = 0
    for elem in root.iter():
        raw_id = elem.attrib.get("id", "")
        if raw_id.isdigit():
            val = int(raw_id)
            if val > max_id:
                max_id = val
    return max_id


def _fill_section_xml(
    xml_bytes: bytes,
    replacements: dict[str, str],
    append_tables: list[list[list[str]]] | None = None,
) -> bytes:
    root = ET.fromstring(xml_bytes)

    if replacements:
        for elem in root.iter():
            if _local_name(elem.tag) == "p":
                for slot_group in _collect_paragraph_slot_groups(elem):
                    _replace_placeholders_in_slot_group(slot_group, replacements)

    if append_tables:
        next_id = _find_max_numeric_id(root) + 1
        for tbl in append_tables:
            if tbl:
                tbl_elem, next_id = _build_table_element(tbl, next_id)
                root.append(tbl_elem)

    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def fill_hwpx_template_bytes(
    template_source: str | Path | bytes,
    replacements: dict[str, str],
    append_tables: list[list[list[str]]] | None = None,
    *,
    max_entry_bytes: int = MAX_ZIP_ENTRY_BYTES,
    max_total_bytes: int = MAX_ZIP_TOTAL_BYTES,
) -> bytes:
    """Fill {{key}} placeholders in an existing .hwpx template and return new .hwpx bytes."""
    raw_bytes = (
        Path(template_source).read_bytes()
        if isinstance(template_source, (str, Path))
        else template_source
    )

    out_buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as src_zf:
        _validate_zip_declared_limits(
            src_zf, max_entry_bytes=max_entry_bytes, max_total_bytes=max_total_bytes
        )
        entries = src_zf.infolist()
        section_names = sorted(
            info.filename
            for info in entries
            if info.filename.startswith("Contents/section")
            and info.filename.endswith(".xml")
        )
        append_target = section_names[-1] if section_names else ""
        remaining_total = max_total_bytes

        with zipfile.ZipFile(out_buf, "w") as dst_zf:
            # Ensure mimetype is written first and uncompressed
            for info in entries:
                if info.filename == "mimetype":
                    mime_data = _read_zip_entry_limited(
                        src_zf,
                        info,
                        max_entry_bytes=max_entry_bytes,
                        remaining_total_bytes=remaining_total,
                    )
                    remaining_total -= len(mime_data)
                    dst_zf.writestr(
                        "mimetype",
                        mime_data,
                        compress_type=zipfile.ZIP_STORED,
                    )
            for info in entries:
                if info.filename == "mimetype":
                    continue
                data = _read_zip_entry_limited(
                    src_zf,
                    info,
                    max_entry_bytes=max_entry_bytes,
                    remaining_total_bytes=remaining_total,
                )
                remaining_total -= len(data)
                if info.filename.startswith("Contents/section") and info.filename.endswith(".xml"):
                    tables_for_section = (
                        append_tables
                        if append_tables and info.filename == append_target
                        else None
                    )
                    data = _fill_section_xml(
                        data,
                        replacements=replacements,
                        append_tables=tables_for_section,
                    )
                dst_zf.writestr(info.filename, data, compress_type=zipfile.ZIP_DEFLATED)

    return out_buf.getvalue()


def fill_hwpx_template(
    template_path: str | Path,
    output_path: str | Path,
    replacements: dict[str, str],
    append_tables: list[list[list[str]]] | None = None,
) -> Path:
    """Fill an .hwpx template and write the result to disk."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(
        fill_hwpx_template_bytes(
            template_source=template_path,
            replacements=replacements,
            append_tables=append_tables,
        )
    )
    return out


def _cli() -> int:
    parser = argparse.ArgumentParser(description="HWPX parser and template generator")
    sub = parser.add_subparsers(dest="command", required=True)

    p_parse = sub.add_parser("parse", help="Parse an .hwpx file")
    p_parse.add_argument("input_path")
    p_parse.add_argument("--format", choices=["markdown", "json"], default="markdown")

    p_create = sub.add_parser("create", help="Create a new .hwpx file")
    p_create.add_argument("output_path")
    p_create.add_argument("--title", required=True)
    p_create.add_argument("--paragraph", action="append", default=[])

    p_fill = sub.add_parser("fill", help="Fill {{key}} placeholders in an .hwpx template")
    p_fill.add_argument("template_path")
    p_fill.add_argument("output_path")
    p_fill.add_argument("--data", required=True, help="JSON object of placeholder values")

    args = parser.parse_args()
    if args.command == "parse":
        parsed = parse_hwpx(args.input_path)
        if args.format == "json":
            print(json.dumps(parsed.to_dict(), ensure_ascii=False, indent=2))
        else:
            print(parsed.markdown)
        return 0
    if args.command == "create":
        out = create_hwpx(args.output_path, title=args.title, paragraphs=args.paragraph)
        print(f"Created {out}")
        return 0
    if args.command == "fill":
        data = json.loads(args.data)
        out = fill_hwpx_template(args.template_path, args.output_path, replacements=data)
        print(f"Generated {out}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(_cli())
