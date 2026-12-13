# 平台延迟诊断与模型选择

## 诊断流程

当用户反馈某平台回复慢时，按序排查：

```bash
# 1. 取各平台最近响应时间

grep "response ready" ~/.hermes/logs/agent.log | tail -20 | \
  awk -F'platform=' '{print $2}' | awk '{print $1}' | sort | uniq -c

grep "response ready" ~/.hermes/logs/agent.log | tail -20 | \
  awk -F'time=' '{print $2}' | awk '{sum+=$1; n++} END{printf "平均: %.1fs\n", sum/n}'

# 2. 看 API 调用次数（多次调用累积延迟）
grep "response ready" ~/.hermes/logs/agent.log | tail -20 | \
  awk -F'api_calls=' '{print $2}' | awk '{print $1}'

# 3. 看会话历史长度（历史越长越慢）
grep "conversation turn.*platform=weixin" ~/.hermes/logs/agent.log | tail -10 | \
  awk -F'history=' '{print $2}' | awk '{print $1}'

# 4. 看单次 API 调用延迟（定位具体卡点）
grep "API call" ~/.hermes/logs/agent.log | tail -30 | \
  awk -F'latency=' '{print $2}' | awk '{print $1"s"}'
```

## 延迟来源分析

| 来源 | 特征 | 解法 |
|------|------|------|
| **会话历史过长** | history>100 时 latency 显著上升 | 微信端发 `/new` 清空历史；或缩短 session_reset idle_minutes |
| **推理模型慢** | agnes-3.0-flash 单次 10-30s | 日常对话改用 agnes-2.5-flash；复杂任务才用 3.0 |
| **多次 API 调用** | api_calls>10 时累积延迟明显 | 精简 tool 调用，避免无意义工具调用链 |
| **缓存命中率低** | cache=XX/YY (百分比低) | 检查 context 是否过大导致缓存失效 |
| **模型本身响应慢** | sensenova-6.8-flash-lite 最快，agnes-3.0 最慢 | 按场景选模型，不用全能模型处理所有任务 |

## 实测延迟数据（2026-09-29）

| 模型 | 平均延迟 | 适用场景 |
|------|---------|---------|
| sensenova-6.8-flash-lite | 3-8s | 日常问答、快速响应 |
| agnes-2.5-flash | 5-15s | 常规任务、工具调用 |
| agnes-3.0-flash | 15-30s+ | 复杂推理、深度分析 |

## 平台配置建议

```yaml
# 快模型平台（微信/企微日常对话）
platforms:
  weixin:
    channel_overrides:
      "<chat_id>":
        model: agnes-2.5-flash
        provider: agnes
  wecom:
    channel_overrides:
      "GaoChao":
        model: sensenova-6.8-flash-lite
        provider: sensenova

# 强模型平台（飞书复杂任务）
  feishu:
    channel_overrides:
      "oc_xxx":
        model: agnes-3.0-flash
        provider: agnes
```

## 关键判断规则

1. **响应时间>60s 算慢**：需排查是单次调用慢还是多次调用累积
2. **api_calls>10 且响应>60s**：会话历史过长或工具调用链过长
3. **单次 API latency>20s**：用了推理模型（3.0）或上下文过大
4. **cache 命中率<90%**：上下文增长导致缓存失效，考虑 `/new`

## 优化优先级

1. 微信端改用小模型（agnes-2.5-flash）→ 立竿见影
2. 定期 `/new` 清空历史 → 减少累积延迟
3. 复杂任务单独开飞书会话 → 隔离慢模型影响
4. 调整 session_reset 策略 → 自动清理长会话
