---
name: ocr-and-documents
description: "Extract text from PDFs/scans (pymupdf, marker-pdf). 触发词：ocr, pdf extract, document extraction, scan to text"
---

# PDF & Document Extraction

> **v2.4.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

For DOCX: use `python-docx`（解析实际文档结构，远优于 OCR）。
For PPTX: 见 `powerpoint` skill。
本技能覆盖 **PDF 和扫描文档**。

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 提取前 | 确认文档来源（URL vs 本地） |
| **CHECKPOINT-2** | 选择工具前 | 确认 PDF 类型（文本 vs 扫描） |
| **CHECKPOINT-3** | 提取后 | 验证输出质量 |
| **STOP** | 磁盘空间不足 | 释放空间或改用 web_extract |

---

## Step 1: 有 URL 吗？

如果有 URL，**始终先尝试 `web_extract`**：

```
web_extract(urls=["https://arxiv.org/pdf/2402.03300"])
```

这通过 Firecrawl 处理 PDF 到 markdown 转换，无需本地依赖。

仅在以下情况使用本地提取：文件是本地的、web_extract 失败、或需要批量处理。

---

## Step 2: 选择本地提取器

| 功能 | pymupdf (~25MB) | marker-pdf (~3-5GB) |
|------|-----------------|---------------------|
| **文本 PDF** | ✅ | ✅ |
| **扫描 PDF (OCR)** | ❌ | ✅ (90+ 语言) |
| **表格** | ✅ (基础) | ✅ (高准确率) |
| **公式 / LaTeX** | ❌ | ✅ |
| **代码块** | ❌ | ✅ |
| **表单** | ❌ | ✅ |
| **页眉/页脚移除** | ❌ | ✅ |
| **阅读顺序检测** | ❌ | ✅ |
| **图片提取** | ✅ (嵌入) | ✅ (带上下文) |
| **图片→文字 (OCR)** | ❌ | ✅ |
| **EPUB** | ✅ | ✅ |
| **Markdown 输出** | ✅ | ✅ (原生，质量更高) |
| **安装大小** | ~25MB | ~3-5GB |
| **速度** | 即时 | ~1-14s/页 (CPU), ~0.2s/页 (GPU) |

**决策：** 除非需要 OCR、公式、表单或复杂布局分析，否则用 pymupdf。

---

## pymupdf (轻量)

```bash
pip install pymupdf pymupdf4llm
```

**通过辅助脚本：**
```bash
python scripts/extract_pymupdf.py document.pdf              # 纯文本
python scripts/extract_pymupdf.py document.pdf --markdown   # Markdown
python scripts/extract_pymupdf.py document.pdf --tables     # 表格
python scripts/extract_pymupdf.py document.pdf --images out/ # 提取图片
python scripts/extract_pymupdf.py document.pdf --metadata   # 元数据
python scripts/extract_pymupdf.py document.pdf --pages 0-4  # 特定页面
```

---

## marker-pdf (高级)

```bash
pip install marker-pdf
```

适合需要 OCR、公式、表格、复杂布局的场景。

---

## Step 3: 图片 OCR（当 vision 工具不可用时）

当 `vision_analyze` 或 `browser_vision` 不可用时，使用 **EasyOCR** 进行图片文字提取：

### EasyOCR 安装

```bash
pip install easyocr
```

首次运行会自动下载模型文件（~2GB），提前安装。

### 使用方式

```python
import easyocr

# 创建 reader（支持中英文）
reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)

# 读取图片
result = reader.readtext('<image_path>')

# 输出结果
for (bbox, text, prob) in result:
    if prob > 0.3:  # 只显示置信度>30%的
        print(f'[{prob:.2f}] {text}')
```

### 语言支持

| 语言代码 | 语言 |
|----------|------|
| `ch_sim` | 简体中文 |
| `ch_tra` | 繁体中文 |
| `en` | 英语 |
| `ja` | 日语 |
| `ko` | 韩语 |

**多语言混合：** `reader = easyocr.Reader(['ch_sim', 'en', 'ja'], gpu=False)`

### 性能提示

| 场景 | 工具选择 |
|------|------|
| CPU 运行 | `gpu=False`（默认） |
| GPU 可用 | `gpu=True`（快 5-10 倍） |
| 批量处理 | 复用 `reader` 实例，不要每次创建 |
| 大图片 | 先 resize 到 2000px 宽度，提升速度 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **web_extract 失败** | 超时/错误 | 改用本地提取 |
| **pymupdf 无法 OCR** | 输出空白 | 改用 marker-pdf |
| **磁盘空间不足** | marker 安装失败 | 释放空间或用 pymupdf |
| **输出质量差** | 文本混乱 | 检查 PDF 类型，换工具 |
| **表格提取失败** | 表格错乱 | marker-pdf 表格更好 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不先试 web_extract** | 浪费资源 | 有 URL 先试 web_extract |
| **用 pymupdf 处理扫描件** | 输出空白 | 用 marker-pdf |
| **不验证输出质量** | 错误数据 | 检查提取结果 |
| **忽略磁盘空间** | 安装失败 | 先检查可用空间 |

### 限制

- ❌ pymupdf 无法处理扫描 PDF
- ❌ marker-pdf 需要 ~5GB 磁盘空间
- ❌ 复杂排版 PDF 可能提取效果不佳

---

## 验证清单

- [ ] 文档来源确认（URL vs 本地）
- [ ] PDF 类型确认（文本 vs 扫描）
- [ ] 工具选择正确
- [ ] 磁盘空间充足
- [ ] 输出质量验证

---

## 参考资源

- `scripts/easyocr_image.py` — EasyOCR 图片文字提取脚本

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.5.0 | 2026-06-06 | 新增图片 OCR 支持（EasyOCR）+ scripts/easyocr_image.py |
| 2.4.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 2.3.0 | - | 添加 marker-pdf 支持 |
| 2.0.0 | - | 添加 web_extract 优先策略 |
| 1.0.0 | - | 初始版本 |