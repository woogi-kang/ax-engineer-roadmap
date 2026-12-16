"""Unit tests for skills/kr-public-api connectors and registry."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

CONNECTORS_DIR = Path(__file__).resolve().parents[1] / "kr-public-api" / "connectors"
if str(CONNECTORS_DIR) not in sys.path:
    sys.path.insert(0, str(CONNECTORS_DIR))

import registry  # noqa: E402


def test_list_connectors_contains_phase1_apis() -> None:
    items = registry.list_connectors()
    ids = {item["connector_id"] for item in items}
    assert {"kr_g2b", "kr_nts_biz", "kr_law", "kr_bizinfo"}.issubset(ids)


def test_law_and_bizinfo_replay_search() -> None:
    law_res = registry.query_connector("kr_law", query="지체상금률 계약", mode="replay")
    assert law_res.mode == "replay"
    assert len(law_res.records) >= 1
    assert "지체상금률" in law_res.records[0].summary
    assert law_res.records[0].citation.startswith("[법제처")

    biz_res = registry.query_connector("kr_bizinfo", query="HWPX AI 바우처", mode="replay")
    assert biz_res.mode == "replay"
    assert len(biz_res.records) >= 1
    assert "AI" in biz_res.records[0].title
    assert biz_res.records[0].citation.startswith("[기업마당 지원사업")


def test_g2b_replay_search_returns_citations() -> None:
    res = registry.query_connector("kr_g2b", query="HWPX", mode="replay")
    assert res.mode == "replay"
    assert len(res.records) >= 1
    assert "HWPX" in res.records[0].title
    assert res.records[0].citation.startswith("[나라장터 공고")


def test_nts_biz_replay_distinguishes_active_and_closed() -> None:
    active = registry.query_connector("kr_nts_biz", query="211-88-12345", mode="replay")
    assert active.records[0].fields["b_stt"] == "계속사업자"
    assert active.records[0].fields["risk_flag"] == "정상"

    closed = registry.query_connector("kr_nts_biz", query="314-86-54321", mode="replay")
    assert closed.records[0].fields["b_stt"] == "폐업자"
    assert "주의" in closed.records[0].fields["risk_flag"]


def test_live_mode_without_key_raises_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATA_GO_KR_SERVICE_KEY", raising=False)
    with pytest.raises(ValueError, match="DATA_GO_KR_SERVICE_KEY"):
        registry.query_connector("kr_g2b", query="AI", mode="live")
