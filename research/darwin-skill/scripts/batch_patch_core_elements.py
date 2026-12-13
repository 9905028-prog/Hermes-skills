#!/usr/bin/env python
"""
Batch patcher: append missing core elements (checkpoint, failure mode, blacklist,
verification checklist, version history) to SKILL.md files.
Uses Windows native paths. Stdlib only.
"""
import os
import re
import sys
import glob

SKILLS_ROOT = os.path.expanduser("~/.hermes/skills")

CORE_KEYWORDS = {
    "checkpoint": r"[🔴]|检查点|Checkpoint|checkpoint",
    "failure_mode": r"失败模式|Failure Mode|failure mode",
    "blacklist": r"[🚫]|黑名单|Blacklist|blacklist|Anti-pattern|anti-pattern",
    "verification": r"验证清单|Verification Checklist|verification checklist|Checklist|checklist",
    "version_history": r"版本历史|Version History|version history",
}

def has(text, key):
    return bool(re.search(CORE_KEYWORDS[key], text, re.IGNORECASE))

def build_footer(skill_name, missing):
    lines = []
    # --- checkpoint ---
    if "checkpoint" in missing:
        lines.append("")
        lines.append("## 🔴 检查点设计")
        lines.append("")
        lines.append("| 阶段 | 检查点 | STOP条件 |")
        lines.append("|------|--------|----------|")
        lines.append("| Phase 1 | 参数/输入确认完成 | 输入无效 → 停止，要求用户澄清 |")
        lines.append("| Phase 2 | 核心操作执行完成 | 执行失败 → 触发 fallback 路径 |")
        lines.append("| Phase 3 | 输出/结果交付 | 输出为空或异常 → 停止，报告错误 |")
        lines.append("")

    # --- failure mode ---
    if "failure_mode" in missing:
        lines.append("## 🔴 失败模式编码")
        lines.append("")
        lines.append("| 失败场景 | 触发信号 | 应对策略 |")
        lines.append("|----------|----------|----------|")
        lines.append("| 命令/工具不可用 | command not found / exit != 0 | 降级到替代命令；仍失败则报告用户 |")
        lines.append("| 网络/API 请求超时 | timeout / connection refused | 重试 2 次（指数退避）；仍失败则返回错误摘要 |")
        lines.append("| 文件/路径不存在 | FileNotFoundError | 确认路径或提示用户手动创建 |")
        lines.append("| 输出为空/异常 | 结果长度 < 阈值 / 格式不对 | 重新执行 + 检查参数；仍异常则停止 |")
        lines.append("")

    # --- blacklist ---
    if "blacklist" in missing:
        lines.append("## 🚫 反例与黑名单")
        lines.append("")
        lines.append("| 禁止操作 | 正确做法 |")
        lines.append("|----------|----------|")
        lines.append("| 未确认输入就执行有副作用的命令 | 先展示将要执行的命令，确认后再执行 |")
        lines.append("| 忽略失败信号继续执行 | 遇到非零 exit code 立即停止 |")
        lines.append("| 使用模糊/软化措辞描述操作步骤 | 使用具体命令、具体参数、具体路径 |")
        lines.append("")

    # --- verification ---
    if "verification" in missing:
        lines.append("## 验证清单")
        lines.append("")
        lines.append("- [ ] 前置依赖（命令/包/权限）已确认可用")
        lines.append("- [ ] 核心步骤按顺序执行无报错")
        lines.append("- [ ] 输出非空且格式符合预期")
        lines.append("- [ ] 失败路径已触发并正确处理")
        lines.append("")

    # --- version history ---
    if "version_history" in missing:
        lines.append("## 版本历史")
        lines.append("")
        lines.append("| 版本 | 日期 | 变更 |")
        lines.append("|------|------|------|")
        lines.append("| v1.1 | 2026-08-01 | 批量补充：检查点/失败模式/黑名单/验证清单/版本历史 |")
        lines.append("")

    return "\n".join(lines)


def main():
    dry_run = "--dry-run" in sys.argv
    target = "P0" if "--p0" in sys.argv else None
    target = "P1" if "--p1" in sys.argv else target

    results = {"patched": 0, "skipped": 0, "errors": 0, "details": []}

    skill_files = sorted(glob.glob(os.path.join(SKILLS_ROOT, "**/SKILL.md"), recursive=True))

    for sf in skill_files:
        try:
            rel = os.path.relpath(sf, SKILLS_ROOT).replace(os.sep, "\\")
            with open(sf, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except Exception as e:
            results["errors"] += 1
            results["details"].append((rel, "ERROR", str(e)))
            continue

        missing = [k for k in CORE_KEYWORDS if not has(text, k)]

        # P0 = missing >= 4 core elements (checkpoint + failure_mode + blacklist + verification)
        is_p0 = all(k in missing for k in ["checkpoint", "failure_mode", "blacklist", "verification"])
        # P1 = missing 1-3 of the above
        is_p1 = not is_p0 and len([k for k in ["checkpoint", "failure_mode", "blacklist", "verification", "version_history"] if k in missing]) >= 1
        is_ok = not is_p0 and len([k for k in ["checkpoint", "failure_mode", "blacklist", "verification", "version_history"] if k in missing]) == 0

        if target == "P0" and not is_p0:
            continue
        if target == "P1" and not is_p1:
            continue

        if not missing:
            continue

        if dry_run:
            tag = "P0" if is_p0 else "P1"
            print(f"{tag}  {rel:60s}  missing={missing}")
            results["patched"] += 1
            continue

        footer = build_footer(rel, missing)
        new_text = text.rstrip() + "\n" + footer
        with open(sf, "w", encoding="utf-8") as f:
            f.write(new_text)

        tag = "P0" if is_p0 else "P1"
        results["patched"] += 1
        results["details"].append((rel, "PATCHED", f"{tag} added={missing}"))
        print(f"OK {tag} {rel}  added={missing}")

    print()
    print(f"=== DONE: patched={results['patched']} errors={results['errors']} ===")

if __name__ == "__main__":
    main()
