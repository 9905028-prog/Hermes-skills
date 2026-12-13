---
name: cloud-share-download
description: "Download files from cloud storage shares (Quark, etc.) handling pwd_id and stoken. Use for cloud downloads. Triggers: 'quark', 'quark download', 'cloud share', '网盘下载'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: devops
tags: [cloud-storage, quark, download, file-transfer, automation]
related_skills: [search]
---

# Cloud Share Download

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 下载前 | 从URL提取share_id和fid |
| **CHECKPOINT-2** | 访问前 | 尝试无密码访问 |
| **CHECKPOINT-3** | 需要密码时 | 获取stoken |
| **STOP** | 分享已过期 | 确认share_id正确 |

---

## 触发条件

当需要从夸克网盘、百度网盘等云存储分享链接下载文件时，尤其是遇到需要密码或安全令牌（pwd_id, stoken）的情况。

---

## 操作步骤

### 1. 获取分享链接参数

从分享URL中提取：

- `share_id`：如 `https://pan.quark.cn/s/2868ae03f647` 中的 `2868ae03f647`
- `fid`（如URL包含 `#/share/docpdf/...` 后半部分）

### 2. 尝试无密码访问

```bash
curl -s "https://drive-pc.quark.cn/1/clouddrive/share/sharepage/detail?share_id=<share_id>&fid=<fid>"
```

如果返回 `{"message":"Bad Parameter: [guest missing pwd_id or stoken]"}`，则需要密码或令牌。

### 3. 获取安全令牌（若需要）

```bash
curl -X POST "https://drive-pc.quark.cn/1/clouddrive/share/sharepage/token" \
  -H "Content-Type: application/json" \
  -d '{"share_id":"<share_id>","pwd_id":"<password_if_any>"}'
```

如果分享无密码，`pwd_id` 留空字符串。

响应中得到 `stoken`。

### 4. 使用令牌获取文件详情

```bash
curl -s "https://drive-pc.quark.cn/1/clouddrive/share/sharepage/detail?share_id=<share_id>&fid=<fid>&stoken=<stoken>"
```

### 5. 解析文件信息并下载

从返回的JSON中获取下载URL（通常在 `data.list[0].download_url`）。

直接下载该URL得到文件。

### 6. 夸克网盘文档预览页

有时需先调用 `save_task_id` 等步骤。

---

## 常见陷阱

| 陷阱 | 说明 | 应对 |
|------|------|------|
| **缺少pwd_id或stoken** | 确保请求中带上正确参数 | 按步骤获取 |
| **User-Agent和Referer防盗链** | 部分接口检查Referer为 `https://pan.quark.cn/` | 带上合适的UA和Referer |
| **Cookie有效性** | 某些端点需要ctoken | 先请求首页获取cookie |
| **分享已过期或被删除** | 返回 `{"message":"分享不存在"}` | 检查share_id是否正确 |

---

## 验证步骤

- 下载后检查文件大小和类型是否符合预期
- 对于PDF，可前几页内容确认是否为正确文档

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **share_id提取错误** | 404/分享不存在 | 重新检查URL格式 |
| **缺少stoken** | "missing pwd_id or stoken" | 按步骤获取stoken |
| **防盗链拦截** | 403 Forbidden | 带上UA和Referer |
| **Cookie失效** | 认证失败 | 重新获取cookie |
| **分享过期** | "分享不存在" | 确认分享仍有效 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不提取正确参数** | 请求失败 | 仔细解析URL |
| **忽略防盗链** | 403错误 | 带上UA和Referer |
| **不处理stoken缺失** | 无法访问 | 按步骤获取stoken |

---

## 验证清单

- [ ] share_id和fid提取正确
- [ ] 尝试无密码访问
- [ ] 需要时获取stoken
- [ ] 带上UA和Referer
- [ ] 下载后验证文件

---

## 参考资源

- `references/quark-api-details.md` — 夸克网盘分享API详细说明
- `references/cloud-share-patterns.md` — 云存储分享模式

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
