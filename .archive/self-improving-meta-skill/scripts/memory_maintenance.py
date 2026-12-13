#!/usr/bin/env python3
"""
Memory Maintenance — 自动整理、合并、精简记忆文件

功能：
1. 容量监控：MEMORY.md > 10K 或 USER.md > 5K 时告警
2. 重复检测：识别相似条目并建议合并
3. 过时清理：删除明确过时的信息（如已完成状态）
4. 结构优化：规范化分隔符，确保格式一致
5. 生成精简报告：展示变更内容等待用户确认
"""

import os
import re
import json
from datetime import datetime, timezone
from pathlib import Path

TZ_OFFSET = 8 * 3600

def now_shanghai():
    return datetime.fromtimestamp(__import__('time').time() + TZ_OFFSET, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

def tz_now():
    return datetime.fromtimestamp(__import__('time').time() + TZ_OFFSET, tz=timezone.utc)

# === 配置 ===
MEMORY_DIR = Path(os.path.expanduser("~/.hermes/memories"))
MEMORY_FILE = MEMORY_DIR / "MEMORY.md"
USER_FILE = MEMORY_DIR / "USER.md"

# 阈值
MEMORY_SIZE_LIMIT = 10000  # chars
USER_SIZE_LIMIT = 5000     # chars
DUPLICATE_THRESHOLD = 0.7  # 相似度阈值

# 过时关键词（含这些的条目可能已过时）
OUTDATED_PATTERNS = [
    r"已修复[:：]",
    r"已删除[:：]",
    r"已从配置删除",
    r"端点失效",
    r"API 已下线",
    r"完全失效",
    r"等待配置",
    r"等待用户",
]

def load_memory():
    """加载 MEMORY.md 内容"""
    if MEMORY_FILE.exists():
        return MEMORY_FILE.read_text(encoding="utf-8")
    return ""

def load_user():
    """加载 USER.md 内容"""
    if USER_FILE.exists():
        return USER_FILE.read_text(encoding="utf-8")
    return ""

def split_sections(content, delimiter="§"):
    """按分隔符分割内容为条目列表"""
    sections = [s.strip() for s in content.split(delimiter) if s.strip()]
    return sections

def get_memory_stats():
    """获取记忆文件统计"""
    mem_content = load_memory()
    user_content = load_user()
    
    mem_size = len(mem_content)
    user_size = len(user_content)
    mem_sections = split_sections(mem_content)
    user_sections = split_sections(user_content)
    
    return {
        "memory": {
            "size": mem_size,
            "sections": len(mem_sections),
            "over_limit": mem_size > MEMORY_SIZE_LIMIT,
            "limit": MEMORY_SIZE_LIMIT
        },
        "user": {
            "size": user_size,
            "sections": len(user_sections),
            "over_limit": user_size > USER_SIZE_LIMIT,
            "limit": USER_SIZE_LIMIT
        }
    }

def detect_duplicates(content, min_length=30):
    """检测重复或高度相似的条目"""
    sections = split_sections(content)
    duplicates = []
    
    for i, s1 in enumerate(sections):
        if len(s1) < min_length:
            continue
        for j, s2 in enumerate(sections[i+1:], i+1):
            if len(s2) < min_length:
                continue
            # 简单相似度：共同前缀/后缀检测
            s1_first = s1[:50].lower()
            s2_first = s2[:50].lower()
            s1_last = s1[-50:].lower()
            s2_last = s2[-50:].lower()
            
            # 如果开头或结尾高度相似
            if (s1_first == s2_first or s1_last == s2_last):
                duplicates.append({
                    "section_a": i,
                    "section_b": j,
                    "content_a": s1[:100],
                    "content_b": s2[:100]
                })
    
    return duplicates

def detect_outdated(content):
    """检测可能过时的条目"""
    sections = split_sections(content)
    outdated = []
    
    for i, section in enumerate(sections):
        for pattern in OUTDATED_PATTERNS:
            if re.search(pattern, section):
                outdated.append({
                    "section_index": i,
                    "content": section[:150],
                    "reason": f"匹配过时模式: {pattern}"
                })
                break
    
    return outdated

def suggest_cleanup():
    """生成清理建议"""
    stats = get_memory_stats()
    mem_dups = detect_duplicates(load_memory())
    user_dups = detect_duplicates(load_user())
    mem_outdated = detect_outdated(load_memory())
    user_outdated = detect_outdated(load_user())
    
    suggestions = []
    
    # 容量检查
    if stats["memory"]["over_limit"]:
        suggestions.append({
            "type": "capacity",
            "target": "MEMORY.md",
            "current": stats["memory"]["size"],
            "limit": stats["memory"]["limit"],
            "action": "精简内容，目标 < 10K chars"
        })
    
    if stats["user"]["over_limit"]:
        suggestions.append({
            "type": "capacity",
            "target": "USER.md",
            "current": stats["user"]["size"],
            "limit": stats["user"]["limit"],
            "action": "精简内容，目标 < 5K chars"
        })
    
    # 重复检测
    if mem_dups:
        suggestions.append({
            "type": "duplicate",
            "target": "MEMORY.md",
            "count": len(mem_dups),
            "examples": mem_dups[:3]
        })
    
    if user_dups:
        suggestions.append({
            "type": "duplicate",
            "target": "USER.md",
            "count": len(user_dups),
            "examples": user_dups[:3]
        })
    
    # 过时检测
    if mem_outdated:
        suggestions.append({
            "type": "outdated",
            "target": "MEMORY.md",
            "count": len(mem_outdated),
            "items": mem_outdated[:5]
        })
    
    if user_outdated:
        suggestions.append({
            "type": "outdated",
            "target": "USER.md",
            "count": len(user_outdated),
            "items": user_outdated[:5]
        })
    
    return {
        "stats": stats,
        "suggestions": suggestions,
        "timestamp": now_shanghai(),
        "needs_attention": len(suggestions) > 0
    }

def generate_report():
    """生成记忆整理报告"""
    result = suggest_cleanup()
    
    lines = []
    lines.append(f"# 记忆整理报告")
    lines.append(f"生成时间: {result['timestamp']}")
    lines.append("")
    
    # 当前状态
    lines.append("## 当前状态")
    lines.append(f"- MEMORY.md: {result['stats']['memory']['size']:,} chars ({result['stats']['memory']['sections']} 条目)")
    lines.append(f"- USER.md: {result['stats']['user']['size']:,} chars ({result['stats']['user']['sections']} 条目)")
    lines.append("")
    
    if result['suggestions']:
        lines.append("## 需要处理的问题")
        for s in result['suggestions']:
            lines.append(f"### {s['type'].upper()} — {s['target']}")
            if s['type'] == 'capacity':
                lines.append(f"- 当前: {s['current']:,} chars, 限制: {s['limit']:,} chars")
                lines.append(f"- 建议: {s['action']}")
            elif s['type'] == 'duplicate':
                lines.append(f"- 检测到 {s['count']} 组潜在重复")
            elif s['type'] == 'outdated':
                lines.append(f"- 检测到 {s['count']} 条可能过时的内容")
                for item in s.get('items', [])[:3]:
                    lines.append(f"  - {item['content'][:80]}...")
            lines.append("")
    else:
        lines.append("## 状态良好")
        lines.append("记忆文件容量正常，未发现明显重复或过时内容。")
        lines.append("")
    
    lines.append("## 下次检查")
    lines.append(f"建议每周运行一次记忆整理，或在以下情况手动触发：")
    lines.append("- MEMORY.md 超过 10K chars")
    lines.append("- 感觉记忆内容混乱")
    lines.append("- 发现重复条目影响理解")
    
    report = "\n".join(lines)
    
    # 保存报告
    report_dir = Path(os.path.expanduser("~/.hermes/self-improve/reports"))
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / f"memory-report-{tz_now().strftime('%Y%m%d-%H%M')}.md"
    report_path.write_text(report, encoding="utf-8")
    
    return report, report_path, result

def auto_cleanup(max_savings=2000):
    """
    自动清理（仅执行低风险操作）
    - 删除明确过时的条目
    - 不删除、不合并用户未确认的内容
    """
    mem_content = load_memory()
    user_content = load_user()
    
    changes = []
    
    # 清理 MEMORY.md
    mem_sections = split_sections(mem_content)
    new_mem_sections = []
    mem_savings = 0
    
    for section in mem_sections:
        is_outdated = False
        for pattern in OUTDATED_PATTERNS:
            if re.search(pattern, section):
                is_outdated = True
                break
        
        if is_outdated and mem_savings < max_savings:
            mem_savings += len(section)
            changes.append({
                "file": "MEMORY.md",
                "action": "delete_outdated",
                "content": section[:100]
            })
        else:
            new_mem_sections.append(section)
    
    # 清理 USER.md（更保守，只告警不自动删）
    user_sections = split_sections(user_content)
    user_outdated_count = 0
    for section in user_sections:
        for pattern in OUTDATED_PATTERNS:
            if re.search(pattern, section):
                user_outdated_count += 1
                break
    
    if user_outdated_count > 0:
        changes.append({
            "file": "USER.md",
            "action": "alert_outdated",
            "count": user_outdated_count
        })
    
    # 写回 MEMORY.md（如果有删除）
    if len(new_mem_sections) < len(mem_sections):
        new_mem_content = "§\n\n".join(new_mem_sections)
        MEMORY_FILE.write_text(new_mem_content, encoding="utf-8")
        changes.append({
            "file": "MEMORY.md",
            "action": "written",
            "sections_removed": len(mem_sections) - len(new_mem_sections)
        })
    
    return {
        "changes": changes,
        "memory_savings": mem_savings,
        "timestamp": now_shanghai()
    }


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        # 无参数（cron 默认调用）：执行完整安全维护流程 check + auto-clean + report，exit 0
        result = suggest_cleanup()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        changes = auto_cleanup()
        print("auto-clean 变更:")
        print(json.dumps(changes, ensure_ascii=False, indent=2))
        report, path, rep_result = generate_report()
        print(f"报告已生成: {path}")
        print(f"需要处理: {'是' if rep_result['needs_attention'] else '否'}")
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "report":
        report, path, result = generate_report()
        print(f"报告已生成: {path}")
        print(f"需要处理: {'是' if result['needs_attention'] else '否'}")
        print("\n" + report)
    
    elif cmd == "check":
        result = suggest_cleanup()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif cmd == "auto-clean":
        changes = auto_cleanup()
        print(json.dumps(changes, ensure_ascii=False, indent=2))
    
    elif cmd == "stats":
        stats = get_memory_stats()
        print(json.dumps(stats, ensure_ascii=False, indent=2))
    
    else:
        print(f"未知命令: {cmd}")
        sys.exit(1)
