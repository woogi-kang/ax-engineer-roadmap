# AX DocOps Workbench (`capstone/`)

A Phase 1 near-production reference service combining the [Korean AX Skills & Connector Pack (`skills/`)](../skills/README.md) with the engineering principles from [`labs/`](../../labs/README.md).

## What It Demonstrates

1. **Korean Document Pipeline (`hwpx-kit` + Conversion Adapter)**
   - Parses `.hwpx` (KS X 6101 OWPML) natively in pure Python into paragraphs, tables, and clause chunks (`제N조`).
   - Isolates legacy `.hwp`, scanned PDFs, and blueprint images behind `DocumentConverterRegistry` so OCR/VLM adapters can be plugged in cleanly.
2. **Latest-Version Management & Pre-Retrieval ACL**
   - Uploading a new version for an existing `doc_family_id` marks prior versions as superseded (`is_latest = 0`) so they are excluded from retrieval.
   - Enforces role-based ACL (`staff` / `legal` / `exec`) before scoring for both document chunks and PMS records.
3. **Cross-Source Review (Internal Docs + Mock PMS/ERP + Korean Public APIs)**
   - Combines authorized latest internal documents, SQLite Mock PMS/ERP history, and `skills/kr-public-api` (`kr_g2b`, `kr_nts_biz`, `kr_law`, `kr_bizinfo`) with mandatory citations.
4. **Automated HWPX Report Generation & HITL Approval**
   - Fills a corporate `.hwpx` template with review findings and citations for download.
   - Enforces `legal`/`exec`-only approval transitions, regenerates the `.hwpx` status stamp, and records immutable audit logs.

## Quick Start (No API Key Required)

```bash
cd capstone
uvicorn app.main:app --reload --port 8000
```

- Web UI: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`

Set `DATA_GO_KR_SERVICE_KEY` to switch public API queries to Live mode.

## Running Tests

```bash
pytest skills/tests capstone/tests
```
