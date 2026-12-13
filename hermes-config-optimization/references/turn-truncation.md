# 输出截断与长会话无可见输出排查

诊断 `No visible answer was produced` / `finish_reason='length'` 类问题：模型产出了 reasoning 但没有可见正文。与上下文窗口大小和压缩机制无关（那部分见 `context-compression.md`），根因是 output token 预算被 reasoning 占满、或长会话上下文压力导致模型无法完成输出。

## 触发条件（源码：`agent/turn_truncation.py:314`）

```python
(partial_response or _CEILING_NO_TEXT, reason, False)
```

**只有当 4 次续写全部产出「零可见文本」时才显示**——模型每次都写了 reasoning 但没写任何正文。如果只是输出被截断但已有部分内容，显示的是 `partial_response`（已有内容 + 截断提示），而不是 `_CEILING_NO_TEXT`。

## 诊断流程

### 1. 确认故障平台和日志位置

错误文本可能是用户从某个平台复制到其他平台的**转发文本**，不是本会话产生的。

```bash
# 搜提示文案出现的位置和 platform 字段
# 例：platform=wecom 但报错内容描述的是 weixin 端问题
# → 说明用户把 weixin 端错误转发进 wecom 问，实际故障在 weixin
```

### 2. 查该会话的逐请求 token 轨迹

```bash
# 确认实际运行模型和 session id
grep "platform=<platform>" ~/.hermes/logs/agent.log | grep "conversation turn" | tail -3

# 该会话逐请求的 in/out tokens，找突然暴涨的请求
# in 逼近上下文窗口、out 暴涨（>2000）是典型截断前兆
```

### 3. 确认压缩是否触发过

```bash
grep "<session_id>" ~/.hermes/logs/agent.log | grep -iE "compact|split|pre_flush|threshold"
# 无输出 = 压缩从未触发，会话一直在膨胀
```

### 4. 检查会话 history 长度

```bash
grep "<session_id>" ~/.hermes/logs/agent.log | grep -oE "history=[0-9]+" | tail -3
# history > 100 且 input > 100K = 会话已严重膨胀
```

### 5. 排查模型抖动

```bash
grep "<model_name>" ~/.hermes/logs/agent.log | grep -oE "latency=[0-9.]+s" | sort -t= -k2 -n | tail -5
# 有 >5s 的延迟记录 = 模型端有问题，可能是长输出/长上下文时抖动的诱因
```

### 6. 检查 channel_override 的 provider

```bash
python3 -c "
import yaml, json
c=yaml.safe_load(open('$HOME/.hermes/config.yaml'))
print('override =', json.dumps(c['platforms'].get('<platform>',{}).get('channel_overrides',{}), ensure_ascii=False))
"
# 检查 provider 字段：provider=custom 表示用全局 base_url（可能是商汤）
# 无 provider 或 provider=agnes 才是 agnes 端点
```

## 修复决策

| 情况 | 动作 | 说明 |
|------|------|------|
| 会话 history > 100 且 input > 100K | **`/new` 重置会话** | 根治，不需要改配置。长会话膨胀到接近压缩阈值但未触发（75%×512K≈384K），实际可用空间已被吃掉 |
| 模型近期有 >5s 延迟记录 | **切换 channel_override 模型** | 抖动模型在长上下文场景下更容易 reasoning 占满预算。切换到已验证稳定的模型（如 agnes-2.5-flash） |
| 全局 `reasoning_effort: low` + 长文任务 | **考虑降到 `none`** | 代价：模型不再输出推理过程，复杂任务质量可能下降。适合简单问答场景，不适合长文写作/代码生成 |
| 只想关某个模型的 thinking、不动其他模型/渠道 | **`agent.reasoning_overrides: {<model>: false}`** | per-model 精准开关，优先级高于全局 `agent.reasoning_effort`（源码 `resolve_per_model_reasoning_effort`，YAML False = disabled，键名容忍拼写变体）。比全渠道换模型精准、比全局关安全。⚠️ 前提是 provider wire 实际消费该参数：custom OpenAI 兼容 provider 可能被 `_supports_reasoning_extra_body` 门控拦在 wire 外，关不掉 vendor 侧 thinking——先验证再依赖此键 |
| 压缩阈值 0.75 导致长会话不压缩 | **调低 `context_compression.threshold`** | 例：改到 0.55。代价：压缩会丢上下文细节，压缩次数增加 |

