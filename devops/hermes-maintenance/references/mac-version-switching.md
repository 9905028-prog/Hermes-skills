# macOS Hermes 版本切换与升级

## 场景

`hermes update` 在 macOS 上会安装新版本到 `~/.hermes/hermes-agent/`，但**不会自动切换符号链接**。旧版本目录仍被链接，需要手动切换。

## 版本切换流程

```bash
# 1. 确认新 venv 已创建
ls -la ~/.hermes/hermes-agent/venv/bin/python  # 应存在

# 2. 备份旧版本
mv ~/.hermes/hermes-app/hermes-agent-2026.8.31 \
   ~/.hermes/hermes-app/hermes-agent-2026.8.31.bak

# 3. 链接新版本
ln -s ~/.hermes/hermes-agent \
      ~/.hermes/hermes-app/hermes-agent-2026.8.31

# 4. 清理重启循环标记
rm -f ~/.hermes/gateway/restart_loop.json
```

## Gateway 重启

### macOS (launchd)

```bash
# 方法1: kickstart（推荐）
launchctl kickstart -k gui/$(id -u)/ai.hermes.gateway

# 方法2: stop + start
launchctl stop ai.hermes.gateway
sleep 2
launchctl start ai.hermes.gateway

# 方法3: 手动杀进程（如上述失败）
kill -TERM $(pgrep -f "hermes_cli.main gateway" | head -1)
# launchd 会自动重启
```

### Windows

```powershell
powershell.exe -Command "Start-Process powershell.exe -ArgumentList '-ExecutionPolicy Bypass -File \"C:\Users\Administrator\AppData\Local\hermes\scripts\restart-all.ps1\"' -WindowStyle Hidden"
```

## 验证

```bash
# 检查进程路径
ps aux | grep "hermes_cli.main gateway" | grep -v grep

# 检查 SQLite 版本（应 >= 3.53.1）
sqlite3 --version
~/.hermes/hermes-agent/venv/bin/python -c "import sqlite3; print(sqlite3.sqlite_version)"

# 检查 Gateway 日志
tail -10 ~/.hermes/logs/gateway.log
```

## 已知问题

### hermes doctor --fix 超时

`hermes doctor --fix` 会检查40+个API连通性，耗时较长（通常60-120s）。如果超时退出，检查核心项：

```bash
# 检查关键项是否通过
grep -E "(✓|✗|⚠)" ~/.hermes/logs/doctor.log 2>/dev/null | tail -20

# 或用非阻塞方式运行
hermes doctor --fix --no-api-checks
```

### 新旧版本并存

升级后可能出现两个 Python 版本：
- 系统/WorkBuddy Python: 3.13.x（pip 全局安装）
- Hermes venv Python: 3.11.x（新版本）

**正确做法**：切换到新版本 venv，删除旧版本目录释放空间：
```bash
# 确认新版本运行后
rm -rf ~/.hermes/hermes-app/hermes-agent-2026.8.31.bak
```

## 参考

- `hermes-maintenance` §8.0 升级预检
- `hermes-maintenance` §8.1 hermes update 流程
