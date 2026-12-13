---
name: pdf-inspector
description: Use when the user asks to inspect, classify, or analyze PDFs; extract native text, structured Markdown, tables, layout, page ranges, or positioned text items from text-based pages with Firecrawl pdf-inspector; or identify scanned and image-based pages that need an external OCR engine. Does not perform OCR. Runs the upstream Rust CLIs in an isolated, disposable build environment and keeps only a lightweight native runtime.
---

# PDF Inspector

Use the bundled launcher to run Firecrawl's native `pdf2md`, `detect-pdf`, and
`dump_ops` binaries. Do not replace them with ad-hoc Python PDF parsing.

## Run the launcher

Resolve this skill's installed directory, then invoke the appropriate binary
for your operating system:

**Linux / macOS (POSIX):**
```sh
<skill-directory>/scripts/pdf-inspector <command> [arguments]
```

**Windows:**
```bat
<skill-directory>\scripts\pdf-inspector.cmd <command> [arguments]
```

The launcher installs the pinned upstream version on first use. Installation
builds Rust in a temporary directory and deletes the compiler, source, and
build cache afterward. It preserves only the native binaries and CMaps in the
user cache. It never edits the project, shell profile, global Python, or global
Cargo environment.

Use these launcher commands:

- `pdf2md <args...>` — pass arguments through to the upstream converter.
- `detect-pdf <args...>` — pass arguments through to the upstream detector.
- `detect-summary <pdf> [--analyze]` — emit token-safe routing fields without
  an additional JSON-tool dependency.
- `dump-ops <args...>` — inspect low-level PDF operators for debugging only.
- `setup` — install or verify the runtime explicitly.
- `doctor` — show the pinned version, cache, binaries, and runtime status.
- `help` — show launcher help.

If setup or an option is unclear, read
[references/runtime.md](references/runtime.md). For the complete CLI contract,
read [references/cli.md](references/cli.md).

## Choose the workflow

### Inspect or route to OCR

Run fast classification first:

```sh
<launcher> detect-summary input.pdf
```

Use `pdf_type`, `confidence`, `ocr_pages`, `ocr_page_list` when present,
`ocr_span`, `ocr_contiguous`, and `ocr_reasons` to decide whether local
extraction is reliable. `ocr_span` is only the first-to-last boundary; it is
not an exact list when `ocr_contiguous=false`.
Use
`detect-summary input.pdf --analyze` when tables, columns, or complex layout
also matter. The summary command uses the upstream JSON mode internally and
projects only routing fields and array counts without requiring `jq`, Python,
or Node. It fails with a nonzero status instead of guessing when detector JSON
is malformed or missing routing fields. Read full `detect-pdf --json` arrays
only when exact page-level routing is needed; write or filter them before they
enter model context.
Because detector schemas differ by mode, use the fast summary for `confidence`
and the analyzed summary for layout fields. Use `pdf2md --json` or
`pdf2md --analyze --json` when `has_encoding_issues` is required.

Treat `confidence` as classification confidence, not extraction-quality
confidence. If signals conflict, give precedence to non-empty
`pages_needing_ocr`, page OCR reasons, `has_encoding_issues`, and empty or
garbled extraction. These signals require OCR even when `pdf_type` is
`text_based`, `confidence` is high, or `ocr_recommended` is false.

Do not claim that this tool performs OCR. Route `scanned`, `image_based`,
encoding-damaged pages, and listed OCR pages to a separate OCR system.

### Extract Markdown for agent use

Prefer compact raw output to avoid token-heavy dot leaders and CLI prose:

```sh
<launcher> pdf2md input.pdf --raw --compact
```

Add `--pages` for best-effort page provenance. Upstream `pdf-inspector` `0.1.7`
can omit a marker on a content-bearing page, observed with a table-first page.
When exact provenance matters, extract one page at a time with
`--select-pages N` and label the result with the requested page number. Use a
comma/range selection such as `--select-pages 1,3,5-10` when exact boundaries
are not required. Write large results to a user-approved output path instead
of injecting all Markdown into the conversation:

