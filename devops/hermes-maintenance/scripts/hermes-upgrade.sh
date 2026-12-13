#!/bin/bash
# hermes-upgrade.sh - Hermes 安全升级脚本
# 用法: bash hermes-upgrade.sh
# 核心修复：git pull 后清理 venv __pycache__，避免 pyc 和源码版本不一致
#
# 来源：2026-07-23 用户报告"升级后代码不生效"，经诊断确认 __pycache__ 缓存未清理是根因之一。
# 此脚本封装完整升级流程，避免手动操作遗漏。

set -e

HERMES_DIR="$HOME/AppData/Local/hermes/hermes-agent"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 Hermes 升级脚本"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo ""
echo "📦 当前版本:"
hermes --version 2>&1 | head -5

echo ""
echo "⏸️  步骤1: 终止 Hermes Gateway + Web UI + python worker..."
taskkill //F //IM hermes.exe 2>/dev/null || true
taskkill //F //IM hermes-web-ui.exe 2>/dev/null || true
taskkill //F //IM python.exe 2>/dev/null || true  # 清理残留 python worker
sleep 2
echo "   ✓ 进程已终止"

echo ""
echo "📥 步骤2: git pull..."
cd "$HERMES_DIR"
if ! git pull --ff-only 2>&1; then
    echo "   ⚠ git pull --ff-only 失败，尝试 rebase:"
    git stash --include-untracked 2>/dev/null || true
    git pull --rebase --autostash 2>&1 || {
        echo "   ❌ git pull 失败"
        exit 1
    }
fi
echo "   ✓ 代码已更新"

echo ""
echo "🧹 步骤3: 清理 venv __pycache__（关键！避免 pyc 版本不一致）..."
find "$HERMES_DIR/venv" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find "$HERMES_DIR" -maxdepth 3 -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
echo "   ✓ 缓存已清理"

echo ""
echo "📦 步骤4: 重新安装依赖..."
"$HERMES_DIR/venv/Scripts/python.exe" -m pip install -e "$HERMES_DIR" --no-deps --quiet 2>&1 || {
    echo "   ⚠ pip install 失败，尝试 hermes update 兜底..."
    hermes update 2>&1
}
echo "   ✓ 依赖已更新"

echo ""
echo "✅ 步骤5: 验证新版本..."
HERMES_VERSION=$(hermes --version 2>&1 | head -1)
echo "   $HERMES_VERSION"

echo ""
echo "🔄 步骤6: 启动 Hermes Gateway..."
hermes gateway start &
disown 2>/dev/null || true
sleep 4

echo ""
echo "🌐 步骤7: 启动 Hermes Web UI..."
hermes-web-ui stop 2>/dev/null || true
hermes-web-ui start 8648 2>&1 || true
sleep 3

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 验证服务状态:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# 验证 Web UI
if curl -s -o /dev/null -w "%{http_code}" http://localhost:8648 2>/dev/null | grep -q "200"; then
    echo "   ✓ Web UI 运行正常 (http://localhost:8648)"
else
    echo "   ⚠ Web UI 可能仍在启动中，稍后访问 http://localhost:8648"
fi

echo ""
hermes --version 2>&1 | head -1
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ 升级完成"
echo "   Web UI:  http://localhost:8648"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
