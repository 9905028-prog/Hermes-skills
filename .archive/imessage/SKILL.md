---
name: imessage
description: "iMessage: send messages via AppleScript. 触发词：imessage, message, send message"
---

# iMessage

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 操作前 | 确认 macOS 且 Messages 应用可用 |
| **CHECKPOINT-2** | 操作前 | 确认 AppleScript 权限已授予 |
| **CHECKPOINT-3** | 输出前 | 确认消息已发送 |
| **STOP** | 权限未授予 | 在系统设置中授予权限 |

---

## Prerequisites

- macOS 系统
- Messages 应用已安装
- AppleScript 权限已授予
- iMessage 已登录

---

## 使用

```bash
# 发送消息
osascript -e 'tell application "Messages" to send "内容" to buddy "联系人"'

# 获取联系人
osascript -e 'tell application "Messages" to get name of every buddy'
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **权限未授予** | AppleScript 错误 | 在系统设置中授予权限 |
| **联系人不存在** | 发送失败 | 检查联系人名称 |
| **iMessage 未登录** | 发送失败 | 登录 iMessage |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查权限** | AppleScript 失败 | 先授予权限 |
| **在非 macOS 使用** | 不可用 | 确认 macOS 系统 |
| **发送前不验证联系人** | 发送失败 | 先获取联系人列表 |

---

## 验证清单

- [ ] macOS 系统
- [ ] Messages 应用可用
- [ ] AppleScript 权限已授予
- [ ] iMessage 已登录
- [ ] 消息已发送

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |