# Fallback Chain 配置与诊断

## 配置结构

Fallback chain 定义在 `~/.hermes/config.yaml` 的 `fallback_providers:` 键下（顶层），同时 `model.fallback_providers:` 是主模型槽位的独立列表。两处都改才能覆盖所有场景。

```yaml
fallback_providers:
  - model: agnes-2.5-flash
    provider: agnes
  - model: sensenova-6.8-flash-lite
    provider: sensenova
  - model: kimi-k3
    provider: sensenova
  - model: deepseek-v4-flash
    provider: sensenova
  - model: LongCat-2.0
    provider: longcat
  - model: nvidia/nemotron-3-ultra-550b-a55b:free
    provider: openrouter
    final_score: 0.7
  # ... 更多 OpenRouter 免费模型
```

## 触发逻辑

1. **主模型失败**（超时/429/403/网络错误）→ 自动切到下一个 provider
2. **重试次数**：由 `agent.api_max_retries` 控制（默认 1）
3. ** rebuilt-message restart limit**：连续失败 1 次后停止重试，避免无限循环
4. **Turn 结束**：所有 fallback 耗尽后，记录 `reason=pending_tool_result` 并结束回合

## 速率限制陷阱（AgnesAI 免费版）

**现象**：`RateLimitError: 您已达到免费用户的 API 速率限制`
**原因**：AgnesAI 免费版有 TPM/RPM 滚动窗口限制
**应对**：
- 等待额度重置（通常 1 小时）
- 或配置更靠前的 fallback 模型（如 sensenova）
- **不要**把限流型模型放在 fallback 链前 3 位

## 验证当前使用的模型

```bash
# 查看最近 3 次对话实际使用的模型
grep "conversation turn" ~/.hermes/logs/agent.log | tail -3 | grep -oE "model=\S+ provider=\S+"

# 查看 API 调用详情（含延迟、token 用量）
grep "API call" ~/.hermes/logs/agent.log | tail -5
```

**输出示例**：
```
model=sensenova-6.8-flash-lite provider=custom
model=agnes-2.5-flash provider=custom in=32231 out=195 total=32426 latency=2.3s
```

## 常见故障模式

| 症状 | 原因 | 排查命令 |
|------|------|----------|
| 频繁 429 → fallback | 主模型限流 | `grep "RateLimitError" ~/.hermes/logs/agent.log` |
| fallback 链失效 | provider key 缺失 | `grep "HERMES_.*_KEY" ~/.hermes/.env` |
| 某个模型永远不被用到 | 排在限流型模型后面 | 调整顺序，把稳定模型放前面 |
| OpenRouter 免费模型 403 | 缺少 Hermes 身份头 | 见 `openrouter-model-management.md` |

## 调优建议

1. **稳定性优先**：把免费但稳定的模型（sensenova）放在前 3 位
2. **速度优先**：把低延迟模型（agnes-2.5-flash）放第一位
3. **避免陷阱**：推理模型（kimi-k3、LongCat-2.0）首 token 延迟 10-40s，不适合做快速失败位
4. **定期清理**：删除长期 403 的模型，避免浪费 fallback 尝试

## 修改流程

```bash
# 1. 备份
cp ~/.hermes/config.yaml ~/.hermes/backups/config.yaml.bak-$(date +%Y%m%d-%H%M%S)

# 2. 用 Python 编辑（patch 工具禁止直接改 yaml）
python3 << 'EOF'
import yaml
from pathlib import Path

p = Path.home() / ".hermes" / "config.yaml"
cfg = yaml.safe_load(p.read_text())

# 修改 fallback_providers（示例：在第二位插入新模型）
new_entry = {"model": "new-model", "provider": "new-provider"}
cfg["fallback_providers"].insert(1, new_entry)

with p.open("w") as f:
    yaml.safe_dump(cfg, f, allow_unicode=True, sort_keys=False)
EOF

# 3. 验证
grep -A 15 "fallback_providers:" ~/.hermes/config.yaml

# 4. 无需重启 gateway（热加载）
```
