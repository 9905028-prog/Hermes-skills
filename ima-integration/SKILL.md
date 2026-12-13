---
name: ima-integration
description: "IMA 知识库集成与去重。触发：ima 知识库、ima 上传、ima 去重、微信文章入库"
triggers: ["ima 知识库", "ima 上传", "ima 去重", "微信文章入库"]
do_not_use_for: "IMA 笔记 CRUD（notes 模块，走不同端点）、非 IMA 平台（Notion/Obsidian 走各自 skill）"
version: "1.2.3"
category: devops
tags: [ima, knowledge-base, wechat, dedup, tencent]
author: Hermes Agent
license: MIT
---

# IMA 知识库集成

通过 `ima_api.cjs` 调用 IMA OpenAPI，用于 cron 采集后的微信文章入库与去重。

> **引用文档懒加载**：本技能不再在前置加载 references。需要时用 `skill_view('ima-integration', 'references/<文件名>')` 按需读取。

## 关键约束（必读）

- **IMA knowledge-base 模块无删除接口**：`delete_knowledge_base` / `remove_knowledge_base` / `delete` 全部 404。存量重复只能手工在 IMA 桌面端批量删除，去重必须在源头拦截。
- **get_knowledge_content 返回空**：内容端点不可用。读正文的正确路径是从 `sogou_recent.json` 取标题→原始 URL 映射，再 web_extract 抓正文。
- **凭证路径**：从 `~/.hermes/.env` 读取 `IMA_OPENAPI_CLIENTID` 和 `IMA_OPENAPI_APIKEY`，不用 `~/.config/ima/creds.json`（该文件不存在）。
- **分页参数统一用 `limit`**（非 `page_size`）：`search_knowledge_base` 限制 1-20，`get_knowledge_list` 限制 1-50。

## 核心流程

```
多源采集（RSSHub/Tavily/用户提交）→ 去重 → import_urls 上传 IMA → 推送/归档
```

**数据源优先级**：
1. **用户提交链接**（最可靠，即时）
2. Tavily/Exa 搜索（索引滞后，仅作补充，接受旧文）
3. 多平台聚合（知乎/CSDN/博客园，时效性中等）
4. ~~RSSHub~~（**2026-10-16 已下线**，本地服务与脚本已删除，仅保留 140 篇历史结果；勿再作为数据源）

参考：`wechat-article-collector/references/rsshub-deployment.md`（本技能 `references/` 下无此文件，勿在本目录找；RSSHub 已下线，仅保留历史排查记录）

## Hermes Agent 专属新闻采集

从 GitHub API 和国内技术社区采集 Hermes Agent 相关内容。

### 采集源优先级

| 优先级 | 来源 | 稳定性 | 说明 |
|--------|------|--------|------|
| 1 | GitHub Releases API | ✅ 稳定 | 最新 release 信息 |
| 2 | GitHub Issues API | ✅ 稳定 | 活跃问题追踪 |
| 3 | SegmentFault 思否 | ✅ 稳定 | 中文技术文章 |
| 4 | 飞书官方 | ✅ 稳定 | 官方教程 |
| 5 | 菜鸟教程 | ✅ 稳定 | 安装配置指南 |
| 6 | 腾讯云开发者 | ✅ 稳定 | 实战避坑经验 |
| ❌ | CSDN | ❌ 不稳定 | 用户明确要求移除 |
| ❌ | 知乎专栏 | ❌ 403 | 强反爬机制 |
| ❌ | 博客园 | ❌ 失败 | 内容提取困难 |

### 采集脚本

```
~/.hermes/scripts/cron_collect_hermes_news.py      # GitHub 新闻采集
~/.hermes/scripts/cron_collect_hermes_cn_articles.py  # 国内文章采集（web_extract方式）
```

### 采集流程

```bash
# 1. 采集 GitHub 新闻
python3 ~/.hermes/scripts/cron_collect_hermes_news.py

# 2. 采集国内文章（使用 web_extract）
# 手动运行 web_extract 获取内容后，更新 JSON 文件
# 然后上传
python3 ~/.hermes/scripts/cron_upload_ima.py ~/.hermes/cron/hermes-articles/hermes_agent_cn_articles.json
```

## 去重前置检查（必须）

在 `upload_to_ima` 之前先调 `ima_dedup_check.py`：

```bash
python3 ~/.hermes/scripts/ima_dedup_check.py \
  ~/.hermes/cron/hermes-articles/sogou_recent.json
```

输出 `skip_existing: [...]` 即为已在库内的文章标题列表；调用方据此过滤待上传列表，避免重复入库。

去重比对用 `norm()` 函数（去空白+小写），不是精确字符串匹配——搜狗标题有时带副标题或空格差异。

## API 端点速查

