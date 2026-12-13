---
name: touchdesigner-mcp
description: "Control TouchDesigner via twozero MCP — create operators, set parameters, wire connections. 36 native tools. 触发词：touchdesigner, td, twozero, real-time visuals"
---

# TouchDesigner Integration (twozero MCP)

> **v1.2.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 操作前 | 确认 TD 已运行且 twozero.tox 已安装 |
| **CHECKPOINT-2** | 设置参数前 | 调用 `td_get_par_info` 确认参数名 |
| **CHECKPOINT-3** | 执行前 | 确认 MCP 连接健康（port 40404） |
| **STOP** | `tdAttributeError` | 调用 `td_get_operator_info` 诊断 |

---

## CRITICAL RULES

1. **NEVER guess parameter names.** 调用 `td_get_par_info` 确认参数名。
2. **If `tdAttributeError` fires, STOP.** 调用 `td_get_operator_info` 诊断。
3. **NEVER hardcode absolute paths.** 用 `me.parent()` / `scriptOp.parent()`。
4. **Prefer native MCP tools.** 优先用 `td_create_operator` 等，少用 `td_execute_python`。
5. **Call `td_get_hints` before building.** 获取 op 类型特定模式。

---

## Architecture

```
Hermes Agent -> MCP (Streamable HTTP) -> twozero.tox (port 40404) -> TD Python
```

36 native tools. 免费插件（2026 年 4 月确认）。

---

## Setup

```bash
bash "${HERMES_HOME:-$HOME/.hermes}/skills/creative/touchdesigner-mcp/scripts/setup.sh"
```

### Manual steps (one-time)

1. Drag `~/Downloads/twozero.tox` into TD network editor → Install
2. Enable MCP: twozero icon → Settings → mcp → "auto start MCP" → Yes
3. Restart Hermes session

### Verify

```bash
nc -z 127.0.0.1 40404 && echo "twozero MCP: READY"
```

---

## 36 Native Tools

| 工具 | 用途 |
|------|------|
| `td_get_operator_info` | 获取 op 信息 |
| `td_get_par_info` | 获取参数信息 |
| `td_set_operator_pars` | 设置参数 |
| `td_create_operator` | 创建 op |
| `td_delete_operator` | 删除 op |
| `td_connect_inputs` | 连接输入 |
| `td_disconnect_inputs` | 断开输入 |
| `td_get_errors` | 获取错误 |
| `td_get_hints` | 获取提示 |
| `td_execute_python` | 执行 Python（慎用） |
| ... | 共 36 个工具 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **MCP 未连接** | 连接失败 | 检查 port 40404，重启 TD |
| **参数名错误** | `tdAttributeError` | 调用 `td_get_par_info` 确认 |
| **op 不存在** | 404 错误 | 先创建或检查路径 |
| **TD 未运行** | 连接超时 | 启动 TD |
| **twozero.tox 未安装** | 工具不可用 | 安装 twozero.tox |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **猜参数名** | `tdAttributeError` | 调用 `td_get_par_info` |
| **硬编码绝对路径** | 移植性差 | 用 `me.parent()` |
| **忽略错误** | 问题累积 | 调用 `td_get_errors` |
| **过度用 `td_execute_python`** | 难调试 | 优先用 native tools |

### 调试规则

- ⚠️ `tdAttributeError` → 立即停止，诊断
- ⚠️ 工具返回错误 → 检查 `td_get_errors`
- ⚠️ 参数设置无效 → 用 `td_get_par_info` 确认类型

---

## 验证清单

- [ ] TD 已运行
- [ ] twozero.tox 已安装
- [ ] MCP 已启用
- [ ] Port 40404 可连接
- [ ] 参数名已确认

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.1.0 | - | 添加 36 工具列表 |
| 1.0.0 | - | 初始版本 |