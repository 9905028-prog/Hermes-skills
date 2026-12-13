# AgnesAI 免费套餐限制

## RPM 限制（2026-09-23 下调后）

| 模型类型 | 免费用户 | 企业用户 | Token Plan |
|----------|----------|----------|------------|
| 文本模型 | **10 RPM** | 20 RPM | 1000 RPM |
| 图片模型 (1K) | 10 RPM | 40 RPM | 100 RPM |
| 图片模型 (2K) | 5 RPM | 20 RPM | 80 RPM |
| 视频模型 | 1 RPM | 2 RPM | 5 RPM |

> 来源：[AgnesAI Token Plan FAQ](https://wiki.agnes-ai.com/zh-Hans/docs/tokenplan)

## 配额限制

- **免费用户**：无每日/每月总量限制，仅 RPM 限制
- **Token Plan**：有每 5 小时和每周的请求次数配额（Starter/Plus/Pro 三档）

## Hermes 配置影响

Hermes 工具调用时并发请求容易触发 RPM 限制：

- 单次对话工具调用密集时，峰值可达 7-9 次/分钟
- 触发 429 后自动 fallback 到 sensenova-6.8-flash-lite
- 限速窗口过后（约 60-90 秒）自动恢复

## 判读规则

| 错误码 | 含义 | 处理 |
|--------|------|------|
| 429 | RPM 限速 | 等待窗口重置，fallback 已自动处理 |
| 401 | Key 失效 | 更新 config.yaml 中的 api_key |
| 403 | Key 权限不足 | 检查 key 类型（免费/企业/Token Plan） |

## Key 类型说明

AgnesAI 支持三种 key 类型，限制池独立：

| 类型 | 前缀 | 限制池 |
|------|------|--------|
| 免费 Key | `wk-...` | 免费 RPM 池 |
| 企业 Key | `wk-...` | 企业 RPM 池 |
| Token Plan Key | `wk-...` | Token Plan RPM + 配额池 |

> 同一类型多个 key 共享限制池，创建多个 key 不会增加 RPM。

## 常见误区

- **误区**：「429 是配置错误」→ **正解**：免费套餐 RPM=10，高频调用必然触发，fallback 机制已处理
- **误区**：「key 失效导致 gateway 停摆」→ **正解**：gateway 可能通过 ekkostudio 代理或其他缓存 key 继续工作
- **误区**：「keychain key 与 config.yaml key 必须一致」→ **正解**：gateway 读 config.yaml，keychain 仅用于 terminal 调试
