---
name: node-inspect-debugger
description: "Debug Node.js via --inspect + Chrome DevTools Protocol CLI. Use for Node debugging. Triggers: 'node debug', 'inspect node', 'node --inspect', 'debug nodejs'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: software-development
tags: [debugging, nodejs, node-inspect, cdp, breakpoints, ui-tui]
related_skills: [systematic-debugging, python-debugpy, debugging-hermes-tui-commands]
---

# Node.js Inspect Debugger

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 调试前 | 确认脚本路径正确 |
| **CHECKPOINT-2** | 设置断点前 | 确认文件已加载 |
| **CHECKPOINT-3** | 执行前 | 确认断点已设置 |
| **STOP** | 脚本未加载 | 检查路径 |

---

## 何时使用

- Node测试失败，需要查看中间状态
- ui-tui崩溃或行为错误，需要检查React/Ink状态
- tui_gateway子进程（_SlashWorker, PTY bridge workers）行为异常
- 需要检查console.log无法触及的闭包值
- 性能：附加到运行中进程获取CPU profile或heap snapshot

### 不适用场景

console.log能在1分钟内解决的问题。断点调试更重，仅当收益真实时使用。

---

## 工具选择

| 工具 | 说明 | 适用场景 |
|------|------|---------|
| **`node inspect`** | 内置，零安装，CLI REPL | 快速探查 |
| **`ndb` / CDP** | 可脚本化 | 自动化多断点、跨运行收集状态 |

**优先使用 `node inspect`** — 始终可用，REPL快速。

---

## `node inspect` REPL参考

### 启动

```bash
# 在第一行暂停
node inspect path/to/script.js

# 使用tsx
node --inspect-brk $(which tsx) path/to/script.ts
```

### 命令

| 命令 | 动作 |
|------|------|
| `c` / `cont` | 继续 |
| `n` / `next` | 单步跳过 |
| `s` / `step` | 单步进入 |
| `o` / `out` | 单步跳出 |
| `pause` | 暂停运行中代码 |
| `sb('file.js', 42)` | 在file.js第42行设置断点 |
| `sb(42)` | 在当前文件第42行设置断点 |
| `sb('functionName')` | 函数调用时中断 |
| `cb('file.js', 42)` | 清除断点 |
| `breakpoints` | 列出所有断点 |
| `watch('expr')` | 监视表达式 |
| `repl` | 进入REPL模式 |

---

## CDP自动化

```python
from chrome_remote_interface import ChromeRemoteInterface

with ChromeRemoteInterface() as cdp:
    cdp.Debugger.enable()
    cdp.Debugger.set_breakpoint(location={'scriptId': '1', 'lineNumber': 42})
    cdp.Debugger.resume()
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **脚本路径错误** | 文件未找到 | 检查路径 |
| **断点未命中** | 代码未执行到该行 | 确认代码路径 |
| **REPL命令无效** | 命令不识别 | 检查命令拼写 |
| **CDP连接失败** | 连接错误 | 确认inspect端口 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证脚本路径** | 文件未找到 | 先检查路径 |
| **在不相关代码设断点** | 断点未命中 | 确认代码执行路径 |
| **忽略REPL错误** | 命令失败 | 检查命令拼写 |

---

## 验证清单

- [ ] 脚本路径正确
- [ ] 断点设置正确
- [ ] REPL命令有效

---

## 参考资源

- `references/node-inspect-commands.md` — 命令完整参考
- `references/cdp-debugging.md` — CDP调试指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