| 端点 | 用途 | 关键字段 |
|------|------|---------|
| `openapi/wiki/v1/get_knowledge_list` | 拉全量条目（分页） | `knowledge_base_id`, `cursor`, `limit` |
| `openapi/wiki/v1/search_knowledge_base` | 按关键词搜索 | `knowledge_base_id`, `query`, `limit` |
| `openapi/wiki/v1/import_urls` | 批量导入微信文章 | `knowledge_base_id`, `folder_id`, `urls[]`（最多 10 条/次） |
| ~~`openapi/wiki/v1/delete_knowledge_base`~~ | ❌ 404，不存在 | — |
| ~~`openapi/wiki/v1/delete`~~ | ❌ 404，不存在 | — |

### ⚠️ folder_id 获取方法（重要）

**不要**直接使用 `knowledge_base_id` 作为 `folder_id`，这会报"文件夹不存在"错误。

正确做法：从 `get_knowledge_list` 响应中提取 `current_path[0].folder_id`：

```bash
node ima_api.cjs openapi/wiki/v1/get_knowledge_list '{"knowledge_base_id":"<KB_ID>","limit":1,"cursor":""}'
```

响应示例：
```json
{
  "code": 0,
  "data": {
    "current_path": [{"folder_id": "7511744272407770", "name": "hermes", ...}]
  }
}
```

使用 `current_path[0].folder_id` 作为 `folder_id` 参数。

### import_urls vs import_doc 对比

| 方式 | 图片处理 | 适用场景 |
|------|---------|---------|
| `import_urls` | ✅ IMA 原生抓取，保留所有图片 | 微信文章、网页URL |
| `import_doc` | ❌ 图片链接失效/为空 | 本地Markdown、无图片内容 |

**规则**：优先使用 `import_urls` 上传网页文章；仅当 URL 不可访问时才回退到 `import_doc`。

参考：`references/folder-structure.md`

## 已知坑点

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| 同一文章不同 sign 参数各自入库 | 搜狗链接每次签名不同 → media_id 不同 → import_urls 绕过客户端 URL 去重保护 | 上传前调 ima_dedup_check.py 做标题归一化比对 |
| 知识库 ID 混淆（多个旧 ID 并存） | 记录/脚本/prompt 里出现不止一个 KB ID | 用 `get_addable_knowledge_base_list` 验出唯一映射后钉死 |
| IMA 上传后看不到内容 | 索引延迟 5-10 分钟 | 等待后用 search_knowledge_base 验证 actual_count |
| 搜狗反爬弹回 | 裸 GET/curl 必被拦截 | 走 Chrome CDP 表单提交通道（真浏览器） |
| Tavily/公开索引滞后拿不到近 30 天新文 | 微信文章不在公开搜索引擎索引内 | **Tavily 索引严重滞后**：实测近30天内新文几乎搜不到（2026-10-14 实测仅1篇符合）。正确做法：① **用户手动提供链接**（最可靠）；② Docker 部署 RSSHub（Node.js 22 原生部署已验证可用，但微信路由受反爬限制返回 503）；③ 从知乎/博客园/SegmentFault 等平台聚合替代内容；④ 保持30天窗口接受部分旧文 |
| 国内网站反爬机制 | 知乎、博客园、CSDN 等有强反爬 | **web_extract 工具优先**：直接 urllib 抓取常返回 403 或无内容。改用 `web_extract` 工具获取内容后再上传。CSDN 采集不稳定，用户明确要求移除。稳定来源：SegmentFault 思否、飞书官方、菜鸟教程、优设网、腾讯云开发者社区 |
| **RSSHub Node.js 兼容性** | htmlparser2 10.x 导入 `entities/decode`，entities 4.x 导出路径为 `./lib/decode.js`（ESM 路径不匹配） | **此问题已在 Node.js 22 下解决**：RSSHub 最新代码已兼容。部署步骤：nvm install 22 → git init → pnpm build。微信路由 503 是反爬拦截，非兼容性问题。详见 wechat-article-collector/references/rsshub-deployment.md |
| get_knowledge_list 返回 0 | 根目录统计逻辑 bug | 改用 search_knowledge_base 验 total_count |
| **IMA 文章标题=URL，正文打不开** | 根因（2026-09-21 定位）：IMA 爬虫对**长链** `s?__biz=..&mid=..&idx=1` 解析失败（微信服务端进验证墙，无正文）。签名链 `s?src=11&timestamp&signature` 实际能拿到正文（js_content 存在）。坏条目是 IMA 内部"标题未解析"问题，URL 本身可访问。 | ① 采集脚本修成优先取 `og:url`（canonical 短链 /s/XXXX）；② 存量坏条目无 API 可删，等下次建新库自动清 |
| **文件夹不存在错误** | 直接使用 `knowledge_base_id` 作为 `folder_id` 参数 | 必须从 `get_knowledge_list` 的 `current_path[0].folder_id` 获取正确的文件夹 ID |
| **微信文章图片失效** | 使用 `import_doc` 创建笔记时，微信CDN图片链接有时效性会失效 | 优先使用 `import_urls` API，让 IMA 原生抓取原文保留图片 |

