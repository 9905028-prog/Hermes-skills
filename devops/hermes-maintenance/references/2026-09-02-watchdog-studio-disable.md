# 诊断案例：macOS 上 watchdog_wechat.py 报错 + hermes-studio MCP 禁用

> 2026-09-02 实测：macOS Hermes Agent 上 watchdog_wechat.py 和 hermes-studio MCP 服务器产生噪音日志

---

## 问题现象

### 1. watchdog_wechat.py 报错（每小时噪音）

**日志表现**：
```
2026-09-02 09:54:52,957 CRITICAL watchdog_wechat 运行失败: [Errno 2] No such file or directory: 'powershell.exe': 'powershell.exe'
```

**根因**：
- `watchdog_wechat.py` 硬编码 `powershell.exe`（Windows 专用命令）
- macOS 上没有 `powershell.exe`，每次 cron 触发都报错
- 日志文件 `watchdog_wechat.log` 每小时增长，产生噪音

**影响**：
- 无实际作用（macOS 上无法执行 Windows PowerShell 命令）
- 浪费 cron 资源
- 污染日志文件

### 2. hermes-studio MCP 服务器连接失败（每次启动噪音）

**日志表现**：
```
2026-09-02 09:30:01,234 ERROR MCP server 'hermes-studio-api' connection failed
2026-09-02 09:30:01,235 ERROR MCP server 'hermes-studio-browser' connection failed
2026-09-02 09:30:01,236 ERROR MCP server 'hermes-studio-devices' connection failed
2026-09-02 09:30:01,237 ERROR MCP server 'hermes-studio-use' connection failed
```

**根因**：
- 用户不需要 studio 本地运行
- 4 个 hermes-studio MCP 服务器每次都启动失败
- 浪费资源并产生噪音日志

---

## 解决方案

### 方案一：禁用 watchdog_wechat.py cron 任务

**操作**：编辑 `~/.hermes/cron/jobs.json`，将 `WeChat 连接监控` 任务设为 `enabled: false`

```json
{
  "id": "...",
  "name": "WeChat 连接监控",
  "enabled": false,
  ...
}
```

**效果**：
- 不再触发执行
- 日志停止增长

### 方案二：禁用 hermes-studio MCP 服务器

**操作**：编辑 `~/.hermes/config.yaml`，将以下 MCP 服务器设为 `enabled: false`：

```yaml
mcp_servers:
  hermes-studio-api:
    enabled: false
  hermes-studio-browser:
    enabled: false
  hermes-studio-devices:
    enabled: false
  hermes-studio-use:
    enabled: false
```

**效果**：
- Gateway 启动时不再尝试连接这些服务器
- 消除相关错误日志

---

## 验证方法

```bash
# 检查 watchdog_wechat cron 任务状态
cat ~/.hermes/cron/jobs.json | grep -A 5 "WeChat"

# 检查 hermes-studio MCP 服务器状态
grep -A 2 "hermes-studio" ~/.hermes/config.yaml

# 验证日志不再产生新条目
tail -f ~/.hermes/logs/watchdog_wechat.log  # 应无新内容
tail -f ~/.hermes/logs/gateway.error.log    # 应无 hermes-studio 错误
```

---

## 适用场景

此案例适用于：
1. **macOS/Linux 上运行 Windows 专用脚本**：检查脚本中是否有平台特定命令（如 `powershell.exe`、`taskkill`、`schtasks`）
2. **不需要的 MCP 服务器**：用户明确不需要某些功能时，直接禁用而非保留默认启用状态
3. **日志噪音清理**：定期审查日志文件，识别并清除无效的错误条目

---

## 预防措施

1. **跨平台脚本检查**：部署 watchdog 脚本前，确认目标平台兼容性
2. **最小化启用原则**：只启用用户明确需要的功能，不默认启用所有选项
3. **日志轮转**：设置日志文件大小限制和轮转策略，防止日志无限增长

详见 `references/feishu-websocket-diagnostics.md`（飞书 WebSocket 诊断）和 `references/wechat-tcp-monitor.md`（微信 TCP 监控）。
