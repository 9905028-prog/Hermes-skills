#!/usr/bin/env python3
"""
Self-Improving Meta-Skill — 自动捕获错误+用户纠正，形成自我进化闭环

功能：
1. 记录命令执行失败模式 (terminal/tool errors)
2. 记录用户纠正模式 (user corrections)
3. 阈值触发：同一模式出现2+次 → 自动生成skill补丁
4. 生成月度改进报告
"""

import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# === 配置 ===
DATA_DIR = Path(os.path.expanduser("~/.hermes/self-improve"))
PATTERNS_FILE = DATA_DIR / "patterns.json"
SKILLS_DIR = Path(os.path.expanduser("~/.hermes/skills"))
REPORT_DIR = DATA_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# 阈值：同一模式出现几次后自动干预
AUTO_PATCH_THRESHOLD = 2
# 阈值：同一模式出现几次后建议创建新技能
NEW_SKILL_THRESHOLD = 3

# 时区偏移（Asia/Shanghai = UTC+8）
TZ_OFFSET = 8 * 3600

def now_shanghai():
    return datetime.fromtimestamp(time.time() + TZ_OFFSET, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

def tz_now():
    return datetime.fromtimestamp(time.time() + TZ_OFFSET, tz=timezone.utc)

def load_patterns():
    """加载错误模式数据库"""
    if PATTERNS_FILE.exists():
        try:
            return json.loads(PATTERNS_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"version": 2, "patterns": [], "meta": {"last_updated": None, "total_incidents": 0}}

def save_patterns(data):
    """保存错误模式数据库"""
    data["meta"]["last_updated"] = now_shanghai()
    PATTERNS_FILE.parent.mkdir(parents=True, exist_ok=True)
    PATTERNS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def record_error(error_type, error_signature, context, correction=None, related_skill=None):
    """
    记录一个错误/纠正事件
    
    Args:
        error_type: "terminal_error" | "tool_error" | "user_correction" | "api_failure"
        error_signature: 错误签名（可哈希的字符串，用于去重）
        context: 上下文描述（命令、场景等）
        correction: 用户给出的纠正（如果有）
        related_skill: 相关的技能名称（如果有）
    """
    data = load_patterns()
    
    # 查找是否已有相同签名
    for p in data["patterns"]:
        if p["signature"] == error_signature:
            p["count"] += 1
            p["last_seen"] = now_shanghai()
            if correction and correction not in p["corrections"]:
                p["corrections"].append(correction)
            if related_skill and related_skill not in p["related_skills"]:
                p["related_skills"].append(related_skill)
            p["contexts"].append(context)
            # 只保留最近5条上下文
            if len(p["contexts"]) > 5:
                p["contexts"] = p["contexts"][-5:]
            break
    else:
        # 新模式
        data["patterns"].append({
            "signature": error_signature,
            "type": error_type,
            "count": 1,
            "first_seen": now_shanghai(),
            "last_seen": now_shanghai(),
            "contexts": [context],
            "corrections": [correction] if correction else [],
            "related_skills": [related_skill] if related_skill else [],
            "patched_skill": None,  # 已修补的技能名
            "resolved": False
        })
    
    data["meta"]["total_incidents"] += 1
    save_patterns(data)
    
    return data

def check_thresholds():
    """
    检查是否有模式达到阈值，需要自动干预
    返回待处理的 action 列表
    """
    data = load_patterns()
    actions = []
    
    for p in data["patterns"]:
        if p["resolved"]:
            continue
        
        if p["count"] >= AUTO_PATCH_THRESHOLD and not p["patched_skill"]:
            # 需要修补技能
            for skill_name in p["related_skills"]:
                skill_path = find_skill_path(skill_name)
                if skill_path:
                    actions.append({
                        "action": "patch_skill",
                        "signature": p["signature"],
                        "skill_name": skill_name,
                        "skill_path": skill_path,
                        "pattern": p,
                        "reason": f"模式 '{p['signature']}' 出现 {p['count']} 次，达到自动修补阈值"
                    })
        
        if p["count"] >= NEW_SKILL_THRESHOLD and not p["related_skills"]:
            # 建议创建新技能
            # 解析上下文，提取场景关键词
            top_contexts = p["contexts"][:3]
            actions.append({
                "action": "suggest_new_skill",
                "signature": p["signature"],
                "pattern": p,
                "reason": f"模式 '{p['signature']}' 出现 {p['count']} 次，且无关联技能，建议创建新技能",
                "suggested_contexts": top_contexts
            })
    
    return actions

def find_skill_path(skill_name):
    """在技能目录中查找技能路径"""
    if not SKILLS_DIR.exists():
        return None
    
    for root, dirs, files in os.walk(str(SKILLS_DIR)):
        if "SKILL.md" in files:
            dirname = os.path.basename(root)
            if dirname == skill_name:
                return os.path.join(root, "SKILL.md")
    return None

def generate_report():
    """生成改进报告"""
    data = load_patterns()
    actions = check_thresholds()
    
    lines = []
    lines.append(f"# Self-Improving 报告\n")
    lines.append(f"生成时间: {now_shanghai()}\n")
    lines.append(f"总记录事件: {data['meta']['total_incidents']}\n")
    lines.append(f"活跃模式: {len([p for p in data['patterns'] if not p['resolved']])}\n")
    lines.append(f"已解决: {len([p for p in data['patterns'] if p['resolved']])}\n")
    
    # 活跃模式
    active = [p for p in data["patterns"] if not p["resolved"]]
    if active:
        lines.append("\n## 活跃模式\n")
        for p in sorted(active, key=lambda x: x["count"], reverse=True):
            lines.append(f"### {p['signature']}")
            lines.append(f"- 类型: {p['type']}")
            lines.append(f"- 出现次数: {p['count']}")
            lines.append(f"- 首次: {p['first_seen']}")
            lines.append(f"- 最近: {p['last_seen']}")
            if p["corrections"]:
                lines.append(f"- 纠正方案: {p['corrections'][-1]}")
            if p["patched_skill"]:
                lines.append(f"- 已修补技能: {p['patched_skill']}")
            lines.append("")
    
    # 待处理动作
    if actions:
        lines.append("\n## 待处理动作\n")
        for a in actions:
            lines.append(f"- [{a['action']}] {a['reason']}")
    
    report_content = "\n".join(lines)
    
    # 保存报告
    report_path = REPORT_DIR / f"report-{tz_now().strftime('%Y%m%d-%H%M')}.md"
    report_path.write_text(report_content, encoding="utf-8")
    
    return report_content, report_path, actions

def mark_resolved(signature):
    """标记一个模式为已解决"""
    data = load_patterns()
    for p in data["patterns"]:
        if p["signature"] == signature:
            p["resolved"] = True
            break
    save_patterns(data)

def mark_patched(signature, skill_name):
    """标记一个模式对应的技能已修补"""
    data = load_patterns()
    for p in data["patterns"]:
        if p["signature"] == signature:
            p["patched_skill"] = skill_name
            p["resolved"] = True
            break
    save_patterns(data)

def get_stats():
    """获取统计数据（用于cron报告）"""
    data = load_patterns()
    active = [p for p in data["patterns"] if not p["resolved"]]

    return {
        "total_incidents": data["meta"]["total_incidents"],
        "active_patterns": len(active),
        "resolved_patterns": len([p for p in data["patterns"] if p["resolved"]]),
        "total_patterns": len(data["patterns"]),
        "needs_attention": len(check_thresholds()),
        "top_patterns": sorted(active, key=lambda x: x["count"], reverse=True)[:5]
    }


# ===== 增强能力：自动检测模式 =====

# 常见错误模式签名映射（从终端输出自动提取）
ERROR_PATTERNS = [
    # 网络相关
    (r"timed?\s*out", "timeout error"),
    (r"connection\s*(refused|reset|aborted|closed)", "connection error"),
    (r"cannot\s*connect", "connection error"),
    (r"no\s*route\s*to\s*host", "network unreachable"),
    (r"resolve\s*hostname", "DNS resolution failed"),
    (r"name\s*or\s*service\s*not\s*known", "DNS resolution failed"),
    # 权限相关
    (r"permission\s*denied", "permission denied"),
    (r"access\s*denied", "access denied"),
    (r"not\s*authorized", "not authorized"),
    (r"EACCES", "permission denied (EACCES)"),
    # 文件系统
    (r"(file|directory)\s*not\s*found", "file not found"),
    (r"no\s*such\s*file", "file not found"),
    (r"is\s*a\s*directory", "is a directory error"),
    (r"disk\s*(full|quota)", "disk full"),
    # 内存
    (r"out\s*of\s*memory", "out of memory (OOM)"),
    (r"cannot\s*allocate\s*memory", "memory allocation failed"),
    (r"killed\s*\d+", "process killed (OOM)"),
    (r"memory\s*leak", "memory leak detected"),
    # Python 相关
    (r"ModuleNotFoundError", "python module not found"),
    (r"ImportError", "python import error"),
    (r"SyntaxError", "python syntax error"),
    (r"IndentationError", "python indentation error"),
    (r"TypeError", "python type error"),
    (r"ValueError", "python value error"),
    (r"KeyError", "python key error"),
    (r"IndexError", "python index error"),
    (r"AttributeError", "python attribute error"),
    (r"pip.*(install|download).*error", "pip install error"),
    (r"version.*conflict", "version conflict"),
    (r"ABI.*version", "ABI version mismatch"),
    # 工具相关
    (r"command\s*not\s*found", "command not found"),
    (r"not\s*recognized", "command not recognized"),
    (r"is\s*not\s*recognized", "command not recognized"),
    (r"exit\s*code\s*[1-9]", "non-zero exit code"),
    (r"failed\s*to\s*start", "failed to start"),
    (r"port\s*(already|in use|occupied)", "port already in use"),
    (r"address\s*already\s*in\s*use", "port already in use"),
    # 进程相关
    (r"cannot\s*kill.*process", "cannot kill process"),
    (r"process\s*not\s*found", "process not found"),
    (r"access\s*is\s*denied", "access denied"),
    (r"参数错误|参数不正确", "parameter error"),
]


def watch_output(text, context="", related_skill=None):
    """自动扫描终端输出，识别错误模式并记录"""
    if not text or len(text) < 5:
        return []

    detected = []
    for pattern, signature in ERROR_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            # 记录匹配到的模式
            record_error(
                error_type="auto_detected",
                error_signature=signature,
                context=context or text[:200],
                correction=None,
                related_skill=related_skill
            )
            detected.append(signature)
    return detected


def watch_command(command, output, exit_code, context=""):
    """记录命令执行结果，自动检测错误"""
    recorded = []
    if exit_code != 0:
        # 非零退出码本身就是一种模式
        sig = "exit code " + str(exit_code) + " (" + command.split()[0] + ")"
        record_error(
            error_type="terminal_error",
            error_signature=sig,
            context=context or (command[:100] + " -> " + output[:200]),
            correction=None,
            related_skill=None
        )
        recorded.append(sig)

    # 自动扫描输出中的错误模式
    detected = watch_output(output, context=context or command[:100])
    recorded.extend(detected)
    return recorded


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: self_improve.py <command> [args]")
        print("命令:")
        print("  report          — 生成改进报告")
        print("  check           — 检查阈值并输出待处理动作")
        print("  stats           — 输出统计数据")
        print("  record <args>   — 记录事件（JSON格式）")
        print("  watch <text>    — 自动扫描文本中的错误模式")
        print("  learn <cmd> <out> <code> — 从命令执行结果中学习")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "report":
        content, path, actions = generate_report()
        print(f"报告已生成: {path}")
        print(f"待处理动作: {len(actions)}")
        if actions:
            for a in actions:
                print(f"  [{a['action']}] {a['reason']}")

    elif cmd == "check":
        actions = check_thresholds()
        if actions:
            print(json.dumps(actions, ensure_ascii=False, indent=2))
        else:
            print("[]")

    elif cmd == "stats":
        stats = get_stats()
        for k, v in stats.items():
            print(f"{k}: {v}")

    elif cmd == "record":
        try:
            args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
            record_error(
                error_type=args.get("type", "unknown"),
                error_signature=args.get("signature", "unknown"),
                context=args.get("context", ""),
                correction=args.get("correction"),
                related_skill=args.get("skill")
            )
            print("已记录")
        except (json.JSONDecodeError, IndexError) as e:
            print(f"参数错误: {e}")
            sys.exit(1)

    elif cmd == "watch":
        """watch <text> [context] [skill] — 自动扫描文本中的错误模式"""
        text = sys.argv[2] if len(sys.argv) > 2 else ""
        context = sys.argv[3] if len(sys.argv) > 3 else ""
        skill = sys.argv[4] if len(sys.argv) > 4 else None
        detected = watch_output(text, context=context, related_skill=skill)
        if detected:
            print(f"检测到 {len(detected)} 个模式: {', '.join(detected)}")
        else:
            print("未检测到已知错误模式")

    elif cmd == "learn":
        """learn <command> <output> <exit_code> — 从命令执行结果中学习"""
        cmd_text = sys.argv[2] if len(sys.argv) > 2 else ""
        out_text = sys.argv[3] if len(sys.argv) > 3 else ""
        exit_code = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        recorded = watch_command(cmd_text, out_text, exit_code)
        if recorded:
            print(f"已记录 {len(recorded)} 个模式: {', '.join(recorded)}")
        else:
            print("未检测到错误模式")

    else:
        print(f"未知命令: {cmd}")
        sys.exit(1)