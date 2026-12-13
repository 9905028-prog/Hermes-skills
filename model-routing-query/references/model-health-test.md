# 模型健康测试流程

## 测试目的

验证各模型配置是否可正常响应，用于排查「模型不可用」「模型不工作」等问题。

## 标准测试脚本

使用独立脚本 `/Users/zhangqing/workspace/test_models_v5.py`（已从本次会话固化）。

**关键参数：**
- `max_tokens=100`：足够大避免截断误判为空响应（<50 时部分模型因 reasoning 输出占满 token 导致 content=None）
- `temperature=0.1`：固定值，kimi-k3 除外（它不支持 temperature 参数）
- 每模型间隔 1 秒：避免 sensenova 等共享 key 触发速率限制
- openrouter/free 正常工作：日志显示 QQ 端持续使用，响应正常；若测试返回 None，检查 max_tokens 是否足够

## Provider 特需处理

| Provider | 特殊处理 | 原因 |
|----------|----------|------|
| openrouter | `extra_headers={"HTTP-Referer": "..."}` | 部分免费模型需 Referer 验证 |
| sensenova | 共享 key，需间隔测试 | 多模型共用同一 key 触发 TPM/RPM 限制 |
| kimi-k3 | 不传 `temperature` | 该模型不支持此参数，传入会 400 |
| nvidia | `default_model` 预配置在 provider 块 | 全局默认模型修改时需同步改 `model.default` 和 `model.provider` |

## 判定标准

| 状态 | 判定条件 |
|------|----------|
| ✅ 正常 | 返回非空 content，finish_reason=stop |
| ⚠️ 异常 | 返回空 content 或内容不相关 |
| ❌ 失效 | 401/403（key 失效）、404（模型不存在）、429（速率限制） |

## 已知失效模型（2026-11-05 核验）

| 模型 | 错误 | 建议 |
|------|------|------|
| `thinkingmachines/inkling-small:free` | 404 | 已下线，已移除 |
| `thinkingmachines/inkling:free` | 404 | 已下线，已移除 |
| `kimi-k3` (sensenova) | 429 速率限制 | 共享key配额易耗尽，建议移除或申请独立key |
| `dots-studio/dots-3-note-preview:free` | 空响应 | 已移除 |

## 已验证正常模型（2026-11-21 更新）

| 模型 | 状态 | 响应时间 | 备注 |
|------|------|----------|------|
| `agnes-2.5-flash` | ✅ | 0.7-1.1s | 飞书主模型 |
| `agnes-3.0-flash` | ✅ | 8-26s | 企微主模型 |
| `sensenova-6.8-flash-lite` | ✅ | 3-6s | 原全局默认 |
| `LongCat-2.0` | ✅ | 1.7-3.3s | Fallback #2 |
| `openrouter/free` | ✅ | 1-34s | QQBot主模型 |
| `nvidia/nemotron-3-ultra-550b-a55b` | ✅ | 3.2s | 全局默认（2026-11-21 起） |
| `nvidia/nemotron-3-nano-omni-30b` | ✅ | 2.1s | Fallback #3 |
| `deepseek-v4-flash` | ⏳ | 1.9s | 临时限速后可恢复 |

## NVIDIA Provider 注意事项

- `discover_models: true`：新模型自动出现在目录，无需手动更新配置
- `default_model`：provider 块内预配置的默认模型名，修改全局默认时需同步更新 `model.default`
- 未授权模型快速返回 404（~3-6s），已授权但服务端挂起则 HTTP 000 超时（≥150s）
- 区分法：**404 快 = 未授权，000 慢 = 服务端不可用**

## Fallback 链维护建议

定期（每月）运行健康测试，移除持续失效的模型：

```bash
# 编辑 fallback 链
hermes config set fallback_providers '[
  {"model": "nvidia/nemotron-3-ultra-550b-a55b", "provider": "nvidia"},
  {"model": "sensenova-6.8-flash-lite", "provider": "sensenova"}
]'
```

**注意**：`fallback_providers` 是列表，修改前需读回完整结构再编辑，避免覆盖其他条目。

## 速率限制缓解

sensenova 系列模型（kimi-k3、deepseek-v4-flash）共用同一 API key，高并发时易触发 429。

**解决方案：**
1. 申请独立 API key（按模型分离）
2. 降低 fallback 优先级，让主模型承担更多负载
3. 测试时加间隔（`time.sleep(1)`）避免快速连续请求
