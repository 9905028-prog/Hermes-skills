# IMA 知识库集成模式

> ⚠️ 本文示例中的旧 KB ID（ID-Vn3vjk…）已废弃勿用。当前有效库「hermes」= `aDVjT9qM4PXjMPuHkuYNKhNZ1N2gSecpJDKDqSdSFGU=`。写脚本前先查一次可用库列表确认 ID，再钉进常量。

## 核心流程

```
脚本采集文章 → 保存到 Markdown 文件 → 调用 IMA import_urls 上传 → 推送微信
```

## 关键技术点

### 1. import_urls 上传微信文章

```bash
# 每次最多 10 个 URL
node ima_api.cjs openapi/wiki/v1/import_urls \
  '{"knowledge_base_id":"ID-Vn3vjkArRLXP9ESpR-27WdVQjXLZzMJ2K2ShyRyU=","folder_id":"7501877793000162","urls":["url1","url2"]}' \
  '{"clientId":"xxx","apiKey":"xxx"}'
```

**注意事项：**
- `folder_id` 必须是实际存在的文件夹 ID（不是 knowledge_base_id）
- 根目录 folder_id = knowledge_base_id（如 "ID-Vn3vjkArRLXP9ESpR-27WdVQjXLZzMJ2K2ShyRyU="）
- 子文件夹需先用 `get_knowledge_list` 查询获取
- 响应 code=0 表示成功

### 2. 微信文章搜索策略（按时效分两路）

**近期文章（近 30 天，"最新"排序）：搜狗微信「文章+最新」Chrome CDP 通道**
- 公开搜索引擎（Tavily/Bing/百度/DDG）对微信公众号文章**索引滞后**，30 天内的新文搜不到或 extract 返空——这是实测结论，不是反爬问题。
- 搜狗直连（curl/requests/裸 GET）必被反爬弹回；但**真浏览器表单提交（Chrome CDP）可通**：先开首页拿 SUID → 表单内输入+勾选"文章/最新"→ submit。
- 现成配方与脚本见 wechat-article-collector 技能 `references/sogou-cdp-channel.md`（Chrome 拉起、DOM 选择器、真实 URL 解析、反爬节流）。

**一般/较旧文章：搜索引擎兜底**
- **Tavily API**：`include_domains: ["mp.weixin.qq.com"]`；注意其命中的"最新/2026年X月"日期标签不可信，以页面 `create_time` 字段仲裁
- **Bing 搜索**：`site:mp.weixin.qq.com` 限定域名
- **多关键词组合**：分散搜索降低单次请求量

```python
# 示例：多关键词搜索
keywords = ["Hermes 技巧", "Hermes 配置", "Hermes 教程", "hermes优化", "hermes更新内容"]
for kw in keywords:
    articles = search_with_tavily(f"{kw} site:mp.weixin.qq.com", limit=10)
```

### 3. 凭证加载

```python
# 从 ~/.hermes/.env 加载
env = {}
for line in open("~/.hermes/.env"):
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()

client_id = env.get("IMA_OPENAPI_CLIENTID", "")
api_key = env.get("IMA_OPENAPI_APIKEY", "")
```

### 4. 去重处理

```python
# URL 去重
all_articles = {}
for article in articles:
    url = article["url"]
    if url not in all_articles:
        all_articles[url] = article
```

### 5. 全库轮转审阅（state cursor + 两阶段执行）

每天审 K 条、新条目优先、转满后回卷的轮转审阅模式（现成参考脚本 `~/.hermes/scripts/ima_review_daily.py`，K=10）：

- 状态文件 `~/.hermes/cron/<name>/state.json`：`{pos, total, last_run}`
- `total` 比上次变小（库重建/裁剪）→ 游标重置为 0，防越界
- 本轮批次：新增条目优先（`pos` 起取 min(K, 新增数)），不足 K 从库头补齐 → 全库转满周期 ≈ 总条数/K 天
- 条目带 URL（微信文章）→ agent `web_extract(char_limit=3000)` 取头部；无 URL 条目用 `get_media_info` 查元数据兜底
- **两阶段执行**（用户「先通知我再执行」偏好）：cron agent 严格只读——prompt 硬性约束不写任何本地文件/知识库/笔记，输出编号建议+风险级（低=新增笔记补文字，高=删内容改配置）+ 单条消息；用户在微信回复「执行 #N」/「全部」后才动手，先沉淀本地 skill/memory 再同步 IMA 笔记。高风险项永远逐条等确认
- **O(N) 坑**：逐条 `get_media_info` 解析 URL 是 O(库总条数)——只对当前批次的 K 条解析，不要全库解析；库 312 条时全量解析实测 ~270s，逼近 cron 600s idle 上限

