# 语雀（Yuque）内容爬取限制

## 问题

语雀新版使用 `lake` 编辑器格式，页面 HTML 中 `window.appData.doc.body` / `doc.body_asl` 字段均为**空字符串**。正文通过浏览器端的 `fetchReadDocData` 预加载，是 base64 编码的 lake blocks 数据，需要 JS 渲染引擎解码。

## 已验证可行的获取方式

1. **页面 HTML 中的 `window.appData`** → 包含目录结构（`book.toc`）、文档元数据（slug/title/uuid/book_id），**但不含正文**
2. **目录结构解析**：从 `book.toc` 提取所有 DOC 类型的条目，`url` 字段是 slug，`book_id` 可从任意一篇的 `doc.book_id` 获取
3. **正文获取**：
   - `/api/docs/findOne?id=slug&book_id=28073160&mode=read` → **401 Unauthorized**，需登录态
   - `convertContent` / `getContent` API 同样需要鉴权

## 不可行路径

- 纯 Python `requests` 抓取 → 正文为空
- 公开 API 端点（`/api/v2/repos/...`）→ 401
- mdnrc render 端点 → 404（新版已弃用）

## 替代方案

1. **用户浏览器中直接操作**：T+ 浏览器打开语雀 → 打印 → 另存为 PDF
2. **语雀官方导出**：书 → ⋯ → "导出为 PDF"
3. **提供语雀 cookie**：调 `/api/docs/findOne` 拿到 lake blocks 后转 PDF（涉及登录态，不方便传递）
4. **浏览器自动化工具**（需要 CDP/Playwright）：模拟浏览器加载页面后抓取渲染后的 DOM

## 代码示例（目录解析部分）

```python
import requests, re, json, urllib.parse

# 获取页面
r = requests.get(f"https://www.yuque.com/{user}/{book}/{slug}",
    headers={"User-Agent": "Mozilla/5.0"})
m = re.search(r'window\.appData\s*=\s*JSON\.parse\(decodeURIComponent\("([^"]+)"\)\)', r.text)
data = json.loads(urllib.parse.unquote(m.group(1)))

# 提取目录
toc = data['book']['toc']
docs = [t for t in toc if t.get('type') == 'DOC' and t.get('url')]

# book_id 从任意 doc 获取
book_id = data['doc']['book_id']  # 用于后续 API 调用（需鉴权）
```

## 环境限制

- Windows 上无 Playwright/Puppeteer
- `weasyprint` 在 Windows 上缺 Pango 库
- `wkhtmltopdf` 未安装

---
*来源：2026-07-13 ARM-ERP 手册转 PDF 任务*
