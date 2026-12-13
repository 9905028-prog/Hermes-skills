# Provider 免费层速率限制汇总

> 来源：2026-09-03 全网调研，用于 Hermes Agent 配置免费 fallback 链时参考。

## OpenAI

| 模型 | RPM | TPM | RPD | 备注 |
|------|-----|-----|-----|------|
| gpt-4o-mini | 500 | 200K | 10K | Tier 1 起步，需付费 |
| gpt-4o | 500 | 30K | — | Tier 1 起步 |

## Anthropic (Claude)

| 模型 | RPM | 备注 |
|------|-----|------|
| Claude Haiku | 1000 | Start tier，TPM 分层 |
| Claude Sonnet | 1000 | Build tier 2000 |
| Claude Opus | 最低 | 复杂推理，限额最低 |

## Google Gemini (Free)

| 模型 | RPM | TPM | RPD | 备注 |
|------|-----|-----|-----|------|
| 2.5 Pro | 5 | 250K | 100 | 极简，每 12s 一次 |
| 2.5 Flash | 10 | 250K | 250 | 通用场景推荐 |
| 2.5 Flash-Lite | 15 | 250K | 1000 | 高吞吐，最宽松 |
| Gemma 3/3n | 30 | 15K | 14400 | 开源小模型 |

## NVIDIA NIM (Free)

| 模型 | RPM | 备注 |
|------|-----|------|
| minimax-m2.7 | ~40 | 社区共识基线 |
| minimax-m3 | ~40 | 同上限 |
| gemma-4-31b-it | ~40 | 免费 |
| nemotron-3-ultra-550b | ~40 | 免费 |

**⚠️ 注意**：NVIDIA 免费层无官方公开 SLA，社区报告 ~40 RPM 为基线，具体因模型和流量而异。突发请求（并行 tool call）易触发限流。

## OpenRouter (Free)

| 套餐 | RPM | RPD |
|------|-----|-----|
| 未付费（免费模型） | 20 | 50 |
| 充值 $10+ | 20 | 1000 |

**⚠️ 注意**：免费模型（`:free` 后缀）日限 50 次，仅作兜底。`gemini-2.5-flash:free` 通过 OpenRouter 路由，受此限制。

## Sensenova（商汤，免费试用）

| 模型 | 限额 | 窗口 |
|------|------|------|
| sensenova-6.8-flash-lite | 1500次 | 5h 滚动 |
| deepseek-v4-flash | 500次 | 5h 滚动 |
| glm-5.2 | 500次 | 5h 滚动 |

**错误码说明**：
- `429`：超限，等待窗口重置（5h）
- `FREE_QUOTA_EXHAUSTED`：配额耗尽，端点暂时不可用

## Hermes 当前配置（2026-09-03）

```yaml
model:
  default: sensenova-flash          # sensenova/sensenova-6.8-flash-lite
  provider: sensenova
  fallback_providers:
    - provider: sensenova
      model: sensenova-6.8-flash-lite
    - provider: openrouter
      model: google/gemini-2.5-flash:free
    - provider: nvidia
      model: minimax/minimax-m3:free
    - provider: sensenova
      model: glm-5.2

auxiliary:
  vision:
    provider: openrouter
    model: google/gemini-2.5-flash:free
  compression:
    provider: openrouter
    model: google/gemini-2.5-flash:free

vision:
  provider: openrouter
  model: google/gemini-2.5-flash:free

x_search:
  model: google/gemini-2.5-flash:free

moa:
  enabled: false                   # 免费层不支持 MoA
```

## 限流规避策略

1. **主模型选高配额**：sensenova-6.8-flash-lite（1500次/5h）作为主路由
2. **Fallback 避开低 RPM**：Gemini Free 5-15 RPM 仅作兜底，不主用
3. **定期清理死模型**：fallback 链中移除返回空内容或 429 的模型
4. **配额监控脚本**：`~/.hermes/scripts/sensenova-quota.py` 跟踪 Sensenova 调用次数
5. **OpenRouter 免费模型日限 50 次**：不要频繁依赖，仅作紧急 fallback
