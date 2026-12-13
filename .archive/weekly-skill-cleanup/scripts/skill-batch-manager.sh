#!/bin/bash
# 技能批量管理脚本 - 使用 hermes curator archive/restore
# 生成时间: 2026-06-21
# 功能: 一键禁用/启用不常用技能
# 关联技能: weekly-skill-cleanup

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 不常用技能列表（过去7天未使用，非核心技能）
UNUSED_SKILLS=(
    # apple (5个)
    "apple-notes" "apple-reminders" "findmy" "imessage" "macos-computer-use"
    # autonomous-ai-agents (5个)
    "claude-code" "cli-anything" "codex" "kanban-codex-lane" "opencode"
    # creative (12个)
    "architecture-diagram" "ascii-art" "ascii-video" "baoyu-comic" "design-md"
    "manim-video" "p5js" "pixel-art" "popular-web-designs" "pretext"
    "songwriting-and-ai-music" "touchdesigner-mcp"
    # email (1个)
    "himalaya"
    # gaming (2个)
    "minecraft-modpack-server" "pokemon-player"
    # github (3个)
    "github-auth" "github-issues" "github-repo-management"
    # infrastructure (1个)
    "searxng-selfhost"
    # media (5个)
    "gif-search" "heartmula" "songsee" "spotify" "youtube-content"
    # mlops (5个)
    "audiocraft" "lm-evaluation-harness" "obliteratus" "segment-anything" "weights-and-biases"
    # note-taking (1个)
    "obsidian"
    # productivity (4个)
    "daily-weather-news" "maps" "nano-pdf" "teams-meeting-pipeline"
    # red-teaming (1个)
    "godmode"
    # research (1个)
    "llm-wiki"
    # smart-home (1个)
    "openhue"
    # social-media (1个)
    "xurl"
    # software-development (1个)
    "test-driven-development"
    # uncategorized (3个)
    "agency-agents" "dogfood" "yuanbao"
)

# 核心保护技能（永不归档）
CORE_SKILLS=(
    "hermes-agent" "hermes-maintenance" "skill-evolution-system"
    "skill-evolver" "darwin-skill" "agent-orchestration"
    "browser-automation" "code-review" "security-review"
    "effective-communication" "hermes-extension" "plan"
)

# 函数：检查技能是否存在
skill_exists() {
    local skill=$1
    hermes skills list 2>/dev/null | grep -q "$skill"
}

# 函数：检查技能是否已归档
skill_archived() {
    local skill=$1
    hermes curator list-archived 2>/dev/null | grep -q "$skill"
}

# 函数：归档（禁用）技能
archive_skill() {
    local skill=$1
    if skill_archived "$skill"; then
        echo -e "  ${YELLOW}⚠️  ${skill} 已归档，跳过${NC}"
        return 0
    fi
    if skill_exists "$skill"; then
        echo -n "  归档 $skill ... "
        local result
        result=$(hermes curator archive "$skill" 2>&1)
        if echo "$result" | grep -qi "archived\|success\|done"; then
            echo -e "${GREEN}✓ 已归档${NC}"
            return 0
        else
            echo -e "${RED}✗ 失败${NC}"
            echo "    错误: $result"
            return 1
        fi
    else
        echo -e "  ${YELLOW}⚠️  ${skill} 不存在，跳过${NC}"
        return 0
    fi
}

# 函数：恢复（启用）技能
restore_skill() {
    local skill=$1
    if ! skill_archived "$skill"; then
        echo -e "  ${YELLOW}⚠️  ${skill} 未归档，跳过${NC}"
        return 0
    fi
    echo -n "  恢复 $skill ... "
    local result
    result=$(hermes curator restore "$skill" 2>&1)
    if echo "$result" | grep -qi "restored\|success\|done"; then
        echo -e "${GREEN}✓ 已恢复${NC}"
        return 0
    else
        echo -e "${RED}✗ 失败${NC}"
        echo "    错误: $result"
        return 1
    fi
}

# 函数：显示帮助
show_help() {
    echo "用法: $0 <command> [options]"
    echo ""
    echo "命令:"
    echo "  disable    禁用（归档）所有不常用技能"
    echo "  enable     启用（恢复）所有已归档的不常用技能"
    echo "  enable-all 启用所有已归档的技能（包括其他技能）"
    echo "  status     显示当前技能状态"
    echo "  list       列出不常用技能列表"
    echo "  help       显示帮助信息"
    echo ""
    echo "示例:"
    echo "  $0 disable      # 禁用52个不常用技能"
    echo "  $0 enable       # 重新启用这52个技能"
    echo "  $0 status       # 查看当前状态"
    echo ""
    echo "核心保护技能（永不归档）:"
    for skill in "${CORE_SKILLS[@]}"; do
        echo "  - $skill"
    done
}

# 函数：显示状态
show_status() {
    echo -e "${BLUE}=== 技能状态报告 ===${NC}"
    echo ""
    echo "不常用技能总数: ${#UNUSED_SKILLS[@]}"
    echo ""
    
    local archived_count=0
    local active_count=0
    
    for skill in "${UNUSED_SKILLS[@]}"; do
        if skill_archived "$skill"; then
            echo -e "  ${RED}✗ 已归档${NC}: $skill"
            ((archived_count++))
        else
            echo -e "  ${GREEN}✓ 已启用${NC}: $skill"
            ((active_count++))
        fi
    done
    
    echo ""
    echo "统计:"
    echo "  已启用: $active_count"
    echo "  已归档: $archived_count"
    echo "  总计:   ${#UNUSED_SKILLS[@]}"
}

