# AX DocOps Workbench (`capstone/`)

A Phase 1 near-production reference service combining the [Korean AX Skills & Connector Pack (`skills/`)](../skills/README.md) with the engineering principles from [`labs/`](../../labs/README.md).

## What It Demonstrates

1. **Korean Document Pipeline (`hwpx-kit` + Conversion Adapter)**
   - Parses `.hwpx` (KS X 6101 OWPML) natively in pure Python into paragraphs, tables, and clause chunks (`제N조`) in exact document order.
   - Isolates legacy `.hwp`, scanned PDFs, and blueprint images behind `DocumentConverterRegistry` so external OCR/VLM or HWP→HWPX adapters can be plugged in cleanly.
2. **Latest-Version Management, Pre-Retrieval ACL & Hybrid Retrieval**
   - Uploading a new version for an existing `doc_family_id` marks prior versions as superseded (`is_latest = 0`) so they are excluded from retrieval.
   - Enforces role-based ACL (`staff` / `legal` / `exec` / `admin`) before scoring for both document chunks and PMS records.
   - Scores only ACL-authorized latest chunks using a Python stdlib-only **BM25 (`k1=1.5, b=0.75`) + character/token TF-IDF cosine hybrid ranker** (with heading/title boost). Non-empty queries return only chunks with `score > 0` (no zero-score fallback dumps).
3. **Cross-Source Review (Generalized Multi-Clause Rules + Extensible Adapters)**
   - For deterministic offline verification, Phase 1 automatically cross-checks any uploaded policy document (`POLICY-*` or titles containing `기준`/`정책`/`규정`/`지침`/`policy`) against any spec, contract, or proposal (`SPEC-*`/`CONTRACT-*` or titles containing `시방서`/`계약`/`제안`/`spec`/`contract`).
   - Evaluates **4 structured clause rule families** (liquidated damages rate cap, warranty/defect liability floor & cap, advance payment cap, and personal-data external transmission/subcontracting/access-control governance), alongside ACL boundary notices, SQLite Mock PMS/ERP records, and `skills/kr-public-api` (`kr_g2b`, `kr_nts_biz`, `kr_law`, `kr_bizinfo`) with mandatory citations.
   - Module boundaries keep retrieval, public APIs, document converters, and review synthesis replaceable with enterprise search, an LLM review adapter hook, and live PMS/ERP integrations.
4. **Automated HWPX Report Generation & HITL Approval**
   - Fills a corporate `.hwpx` template with review findings and citations, targeting KS X 6101 / OWPML structural conformance (`mimetype`, `version.xml`, relative `Contents/content.hpf`, `<hh:refList>`, and `<hp:secPr>`). LibreOffice does not natively support `.hwpx`; inspect outputs in Hancom Office or an OWPML-compatible viewer.
   - Enforces `legal`/`exec`/`admin`-only approval transitions, regenerates the `.hwpx` status stamp, and records audit logs.
   - A report changes status only once, from `DRAFT` to `APPROVED` or `REJECTED`. Deciding it again returns HTTP `400` and leaves the first decision's status, approver, file, and audit log as they were. If two people decide at the same time, only the decision saved first stays. To review a rejected case again, create a new draft report.

## Security & Demo RBAC Boundary

- Role checks use the `X-AX-Role` HTTP header (or `role` query/body parameter) as a **local demo RBAC boundary**:
  - `GET /api/reports`: filters out privileged (`legal`/`exec`/`admin`) reports from `staff`.
  - `GET /api/reports/{id}/download`: returns HTTP `403` when the role is missing or unauthorized for that report.
  - `GET /api/audit-logs`: restricted to `legal`, `exec`, or `admin` (HTTP `403` for `staff` or missing role).
- **Important**: Client-supplied role headers/parameters are for local demonstration only and do NOT replace production SSO/OIDC/JWT authentication. Replace with verified IdP claims before any production deployment.
- Uploads strictly reject path-traversal identifiers (`doc_family_id`, `version`, `filename`) and never construct on-disk paths from user-supplied strings—uploaded bytes are written exclusively under server-generated UUID filenames with an allowlisted extension (falling back to `.bin`). Report downloads likewise derive paths solely from integer `report_id` and a validated status enum (`DRAFT`/`APPROVED`/`REJECTED`). Uploads enforce a 10 MiB decoded limit (HTTP `413`) and ZIP-bomb decompression guards (20 MiB per entry / 50 MiB total).

## Quick Start

### 1) Run Directly from the Repository (No API Key Required)

```bash
cd capstone
uvicorn app.main:app --reload --port 8000
```

### 2) Install as Packages and Run via CLI (`ax-docops`)

```bash
pip install ./skills ./capstone
ax-docops --host 127.0.0.1 --port 8000
```

### 3) Run with Docker

Build and run from the repository root using [`capstone/Dockerfile`](../../capstone/Dockerfile) and [`capstone/.env.example`](../../capstone/.env.example):

```bash
docker build -f capstone/Dockerfile -t ax-docops-workbench .
docker run --rm -p 8000:8000 --env-file capstone/.env.example ax-docops-workbench
```

- Web UI: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`

See [`capstone/.env.example`](../../capstone/.env.example) for optional Live public API environment variables (`DATA_GO_KR_SERVICE_KEY`, `LAW_GO_KR_OC`, `BIZINFO_API_KEY`).

## Running Tests

```bash
pytest skills/tests capstone/tests
```
