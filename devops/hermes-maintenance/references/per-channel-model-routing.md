# Per-Channel Model Routing

## 官方能力确认

Hermes Agent 支持每个 channel 独立配置 model、provider 和 system_prompt。

**来源**: [Messaging Gateway - Per-Channel Model & System Prompt Overrides](https://hermes-agent.nousresearch.com/docs/user-guide/messaging#per-channel-model--system-prompt-overrides)

## 配置语法

在 `~/.hermes/config.yaml` 的 `platforms.<platform>.channel_overrides` 下按 channel id 配置：

```yaml
platforms:
  feishu:
    enabled: true
    channel_overrides:
      "oc_01105733b44b5e4857abdb33f6b35591":
        model: "agnes-2.5-flash"
        provider: "agnes"
        system_prompt: "You are the #dev channel code-review specialist."
  wecom:
    enabled: true
    channel_overrides:
      "GaoChao":
        model: "sensenova-6.8-flash-lite"
        provider: "sensenova"
  weixin:
    enabled: true
    channel_overrides:
      "o9cq80ylG83jweCSITObdlwWhugI@im.wechat":
        model: "agnes-3.0-flash"
        provider: "agnes"
```

所有三个 key（model / provider / system_prompt）都是可选的——只设需要的字段，其余从全局 `model:` 继承。

## 解析优先级（从高到低）

1. 会话级 `/model` 命令（持久化到 session store，跨重启保留）
2. `channel_overrides` 匹配
3. 全局 `model:` / `providers:`

用户在同 chat 跑 `/model <name>` 会覆盖 channel override，`/new` 或 `/model --global` 才能清掉。

## 关键陷阱：配置快照而非热加载

`channel_overrides` 在 gateway **启动时**读入内存并构建路由表。改完 `config.yaml` 后必须 **重启 gateway** 才生效。不重启，旧路由继续有效——表面看配置写对了但实际没用。

验证生效的可靠方式：
- 发一条消息后 grep `agent.log` 找 `conversation turn` 含 `model=<name>`
- 或在对应 chat 里跑 `/model` 命令看当前生效模型
- 单纯 `hermes config get platforms.feishu.channel_overrides` 只能证明 YAML 里有这个值，不能证明 gateway 在用

## 验证命令示例

```bash
# 只看配置结构（不证明运行时生效）
hermes config get platforms.feishu.channel_overrides

# 验证运行时实际用的模型（需先发消息触发行一次 turn）
grep "conversation turn platform=feishu model=" ~/.hermes/logs/agent.log | tail -5

# 在飞书 DM 里直接发 /model 看当前模型
```

## 当前配置盘点（2026-09-21）

| 平台 | Channel ID | 模型 | Provider | 备注 |
|------|-----------|------|----------|------|
| 飞书 | `oc_01105733b44b5e4857abdb33f6b35591` | `agnes-2.5-flash` | agnes | 比全局 default 低一代 |
| 企业微信 | `GaoChao` | `sensenova-6.8-flash-lite` | sensenova | 商汤免费层 |
| 个人微信 | `o9cq80ylG83jweCSITObdlwWhugI@im.wechat` | `agnes-3.0-flash` | agnes | 与全局 default 一致 |

全局默认：`agnes-3.0-flash`（agnes），context_length=524288，max_tokens=65536。

## 常见错误模式

1. **配了 override 但没重启** → 新 channel 仍用全局模型
2. **channel id 拼错** → override 不命中，静默回退全局
3. **以为 `config get` 通过 = 运行时生效** → 必须用日志或 `/model` 二次确认
4. **同一 channel 既有 override 又跑 `/model`** → `/model` 优先，override 被临时盖住

## 与 session `/model` 持久化的关系

- `/model <name>` 写入 session store，**重启后仍在**
- `/new` 清掉 session override
- `/model <name> --global` 写回 config.yaml（会覆盖 channel_override 的全局默认部分）
- channel_override 是"默认值"，session `/model` 是"本次会话覆盖"