## 已知坑点

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 知识库 ID 混淆（多个旧 ID 并存，子 agent 顺手改错） | 记录/脚本/prompt 里出现不止一个 KB ID | 用 `get_addable_knowledge_base_list` 验出"可用库名=ID"唯一映射后再写脚本；cron prompt 钉死库名+ID 并加"禁止修改"条款；任务跑完 grep 脚本确认常量未变 |
| import_urls 返回 "文件夹不存在" | folder_id 错误 | 用 get_knowledge_list 查询实际 folder_id |
| Sogou WeChat 直连返回 0 结果 | 反爬机制（无 SUID 上下文的裸查询被弹回） | 走 Chrome CDP 表单提交通道（见上"近 30 天"路）；触发验证码则当天停止 |
| Tavily 返回非微信链接 | include_domains 过滤失效 | 脚本层面再次过滤 mp.weixin.qq.com |
| IMA 上传后看不到内容 | 索引延迟 | 等待 5-10 分钟刷新 |
| **get_knowledge_list 分页** | API 忽略 `offset`（offset:50 返回与 0 相同页）；旧记录「返回 0」是根目录统计问题 | cursor 分页：传 `limit` + 上页 `next_cursor`，读 `data.is_end` 判终止，结果字段是 `data.knowledge_list`（非 data.list）；需要内容计数用 `search_knowledge_base` |
| 库内出现「URL 当标题」脏数据 | IMA import_urls 偶发把 URL 直接存为标题 | 脚本侧识别 `title.startswith('http')` 并标注，评审/抓取按 URL 兜底，不当作无内容条目丢弃 |
| **微信文章 URL 时效** | `mp.weixin.qq.com/s?src=11&timestamp=…&signature=…` 带签名限时 URL 数小时内失效：跨 tick/次日重抓返回失败，或更隐蔽地**正文与标题错配**（抓到同域另一篇） | 抓取必须与 URL 生成同 tick 完成（轮转审阅在 cron tick 内 extract 才安全）；绝不把签名 URL 存下来供日后使用；单条抓取失败→降级为按标题评审并在报告里标注，禁止把错配的「抓到的正文」当成该条目内容直接下结论 |
| **Hermes web_search 时效性优于 Bing/Tavily** | Bing/Tavily date filter 对微信文章无效 | 使用 Hermes web_search + site:mp.weixin.qq.com 搜索 |

## 验证方法（修正版）

```bash
# ✅ 正确：搜索知识库验证内容数（可靠）
node ima_api.cjs openapi/wiki/v1/search_knowledge_base \
  '{"knowledge_base_id":"ID-Vn3vjkArRLXP9ESpR-27WdVQjXLZzMJ2K2ShyRyU=","query":"Hermes","limit":50}' \
  '{"clientId":"...","apiKey":"..."}'
# 返回 actual_count 字段即为真实内容数（如 37）

# ❌ 错误：get_knowledge_list 可能返回 0（不可靠）
node ima_api.cjs openapi/wiki/v1/get_knowledge_list \
  '{"knowledge_base_id":"ID-Vn3vjkArRLXP9ESpR-27WdVQjXLZzMJ2K2ShyRyU="}' \
  '{"clientId":"...","apiKey":"..."}'
```

## 版本历史

| 日期 | 变更 |
|------|------|
| 2026-09-05 | 初版，基于 Hermes 技巧收集任务实践 |
| 2026-09-05 | 修正验证方法：get_knowledge_list 不可靠，改用 search_knowledge_base |
| 2026-09-05 | 新增 Hermes web_search 作为微信文章搜索首选方案 |
| 2026-09-10 | 修正搜索策略：近 30 天微信新文改走搜狗"文章+最新"Chrome CDP 通道（Tavily/公开索引滞后拿不到新文，实测）；新增 KB_ID 混淆核验与钉死规则 |
| 2026-09-18 | 已知坑表新增：微信签名 URL 限时失效（跨 tick 重抓失败/正文错配）——抓取与 URL 生成同 tick、失败降级为按标题评审并标注 |
| 2026-09-18 | 新增 §5 全库轮转审阅模式（state cursor 两阶段执行，参考 ima_review_daily.py）；标记示例旧 KB ID 废弃、当前库「hermes」ID；get_knowledge_list 分页更正为 cursor 模式（offset 被忽略）；补 URL 当标题脏数据处置 |
