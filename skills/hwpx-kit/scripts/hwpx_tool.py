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


def _extract_text_from_element(elem: ET.Element) -> str:
    parts: list[str] = []
    for node in elem.iter():
        if _local_name(node.tag) == "t" and node.text:
            parts.append(node.text)
    return "".join(parts).strip()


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
            row.append(" ".join(cell_lines).strip())
        if any(cell for cell in row):
            rows.append(row)
    return rows


def _table_to_markdown(table: list[list[str]]) -> str:
    if not table:
        return ""
    col_count = max(len(r) for r in table)
    normalized = [r + [""] * (col_count - len(r)) for r in table]
    header = normalized[0]
    sep = ["---"] * col_count
    lines = [
        "| " + " | ".join(c.replace("|", "\\|") for c in header) + " |",
        "| " + " | ".join(sep) + " |",
    ]
    for row in normalized[1:]:
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in row) + " |")
    return "\n".join(lines)


def _group_into_clauses(
    paragraphs: list[str], tables: list[list[list[str]]]
) -> list[DocumentClause]:
    clauses: list[DocumentClause] = []
    current_heading = "개요"
    current_lines: list[str] = []
    clause_idx = 1

    for idx, para in enumerate(paragraphs):
        if idx == 0 and not ARTICLE_PATTERN.match(para) and len(para) <= 80:
            current_heading = para
            continue
        match = ARTICLE_PATTERN.match(para)
        if match:
            if current_lines:
                clauses.append(
                    DocumentClause(
                        clause_id=f"C{clause_idx:02d}",
                        heading=current_heading,
                        body="\n".join(current_lines).strip(),
                    )
                )
                clause_idx += 1
                current_lines = []
            current_heading = match.group("heading").strip()
            inline_body = (match.group("body") or "").strip()
            if inline_body:
                current_lines.append(inline_body)
        else:
            current_lines.append(para)

    if current_lines or not clauses:
        clauses.append(
            DocumentClause(
                clause_id=f"C{clause_idx:02d}",
                heading=current_heading,
                body="\n".join(current_lines).strip() or current_heading,
            )
        )

    if tables and clauses:
        clauses[-1].tables.extend(tables)

    return clauses


def parse_hwpx(source: str | Path | bytes) -> ParsedHwpx:
    """Parse an HWPX file path or raw bytes into structured paragraphs, tables, clauses, and Markdown."""
    if isinstance(source, (str, Path)):
        raw_bytes = Path(source).read_bytes()
        source_name = Path(source).name
    else:
        raw_bytes = source
        source_name = "<memory.hwpx>"

    with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as zf:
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
        md_blocks: list[str] = []

        for sec_file in section_files:
            xml_bytes = zf.read(sec_file)
            root = ET.fromstring(xml_bytes)

            # Walk top-level children of <hs:sec> so table paragraphs are not duplicated
            for child in list(root):
                tag_name = _local_name(child.tag)
                if tag_name == "p":
                    # Check if this paragraph wraps a table
                    nested_tables = [
                        n for n in child.iter() if _local_name(n.tag) == "tbl"
                    ]
                    if nested_tables:
                        for tbl in nested_tables:
                            parsed_tbl = _extract_table(tbl)
                            if parsed_tbl:
                                tables.append(parsed_tbl)
                                md_blocks.append(_table_to_markdown(parsed_tbl))
                        # Also collect direct run text outside nested tables
                        direct_texts = []
                        for run in child:
                            if _local_name(run.tag) == "run":
                                has_tbl = any(
                                    _local_name(x.tag) == "tbl" for x in run.iter()
                                )
                                if not has_tbl:
                                    t = _extract_text_from_element(run)
                                    if t:
                                        direct_texts.append(t)
                        direct = "".join(direct_texts).strip()
                        if direct:
                            paragraphs.append(direct)
                            md_blocks.append(direct)
                    else:
                        text = _extract_text_from_element(child)
                        if text:
                            paragraphs.append(text)
                            if ARTICLE_PATTERN.match(text):
                                md_blocks.append(f"### {text}")
                            else:
                                md_blocks.append(text)
                elif tag_name == "tbl":
                    parsed_tbl = _extract_table(child)
                    if parsed_tbl:
                        tables.append(parsed_tbl)
                        md_blocks.append(_table_to_markdown(parsed_tbl))

    title = paragraphs[0] if paragraphs else source_name
    clauses = _group_into_clauses(paragraphs, tables)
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


def _build_paragraph_xml(text: str, para_id: int) -> str:
    escaped = escape(text)
    return (
        f'  <hp:p id="{para_id}" paraPrIDRef="0" styleIDRef="0" pageBreak="0" columnBreak="0">\n'
        f'    <hp:run charPrIDRef="0"><hp:t>{escaped}</hp:t></hp:run>\n'
        f"  </hp:p>"
    )


