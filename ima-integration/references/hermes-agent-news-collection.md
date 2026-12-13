# Hermes Agent 新闻采集工作流

## 采集源与稳定性

### 稳定来源

| 来源 | URL 示例 | 稳定性 |
|------|----------|--------|
| GitHub Releases | https://github.com/NousResearch/hermes-agent/releases | ✅ 高 |
| GitHub Issues | https://github.com/NousResearch/hermes-agent/issues | ✅ 高 |
| SegmentFault 思否 | https://segmentfault.com/a/... | ✅ 高 |
| 飞书官方 | https://www.feishu.cn/content/article/... | ✅ 高 |
| 菜鸟教程 | https://www.runoob.com/ai-agent/hermes-agent.html | ✅ 高 |
| 优设网 | https://www.uisdc.com/hermes-agent-2 | ✅ 高 |
| 腾讯云开发者 | https://developer.cloud.tencent.com/article/... | ✅ 高 |

### 不稳定/已移除来源

| 来源 | 问题 | 状态 |
|------|------|------|
| CSDN | 采集不稳定，用户明确要求移除 | ❌ 已移除 |
| 知乎专栏 | HTTP 403 反爬 | ❌ 不推荐 |
| 博客园 | 内容提取困难 | ❌ 不推荐 |
| AWS 中文博客 | SSL 超时 | ⚠️ 偶尔失败 |

## 采集方法

### GitHub API（推荐）

```python
import urllib.request
import json

url = 'https://api.github.com/repos/NousResearch/hermes-agent/releases?per_page=20'
req = urllib.request.Request(url, headers={
    'User-Agent': 'Hermes-Agent-Collector/1.0',
    'Accept': 'application/vnd.github.v3+json',
})
with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read().decode('utf-8'))
```

### 国内网站（web_extract）

由于反爬机制，**不要直接用 urllib 抓取国内网站**。改用 web_extract 工具。

## 脚本位置

```
~/.hermes/scripts/cron_collect_hermes_news.py      # GitHub 新闻采集
~/.hermes/scripts/cron_collect_hermes_cn_articles.py  # 国内文章采集
~/.hermes/scripts/cron_upload_ima.py              # IMA 上传
```

## 输出文件

```
~/.hermes/cron/hermes-articles/hermes_agent_news.json
~/.hermes/cron/hermes-articles/hermes_agent_cn_articles.json
```