```sh
<launcher> pdf2md input.pdf output.md --compact --pages
```

Preserve normal output instead of `--compact` when exact source padding or dot
leaders are significant.

### Extract structured metadata or positioned items

Use `--json` for the document result and `--items-json` for text items with
coordinates, font data, styling, item type, MCID, and link URL. Do not combine
`--items-json` with Markdown-output assumptions.

### Diagnose extraction behavior

Set a narrow `RUST_LOG` target described in
[references/cli.md](references/cli.md). Use `dump-ops` only when the normal
JSON and layout analysis do not explain a malformed result; its output can be
very large.

## Guardrails

- Treat input PDFs as read-only. Never overwrite an input file.
- Quote every path. PDF paths commonly contain spaces.
- Use 1-indexed page numbers for CLI page selection and reported document-page
  metadata. Do not mix them with 0-indexed language-binding APIs.
- Inspect JSON fields instead of inferring success from Markdown length alone.
- Keep large JSON arrays and `markdown` fields out of model context; project
  only the fields and counts needed for the decision.
- Treat exit code `2` from `pdf2md --raw` on scanned/image PDFs as an OCR route,
  not a generic crash.
- Avoid passwords in visible command transcripts. The upstream CLI accepts
  passwords only as an argument; use the launcher's `--password-file` extension
  when a password-protected PDF must be opened, and never print the password.
- Keep extracted files beside the user's requested outputs, not inside the
  installed skill or runtime cache.
- Report partial extraction clearly for `mixed` PDFs and identify listed OCR
  pages.

## Verify the result

After extraction, check the relevant signals:

1. Confirm `pdf_type`, `page_count`, `has_encoding_issues`, and OCR pages.
2. For complex documents, confirm detected table and column pages. On scanned
   PDFs, treat `is_complex: false` as "not detected without native text", not
   proof that the visual layout is simple.
3. Inspect representative beginning, middle, and ending sections of large
   output; do not assume a non-empty file is structurally correct.
4. Inspect grouped or multi-row table headers before schema ingestion; numeric
   rows can look sound while header cells or separator placement are malformed.
5. Report stray glyphs, repeated headers, and other layout artifacts instead
   of silently treating them as source content.
6. State whether the result is complete, partial, or requires OCR.
7. If stderr contains a recoverable `lopdf::reader` object-load message but the
   command returns valid JSON with exit code `0`, report it as a parser warning;
   do not relabel the successful classification as a crash.

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 前置条件确认 | 依赖缺失或路径错误 → 终止并报告 |
| Phase 2 | 执行前验证 | 输出不符合预期 → 检查输入/参数 |
| Phase 3 | 结果校验 | 质量不达标 → 回滚或重试 |
| 每步 | 关键决策点 | 用户需确认高危操作 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 依赖工具不可用 | 命令执行报错或超时 | 检查依赖安装，使用备用方案 |
| 网络请求失败 | HTTP错误/连接超时 | 重试3次，退化为手动处理 |
| 数据源不可达 | API返回空或错误 | 记录错误，尝试备用数据源 |
| 权限不足 | PermissionError | 检查文件权限或提权方式 |
| 输出异常 | 格式错误或内容缺失 | 重新生成，检查输入参数 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 跳过前置检查直接执行 | 先验证环境和依赖 |
| 忽略错误继续处理 | 立即停止，诊断问题 |
| 使用软性措辞（要求/根据情况） | 使用具体参数和明确指令 |
| 不记录执行结果 | 保存日志供后续复盘 |

## 验证清单

- [ ] 前置条件已确认（依赖、权限、路径）
- [ ] 输入参数完整且格式正确
- [ ] 执行过程无异常错误
- [ ] 输出结果符合预期
- [ ] 关键步骤已记录

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-09-01 | 补充🔴检查点、🔴失败模式编码、🚫反例与黑名单、验证清单 |
| v1.0 | 初始版本 | 基础功能实现 |
