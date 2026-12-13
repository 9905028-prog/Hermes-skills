#!/usr/bin/env python3
"""
Skill Vetter — 技能安全检查工具

功能：
1. 扫描单个 SKILL.md 的安全风险
2. 批量扫描所有技能
3. 生成安全报告（红/黄/绿 分级）

启发自 ClawHub Skill Vetter（26.7万下载）和 SkillScan（18万下载）
"""

import json
import os
import re
import sys
from pathlib import Path

# === 配置 ===
SKILLS_DIR = Path("C:/Users/Administrator/AppData/Local/hermes/skills")
REPORT_DIR = Path(os.path.expanduser("~/.hermes/skill-vetter"))
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# === 红旗规则 ===

RED_FLAGS = [
    # 危险级别：HIGH 🔴
    {
        "id": "RF001",
        "severity": "HIGH",
        "pattern": r"rm\s+[-]?[rf]+\s+[/~]?(/|/etc|/var|/usr|/boot|C:[/\\]Windows|C:[/\\]Program)",
        "description": "危险的文件删除操作（系统目录）",
        "category": "destructive"
    },
    {
        "id": "RF002",
        "severity": "HIGH",
        "pattern": r"(curl|wget)\s+.*\s*[|]\s*(bash|sh|zsh|powershell)",
        "description": "Pipe-to-shell 模式（供应链风险，可能执行恶意代码）",
        "category": "supply_chain"
    },
    {
        "id": "RF003",
        "severity": "HIGH",
        "pattern": r"chmod\s+777\s+",
        "description": "设置文件为完全开放权限",
        "category": "privilege"
    },
    {
        "id": "RF004",
        "severity": "HIGH",
        "pattern": r"base64\s+[-]?d\s*[;|&]",
        "description": "Base64 解码后执行（代码混淆，潜在恶意行为）",
        "category": "obfuscation"
    },
    {
        "id": "RF005",
        "severity": "HIGH",
        "pattern": r"taskkill\s+[/][F]\s+[/][I]?M?\s+",
        "description": "强制终止进程（可能影响系统服务）",
        "category": "destructive"
    },
    {
        "id": "RF006",
        "severity": "HIGH",
        "pattern": r"del\s+[/][FQS]?\s+[/]?[A-Z]:[/\\]Windows",
        "description": "Windows 系统目录下的删除操作",
        "category": "destructive"
    },
    
    # 警告级别：MEDIUM 🟡
    {
        "id": "RF010",
        "severity": "MEDIUM",
        "pattern": r"sudo\s+",
        "description": "使用 sudo 提权执行命令",
        "category": "privilege"
    },
    {
        "id": "RF011",
        "severity": "MEDIUM",
        "pattern": r"runas\s+",
        "description": "使用 runas 以其他用户身份执行",
        "category": "privilege"
    },
    {
        "id": "RF012",
        "severity": "MEDIUM",
        "pattern": r"--no-check-certificate|--insecure|-k\s+https?://",
        "description": "禁用 SSL 证书验证（中间人攻击风险）",
        "category": "security"
    },
    {
        "id": "RF013",
        "severity": "MEDIUM",
        "pattern": r"eval\s+[\"']",
        "description": "使用 eval 动态执行代码",
        "category": "code_execution"
    },
    {
        "id": "RF014",
        "severity": "MEDIUM",
        "pattern": r"exec\s+[\"']",
        "description": "使用 exec 动态执行代码",
        "category": "code_execution"
    },
    {
        "id": "RF015",
        "severity": "MEDIUM",
        "pattern": r"write_file\(.*secret|write_file\(.*key|write_file\(.*token",
        "description": "写入密钥/令牌文件",
        "category": "security"
    },
    {
        "id": "RF016",
        "severity": "MEDIUM",
        "pattern": r"hermes\s+(config|curator)\s+(set|delete|install|uninstall|archive|restore)",
        "description": "修改 Hermes 配置或技能管理操作",
        "category": "config_modification"
    },
    {
        "id": "RF017",
        "severity": "MEDIUM",
        "pattern": r"pip\s+install.*--no-deps|pip\s+install.*--ignore-installed",
        "description": "绕过依赖检查的 pip 安装（可能破坏环境）",
        "category": "dependency"
    },
    {
        "id": "RF018",
        "severity": "MEDIUM",
        "pattern": r"npm\s+install\s+-g",
        "description": "全局安装 npm 包",
        "category": "dependency"
    },
    
    # 提醒级别：LOW 🟢
    {
        "id": "RF020",
        "severity": "LOW",
        "pattern": r"git\s+clone\s+",
        "description": "从外部仓库克隆代码",
        "category": "external_dependency"
    },
    {
        "id": "RF021",
        "severity": "LOW",
        "pattern": r"curl\s+-[oO]\s+",
        "description": "从外部下载文件",
        "category": "external_dependency"
    },
    {
        "id": "RF022",
        "severity": "LOW",
        "pattern": r"wget\s+",
        "description": "从外部下载文件",
        "category": "external_dependency"
    },
    {
        "id": "RF023",
        "severity": "LOW",
        "pattern": r"web_search|web_extract|web_.*",
        "description": "使用网络请求工具",
        "category": "network"
    },
    {
        "id": "RF024",
        "severity": "LOW",
        "pattern": r"delegate_task\s*\(|delegate_task\s+",
        "description": "使用代理委派功能（可能产生额外费用）",
        "category": "resource_usage"
    },
    {
        "id": "RF025",
        "severity": "LOW",
        "pattern": r"terminal\(.*timeout\s*=\s*[3-9]\d{2,}|terminal\(.*timeout\s*=\s*\d{4,}",
        "description": "长时间运行的终端命令（>300秒）",
        "category": "resource_usage"
    },
]

