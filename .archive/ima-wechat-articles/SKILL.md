---
name: ima-wechat-articles
description: "Use when 采集微信文章入 IMA 知识库，或救援 IMA 失效链接（URL 导入不可靠，走正文笔记）。"
version: "1.0.3"
author: Hermes Agent
license: MIT
tags: [ima, wechat, knowledge-base, tencent, sogou, cron]
related_skills: [ima, ima-integration, wechat-article-collector, devops/cron-job-patterns]
---

# 微信文章入 IMA：正文自包含通路

## When to Use

- 采集微信公众号文章要存进 IMA 知识库（每日/批量）
- IMA 里微信文章"链接已过期"、title=整段 URL、正文不可读，需救援重灌
- IMA 写库返回 222001/220030，需判定库是否被删

## 核心认知（先读这条再动手）

**import_urls 对微信文章已不可靠**，原因是三层断裂叠加：

1. 搜狗跳转**签名短链**（`?src=11&timestamp=&signature=`）几小时过期——入库即坏条目（"链接已过期"）
2. IMA 的 URL 爬虫只认 canonical **短链** `/s/<id>`；拼出来的永久长链 bizmid（`s?__biz=&mid=&idx=`）实测导入 5 分钟后条目 title 仍是整段 URL、正文不可读（进验证墙）
3. 微信文章页已移除 `og:url`/canonical、不再暴露 `window.__biz`——**短链拿不到了**

"永不过期的链接"和"IMA 能解析的链接"是两样东西，两头堵。出路：**不靠 IMA 爬链接，把采集时抓下来的正文直接存成 IMA 笔记**，条目自包含，链接死不死无所谓。

## 通路（实测全绿）

```
采集时抓正文（#js_content innerText，限 8000 字）
  → openapi/note/v1/import_doc {content_format:1, content: markdown}
      （markdown = # 标题 + 来源 bizmid 长链 + 公众号 + 日期 + 全文）→ note_id
  → openapi/wiki/v1/add_knowledge {media_type:11, knowledge_base_id, title, note_info:{content_id: note_id}}
      → media_id，条目自带全文
```

- `__biz` 用**页面 HTML 正则**提取（`var biz=` / `__biz"':` 模式），不要读 `window.*`——已被微信移除，旧代码读 window 是拿不到值的根因
- 本地现成脚本：`~/.hermes/scripts/cron_upload_ima.py`（现行采集→上传器，断点续传去重，读 `~/.hermes/cron/hermes-articles/multi_source_recent.json`）、`~/.hermes/scripts/ima_reimport_notes.py`（存量断点续跑救援，state 文件记已入库标题）
- ~~`cron_sogou_hermes.py`~~ 已废弃（搜狗通道弃用 2026-09-27），勿再使用
- IMA 调用姿势：`node ~/.hermes/skills/ima/ima_api.cjs <endpoint> <json_payload> <json_creds>`，凭证从 `~/.hermes/.env` 读 IMA_OPENAPI_CLIENTID/APIKEY（详见 ima / ima-integration 技能）

## 写前探针（防批量白跑）

批量挂库前先探针一条：import_doc + add_knowledge。探针 code:222001 = **知识库已被删除**，停——OpenAPI 无 create_knowledge_base 端点，只能请用户在 IMA 客户端重建后给新 ID。探针成功（media_id 返回）可删可留。

⚠️ `get_knowledge_base` 读侧 code:0 **不代表可写**：库删除后元数据接口仍返回 code:0，必须写侧探针定。

## IMA API 参数陷阱（实测踩错多次）

| 端点 | 陷阱 | 正确姿势 |
|---|---|---|
| get_knowledge_list | 传 offset → code 51 | `cursor`（首次空串）+ `limit` **都必填**，`limit` 上限 50（超限报 code 51）；返回条目字段是 `knowledge_list`（不是 `info_list`/`list`），逐页 `next_cursor` 翻页、按 `media_id` 去重；空列表是正常（库内没条目），别当库没了 |
| get_knowledge_base | 传 knowledge_base_id → code 51 | 参数是 `ids` **数组** |
| search_knowledge_base | 传 keyword → code 51 易误读"库被删" | 参数名是 `query` + cursor + limit |
| get_media_info | 对已删库/坏条目返回 220030 | 只能去客户端查，API 救不了 |

