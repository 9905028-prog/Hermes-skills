---
name: native-mcp
description: "MCP client: connect servers, register tools (stdio/HTTP). Use for MCP integration. Triggers: 'mcp', 'mcp server', 'connect mcp', 'mcp tool'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: mcp
tags: [MCP, Tools, Integrations, MCP-Client, Server-Connection]
related_skills: [mcporter]
---

# Native MCP Client

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 连接前 | 确认 `mcp` Python包已安装 |
| **CHECKPOINT-2** | 配置前 | 确认config.yaml格式正确 |
| **CHECKPOINT-3** | 使用工具前 | 确认MCP服务器已启动 |
| **STOP** | 工具未注册 | 检查服务器日志 |

---

## Prerequisites

### 安装MCP SDK

```bash
pip install mcp
# 或
uv pip install mcp
```

### 依赖

- **mcp Python包** — 可选依赖；未安装则MCP支持静默禁用
- **Node.js** — 用于npx-based MCP服务器
- **uv** — 用于uvx-based MCP服务器

---

## 配置

### 添加MCP服务器到config.yaml

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]
  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"]
```

### 重启Hermes Agent

启动时会自动：
1. 连接服务器
2. 发现可用工具
3. 注册为 `mcp_<server>_<tool>` 格式
4. 注入到所有平台工具集

---

## 使用MCP工具

```python
# 工具名称格式：mcp_<server>_<tool>
mcp_time_get_time()
mcp_filesystem_read_file(path="/path/to/file")
```

---

## 调试

### 检查MCP服务器状态

```bash
# 查看已连接服务器
hermes mcp list

# 查看工具
hermes mcp tools
```

### 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| 工具未注册 | 服务器未启动 | 检查服务器日志 |
| 连接失败 | 命令不存在 | 确认npx/uv已安装 |
| 工具调用失败 | 权限不足 | 检查服务器配置 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **mcp包未安装** | 导入失败 | `pip install mcp` |
| **服务器命令不存在** | 启动失败 | 确认npx/uv已安装 |
| **工具未注册** | 工具不可用 | 检查服务器日志 |
| **配置格式错误** | 解析失败 | 验证YAML格式 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查mcp包** | 功能不可用 | 先 `pip install mcp` |
| **配置格式错误** | 服务器不启动 | 验证YAML格式 |
| **不检查服务器状态** | 工具调用失败 | 先 `hermes mcp list` |

---

## 验证清单

- [ ] `mcp` Python包已安装
- [ ] config.yaml格式正确
- [ ] 服务器已启动
- [ ] 工具已注册

---

## 参考资源

- `references/mcp-server-catalog.md` — MCP服务器目录
- `references/mcp-troubleshooting.md` — 问题排查

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
