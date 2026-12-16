"""Unit tests for skills/hwpx-kit."""

from __future__ import annotations

import importlib.util
import sys
import zipfile
from pathlib import Path

TOOL_PATH = Path(__file__).resolve().parents[1] / "hwpx-kit" / "scripts" / "hwpx_tool.py"
SPEC = importlib.util.spec_from_file_location("hwpx_tool", TOOL_PATH)
assert SPEC and SPEC.loader
hwpx_tool = importlib.util.module_from_spec(SPEC)
sys.modules["hwpx_tool"] = hwpx_tool
SPEC.loader.exec_module(hwpx_tool)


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
        assert "META-INF/container.xml" in zf.namelist()
        assert "Contents/section0.xml" in zf.namelist()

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
