# QQ Bot 接入配置指南

## 前提条件

1. **注册 QQ Bot 应用**：前往 [q.qq.com](https://q.qq.com) 创建应用，获取：
   - `APP_ID`（数字）
   - `CLIENT_SECRET`（字符串）

2. **安装依赖**：
```bash
pip install aiohttp httpx
```

## 配置方式

### 方式 A：交互式设置（推荐）

```bash
hermes gateway setup
```
选择平台列表中的 **QQ Bot**，按提示输入凭证。

### 方式 B：手动配置

编辑 `~/.hermes/.env`：

```bash
# QQ Bot 基础配置
QQ_APP_ID=your-app-id
QQ_CLIENT_SECRET=your-app-secret

# 可选配置
QQBOT_HOME_CHANNEL_NAME=Home        # 主频道显示名称
QQ_ALLOW_ALL_USERS=true              # 允许所有私聊
QQBOT_HOME_CHANNEL=openid_value     # cron/通知投递目标
```

### 方式 C：config.yaml 高级配置

如需精细控制权限和 STT：

```yaml
platforms:
  qqbot:
    enabled: true
    extra:
      app_id: "your-app-id"
      client_secret: "your-secret"
      markdown_support: true          # 启用 QQ markdown (msg_type 2)
      dm_policy: "open"               # open | allowlist | disabled
      allow_from: []                  # 允许私聊的用户 OpenID 列表
      group_policy: "open"            # open | allowlist | disabled
      group_allow_from: []            # 允许群组的 OpenID 列表
      stt:
        provider: "zai"              # zai(GLM-ASR) 或 openai(Whisper)
        baseUrl: "https://open.bigmodel.cn/api/coding/paas/v4"
        apiKey: "your-stt-key"
        model: "glm-asr"
```

## 环境变量参考

| 变量 | 必填 | 默认值 | 说明 |
|------|------|--------|------|
| `QQ_APP_ID` | ✓ | — | QQ Bot App ID |
| `QQ_CLIENT_SECRET` | ✓ | — | QQ Bot App Secret |
| `QQBOT_HOME_CHANNEL` | ✗ | — | cron 投递的 OpenID |
| `QQBOT_HOME_CHANNEL_NAME` | ✗ | `Home` | 主频道显示名 |
| `QQ_ALLOW_ALL_USERS` | ✗ | `false` | 允许所有私聊 |
| `QQ_ALLOWED_USERS` | ✗ | 开放 | 允许私聊的用户 OpenID 列表 |
| `QQ_GROUP_ALLOWED_USERS` | ✗ | — | 允许群组的 OpenID 列表 |
| `QQ_PORTAL_HOST` | ✗ | `q.qq.com` | 覆盖 portal 主机（沙盒用 `sandbox.q.qq.com`） |

## 语音消息（STT）

语音转写分两阶段：
1. **QQ 内置 ASR**（免费优先）：使用 `asr_refer_text` 字段
2. **备用 STT**：若 QQ ASR 无结果，调用配置的 OpenAI 兼容 API

需配置 `QQ_STT_API_KEY` 和 `platforms.qqbot.extra.stt.*`

## 故障排查

| 问题 | 原因 | 解决 |
|------|------|------|
| 机器人立即断开 | 依赖缺失 | `pip install aiohttp httpx` |
| 语音未转写 | STT 未配置 | 设置 `QQ_STT_API_KEY` |
| 消息未送达 | 权限限制 | 检查 `QQ_ALLOWED_USERS` / `QQBOT_HOME_CHANNEL` |
| 连接失败 | 网络问题 | 确认可访问 `api.sgroup.qq.com` |

## 安全注意

- `CLIENT_SECRET` 是敏感凭证，不要提交到代码仓库
- 如泄露，立即在 [q.qq.com](https://q.qq.com) 后台重置
- 建议使用 `allowlist` 模式而非 `open` 模式生产部署
