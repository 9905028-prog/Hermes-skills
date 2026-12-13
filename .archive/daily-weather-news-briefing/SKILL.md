---
name: daily-weather-news-briefing
description: "Generate daily weather and news briefing for Wuhan with random delay and send via send_message. 触发词：daily briefing, weather news, daily report, 每日简报"
---

# Daily Weather & News Briefing

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 生成前 | 确认位置信息正确 |
| **CHECKPOINT-2** | 获取新闻前 | 确认网络可用 |
| **CHECKPOINT-3** | 发送前 | 验证报告格式正确 |
| **STOP** | API不可用 | 检查网络或降级到备用源 |

---

## 触发条件

- 用户要求 "daily weather report", "weather briefing", "daily news"
- 定时任务触发（cron）
- 用户说 "report for [location]"

---

## 工作流程

### 1. 获取天气数据

```bash
# 使用wttr.in
curl -s "wttr.in/<location>?format=j1"
```

提取：温度（temp_C）、天气描述、风速、湿度、降水概率。

### 2. 添加随机延迟

```bash
# 0-30秒随机延迟，减少平台限流风险
sleep $((RANDOM % 31))
```

### 3. 收集新闻

**优先级源：**
1. **微博热搜榜** — `https://s.weibo.com/top/summary?cate=realtimehot`
2. **今日头条** — web_search "今日头条新闻 今日"
3. **百度新闻** — `https://news.baidu.com/`
4. **其他主流媒体** — web_search 各类新闻查询

**分类覆盖：**
- 国内（政治、经济、社会）
- 国际
- 科技/互联网
- 娱乐/体育

### 4. 格式化输出

```
武汉今日天气：晴，气温25°C，风速4km/h（西南），湿度64%，降水概率0%。
穿短袖T恤搭配薄外套，外出请注意防晒。

新闻列表（共50条）：
1. 新闻标题1 (来源: 微博热搜)
2. 新闻标题2 (来源: 今日头条)
...
50. 新闻标题50 (来源: 百度新闻)
```

### 5. 发送消息（带重试机制）

```python
# 发送消息，遇到 rate limited 时指数退避重试
max_retries = 3
for attempt in range(max_retries):
    result = send_message(formatted_text)
    if "rate limited" not in str(result).lower():
        break  # 发送成功
    # 指数退避：30s → 60s → 120s
    wait_time = 30 * (2 ** attempt)
    time.sleep(wait_time)
```

**重试策略：**
| 重试次数 | 等待时间 | 累计延迟 |
|---------|---------|---------|
| 第1次 | 30秒 | 30秒 |
| 第2次 | 60秒 | 90秒 |
| 第3次 | 120秒 | 210秒 |

> ⚠️ 3次重试后仍失败则放弃，下次定时任务继续尝试。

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

### 定时任务

```bash
# 每天上午9点生成报告
0 9 * * * hermes cron run daily-weather-news-briefing
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **位置信息错误** | API返回错误 | 验证位置坐标 |
| **微博热搜blocked** | 空结果/403 | 使用mirror site或web_search |
| **今日头条anti-scraping** | 动态内容 | 使用web_search提取标题 |
| **API限流** | HTTP 429 / rate limited | 等待后重试，指数退避（30s→60s→120s，最多3次） |
| **Weixin iLink 限流** | ret=-2 / rate limited | 指数退避重试 + 错峰执行（两个任务时间错开30分钟） |
| **新闻内容缺失** | 推送结果无新闻 | 检查prompt是否包含完整新闻采集步骤（web_search多关键词 + 去重） |
| **消息长度超限** | 推送被截断/只收到部分消息 | 微信 iLink 单条消息有长度限制，需压缩内容：①减少条目数（50→30）②缩短标题（≤12字）③分多条推送（每个板块独立一条） |

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证位置** | API返回错误 | 先验证位置坐标 |
| **不检查网络** | 请求失败 | 先测试网络连通性 |
| **不验证输出** | 格式错误 | 检查报告格式 |
| **不处理限流** | 请求被拒 | 实现指数退避重试（30s→60s→120s，最多3次） |
| **两个任务同时发送** | 同时触发 iLink 限流 | 错峰执行：任务1在 07:00，任务2在 07:30 |
| **新闻采集步骤缺失** | 推送无新闻内容 | 确保prompt包含3个web_search关键词 + 去重逻辑 |
| **消息过长未压缩** | 推送被截断 | 大内容需压缩：①条目数≤30/板块 ②标题≤12字 ③考虑分多条推送 |

### 禁止的源

- ❌ 不可靠的垃圾信息源
- ❌ 纯广告/营销内容
- ❌ 未经证实的谣言

---

## 参考资源

- wttr.in: https://wttr.in/:help
- 微博热搜 mirror: https://tophub.today/n/KqndgxeLl9
- 百度新闻: https://news.baidu.com/
- [ ] 已去重
- [ ] 格式正确
- [ ] 定时任务配置正确

---

## Pitfalls & Troubleshooting

| 问题 | 原因 | 解决 |
|------|------|------|
| 微博热搜 blocked | 反爬机制 | 使用 mirror (tophub.today) 或 web_search |
| 今日头条 anti-scraping | JS-heavy | 用 web_search 提取 snippet |
| 百度新闻 dynamic | JS渲染 | 用 web_extract 或 web_search |
| Rate limiting | 请求过快 | 随机延迟 + 指数退避 |
| 新闻不足 | 来源有限 | 扩大搜索范围 |
| 消息被截断 | 内容过长 | 压缩内容（条目≤30/板块，标题≤12字）或分多条推送 |

---

## 参考资源

- wttr.in: https://wttr.in/:help
- 微博热搜 mirror: https://tophub.today/n/KqndgxeLl9
- 百度新闻: https://news.baidu.com/
- iLink 限流参考: `references/ilink-rate-limit.md`
- 消息长度限制: `references/message-length-limit.md`

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.0 | 2026-06-19 | 添加消息长度限制处理（压缩内容/分条推送/文件附件），新增 `references/message-length-limit.md` |
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |