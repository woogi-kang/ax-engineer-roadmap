---
name: kr-public-api
description: Extensible Korean public Open API connector pack (NaraJangteo G2B bids, NTS business status, etc.) with Replay/Live dual mode and standardized citations.
---

# kr-public-api

Provides a pluggable registry and unified response contract for Korean public Open APIs commonly needed in enterprise AX workflows.

## Included Connectors (4)

| Connector ID | Target API | Live Env Key | Purpose |
| :--- | :--- | :--- | :--- |
| `kr_g2b` | Public Procurement Service (NaraJangteo / G2B) | `DATA_GO_KR_SERVICE_KEY` | Bid notices, procuring agency, budget, and closing dates |
| `kr_nts_biz` | National Tax Service (NTS) Business Status | `DATA_GO_KR_SERVICE_KEY` | Active/suspended/closed status and tax type verification for vendors |
| `kr_law` | Ministry of Government Legislation (National Law Info) | `LAW_GO_KR_OC` | Relevant statutes and articles (State Contracts Act, PIPA, e-Government Act) |
| `kr_bizinfo` | Bizinfo (MSS Government Support Programs) | `BIZINFO_API_KEY` | Government AX voucher, AI pilot, and cloud adoption grant announcements |

> **Further extensions**: Add `kr_dart` (DART corporate filings) or `kr_kipris` (patents) using the same connector base class.

## Modes

- **`replay` (default)**: Runs offline with realistic schema-aligned sample records (no API key required).
- **`live`**: Calls official public Open API endpoints when `DATA_GO_KR_SERVICE_KEY` is configured and `mode="live"` or `mode="auto"`.

## CLI Usage

```bash
python3 skills/kr-public-api/connectors/registry.py list
python3 skills/kr-public-api/connectors/registry.py query kr_g2b --query "HWPX"
python3 skills/kr-public-api/connectors/registry.py query kr_nts_biz --query "211-88-12345"
```

## Compliance Boundaries

- Uses official public Open API endpoints only; no login bypasses, CAPTCHA bypasses, or unauthorized scraping.
- Every response includes `mode` (`replay` or `live`) and explicit `citation` strings to preserve evidence boundaries.