**优先级**：`/new` > 切模型 > 降 reasoning > 调阈值。

## 验证

### 运行时验证

```bash
# 重启后确认新会话正常
tail -f ~/.hermes/logs/agent.log | grep "turn ended"

# 确认模型响应正常（无 >5s 延迟）
tail -f ~/.hermes/logs/agent.log | grep -oE "latency=[0-9.]+s" | tail -5

# 确认新会话 id 已重置（不是沿用旧会话）
grep "platform=<platform>" ~/.hermes/logs/agent.log | grep "conversation turn" | tail -1 | grep -oE "session=\S+"
```

### 配置验证（不能只看静态值）

配置写入后**必须用真实解析路径验证**，不能只看 `yaml.safe_load` 读到值就宣称生效：

```python
# ~/.hermes/cache/scratch/verify_agnes_ctx.py
import os, sys
os.environ.setdefault("HERMES_HOME", os.path.expanduser("~/.hermes"))
sys.path.insert(0, os.path.expanduser("~/.hermes/hermes-agent"))

# 验证 get_model_context_length 直接解析
from agent.model_metadata import get_model_context_length
ctx = get_model_context_length("<model_name>")
assert ctx == 524288, f"context_length={ctx}, expected 524288"

# 验证横幅解析路径（_format_session_info）
from gateway.run import GatewayRunner
gw = GatewayRunner()
from gateway.session import SessionSource
from gateway.config import Platform
for plat, model in [(Platform.WEIXIN, "<model>"), (Platform.FEISHU, "<model>")]:
    banner = gw._format_session_info("reset", plat, SessionSource(
        platform=plat, chat_id="test", chat_name="test", thread_id="",
        user_name="", user_id="", role="dm", internal=False))
    assert "524K" in banner, f"{plat}: no 512K in banner: {banner}"

# 验证 max_tokens 注入
# model.max_tokens=65536 已是配置默认值
# 关键路径：agent_init.py 读取 → 注入 agent.max_tokens → chat_completions.py 注入请求
```

**陷阱**：横幅显示 `(config)` 表示直接来自 `config.context_length`，`(detected)` 表示走在线探测。`detected` 值受网络影响（商汤 262K 就是探测值），与 `config.context_length` 是两条路径。

## 常见坑

`hermes config set` 对含点号的模型名有 bug（实测）：把 `agy` 当 3 层路径而非 1 层，导致 `agy` 被误写成 `agy`。用 Python `yaml.safe_load/dump` 直接改，改后 `yaml.safe_load` 校验 JSON 结构确认写入层级正确。

**提修复方案前先 grep 证伪字段**：声称的每个 config 键（`reasoning_overrides`、`max_continuations` 之类）先 `grep -rn "<key>" ~/.hermes/hermes-agent/` 确认有消费代码再写进方案。凭空编造的字段名（如源码里不存在的 `max_continuations`；续写上限 4 次是 `turn_truncation._continue_text` 写死的 `n < 4`，不是可调配置）会被用户核实后打脸。

**拉大 `max_tokens` 前先核实 vendor 真实输出上限**：`max_tokens` 只是请求值；provider 实际 cap 更低时拉大无效甚至 400。查法：`~/.hermes/models_dev_cache.json` 搜模型 id 的 `limit.output`，或 `GET <base_url>/models`。reasoning 模型 thinking 吃光输出预算时，拉大 `max_tokens` 往往只是让 thinking 继续吃——对症的是关 thinking（`reasoning_overrides`）或换非 reasoning 模型，不是放大总池子。

**⚠️ config 顶层重复键是死配置**：`reasoning_effort` 同时出现在 config.yaml 顶层和 `agent:` 段时，只有 `agent.reasoning_effort` 生效（`/reasoning` 命令也写入此键）；顶层那份读配置时别当真，删掉无害但非必需。

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.0 | 2026-09-23 | 初始版本 |