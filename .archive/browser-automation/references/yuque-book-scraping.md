# 语雀文档/手册批量抓取指南

> 2026-07-13 整理自语雀 `arm-erp` 手册抓取实践（v1: curl+appData 成功拿 toc，但正文为空 → 原因见"坑"）

---

## 数据入口（确认有效）

语雀是 SPA，但 `curl` 能抓到完整初始 HTML，内含嵌 JSON：

```html
<script>
  window.appData = JSON.parse(decodeURIComponent("..."));
</script>
```

```python
import re, json, urllib.parse

m = re.search(
    r'window\.appData\s*=\s*JSON\.parse\(decodeURIComponent\("([^"]+)"\)\)',
    html
)
data = json.loads(urllib.parse.unquote(m.group(1)))
```

加 `User-Agent: Mozilla/5.0` 即可，公开手册无需登录。

---

## appData 关键字段

| 字段 | 内容 |
|------|------|
| `book.toc` | 完整目录（list，186~247 项），每项含 `type`(DOC/TITLE)、`title`、`slug`/`url`、`level`、`uuid`、`doc_id` |
| `book.id` | book_id（数字，如 `28073160`） |
| `book.slug` | 手册 slug（如 `arm-erp`） |
| `doc.title` / `doc.slug` / `doc.id` | 当前文档信息 |
| `doc.body_asl` | ⚠️ **lake 格式下通常为 "" 空字符串**（见下方坑） |

---

## 🔴 坑 1：`doc.body_asl` 为空（lake 格式）

语雀用 lake 编辑器（`format='lake'`），正文以 lake block chunks 存储在服务端，**不在页面 HTML 中**。`doc.body_asl` 抓下来是空字符串。

### 正文加载机制

1. **SSR 预加载**：`window.g_prefetch.fetchReadDocData` — 服务端先调一次 API，结果嵌入 HTML（但只存 doc 元数据，不含 blocks）
2. **CSR 补加载**：客户端 JS 调 `p.J.docs.findOne({id: slug, book_id: id, mode:'read', ...})` → 发 `/api/docs/findOne?id=slug&book_id=28073160&mode=read`

### 取正文的可行路径

| 路径 | 状态 | 说明 |
|------|------|------|
| `/api/docs/findOne` | 401 | 公开手册也需鉴权（需带 session cookie） |
| `convertContent` API | 待验证 | common.js 中存在 `convertContent` 函数 |
| **浏览器渲染后 DOM 提取** | ✅ 推荐 | 真实浏览器打开页面 → CDP 读已渲染正文 innerText |
| 从 `fetchReadDocData` 预加载 JSON 取 blocks | 待研究 | 需看 common.js 数据结构 |

### 推荐方案

1. 用 curl 抓取 HTML → 从 `window.appData` 提取目录（toc）
2. 用浏览器（Camofox/Local Chrome）逐篇打开页面 → 用 JS `document.querySelector('.readable-content')` 或类似选择器取渲染后正文
3. 合并转 PDF

---

## 🔴 坑 2：`/tmp/` 在 MSYS/Python 间不互通

MSYS 的 `/tmp/` 是虚拟路径，Python（Windows 原生）无法访问。
**修复**：所有工作文件放 workspace（`/c/Users/.../workspace/`）或 `/c/` 路径。

---

## 🔴 坑 3：`web_extract` 抓语雀返回空

语雀是 SPA，`web_extract` 依赖静态 HTML。
**修复**：用 curl 抓 HTML → 解析 `window.appData`。

---

## 失败模式

| 场景 | 原因 | 修复 |
|------|------|------|
| `web_extract` 返回空 | SPA 需 JS 渲染 | curl + appData JSON 提取 |
| API `/api/v2/repos/.../docs` 401 | 需鉴权 | 用浏览器渲染或直接访问 URL（加 UA） |
| `books/book_list/{id}` 404 | book_list 端点已废弃 | 用首页 appData 中的 toc |
| `doc.body_asl` 为空 | lake 格式 | 改用浏览器渲染 + DOM 提取正文 |

---

## 批量抓取步骤

1. **抓首页** → 解析 `book.toc` 拿所有 `type=='DOC'` 且 `url` 非空的文档列表
2. **目录提取**：用 curl 解析 appData 即可（无需登录）
3. **正文提取**：用浏览器 CDP 逐篇打开 → JS 提取已渲染正文
4. 合并生成 PDF/HTML

**防限流**：每篇间隔 0.8~1.5 秒

---

## PDF 生成备选方案（Windows）

| 方案 | 状态 | 说明 |
|------|------|------|
| **WeasyPrint** | ❌ Windows 缺 `libgobject-2.0-0` (Pango) | 需 Win32 build 或 Cygwin |
| **fpdf2** | ✅ 纯 Python，无需外部依赖 | 需注册中文字体 |
| **fpdf** | ✅ 同上 | 中文支持有限 |

**推荐路径**：
```
markdown → fpdf2（注册 C:/Windows/Fonts/msyh.ttc）→ PDF
```

```python
pdf.add_font('CN', '', 'C:/Windows/Fonts/msyh.ttc', uni=True)
```

---

## 参考

- 语雀 `fetchReadDocData` 定义：`gw.alipayobjects.com/os/chair-script/skylark/common.d114c29e.js`
- fpdf2 中文字体注册：https://pyfpdf.github.io/fpdf2/
