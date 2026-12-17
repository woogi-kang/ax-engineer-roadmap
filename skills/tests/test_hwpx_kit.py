"""Unit tests for skills/hwpx-kit."""

from __future__ import annotations

import importlib.util
import io
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

TOOL_PATH = Path(__file__).resolve().parents[1] / "hwpx-kit" / "scripts" / "hwpx_tool.py"
SPEC = importlib.util.spec_from_file_location("hwpx_tool", TOOL_PATH)
assert SPEC and SPEC.loader
hwpx_tool = importlib.util.module_from_spec(SPEC)
sys.modules["hwpx_tool"] = hwpx_tool
SPEC.loader.exec_module(hwpx_tool)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[1] if "}" in tag else tag


def test_create_and_parse_hwpx_roundtrip(tmp_path: Path) -> None:
    out_file = tmp_path / "spec.hwpx"
    hwpx_tool.create_hwpx(
        out_file,
        title="공공 AX 포털 구축 시방서 v2.0",
        paragraphs=[
            "제1조 (목적) 본 시방서는 사내 문서 AI 검색 서비스 구축 기준을 정한다.",
            "제2조 (보안 및 권한) 열람 권한이 없는 부서 문서는 검색 결과에서 제외해야 한다.",
        ],
        tables=[
            [
                ["항목", "요구 기준", "비고"],
                ["지체상금률", "지체일수당 0.15%", "계약 특수조건 참조"],
                ["하자보수기간", "검수일로부터 24개월", "무상 지원"],
            ]
        ],
    )

    with zipfile.ZipFile(out_file, "r") as zf:
        infos = zf.infolist()
        assert infos[0].filename == "mimetype"
        assert infos[0].compress_type == zipfile.ZIP_STORED
        assert zf.read("mimetype").decode("utf-8") == "application/hwp+zip"
        names = set(zf.namelist())
        assert {
            "mimetype",
            "version.xml",
            "META-INF/container.xml",
            "Contents/content.hpf",
            "Contents/header.xml",
            "Contents/section0.xml",
        }.issubset(names)

        # Verify content.hpf uses relative hrefs (not Contents/header.xml)
        hpf_root = ET.fromstring(zf.read("Contents/content.hpf"))
        hrefs = {
            item.attrib["id"]: item.attrib["href"]
            for item in hpf_root.iter()
            if _local(item.tag) == "item"
        }
        assert hrefs["header"] == "header.xml"
        assert hrefs["section0"] == "section0.xml"
        assert all(not h.startswith("Contents/") for h in hrefs.values())

        # Verify header.xml <hh:refList> defines every IDRef used in section0.xml
        header_root = ET.fromstring(zf.read("Contents/header.xml"))
        ref_lists = [n for n in header_root.iter() if _local(n.tag) == "refList"]
        assert len(ref_lists) == 1
        ref_children = {_local(c.tag) for c in ref_lists[0]}
        assert {
            "fontfaces",
            "borderFills",
            "charProperties",
            "paraProperties",
            "styles",
        }.issubset(ref_children)

        defined_para_ids = {
            n.attrib["id"] for n in header_root.iter() if _local(n.tag) == "paraPr"
        }
        defined_char_ids = {
            n.attrib["id"] for n in header_root.iter() if _local(n.tag) == "charPr"
        }
        defined_style_ids = {
            n.attrib["id"] for n in header_root.iter() if _local(n.tag) == "style"
        }
        defined_border_ids = {
            n.attrib["id"] for n in header_root.iter() if _local(n.tag) == "borderFill"
        }

        sec_root = ET.fromstring(zf.read("Contents/section0.xml"))
        assert any(_local(n.tag) == "secPr" for n in sec_root.iter())
        for node in sec_root.iter():
            if "paraPrIDRef" in node.attrib:
                assert node.attrib["paraPrIDRef"] in defined_para_ids
            if "charPrIDRef" in node.attrib:
                assert node.attrib["charPrIDRef"] in defined_char_ids
            if "styleIDRef" in node.attrib:
                assert node.attrib["styleIDRef"] in defined_style_ids
            if "borderFillIDRef" in node.attrib:
                assert node.attrib["borderFillIDRef"] in defined_border_ids

    parsed = hwpx_tool.parse_hwpx(out_file)
    assert parsed.title == "공공 AX 포털 구축 시방서 v2.0"
    assert len(parsed.tables) == 1
    assert parsed.tables[0][1][0] == "지체상금률"
    assert any("제2조 (보안 및 권한)" in c.heading for c in parsed.clauses)
    assert "| 항목 | 요구 기준 | 비고 |" in parsed.markdown


