#!/usr/bin/env python
"""Full skill structure scan — replaces shell find -exec (no 30s timeout risk).

Usage: python scripts/skill_full_scan.py [SKILLS_DIR]
Output: JSON with summary + skills[] (priority/P0/P1/OK + issues per skill)
"""
import os, re, json, sys

def _default_skills_dir():
    win = os.path.join(os.path.expanduser("~"), "AppData/Local/hermes/skills")
    if os.path.isdir(win):
        return win
    return os.path.join(os.path.expanduser("~"), ".hermes/skills")

SKILLS_DIR = sys.argv[1] if len(sys.argv) > 1 else _default_skills_dir()

PATTERNS = {
    "frontmatter": r"^---$",
    "checkpoint": r"🔴|检查点|Checkpoint|checkpoint",
    "failure_mode": r"失败模式|Failure Mode|failure mode",
    "blacklist": r"🚫|黑名单|Blacklist|blacklist|Anti-pattern|anti-pattern",
    "verification": r"验证清单|Verification Checklist|verification checklist|Checklist|checklist",
    "version_history": r"版本历史|Version History|version history",
    "soft_words": r"建议|可以考虑|灵活把握",
}
CORE_ISSUES = ["no_checkpoint","no_failure_mode","no_blacklist","no_verification","no_version_history"]

results = []
for root, dirs, files in os.walk(SKILLS_DIR):
    dirs[:] = [d for d in dirs if d not in ("__pycache__","node_modules",".archive")]
    for f in files:
        if f != "SKILL.md": continue
        p = os.path.join(root, f)
        rel = os.path.relpath(os.path.dirname(p), SKILLS_DIR)
        try: c = open(p, encoding="utf-8").read()
        except Exception: continue
        has_fm = bool(re.search(PATTERNS["frontmatter"], c, re.MULTILINE))
        has_cp = bool(re.search(PATTERNS["checkpoint"], c))
        has_fmode = bool(re.search(PATTERNS["failure_mode"], c))
        has_bl = bool(re.search(PATTERNS["blacklist"], c))
        has_vf = bool(re.search(PATTERNS["verification"], c))
        has_vh = bool(re.search(PATTERNS["version_history"], c))
        has_sw = bool(re.search(PATTERNS["soft_words"], c))
        issues = []
        if not has_fm: issues.append("no_frontmatter")
        if not has_cp: issues.append("no_checkpoint")
        if not has_fmode: issues.append("no_failure_mode")
        if not has_bl: issues.append("no_blacklist")
        if not has_vf: issues.append("no_verification")
        if not has_vh: issues.append("no_version_history")
        if has_sw: issues.append("soft_words")
        core_missing = sum(1 for x in CORE_ISSUES if x in issues)
        if not has_fm or core_missing >= 4: priority = "P0"
        elif core_missing > 0 or has_sw: priority = "P1"
        else: priority = "OK"
        results.append({"skill": rel, "lines": c.count("\n")+1, "chars": len(c), "priority": priority, "issues": issues})

summary = {"total": len(results),
           "ok": sum(1 for r in results if r["priority"]=="OK"),
           "p0": sum(1 for r in results if r["priority"]=="P0"),
           "p1": sum(1 for r in results if r["priority"]=="P1")}
print(json.dumps({"summary": summary, "skills": results}, ensure_ascii=False, indent=2))