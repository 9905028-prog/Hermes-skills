# 多源新闻采集方案

当微信公众号文章索引滞后（Tavily/Bing 等搜索引擎对微信文章索引延迟 30+ 天）时，使用多源新闻采集作为替代方案。

## 触发条件

- 用户要求采集 "Heremes Agent" 相关文章但 Tavily 返回 0 条或旧文
- 需要获取 Hermes Agent 官方动态、GitHub 更新、社区讨论
- 微信公众号 RSSHub 路由 503（反爬限制）

## 数据源优先级

| 来源 | 内容类型 | 获取方式 | 成功率 |
|------|----------|----------|--------|
| GitHub Releases | 官方版本更新 | REST API | ✅ 高 |
| GitHub Issues | Bug/Feature 讨论 | REST API | ✅ 高 |
| GitHub Discussions | 社区讨论 | REST API (已弃用) | ⚠️ 410 Gone |
| 官方文档 | 版本说明 | HTTP 抓取 | ✅ 高 |
| YouTube | 视频教程 | RSS (慢) | ⚠️ 超时 |

## 采集脚本

```bash
# Hermes Agent 专属采集
python3 ~/.hermes/scripts/cron_collect_hermes_news.py

# 多源新闻采集（IT之家、知乎热榜、36氪等）
python3 ~/.hermes/scripts/cron_collect_multi_source_v2.py
```

## 输出格式

JSON 结构：
```json
{
  "updated": "2026-10-14T20:42:35",
  "count": 27,
  "articles": [
    {
      "title": "Hermes Agent v0.22.0 (The Threshold Release)",
      "url": "https://github.com/NousResearch/hermes-agent/releases/tag/v0.22.0",
      "excerpt": "...",
      "source": "GitHub Releases",
      "pub_time": "2026-10-13T10:00:00Z",
      "type": "release"
    }
  ]
}
```

## IMA 上传

```bash
python3 ~/.hermes/scripts/cron_upload_ima.py \
  ~/.hermes/cron/hermes-articles/hermes_agent_news.json
```

## 定时任务

```bash
hermes cron add --name "hermes-agent-news" \
  --schedule "0 9 * * *" \
  --command "python3 ~/.hermes/scripts/cron_collect_hermes_news.py && python3 ~/.hermes/scripts/cron_upload_ima.py ~/.hermes/cron/hermes-articles/hermes_agent_news.json"
```

## 注意事项

1. **GitHub API 限流**：未认证请求每小时 60 次，超出返回 403。可设置 GITHUB_TOKEN 提升到 5000 次
2. **SSL 验证**：国内网络环境需跳过 SSL 验证（`ssl._create_default_https_context = ssl._create_unverified_context`）
3. **去重**：基于 URL + 标题前 30 字符生成 key，避免重复采集
4. **超时处理**：YouTube 等慢源设置独立超时，不影响其他源
