---
name: findmy
description: "Find My: locate devices, people via Apple Find My app. 触发词：find my, locate, device location"
---

# Find My

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 操作前 | 确认 macOS/iOS 且 Find My 应用可用 |
| **CHECKPOINT-2** | 操作前 | 确认 AppleScript 权限已授予 |
| **CHECKPOINT-3** | 输出前 | 确认位置信息已获取 |
| **STOP** | 权限未授予 | 在系统设置中授予权限 |

---

## Prerequisites

- macOS/iOS 系统
- Find My 应用已安装
- AppleScript 权限已授予
- 设备已登录同一 Apple ID

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **权限未授予** | AppleScript 错误 | 在系统设置中授予权限 |
| **设备未找到** | 无位置信息 | 检查设备在线状态 |
| **脚本错误** | 语法错误 | 检查 AppleScript 语法 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查权限** | AppleScript 失败 | 先授予权限 |
| **在非 Apple 系统使用** | 不可用 | 确认 macOS/iOS 系统 |
| **忽略错误** | 操作失败 | 检查错误信息 |

---

## 验证清单

- [ ] macOS/iOS 系统
- [ ] Find My 应用可用
- [ ] AppleScript 权限已授予
- [ ] 设备已登录同一 Apple ID
- [ ] 位置信息已获取

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |