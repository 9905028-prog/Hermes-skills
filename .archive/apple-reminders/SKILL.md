---
name: apple-reminders
description: "Apple Reminders: manage tasks via AppleScript. 触发词：apple reminders, reminders, mac reminders, tasks"
---

# Apple Reminders

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 操作前 | 确认 macOS 且 Reminders 应用可用 |
| **CHECKPOINT-2** | 操作前 | 确认 AppleScript 权限已授予 |
| **CHECKPOINT-3** | 输出前 | 确认任务已创建/更新 |
| **STOP** | 权限未授予 | 在系统设置中授予权限 |

---

## Prerequisites

- macOS 系统
- Reminders 应用已安装
- AppleScript 权限已授予

---

## 使用

```bash
# 创建提醒
osascript -e 'tell application "Reminders" to make new reminder with properties {name:"任务", due date:"2026-06-10"}'

# 列出提醒
osascript -e 'tell application "Reminders" to get name of every reminder'
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **权限未授予** | AppleScript 错误 | 在系统设置中授予权限 |
| **Reminders 未运行** | 应用未找到 | 启动 Reminders 应用 |
| **脚本错误** | 语法错误 | 检查 AppleScript 语法 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查权限** | AppleScript 失败 | 先授予权限 |
| **在非 macOS 使用** | 不可用 | 确认 macOS 系统 |
| **忽略错误** | 操作失败 | 检查错误信息 |

---

## 验证清单

- [ ] macOS 系统
- [ ] Reminders 应用可用
- [ ] AppleScript 权限已授予
- [ ] 任务已创建/更新

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |