---
name: kr-public-api
description: Extensible Korean public Open API connector pack (NaraJangteo G2B bids, NTS business status, etc.) with Replay/Live dual mode and standardized citations.
---

# kr-public-api

Provides a pluggable registry and unified response contract for Korean public Open APIs commonly needed in enterprise AX workflows.

## Included Connectors (4)

| Connector ID | Target API | Live Env Key | Purpose |
| :--- | :--- | :--- | :--- |
| `kr_g2b` | Public Procurement Service (NaraJangteo / G2B) | `DATA_GO_KR_SERVICE_KEY` | Bid notices, procuring agency, budget, and closing dates (uses `getBidPblancListInfoServcPPSSrch` when a keyword is supplied) |
| `kr_nts_biz` | National Tax Service (NTS) Business Status | `DATA_GO_KR_SERVICE_KEY` | Active/suspended/closed status and tax type verification for vendors |
| `kr_law` | Ministry of Government Legislation (National Law Info) | `LAW_GO_KR_OC` | Statute list metadata via `lawSearch.do` (full article text uses `lawService.do`) |
| `kr_bizinfo` | Bizinfo (MSS Government Support Programs) | `BIZINFO_API_KEY` | Government AX voucher, AI pilot, and cloud adoption grant announcements |

> **Further extensions**: Add `kr_dart` (DART corporate filings) or `kr_kipris` (patents) using the same connector base class.

## Modes

- **`replay` (default)**: Runs offline with realistic schema-aligned sample records (no API key required). Returns an empty list (`[]`) when a query matches zero replay records.
- **`live`**: Calls official public Open API endpoints when the connector's environment variable (`DATA_GO_KR_SERVICE_KEY`, `LAW_GO_KR_OC`, or `BIZINFO_API_KEY`) is configured and `mode="live"` or `mode="auto"`.
  - Both percent-encoded (Encoding) and raw (Decoding) `DATA_GO_KR_SERVICE_KEY` values are normalized safely to prevent double URL-encoding (`%2B` becoming `%252B`).
  - HTTP errors, network failures, and XML error responses (such as `OpenAPI_ServiceResponse`) raise a structured `RuntimeError` with diagnostic details.

## CLI Usage

```bash
python3 skills/kr-public-api/connectors/registry.py list
python3 skills/kr-public-api/connectors/registry.py query kr_g2b --query "HWPX"
python3 skills/kr-public-api/connectors/registry.py query kr_nts_biz --query "211-88-12345"
```

## Compliance Boundaries

- Uses official public Open API endpoints only; no login bypasses, CAPTCHA bypasses, or unauthorized scraping.
- Every response includes `mode` (`replay` or `live`) and explicit `citation` strings to preserve evidence boundaries.
- Live `kr_law` queries call `lawSearch.do` for statute list metadata; retrieving full article text requires a follow-up request to `lawService.do` (`KrLawConnector.build_article_url`).
