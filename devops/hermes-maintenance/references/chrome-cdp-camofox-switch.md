# Chrome CDP vs Camofox 浏览器配置切换

> 2026-09-04 实测：用户切换为 Camofox 后，Chrome CDP LaunchAgent 仍在自动重启 Chrome，导致浏览器弹出。

---

## 问题现象

- 配置已改为 `browser.engine: camofox`，`browser.cdp_url: ws://localhost:9225`
- 但 Chrome 仍然启动并弹出窗口（端口 9224）
- Camofox 已在运行（端口 9225），但 Hermes 仍尝试连接 Chrome CDP

## 根因

**LaunchAgent KeepAlive 机制**：`ai.hermes.chrome-cdp` LaunchAgent 配置了 `KeepAlive: true`，即使手动杀掉进程，launchd 也会自动重启。

**配置残留**：`hermes-start-all.sh` 脚本中有自动加载 Chrome CDP 的逻辑：
```bash
launchctl load ~/Library/LaunchAgents/ai.hermes.chrome-cdp.plist
```

## 诊断步骤

```bash
# 1. 检查 LaunchAgent 状态
launchctl list | grep chrome-cdp
# 应显示进程 PID 和状态（-9 表示已死但被 KeepAlive 重启）

# 2. 检查 Chrome CDP 进程
ps aux | grep "remote-debugging-port=9224" | grep -v grep

# 3. 确认 Camofox 运行状态
lsof -i :9225 | head -3

# 4. 检查配置文件
hermes config get browser.engine
hermes config get browser.cdp_url
```

## 解决方案

### Step 1: 卸载 Chrome CDP LaunchAgent

```bash
# 备份 plist 文件
mv ~/Library/LaunchAgents/ai.hermes.chrome-cdp.plist \
   ~/Library/LaunchAgents/ai.hermes.chrome-cdp.plist.bak

# 卸载（如需要 sudo）
sudo launchctl bootout gui/$(id -u)/ai.hermes.chrome-cdp 2>/dev/null || \
launchctl unload ~/Library/LaunchAgents/ai.hermes.chrome-cdp.plist 2>/dev/null
```

### Step 2: 杀掉 Chrome CDP 进程

```bash
pkill -f "remote-debugging-port=9224"
sleep 2
lsof -i :9224 2>/dev/null | wc -l  # 应返回 0
```

### Step 3: 验证 Camofox 正常

```bash
lsof -i :9225  # 应显示 camoufox 进程
hermes config get browser.engine  # 应返回 camofox
hermes config get browser.cdp_url  # 应返回 ws://localhost:9225
```

### Step 4: 更新启动脚本

检查并修改 `~/.hermes/scripts/hermes-start-all.sh`，移除或注释掉：
```bash
# launchctl load ~/Library/LaunchAgents/ai.hermes.chrome-cdp.plist 2>/dev/null || \
# bash ~/.hermes/scripts/chrome-cdp-start.sh 2>/dev/null
```

## 关键配置对比

| 配置项 | Chrome CDP | Camofox |
|--------|-----------|---------|
| `browser.engine` | chrome | camofox |
| `browser.cdp_url` | ws://localhost:9224 | ws://localhost:9225 |
| 端口 | 9224 | 9225 |
| 用户数据目录 | `~/.hermes/chrome-cdp-data` | `~/.cache/camoufox` |
| LaunchAgent | ai.hermes.chrome-cdp | 无（手动管理） |

## 常见问题

**Q: 杀掉 Chrome 进程后为什么又自动重启？**
A: LaunchAgent 的 `KeepAlive: true` 配置会导致 launchd 自动重启进程。必须先用 `launchctl unload` 卸载服务。

**Q: Camofox 和 Chrome CDP 能同时运行吗？**
A: 可以，只要端口不同（9224 vs 9225）。但 Hermes 只会使用其中一个。

**Q: 如何完全禁用 Chrome CDP 开机自启？**
A: 删除或重命名 plist 文件，并确认 `hermes-start-all.sh` 中没有相关加载逻辑。

## 相关技能

- `devops/hermes-maintenance` — §1.9 macOS LaunchAgent 管理
- `software-development/browser-automation` — 浏览器引擎配置
