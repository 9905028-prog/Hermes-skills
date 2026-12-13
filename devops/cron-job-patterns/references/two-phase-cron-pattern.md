# 两阶段 Cron 模式（夜间执行 + 晨间推送）

> 用户偏好：定时任务夜间执行，微信推送推迟到上午 07:00，避免半夜打扰。

---

## 适用场景

- 需要在低负载时段执行耗时维护任务（GC、备份、升级等）
- 任务结果需通过微信/飞书等即时通讯推送给用户
- 用户明确拒绝半夜收到推送消息

---

## 实现模式

### 任务 A：执行脚本（夜间，如 04:00）
- 模式：`no-agent`
- 工作：执行核心逻辑（GC、巡检、复核等）
- 输出：结果写入 JSON 交接文件（如 `~/.hermes/cache/<task>-result-YYYYMM.json`）
- **不直接推送**

### 任务 B：推送脚本（晨间，如 07:00）
- 模式：`no-agent`
- 工作：读取交接 JSON，推送微信/飞书
- 重试：8 次 / 25s 间隔（应对 iLink 限流）
- 成功后删除交接文件，失败保留供下次重试

---

## 交接文件规范

```json
{
  "timestamp": "2026-11-20 04:24:45 CST",
  "msg": "📋 任务汇总消息...",
  "overall": 0,
  "key_metrics": { ... }
}
```

- 路径：`~/.hermes/cache/<task-name>-result-YYYYMM.json`
- 按月分文件，避免跨月污染
- 推送成功后 `rm -f`，失败保留

---

## Cron 创建示例

```bash
# 执行任务
hermes cron create \
  --name "任务名 执行" \
  --script "task-exec.sh" \
  --no-agent \
  --timezone "Asia/Shanghai" \
  "0 4 1 * *"

# 推送任务
hermes cron create \
  --name "任务名 推送" \
  --deliver "weixin:o9cq80ylG83jweCSITObdlwWhugI@im.wechat" \
  --script "task-push.sh" \
  --no-agent \
  --timezone "Asia/Shanghai" \
  "0 7 1 * *"
```

---

## 优势

| 维度 | 单任务直推 | 两阶段分离 |
|------|-----------|-----------|
| 推送时间 | 执行结束时（不可控） | 固定晨间（用户可控） |
| 失败重试 | 执行脚本内耦合 | 推送脚本独立重试 |
| 执行时长影响 | 推送延迟 | 完全解耦 |
| 调试 | 混在一起 | 交接文件可独立检查 |

---

## 已应用实例

- **Hermes 月度 PM GC 维护**（2026-11-20 建立）
  - 执行：`82270d93989a` — 04:00 运行 `hermes-monthly-pm-gc.sh`
  - 推送：`f90dbcbb4a8a` — 07:00 运行 `hermes-monthly-pm-gc-push.sh`
  - 交接：`~/.hermes/cache/pm-gc-result-YYYYMM.json`

---

## 反模式

| 禁止 | 原因 |
|------|------|
| 执行脚本内直接 `hermes send` 推送 | 推送时间不可控，可能半夜打扰用户 |
| 推送失败不重试 | iLink 限流极易触发，必须带重试逻辑 |
| 交接文件固定名不含月份 | 跨月运行会读到上月残留结果 |
| 推送成功不删除交接文件 | 下次推送脚本会重复推送旧结果 |
