---
name: openhue
description: "Control Philips Hue lights, scenes, rooms via OpenHue CLI. 触发词：openhue, hue lights, smart home, control lights, hue scenes"
---

# OpenHue CLI

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

Control Philips Hue lights and scenes via a Hue Bridge from the terminal.

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 使用前 | 确认 `openhue` CLI已安装 |
| **CHECKPOINT-2** | 首次使用前 | 确认已配对Hue Bridge |
| **CHECKPOINT-3** | 控制前 | 确认灯具/房间名称正确 |
| **STOP** | 配对失败 | 检查Bridge是否在同一网络 |

---

## Prerequisites

### 安装

```bash
# Linux (pre-built binary)
curl -sL https://github.com/openhue/openhue-cli/releases/latest/download/openhue-linux-amd64 -o ~/.local/bin/openhue && chmod +x ~/.local/bin/openhue

# macOS
brew install openhue/cli/openhue-cli
```

### 首次配对

首次运行需要按下Hue Bridge上的按钮进行配对。Bridge必须与运行Hermes的设备在同一本地网络。

```bash
openhue get light  # 首次运行会提示配对
```

---

## 常用命令

### List Resources

```bash
openhue get light       # 列出所有灯具
openhue get room        # 列出所有房间
openhue get scene       # 列出所有场景
```

### Control Lights

```bash
# 开关
openhue set light "Bedroom Lamp" --on
openhue set light "Bedroom Lamp" --off

# 亮度 (0-100)
openhue set light "Bedroom Lamp" --on --brightness 50

# 色温 (暖到冷: 153-500 mirek)
openhue set light "Bedroom Lamp" --on --temperature 300

# 颜色 (名称或hex)
openhue set light "Bedroom Lamp" --on --color red
openhue set light "Bedroom Lamp" --on --rgb "#FF5500"
```

### Control Rooms

```bash
# 关闭整个房间
openhue set room "Bedroom" --off

# 设置房间亮度
openhue set room "Bedroom" --on --brightness 30
```

### Scenes

```bash
openhue set scene "Relax" --room "Bedroom"
openhue set scene "Concentrate" --room "Office"
```

---

## Quick Presets

```bash
# 睡前模式 (调暗暖光)
openhue set room "Bedroom" --on --brightness 20 --temperature 450

# 工作模式 (亮冷光)
openhue set room "Office" --on --brightness 100 --temperature 250

# 电影模式 (调暗)
openhue set room "Living Room" --on --brightness 10

# 全部关闭
openhue set room "Bedroom" --off
openhue set room "Office" --off
openhue set room "Living Room" --off
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **Bridge未配对** | 连接失败 | 按下Bridge按钮重新配对 |
| **灯具名称错误** | 404 Not Found | 运行 `openhue get light` 确认名称 |
| **Bridge离线** | 连接超时 | 检查Bridge电源和网络 |
| **颜色不支持** | 错误返回 | 确认灯具支持颜色（非白光灯） |
| **网络不通** | 无法连接 | 确认设备与Bridge在同一网络 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不确认灯具名称** | 命令失败 | 先运行 `openhue get light` |
| **对不支持颜色的灯设颜色** | 无效操作 | 先确认灯具类型 |
| **Bridge不在同一网络** | 无法连接 | 检查网络配置 |
| **频繁快速切换** | 灯具响应异常 | 添加适当延迟 |

### 注意事项

- ❌ Bridge必须与设备在同一本地网络
- ❌ 颜色仅适用于支持颜色的灯具
- ❌ 灯具和房间名称区分大小写

---

## 验证清单

- [ ] `openhue` CLI已安装
- [ ] Bridge已配对
- [ ] 灯具/房间名称正确
- [ ] 设备与Bridge在同一网络

---

## 提示

- **名称大小写敏感** — 用 `openhue get light` 确认确切名称
- **Cron定时** — 可与cron配合实现定时照明（如睡前调暗、起床变亮）
- **场景联动** — 可创建多个场景快速切换

---

## 参考资源

- OpenHue CLI: https://www.openhue.io/cli
- GitHub: https://github.com/openhue/openhue-cli

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |