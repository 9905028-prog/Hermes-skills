# 2026-08-04 模型速度测试

## 测试方法

- 使用 `hermes -m <model> --provider <provider> -z "1+1等于几？" --safe-mode --ignore-user-config`
- 记录总耗时（含 Gateway 冷启动，约 13s）
- 测试环境：Windows 10，Hermes v0.20.0

## 结果

| 模型 | Provider | 总耗时 | 首Token(估) | 回复内容 | 状态 |
|------|----------|--------|-------------|---------|------|
| deepseek-v4-flash | sensenova-deepseek | 13.8s | ~1s | "2" | ✅ 最快 |
| minimaxai/minimax-m2.7 | nvidia | 14.7s | ~2s | "2" | ✅ 快 |
| sensenova-6.7-flash-lite | sensenova-flash | 18.0s | ~5s | "2。" | ✅ 偏慢 |
| openrouter/free | openrouter | 53.1s | ~40s | "1+1等于2。" | ⚠️ 非常慢 |

## 与前次测试对比（2026-07-24）

| 模型 | 2026-07-24 | 2026-08-04 | 变化 |
|------|-----------|-----------|------|
| deepseek-v4-flash | ~15s | 13.8s | 略快 |
| sensenova-flash-lite | ~15s | 18.0s | 变慢 |
| minimax-m2.7 | ~15s | 14.7s | 持平 |
| openrouter/free | ~5s(模型) | 53.1s | **大幅变慢** |

## 结论

1. **openrouter/free 严重降速**（53s），建议调整 fallback 链顺序或替换
2. 当前主模型 deepseek-v4-flash 速度正常（13.8s）
3. sensenova-flash-lite 相比 7 月测试变慢约 3s
4. 建议 fallback 链：deepseek-v4-flash → minimax-m2.7 → sensenova-flash-lite