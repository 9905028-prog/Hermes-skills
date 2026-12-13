# 模型响应延迟基准测试

来源：session 2026-07-21（Hermes v0.19.0 升级后实测）
环境：Windows 10 Git Bash，Hermes Gateway 热启动

## 测试方法

```bash
# 热启动（Gateway 已运行）
start=$(date +%s%N)
hermes chat -q "hello" --provider X --model Y 2>&1 | tail -4
end=$(date +%s%N)
echo "Result: $(( (end-start)/1000000 ))ms"
```

**注意：** 首次测试可能含 Gateway 冷启动开销（~30s），需用热启动测纯 API 延迟。

## 当前可用模型延迟（v0.19.0）

| Provider | Model | 响应时间 | 评级 |
|----------|-------|---------|------|
| sensenova-flash | sensenova-6.7-flash-lite | 15-16s | 🟢 主模型 |
| sensenova-deepseek | deepseek-v4-flash | 14-15s | 🟢 最快 |
| nvidia | minimaxai/minimax-m2.7 | 15s | 🟢 fallback |
| nvidia | stepfun-ai/step-3.7-flash | 19s | 🟡 稍慢 |
| openrouter | openrouter/free | 25-34s | 🔴 慢 |
| custom | glm-4-flash | >60s 超时 | ❌ 已删除 |

## 延迟影响因素

- **服务端推理速度**是主要瓶颈（占 90%+），Hermes 代码改动影响 <5s
- 冷启动测试含 Hermes 启动开销（30s+），不能与热启动直接对比
- 不同 provider 的 base_url 距离影响延迟

## 延迟优化建议

1. 换更快的模型（claude-3.5-sonnet / gpt-4o）
2. 用国内直连 API（不走中转）
3. 关闭压缩 `compression.threshold: 0.95`（对话短时省 3-5s）
4. Web UI 流式响应体感比 CLI 快

## 对比基准

| 模型 | 2026-07-15 (v0.18.2) | 2026-07-21 (v0.19.0) | 变化 |
|------|---------------------|---------------------|------|
| sensenova-flash-lite | ~12-17s | 15-16s | 持平 |
| deepseek-v4-flash | ~14-18s | 14-15s | 略快 |

v0.19.0 是稳定性积累型升级，未针对响应速度优化。