# 函数：列出技能
list_skills() {
    echo -e "${BLUE}=== 不常用技能列表（${#UNUSED_SKILLS[@]}个）===${NC}"
    echo ""
    
    echo "【apple】(5)"
    echo "  apple-notes apple-reminders findmy imessage macos-computer-use"
    echo ""
    echo "【autonomous-ai-agents】(5)"
    echo "  claude-code cli-anything codex kanban-codex-lane opencode"
    echo ""
    echo "【creative】(12)"
    echo "  architecture-diagram ascii-art ascii-video baoyu-comic design-md"
    echo "  manim-video p5js pixel-art popular-web-designs pretext"
    echo "  songwriting-and-ai-music touchdesigner-mcp"
    echo ""
    echo "【email】(1)"
    echo "  himalaya"
    echo ""
    echo "【gaming】(2)"
    echo "  minecraft-modpack-server pokemon-player"
    echo ""
    echo "【github】(3)"
    echo "  github-auth github-issues github-repo-management"
    echo ""
    echo "【infrastructure】(1)"
    echo "  searxng-selfhost"
    echo ""
    echo "【media】(5)"
    echo "  gif-search heartmula songsee spotify youtube-content"
    echo ""
    echo "【mlops】(5)"
    echo "  audiocraft lm-evaluation-harness obliteratus segment-anything weights-and-biases"
    echo ""
    echo "【note-taking】(1)"
    echo "  obsidian"
    echo ""
    echo "【productivity】(4)"
    echo "  daily-weather-news maps nano-pdf teams-meeting-pipeline"
    echo ""
    echo "【red-teaming】(1)"
    echo "  godmode"
    echo ""
    echo "【research】(1)"
    echo "  llm-wiki"
    echo ""
    echo "【smart-home】(1)"
    echo "  openhue"
    echo ""
    echo "【social-media】(1)"
    echo "  xurl"
    echo ""
    echo "【software-development】(1)"
    echo "  test-driven-development"
    echo ""
    echo "【uncategorized】(3)"
    echo "  agency-agents dogfood yuanbao"
    echo ""
    echo -e "${GREEN}核心保护技能（永不归档）:${NC}"
    for skill in "${CORE_SKILLS[@]}"; do
        echo "  - $skill"
    done
}

# 主逻辑
command="${1:-help}"

case "$command" in
    disable)
        echo -e "${BLUE}=== 开始禁用不常用技能 ===${NC}"
        echo "待处理技能数: ${#UNUSED_SKILLS[@]}"
        echo ""
        
        disabled_count=0
        failed_count=0
        skipped_count=0
        
        for skill in "${UNUSED_SKILLS[@]}"; do
            # 检查是否在核心保护列表中
            is_core=false
            for core in "${CORE_SKILLS[@]}"; do
                if [[ "$skill" == "$core" ]]; then
                    is_core=true
                    break
                fi
            done
            
            if $is_core; then
                echo -e "  ${YELLOW}⚠️  ${skill} 是核心技能，跳过${NC}"
                ((skipped_count++))
                continue
            fi
            
            if archive_skill "$skill"; then
                ((disabled_count++))
            else
                ((failed_count++))
            fi
        done
        
        echo ""
        echo -e "${GREEN}=== 完成 ===${NC}"
        echo "  已禁用: $disabled_count"
        echo "  跳过:   $skipped_count"
        echo "  失败:   $failed_count"
        echo ""
        echo "要重新启用，运行: $0 enable"
        ;;
        
    enable)
        echo -e "${BLUE}=== 开始启用不常用技能 ===${NC}"
        echo ""
        
        enabled_count=0
        failed_count=0
        
        for skill in "${UNUSED_SKILLS[@]}"; do
            if restore_skill "$skill"; then
                ((enabled_count++))
            else
                ((failed_count++))
            fi
        done
        
        echo ""
        echo -e "${GREEN}=== 完成 ===${NC}"
        echo "  已启用: $enabled_count"
        echo "  失败:   $failed_count"
        echo ""
        echo "要再次禁用，运行: $0 disable"
        ;;
        
    enable-all)
        echo -e "${BLUE}=== 开始启用所有已归档技能 ===${NC}"
        echo ""
        
        # 获取所有已归档的技能
        archived_output=$(hermes curator list-archived 2>/dev/null)
        
        if [[ -z "$archived_output" ]] || echo "$archived_output" | grep -qi "no archived"; then
            echo -e "${YELLOW}没有已归档的技能${NC}"
            exit 0
        fi
        
        enabled_count=0
        failed_count=0
        
        # 解析归档列表
        while IFS= read -r line; do
            # 提取技能名（假设格式为 "- skill-name" 或类似）
            skill=$(echo "$line" | sed -n 's/^[[:space:]]*[-*][[:space:]]*\([a-zA-Z0-9_-]*\).*/\1/p')
            if [[ -n "$skill" ]]; then
                if restore_skill "$skill"; then
                    ((enabled_count++))
                else
                    ((failed_count++))
                fi
            fi
        done <<< "$archived_output"
        
        echo ""
        echo -e "${GREEN}=== 完成 ===${NC}"
        echo "  已启用: $enabled_count"
        echo "  失败:   $failed_count"
        ;;
        
    status)
        show_status
        ;;
        
    list)
        list_skills
        ;;
        
    help|*)
        show_help
        ;;
esac
