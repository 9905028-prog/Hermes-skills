# Skill 库扫描 — 中英文关键词匹配指南

> 用途：当对 Hermes 技能库做结构完整性扫描、覆盖率检查、P0/P1/P2 分级时，避免"只匹配中文关键词导致英文技能全部误报"的问题。

## 问题复现

v1 扫描器只匹配 `检查点` / `失败模式` / `黑名单` / `验证清单` / `版本历史` 这 5 个中文关键词，导致使用英文标题的技能被全部判为 P0/P1：

| 误报技能 | v1 判定 | 实际元素（英文标题） |
|---------|--------|---------------------|
| `devops/cron-job-patterns` | P0（缺全部 5 元素） | `Checkpoint Design`、`Failure Mode Encoding`、`Anti-patterns and Blacklist`、`Verification Checklist`、`Version History` |
| `devops/weekly-skill-cleanup` | P1（缺黑名单） | `反例与黑名单`、`黑名单（永不自动停用）` |
| `software-development/verification-workflow` | P1（缺验证清单） | `提交前检查清单`、`检查清单` |

## 修正后的中英文关键词组

```python
CHECKPOINT_PATTERNS   = [r"🔴", r"检查点", r"(?i)checkpoint"]
FAILURE_PATTERNS      = [r"失败模式", r"(?i)failure\s*mode"]
BLACKLIST_PATTERNS    = [r"🚫", r"黑名单", r"(?i)blacklist", r"(?i)anti-pattern"]
VERIFICATION_PATTERNS = [r"验证清单", r"(?i)verification\s*checklist",
                         r"检查清单", r"(?i)checklist"]
VERSION_PATTERNS      = [r"版本历史", r"(?i)version\s*history"]
```

> **原则**：每个维度都配「中文 + 英文 + Emoji」三种命中方式。匹配函数用 `re.search` 而非 `re.findall`，只要命中即算通过。

## 扫描器 v2 产出

- 脚本位置：`C:/Users/Administrator/workspace/scan_v2.py`（一次性使用，可复用逻辑）
- 报告：`~/.hermes/cron/output/9f395d24ce0d/scan-report-v2.md`
- JSON 原始结果：`~/.hermes/cron/output/9f395d24ce0d/scan-results-v2.json`

## 对批量巡检脚本的影响

`skill-evolution-system` 巡检章节中的 grep 命令需做同样修正。例如原命令只匹配中文：

```bash
# ❌ 旧：只匹配中文，英文技能全部漏掉
with_cp=$(find . -name "SKILL.md" -exec grep -l "检查点" {} \; | wc -l)
```

应改为匹配中英文：

```bash
# ✅ 新：中英文均匹配
with_cp=$(find . -name "SKILL.md" -exec grep -l -E "检查点|Checkpoint|checkpoint" {} \; | wc -l)
```

## 软化措辞检测（仅中文）

软化措辞（`建议` / `可以考虑` / `灵活把握`）是纯中文语义问题，不需要英文匹配。v1 和 v2 在此维度结果一致。

## 参考

- v1 报告：`~/.hermes/cron/output/9f395d24ce0d/scan-report.md`
- v2 报告 + v1-vs-v2 差异对比：`~/.hermes/cron/output/9f395d24ce0d/scan-report-v2.md`
