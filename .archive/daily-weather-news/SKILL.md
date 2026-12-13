---
name: daily-weather-news
description: "Generate daily weather and news reports for specified locations. Use for daily briefings. Triggers: 'weather report', 'daily news', 'weather briefing', 'daily report'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: productivity
tags: [weather, news, daily-briefing, automation, reporting]
related_skills: [daily-weather-news-briefing]
---

# Daily Weather & News Reports

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 生成前 | 确认位置信息正确 |
| **CHECKPOINT-2** | 生成前 | 确认天气/新闻API可用 |
| **CHECKPOINT-3** | 输出前 | 验证报告格式正确 |
| **STOP** | API不可用 | 检查API配置 |

---

## 触发条件

- 用户要求 "daily weather report", "weather briefing", "daily news"
- 定时任务触发（cron）
- 用户说 "report for [location]"

---

## 工作流程

### 1. 获取天气数据

```bash
# 使用天气API
curl -s "https://api.weather.com/v1/current?location=<city>&key=<API_KEY>"
```

### 2. 获取新闻数据

```bash
# 使用新闻API或web_search
web_search(query="latest news <category> <date>")
```

### 3. 生成报告

```python
# 格式化报告
report = f"""
# Daily Report for {location}
## Weather
{weather_summary}

## News
{news_summary}
"""
```

### 4. 输出

- 发送到指定平台（weixin, telegram等）
- 保存到文件

---

## 配置

### 位置配置

```yaml
locations:
  - name: "Beijing"
    lat: 39.9042
    lon: 116.4074
  - name: "Shanghai"
    lat: 31.2304
    lon: 121.4737
```

### API配置

```bash
WEATHER_API_KEY=xxx
NEWS_API_KEY=xxx
```

---

## 定时任务

```bash
# 每天上午9点生成报告
0 9 * * * hermes cron run daily-weather-news
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **位置信息错误** | API返回错误 | 验证位置坐标 |
| **API不可用** | 请求超时/错误 | 检查API状态/密钥 |
| **报告格式错误** | 输出混乱 | 验证模板 |
| **定时任务未触发** | 无输出 | 检查cron配置 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证位置** | API返回错误 | 先验证位置坐标 |
| **不检查API状态** | 请求失败 | 先测试API |
| **不验证输出** | 格式错误 | 检查报告格式 |

---

## 验证清单

- [ ] 位置信息正确
- [ ] API配置正确
- [ ] 报告格式正确
- [ ] 定时任务配置正确

---

## 参考资源

- `references/weather-api-reference.md` — 天气API参考
- `references/news-api-reference.md` — 新闻API参考

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
