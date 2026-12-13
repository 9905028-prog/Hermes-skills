---
name: gif-search
description: "Search/download GIFs from Tenor via curl + jq. 触发词：gif search, tenor gif, find gif, reaction gif"
---

# GIF Search (Tenor API)

> **v1.2.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

Search and download GIFs directly via the Tenor API using curl. No extra tools needed.

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 搜索前 | 确认 `TENOR_API_KEY` 已设置 |
| **CHECKPOINT-2** | 搜索前 | 确认查询已URL编码 |
| **CHECKPOINT-3** | 下载前 | 确认URL有效 |
| **STOP** | API限流 | 等待后重试 |

---

## 设置

### 添加API Key

```bash
# 添加到 ~/.hermes/.env
TENOR_API_KEY=your_key_here
```

获取免费API Key：https://developers.google.com/tenor/guides/quickstart

### 验证设置

```bash
echo $TENOR_API_KEY
# 应显示API key
```

---

## Prerequisites

- `curl` 和 `jq`（macOS/Linux标准工具）
- `TENOR_API_KEY` 环境变量

---

## 搜索GIF

```bash
# 搜索并获取GIF URL
curl -s "https://tenor.googleapis.com/v2/search?q=thumbs+up&limit=5&key=${TENOR_API_KEY}" | jq -r '.results[].media_formats.gif.url'

# 获取小尺寸/预览版本
curl -s "https://tenor.googleapis.com/v2/search?q=nice+work&limit=3&key=${TENOR_API_KEY}" | jq -r '.results[].media_formats.tinygif.url'
```

---

## 下载GIF

```bash
# 搜索并下载第一条结果
URL=$(curl -s "https://tenor.googleapis.com/v2/search?q=celebration&limit=1&key=${TENOR_API_KEY}" | jq -r '.results[0].media_formats.gif.url')
curl -sL "$URL" -o celebration.gif
```

---

## 获取完整元数据

```bash
curl -s "https://tenor.googleapis.com/v2/search?q=cat&limit=3&key=${TENOR_API_KEY}" | jq '.results[] | {title: .title, url: .media_formats.gif.url, preview: .media_formats.tinygif.url, dimensions: .media_formats.gif.dims}'
```

---

## API参数

| 参数 | 说明 |
|------|------|
| `q` | 搜索查询（空格用 `+` URL编码） |
| `limit` | 最大结果数（1-50，默认20） |
| `key` | API Key（来自 `$TENOR_API_KEY`） |
| `media_filter` | 过滤格式：`gif`, `tinygif`, `mp4`, `tinymp4`, `webm` |
| `contentfilter` | 安全级别：`off`, `low`, `medium`, `high` |
| `locale` | 语言：`en_US`, `es`, `fr` 等 |

---

## 可用媒体格式

| 格式 | 用途 |
|------|------|
| `gif` | 全质量GIF |
| `tinygif` | 小预览GIF |
| `mp4` | 视频版本（更小） |
| `tinymp4` | 小预览视频 |
| `webm` | WebM视频 |
| `nanogif` | 微缩略图 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **API Key未设置** | 403 Forbidden | 设置 `TENOR_API_KEY` |
| **查询未编码** | 400 Bad Request | URL编码空格为 `+` |
| **API限流** | 429 Too Many Requests | 等待后重试 |
| **无结果** | 空数组 | 尝试更宽泛的查询 |
| **下载失败** | 404/连接错误 | 检查URL有效性 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不设置API Key** | 403错误 | 先设置 `TENOR_API_KEY` |
| **不URL编码查询** | 400错误 | 空格用 `+` 编码 |
| **频繁请求** | 限流 | 添加延迟或批量查询 |
| **下载大文件不检查** | 磁盘空间不足 | 先用 `tinygif` 预览 |

### 注意事项

- ❌ 查询中的空格必须用 `+` 编码
- ❌ 特殊字符需用 `%XX` 编码
- ❌ 聊天中发送用 `tinygif` 更轻量

---

## 验证清单

- [ ] `TENOR_API_KEY` 已设置
- [ ] 查询已URL编码
- [ ] 搜索结果非空
- [ ] GIF URL有效

---

## 使用示例

### 在聊天中发送GIF

```markdown
![celebration](https://media.tenor.com/xxx/tinygif.gif)
```

### 搜索反应GIF

```bash
curl -s "https://tenor.googleapis.com/v2/search?q=thumbs+up+reaction&limit=3&contentfilter=high&key=${TENOR_API_KEY}" | jq -r '.results[0].media_formats.tinygif.url'
```

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.1.0 | - | 添加媒体格式说明 |
| 1.0.0 | - | 初始版本 |