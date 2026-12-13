#!/usr/bin/env bash
# self-review-push.sh —— 自我审查推送脚本（每月 1 日 07:00 运行）
# 读取交接文件，推送微信，重试 8 次 / 25s，成功后删除交接文件

set -euo pipefail

CACHE_DIR="${HOME}/.hermes/cache"
PERIOD=$(date '+%Y-%m')
RESULT_FILE="${CACHE_DIR}/self-review-result-${PERIOD}.json"
LOG_FILE="${CACHE_DIR}/self-review-push-${PERIOD}.log"

MAX_RETRIES=8
RETRY_INTERVAL=25

mkdir -p "${CACHE_DIR}"

log() { echo "[$(date '+%H:%M:%S')] $*" | tee -a "${LOG_FILE}"; }

# 检查交接文件是否存在
if [[ ! -f "${RESULT_FILE}" ]]; then
    log "交接文件不存在: ${RESULT_FILE}，本月可能已推送或未执行"
    exit 0
fi

log "读取交接文件: ${RESULT_FILE}"

# 解析 JSON 生成推送消息
export RESULT_FILE
MSG=$(python3 -c '
import json, os
result_file = os.environ.get("RESULT_FILE")
with open(result_file, "r") as f:
    data = json.load(f)

period = data.get("period", "unknown")
skill = data.get("skill_audit", {})
mem = data.get("memory", {})
cron = data.get("cron_health", {})
deps = data.get("dependency", [])
logs = data.get("log_anomalies", {})
risks = data.get("risks", [])
actions = data.get("actions", [])

lines = [
    f"📋 【Hermes 月度自我审查】{period}",
    "",
    f"🔧 技能库: {skill.get("total",0)} 个 | 完整度 {skill.get("complete_pct",0)}% | 冲突 {len(skill.get("conflicts",[]))} | 废弃 {len(skill.get("deprecated",[]))}",
    f"🧠 记忆: memory.md {mem.get("memory_pct",0)}% | user.md {mem.get("user_pct",0)}% | 瘦身候选 {len(mem.get("candidates_for_compaction",[]))}",
    f"⚙️ 配置漂移: {len(data.get("config_drift",[]))} 项",
    f"⏰ Cron: 总计 {cron.get("total",0)} | 健康 {cron.get("healthy",0)} | 失效 {len(cron.get("stale",[]))} | 报错 {len(cron.get("erroring",[]))} | 推送失败 {len(cron.get("push_failed",[]))}",
    f"📦 依赖检查: {len(deps)} 项",
    f"📊 日志: 错误 {logs.get("error_per_day",0)}/天 | 警告 {logs.get("warn_per_day",0)}/天 | 新异常 {len(logs.get("new_unmatched",[]))}",
    "",
]

if risks:
    lines.append("⚠️ 风险清单:")
    for r in risks:
        lines.append(f"  • {r}")
    lines.append("")

if actions:
    lines.append("✅ 建议行动:")
    for a in actions:
        lines.append(f"  • {a}")
    lines.append("")

lines.append(f"🕐 生成时间: {data.get("timestamp","")}")
lines.append("📁 详情见交接文件与执行日志")

print("\n".join(lines))
')

log "推送消息生成完成，长度: ${#MSG} 字符"

# 重试推送
for attempt in $(seq 1 ${MAX_RETRIES}); do
    log "推送尝试 ${attempt}/${MAX_RETRIES}..."
    
    if hermes send --platform weixin --chat "o9cq80ylG83jweCSITObdlwWhugI@im.wechat" "${MSG}" 2>&1 | tee -a "${LOG_FILE}"; then
        log "✅ 推送成功"
        
        # 成功后删除交接文件
        rm -f "${RESULT_FILE}"
        log "已删除交接文件: ${RESULT_FILE}"
        exit 0
    else
        log "❌ 推送失败 (尝试 ${attempt}/${MAX_RETRIES})"
        if [[ ${attempt} -lt ${MAX_RETRIES} ]]; then
            log "等待 ${RETRY_INTERVAL}s 后重试..."
            sleep ${RETRY_INTERVAL}
        fi
    fi
done

log "❌ 所有重试均失败，保留交接文件供下次重试: ${RESULT_FILE}"
exit 1