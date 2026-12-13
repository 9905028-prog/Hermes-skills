# Batch Scanning & Parallel Optimization

> **Source**: 2026-06-04 session — full skill library scan + 6-skills parallel optimization via delegate_task

---

## Use Case

When the user asks to:
- "对所有技能做一次评估" / "scan all skills for darwin markers"
- "批量优化未优化技能" / "batch optimize unoptimized skills"
- Check library-wide darwin-skill compliance (检查点, 失败模式, 反例与黑名单, 验证清单)

---

## Step 1: Mass Scan for Darwin Markers

Run from `~/.hermes/skills/`:

```bash
cd ~/AppData/Local/hermes/skills
find . -name "SKILL.md" | sort | python -c "
import sys, os
results = []
for line in sys.stdin:
    path = line.strip()
    name = os.path.dirname(path).lstrip('./')
    try:
        content = open(path, 'r', errors='ignore').read()
        cp = 1 if '检查点' in content or '🔴' in content else 0
        fm = 1 if '失败模式' in content else 0
        bl = 1 if '反例' in content and '黑名单' in content else 0
        vf = 1 if '验证清单' in content else 0
        total = cp + fm + bl + vf
        mark = '✅' if total >= 3 else '⬜'
        results.append((mark, name, total, cp, fm, bl, vf))
    except:
        pass

optimized = sum(1 for r in results if r[0] == '✅')
total = len(results)
print(f'Total: {total}, Optimized: {optimized}, Unoptimized: {total - optimized}, Coverage: {optimized*100/total:.1f}%')
for r in results:
    if r[0] != '✅':
        print(f'{r[0]}  {r[1]:<50} [CP:{r[3]} FM:{r[4]} BL:{r[5]} VF:{r[6]}]')
"
```

**Markers checked** (≥3 of 4 = optimized):
| Marker | Key content |
|--------|-------------|
| 🔴 检查点 | '检查点' or '🔴' |
| 🔴 失败模式编码 | '失败模式' |
| 🚫 反例与黑名单 | '反例' + '黑名单' |
| 验证清单 | '验证清单' |

---

## Step 2: Parallel Optimization via delegate_task

Split unoptimized skills into groups of 3 (max parallel tasks), optimize each via a subagent.

### Subagent goal pattern:

For each unoptimized skill, write a `delegate_task` goal like:

```
对技能 <name> 进行 darwin-skill 统一优化：
读取 SKILL.md（位于 <full-path>/SKILL.md）

1. 将 version 改为 2.0.0
2. 在末尾添加 5 个标准结构（针对该技能领域定制）：
   - ## 🔴 检查点设计 — 3-4 个检查点 + STOP 条件
   - ## 🔴 失败模式编码 — 失败场景 + 触发信号 + 应对策略
   - ## 🚫 反例与黑名单 — 禁止操作 + 正确做法
   - ## 验证清单 — 可勾选检查项
   - ## 版本历史 — 记录 v2.0.0 darwin-skill 优化
```

**Key constraints**:
- Max 3 parallel subagents per `delegate_task` call
- Each subagent gets exact SKILL.md path
- Each subagent must use `read_file` + `patch` (not sed/awk)
- Content must be customized per skill domain — no generic boilerplate

---

## Step 3: Verification Re-Scan

Run Step 1 again to confirm 100% ✅ coverage.

### Post-optimization check:

```bash
grep -rn "^version:" ~/AppData/Local/hermes/skills/*/SKILL.md | grep "1\.0\.0" | head -5
```

---

## Common Pitfalls

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| Subagent can't find text for patch | "Could not find a match" | Tell subagent to read_file first for exact string |
| Generic content | All skills get identical tables | Each goal must reference the skill's domain explicitly |
| Subagent timeout | No response >5min | Reduce to 2 parallel or simplify goal |
| Wrong file path | File not found | Use absolute paths under ~/AppData/Local/hermes/skills/ |