def _build_table_xml(rows: list[list[str]], table_id: int) -> str:
    row_count = len(rows)
    col_count = max((len(r) for r in rows), default=1)
    tr_xml: list[str] = []
    for r_idx, row in enumerate(rows):
        padded = row + [""] * (col_count - len(row))
        tc_xml: list[str] = []
        for c_idx, cell_text in enumerate(padded):
            escaped = escape(cell_text)
            tc_xml.append(
                f'        <hp:tc borderFillIDRef="1">\n'
                f'          <hp:cellAddr colAddr="{c_idx}" rowAddr="{r_idx}"/>\n'
                f'          <hp:cellSpan colSpan="1" rowSpan="1"/>\n'
                f"          <hp:subList>\n"
                f'            <hp:p id="{table_id * 1000 + r_idx * 100 + c_idx}" paraPrIDRef="0" styleIDRef="0">\n'
                f'              <hp:run charPrIDRef="0"><hp:t>{escaped}</hp:t></hp:run>\n'
                f"            </hp:p>\n"
                f"          </hp:subList>\n"
                f"        </hp:tc>"
            )
        tr_xml.append("      <hp:tr>\n" + "\n".join(tc_xml) + "\n      </hp:tr>")

    return (
        f'  <hp:p id="{table_id}" paraPrIDRef="0" styleIDRef="0">\n'
        f'    <hp:run charPrIDRef="0">\n'
        f'      <hp:tbl id="{table_id}" rowCnt="{row_count}" colCnt="{col_count}" borderFillIDRef="1">\n'
        + "\n".join(tr_xml)
        + "\n      </hp:tbl>\n"
        f"    </hp:run>\n"
        f"  </hp:p>"
    )


def _build_container_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<ocf:container xmlns:ocf="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        "  <ocf:rootfiles>\n"
        '    <ocf:rootfile full-path="Contents/content.hpf" media-type="application/hwpml-package+xml"/>\n'
        "  </ocf:rootfiles>\n"
        "</ocf:container>\n"
    )


def _build_content_hpf(title: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<opf:package xmlns:opf="http://www.idpf.org/2007/opf/" version="" unique-identifier="">\n'
        "  <opf:metadata>\n"
        f"    <opf:title>{escape(title)}</opf:title>\n"
        "    <opf:language>ko</opf:language>\n"
        "  </opf:metadata>\n"
        "  <opf:manifest>\n"
        '    <opf:item id="header" href="Contents/header.xml" media-type="application/xml"/>\n'
        '    <opf:item id="section0" href="Contents/section0.xml" media-type="application/xml"/>\n'
        "  </opf:manifest>\n"
        "  <opf:spine>\n"
        '    <opf:itemref idref="header" linear="yes"/>\n'
        '    <opf:itemref idref="section0" linear="yes"/>\n'
        "  </opf:spine>\n"
        "</opf:package>\n"
    )


def _build_header_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<hh:head xmlns:hh="{NS_HH}" xmlns:hc="{NS_HC}" version="1.4" secCnt="1">\n'
        '  <hh:beginNum page="1" footnote="1" endnote="1" pic="1" tbl="1" equation="1"/>\n'
        "</hh:head>\n"
    )


def create_hwpx_bytes(
    title: str,
    paragraphs: list[str],
    tables: list[list[list[str]]] | None = None,
) -> bytes:
    """Create a standards-compliant OWPML .hwpx document and return raw bytes."""
    body_parts: list[str] = [_build_paragraph_xml(title, 1)]
    next_id = 2
    for para in paragraphs:
        body_parts.append(_build_paragraph_xml(para, next_id))
        next_id += 1
    for tbl in tables or []:
        if tbl:
            body_parts.append(_build_table_xml(tbl, next_id))
            next_id += 1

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


def fill_hwpx_template_bytes(
    template_source: str | Path | bytes,
    replacements: dict[str, str],
    append_tables: list[list[list[str]]] | None = None,
) -> bytes:
    """Fill {{key}} placeholders in an existing .hwpx template and return new .hwpx bytes."""
    raw_bytes = (
        Path(template_source).read_bytes()
        if isinstance(template_source, (str, Path))
        else template_source
    )

    def _replace_match(match: re.Match[str]) -> str:
        key = match.group(1)
        if key in replacements:
            return escape(str(replacements[key]))
        return match.group(0)

    out_buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as src_zf:
        entries = src_zf.infolist()
        with zipfile.ZipFile(out_buf, "w") as dst_zf:
            # Ensure mimetype is written first and uncompressed
            for info in entries:
                if info.filename == "mimetype":
                    dst_zf.writestr(
                        "mimetype",
                        src_zf.read(info.filename),
                        compress_type=zipfile.ZIP_STORED,
                    )
            for info in entries:
                if info.filename == "mimetype":
                    continue
                data = src_zf.read(info.filename)
                if info.filename.startswith("Contents/section") and info.filename.endswith(".xml"):
                    xml_text = data.decode("utf-8")
                    xml_text = PLACEHOLDER_PATTERN.sub(_replace_match, xml_text)
                    if append_tables and info.filename == "Contents/section0.xml":
                        extra_xml = "\n".join(
                            _build_table_xml(tbl, 900 + idx)
                            for idx, tbl in enumerate(append_tables)
                            if tbl
                        )
                        xml_text = xml_text.replace("</hs:sec>", f"{extra_xml}\n</hs:sec>")
                    data = xml_text.encode("utf-8")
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
