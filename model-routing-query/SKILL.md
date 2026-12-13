---
name: model-routing-query
version: 1.0
author: Hermes Agent
license: MIT
description: "查询/修改渠道模型与 fallback 链。触发：渠道模型配置、channel_overrides、模型路由验证"
tags:
  - model
  - routing
  - config
related_skills:
  - hermes-config-optimization

supporting_files:
  references/agnes-free-tier.md: AgnesAI 免费套餐 RPM 限制、配额规则与常见误区详解
  references/model-health-test.md: 批量模型健康测试流程与判定标准
  references/response-speed-test.md: 模型响应速度测试方法与判读标准
---

## When to Use

用户问「当前默认模型是什么」「各平台用哪个模型」「渠道模型配置」「cli/qq/微信/企微/飞书首选模型」「X 模型是否可用」。

# 模型路由查询

回答「当前各平台默认首选模型是什么」。**结论先行**，不列配置过程。

## 数据源（唯一真值）

`~/.hermes/config.yaml`

- 全局默认：`model.default` + `model.provider`（所有未命中 override 的会话回落到这里）
- 平台 override：`platforms.<name>.channel_overrides`，键为群/用户 ID
- fallback 链：`providers` 下各 provider 的 `models` 列表（第 360-385 行附近）

## 各平台当前配置（2026-11-21 核验）

| 平台 | 首选模型 | provider | 命中条件 |
|---|---|---|---|
| CLI（全局默认） | nvidia/nemotron-3-ultra-550b-a55b | nvidia | 2026-11-21 已改 |
| QQ | openrouter/free | openrouter | 群 `8C22180E59430270EF11ED22DF17DE0F` |
| 微信 | nvidia/nemotron-3.5-bolt-e4b | nvidia | 群 `o9cq80ylG83jweCSITObdlwWhugI@im.wechat` |
| 企微 | agnes-3.0-flash | agnes-30 | 用户 `GaoChao` |
| 飞书 | agnes-2.5-flash | agnes | 群 `oc_01105733b44b5e4857abdb33f6b35591` |

> 配置会变。回答前先 `hermes config get model` + 读 `platforms` 段确认未过期。

## 验证纪律（关键）

config 读回 ≠ 生效。用户反馈「好像没变」时，去 `~/.hermes/logs/agent.log` grep：

```
conversation turn platform=<x> model=<实际模型>
```

拿真实日志证据，不靠 config 声明。若 override 目标 == 全局默认，日志字段看不出差异，需开 runtime_footer 或换平台交叉对照。

**override 已指向 X 但平台实际跑 Y 时，先 grep fallback 行，别急着重写配置：**

```
grep "Fallback activated:" ~/.hermes/logs/agent.log | tail
# 形如：Fallback activated: deepseek-ai/deepseek-v4.1-flash → sensenova-6.8-flash-lite (sensenova)
```

这行是「为什么没跑到目标模型」的直接证据——目标模型调用超时/报错后被 fallback 兜底，不是配置没写对。遇到 config 已指向目标、日志却显示别的模型时，先找这行定位根因，不要重复写一遍相同配置。

## 模型可用性验证（判「可用」/「不可用」）

用户问「X 模型是否可用」时，结论先行，按三层证据给：

1. **配置确认**：`grep -n "model:" ~/.hermes/config.yaml` + 对应 provider 块（api_key/base_url）确认目标已配置。
2. **真实运行证据**：`grep "model=<x>" ~/.hermes/logs/agent.log | tail` 看成功行 `Turn ended: reason=text_response ... finish_reason=stop` / `API call #N: ... model=<x>`，以及 `RateLimitError` / `429` 行。成功行证明真实路径可用。
3. **API 正向验证**：裸调 provider endpoint。`/v1/models` 返回 HTTP 200 只证明 key+endpoint 有效、模型**在目录里**——不证明它能出词。必须再裸调 `/v1/chat/completions`，返回 content 且 `finish_reason:stop` 才算「可用」强证据。**裸调 HTTP 000 超时 = 服务端挂起，不是「可用」**；判「不可用」不能凭裸调 403/4xx 下结论，须真实路径或日志佐证。

