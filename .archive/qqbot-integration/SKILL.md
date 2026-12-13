---
name: qqbot-integration
description: "接入 QQ Bot 到 Hermes Agent。用户要求连接 QQ、配置机器人、接入 qq 平台时使用。"
version: "1.0.0"
author: Hermes Agent
license: MIT
tags: [qqbot, qq, platform, messaging]
---

# QQ Bot 接入技能

**适用场景**: 用户要求将 Hermes 接入 QQ 平台、配置机器人、读取凭证等。

## 📋 配置步骤

### 1. 注册 QQ Bot 应用

前往 [q.qq.com](https://q.qq.com) 创建应用，获取：
- **APP_ID**: 数字标识符
- **CLIENT_SECRET**: 鉴权密钥（妥善保管）

### 2. 安装依赖

```bash
pip install aiohttp httpx
```

### 3. 配置凭证

编辑 `~/.hermes/.env` 添加：

```bash
QQ_APP_ID=your-app-id
QQ_CLIENT_SECRET=your-app-secret
QQBOT_HOME_CHANNEL_NAME=Home
QQ_ALLOW_ALL_USERS=true
```

### 4. 高级配置（可选）

在 `~/.hermes/config.yaml` 添加平台配置：

```yaml
platforms:
  qqbot:
    enabled: true
    extra:
      app_id: "your-app-id"
      client_secret: "your-secret"
      markdown_support: true
      dm_policy: "open"
      group_policy: "open"
      allow_from: []
      group_allow_from: []
```

### 5. 重启 Gateway

网关在线时无法从内部执行生命周期操作。告知用户在独立终端运行：

```bash
hermes gateway restart
# 或手动：
hermes gateway stop
hermes gateway run
```

### 6. 验证连接

```bash
# 查看日志确认加载
grep "qqbot" ~/.hermes/logs/agent.log

# 测试消息
# 在 QQ 上 @机器人 发消息
```

## 🔴 关键注意事项

| 事项 | 说明 |
|------|------|
| Gateway 自杀限制 | 运行时无法从内部执行 restart/stop/status 命令，需外部执行 |
| SECRET 安全 | 不提交到代码仓库，不公开分享 |
| 沙盒模式 | 测试时用 `QQ_PORTAL_HOST=sandbox.q.qq.com` |

## 🧪 验证清单

- [ ] `.env` 包含 `QQ_APP_ID` 和 `QQ_CLIENT_SECRET`
- [ ] 依赖 `aiohttp` 和 `httpx` 已安装
- [ ] Gateway 已重启
- [ ] 日志显示 qqbot 平台加载成功
- [ ] QQ 上发送消息能收到响应

## 故障排查

| 问题 | 原因 | 解决 |
|------|------|------|
| 机器人立即断开 | 依赖缺失 | `pip install aiohttp httpx` |
| 语音未转写 | STT 未配置 | 设置 `QQ_STT_API_KEY` |
| 消息未送达 | 权限限制 | 检查 `QQ_ALLOWED_USERS` |

## 参考资源

- `references/qqbot-setup.md` — 完整配置指南和环境变量参考

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-09-21 | 初始版本，基于实际配置经验 |