def test_fill_hwpx_template_preserves_structure_and_escapes_xml(tmp_path: Path) -> None:
    template = tmp_path / "template.hwpx"
    filled = tmp_path / "filled.hwpx"

    hwpx_tool.create_hwpx(
        template,
        title="시방서 검토 보고서 ({{approval_status}})",
        paragraphs=[
            "1. 대상 공고: {{notice_title}}",
            "2. 종합 의견: {{summary}}",
        ],
        tables=[
            [
                ["구분", "내용"],
                ["검토자", "{{reviewer}}"],
                ["협력사 상태", "{{vendor_status}}"],
            ]
        ],
    )

    hwpx_tool.fill_hwpx_template(
        template,
        filled,
        replacements={
            "approval_status": "초안(승인 대기)",
            "notice_title": "2026년 AX 문서 자동화 & RAG 구축",
            "summary": "지체상금률 0.15% > 사내 기준 0.10% 초과 확인",
            "reviewer": "김엔지니어",
            "vendor_status": "계속사업자(일반과세자)",
        },
        append_tables=[
            [
                ["출처", "요약"],
                ["시방서 v2.0", "지체상금률 0.15%"],
            ]
        ],
    )

    parsed = hwpx_tool.parse_hwpx(filled)
    assert "초안(승인 대기)" in parsed.title
    assert "2026년 AX 문서 자동화 & RAG 구축" in parsed.markdown
    assert "지체상금률 0.15% > 사내 기준 0.10% 초과 확인" in parsed.markdown
    assert len(parsed.tables) == 2
    assert parsed.tables[0][2][1] == "계속사업자(일반과세자)"
    assert parsed.tables[1][1][0] == "시방서 v2.0"