先查参数名再下"库没了"的结论。

## 搜狗采集注意（已废弃 2026-09-27，仅供历史参考）

- **搜狗通道已于 2026-09-27 全面弃用**：反爬 CDP 拦截（weixin.sogou.com/link 隔日跳 antispider 5579 字节验证码页）+ CDP 9222 端口常不起 + 存量 sogou_recent.json 的 href 全是死链。相关存量文件（sogou_recent.json / sogou_recent_dedup.json / ima_reimport_pending.json）已归档到 `~/.hermes/cron/hermes-articles/archive-sogou-20260927/`，pending 里 2 篇（"hermes-agent:让智能体自己长出技能" / "v0.21.3 又发了一波大更新"）经 get_knowledge_list 翻页核实**标题已在 KB**，属僵尸条目，无需补灌。
- **现行采集主路**：cron agent 自带 web_search（Tavily，用量耗尽自动降级 keyless/exa）+ web_extract 提正文（两条路 2026-09-27 实测可用）；低于阈值时补搜 `site:mp.weixin.qq.com` 备路；上传走 `python3 ~/.hermes/scripts/cron_upload_ima.py`（断点续传去重）。⚠️ 注意：web_search 会自动降级，**web_extract 不降级**——Tavily 额度耗尽（HTTP 432）时提取直接失败，须直连目标页解析（见「正文提取层」）
- 以下搜狗细节仅作存档：搜狗"发现文章"能力历史上一度稳定（10 篇里 9 篇能拿 biz/mid+全文）；反爬命中（`document.title=='微信公众平台'` 或无 #js_content）为会话态限频；关键词搜索走 weixin.sogou.com「文章+最新」。

## 存量救援数据源

现行：`~/.hermes/cron/hermes-articles/multi_source_recent.json`（web_search/web_extract 采集产物，含 full_content）+ `upload_dedup_state.json`（已入库标题断点）。救援**不依赖 IMA 读库**（读侧参数/状态不可靠时照样救），只需重抓正文 + 建笔记挂库。跑完只回一条结果，不推清单（用户既定偏好）。

已归档：`archive-sogou-20260927/` 内的 sogou_recent.json（标题+搜狗直链+反爬标记）整体作废——href 隔日跳 antispider，仅存历史参考价值。

## 正文提取层（web_extract 不可用时）

- 症状：web_search 返回结果带 `rescued_from: tavily`（432 降级 keyless），但 web_extract 直接报 Tavily 432 错误——提取层没有降级通道
- 兜底：curl 直连目标页解析。JS 壳页（桌面版 HTML 里正文关键词 0 命中）换移动 UA 抓 m. 域：正文信号在 meta `og:title`/`og:description` 与 `<script type="application/ld+json">`（schema.org NewsArticle：headline/description/datePublished/author），正文本体取含正文的容器 div（如 `article-container`）内的中文文本块（长度 ≥40 字、按出现序去重拼接），条目标题从 `<h[1-6]>` 单独提取
- 本地 Python urllib 可能缺系统 CA（SSL CERTIFICATE_VERIFY_FAILED）：显式传 certifi context；无 certifi 时跳过校验仅作 last-resort 并注明原因
- 提取完的正文仍走 `cron_upload_ima.py` 同款 JSON 结构（articles[].full_content 带来源/作者/日期标注 + 提取局限说明），入库条目自包含

## 判定速查

- 症状"IMA 里微信文章链接已过期" → 查 url 字段：签名短链 = 历史坏数据；改走本通路重灌
- 症状"bizmid 长链导入后 title=整段 URL" → 预期行为（IMA 爬虫解析不了长链），不是 bug，换正文笔记
- 写库 222001 → 库没了，探针定，找用户要新 ID

## Cron 任务配置模式

**问题**：脚本存在但未接入 cron，导致采集任务静默失效。

