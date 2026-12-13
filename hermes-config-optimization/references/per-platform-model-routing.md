# Per-Platform 模型路由（channel_overrides）

## 机制（v0.21.3 实测）

网关没有"按平台整体指定模型"的开关；可用的是 `platforms.<name>.channel_overrides[chat_id]`，每个条目三键皆可省略（`model` / `provider` / `system_prompt`），缺省回落全局默认。

```yaml
platforms:
  feishu:
    channel_overrides:
      "oc_xxx":
        model: agnes-2.5-flash
        provider: agnes
  wecom:
    channel_overrides:
      "GaoChao":            # DM 用发送者 display name 做 chat 键
        model: agnes-3.0-flash
        provider: agnes
```

- 解析优先级：会话内 `/model` 切换 > channel_overrides > 全局 `model.default`。用户在某频道手动 `/model` 后仍覆盖 override。
- 查找顺序：chat_id 精确匹配 → thread/parent id（群线程继承父频道）。
- 该配置每轮重读 config.yaml，改完无需重启网关即对新轮次生效；旧会话在下次 /new 或压缩重建时重新解析。
- 修改走 `hermes config set` 或 Python/yaml，patch 工具被安全策略拒。

## 拿 chat_id 的位置

- `~/.hermes/sessions/sessions.json` 的键：`agent:main:<platform>:dm:<chat_id>`。飞书 DM 键即 oc_ 群 id；wecom 个人 DM 键是**发送者显示名**（如 "GaoChao"），不是外部 chatid。
- `~/.hermes/logs/agent.log` 中 `wecom chat=... session=...` 行可交叉确认。
- state.db 在线时被 writer-guard 拦截，别用 sqlite 直查 sessions 表——sessions.json 是纯文件，可读。

## 平台配置位置差异（坑）

- feishu / wecom：`config.yaml` 顶层 `platforms:` 块，channel_overrides 直接生效。
- weixin（个人微信）：凭据走 `.env` 的 `WEIXIN_*` 变量，但 `channel_overrides` **实测存在于 config.yaml 的 `platforms.weixin` 块内**（chat 键是完整邮箱式 `o9cq80ylG83jweCSITObdlwWhugI@im.wechat`），不是走 .env。改后仍必须在该平台发一条测试消息并查 agent.log 确认实际使用的 model 再宣称生效。
- 配错平台名不会被 lint 报出，静默回落全局默认。

## ⚠️ 双位置冲突：顶层 channel_overrides vs platforms.<name>.channel_overrides

config.yaml 存在**两套独立的 channel_overrides 位置**，容易搞混：

| 位置 | YAML 路径 | 用途 |
|------|-----------|------|
| **顶层** | `channel_overrides.<platform>.<chat_id>` | 旧/备用位置，网关可能**不读取**，配了也静默无效 |
| **平台内** | `platforms.<platform>.channel_overrides[chat_id]` | 正确位置，网关实际读取的路由配置 |

**诊断方法**（发现模型未按预期路由时先跑）：

```bash
# 检查两个位置是否都有残留配置
hermes config get channel_overrides              # 顶层
hermes config get platforms.weixin.channel_overrides  # 平台内
```

**修复模式**：顶层位置若有残留（尤其嵌套结构混乱/键名截断的），**先 unset 再 set 到正确位置**：

```bash
# 1. 清除顶层残留
hermes config unset channel_overrides.<platform>

# 2. 设置到正确位置
hermes config set platforms.<platform>.channel_overrides.<chat_id>.model <model>
```

**⚠️ `hermes config set` 追加而非替换**：`set` 会在已有节点下追加，不会清除错误嵌套。顶层若已有 `channel_overrides.weixin` 且结构混乱（如多余引号 `'"...'`、chat_id 截断为 `@im.wechat`），不能直接在它下面 set 新值——必须先 unset 整个子树。

**chat_id 格式陷阱**：sessions.json 中的微信 chat_id 是完整邮箱式 `o9cq80ylG83jweCSITObdlwWhugI@im.wechat`，不是截断的 `@im.wechat`。错误截断的键名会被网关当作不同频道，匹配不上真实会话。

## /new 横幅显示的模型 ≠ 实际路由模型（别据此验证）

`/new` / `/reset` 开场横幅里那行 `header_default`（含模型名 + 上下文窗口）**永远显示全局 `model.default`**，不受 channel_overrides、model_overrides、会话内 `/model` 任何影响。这是设计不是 bug——`/new` 只报告默认配置。

- 实现：`gateway/slash_commands_session.py` 的 `_handle_reset_command` → `t("gateway.reset.header_default")`，词条在 `locales/<lang>.yaml`，是静态字符串，不查询任何路由解析结果。
- 后果：某频道配了 override 时横幅显示的模型是错的（是全局默认），用户会据此误判 override 未生效。被问「现在是什么模型」时须答 override 模型，不能引用横幅。
- 查实际模型（唯一可靠路径）：`grep "conversation turn" ~/.hermes/logs/agent.log | grep "platform=<plat>" | grep -oE "model=\S+ provider=\S+" | tail -3`，或开 `display.runtime_footer.enabled` 让每条回复自带实际模型。
- **本地源码补丁（v0.21.5 未上游）**：`gateway/run_turn.py:2348 _reset_notice_session_info` 把 `source` 丢弃，`_format_session_info()` 无参调用 `_resolve_gateway_model_context()`，导致横幅永远回落全局默认。修复：`_format_session_info` 签名扩成 `(self, source: Optional[SessionSource] = None)`，用 `_get_channel_override(cfg, source.platform, chat_id, thread_id, parent_id)` 取该频道 override，再 `_resolve_gateway_model_context(model=ch.model, route=ch.to_dict())`；同时 `header` 那行是 `t("gateway.reset.header_default")` 静态字符串，模型信息实际是 `_format_session_info` 拼的 `◆ Model:` 行——只改横幅模板没用，要改 `_format_session_info` 拿对 model。补丁本地落盘、须重启 gateway 生效，`hermes update` 会覆盖——升级后须复验。

