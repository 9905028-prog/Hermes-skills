---
name: webhook-subscriptions
description: "Webhook subscriptions: event-driven agent runs. Use for event automation. Triggers: 'webhook', 'webhook setup', 'event automation', 'github webhook'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: devops
tags: [webhook, events, automation, integrations, notifications, push]
related_skills: [hermes-agent]
---

# Webhook Subscriptions

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 创建订阅前 | 确认webhook平台已启用 |
| **CHECKPOINT-2** | 配置前 | 确认gateway已运行 |
| **CHECKPOINT-3** | 测试前 | 确认HMAC secret已设置 |
| **STOP** | 平台未启用 | 运行 `hermes gateway setup` |

---

## Setup（必须先执行）

### 检查平台状态

```bash
hermes webhook list
```

如果显示 "Webhook platform is not enabled"，需要设置。

### 选项1: 设置向导

```bash
hermes gateway setup
```

按提示启用webhooks、设置端口、设置HMAC secret。

### 选项2: 手动配置

添加到 `~/.hermes/config.yaml`：

```yaml
platforms:
  webhook:
    enabled: true
    extra:
      host: "0.0.0.0"
      port: 8644
      secret: "generate-a-strong-secret-here"
```

### 选项3: 环境变量

添加到 `~/.hermes/.env`：

```bash
WEBHOOK_ENABLED=true
WEBHOOK_PORT=8644
WEBHOOK_SECRET=genera...n### 启动gateway

```bash
hermes gateway run
# 或
systemctl --user restart hermes-gateway
```

### 验证

```bash
curl http://localhost:8644/health
```

---

## 创建订阅

```bash
hermes webhook create \
  --source github \
  --event push \
  --url https://your-server.com/webhook \
  --secret your-hmac-secret
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **平台未启用** | "not enabled"错误 | 运行 `hermes gateway setup` |
| **gateway未运行** | 连接失败 | 启动gateway |
| **HMAC验证失败** | 401/403错误 | 检查secret是否匹配 |
| **端口被占用** | 启动失败 | 更换端口或停止占用进程 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查平台状态** | 订阅创建失败 | 先 `hermes webhook list` |
| **使用弱secret** | 安全风险 | 生成强随机secret |
| **不验证gateway状态** | 连接失败 | 先 `curl health` |

---

## 验证清单

- [ ] webhook平台已启用
- [ ] gateway正在运行
- [ ] HMAC secret已设置且强
- [ ] 健康检查通过

---

## 参考资源

- `references/webhook-security.md` — Webhook安全最佳实践
- `references/webhook-event-types.md` — 支持的事件类型

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.1.0 | - | 添加环境变量配置 |
| 1.0.0 | - | 初始版本 |
