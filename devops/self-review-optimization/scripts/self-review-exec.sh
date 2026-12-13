#!/usr/bin/env bash
# self-review-exec.sh —— 自我审查执行脚本（每月 1 日 04:00 运行）
# 产出：~/.hermes/cache/self-review-result-YYYYMM.json
# 全部逻辑用 Python 实现，避免 macOS bash 3.2 兼容性问题

set -euo pipefail

CACHE_DIR="${HOME}/.hermes/cache"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S %Z')
PERIOD=$(date '+%Y-%m')
RESULT_FILE="${CACHE_DIR}/self-review-result-${PERIOD}.json"
LOG_FILE="${CACHE_DIR}/self-review-exec-${PERIOD}.log"

mkdir -p "${CACHE_DIR}"

log() { echo "[$(date '+%H:%M:%S')] $*" | tee -a "${LOG_FILE}"; }

log "=== 自我审查执行开始 (${TIMESTAMP}) ==="

# 导出环境变量供 Python 使用
export TIMESTAMP PERIOD RESULT_FILE

python3 <<'PYEOF'
import json, os, sys, subprocess, re, stat
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter

HOME = os.path.expanduser("~")
CACHE_DIR = Path(HOME) / ".hermes/cache"
SKILL_DIR = Path(HOME) / ".hermes/skills"
MEMORY_FILE = Path(HOME) / ".hermes/memories/memory.md"
USER_FILE = Path(HOME) / ".hermes/memories/user.md"
CONFIG_FILE = Path(HOME) / ".hermes/config.yaml"
CRON_OUTPUT_DIR = Path(HOME) / ".hermes/cron/output"
LOG_DIR = Path(HOME) / ".hermes/logs"
RESULT_FILE = Path(os.environ.get("RESULT_FILE", str(CACHE_DIR / f"self-review-result-{os.environ.get('PERIOD', 'unknown')}.json")))

MEMORY_LIMIT = 10000
USER_LIMIT = 5000

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

# ===== 1. 技能库结构扫描 =====
log("[1/6] 技能库结构扫描...")
skill_total = 0
skill_complete = 0
skill_incomplete = []
skill_conflicts = []
skill_deprecated = []

skill_files = list(SKILL_DIR.rglob("SKILL.md"))
skill_total = len(skill_files)

name_count = {}
for sf in skill_files:
    skill_name = sf.parent.name
    name_count[skill_name] = name_count.get(skill_name, 0) + 1
    
    content = sf.read_text(encoding="utf-8", errors="ignore")
    missing = 0
    for section in ["检查点", "工作流", "版本历史", "失败模式", "反例", "验证清单"]:
        if section not in content:
            missing += 1
    if missing == 0:
        skill_complete += 1
    elif missing >= 2:
        skill_incomplete.append(f"{skill_name} (缺{missing}段)")
    if re.search(r"废弃|deprecated", content, re.I):
        skill_deprecated.append(skill_name)

for name, count in name_count.items():
    if count > 1:
        skill_conflicts.append(f"{name} ({count}份)")

skill_complete_pct = int(skill_complete * 100 / skill_total) if skill_total > 0 else 0
log(f"  技能总数: {skill_total}, 完整: {skill_complete} ({skill_complete_pct}%), 不完整: {len(skill_incomplete)}, 冲突: {len(skill_conflicts)}, 废弃: {len(skill_deprecated)}")

# ===== 2. 记忆使用率体检 =====
log("[2/6] 记忆使用率体检...")
memory_chars = MEMORY_FILE.stat().st_size if MEMORY_FILE.exists() else 0
user_chars = USER_FILE.stat().st_size if USER_FILE.exists() else 0

memory_pct = int(memory_chars * 100 / MEMORY_LIMIT) if MEMORY_LIMIT > 0 else 0
user_pct = int(user_chars * 100 / USER_LIMIT) if USER_LIMIT > 0 else 0

compaction_candidates = []
if memory_pct > 80:
    compaction_candidates.append(f"memory.md ({memory_pct}%)")
if user_pct > 80:
    compaction_candidates.append(f"user.md ({user_pct}%)")

log(f"  memory.md: {memory_chars}/{MEMORY_LIMIT} ({memory_pct}%)")
log(f"  user.md: {user_chars}/{USER_LIMIT} ({user_pct}%)")

# ===== 3. 配置一致性校验 =====
log("[3/6] 配置一致性校验...")
config_drift = []
if CONFIG_FILE.exists():
    content = CONFIG_FILE.read_text(encoding="utf-8", errors="ignore")
    for field in ["model_overrides", "channel_overrides", "stt.provider", "delegation.backend", "agent.max_tokens"]:
        if field not in content:
            config_drift.append(f"{field}: 文件中缺失")
    m = re.search(r"max_tokens:\s*(\d+)", content)
    if m:
        file_max_tokens = int(m.group(1))
        if file_max_tokens != 200000:
            config_drift.append(f"agent.max_tokens: 文件={file_max_tokens} 期望=200000")
    else:
        config_drift.append("agent.max_tokens: 文件中未找到")

log(f"  配置漂移项: {len(config_drift)}")

# ===== 4. cron 任务存活巡检 =====
log("[4/6] cron 任务存活巡检...")
cron_total = 0
cron_healthy = 0
cron_stale = []
cron_erroring = []
cron_push_failed = []

try:
    result = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        cron_total = len([l for l in result.stdout.splitlines() if l.strip() and not l.strip().startswith("#")])
except Exception:
    pass

if CRON_OUTPUT_DIR.exists():
    for job_dir in CRON_OUTPUT_DIR.iterdir():
        if not job_dir.is_dir():
            continue
        job_id = job_dir.name
        log_files = sorted(job_dir.glob("*.log"), key=lambda f: f.stat().st_mtime, reverse=True)
        if not log_files:
            cron_stale.append(f"{job_id} (无日志)")
            continue
        latest_log = log_files[0]
        mod_time = latest_log.stat().st_mtime
        now = datetime.now().timestamp()
        days_diff = int((now - mod_time) / 86400)
        
        content = latest_log.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"error|failed|exception", content, re.I):
            cron_erroring.append(job_id)
        elif days_diff > 7:
            cron_stale.append(f"{job_id} ({days_diff}天前)")
        else:
            cron_healthy += 1
        
        if not re.search(r"push.*ok|推送成功|delivered", content, re.I):
            cron_push_failed.append(job_id)

log(f"  cron总数: {cron_total}, 健康: {cron_healthy}, 失效: {len(cron_stale)}, 报错: {len(cron_erroring)}, 推送失败: {len(cron_push_failed)}")

# ===== 5. 关键依赖版本对比 =====
log("[5/6] 关键依赖版本对比...")
dependency_updates = []

def get_version(cmd, pattern=None):
    try:
        result = subprocess.run(cmd, shell=False, capture_output=True, text=True, timeout=5)
        out = result.stdout.strip()
        if pattern:
            m = re.search(pattern, out)
            return m.group(1) if m else out.split()[0] if out else "unknown"
        return out.split()[0] if out else "unknown"
    except Exception:
        return "unknown"

# mihomo
mihomo_ver = get_version(["mihomo", "-v"], r"v?(\d+\.\d+\.\d+)")
dependency_updates.append(f"mihomo: local={mihomo_ver} upstream=check-manually")

# node
node_ver = get_version(["node", "-v"], r"v?(\d+\.\d+\.\d+)")
dependency_updates.append(f"node: local={node_ver} upstream=check-manually")

# pnpm
pnpm_ver = get_version(["pnpm", "-v"], r"(\d+\.\d+\.\d+)")
dependency_updates.append(f"pnpm: local={pnpm_ver} upstream=check-manually")

# python
py_ver = get_version(["python3", "-V"], r"(\d+\.\d+\.\d+)")
dependency_updates.append(f"python: local={py_ver} upstream=check-manually")

# git
git_ver = get_version(["git", "--version"], r"(\d+\.\d+\.\d+)")
dependency_updates.append(f"git: local={git_ver} upstream=check-manually")

log(f"  依赖检查项: {len(dependency_updates)}")

# ===== 6. 日志异常聚合 =====
log("[6/6] 日志异常聚合...")
error_per_day = 0
warn_per_day = 0
top_patterns = []
new_unmatched = []

agent_log = LOG_DIR / "agent.log"
if agent_log.exists():
    content = agent_log.read_text(encoding="utf-8", errors="ignore")
    error_total = content.count("ERROR")
    warn_total = content.count("WARN")
    error_per_day = error_total // 7 if error_total > 0 else 0
    warn_per_day = warn_total // 7 if warn_total > 0 else 0
    
    error_lines = [l for l in content.splitlines() if "ERROR" in l]
    patterns = []
    for line in error_lines:
        idx = line.find("ERROR")
        if idx >= 0:
            pattern = line[idx:idx+80].strip()
            patterns.append(pattern)
    top = Counter(patterns).most_common(5)
    top_patterns = [f"{p} ({c}次)" for p, c in top]
    
    known_patterns = [
        "state-db-writer-guard",
        "gateway restart loop",
        "restart_loop.json",
        "UNCLEANLY",
        "SIGKILL",
        "iLink 限流",
        "ret=-2",
    ]
    for pattern in top_patterns:
        matched = any(known in pattern for known in known_patterns)
        if not matched:
            new_unmatched.append(pattern)

log(f"  错误/天: {error_per_day}, 警告/天: {warn_per_day}, Top模式: {len(top_patterns)}, 新异常: {len(new_unmatched)}")

# ===== 生成初始 JSON =====
data = {
    "timestamp": os.environ.get("TIMESTAMP", datetime.now().strftime('%Y-%m-%d %H:%M:%S %Z')),
    "period": os.environ.get("PERIOD", datetime.now().strftime('%Y-%m')),
    "skill_audit": {
        "total": skill_total,
        "complete_pct": skill_complete_pct,
        "incomplete": skill_incomplete,
        "conflicts": skill_conflicts,
        "deprecated": skill_deprecated
    },
    "memory": {
        "memory_pct": memory_pct,
        "user_pct": user_pct,
        "candidates_for_compaction": compaction_candidates
    },
    "config_drift": config_drift,
    "cron_health": {
        "total": cron_total,
        "healthy": cron_healthy,
        "stale": cron_stale,
        "erroring": cron_erroring,
        "push_failed": cron_push_failed
    },
    "dependency": dependency_updates,
    "log_anomalies": {
        "error_per_day": error_per_day,
        "warn_per_day": warn_per_day,
        "top_patterns": top_patterns,
        "new_unmatched": new_unmatched
    },
    "risks": [],
    "actions": []
}

# ===== 后处理：生成 risks 和 actions =====
risks = []
actions = []

if memory_pct >= 95:
    risks.append(f"memory.md 即将溢出 ({memory_pct}%)")
    actions.append("立即执行 memory-compaction 技能")
elif memory_pct >= 80:
    risks.append(f"memory.md 使用率偏高 ({memory_pct}%)")
    actions.append("执行 memory-compaction 技能瘦身")

if user_pct >= 95:
    risks.append(f"user.md 即将溢出 ({user_pct}%)")
    actions.append("立即清理 user.md 陈旧条目")
elif user_pct >= 80:
    risks.append(f"user.md 使用率偏高 ({user_pct}%)")
    actions.append("清理 user.md 陈旧条目")

if skill_complete_pct < 80:
    risks.append(f"技能库结构完整性低 ({skill_complete_pct}%)")
    actions.append(f"补全 {len(skill_incomplete)} 个不完整技能的必需段")

if skill_conflicts:
    risks.append(f"存在 {len(skill_conflicts)} 个同名冲突技能")
    actions.append("归档旧版本，消除同名冲突")

if config_drift:
    risks.append(f"配置漂移 {len(config_drift)} 项")
    actions.append("同步配置文件与运行时，重启 gateway 生效")

if cron_stale:
    risks.append(f"{len(cron_stale)} 个 cron 任务失效 (>7天未执行)")
    actions.append("排查并修复失效 cron 任务")

if cron_erroring:
    risks.append(f"{len(cron_erroring)} 个 cron 任务持续报错")
    actions.append("查看错误日志修复报错任务")

if cron_push_failed:
    risks.append(f"{len(cron_push_failed)} 个 cron 推送失败")
    actions.append("检查 iLink 限流，调整推送重试策略")

if error_per_day > 50:
    risks.append(f"日志错误率过高 ({error_per_day}/天)")
    top3 = ", ".join(top_patterns[:3]) if top_patterns else "无"
    actions.append(f"根因排查 Top 错误模式: {top3}")

if new_unmatched:
    risks.append(f"发现 {len(new_unmatched)} 个新异常模式未匹配已知库")
    actions.append("分析新异常并固化到 MEMORY 教训库")

data["risks"] = risks
data["actions"] = actions

with open(RESULT_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"风险项: {len(risks)}", file=sys.stderr)
print(f"行动项: {len(actions)}", file=sys.stderr)
print(f"报告已写入: {RESULT_FILE}", file=sys.stderr)
PYEOF

log "=== 自我审查执行完成 ==="
log "报告已写入: ${RESULT_FILE}"
log "详细日志: ${LOG_FILE}"