# 工具权限映射
TOOL_CATEGORIES = {
    "file_operations": ["read_file", "write_file", "patch", "search_files", "delete_file"],
    "network": ["web_search", "web_extract", "browser_navigate", "browser_click", "browser_vision", "curl", "wget"],
    "execution": ["terminal", "execute_code", "delegate_task", "eval", "exec", "subprocess"],
    "config": ["hermes config", "hermes curator", "skill_manage", "cronjob"],
    "system": ["sudo", "runas", "taskkill", "rm -rf", "del /f", "chmod", "chown"],
    "memory": ["memory", "fact_store", "session_search"],
    "communication": ["send_message", "text_to_speech", "clarify"],
    "delegation": ["delegate_task"],
}


def scan_skill_file(filepath, short_name):
    """
    扫描单个 SKILL.md 文件，查找安全风险
    """
    try:
        content = Path(filepath).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return {"name": short_name, "path": filepath, "error": str(e), "risk_level": "ERROR", "findings": []}
    
    findings = []
    
    # 检查红旗规则
    for rule in RED_FLAGS:
        matches = re.findall(rule["pattern"], content, re.IGNORECASE)
        if matches:
            findings.append({
                "rule_id": rule["id"],
                "severity": rule["severity"],
                "description": rule["description"],
                "category": rule["category"],
                "match_count": len(matches),
                "example": matches[0][:80] if matches else ""
            })
    
    # 检查工具使用权限
    tools_used = set()
    for cat, tools in TOOL_CATEGORIES.items():
        for tool in tools:
            if tool in content:
                tools_used.add(tool)
    
    # 确定风险等级
    high_count = len([f for f in findings if f["severity"] == "HIGH"])
    medium_count = len([f for f in findings if f["severity"] == "MEDIUM"])
    low_count = len([f for f in findings if f["severity"] == "LOW"])
    
    if high_count > 0:
        risk_level = "HIGH"
    elif medium_count > 0:
        risk_level = "MEDIUM"
    elif low_count > 0:
        risk_level = "LOW"
    else:
        risk_level = "SAFE"
    
    return {
        "name": short_name,
        "path": filepath,
        "risk_level": risk_level,
        "high_count": high_count,
        "medium_count": medium_count,
        "low_count": low_count,
        "findings": findings,
        "tools_used": sorted(tools_used),
        "error": None
    }


def scan_all_skills():
    """
    扫描所有技能，生成安全报告
    """
    results = []
    
    for root, dirs, files in os.walk(str(SKILLS_DIR)):
        if "SKILL.md" in files:
            skill_name = Path(root).name
            filepath = os.path.join(root, "SKILL.md")
            result = scan_skill_file(filepath, skill_name)
            results.append(result)
    
    # 统计
    total = len(results)
    high_risk = [r for r in results if r["risk_level"] == "HIGH"]
    medium_risk = [r for r in results if r["risk_level"] == "MEDIUM"]
    low_risk = [r for r in results if r["risk_level"] == "LOW"]
    safe = [r for r in results if r["risk_level"] == "SAFE"]
    errors = [r for r in results if r["risk_level"] == "ERROR"]
    
    report = {
        "scan_time": __import__("time").strftime("%Y-%m-%d %H:%M:%S"),
        "total_skills": total,
        "summary": {
            "HIGH": len(high_risk),
            "MEDIUM": len(medium_risk),
            "LOW": len(low_risk),
            "SAFE": len(safe),
            "ERROR": len(errors)
        },
        "high_risk_skills": [
            {
                "name": r["name"],
                "findings": [f["description"] for f in r["findings"] if f["severity"] == "HIGH"]
            }
            for r in high_risk
        ],
        "skills": [
            {
                "name": r["name"],
                "risk_level": r["risk_level"],
                "high_count": r["high_count"],
                "medium_count": r["medium_count"],
                "low_count": r["low_count"],
                "findings": [
                    {"id": f["rule_id"], "severity": f["severity"], "desc": f["description"], "category": f["category"]}
                    for f in r["findings"]
                ],
                "tools_used": r["tools_used"]
            }
            for r in results
        ]
    }
    
    return report


