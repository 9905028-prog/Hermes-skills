# pdf-inspector CLI reference

## Contents

- [Command selection](#command-selection)
- [`pdf2md`](#pdf2md)
- [`detect-pdf`](#detect-pdf)
- [`dump-ops`](#dump-ops)
- [JSON interpretation](#json-interpretation)
- [Page numbering](#page-numbering)
- [Exit behavior](#exit-behavior)
- [Debug logging](#debug-logging)
- [Known boundaries](#known-boundaries)

## Command selection

| Need | Command |
|---|---|
| Token-safe type/OCR routing | `detect-summary file.pdf` |
| Token-safe type plus layout | `detect-summary file.pdf --analyze` |
| Full type/OCR JSON | `detect-pdf file.pdf --json` |
| Full type plus tables/columns JSON | `detect-pdf file.pdf --analyze --json` |
| Token-efficient Markdown | `pdf2md file.pdf --raw --compact` |
| Markdown with best-effort page hints | `pdf2md file.pdf --raw --compact --pages` |
| Selected pages | `pdf2md file.pdf --raw --select-pages 1,3,5-10` |
| Full result object | `pdf2md file.pdf --json` |
| Positioned text items | `pdf2md file.pdf --items-json` |
| Low-level operator debugging | `dump-ops file.pdf 1 optional-search` |

Invoke each through `scripts/pdf-inspector`, for example:

```sh
scripts/pdf-inspector pdf2md report.pdf --raw --compact
```

## `pdf2md`

Syntax:

```text
pdf2md <pdf_file> [output_file] [options]
```

| Option | Effect |
|---|---|
| `--json` | Emit document metadata and Markdown as one JSON object. |
| `--items-json` | Emit positioned `TextItem` JSON instead of Markdown. |
| `--raw` | Emit Markdown only; scanned/image PDFs exit `2`. |
| `--compact` | Collapse token-heavy formatting such as long dot leaders. |
| `--pages` | Insert best-effort `<!-- Page N -->` markers. |
| `--select-pages N` | Process a 1-indexed comma/range spec such as `1,3,5-10`. |
| `--password PW` | Open an encrypted PDF. Prefer launcher `--password-file`. |
| `--detect-only` | Classify without extraction. |
| `--analyze` | Detect, extract, and analyze layout without Markdown. |

If a second positional argument does not begin with `--`, `pdf2md` writes
Markdown to that path. The launcher does not alter or relocate outputs.

Place the wrapper-only password option immediately after the launcher command:

```sh
scripts/pdf-inspector pdf2md --password-file secret.txt protected.pdf --raw
```

`--items-json` fields include `text`, `page`, `x`, `y`, `width`, `height`,
`font`, `font_size`, bold/italic/underline/strikeout flags, `item_type`, `mcid`,
and `url` for link items.

## `detect-pdf`

Syntax:

```text
detect-pdf <pdf_file> [--json] [--analyze]
```

- Default mode samples PDF operators without full Markdown generation.
- `--json` is the stable choice for agent consumption.
- `--analyze` performs extraction/layout analysis and reports table and column
  pages. It is slower than detection-only mode but still does not render OCR.

Detection recognizes `text_based`, `scanned`, `image_based`, and `mixed`.
Classification inspects text operators (`Tj`, `TJ`) and image operators (`Do`),
then applies image-area, text-quality, and encoding heuristics. It is a routing
signal, not proof that every visible glyph was decoded correctly.

## `dump-ops`

Syntax:

```text
dump_ops <pdf_file> [page=1] [search]
```

It prints decoded PDF content-stream operations for one 1-indexed page. With a
search string, it starts at the first matching operation and prints at most
about 60 following operations. Without a search string, output can be huge.

This is an internal debugging binary. It panics on malformed arguments or some
malformed PDFs; do not use it as the primary inspection path.

## JSON interpretation

Important document fields:

- `pdf_type`: routing class.
- `page_count`: total pages, even when extracting a subset.
- `confidence`: confidence in the type classification, not text quality.
- `pages_needing_ocr`: 1-indexed pages needing another OCR path.
- `ocr_reasons_by_page`: machine-readable reasons for those pages.
- `has_encoding_issues`: decoded text may be unreliable.
- `is_complex`: tables or multiple columns were detected.
- `pages_with_tables`, `pages_with_columns`: 1-indexed layout flags.
- `markdown`: extracted Markdown in full JSON mode.

OCR arrays can contain one entry per page and easily dominate an agent's
context. Use the wrapper summary by default:

```sh
scripts/pdf-inspector detect-summary file.pdf
```

`detect-summary` invokes the native detector's JSON mode, then uses a bundled
POSIX `awk` filter to emit scalar `key=value` routing fields, OCR counts,
first-to-last `ocr_span`, `ocr_contiguous`, unique reasons, and layout-page
counts. `ocr_span` is a boundary, not an exact list. When at most 32 pages need
OCR, the summary also emits the exact comma-separated `ocr_page_list`; larger
lists stay collapsed. It requires no `jq`, Python, or Node and exits nonzero if
JSON is malformed or required routing fields are missing. Use the full arrays
when a larger non-contiguous set must be enumerated. Likewise, remove `markdown`
before sending full-result JSON into a model when the text is being written to
a file instead.

Common OCR reason identifiers can include missing usable text, suspected
garbled text, image-only content, or encoding problems. Preserve the returned
identifiers instead of inventing a more specific diagnosis.

Use this precedence when fields disagree:

1. Non-empty `pages_needing_ocr` or page OCR reasons require OCR for those
   pages.
2. `has_encoding_issues: true`, empty Markdown despite reported text, or
   replacement-character-heavy items require OCR.
3. Only then use document-level `ocr_recommended`, `pdf_type`, and
   `confidence` as routing hints.

A real broken-text-layer PDF can return `pdf_type: text_based`,
`confidence: 1.0`, and `ocr_recommended: false` while also returning
`pages_needing_ocr` with `suspected_garbled_text`. Route that page to OCR.

Do not assume `detect-pdf --analyze --json` is a superset of detection JSON;
it omits fast-detector fields such as `confidence` and `ocr_recommended`, and
it does not report `has_encoding_issues`. Pair it with `detect-pdf --json` for
classification confidence and `pdf2md --json` or `pdf2md --analyze --json` for
encoding quality.

For scanned or image-only PDFs, `is_complex: false` means that table/column
complexity was not detected from native text. It is not evidence that the
rendered page is visually simple.

## Page numbering

The native CLIs use 1-indexed page numbers for `--select-pages`, `dump_ops`,
page markers, and document metadata arrays. Language bindings in the upstream
project sometimes expose 0-indexed region/page APIs; those conventions do not
apply to this skill's native CLI calls.

Treat page markers as provenance hints, not a complete page index. Upstream
`pdf-inspector` `0.1.7` can omit a marker while still extracting that page's
content, observed with a table-first page. For exact provenance, run one
explicit `--select-pages N` extraction per page and label the output with `N`
outside the converter.

## Exit behavior

- `0`: command completed normally.
- `1`: invalid arguments, I/O/parse/decryption failure, or another error.
- `2`: `pdf2md` deliberately refused raw/verbose extraction because the PDF
  was classified as scanned or image-based. Route to OCR.

`detect-summary` also exits `1` when the detector reports success but emits
invalid JSON, an `error` field, an unknown `pdf_type`, or an invalid OCR page
list. Do not treat missing summary output as zero OCR pages.

In JSON modes, inspect an `error` field even if a shell harness obscures the
exit code.

Some parseable PDFs produce a `lopdf::reader` object-load message on stderr
while still returning valid JSON and exit code `0`. Preserve it as a parser
warning and use the process exit code plus JSON validity to distinguish it from
a fatal parse error.

## Debug logging

Set only the narrow target required:

```sh
RUST_LOG=pdf_inspector::extractor::layout=debug scripts/pdf-inspector pdf2md file.pdf --raw
RUST_LOG=pdf_inspector::tables=debug scripts/pdf-inspector pdf2md file.pdf --raw
RUST_LOG=pdf_inspector::detector=debug scripts/pdf-inspector detect-pdf file.pdf --json
```

Logs go to stderr. Do not mix them into a Markdown or JSON output file.

## Known boundaries

- No OCR, rendering, PDF editing, form filling, merging, or signing.
- Native-text extraction can still be incomplete when fonts have broken or
  missing Unicode mappings.
- Table detection combines drawing-operator and text-alignment heuristics;
  visually inspect important financial/legal tables. Grouped or multi-row
  headers may flatten incorrectly even when numeric rows appear complete.
- Passwords reach the upstream process as an argument because that is the only
  supported native CLI interface. The launcher's `--password-file` keeps the
  secret out of the agent-authored command text but not out of the transient
  child process argument list.
- `--compact` intentionally changes cosmetic source padding. Do not use it for
  byte-for-byte or forensic comparisons.