### 批量模型健康测试

当用户要求「测试所有模型」「检查模型可用性」时，运行脚本：

```bash
cd ~/.hermes/installs/ff2b13d63cfa9054/environments/d23d2386865d46b591d0d4d6f62585c3/venv && \
  bin/python ~/.hermes/skills/model-routing-query/scripts/test-models.py
```

脚本会依次测试配置中的模型并输出汇总报告。详见 `references/model-health-test.md`。

**常见坑：**
- `max_tokens` 过小（如 10-20）会触发截断导致 content=None + finish_reason=length，这是截断不是模型故障；判「能出词」用 max_tokens ≥ 100 重发确认
- `kimi-k3` 不支持 `temperature` 参数，传入会 400
- sensenova 多模型共享 key，快速连续请求易触发 429，脚本已内置 1 秒间隔
- 部分 openrouter 免费模型已下线（404），需定期清理 fallback 链
- **openrouter/free 正常工作**：日志显示 QQ 端持续使用，响应正常；若测试返回 None，先检查 max_tokens 是否足够大（≥100）
- **AgnesAI 免费套餐 RPM 限制**：2026-09-23 起文本模型 RPM 从 30 下调至 10。高频工具调用时易触发 429，fallback 到 sensenova 是预期行为，非配置错误。区分法：**429 = 限速（等窗口重置）；401/403 = key 失效（需更新 key）**
- **config.yaml key 与 keychain key 不同源**：`providers.agnes.api_key` 存的是明文 `wk-...` 开头的 key，keychain 里 `HERMES_AGNES_KEY` 可能是 `sk-...` 开头（不同账户/用途）。gateway 启动时读 config.yaml，不走 keychain。**验证 key 时必须用 config.yaml 里的值，别用 keychain-env.sh 的变量**
- **key 失效但 gateway 仍工作**：裸调 `/v1/models` 返回 401 时，先查日志 `grep "model=agnes.*API call" ~/.hermes/logs/agent.log | tail` 确认 gateway 实际是否还在成功调用。gateway 可能持有关键启动时的有效 key 缓存，或通过 ekkostudio 本地代理转发（provider=custom 而非 provider=agnes）。区分法：**401 + 日志仍有成功调用 = key 刚失效/gateway 未重载或使用其他路径；401 + 日志无成功调用 = key 真失效，需更新**
- **用户主动提供 key 核对比对流程**：用户说「我的 key 是 X」时，先 curl 测试该 key 是否有效（`/v1/models`），再与 config.yaml 比对。若用户提供的 key 有效但 config.yaml 里是另一个失效 key，说明 gateway 实际用的是用户给的那个（可能通过 keychain 或 ekkostudio），需更新 config.yaml 使其一致。**不要假设用户提供的 key 就是 config.yaml 里的值**

## 改渠道模型（写配置）

**前置边界（硬性）：只有用户明确要求改模型才动手。** 诊断「平台没响应」时发现目标模型临时不可用（APIConnectionError / Connection error / 000 超时），是网络或服务端波动而非配置错误——报告现状 + 等恢复或靠 fallback 兜底，不主动替用户换模型。擅自改配置会覆盖用户已选定的模型，用户下次问「怎么变了」时只能回滚，属于越权操作。

用户要求「把 X 渠道/平台设为模型 Y」时，按序执行：

1. **先验模型名**：curl provider 的 `/v1/models`（key 获取：优先 `source ~/.hermes/scripts/keychain-env.sh && echo $HERMES_<PROVIDER>_KEY`，仅当 key 确实写在 `~/.hermes/.env` 时才用 `sed -n 's/^HERMES_<PROVIDER>_KEY=//p' ~/.hermes/.env`），确认 Y 在列表中。用户口述的模型名与列表不完全一致时（如说「6.8flash」但列表只有 -lite 版），选最接近的可用模型配置，并在回复中明确说明实际写的是什么、原名称不存在——不写不存在的模型名。
2. **写入**：`hermes config set platforms.<platform>.channel_overrides.<chat/user_key>.model <model>` 与 `.provider <provider>`，各跑一次。patch/write_file 工具对 config.yaml 会被安全守卫拒（"security-sensitive configuration"），一律走 `hermes config` CLI。
3. **重启 vs 热加载**：全局默认 `model.default` 修改后**必须重启 gateway** 才生效（gateway 启动时快照）；`channel_overrides` 由 gateway 每回合重新读 config.yaml，**无需重启**。不要混淆两类修改的生效方式。改完告知用户是否需要手动重启。
4. **验证**：`hermes config get <key>` 读回 + 下条消息处理后 grep agent.log `conversation turn platform=<x> model=<Y>` 拿日志实锤。