## 单元测试 gateway 配置对象：用 `load_gateway_config()` 别用 `_load_gateway_config()`

`gateway.run._load_gateway_config()` 返回 **raw dict**（`.get('platforms')` 能拿到，`getattr(cfg, 'platforms', None)` 是 None）；`_get_channel_override` 签名是 `config: GatewayConfig`，内部走 `getattr(config, 'platforms')`。测试脚本里用错 loader，override 会静默返回 None，误判成"路由不生效"。

```python
# ❌ dict，_get_channel_override 静默返回 None
from gateway.run import _load_gateway_config
cfg = _load_gateway_config()

# ✅ GatewayConfig，override 才能命中
from gateway.config import load_gateway_config
cfg = load_gateway_config()
```

`_format_session_info` / `_resolve_session_agent_runtime` 等依赖 `GatewayConfig` 的方法测试一律用 `load_gateway_config()`；`_load_gateway_config()` 只在跑纯 dict 路径的函数（`_resolve_gateway_model_context` 内部）时才对得上。

## 网关在线时测各模型速度

`hermes chat -q` 会被 state-db-writer-guard 拦（打开 state.db WAL 世代），不要停网关去跑。替代：curl 直连各 provider 的 `/chat/completions`：

1. 从 `~/.hermes/.env` 读 `HERMES_AGNES_KEY` / `HERMES_SENSENOVA_KEY` / `HERMES_LONGCAT_KEY` / `HERMES_OPENROUTER_KEY`，base_url 在 config.yaml `providers:` 段（含点号模型名如 LongCat-2.0 照抄 config 里的写法）。export 写法：`source <(grep -E 'HERMES_(AGNES|SENSENOVA|LONGCAT|OPENROUTER)_KEY' .env | sed 's/^/export /')`。
2. **用 curl，不要用 Python urllib/requests**——macOS 系统 Python 缺本地 CA bundle，urllib 直连报 `SSL: CERTIFICATE_VERIFY_FAILED`（全 provider 全挂，假象）；curl 走系统信任库默认可用。逐模型探测、单引号 prompt 避免转义坑：
   ```bash
   probe() {
     local base=$1 model=$2 key=$3
     local t0=$(python3 -c 'import time;print(time.time())')
     local resp=$(curl -sS -m 60 -X POST "$base/chat/completions" \
       -H "Content-Type: application/json" -H "Authorization: Bearer $key" \
       -d "{\"model\":\"$model\",\"messages\":[{\"role\":\"user\",\"content\":\"只回复一个字：好\"}],\"max_tokens\":16}")
     local t1=$(python3 -c 'import time;print(time.time())')
     local rt=$(python3 -c "print(round($t1-$t0,2))")
     echo "$model | ${rt}s | $resp"   # 留痕 content / reasoning / error 原文，报告前再提取
   }
   probe https://api.agnes-ai.cn/v1 agnes-2.5-flash "$HERMES_AGNES_KEY"
   ```
   响应判读三件套：`choices[0].message.content`（正文）、`reasoning`/`reasoning_content`（推理模型正文所在）、`error`（限流/4xx 原文，必须留痕）。
3. openrouter 免费端点必须带 Hermes 身份头（HTTP-Referer / X-Title / User-Agent: HermesAgent/ver），裸 curl 403 不代表模型死（详见 openrouter-model-validation skill）。
4. **推理模型计时陷阱**：kimi-k3、sensenova-6.8-flash-lite、LongCat-2.0 默认开思维链，max_tokens=16 会被 reasoning 吃光、正文返回空——这是正常现象不是模型挂，测它们时看 reasoning 字段 + finish_reason=length，且计时天然偏长（10-40s），报告里注明"推理模型，不适合快速补位"。
5. **限流反测**：免费档账号（商汤等）tpm/rpm 滚动窗口限流，同一模型连续短窗口两次请求可能第二次 429（`insufficient_quota`）——复测间隔 ≥30s，或在报告里标注"实测命中限流，非模型失效"，不据此判死。
6. 判读：2s 内 = 快；3-8s = 中；>10s 或缺内容 = 需复测。响应 `content` 为空的条目不能标"可用"，至少重测 2 次再下结论。
7. **禁止 Python urllib/requests 探活**：macOS 系统 Python 缺本地 CA bundle，urllib 直连全 provider 报 `SSL: CERTIFICATE_VERIFY_FAILED`（误判全部模型不可用）；一律用 curl（系统信任库默认可用）。

结果表按 平台 → 场景 → 模型 → 耗时 呈现，给"快模型平台 + 主力平台留强模型"与"全平台提速"两档方案让用户选，不自作主张写入。
