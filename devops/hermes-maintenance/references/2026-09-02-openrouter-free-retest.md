# 2026-09-02 openrouter/free 回测

> 触发：用户要求将默认模型切换为 openrouter/free。此前 2026-08-04 实测 openrouter/free 耗时 53.1s（严重降速），需回测确认当前状态。
> 环境：macOS，Hermes Python 3.13.12，OpenRouter API key sk-or-v1-...

## 测试方法

直接 OpenAI client POST `/chat/completions`，非流式，max_tokens=500：

```python
client = OpenAI(api_key=..., base_url='https://openrouter.ai/api/v1')
resp = client.chat.completions.create(
    model='openrouter/free',
    messages=[{'role':'user','content':'用一句话介绍你自己，然后说1+1等于几。'}],
    max_tokens=500,
)
```

## 结果

| 项目 | 值 |
|------|----|
| 实际路由模型 | `minimax/minimax-m3:free` |
| 总耗时 | **6.1s** |
| finish_reason | stop |
| 输入 token | 175 |
| 输出 token | 22 |
| 回答内容 | "我是 MiniMax-M3，由 MiniMax 开发的 AI 助手。1+1 等于 2。" ✅ |

## 对比

| 时间 | 耗时 | 路由模型 | 结论 |
|------|------|----------|------|
| 2026-08-04 | 53.1s | 未知 | ❌ 严重降速 |
| 2026-09-02 | 6.1s | minimax-m3:free | ✅ 可用，适合主模型 |

## 配置变更

写入 `~/.hermes/config.yaml`（Python yaml.safe_load/dump）：

```yaml
model:
  default: openrouter/free
  provider: openrouter
  max_tokens: 8192
  context_length: 200000
  fallback_providers:
    - provider: openrouter
      model: z-ai/glm-5.2:free
      max_tokens: 8192
    - provider: openrouter
      model: deepseek-v4-flash
      max_tokens: 8192
    - provider: sensenova-deepseek
      model: deepseek-v4-flash
      max_tokens: 8192
```

Gateway 已 SIGTERM 重启，新 PID 94451，external-supervisor 自动拉起。

## openrouter/free 可用免费模型清单（2026-09-02 GET /models）

带 `:free` 后缀的免费模型（pricing 均为 0）：

| 模型 | 上下文 |
|------|--------|
| openrouter/free | 200K（动态路由） |
| inclusionai/ling-3.0-flash-fin:free | 262K |
| dots-studio/dots-3-note-preview:free | 512K |
| liquid/lfm-2.5-2.6b:free | 64K |
| nvidia/nemotron-3.5-lightning:free | 1M |
| thinkingmachines/inkling-small:free | 1M |
| poolside/laguna-s-2.1:free | 262K |
| thinkingmachines/inkling:free | 1M |
| poolside/laguna-xs-2.1:free | 262K |
| cohere/north-mini-code:free | 256K |
| z-ai/glm-5.2:free | 256K |
| nvidia/nemotron-3.5-content-safety:free | 128K |
| nvidia/nemotron-3-ultra-550b-a55b:free | 1M |
| minimax/minimax-m3:free | 1M |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | 256K |
| google/gemma-4-26b-a4b-it:free | 262K |
| google/gemma-4-31b-it:free | 262K |
| minimax/minimax-m2.7:free | 196K |
| nvidia/nemotron-3-super-120b-a12b:free | 262K |

> `openrouter/free` 是 OpenRouter 的"免费模型池"别名，实际路由到哪个模型会动态变化。当前（2026-09-02）路由到 `minimax-m3:free`（6.1s）。不同时间/不同账号可能路由到不同模型。

## 关键经验

1. **openrouter/free 速度不是固定的**：2026-08-04 测出 53s，2026-09-02 回测仅 6.1s。免费模型池的路由目标会变，不能凭一次测速下永久结论。
2. **max_tokens=500 比 50 安全**：用 max_tokens=50 做连通性测试时，部分模型输出被截断导致 finish_reason=length，被误判为"不可用"。验证模型可用性至少给 max_tokens=200。
3. **实际路由模型从 resp.model 读取**：`openrouter/free` 不保证每次路由到同一模型，`resp.model` 字段才是实际使用的模型名。

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-09-02 | 初始：openrouter/free 从 53s 到 6.1s 的回测数据 + 配置变更 + 免费模型清单 |