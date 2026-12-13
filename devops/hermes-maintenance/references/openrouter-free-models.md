# OpenRouter 免费模型：测速、凭据与坑（2026-07-24）

来源：2026-07-24 用户要求测 OpenRouter 免费模型速度。测速过程遇到了几个关键坑。

## 凭据读取

**核心坑**：OpenRouter API key 不在 shell 环境变量 `OPENROUTER_API_KEY` 中，直接 curl 会返回 `Missing Authentication header`。

Key 位置链：
- `config.yaml`：`providers.openrouter.api_key` 存的是截断版（`sk-o...6118`）——这是 Hermes 红acted 显示，不是真实 key
- `auth.json` → `credential_pool.openrouter[0]`：`source: env:OPENROUTER_API_KEY`，key 从 Gateway 进程内部注入的环境变量读取
- `terminal` 工具是独立 shell，没有继承 Gateway 的环境变量

**正确测速方式**：`hermes chat -q <prompt> --provider openrouter --model <model>` —— Hermes 会自动加载内部凭证。

## 模型清单获取

```python
# GET https://openrouter.ai/api/v1/models
# 注意：pricing 字段是字符串而非数字！"prompt": "0" 不是 0
# 误用 float(pricing['prompt']) == 0 会漏判
```

共 343 个模型，其中免费（prompt + completion 都为 "0"）的有 18 个（去重后）。

## 完整测速排名（2026-07-24 实测，`hermes chat -q` 单次）

| 排名 | 总耗时 | 模型首 Token | 模型 |
|:---:|:---:|:---:|------|
| 🥇 | 17.9s | ~5s | `nvidia/nemotron-3-super-120b-a12b:free` |
| 🥈 | 18.1s | ~5s | `nvidia/nemotron-3-nano-30b-a3b:free` |
| 🥈 | 18.1s | ~5s | `poolside/laguna-xs-2.1:free` |
| 🥈 | 18.1s | ~5s | `openrouter/free`（智能路由） |
| 🥉 | 18.7s | ~6s | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` |
| 6 | 18.8s | ~6s | `poolside/laguna-s-2.1:free` |
| 7 | 18.9s | ~6s | `google/gemma-4-26b-a4b-it:free` |
| 8 | 19.3s | ~6s | `inclusionai/ling-3.0-flash:free` |
| 9 | 19.6s | ~7s | `openai/gpt-oss-20b:free` |
| 10 | 20.4s | ~7s | `poolside/laguna-m.1:free` |
| 11 | 21.1s | ~8s | `nvidia/nemotron-3-ultra-550b-a55b:free` |
| 12 | 22.8s | ~10s | `nvidia/nemotron-nano-9b-v2:free` |
| 13 | 24.2s | ~11s | `nvidia/nemotron-nano-12b-v2-vl:free` |
| 14 | 25.1s | ~12s | `google/gemma-4-31b-it:free` |

**注意**：总耗时含 ~13s Gateway 冷启动，首 Token 延迟 = 总耗时 - 13s。如果要测**热启动**（Gateway 已运行），延迟还会更短。

## 免费模型配额与限流

- 各模型配额不等，常见 200 req/天或更低
- 主会话 + cron + delegate_task 多路并发可能几小时打满
- Hermes **没有 provider 级别 rate limiter**，配置里无 `rate_limit` / `max_requests_per_day` / `backoff`
- 仅 `api_max_retries: 3`（通用 transient 重试，不区分 429，不做 exponential backoff）
- **建议**：如要加进 fallback，自行监控 OpenRouter Dashboard 消耗

## 当前状态（2026-07-24）

OpenRouter **不在对话 fallback 链中**，只在辅助视觉（`auxiliary.vision.provider: openrouter`，模型 `gpt-4o`）中偶尔被调。
这是设计选择——避免免费额度被 cron 任务偷偷消耗。

fallback 链：
```
sensenova-6.7-flash-lite (主)
  ↓
deepseek-v4-flash
  ↓
nvidia/minimax-m2.7
```

如需扩展，候选（按推荐度排序）：
1. `nvidia/nemotron-3-super-120b-a12b:free` — 120B 能力 + 最快
2. `openrouter/free` — 自动路由，省心但限流更明显
3. `poolside/laguna-xs-2.1:free` — 轻量快

## 常见坑速查

| 坑 | 表现 | 解决 |
|---|---|---|
| curl 直接调用 | `Missing Authentication header` | 用 `hermes chat -q --provider openrouter` |
| config.yaml 截断 | `sk-o...6118` | Key 在 auth.json / Gateway 内部 env，不直接读 |
| 测速时间含 Gateway 启动 | 误判模型慢 | 总耗时 - 13s = 真实模型延迟 |
| OpenRouter 限流 | 429 | 无内置限速器，需自行监控 Dashboard |
| pricing 字段类型 | `float(pricing['prompt'])` 漏判免费 | 字段是字符串 `"0"`，用 `to_float(str(v)) == 0.0` |
