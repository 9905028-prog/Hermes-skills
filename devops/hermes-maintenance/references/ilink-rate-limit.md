# iLink 微信限流问题诊断

> 2026-09-05 实测：cron 任务短时间密集投递触发 iLink sendmessage rate limited。

## 问题现象

```
delivery_failed: live adapter send failed: iLink sendmessage rate limited; cooldown active for 30.0s
```

常见于以下组合：
- 每日早报（07:15）+ 每日天气新闻（07:30）间隔过近
- 多个 cron 任务在短时间内同时投递微信

## 诊断方法

```bash
# 查看最近的限流错误
grep -i "rate limited" ~/.hermes/logs/gateway.error.log | tail -10

# 查看 cron 任务投递时间分布
hermes cron list | grep -E "(Name:|Next run:|Last run:)" -A1 | grep -v "^--$"
```

## 解决方案

### 方案 1：错开投递时间（推荐）

将相邻任务间隔至少 30 分钟：

| 任务 | 原时间 | 调整后 |
|------|--------|--------|
| 每日早报 | 07:15 | 07:00 |
| 每日天气+新闻 | 07:30 | 07:45 |
| 公众号文章 | 13:15 | 13:45 |

修改方法：编辑 `~/.hermes/cron/jobs.json`，调整 `schedule` 字段。

### 方案 2：合并投递

将相关任务合并为单一投递：

```python
# cron_weather_news.py 和 cron_daily_brief.py 可合并为一个脚本
# 减少投递次数，避免限流
```

### 方案 3：添加投递延迟

在脚本中添加随机延迟（5-30秒）：

```python
import time, random
time.sleep(random.randint(5, 30))  # 随机延迟避免并发
```

## 限流机制

| 参数 | 值 | 说明 |
|------|-----|------|
| 冷却时间 | 30 秒 | 限流后等待时间 |
| 每分钟限制 | 约 10 次 | 超过触发冷却 |
| 单日限制 | 未知 | 无明确文档，实测约 100 次 |

## 验证恢复

限流冷却后自动恢复，无需重启 Gateway：

```bash
# 检查当前是否有 pending messages
ls ~/.hermes/pending_messages/ 2>/dev/null | wc -l

# 验证微信连接状态
tail -5 ~/.hermes/logs/gateway.log | grep -i weixin
```

## 版本历史

| 日期 | 变更 |
|------|------|
| 2026-09-05 | 初始版本：记录 iLink 限流诊断与解决方案 |
