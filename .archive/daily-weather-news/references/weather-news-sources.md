# 天气数据源对比

## 数据源优先级

| 优先级 | 数据源 | URL | 优点 | 缺点 |
|--------|--------|-----|------|------|
| 1 | wttr.in | wttr.in/{city} | 免费、无需API Key、格式简洁 | 数据精度一般 |
| 2 | 中国气象网 | weather.cma.cn | 官方数据、精度高 | 需要爬虫，可能限流 |
| 3 | 天气网 | weather.com.cn | 中文界面、信息全面 | 需要爬虫 |
| 4 | OpenWeatherMap | openweathermap.org | API稳定、数据丰富 | 需要API Key，免费额度有限 |

## wttr.in 使用示例

```bash
# 基本格式
curl -s "wttr.in/Wuhan?format=%C+%t+%w+%h"
# 输出：🌤️ 25°C 北风2级 湿度65%

# 详细格式
curl -s "wttr.in/Wuhan?format=j1"
# 输出：JSON格式完整数据
```

### 格式代码

| 代码 | 含义 |
|------|------|
| `%C` | 天气状况（晴/阴/雨等） |
| `%t` | 温度 |
| `%w` | 风力风向 |
| `%h` | 湿度 |
| `%P` | 气压 |
| `%u` | 体感温度 |

## 新闻来源推荐

| 类型 | 来源 | 说明 |
|------|------|------|
| 综合新闻 | 人民日报、新华社 | 权威官方 |
| 科技新闻 | 36氪、虎嗅、IT之家 | 科技行业 |
| 经济新闻 | 财新、第一财经 | 财经深度 |
| 社会新闻 | 澎湃新闻、界面新闻 | 社会热点 |

## Cron Job 超时处理

### 常见超时原因

1. **web_extract 耗时过长** — 避免使用，只用 web_search
2. **新闻数量过多** — 限制 ≤ 10条
3. **多步骤串行** — 简化流程，并行处理

### 超时防护策略

```python
# 策略1：限制步骤数
if 预计步骤 > 3:
    简化流程（只获取天气+前5条新闻）

# 策略2：限制数据量
web_search(query, limit=5)  # 而不是 limit=10

# 策略3：设置超时
cronjob(..., timeout=30)  # 30秒超时
```

## 去重算法

```python
def deduplicate_news(items):
    seen = set()
    unique = []
    for item in items:
        key = (item['title'], item['url'])
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique
```