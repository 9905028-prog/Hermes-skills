# Service Watchdog 参考文档

## 本次会话配置详情

### SkillClaw 服务守护

| 项目 | 配置 |
|------|------|
| **Dashboard** | 端口 8002，命令 `skillclaw dashboard serve --host 0.0.0.0 --port 8002` |
| **Evolve Server** | 端口 8003，命令 `python -m evolve_server --port 8003 --use-skillclaw-config` |
| **Watchdog 脚本** | `skillclaw-watchdog.sh` |
| **Cron 任务 ID** | `5adb56129030` |
| **检查间隔** | 5 分钟 |
| **日志目录** | `~/.hermes/cron/skillclaw-logs/` |

### 端口冲突处理

原始配置使用端口 8000/8001，但被其他进程占用：
- 8000: PID 448460 (未知进程)
- 8001: PID 448764 (未知进程)

解决方案：更换为 8002/8003

### Watchdog 脚本模板

```bash
#!/usr/bin/env bash
# <service>-watchdog.sh
set -euo pipefail

LOG_DIR="$HOME/.hermes/cron/<service>-logs"
mkdir -p "$LOG_DIR"

check_process() {
    ps aux | grep -v grep | grep -q "$1"
}

start_service() {
    if check_process "<process-pattern>"; then
        echo "[$(date)] <service> 已在运行" >> "$LOG_DIR/<service>.log"
        return 0
    fi
    echo "[$(date)] 启动 <service>..." >> "$LOG_DIR/<service>.log"
    nohup <start-command> >> "$LOG_DIR/<service>.log" 2>&1 &
    echo "[$(date)] <service> 已启动 (PID: $!)" >> "$LOG_DIR/<service>.log"
}

start_service
echo "[$(date)] 检查完成" >> "$LOG_DIR/health.log"
```

### Cron 任务管理命令

```bash
# 创建 watchdog cron
hermes cron create "5m" "检查服务是否运行" --name "<service> 守护" --deliver origin --no-agent --script <script-name>

# 查看任务
hermes cron list

# 修改任务
hermes cron edit <job-id> --schedule "5m"

# 手动运行
hermes cron run <job-id>

# 删除任务
hermes cron remove <job-id>
```

### 日志文件

| 文件 | 内容 |
|------|------|
| `<service>.log` | 服务启动日志（stdout/stderr） |
| `health.log` | watchdog 检查记录 |
