# 上下文窗口与压缩阈值核对（config vs 模型真实窗口）

任务类：用户问「Hermes 的上下文/压缩阈值跟模型实际窗口是否一致」或要求检查已配置模型（主模型 + fallback 链）的窗口。结论必须基于源码验证 + 官方文档，不凭推测。

## 步骤

1. 读 config.yaml：`model.context_length`（显式覆盖，只作用于默认模型）、`model.max_tokens`、`compression.threshold`、`fallback_providers` 全列表。
2. 逐模型查官方窗口：主模型/fallback 各一条 web_search（HF 模型卡、厂商 docs、OpenRouter 端点页）。区分「模型名义窗口」和「端点实际 cap」（free 端点常低于名义值，如 1M 模型 free 档 262K）。
3. 本地装 Hermes 是 editable 安装：源码在 `~/.hermes/hermes-agent/`（venv 里 `__editable__.hermes_agent*.pth` 指向）。验证行为前 grep 关键常量/函数，不凭记忆改配置：
   - `agent/context_compressor.py`：`_SMALL_CTX_WINDOW_LIMIT`、`_SMALL_CTX_THRESHOLD_PERCENT`、`_compute_threshold_tokens`、`resolve_model_threshold`、`_model_threshold_key_rank`
   - `agent/model_metadata.py`：`get_model_context_length` 解析顺序（config 覆盖 > 持久缓存 > 端点探测 > 硬编码默认 > 256K 兜底）
   - `agent/agent_init.py`：`_scope_context_length_to_default_runtime`（config 覆盖何时被套用到活跃模型）
4. 算实际触发点，按公式报给用户，别用「窗口 × 阈值」的近似。
5. 改动走 hermes-config-optimization 主流程（备份 → 单维度改 → 验证 → 按热加载情况决定是否重启）。

## 核心规则（源码实测）

- **触发点 = `(context_length − max_tokens) × 实际阈值`**，max_tokens 会从输入预算中预留。大窗口模型别用 窗口×阈值 估算。
- **小窗口地板**：窗口 < `_SMALL_CTX_WINDOW_LIMIT`（512,000）的模型，实际阈值强制 = `max(配置值, _SMALL_CTX_THRESHOLD_PERCENT)`（0.75），raise-only。`compression.model_thresholds` 写低于 0.75 的值会被拉回 0.75 —— 给小窗口模型「设更低阈值提前压缩」不可行，回复用户时直接说明此约束而非照配。
- **`model.context_length` 不套用到 fallback**：`_scope_context_length_to_default_runtime` 只在「活跃模型 == 配置的默认模型且同 route」时保留 config 覆盖；fallback 切换后该值被丢弃，按 fallback 模型自己的真实窗口重新解析（查持久缓存 `~/.hermes/context_length_cache.yaml`、端点探测、硬编码默认）。
- **`model_thresholds` 匹配**：key 对模型名做子串匹配、最长 key 赢；`"<provider>:<substr>"` 形式可限定 provider（scoped key 同长时优先）。
- **两层压缩**：agent compressor（in-loop，按上式触发）+ gateway session hygiene（固定 85% 窗口，len(history)≥4，兜底）。

## 按模型指定压缩阈值（`compression.model_thresholds`）

全局 `compression.threshold` 影响所有模型，但小窗口模型有 0.75 地板。对特定模型指定阈值用 `compression.model_thresholds`：

```yaml
compression:
  threshold: 0.75                    # 全局默认（小窗口模型的地板）
  model_thresholds:
    "agnes:3.0": 0.5                 # scoped key: provider:substring，限定 provider
    "sensenova": 0.75                 # unscoped key: model name 子串匹配
```

匹配规则：key 对模型名做子串匹配、最长 key 赢；`"<provider>:<substr>"` 形式可限定 provider（scoped key 同长时优先）。

**何时用哪个**：全局 `threshold` 只改默认模型（活跃模型==默认模型时生效），小窗口 fallback 被地板拉回 0.75 不受影响；`model_thresholds` 按模型名精确控制，跨模型场景用它。

## per-model 窗口 pin（`model_overrides`）

`model.context_length` 是全局值，只在「活跃模型 == 配置的默认模型」时生效，所以它无法给 fallback 链或按频道路由的模型分别设窗口。逐模型指定用 `model_overrides`：