## 响应速度测试（性能验证）

用户问「X 模型响应快不快 / 延迟多少」时，按此流程（详见 `references/response-speed-test.md`）：

1. **先看日志**：`grep "model=<x>.*latency=" ~/.hermes/logs/agent.log | tail -20` 取最近 20 次成功调用的延迟，比裸调更反映真实体验。
2. **获取 key**：`source ~/.hermes/scripts/keychain-env.sh`（keychain service=hermes.secrets），不要读 `.env`——部分 key（如 HERMES_AGNES_30_KEY）只存 keychain。
3. **短请求基准**：`curl -w "%{time_total}"` 测 `/v1/chat/completions` 的 total time，连发 ≥10 次。
4. **统计**：中位数（波动大时比均值可靠）、均值、标准差。
5. **判读**：中位数 <1s 快；1-3s 正常；>5s 波动大需容忍。40% 请求出现 5-28s 延迟说明服务端不稳定，生产用需配 fallback。

> **关键纪律**：日志显示正常 + curl 测试失败 → 可能是 key 不同源或瞬时波动，不宣称模型不可用。以日志实锤为准。

### Hermes 内部日志测速（端到端延迟分解）

用户反馈「消息时间偏长」时，优先用 agent.log 拆解各环节耗时，不靠体感。按序 grep：

1. **模型推理耗时**：`grep "model=<x>.*latency=" ~/.hermes/logs/agent.log | tail -20`
   取 `API call #N: ... model=<x> ... latency=Xs` —— 模型端实际推理时间，通常占端到端耗时 90% 以上。
2. **端到端耗时**：`grep "response ready: platform=<x>.*time=Xs" ~/.hermes/logs/agent.log | tail -10`
   取 `gateway.run: response ready: platform=qqbot ... time=Xs` —— 从 QQ 入站到平台下发的总耗时。
3. **前置开销**：QQ 入站 → Turn Context → 模型 API 发起，通常 <1s（工具检查、模型元数据探测、Tool Deferral 各约 0.1s）。
   与模型推理耗时相减，即为平台下发耗时（通常 <0.1s）。

**典型数据（QQ + nvidia/nemotron-3.5-super-vl:free，2026-12-11）**：
| 轮次 | 前置开销 | 模型推理 latency | 端到端 time | 主耗时环节 |
|------|----------|------------------|-------------|------------|
| 第2条 | ~0.1s | 16.6s | 17.2s | 模型推理 |
| 第3条 | ~0.1s | 20.3s | 20.9s | 模型推理 |
| 第4条 | ~0.1s | 5.3s | 5.5s | 模型推理 |
| 第5条 | ~0.1s | 6.6s | 7.2s | 模型推理 |

> 模型推理是绝对主导项，优化应优先降低模型端延迟（如切 native NVIDIA API、配置 fallback），而非微调前置环节。

## 已知坑

