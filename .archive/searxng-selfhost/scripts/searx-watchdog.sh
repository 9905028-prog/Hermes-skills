#!/usr/bin/env bash
# SearXNG Watchdog — 检查并自动重启服务
# 用法: bash searx-watchdog.sh
# 可配合 cron 定期执行

set -euo pipefail

LOG_DIR="$HOME/.hermes/cron/searxng-logs"
mkdir -p "$LOG_DIR"

SEARXNG_URL="${SEARXNG_URL:-http://localhost:8888}"
SEARXNG_PID_FILE="$HOME/.searxng/searxng.pid"

# 检查 SearXNG 进程是否存在
check_process() {
    if [[ -f "$SEARXNG_PID_FILE" ]]; then
        local pid=$(cat "$SEARXNG_PID_FILE" 2>/dev/null)
        if [[ -n "$pid" ]] && ps -p "$pid" > /dev/null 2>&1; then
            return 0
        fi
    fi
    # 备选：通过进程名检查
    ps aux | grep -v grep | grep -q "searx"
}

# 检查 HTTP 接口是否响应
check_http() {
    local code=$(curl -s --max-time 5 -o /dev/null -w "%{http_code}" "${SEARXNG_URL}/search?q=test&format=json&limit=1" 2>/dev/null || echo "000")
    [[ "$code" == "200" ]]
}

# 启动 SearXNG
start_searxng() {
    echo "[$(date)] 启动 SearXNG..." >> "$LOG_DIR/watchdog.log"
    
    # 尝试用 searx-run 启动
    nohup searx-run >> "$LOG_DIR/searx.log" 2>&1 &
    local pid=$!
    echo "$pid" > "$SEARXNG_PID_FILE"
    
    echo "[$(date)] SearXNG 已启动 (PID: $pid)" >> "$LOG_DIR/watchdog.log"
}

# 主逻辑
if check_process; then
    if check_http; then
        echo "[$(date)] SearXNG 运行正常" >> "$LOG_DIR/watchdog.log"
    else
        echo "[$(date)] ⚠️ 进程存在但 HTTP 无响应，尝试重启..." >> "$LOG_DIR/watchdog.log"
        start_searxng
    fi
else
    echo "[$(date)] ⚠️ 进程不存在，尝试启动..." >> "$LOG_DIR/watchdog.log"
    start_searxng
fi