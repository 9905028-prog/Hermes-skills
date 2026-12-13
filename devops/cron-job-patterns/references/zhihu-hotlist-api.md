# 知乎热榜 API — 新闻数据源参考

## 概览

知乎热榜 API (`api.zhihu.com/topstory/hot-list`) 是一个稳定、免费、无需认证的中文新闻/话题数据源，适合作为 cron 新闻采集脚本的兜底或主数据源。

## 端点

```
GET https://api.zhihu.com/topstory/hot-list?limit=40
```

| 参数 | 说明 | 默认 |
|------|------|------|
| `limit` | 返回条数，最大 40 | 10 |

## 请求头

```python
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://www.zhihu.com/",
}
```

## 响应结构

```json
{
  "data": [
    {
      "type": "hot_list_feed",
      "target": {
        "id": 2067212789714778007,
        "title": "问题标题",
        "url": "https://api.zhihu.com/questions/...",
        "excerpt": "问题摘要",
        "answer_count": 78,
        "follower_count": 226
      },
      "detail_text": "292 万热度",
      "trend": 0
    }
  ],
  "paging": {"is_end": true}
}
```

## 关键字段

| 字段 | 路径 | 说明 |
|------|------|------|
| 标题 | `data[].target.title` | 问题标题，即新闻标题 |
| 摘要 | `data[].target.excerpt` | 问题描述/新闻摘要 |
| 热度 | `data[].detail_text` | 如 "292 万热度" |
| URL | `data[].target.url` | 知乎问题页 URL |
| 回答数 | `data[].target.answer_count` | 讨论热度指标 |

## 注意事项

### SSL 证书问题
Windows 上 Python 的 `urllib` 可能因系统证书链不完整而报 SSL 错误。解决方案：

```python
import ssl
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
```

### 频率限制
知乎 API 未认证状态下有隐性频率限制。建议：
- 每次 cron 运行只调用 1 次（limit=40 足够）
- 间隔至少 15 分钟
- 搭配备用数据源（百度热搜、Tophub）做降级

### 数据特性
- 返回的是"热门话题"，不完全是纯新闻（含娱乐、问答等）
- 标题是知乎问题格式，可能带问号，agent 格式化时需处理

## 备用数据源

| 源 | 方法 | 可靠性 |
|----|------|--------|
| 百度热搜 | `top.baidu.com/board?tab=realtime` 解析 HTML | 中等 |
| Tophub 聚合 | `tophub.today/` 解析 HTML | 中等 |
| 36氪快讯 | `36kr.com/newsflashes` | 较好（需JS） |
| Jin10 金十 | `jin10.com` | 较好（期货/财经专用） |

## 典型用法

```python
def fetch_zhihu_news() -> list[dict]:
    import json, urllib.request, ssl
    url = "https://api.zhihu.com/topstory/hot-list?limit=40"
    headers = {"User-Agent": "Mozilla/5.0 ...", "Referer": "https://www.zhihu.com/"}
    req = urllib.request.Request(url, headers=headers)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    with urllib.request.urlopen(req, timeout=10, context=ctx) as r:
        data = json.loads(r.read().decode("utf-8"))
    items = []
    for item in data.get("data", []):
        target = item.get("target", {})
        title = target.get("title", "")
        if title:
            items.append({
                "title": title,
                "source": "知乎热榜",
                "url": target.get("url", ""),
                "excerpt": target.get("excerpt", "")[:80],
                "hot": item.get("detail_text", ""),
            })
    return items
```