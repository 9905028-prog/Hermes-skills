# iLink (Weixin) Rate Limit Reference

## Error Code

| Code | Meaning |
|------|---------|
| `ret=-2` | Rate limited — too many messages sent in short time window |

## Root Cause

Multiple cron tasks triggering at the same time (e.g., 07:00) send messages simultaneously, exceeding iLink's per-minute rate limit.

## Mitigation Strategies

### 1. Staggered Execution (Primary)

Schedule tasks with at least 30-minute gaps:

```
Task A: 0 7 * * *    → 07:00
Task B: 30 7 * * *   → 07:30
```

### 2. Exponential Backoff Retry (Secondary)

When `rate limited` is detected in `send_message` result:

```python
max_retries = 3
for attempt in range(max_retries):
    result = send_message(formatted_text)
    if "rate limited" not in str(result).lower():
        break
    wait_time = 30 * (2 ** attempt)  # 30s → 60s → 120s
    time.sleep(wait_time)
```

| Retry | Wait Time | Cumulative Delay |
|-------|-----------|------------------|
| 1st   | 30s       | 30s              |
| 2nd   | 60s       | 90s              |
| 3rd   | 120s      | 210s             |

### 3. Random Pre-send Delay

Add 0-30s random delay before `send_message` to reduce collision probability:

```bash
sleep $((RANDOM % 31))
```

## Verification

After fix:
- Check `cronjob list` → `last_delivery_error` should be `null`
- Check `cronjob list` → `last_status` should be `ok`
- Verify user receives expected content (weather + news, not just weather)

## Related

- Skill: `daily-weather-news-briefing`
- Related skill: `daily-weather-news`
- Memory entry: "Weixin (iLink) 推送存在 rate limit 限制（ret=-2）"