**正确结构**：
```
1. 采集脚本：web_search（Tavily → keyless/exa 降级）+ web_extract 提全文
   → 输出 JSON 到 ~/.hermes/cron/hermes-articles/multi_source_recent.json
2. 上传脚本：cron_upload_ima.py 读 JSON → import_doc + add_knowledge
   → 写入 dedup_state.json 断点续传
3. Cron 任务：每日 13:15 触发，prompt 调用两个脚本，结果只推一条消息
```

**关键字段**：
- `schedule.expr`: `"15 13 * * *"`（每日 13:15）
- `script`: 留空（纯 agent 任务，无需预跑脚本）
- `enabled_toolsets`: `["web", "file", "terminal"]`
- `deliver`: `"feishu"` 或 `"origin"`
- `model`: pin 到 `agnes-2.5-flash` + `provider: agnes`
- `timeout`: 1800（30 分钟，采集多篇文章需时）

**Prompt 模板**：
```
每日 Hermes 文章采集任务。

## 步骤
1. web_search 搜索近 30 天 Hermes Agent 相关文章（关键词："Hermes Agent 教程"、"Hermes Agent 技巧"、"Hermes Agent 配置"）
2. 对每篇文章 web_extract 提取全文（Tavily 432 时换 keyless/exa）
3. 过滤：仅保留 30 天内、非奢侈品营销号、正文 ≥500 字
4. 写入 ~/.hermes/cron/hermes-articles/multi_source_recent.json（格式：{"articles": [{title, url, date, full_content}], "date": "今日", "window_days": 30}）
5. 运行 python3 ~/.hermes/scripts/cron_upload_ima.py 上传
6. 只推一条总结消息：采集 N 篇，成功上传 M 篇，失败 K 篇

## 铁律
- 禁止分多条消息推送（防 iLink 限流）
- 禁止引导用户手动操作
- 正文不足 500 字的文章跳过（可能是摘要/标题党）
```

**验证方法**：
```bash
# 检查 cron 任务是否存在
cat ~/.hermes/cron/jobs.json | python3 -c "import json,sys; jobs=json.load(sys.stdin); [print(j['name'], j.get('enabled')) for j in jobs if 'ima' in j.get('name','').lower() or 'article' in j.get('name','').lower()]"

# 手动触发测试
hermes cron run <job_id>

# 检查输出文件
cat ~/.hermes/cron/hermes-articles/multi_source_recent.json | python3 -c "import json,sys; d=json.load(sys.stdin); print(f'{len(d.get(\"articles\",[]))} articles'); [print(f'  - {a[\"title\"][:40]}: {len(a.get(\"full_content\",\"\"))} chars') for a in d.get(\"articles\",[])[:5]]"
```

## References

- `references/cron-setup-checklist.md` — Cron 任务配置检查清单、验证步骤、常见问题速查

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收任务 | 确认采集目标、IMA 库有效性 |
| **CP-2** | 上传前 | 验证正文已抓取、title 非空 |
| **CP-3** | 上传后 | 核对 media_id 返回、记录断点状态 |
| **STOP** | IMA 库 222001 | 停，通知用户重建知识库 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 用 get_knowledge_list 判定库存在 | 写侧探针（import_doc）定，读侧 code:0 不可靠 |
| 直接批量导入不探一条 | 先探针一条，code:222001 则停 |
| 忽略 web_extract 无降级 | Tavily 432 时改 curl 直连 |
| 用搜狗 href 当永久链接 | 签名短链几小时过期，用正文笔记 |

## 验证清单

- [ ] IMA 库写侧探针成功（media_id 返回）
- [ ] 正文已抓取（full_content 非空）
- [ ] 断点状态文件已更新
- [ ] 推送仅一条总结消息

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.4 | 2026-10-11 | 补充检查点/失败模式/黑名单（每周技能维护） |
| 1.0.3 | 2026-10-09 | 新增 Cron 任务配置模式 |
| 1.0.2 | 2026-09-28 | 第三方站 JSON-LD 提取优化 |
| 1.0.1 | 2026-09-27 | 搜狗通道标记废弃，补现行主路 |
