---
name: wechat-article-collector
description: "微信公众号文章采集与过滤专家，擅长日期验证和奢侈品过滤。Triggers: wechat, 微信文章, 公众号采集"
version: "1.7.0"
category: devops
tags: [wechat, article, collection, filtering]
author: Hermes Agent
license: MIT
---

# 微信公众号文章采集技能

专精于采集特定主题的微信公众号文章，具备智能日期验证和内容过滤能力。

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 搜索配置验证 | API key 缺失 → 停止并报告 |
| Phase 2 | 文章提取 | 提取失败率 > 50% → 调整策略 |
| Phase 3 | 上传验证 | IMA 上传失败 → 重试或降级 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| **Tavily 搜索结果标题带日期但 create_time 不是今天** | 搜到多篇 2026-09/2026年9月 文章，实际 create_time 全在 4-5 月 | **Tavily/Bing 等搜索引擎的日期标签（"最新"、"2026年9月"）不可信**——索引滞后可能导致搜索引擎用旧标题冒充新内容。永远用 `create_time` 字段做最终仲裁，不信任搜索引擎返回的日期片段 |
| **Tavily 对微信文章索引严重滞后** | 搜索近30天内文章，实际返回的多为4-6个月前旧文；近5天新文几乎搜不到 | **微信公众号文章不在公开搜索引擎索引内**。正确做法：① 用户手动提供链接（最可靠）；② 部署私有 RSSHub + 公众号 RSS 源；③ 保持30天窗口接受部分旧文。放弃"通过 Tavily 找近5天新文"的期望 |
| **RSSHub 微信路由 503 误判** | 请求微信接口返回 "No headers based on this input can be generaged" | **这是微信反爬虫拦截，非 Node.js 版本问题**。RSSHub Node.js 22 部署本身成功，首页和 `/wechat/announce` 正常；但微信公众号详细路由（`/wechat/mp/homepage/:biz/:hid`）因微信 POST 请求被拒返回 503。短期方案：用户手动提交链接；长期方案：配置代理或 puppeteer 模式。替代方案：使用多源新闻采集脚本从知乎热榜、IT之家、36氪等源聚合内容 |
| 30天窗口内采集 0 篇 | 脚本全部候选被 create_time 判旧，窗口内 0 保留 | **0 篇 ≠ 没有新文章**——微信近期文章只存在于「搜一搜·文章·最新」，Tavily/Bing/百度公开索引滞后。正确做法：切到**搜狗微信通道**或**人工提供源链接**。仅当搜狗也触发验证码时，才向用户要目标公众号名单或手动 URL，不自作主张放宽窗口 |
| **公众号专辑 API 只返回部分文章** | 浏览器显示 14 篇但 API 只返回 10 篇（`continue_flag=1`） | **album API 有分页限制，单次调用默认返回前 N 篇（通常 10 篇）**。解法：① 先用 API 拿第一批；② 用 web_search + site:mp.weixin.qq.com 搜索缺失文章标题；③ 合并后批量上传。验证清单须检查实际提取数与浏览器显示数一致 |
| **ima 文章图片失效** | 上传后图片显示为空或红叉（`![]()` 或过期 CDN 链接） | **微信公众号文章中的图片链接有时效性，部分需要 Referer 验证**：上传前必须清理无效图片引用。清理规则：① 移除空引用 `![]()`；② 移除微信 CDN 图片（`mmbiz.qpic.cn`）；③ 保留正文中其他有效图片。验证方法：`remaining = re.findall(r'!\[[^\]]*\]\([^)]*\)', content)`，理想情况剩余引用为 0 |
| **搜狗/微信全面反爬拦截** | CDP 和 Playwright 访问均返回 `antispider` 页面或「微信公众平台」空白页 | **2026-09-27 起搜狗微信搜索对自动化访问全面封禁**：CDP、Playwright headless、直接 HTTP 均被拦截。此时采集脚本应标记 `sogou_blocked`，保留搜狗原始链接但正文已丢失。解决方案：① 用户手动提供文章源链接（从微信 App 或浏览器复制）；② 改用 RSS/公众号后台 API 等其他数据源。脚本已内置反爬检测，检测到 `blocked` 字段时自动跳过上传 |
| 反爬拦截（早期） | 返回 0 结果 | 更换关键词或引擎 |
| 文章无日期 | 无法验证时效 | 爬取 mp.weixin.qq.com 页面 HTML，正则提取 `create_time: 'YYYY-MM-DD HH:MM'` 字段（页面发布时间栏的唯一权威数据源）；该字段缺失才用标题日期兜底，仍无则直接过滤（不保守保留） |
| Tavily extract 失败 | 返回空内容 | **直接爬取微信页面**作为首选方法，Tavily仅作备用（微信反爬导致Tavily通常返回空）|
| IMA 上传失败 | 接口报错 | 重试 3 次，记录日志 |
| **add_knowledge 返回 222001 知识库已删除** | 全部条目挂库失败，但 `get_knowledge_base` 仍读得出库名（残留元信息） | KB 在 IMA 侧被删；OpenAPI 无新建库端点，重建只能客户端操作。**禁止**用 `get_knowledge_list` 判死活（已删库/参数错都返回空列表，误导）。判活：① `get_addable_knowledge_base_list`（参数 `query`）拿全部可写库；② 直测一行 `add_knowledge` 写探针（media_type=11 + 现存 note_id）。拿到活库后同步改 cron_sogou_hermes.py 与补灌脚本 KB_ID，防 cron 继续写死库 |
| **IMA URL 爬虫解析不了 biz/mid 长链** | import_urls 灌 `s?__biz=&mid=&idx=` 后条目 title 仍存整段 URL、正文打不开 | 长链永不过期但 IMA 爬虫进验证墙 → 根治：导入前本地 CDP 抓正文，走 `import_doc`（markdown 建笔记，响应 data.note_id）+ `add_knowledge(media_type=11)` 挂库，条目自包含，源链接过期无所谓 |
| **搜狗夜间/限频反爬**（页面 title=微信公众平台 或 js_content 缺失） | CDP 导航后 EXTRACT 返回 blocked=true | 旧采集留下的搜狗 href 带旧 token，隔日访问必撞"微信公众平台"验证墙（不是纯限频，退避重试无效）。**解法：按文章标题回搜狗重搜拿新鲜 href**（标题→新搜索结果→新 href→正文全通，实测夜间也可用）；全标题太长常 0 条，回退关键词序列：全标题→前 22 字符截断→版本号特征词（如 `v0.21.3 修复远程会话过期`）。仍 blocked 才记 pending 清单不落空笔记 |
| **补灌存量坏条目**（库里条目已链接失效/库被重建，本地有标题+旧 href 的 JSON） | 用户要求"手动写入"存量文章 | 数据源用本地采集 JSON（标题+href 齐全，正文需重抓），通路=标题重搜拿新 href→CDP 抓正文→`import_doc` 建笔记→`add_knowledge(media_type=11)` 挂库；脚本带断点续跑 state 文件 + pending 清单，防重跑重复灌；挂库前先对目标库跑一行写探针确认活库（222001=死库，见上节） |
| 关键词混淆 | 返回奢侈品内容 | 添加过滤词：爱马仕/铂金包/Birkin |
| web_search 不可用 | 工具缺失 | 使用 Tavily API 替代 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 用 curl/requests 直连搜狗微信搜索 | 直连必被反爬（302 回首页/验证码）；2026-09-27 起 CDP 和 Playwright 也被封禁，改用人工提供链接或其他数据源 |
| 不验证文章日期 | 提取日期，过滤超出时效窗口（默认30天，TIME_WINDOW_DAYS 常量）的旧文 |
| 用正文里随便抓到的日期判断新旧 | 只认页面 `create_time` 字段（即作者名下方"YYYY年M月D日 HH:MM"发布时间栏）；正文引用的历史日期不算发布日 |
| 一次性上传全部文章 | 分批上传，每批 ≤10 URL |
| 忽略奢侈品混淆 | 添加关键词过滤 |
| 硬编码 API key | 从 .env 文件读取 |
| 让 cron 任务子 agent 自由发挥改脚本 | cron prompt 必须钉死关键常量（如 IMA 知识库 KB_ID，写明库名+ID 并加"禁止修改"条款），任务跑完后 grep 脚本确认常量未变——子 agent 会"顺手"把 KB_ID 改成 prompt 里的旧值 |
| 假设 KB_ID 永久有效 | IMA 知识库可能被删除，上传前用 `get_addable_knowledge_base_list` + 一行 `add_knowledge` 写探针验证可写（`get_knowledge_list` 判不出死活：已删库/参数错都返回空列表）|

