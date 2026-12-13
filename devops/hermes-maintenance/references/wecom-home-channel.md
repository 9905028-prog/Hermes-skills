# WeCom / 企业微信 平台级 Home Channel 配置

> 当 Hermes 同时接入个人微信（weixin/iLink）和企业微信（WeCom 长连接 Bot）时，
> 两者各自使用不同的默认投递频道，且互不覆盖全局主频道。

## 核心概念

| 平台 | 默认频道 | 配置位置 | 备注 |
|------|---------|---------|------|
| weixin（个人版） | Home（chat_id 由 iLink 分配） | Gateway 启动时自动写入 channel_directory.json | 全局主频道，默认 `deliver: weixin` 任务走此 |
| wecom（企业微信 Bot） | `WECOM_HOME_CHANNEL=<chat_id>` | `~/.hermes/.env`（`hermes config set` 写入） | 平台级 home channel；`deliver: wecom` 和 `hermes send --to wecom` 使用 |

**`WECOM_HOME_CHANNEL` 是平台变量，不是全局 home。**
改它不影响 weixin 的主频道；同理改 weixin home 也不影响 wecom。

## 配置方法

```bash
# 设置（写进 ~/.hermes/.env，动态加载，无需重启 Gateway）
hermes config set WECOM_HOME_CHANNEL "<chat_id>"

# 验证
hermes send --to wecom "test"
# 成功输出："Sent to wecom home channel (chat_id: <chat_id>)"
```

**chat_id 的确定方法**：先手动发一条消息到 Bot，再查 Gateway 日志：

```bash
grep "inbound message" ~/.hermes/logs/gateway.log | grep wecom | tail -1
# 看 chat= 字段取实际 ID（单聊 = sender 用户名，群聊 = chatid 字段）
```

将取到的值回填 `WECOM_HOME_CHANNEL`。

## 长连接模式（WebSocket，无公网要求）

WeCom 官方提供 `wss://openws.work.weixin.qq.com` 长连接，
本地 Hermes 无需公网回调域名，适合内网部署。

### `~/.hermes/config.yaml`

```yaml
platforms:
  wecom:
    enabled: true
    # 长连接模式只需 WECOM_BOT_ID + WECOM_SECRET（见 .env）
    # wecom_callback 模式另需 CORP_ID/CORP_SECRET/AGENT_ID/TOKEN/ENCODING_AES_KEY
```

### `~/.hermes/.env` 必备变量

| 变量 | 说明 |
|------|------|
| `WECOM_BOT_ID` | 企业微信智能机器人 Bot ID（`aibX…` 格式） |
| `WECOM_SECRET` | 智能机器人密钥 |
| `WECOM_HOME_CHANNEL` | 默认投递 chat_id（见上） |
| `WECOM_ALLOWED_USERS` | （可选）允许对话的用户名，逗号分隔 |

## 故障排查

| 症状 | 诊断 | 修复 |
|------|------|------|
| 收不到消息 | `grep "\[Wecom\]" ~/.hermes/logs/gateway.log \| grep -v ping`，确认 chattype 和 chatid | 更新 `WECOM_HOME_CHANNEL` 为日志中实际 chat_id |
| `hermes send --to wecom` 报 "No home channel set" | `WECOM_HOME_CHANNEL` 未设或值与日志不符 | 见上 |
| `channel_directory.json` 里 wecom 段始终为 `[]` | 属正常：该文件由 Gateway 运行时维护，首次收到消息前为空 | 不影响 `WECOM_HOME_CHANNEL` 投递 |

## 与 channel_directory.json 的关系

`channel_directory.json` 是**动态**频道清单，在 Bot 首次收到消息前
`platforms.wecom` 段始终为 `[]`。
`WECOM_HOME_CHANNEL` 是**静态预设**，不依赖频道目录更新，
在收到第一条消息之前就能让 `hermes send --to wecom` 和 cron 投递有目标。
