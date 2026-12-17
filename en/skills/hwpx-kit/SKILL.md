---
name: hwpx-kit
description: Pure-Python standard-library skill to parse Korean OWPML (.hwpx) documents into paragraphs, tables, clauses, and Markdown, and generate reports by filling .hwpx templates.
---

# hwpx-kit

Reads and generates `.hwpx` (KS X 6101 OWPML, ZIP+XML) files on Linux, macOS, and Windows servers in pure Python without external desktop binaries such as Hancom Office.

## When to Use

- Structuring Korean specifications, contracts, or internal policies (`.hwpx`) for RAG and automated review
- Preserving tables, inline breaks (`<hp:lineBreak/>`, `<hp:tab/>`), and article/clause headings (`제1조`, `제2조`) in exact document order as AI-readable Markdown/JSON
- Filling corporate `.hwpx` report templates (`{{placeholder}}`, including placeholders split across adjacent `<hp:run>` nodes) to deliver reviewable output files

## CLI Usage

```bash
# Parse an .hwpx file to Markdown or JSON
python3 skills/hwpx-kit/scripts/hwpx_tool.py parse path/to/doc.hwpx --format markdown
python3 skills/hwpx-kit/scripts/hwpx_tool.py parse path/to/doc.hwpx --format json

# Create a new .hwpx file
python3 skills/hwpx-kit/scripts/hwpx_tool.py create out.hwpx \
  --title "Specification Review Report" \
  --paragraph "제1조 (목적) Summary of bid specification review."

# Fill {{key}} placeholders in an .hwpx template
python3 skills/hwpx-kit/scripts/hwpx_tool.py fill template.hwpx filled.hwpx \
  --data '{"approval_status": "DRAFT", "reviewer": "Engineer Kim"}'
```

## Boundaries & Limitations

- Generated `.hwpx` output targets KS X 6101 / OWPML structural conformance (`mimetype`, `version.xml`, `META-INF/container.xml`, relative `Contents/content.hpf`, `Contents/header.xml` with `<hh:refList>`, and `Contents/section0.xml` with `<hp:secPr>`).
- LibreOffice does not natively support `.hwpx`; inspect generated files in Hancom Office (Hangul) or an OWPML-compatible reader.
- Parsing and template filling enforce uncompressed ZIP size limits (20 MiB per entry, 50 MiB total) to guard against ZIP bombs.
- Legacy binary `.hwp` (OLE2), scanned PDFs, and CAD/blueprint images require a pre-processing conversion adapter (see `DocumentConverterRegistry` in `capstone/app/ingest.py`).