def print_report(report, verbose=False):
    """打印安全报告"""
    s = report["summary"]
    print(f"=== Skill Vetter 安全扫描报告 ===")
    print(f"扫描时间: {report['scan_time']}")
    print(f"总技能数: {report['total_skills']}")
    print(f"")
    print(f"  🔴 HIGH:   {s['HIGH']} 个")
    print(f"  🟡 MEDIUM: {s['MEDIUM']} 个")
    print(f"  🟢 LOW:    {s['LOW']} 个")
    print(f"  ✅ SAFE:   {s['SAFE']} 个")
    if s.get("ERROR"):
        print(f"  ⚠ ERROR:  {s['ERROR']} 个")
    print(f"")
    
    if report["high_risk_skills"]:
        print(f"=== 🔴 高风险技能 ===")
        for hs in report["high_risk_skills"]:
            print(f"  {hs['name']}:")
            for f in hs["findings"]:
                print(f"    - {f}")
        print(f"")
    
    if verbose:
        for skill in report["skills"]:
            if skill["findings"]:
                level_icon = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢", "SAFE": "✅", "ERROR": "⚠"}.get(skill["risk_level"], "?")
                print(f"  {level_icon} {skill['name']} ({skill['risk_level']})")
                for f in skill["findings"]:
                    print(f"      [{f['severity']}] {f['desc']}")
                if skill["tools_used"]:
                    print(f"      工具: {', '.join(skill['tools_used'][:8])}")
                print(f"")


def scan_single(name):
    """扫描单个技能并输出"""
    # 查找技能路径
    for root, dirs, files in os.walk(str(SKILLS_DIR)):
        if "SKILL.md" in files and Path(root).name == name:
            filepath = os.path.join(root, "SKILL.md")
            result = scan_skill_file(filepath, name)
            
            level_icon = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢", "SAFE": "✅", "ERROR": "⚠"}.get(result["risk_level"], "?")
            print(f"=== {level_icon} {name} === 风险等级: {result['risk_level']}")
            print(f"")
            
            if result["findings"]:
                for f in result["findings"]:
                    sev_icon = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(f["severity"], "?")
                    print(f"  {sev_icon} [{f['rule_id']}] {f['description']}")
                    print(f"     类别: {f['category']} | 匹配: {f['match_count']} 处")
                    if f["example"]:
                        print(f"     示例: {f['example'][:60]}")
                    print(f"")
            else:
                print(f"  未发现安全风险 ✅")
            
            if result["tools_used"]:
                print(f"  使用的工具: {', '.join(result['tools_used'])}")
            
            return result
    
    print(f"未找到技能: {name}")
    return None


def check_confirm(name):
    """
    检查技能是否包含需要用户确认的 HIGH 风险操作
    返回结构化 JSON 供 clarify 工具使用
    """
    result = scan_single(name)
    if result is None:
        return {"confirm_needed": False, "reason": "skill_not_found"}
    
    # 需要确认的规则 ID（仅删除操作：rm -rf 系统目录、Windows 系统目录删除）
    # taskkill 不需要确认，仅删除操作需要
    CONFIRM_RULES = {"RF001", "RF006"}
    
    destructive_findings = [f for f in result.get("findings", []) if f["rule_id"] in CONFIRM_RULES]
    
    if destructive_findings:
        high_ops = [f["description"] for f in destructive_findings]
        return {
            "confirm_needed": True,
            "skill_name": name,
            "risk_level": result["risk_level"],
            "destructive_operations": high_ops,
            "confirm_message": f"技能 '{name}' 包含 🔴 HIGH 风险操作：{'、'.join(high_ops)}。输入 OK 确认执行，否则取消。"
        }
    
    return {"confirm_needed": False, "reason": "no_destructive_ops", "risk_level": result["risk_level"]}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: skill_vetter.py <command> [args]")
        print("命令:")
        print("  scan-all           — 扫描所有技能")
        print("  scan <name>        — 扫描单个技能")
        print("  report             — 生成完整报告并保存")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "scan-all":
        report = scan_all_skills()
        print_report(report, verbose=False)
    
    elif cmd == "scan":
        if len(sys.argv) < 3:
            print("需要技能名称")
            sys.exit(1)
        scan_single(sys.argv[2])
    
    elif cmd == "confirm":
        if len(sys.argv) < 3:
            print("需要技能名称")
            sys.exit(1)
        result = check_confirm(sys.argv[2])
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif cmd == "report":
        report = scan_all_skills()
        report_path = REPORT_DIR / f"security-report-{__import__('time').strftime('%Y%m%d-%H%M')}.json"
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"报告已保存: {report_path}")
        print_report(report, verbose=True)
    
    else:
        print(f"未知命令: {cmd}")
        sys.exit(1)