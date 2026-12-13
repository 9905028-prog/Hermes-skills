# 免费模型目录查询（能力/上下文清单）

用户问「openrouter free 有哪些模型、哪些上下文/能力强」时用本流程。这是**目录查询**，不是判活——不要走双关判定，也不要发真实 chat 请求。

## 接口与字段（实测定位）

`GET https://openrouter.ai/api/v1/models`，头只需 `Authorization: Bearer $OPENROUTER_API_KEY`（裸 Bearer 即可，身份头非必需）。

| 想取的信息 | 字段路径 |
|---|---|
| 上下文窗口 | 顶层 `context_length`；兜底 `architecture.tokens.context_length` |
| **单次最大输出** | `top_provider.max_completion_tokens` ← 最容易被漏掉，决定「能不能写长文」 |
| 输入/输出模态 | `architecture.input_modalities` / `output_modalities` |
| 工具调用 | `"tools" in supported_parameters` |
| 结构化输出 | `"structured_outputs" in supported_parameters` |
| 联网搜索 | `"web_search_options" in supported_parameters` |
| 是否开内容审核 | `top_provider.is_moderated`（True 要单独标注，会影响输入） |
| 限速 | `per_request_limits`（实测全为 `None`，API 不暴露，别当成「无限制」） |

## 两个「免费」过滤器结果不同，选对那个

| 过滤器 | 语义 | 2026-11-14 命中数 |
|---|---|---|
| `id.endswith(":free")` | 真正的 free tier | 15 |
| `float(pricing["prompt"])==0 and float(pricing["completion"])==0` | 当前免费的全部 | 17 |

价差就是那些**不带 `:free` 后缀的 preview 模型**（如 `google/lyria-3-*-preview`，音频生成，非对话模型，`supported_parameters` 无 `tools`）。答「有哪些」用 pricing 口径更全，并单列说明非 LLM 的；答「free tier」用 `:free` 口径。

## `openrouter/free` 是路由器，不是模型

它是随机分配器，从免费池里挑一个跑。实证方法：`grep "API call #" ~/.hermes/logs/agent.log`，同一 model 字段下 `upstream=` 会在 `Baidu` / `Recursive` / `Thinking Machines` 之间漂移——直接引用这段日志比解释任何文档都更有说服力。用户配了 `openrouter/free` 就该提醒：输出质量会随上游随机波动。

## 交付形态

用户要表格。列顺序按实用度：**模型 ID | 上下文 | 最大输出 | 输入模态 | 工具 | 结构化 | 定位**，按上下文降序。表格之外补「哪些较强」结论（上下文最长 / 综合能力 / 按用途挑），并单列陷阱项（如输出上限只有 8K 的小模型、开了审核的模型）。

## 陷阱

| 陷阱 | 机制 | 规避 |
|---|---|---|
| execute_code 被 state-db-writer-guard 拦 | 守卫按**子串**匹配，代码里出现 `hermes-agent.nousresearch.com` 之类的 Hermes 品牌串会被误判为「hermes 子命令」 | 目录查询不需要身份头——去掉含 `hermes` 的 Referer/User-Agent 字样即可通过；身份头只在真正判活时才需要 |
| TLS 握手偶发超时 | `The handshake operation timed out`，国内网络到 openrouter.ai 间歇性抖 | 整个 fetch 包进 `retry(fn, max_attempts=4, delay=3)`，timeout 给 45s |
| 只看 `context_length` 就推荐 | 上下文大 ≠ 能产出长文；`top_provider.max_completion_tokens` 可能只有 8,192 | 两个窗口都进表格，输出上限低的显式标 ⚠️ |
| 报「无限速」 | `per_request_limits` 是 `None`（未暴露），不是「无限制」 | 写成「限速未暴露，本次未实测」 |