- **平台级 provider override 会覆盖全局 STT provider**：`platforms.<platform>.channel_overrides.<chat_key>.provider` 在微信（weixin）等渠道上曾被设成 `nvidia`，导致全局 `stt.provider: sensevoice` 失效，本地语音转写（sensevoice）不生效，用户反馈「微信识别不了语音」。修复方式：通过 `hermes config unset platforms.<platform>.channel_overrides.<chat_key>.provider` 及 `.model` 移除冲突的覆盖；STT provider 统一由全局 `stt.provider` 控制，**不建议在平台 override 里写 provider**，以免互相覆盖。
- **execute_code 的 Python 环境不加载 keychain 变量**：`os.environ.get('HERMES_AGNES_30_KEY')` 返回 None。必须先 `source ~/.hermes/scripts/keychain-env.sh`（在 terminal 的 bash 里跑），再把 key 传进 Python。
- **`security find-generic-password -s <name>` 直接按 key 名查不到**：keychain 项存的是 `service=hermes.secrets` + `account=<VAR_NAME>`，必须 `security find-generic-password -s hermes.secrets -a HERMES_AGNES_30_KEY -w` 或走 keychain-env.sh。
- `openrouter/free` 是 provider 端点名，不等于底层模型名。被问「你是什么模型」时只说运行时标注，不脑补模型家族名。
- 全局默认若被改成与某平台 override 相同值，日志无法区分来源。
- **`hermes chat` 是评测金标准，但 gateway 在线时被 state-db-writer-guard 拦**（它打开/轮换 state.db WAL 世代，会顶掉 live 网关的 WAL inode，致 DeletedWalGenerationError）。被拦后**不重试、不换等价写法**（sqlite3 / python -c / cp 都被拦），改用上面的日志+curl 路径。
- **macOS BSD grep 不支持 `-P`**（Perl 正则），`grep -oP` 会静默返回空。读 `.env` 的 key 用 `sed -n 's/^HERMES_AGNES_KEY=//p' ~/.hermes/.env`（再 `tr -d '"\r'`）。
- **awk 的 `in`/`out`/`total` 是保留字**，不能当累加变量名（`awk: syntax error`）。统计日志字段求和用 python3 regex 累加，别用 awk。
- 裸调 `/v1/chat/completions` 验证时 `max_tokens` 给太小（如 10-20）会返回空 content + `finish_reason:length`，这是截断不是模型故障；判「能出词」用足够大的 max_tokens（≥100）重发确认。reasoning 模型（如 openrouter/free）内部思考过程会消耗 token，max_tokens=50 时可能全部用于 reasoning 导致 content=None。
- **全局默认模型修改需重启 gateway**：`model.default` 是 gateway 启动时快照，改后**必须重启**才生效。`hermes config set` 可写入但不热加载。告知用户需要手动操作。
- **NVIDIA(integrate.api.nvidia.com) 账号授权按模型划范围**：未授权模型快速返回 404 `Not found for account`（~3-6s，如 yi-large/gemma-3-4b-it）；已授权但服务端挂起的模型则 HTTP 000 超时（≥150s）。区分法：**404 快 = 未授权，000 慢 = 服务端不可用**。前者换账号/换模型，后者等恢复或配 fallback，两者都别当成配置错误去改 config。
- **配置已就位 ≠ 不用诊断**：用户说「把 X 设为平台默认」但 config 读回已指向 X 时，仍要查日志 fallback 行 + 裸调确认 X 真能出词——模型在列表但调不通（超时）时，配置再对也白搭，如实告诉用户「配置已就位但模型当前不可用」，别宣称已生效。
- **APIConnectionError（Connection error）是临时网络波动，不是配置错误**：诊断「模型没响应」先 grep `Fallback activated:` 看是否已兜底，再查后续同模型调用是否自愈（`API call #N: ... model=<x>` 成功行）。一次连接失败 ≠ 模型/配置坏了；不要因此改 config 或判模型「不可用」。
- **单次裸调失败 ≠ 模型不可用**：curl 测试返回 401/404/超时，但日志显示近期有成功调用时，**不能宣称「模型已失效」**。可能原因：① key 刚过期但 gateway 仍持旧缓存；② 测试用的 key 与 gateway 实际用的 key 不同源；③ 网络瞬时波动。正确做法：先 grep 日志确认实际使用情况，再下结论。用户纠正比自我宣称更可靠——若用户说「不对」，重新核查而非坚持原判。
- **快速连续发消息会导致流中断，虚高测速结果**：用户短时间内连发多条消息（间隔 <2s），Hermes 会中断前一条的 SSE 流（`stream_interrupt_abort` / `cancelled_attempt_late_connect`），客户端重建 + 模型重推，端到端耗时可从 5s 膨胀至 30s 以上。测速时要求用户逐条发送、间隔 ≥2s，否则测得的是「流中断重建时间」而非模型推理时间。
- **每条消息都有前置开销（≈0.1-0.5s）**：模型元数据探测（`Could not detect context length`）和 Tool Deferral（`tool_search activated ... 222 deferred`）对每条消息都执行。对「1」「2」「3」等极短消息，前置开销占比可达 5-10%，但模型推理仍是主导（>90%）。不必为缩减这 <1s 去关闭 Tool Deferral，收益极低。
- **QQ 平台走 OpenRouter 中间端点，非直连 NVIDIA 原生 API**：QQ 的 `nvidia/nemotron-3.5-super-vl:free` base_url 为 `https://openrouter.ai/api/v1`，经 OpenRouter 转发，推理 latency 3.4s-24.4s 波动大。若用户要求 QQ 端更低延迟，可为 `platforms.qqbot.channel_overrides.<chat_id>` 写入 NVIDIA 原生 endpoint（`https://integrate.api.nvidia.com/v1`）的 channel_overrides，绕过 OpenRouter 中间层。
- **推理模型（Nemotron 等）需 max_tokens ≥ 100**：这类模型内部 `reasoning_content` 会消耗 token，max_tokens 过小（如 10-20）会全部用于推理过程导致 content=None。裸调验证或配置 max_tokens 时，给足 ≥100，避免误判模型「空响应」。

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 参数/输入确认完成 | 输入无效 → 停止，要求用户澄清 |
| Phase 2 | 核心操作执行完成 | 执行失败 → 触发 fallback 路径 |
| Phase 3 | 输出/结果交付 | 输出为空或异常 → 停止，报告错误 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 命令/工具不可用 | command not found / exit != 0 | 降级到替代命令；仍失败则报告用户 |
| 网络/API 请求超时 | timeout / connection refused | 重试 2 次（指数退避）；仍失败则返回错误摘要 |
| 文件/路径不存在 | FileNotFoundError | 确认路径或提示用户手动创建 |
| 输出为空/异常 | 结果长度 < 阈值 / 格式不对 | 重新执行 + 检查参数；仍异常则停止 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 未确认输入就执行有副作用的命令 | 先展示将要执行的命令，确认后再执行 |
| 忽略失败信号继续执行 | 遇到非零 exit code 立即停止 |
| 使用模糊/软化措辞描述操作步骤 | 使用具体命令、具体参数、具体路径 |

