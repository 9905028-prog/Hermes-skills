# macOS LaunchAgent: Web UI 开机自启

## 背景

Hermes Gateway 默认由 launchd 管理（`~/Library/LaunchAgents/ai.hermes.gateway.plist`），但 **Web UI 历史上不走 launchd**，而是通过 `hermes-web-ui start` 手动启动。这导致：

1. **重启后 Web UI 不自动恢复** — Gateway 自动重启，但 Web UI 需要手动启动
2. **cron 周日升级任务投递失败** — 升级脚本期望 Web UI 在线，但实际未运行，投递时 WebSocket 连接失败
3. **进程生命周期不一致** — Gateway 有 launchd 守护，Web UI 没有

## 解决方案：LaunchAgent 托管 Web UI

创建 `~/Library/LaunchAgents/ai.hermes.webui.plist`，让 launchd 管理 Web UI：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>ai.hermes.webui</string>

    <key>ProgramArguments</key>
    <array>
        <string>/Users/zhangqing/.npm-global/bin/node</string>
        <string>/Users/zhangqing/.npm-global/lib/node_modules/hermes-web-ui/bin/hermes-web-ui.mjs</string>
        <string>start</string>
        <string>8648</string>
    </array>

    <key>WorkingDirectory</key>
    <string>/Users/zhangqing/.hermes</string>

    <key>EnvironmentVariables</key>
    <dict>
        <key>PATH</key>
        <string>/Users/zhangqing/.hermes/hermes-agent/venv/bin:/Users/zhangqing/.npm-global/bin:...（完整 PATH）</string>
        <key>HERMES_WEBUI_STATE_DIR</key>
        <string>/Users/zhangqing/.hermes-web-ui</string>
        <key>HERMES_WEB_UI_HOME</key>
        <string>/Users/zhangqing/.hermes-web-ui</string>
        <key>HERMES_WEB_UI_URL</key>
        <string>http://127.0.0.1:8648</string>
    </dict>

    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>

    <key>StandardOutPath</key>
    <string>/Users/zhangqing/.hermes/logs/webui-launchd.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/zhangqing/.hermes/logs/webui-launchd-error.log</string>
</dict>
</plist>
```

### 关键配置说明

| 字段 | 值 | 说明 |
|------|-----|------|
| `Label` | `ai.hermes.webui` | launchd 标识符，用于管理 |
| `ProgramArguments` | node + hermes-web-ui.mjs | 直接调用 node 二进制 + mjs 入口，绕过 npm 全局命令的包装层 |
| `RunAtLoad` | true | 用户登录时自动启动 |
| `KeepAlive` | true | 进程崩溃自动重启 |
| `StartInterval` | ~~60~~ | **移除**。KeepAlive 已足够，StartInterval 是冗余且可能干扰诊断 |
| `StandardOutPath` | logs/webui-launchd.log | launchd 接管 stdout，不再写入 hermes-web-ui 默认位置 |
| `StandardErrorPath` | logs/webui-launchd-error.log | 同上 |

### 部署步骤

```bash
# 1. 创建 plist 文件
# 写入 ~/Library/LaunchAgents/ai.hermes.webui.plist

# 2. 加载并启动
launchctl load ~/Library/LaunchAgents/ai.hermes.webui.plist

# 3. 验证
launchctl list | grep hermes
# 应显示: -  78  ai.hermes.webui（dash 表示 running）

lsof -i :8648
# 应显示 node 进程监听 8648

curl -s -o /dev/null -w "%{http_code}" http://localhost:8648/
# 应返回 200
```

### 与 Gateway 对比

| 属性 | Gateway (ai.hermes.gateway) | Web UI (ai.hermes.webui) |
|------|---------------------------|-------------------------|
| 入口 | python -m hermes_cli.main gateway run | node hermes-web-ui.mjs start 8648 |
| PID 文件 | ~/.hermes/gateway.pid | 无（launchd 管理） |
| 日志 | gateway.log + gateway.error.log | webui-launchd.log |
| KeepAlive | true | true |
| RunAtLoad | true | true |

### 常见问题

**Q: 手动 `hermes-web-ui stop` 后 launchd 会自动重启吗？**
A: 会。`KeepAlive` 检测到进程退出后会自动重启，约 1-2 秒内恢复。

**Q: `hermes update` 会影响 Web UI 吗？**
A: 不会。Web UI 是独立 npm 包，版本跟随 `hermes-web-ui` 包而非 Hermes Agent 源码。如需升级 Web UI：`npm install -g hermes-web-ui@latest`。

**Q: 如何卸载 Web UI launchd 服务？**
A:
```bash
launchctl unload ~/Library/LaunchAgents/ai.hermes.webui.plist
rm ~/Library/LaunchAgents/ai.hermes.webui.plist
```

## 历史背景

- 2026-09-04: 用户发现 cron "Hermes 周日升级"任务因 Web UI 未运行而投递失败（Cannot connect to host 127.0.0.1:52652）
- 诊断发现：Gateway 由 launchd 管理自动恢复，但 Web UI 仅靠 `hermes-web-ui start` 手动启动，重启后不会自动恢复
- 修复：创建 `ai.hermes.webui` LaunchAgent，与 Gateway 保持一致的管理方式
- 同日：将 cron 周日升级 prompt 从 Windows 命令（taskkill、AppData）改为 macOS 命令（pkill、~/.hermes/）

## 参考

- `~/Library/LaunchAgents/ai.hermes.gateway.plist` — Gateway launchd 配置（参考格式）
- `~/.hermes/scripts/hermes-upgrade-macos.sh` — macOS 升级脚本（已移除手动启停 Web UI 步骤）
