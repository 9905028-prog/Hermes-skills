#!/bin/bash
# upgrade-runner.sh — 供一次性 LaunchAgent 调用的升级 runner（launchd 会话，独立于 gateway 进程树）
# 设计（2026-10-06 修复脱离副本被 launchd 会话回收杀死的 bug）:
#   1) launchd 直接 exec 本脚本；置 HERMES_UPDATE_DETACHED=1 让主脚本【同步】跑在本 launchd 会话里，
#      不再自我脱离（脱离副本会在 runner exit 后随 launchd oneshot 会话回收被 SIGTERM 杀，
#      表现为 "detached pid 有、日志无今天增量、进程消失"）。
#   2) runner 阻塞到主脚本跑完（约 5-10min，update 内部 pull no-op），再自清理本一次性任务。
set -u
UPLABEL="gui/$(id -u)/ai.hermes.upgrade.oneshot"
UPLIST="$HOME/Library/LaunchAgents/ai.hermes.upgrade.oneshot.plist"

# 同步执行主脚本（不脱离）：主脚本第 0 步 probe → 切通道 → 停 gateway → update → 重启 → 推送简报
export HERMES_UPDATE_DETACHED=1
bash "$HOME/.hermes/scripts/hermes-update-mirror.sh"
RC=$?

# 自清理: 无论成功失败, 移除本一次性 LaunchAgent(防止重启机器时再次触发)
/bin/launchctl bootout "$UPLABEL" 2>/dev/null || /bin/launchctl unload "$UPLIST" 2>/dev/null || true
echo "[$(date '+%F %T')] upgrade-runner finished rc=$RC, one-shot LaunchAgent self-removed" >> "$HOME/.hermes/logs/update-mirror.log"
exit "$RC"
