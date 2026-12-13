# IMA 微信文章采集 Cron 任务配置检查清单

## 前置条件

- [ ] `~/.hermes/.env` 已配置 `IMA_OPENAPI_CLIENTID` 和 `IMA_OPENAPI_APIKEY`
- [ ] `~/.hermes/scripts/cron_upload_ima.py` 存在且可执行
- [ ] `~/.hermes/skills/ima/ima_api.cjs` 存在（IMA OpenAPI 调用脚本）
- [ ] Tavily API Key 已配置（`TAVILY_API_KEY`），或接受 keyless/exa 降级

## Cron 任务字段

```json
{
  "id": "自动生成",
  "name": "每日 Hermes 文章采集",
  "prompt": "...",  // 见下方模板
  "script": null,
  "model": "agnes-2.5-flash",
  "provider": "agnes",
  "schedule": {
    "kind": "cron",
    "expr": "15 13 * * *"
  },
  "enabled": true,
  "deliver": "feishu",
  "enabled_toolsets": ["web", "file", "terminal"],
  "timeout": 1800,
  "skills": []
}
```

## Prompt 模板

```
每日 Hermes 文章采集任务。

## 步骤
1. web_search 搜索近 30 天 Hermes Agent 相关文章（关键词："Hermes Agent 教程"、"Hermes Agent 技巧"、"Hermes Agent 配置"、"Hermes Agent 更新"）
2. 对每篇文章 web_extract 提取全文（Tavily HTTP 432 时自动降级 keyless/exa）
3. 过滤：仅保留 30 天内、正文 ≥500 字、非奢侈品营销号
4. 写入 ~/.hermes/cron/hermes-articles/multi_source_recent.json
5. 运行 python3 ~/.hermes/scripts/cron_upload_ima.py 上传到 IMA
6. 只推一条总结消息：采集 N 篇，成功 M 篇，失败 K 篇，跳过（重复）S 篇

## 铁律
- 禁止分多条消息推送（防 iLink 限流）
- 禁止引导用户手动操作
- 正文不足 500 字跳过（可能是标题党或摘要）
- 去重：已入库标题不重复上传（cron_upload_ima.py 自带断点续传）
```

## 验证步骤

### 1. 检查任务是否存在
```bash
python3 -c "
import json
jobs = json.load(open('/Users/zhangqing/.hermes/cron/jobs.json'))
for j in jobs:
    if 'ima' in j.get('name','').lower() or 'article' in j.get('name','').lower():
        print(f\"{j['id'][:8]} | {j['name']} | enabled={j.get('enabled')}\")
"
```

### 2. 手动触发测试
```bash
# 找到 job ID
hermes cron list | grep -i ima

# 手动运行
hermes cron run <job_id>
```

### 3. 检查输出文件
```bash
# 查看采集结果
cat ~/.hermes/cron/hermes-articles/multi_source_recent.json | python3 -c "
import json, sys
data = json.load(sys.stdin)
articles = data.get('articles', [])
print(f'Articles: {len(articles)}')
for a in articles[:5]:
    title = a.get('title', '?')[:40]
    content_len = len(a.get('full_content', ''))
    print(f'  - {title}... ({content_len} chars)')
"

# 检查去重状态
cat ~/.hermes/cron/hermes-articles/upload_dedup_state.json | python3 -c "
import json, sys
data = json.load(sys.stdin)
print(f'Already uploaded: {len(data.get(\"done\", []))} articles')
"
```

### 4. 检查 IMA 知识库
```bash
# 验证 KB 是否有效
node ~/.hermes/skills/ima/ima_api.cjs openapi/wiki/v1/get_knowledge_list '{"knowledge_base_id":"aFEdXudEFgCJv04NVqWnCdILG36vuUHpQysdneRiTfM=","limit":1}'

# 应返回 code:0 且 data 非空
```

## 常见问题

| 症状 | 原因 | 解决 |
|------|------|------|
| web_search 返回 0 结果 | Tavily 额度耗尽（HTTP 432） | 等 1 小时或配置付费 key |
| web_extract 失败 | Tavily 432 时提取层不降级 | curl 直连目标页解析 |
| 上传失败 222001 | IMA 知识库已被删除 | 重新创建 KB，更新 KB_ID |
| 正文只有几十字 | 抓到了摘要而非全文 | 检查 web_extract 是否成功，换直连解析 |
| cron 任务未触发 | 未在 jobs.json 中配置 | 按上方模板添加任务 |
| 重复上传 | 去重状态文件丢失 | 检查 upload_dedup_state.json 是否存在 |

## 文件清单

| 文件 | 用途 |
|------|------|
| `~/.hermes/scripts/cron_upload_ima.py` | 上传器：读 JSON → IMA 笔记 → 挂库 |
| `~/.hermes/scripts/ima_dedup_check.py` | 去重检查：分页拉取 KB 标题集合 |
| `~/.hermes/skills/ima/ima_api.cjs` | IMA OpenAPI 调用封装 |
| `~/.hermes/cron/hermes-articles/multi_source_recent.json` | 采集结果（agent 写入） |
| `~/.hermes/cron/hermes-articles/upload_dedup_state.json` | 断点续传状态 |
| `~/.hermes/cron/jobs.json` | Cron 任务配置 |

## 备用数据源

如果 web_search 长期不可用，可考虑：

1. **Google News API**（需 key）
2. **Bing Search API**（需 key）
3. **SearXNG 自建实例**（免费，需部署）
4. **手动收集**：用户定期发送文章链接，agent 提取正文入库

但首选仍是 Tavily → keyless/exa 降级链路，实测可用。