## 验证清单

- [ ] Tavily API key 已配置
- [ ] 搜索关键词包含时效性词
- [ ] 文章日期已验证（create_time 提取成功；提取失败的文章被过滤而非保留）
- [ ] 奢侈品内容已过滤
- [ ] IMA 上传成功
- [ ] KB_ID 已验证（上传前调用 get_knowledge_list 确认库存在）

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.9.1 | 2026-10-14 | **RSSHub header-generator 补丁完整记录**：Node.js 22 下 header-generator v2.1.x 无法生成 Chrome 预设，已修补 lib/utils/header-generator.ts 实现三层容错（标准 preset → iOS preset + 手动 Chrome UA 替换 → 完整手动构造）。关键修复点：① header-generator 内部依赖的 entities 库 withCodePoint 与 Node 22 不兼容 → 已降级 entities@5；② 生产模式只加载压缩版路由（dist/），需 cp assets/build/routes.js dist/routes-*.mjs 后才能使用完整路由集。微信路由 /wechat/mp/homepage/:biz 返回 503 是微信反爬（POST 请求被拒），非兼容性问题。|
| 1.8.1 | 2026-10-14 | **生产模式路由加载 bug 修复**：发现 RSSHub production 模式只加载压缩版路由文件（134命名空间），完整路由在 assets/build/routes.js（2072命名空间）。解决方案：构建后执行 `cp assets/build/routes.js dist/routes-DundY43n.mjs`，并在启动脚本中添加自动复制逻辑。微信路由 503 根因确认为反爬虫而非 Node 版本问题。|
| 1.8.0 | 2026-10-14 | **RSSHub 部署修正**：Node.js 22 原生部署实际可用（nvm + git init + pnpm build），微信路由 503 根因是反爬虫而非 Node 版本不兼容；补充 nvm 安装（国内镜像）、git 初始化、npmrc 冲突等故障排查项。旧版本误判为"Node.js 22/26 均不兼容"已纠正。|
| 1.7.3 | 2026-10-09 | **新增图片清理流程**：微信公众号文章图片（mmbiz.qpic.cn）有时效性，部分需 Referer 验证，上传 IMA 前必须清理空引用和失效 CDN 链接。清理规则已固化为参考文档 references/image-handling.md |
| 1.7.1 | 2026-09-27 | **根因纠正 + 正文笔记通路 + KB 判活**：① IMA 坏条目真因=入库 URL 为短命搜狗签名链（微信页已移除 og:url/canonical 取不到）；biz/mid 长链虽永不过期但 IMA URL 爬虫解析不了（实测 import_urls 灌长链 N 分钟后 title 仍存 URL）→ 根治=本地 CDP 抓正文后 `import_doc`(content_format=1, content) 建笔记 + `add_knowledge(media_type=11, note_info.content_id=note_id)` 挂库，条目自包含、链接死活无关；② KB 死活判禁用 `get_knowledge_list`（cursor/limit 必填，传 offset 报 code 51，已删库也返回空列表，删库后 get_knowledge_base 还读得出残留元信息会误导）——唯一权威= `get_addable_knowledge_base_list`（参数用 `query` 非 `keyword`）+ 一行 `add_knowledge` 写探针；死库症状=222001「知识库已删除」；OpenAPI 无新建库端点，重建只能客户端；换库后须同步改 cron 脚本与补灌脚本的 KB_ID 防 cron 继续写死库；③ 搜狗夜间/限频反爬不灌空笔记（空笔记=复刻链接失效问题），记 pending 清单待会话态刷新后续跑；正文字段从页面 HTML 正则提（var biz=/__biz/var msg_link=，window.__biz 已失效）。 |
| 1.7.0 | 2026-09-27 | **搜狗微信全面反爬**：CDP 和 Playwright 均被拦截，返回 antispider 页面。脚本已添加反爬检测（blocked 字段），标记 sogou_blocked 并跳过上传。解决方案改为：用户手动提供源链接，或改用其他数据源（RSS/公众号 API）|
| 1.6.0 | 2026-09-21 | **修复 IMA 文章打不开**：根因是脚本从微信页只取 location.href，微信现在跳转后返回带签名的临时链接(s?src=11&timestamp&signature)，IMA 爬虫抓取这类 URL 时会进验证墙→解析失败，条目标题直接存成 URL 本身、正文打不开。修法：① 优先取 og:url（干净短链 /s/XXXX）；② 拿不到时从页面 HTML 里挖 token；③ 仍不行再 fallback biz/mid 长链（已确认可用）。对照实验确认短链能正常解析标题和正文。存量坏条目用短链重建 97 条；库 ID 从 aDVjT9qM...（已空）改为 Hv7QmrXqcLP4RxEG6Kqt_BJlQTfts6TGHV6nyvo-ozM=（当前 hermes 库）。 |
| 1.3.0 | 2026-09-10 | 日期提取改为 create_time 字段精确匹配（唯一权威发布栏）；无日期由保守保留改为过滤；时效窗口 15天→30天 |
| 1.2.0 | 2026-09-06 | 日期提取改为正文优先策略；新增 IMA 知识库管理说明 |
| 1.1.0 | 2026-09-06 | 补充检查点、失败模式、黑名单、验证清单 |
| 1.0.0 | 2026-09-05 | 初始版本 |

## 参考文档

- [references/date-extraction.md](references/date-extraction.md) — 日期提取规则与实现示例
- [references/article-collection-v6.md](references/article-collection-v6.md) — 脚本技术文档
- [references/troubleshooting.md](references/troubleshooting.md) — 故障排查指南
- [references/date-extraction-debug.md](references/date-extraction-debug.md) — 微信文章日期提取常见问题与解决方案
- [references/sogou-cdp-channel.md](references/sogou-cdp-channel.md) — 搜狗微信"文章+最新"CDP 通道配方
- [references/image-handling.md](references/image-handling.md) — 微信文章图片清理规范
- [references/rsshub-deployment.md](references/rsshub-deployment.md) — RSSHub 部署问题与 Docker 解决方案
- [references/rsshub-troubleshooting.md](references/rsshub-troubleshooting.md) — RSSHub 部署故障排查速查表
- [references/rsshub-header-generator-patch.md](references/rsshub-header-generator-patch.md) — Node.js 22 header-generator 兼容性补丁说明
- [references/rsshub-deployment-manual.md](references/rsshub-deployment-manual.md) — RSSHub 完整部署手册
- [references/multi-platform-aggregation.md](references/multi-platform-aggregation.md) — 多平台内容聚合方案
