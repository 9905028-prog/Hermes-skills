---
name: download-annual-reports
description: Download official annual report PDFs for Chinese listed companies from CNInfo, SSE/SZSE/BSE-backed disclosure data. Use when the user asks to download, collect, archive, verify, or batch-fetch A-share annual reports or yearly report PDFs for stock codes/company lists.
---

# Download Annual Reports

## Workflow

Use this skill when the task is only to obtain official annual report PDFs and source metadata. Do not extract financial data unless the user separately asks for parsing or analysis.

1. Resolve the target companies and stock codes.
   - Prefer explicit user-provided company/code pairs.
   - If the user points to a local company list, parse it first.
   - Accept codes with or without suffixes, such as `605398.SH`, `605398`, `002439.SZ`, `831961.BJ`.

2. Run the bundled downloader:

```bash
python <skill>/scripts/download_annual_reports.py --year 2024 --company "启明星辰:002439" --company "奇安信:688561" --output-dir downloads
```

For larger lists, write a JSON file and pass it with `--companies-json`:

```json
[
  {"name": "启明星辰", "code": "002439"},
  {"name": "奇安信", "code": "688561"}
]
```

```bash
python <skill>/scripts/download_annual_reports.py --year 2024 --companies-json companies.json --output-dir downloads
```

3. Inspect the generated manifest.
   - Default manifest name: `annual_<year>_pdf_manifest_<YYYYMMDD>.json`.
   - Confirm each row has `下载状态 = 成功`.
   - Confirm each downloaded PDF is non-empty.

## Output Rules

Save PDFs under:

```text
<output-dir>/<code>_<company>/<code>_<company>_<year>_年度报告.pdf
```

The manifest must include:

- 公司名称
- 股票代码
- 报告类型
- 报告期间
- 公告标题
- 公告日期
- 来源网站
- 来源链接
- 本地文件路径
- 下载状态
- 备注

## Selection Rules

Prefer the official full annual report body:

- Include titles containing the target year plus `年度报告` or `年报`.
- Exclude `摘要`, `问询函`, `回复`, `专项说明`, `提示性公告`, `披露提示`, `取消`, `已取消`.
- Exclude `更正公告`, but allow annual report bodies with `（更正）`; prefer corrected annual report bodies over earlier versions.

Use the stock code as the authority when the company short name changes.

## Script Notes

The script uses CNInfo disclosure endpoints with exchange-specific `column`/`plate` routing:

- `6`/`9` codes: Shanghai, `sse`/`sh`
- `0`/`3` codes: Shenzhen, `szse`/`sz`
- `8`/`4` codes: Beijing, `bj`/`bj`

If CNInfo returns no match, report the failure in the manifest instead of guessing or using unofficial pages.
---

## 🔴 检查点设计

| 阶段 | 检查点 | STOP 条件 |
|------|--------|----------|
| 目标确认 | CP-1: 股票代码解析 | 无法解析目标公司 → 返回空列表，不猜测 |
| 下载前 | CP-2: 数据源可达性 | CNInfo 接口超时 → 重试 3 次 |
| 下载后 | CP-3: PDF 完整性验证 | PDF 为空 → 标记为失败，不掩盖 |
| 完成 | CP-4: Manifest 审核 | 任何一行非"成功" → 列出失败项 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| CNInfo 接口超时 | HTTP 504 / timeout | 重试 3 次，指数退避 1s/2s/4s |
| 股票代码不存在 | CNInfo 返回空列表 | 报告"未找到该股票代码对应的公告" |
| PDF 文件为空 | 下载后文件大小为 0 | 标记下载状态=失败 |
| 非正式年报混入 | 标题含摘要/问询函 | 按 Selection Rules 过滤排除 |

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 下载非正式年报（摘要、问询函） | 严格按 Selection Rules 过滤 |
| PDF 为空仍报告成功 | 必须检查文件大小 > 0 |
| 猜测股票代码不报告失败 | 明确报告"未找到该股票" |

---

## 验证清单

- [ ] 股票代码解析正确
- [ ] CNInfo 接口可达
- [ ] 所有 PDF 文件非空
- [ ] Manifest 所有行下载状态 = 成功

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-07-15 | 补充检查点/失败模式/黑名单/验证清单/版本历史 |