def test_fill_hwpx_template_split_runs_custom_prefix_and_unique_ids() -> None:
    """Placeholders split across adjacent <hp:run><hp:t> nodes and non-hs section prefix."""
    section_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<customsec:sec xmlns:customsec="{hwpx_tool.NS_HS}" xmlns:hp="{hwpx_tool.NS_HP}">\n'
        '  <hp:p id="900" paraPrIDRef="0" styleIDRef="0">\n'
        '    <hp:run charPrIDRef="0"><hp:t>보고서 [{{</hp:t></hp:run>\n'
        '    <hp:run charPrIDRef="0"><hp:t>approval_</hp:t></hp:run>\n'
        '    <hp:run charPrIDRef="0"><hp:t>status</hp:t></hp:run>\n'
        '    <hp:run charPrIDRef="0"><hp:t>}}]</hp:t></hp:run>\n'
        "  </hp:p>\n"
        '  <hp:p id="901" paraPrIDRef="0" styleIDRef="0">\n'
        '    <hp:run charPrIDRef="0"><hp:t>담당자: {{</hp:t></hp:run>\n'
        '    <hp:run charPrIDRef="0"><hp:t>reviewer}} / {{</hp:t></hp:run>\n'
        '    <hp:run charPrIDRef="0"><hp:t>dept}}</hp:t></hp:run>\n'
        "  </hp:p>\n"
        "</customsec:sec>\n"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("mimetype", "application/hwp+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("Contents/section0.xml", section_xml, compress_type=zipfile.ZIP_DEFLATED)

    filled_bytes = hwpx_tool.fill_hwpx_template_bytes(
        buf.getvalue(),
        replacements={
            "approval_status": "승인 완료 & 확정",
            "reviewer": "홍길동",
            "dept": "법무팀",
        },
        append_tables=[
            [["항목", "결과"], ["검토", "통과"]],
        ],
    )

    parsed = hwpx_tool.parse_hwpx(filled_bytes)
    assert parsed.title == "보고서 [승인 완료 & 확정]"
    assert "담당자: 홍길동 / 법무팀" in parsed.paragraphs
    assert len(parsed.tables) == 1
    assert parsed.tables[0][1] == ["검토", "통과"]

    # Ensure appended table IDs do not collide with existing id="900" / "901"
    with zipfile.ZipFile(io.BytesIO(filled_bytes), "r") as zf:
        sec_root = ET.fromstring(zf.read("Contents/section0.xml"))
    all_ids = [
        elem.attrib["id"]
        for elem in sec_root.iter()
        if "id" in elem.attrib and elem.attrib["id"].isdigit()
    ]
    assert len(all_ids) == len(set(all_ids)), f"Duplicate IDs found: {all_ids}"
    assert max(int(i) for i in all_ids) > 901


def test_parse_attaches_tables_to_preceding_clause_in_document_order() -> None:
    tbl1_xml, next_id = hwpx_tool._build_table_xml(
        [["구분", "값"], ["항목A", "100"]], start_id=10
    )
    tbl2_xml, _ = hwpx_tool._build_table_xml(
        [["구분", "값"], ["항목B", "200"]], start_id=next_id
    )
    section_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<hs:sec xmlns:hs="{hwpx_tool.NS_HS}" xmlns:hp="{hwpx_tool.NS_HP}">\n'
        + hwpx_tool._build_paragraph_xml("시방서 문서 제목", 1)
        + "\n"
        + hwpx_tool._build_paragraph_xml("제1조 (일반 사항) 첫 번째 조항 본문.", 2)
        + "\n"
        + tbl1_xml
        + "\n"
        + hwpx_tool._build_paragraph_xml("제2조 (보안 기준) 두 번째 조항 본문.", 3)
        + "\n"
        + tbl2_xml
        + "\n</hs:sec>\n"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("mimetype", "application/hwp+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("Contents/section0.xml", section_xml, compress_type=zipfile.ZIP_DEFLATED)

    parsed = hwpx_tool.parse_hwpx(buf.getvalue())
    assert len(parsed.clauses) == 2
    assert parsed.clauses[0].heading == "제1조 (일반 사항)"
    assert len(parsed.clauses[0].tables) == 1
    assert parsed.clauses[0].tables[0][1] == ["항목A", "100"]
    assert parsed.clauses[1].heading == "제2조 (보안 기준)"
    assert len(parsed.clauses[1].tables) == 1
    assert parsed.clauses[1].tables[0][1] == ["항목B", "200"]


def test_parse_preserves_linebreak_and_tab() -> None:
    section_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<hs:sec xmlns:hs="{hwpx_tool.NS_HS}" xmlns:hp="{hwpx_tool.NS_HP}">\n'
        '  <hp:p id="1" paraPrIDRef="0" styleIDRef="0">\n'
        '    <hp:run charPrIDRef="0"><hp:t>문서 제목</hp:t></hp:run>\n'
        "  </hp:p>\n"
        '  <hp:p id="2" paraPrIDRef="0" styleIDRef="0">\n'
        '    <hp:run charPrIDRef="0"><hp:t>첫째 줄<hp:lineBreak/>둘째 줄<hp:tab/>탭 이후</hp:t></hp:run>\n'
        "  </hp:p>\n"
        '  <hp:p id="3" paraPrIDRef="0" styleIDRef="0">\n'
        '    <hp:run charPrIDRef="0"><hp:t>A</hp:t><hp:lineBreak/><hp:t>B</hp:t><hp:tab/><hp:t>C</hp:t></hp:run>\n'
        "  </hp:p>\n"
        "</hs:sec>\n"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("mimetype", "application/hwp+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("Contents/section0.xml", section_xml, compress_type=zipfile.ZIP_DEFLATED)

    parsed = hwpx_tool.parse_hwpx(buf.getvalue())
    assert parsed.paragraphs[1] == "첫째 줄\n둘째 줄\t탭 이후"
    assert parsed.paragraphs[2] == "A\nB\tC"

    # Also verify create -> parse roundtrip of newlines and tabs
    rt_bytes = hwpx_tool.create_hwpx_bytes(
        title="줄바꿈 테스트",
        paragraphs=["항목1\n항목2\t비고"],
    )
    rt_parsed = hwpx_tool.parse_hwpx(rt_bytes)
    assert rt_parsed.paragraphs[1] == "항목1\n항목2\t비고"


def test_zip_bomb_entry_and_total_size_guards() -> None:
    # Single entry > 20 MiB uncompressed (highly compressible zeros -> tiny ZIP)
    bomb_xml = (
        f'<hs:sec xmlns:hs="{hwpx_tool.NS_HS}" xmlns:hp="{hwpx_tool.NS_HP}">'
        f'<hp:p id="1"><hp:run><hp:t>'
        + ("A" * (hwpx_tool.MAX_ZIP_ENTRY_BYTES + 1024))
        + "</hp:t></hp:run></hp:p></hs:sec>"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("mimetype", "application/hwp+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("Contents/section0.xml", bomb_xml)

    with pytest.raises(ValueError, match="초과"):
        hwpx_tool.parse_hwpx(buf.getvalue())

    with pytest.raises(ValueError, match="초과"):
        hwpx_tool.fill_hwpx_template_bytes(buf.getvalue(), replacements={"a": "b"})

    # Multiple entries each under entry limit but exceeding 50 MiB total
    buf_total = io.BytesIO()
    chunk = b"0" * (18 * 1024 * 1024)  # 18 MiB each -> 54 MiB total
    with zipfile.ZipFile(buf_total, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("mimetype", "application/hwp+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr(
            "Contents/section0.xml",
            f'<hs:sec xmlns:hs="{hwpx_tool.NS_HS}"></hs:sec>',
        )
        zf.writestr("BinData/a.bin", chunk)
        zf.writestr("BinData/b.bin", chunk)
        zf.writestr("BinData/c.bin", chunk)

    with pytest.raises(ValueError, match="전체"):
        hwpx_tool.parse_hwpx(buf_total.getvalue())
