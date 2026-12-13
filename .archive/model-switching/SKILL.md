---
name: model-switching
description: "Verify Hermes model switches actually work."
version: 1.0.0
author: Hermes Agent (session-learned)
license: MIT
category: software-development
tags: [hermes, model, provider, switch, fallback, sensenova, deepseek, routing]
---

# Model Switching & Provider-Routing Diagnostics

Diagnose why a `hermes config set model.provider / model.default` "success" didn't actually change the model in effect, and verify whether a target model really works on a given provider.

---

## 🔴 Checkpoints

| Checkpoint | Trigger | Action |
|------------|---------|--------|
| **CP-1 After config change** | User just switched model via `hermes config set` | Run the silent-fail-open check below before telling the user "it's done" |
| **CP-2 After a routing error** | User reports "model didn't switch" or fallback banner appeared | Run the verification smoke test |
| **STOP on 404/403** | API returns `model route not found` / `404` / auth error | Do NOT patch model name blindly — the provider may not have the model at all. Check endpoint coverage. |

---

## 1. The "silent fail-open" problem

`hermes config set model.provider <p> && hermes config set model.default <m>` **prints ✓ even when the target model is unreachable on that provider**. Hermes falls back silently.

### Detection smoke test (do this every time)

```bash
hermes chat -m <target-model> -q "hi" --provider <target-provider> 2>&1 | head -20
```

Look for the banner:

- ✅ **No fallback banner** → model works
- ❌ **`🔄 Switched to fallback model: <target> via <intermediate> → <fallback>`** → target FAILED

Real example (2026-08-01):
```
🔄 Switched to fallback model: deepseek-v4-pro via custom → sensenova-6.7-flash-lite via sensenova-flash
```
Meaning: `deepseek-v4-pro` was routed to the `custom` placeholder provider (catalog lookup failed to match model → correct provider), `custom` 404'd, Hermes fell back all the way to flash.

---

## 2. Provider-routing failure

A model identifier may exist on **DeepSeek official API** and **OpenRouter**, but **not** on a third-party reseller. Hermes dispatches to the configured provider's endpoint, not the model's canonical home.

### Diagnosis recipe

1. Confirm `base_url` in `config.yaml` under `providers:<provider>:`
2. Probe the provider's `/models` endpoint with its API key:
   ```bash
   curl -s -H "Authorization: Bearer <key>" <base_url>/models | grep <target-model>
   ```
3. If missing → pick a provider that has it, or use the correct model name.

---

## 3. Known provider quirks

### `sensenova-deepseek` (token.sensenova.cn)

- Hosts `deepseek-v4-flash` but **not** `deepseek-v4-pro` (2026-08-01)
- `deepseek-v4-pro` → Hermes maps to `custom` placeholder → 404 → silent fallback
- **Fix**: use `deepseek-v4-flash` here, or switch to `deepseek`/`openrouter` for `-pro`

### Generic: model name ≠ provider name ≠ API identifier

- **Provider label** (`sensenova-deepseek`, `openrouter`, `deepseek`)
- **Provider config key** (YAML key under `providers:`)
- **API model identifier** (e.g. `deepseek-ai/deepseek-v4:free`)

Mismatch between #3 and what the endpoint actually serves = #1 silent-fail-open cause.

---

## 4. Fixing a failed switch

```bash
# Option A: switch to a provider that actually serves the model
hermes config set model.provider openrouter
hermes config set model.default deepseek-ai/deepseek-v4:free

# Option B: stay on provider, use a model it does serve
hermes config set model.provider sensenova-deepseek
hermes config set model.default deepseek-v4-flash

# Verify (must see NO fallback banner)
hermes chat -m <model> -q "hi" --provider <provider> 2>&1
```

### Cron-jobs side effect

`hermes config set model.*` warns about **unpinned cron jobs with stale snapshots**. After a switch:
```bash
hermes cron list
cronjob action=update job_id=<id> provider=<new> model=<new>
```

---

## 5. Verification checklist

- [ ] Smoke test fired with explicit `--provider`
- [ ] NO fallback banner in output
- [ ] Model identifier confirmed against provider's `/models`
- [ ] Fallback chain reviewed — target not listed as a fallback itself
- [ ] Affected cron jobs re-pinned

---

## 🚫 Anti-patterns

- ❌ Telling user "switched" after only `hermes config set` ✓ — config write succeeded but model may be unreachable
- ❌ Changing model name but leaving wrong provider
- ❌ Patching `config.yaml` with `patch`/`write_file` — blocked; must use `hermes config set`

---

## Version history

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-08-01 | Initial: silent fail-open detection, provider-routing diagnostics, sensenova-deepseek quirk |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 依赖工具不可用 | 命令执行报错或超时 | 检查依赖安装，使用备用方案 |
| 网络请求失败 | HTTP错误/连接超时 | 重试3次，退化为手动处理 |
| 权限不足 | PermissionError | 检查文件权限或提权方式 |

## 验证清单

- [ ] 前置条件已确认（依赖、权限、路径）
- [ ] 输入参数完整且格式正确
- [ ] 执行过程无异常错误

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-09-01 | 补充🔴检查点、🔴失败模式编码、🚫反例与黑名单、验证清单 |
