# 模型 API 连通性与响应速度测试

当用户要求测试所有配置模型的 API 连通性和响应速度时，使用此方法。

## 推荐命令

用 Hermes 内置 `-z`（oneshot）模式，不启动 TUI，只打印最终回复：

```bash
START=$(date +%s%N)
hermes -z "回复'ok'即可" --model <MODEL> --provider <PROVIDER> --accept-hooks 2>&1
END=$(date +%s%N)
echo "耗时: $(( (END-START)/1000000 ))ms"
```

**各参数说明：**
- `-z "回复'ok'即可"` — oneshot 模式，最小化输出，只打最终回复
- `--model <MODEL>` — 目标模型名
- `--provider <PROVIDER>` — 目标 provider 名
- `--accept-hooks` — **必须加**，否则卡在 shell hook 确认提示，计时不准

## NVIDIA 特殊处理

NVIDIA provider 即使 config.yaml 已配 `api_key`，也需额外设环境变量：

```bash
export NVIDIA_API_KEY="nvapi-<key>"
```

否则报：`No usable credentials found for provider 'nvidia'. Set NVIDIA_API_KEY.`

## 已配置 Provider 清单（2026-08-02 当前状态）

| Provider | 模型 | Base URL |
|----------|------|----------|
| sensenova-deepseek | deepseek-v4-flash | https://token.sensenova.cn/v1 |
| sensenova-flash | sensenova-6.7-flash-lite | https://token.sensenova.cn/v1 |
| openrouter | openrouter/free | https://openrouter.ai/api/v1 |
| nvidia | minimaxai/minimax-m2.7 | https://integrate.api.nvidia.com/v1 |

当前 fallback 链：
```
deepseek-v4-flash (主)
  ↓ 失败
sensenova-6.7-flash-lite
  ↓ 失败
openrouter/free
  ↓ 失败
minimaxai/minimax-m2.7
```

## 2026-08-02 实测结果

| 顺序 | Provider | 模型 | 状态 | 响应耗时 |
|:---:|----------|------|:----:|:---:|
| 1 | sensenova-deepseek | deepseek-v4-flash | ✅ ok | 8.4s |
| 2 | sensenova-flash | sensenova-6.7-flash-lite | ✅ ok | 8.1s |
| 3 | openrouter | openrouter/free | ✅ ok | 17.7s |
| 4 | nvidia | minimaxai/minimax-m2.7 | ✅ ok | 18.3s |

## 注意事项

- 耗时是**端到端总耗时**（含 Hermes 启动、LLM 调用、等待响应），不是首 Token 延迟
- 单次测试有波动，如需精确数据可重复 3 次取平均
- OpenRouter 免费模型有配额限制（各模型约 200 req/天），测试过多可能触发 429
- sensenova 两个 provider 共用同一个 token.sensenova.cn 端点，可能互相占用限流
