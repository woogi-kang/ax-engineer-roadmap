# Korean AX Practical Skills & Connector Pack (`skills/`)

This directory provides reusable modules (installable as `ax-kr-skills`) and Agent Skills (`SKILL.md`) for two recurring requirements in Korean enterprise and public-sector AX engineering: **HWPX document processing** and **Korean public Open API integrations**.

## Contents

| Directory | Role | Core Capabilities |
| :--- | :--- | :--- |
| [`hwpx-kit/`](./hwpx-kit/SKILL.md) | HWPX parser & generator skill | Pure-Python OWPML (KS X 6101 `.hwpx`) generation, document-order extraction of paragraphs, tables, and clauses (`제N조`), Markdown conversion, and split-run-safe `.hwpx` template filling |
| [`kr-public-api/`](./kr-public-api/SKILL.md) | Korean public Open API connector pack | Shared connector interface + pluggable registry with `kr_g2b` (NaraJangteo), `kr_nts_biz` (NTS), `kr_law` (National Law), and `kr_bizinfo` (Bizinfo grants) in Replay/Live dual mode |

> Note: `hwpx-kit` output targets KS X 6101 / OWPML structural conformance. LibreOffice does not natively support `.hwpx`.

## Installation & CLI

Run scripts directly from the repository or install as a Python package (`skills/pyproject.toml`) to import `ax_kr_skills` and use the `ax-hwpx` / `ax-kr-api` CLI entry points:

```bash
pip install -e ./skills
ax-kr-api list
```

## Design Principles

1. **Official Open APIs & ToS boundaries**: Only official public Open APIs are supported — no login bypasses or unauthorized scraping.
2. **Replay-first, Live-ready**: Works immediately offline with realistic schema-matched replay records; set the service key environment variable to switch to Live mode.
3. **Dual use (Agents + Backend)**: Invocable as CLI Agent Skills (`SKILL.md`) or imported directly by services such as [`capstone/`](../capstone/README.md).

## Adding a New Public API Connector

1. Add a module subclassing `BasePublicAPIConnector` under `skills/kr-public-api/connectors/` (e.g., `kr_dart.py`, `kr_kipris.py`).
2. Implement `replay_search()` and `live_search()`.
3. Register it in `skills/kr-public-api/connectors/registry.py` and add tests under `skills/tests/`.

## Running Tests

```bash
pytest skills/tests
```