## 微信文章 URL 格式速查

| 格式 | 示例 | IMA 能否解析 | 说明 |
|------|------|------------|------|
| Canonical 短链 | `https://mp.weixin.qq.com/s/j-RxOoDJhnyWkArhnzCfXw` | ✅ 能 | og:url 就是这种 |
| 签名链 | `https://mp.weixin.qq.com/s?src=11&timestamp=...` | ✅ 能拿到正文（标题偶发未解析） | 搜狗跳转最终 URL，有效期数小时 |
| 长链 | `https://mp.weixin.qq.com/s?__biz=...&mid=...&idx=1` | ❌ 不能（验证墙） | 微信服务端拒绝访问，必须换短链 |

## 参考

- `scripts/ima_dedup_check.py` — 上传前标题去重脚本（本技能 `scripts/` 下，已确认存在），输出 {kept, skip_existing, skipped_titles}
- `references/api-endpoints.md` — IMA OpenAPI wiki/v1 端点清单与响应结构
- `references/folder-structure.md` — folder_id 获取方法与配置说明
- `references/hermes-agent-news-collection.md` — Hermes Agent 新闻采集工作流
- `~/.hermes/scripts/cron_sogou_hermes.py` — 主采集脚本（已集成 ima_dedup_check.py 调用，在 scripts 目录，不在本技能目录）
- `~/.hermes/scripts/cron_upload_ima.py` — 上传脚本（v2 已支持 import_urls，同上不在本技能目录）

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收任务 | 确认需求明确、环境就绪 |
| **CP-2** | 执行前 | 验证前置条件、检查依赖 |
| **CP-3** | 完成后 | 验证输出、记录结果 |
| **STOP** | 遇到阻碍 | 暂停并通知用户，不强行继续 |

## 🔴 失败模式

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 依赖缺失 | `command not found` / `ModuleNotFoundError` | 检查依赖，改用替代方案或提示用户 |
| 网络/超时 | `timeout` / `connection refused` | 设显式 timeout，加 try/except，提供降级路径 |
| 路径不存在 | `FileNotFoundError` | 先确认路径再读取，不依赖模糊假设 |
| 输出截断 | `truncated` / 结果不完整 | 检查长度上限，分页或分批处理 |
| 文件夹不存在 | `import_urls` 返回"文件夹不存在" | 用 `get_knowledge_list` 查询正确的 `folder_id` |
| 图片失效 | `import_doc` 上传图片后显示空白 | 改用 `import_urls` API 原生抓取 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 假设环境已配置 | 先验证依赖和凭证 |
| 静默吞掉错误 | 显式报告失败并给修复方案 |
| 依赖单一路径 | 提供降级/备用路径 |
| 一次性输出大文件 | 分批处理，先小后大 |
| 直接使用 `knowledge_base_id` 作为 `folder_id` | 从 `current_path[0].folder_id` 获取 |
| 使用 `import_doc` 上传微信文章 | 优先使用 `import_urls` 保留图片 |

## 验证清单

- [ ] 前置依赖已验证
- [ ] 关键参数已确认（KB_ID、folder_id）
- [ ] 错误处理已覆盖
- [ ] 输出已验证可用
- [ ] 图片链接正常显示（如使用 import_urls）

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.3 | 2026-10-25 | **断链与过期修正（每周维护 probe）**：① `references/rsshub-deployment.md` 在本技能 `references/` 下不存在，改指 `wechat-article-collector/references/rsshub-deployment.md`；② RSSHub 标注为 2026-10-16 已下线，移出数据源优先级；③ 参考清单补齐 `cron_sogou_hermes.py` / `cron_upload_ima.py` 的真实路径（`~/.hermes/scripts/`，不在本技能目录）；④ frontmatter version 由 1.2.0 对齐 1.2.3（历史已含 1.2.1） |
| 1.2.1 | 2026-10-14 | **多源新闻采集集成**：新增 Hermes Agent 专属新闻采集工作流（GitHub Releases/Issues + 官方文档）。脚本：`~/.hermes/scripts/cron_collect_hermes_news.py`，结果：`~/.hermes/cron/hermes-articles/hermes_agent_news.json`。RSSHub 微信路由 503 确认为反爬限制，非 Node.js 兼容性问题。|
| 1.0.1 | 2026-09-27 | 补充检查点/失败模式/黑名单/验证清单/版本历史（cron 每周技能维护批量修复） |
