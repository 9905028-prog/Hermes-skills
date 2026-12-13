# WeChat iLink 限流故障记录（2026-06-04）

## 现象

两个每日定时任务（`daily_wuhan_weather_news`、`每日新闻摘报`）在 07:00 同时执行后，推送阶段失败，错误信息：

```
delivery error: Weixin send failed: iLink sendmessage rate limited: ret=-2 errcode=None errmsg=rate limited
```

- 任务执行本身正常（`last_status: ok`）
- 失败发生在 **推送阶段**，即 cron job 完成任务生成后尝试 deliver 到微信时

## 根因

两个任务在同一时间（`0 7 * * *`）触发，同时调用 `send_message` 推送微信，导致 iLink 接口触发 rate limit。

## 修复方案（A+B 组合）

### 方案 A — 指数退避重试

在 cron job prompt 中嵌入重试逻辑：

```
如果 send_message 返回 rate limited 错误，等待 30 秒后重试，最多重试 3 次，
每次重试间隔翻倍（30s → 60s → 120s）。
```

### 方案 B — 错峰执行

将两个任务的 cron schedule 错开 30 分钟：

| 任务 | 新时间 |
|------|--------|
| `daily_wuhan_weather_news` | `0 7 * * *`（07:00，不变） |
| `每日新闻摘报` | `30 7 * * *`（07:30） |

## 验证结果（2026-06-04 手动触发）

| 任务 | 执行时间 | 推送错误 |
|------|---------|---------|
| `每日新闻摘报` | 07:42:46 | **null**（成功）✅ |
| `daily_wuhan_weather_news` | 07:01:10（旧记录） | 待下次定时验证 |

## 关键教训

1. **iLink rate limit 针对的是短时间内的多次推送**，错峰是根本解法
2. 重试机制作为保底，但不应依赖重试通过限流——应以错峰为主
3. 两条消息间隔 > 30 秒通常可绕过限流

## 相关错误码

| ret | errmsg | 含义 |
|-----|--------|------|
| -2 | rate limited | iLink 接口被限流 |
| -1 | - | 认证/连接错误（另需排查） |