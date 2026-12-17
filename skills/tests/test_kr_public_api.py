"""Unit tests for skills/kr-public-api connectors and registry."""

from __future__ import annotations

import json
import sys
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

CONNECTORS_DIR = Path(__file__).resolve().parents[1] / "kr-public-api" / "connectors"
if str(CONNECTORS_DIR) not in sys.path:
    sys.path.insert(0, str(CONNECTORS_DIR))

import registry  # noqa: E402
from kr_law import KrLawConnector  # noqa: E402


def _mock_http_response(body: str | bytes) -> MagicMock:
    raw = body.encode("utf-8") if isinstance(body, str) else body
    cm = MagicMock()
    cm.__enter__.return_value.read.return_value = raw
    cm.__exit__.return_value = False
    return cm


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


@pytest.mark.parametrize(
    "connector_id",
    ["kr_g2b", "kr_nts_biz", "kr_law", "kr_bizinfo"],
)
def test_zero_match_query_returns_empty_list_in_replay_mode(connector_id: str) -> None:
    res = registry.query_connector(
        connector_id, query="완전무관한질의xyz999", mode="replay"
    )
    assert res.mode == "replay"
    assert res.records == []


def test_law_replay_statutory_summaries_are_accurate() -> None:
    pipa = registry.query_connector("kr_law", query="개인정보 보호법", mode="replay")
    assert len(pipa.records) == 1
    pipa_summary = pipa.records[0].summary
    assert "기술적·관리적 및 물리적 조치" in pipa_summary
    assert "접근권한" in pipa_summary
    assert "암호화" in pipa_summary
    assert "접속기록" in pipa_summary
    assert "사내 문서 AI 검색" not in pipa_summary

    egov = registry.query_connector("kr_law", query="전자정부법", mode="replay")
    assert len(egov.records) == 1
    egov_summary = egov.records[0].summary
    assert "행정안전부장관" in egov_summary
    assert "상호운용성" in egov_summary
    assert "KS X 6101" not in egov_summary
    assert "HWPX" not in egov_summary

    # Verify distinction between lawSearch.do and lawService.do
    assert KrLawConnector.official_endpoint.endswith("/lawSearch.do")
    assert KrLawConnector.article_endpoint.endswith("/lawService.do")
    article_url = KrLawConnector.build_article_url("253527", "demo_oc")
    assert "lawService.do" in article_url
    assert "MST=253527" in article_url


def test_g2b_live_prevents_double_encoding_and_uses_ppssrch_for_keywords(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATA_GO_KR_SERVICE_KEY", "abc%2Bdef%2F123%3D%3D")
    captured_urls: list[str] = []

    sample_json = json.dumps(
        {
            "response": {
                "header": {"resultCode": "00", "resultMsg": "NORMAL SERVICE."},
                "body": {
                    "items": [
                        {
                            "bidNtceNo": "20269999001-00",
                            "bidNtceNm": "AI 문서 검색 고도화",
                            "dminsttNm": "조달청",
                            "asignBdgtAmt": "100000000",
                            "bidClseDt": "2026-06-01 18:00",
                        }
                    ]
                },
            }
        }
    )

    def _fake_urlopen(req, timeout=10):
        captured_urls.append(req.full_url)
        return _mock_http_response(sample_json)

    with patch("urllib.request.urlopen", side_effect=_fake_urlopen):
        res_kw = registry.query_connector("kr_g2b", query="AI 문서", mode="live")
        res_all = registry.query_connector("kr_g2b", query="", mode="live")

    assert len(res_kw.records) == 1
    assert "getBidPblancListInfoServcPPSSrch?" in captured_urls[0]
    assert "serviceKey=abc%2Bdef%2F123%3D%3D" in captured_urls[0]
    assert "%252B" not in captured_urls[0]
    assert "%253D" not in captured_urls[0]

    assert len(res_all.records) == 1
    assert "getBidPblancListInfoServc?" in captured_urls[1]
    assert "bidNtceNm=" not in captured_urls[1]


def test_g2b_live_handles_empty_and_dict_items_shapes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATA_GO_KR_SERVICE_KEY", "raw+key/123==")

    # Empty string items shape returned by data.go.kr when 0 hits
    empty_payload = json.dumps(
        {"response": {"header": {"resultCode": "00"}, "body": {"items": ""}}}
    )
    with patch("urllib.request.urlopen", return_value=_mock_http_response(empty_payload)):
        res_empty = registry.query_connector("kr_g2b", query="없음", mode="live")
    assert res_empty.records == []

    # Nested dict {"item": {...}} shape
    nested_payload = json.dumps(
        {
            "response": {
                "header": {"resultCode": "00"},
                "body": {
                    "items": {
                        "item": {
                            "bidNtceNo": "20268888001-00",
                            "bidNtceNm": "단건 공고",
                            "dminsttNm": "행정안전부",
                        }
                    }
                },
            }
        }
    )
    with patch("urllib.request.urlopen", return_value=_mock_http_response(nested_payload)):
        res_nested = registry.query_connector("kr_g2b", query="단건", mode="live")
    assert len(res_nested.records) == 1
    assert res_nested.records[0].record_id == "20268888001-00"


def test_nts_biz_live_prevents_double_encoding(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATA_GO_KR_SERVICE_KEY", "xyz%2B999%3D%3D")
    captured_urls: list[str] = []
    payload = json.dumps(
        {
            "data": [
                {
                    "b_no": "2118812345",
                    "b_stt": "계속사업자",
                    "b_stt_cd": "01",
                    "tax_type": "부가가치세 일반과세자",
                    "end_dt": "",
                }
            ]
        }
    )

    def _fake_urlopen(req, timeout=10):
        captured_urls.append(req.full_url)
        return _mock_http_response(payload)

    with patch("urllib.request.urlopen", side_effect=_fake_urlopen):
        res = registry.query_connector("kr_nts_biz", query="211-88-12345", mode="live")

    assert len(res.records) == 1
    assert "serviceKey=xyz%2B999%3D%3D" in captured_urls[0]
    assert "%252B" not in captured_urls[0]


def test_live_xml_error_and_network_errors_raise_structured_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATA_GO_KR_SERVICE_KEY", "bad-key")
    monkeypatch.setenv("LAW_GO_KR_OC", "bad-oc")
    monkeypatch.setenv("BIZINFO_API_KEY", "bad-biz")

    xml_err = (
        "<OpenAPI_ServiceResponse>"
        "<cmmMsgHeader>"
        "<errMsg>SERVICE ERROR</errMsg>"
        "<returnAuthMsg>SERVICE_KEY_IS_NOT_REGISTERED_ERROR</returnAuthMsg>"
        "<returnReasonCode>30</returnReasonCode>"
        "</cmmMsgHeader>"
        "</OpenAPI_ServiceResponse>"
    )
    with patch("urllib.request.urlopen", return_value=_mock_http_response(xml_err)):
        with pytest.raises(RuntimeError, match="SERVICE_KEY_IS_NOT_REGISTERED_ERROR"):
            registry.query_connector("kr_g2b", query="AI", mode="live")

    with patch(
        "urllib.request.urlopen",
        side_effect=urllib.error.URLError("connection refused"),
    ):
        with pytest.raises(RuntimeError, match="네트워크 호출 실패"):
            registry.query_connector("kr_law", query="개인정보", mode="live")
        with pytest.raises(RuntimeError, match="네트워크 호출 실패"):
            registry.query_connector("kr_bizinfo", query="AI", mode="live")
        with pytest.raises(RuntimeError, match="네트워크 호출 실패"):
            registry.query_connector("kr_nts_biz", query="211-88-12345", mode="live")