## 验证清单

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-08-01 | 批量补充：检查点/失败模式/黑名单/验证清单/版本历史 |
| v1.2 | 2026-11-20 | 补充：AgnesAI 免费套餐 RPM=10 限制说明（2026-09-23 下调）；config.yaml key 与 keychain key 不同源的坑；key 失效但 gateway 仍工作的排查法 |
| v1.3 | 2026-11-20 | 修正：企微模型改为 agnes-3.0-flash/agnes-30（原 nvidia 已切换） |
| v1.4 | 2026-11-20 | 补充：用户主动提供 key 时的核验流程；新增 references/agnes-free-tier.md 详细说明 AgnesAI 限制与误区 |
| v1.5 | 2026-11-21 | 补充：改模型配置的前置边界（仅用户明确要求才动手）；APIConnectionError 是临时网络波动非配置错误的诊断规则 |
| v1.6 | 2026-11-21 | 更新：全局默认模型改为 nvidia/nemotron-3-ultra-550b-a55b（2026-11-21 生效）；补充 nvidia provider 的 default_model 行为说明 |
| v1.7 | 2026-11-24 | 补充：单次裸调失败 ≠ 模型不可用；响应速度测试先看日志再裸调；用户纠正是重新核查的信号 |
| v1.7 | 2026-11-24 | 补充：单次裸调失败 ≠ 模型不可用。curl 测试返回错误但日志显示成功调用时，不能宣称模型失效；先查日志再下结论，用户纠正是重新核查的信号而非对抗 |