```yaml
model_overrides:
  agnes:
    agnes-2.5-flash: { context_window: 524288 }
    agnes-3.0-flash: { context_window: 524288 }
```

解析时机：`model_overrides` 是 `get_model_context_length` 解析顺序里的 **step 0b**，先于 models.dev catalog 查表和任何网络探测（`agent/model_metadata.py::_config_override_context_length`）。`_default` 只是 fill-gap，不会顶掉 catalog 已有数据。

**provider 键必须用运行时 provider 标签，不是 config.yaml 里的 provider 名**：在 `providers:` 下定义的命名 custom provider（如 `agnes`、`longcat`），`resolve_runtime_provider` 返回的 runtime 标签是 `custom`（source=`pool:custom:<name>`，可复现验证：`hermes-agent/.venv/bin/python -c "from hermes_cli.runtime_provider import resolve_runtime_provider; print(resolve_runtime_provider(requested='<name>'))"`）。step 0b 调的是 `_override_context_window('<runtime 标签>', model)`，只写 `model_overrides.<config provider 名>.<model>` 会静默落空——日志仍打 `Could not detect context length ... falling back to 256,000`，但代码和 yaml 都「看起来正确」。修法是两个键都写（双保险，写错一个不影响另一个）：

```yaml
model_overrides:
  agnes:      # config 里的 provider 名（CLI/配置面走这条路时命中）
    agnes-3.0-flash: { context_window: 524288 }
  custom:     # 运行时标签（gateway/agent 运行路径走这条路，必命中）
    agnes-3.0-flash: { context_window: 524288 }
```

验证（venv python，非 `-I` shim）：`hermes-agent/.venv/bin/python -c "from agent.models_dev import _override_context_window as f; print(f('custom','<model>'))"` 应返回 pin 的值，`None` 即 `custom` 键没写对；再 grep 最新 agent.log 确认 `Could not detect context length` 不再打印该模型。

**`model_overrides` 的合法键只有**：`context_window`、`supports_tools`、`supports_vision`、`supports_reasoning`、`model_family`。输出长度不在其中——`agent.max_tokens` 是全局单值，没有 per-model 覆盖位。用户问「能不能给某个模型单独配输出长度」时，按源码键表回答，别编造 `max_tokens`/`max_output_tokens` 之类的模型级键。

**验证门**：改完 grep `agent.log` 里的 `Could not detect context length`。该告警会带出落到 256K 的模型名——若它打印的是你刚配了 `model_overrides` 的模型，说明 override 键没命中（核对 model id 大小写，以及实际走的是 `providers` 里的 provider 名还是自定义 provider 名）；若它打印的是别的模型（如 compression 辅助模型），则你的 override 可能已生效，属另一条解析路径的告警，需分别处理。

## 易错点

- **agent.log 里 `Could not detect context length ... Set model.context_length in config.yaml to override` 的建议对非默认模型是错的**：`model.context_length` 只作用于默认 runtime（见上文）。该模型是 fallback 或按频道路由模型时，必须改 `model_overrides` 而不是照日志提示加 `model.context_length`。
- **别为了验证配置解析去执行 Hermes 源码**：优先直接 grep 源码。硬要跑的话，`hermes` shim（`~/.local/bin/hermes`）内嵌的 python 路径可 grep 出来，但该解释器以 `-I` 隔离模式启动、剥离 site-packages，`ruamel` 等依赖会 `ModuleNotFoundError`——读源码比重建 import 环境快得多。
- **命名 provider 的 context pin 必须双写到 `custom` 键**（见「provider 键必须用运行时 provider 标签」）；只写 config 里的 provider 名会静默落空，日志打 `Could not detect context length ... falling back to 256,000`，且 yaml/代码都对，极易误判为「配置已生效」。
- 名义 1M 的模型在 OpenRouter free 端点实际 cap 常是 256K–262K，核对要落到端点页而非模型卡。
- 用户配 512K 但模型实际 1M = 偏保守安全；反向（配得比真实窗口大）会撞 provider 400，须提醒。
- 查不到 free 端点 cap 时标「待查」，不要拿名义值顶替。
