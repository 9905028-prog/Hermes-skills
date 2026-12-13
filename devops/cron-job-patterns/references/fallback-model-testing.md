# Fallback 模型测试注意事项

> 来源：2026-09-01 会话实践

## 关键教训：max_tokens 不能太小

### 问题
测试 fallback 模型时，使用 `max_tokens=50` 会导致部分模型返回 `finish_reason=length` 且内容为空，**误判为不可用**。

### 实测对比
| max_tokens | openrouter/free | deepseek-v4-flash | LongCat-2.0 |
|------------|----------------|--------------------|-------------|
| 50 | ❌ 空内容，误判为不可用 | ⚠️ reasoning-only | ⚠️ reasoning-only |
| 200 | ✅ 正常输出 | ✅ 正常输出 | ✅ 正常输出 |
| 500 | ✅ 正常输出 | ✅ 正常输出 | ✅ 正常输出 |

### 正确做法
```python
# 测试 fallback 模型时，max_tokens 至少设为 200
payload = json.dumps({
    "model": model,
    "messages": [{"role": "user", "content": "Hi"}],
    "max_tokens": 200  # 不要小于 200
}).encode()
```

### 误判案例
- `deepseek-v4-flash`：max_tokens=50 时返回空内容 → 误判为"只出 reasoning"
- `LongCat-2.0`：同上
- `openrouter/free`：同上

实际测试时这些模型都正常工作，只是 max_tokens 太小导致截断。

## 模型可用性判断标准

不应只看 `finish_reason`，还要看 `content` 长度：
- `finish_reason=length` + content 非空 = 模型可用，只是输出较长
- `finish_reason=length` + content 为空 = 真正的问题

## 参考
- `hermes-agent` skill 的 model-testing-verification.md 也记录了此坑
