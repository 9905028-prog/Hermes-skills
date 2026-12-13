# Skill Library Audit Patterns

> ⚠️ **超时风险**：shell `find -exec sh -c` 在 125+ 技能上会超时（30s 限制），每个文件启动子 shell 开销大。
> 
> **推荐替代**：使用下方 Python 脚本，速度快 10x+，无超时风险。

## Audit Script

```python
import os, re
from collections import Counter

skills_dir = os.path.expanduser("~/AppData/Local/hermes/skills")
results = []

for root, dirs, files in os.walk(skills_dir):
    for f in files:
        if f != "SKILL.md":
            continue
        path = os.path.join(root, f)
        rel = os.path.relpath(path, skills_dir)
        parts = rel.split(os.sep)
        cat = parts[0] if len(parts) > 1 else ""
        skill = parts[1] if len(parts) > 1 else ""
        
        try:
            with open(path, 'r', encoding='utf-8', errors='replace') as fh:
                content = fh.read()
        except:
            continue
        
        lines = content.count('\n') + 1
        chars = len(content)
        fm = content.count('---')
        cp = content.count('🔴')
        fm2 = content.count('失败模式')
        bl = content.count('🚫')
        vf = content.count('验证清单')
        vh = content.count('版本历史')
        sw = len(re.findall(r'建议|可以考虑|灵活把握', content))
        
        if fm < 2:
            priority = "P0"
        elif cp == 0 or fm2 == 0 or bl == 0:
            priority = "P1"
        elif sw > 0:
            priority = "P2"
        else:
            priority = "OK"
        
        results.append((priority, cat, skill, lines, chars, fm, cp, fm2, bl, vf, vh, sw))

order = {"P0": 0, "P1": 1, "P2": 2, "OK": 3}
results.sort(key=lambda x: (order.get(x[0], 9), x[3]))

header = f"{'Pri':<5} {'Category':<25} {'Skill':<35} {'Ln':>4} {'Ch':>6} {'FM':>3} {'🔴':>3} {'Fail':>4} {'🚫':>3} {'VF':>3} {'VH':>3} {'Soft':>4}"
print(header)
print("-" * len(header))
for r in results:
    print(f"{r[0]:<5} {r[1]:<25} {r[2]:<35} {r[3]:>4} {r[4]:>6} {r[5]:>3} {r[6]:>3} {r[7]:>4} {r[8]:>3} {r[9]:>3} {r[10]:>3} {r[11]:>4}")

print(f"\n总计: {len(results)} 个技能")
c = Counter(r[0] for r in results)
for k in ["P0", "P1", "P2", "OK"]:
    print(f"  {k}: {c.get(k, 0)} 个")
```

## Priority Classification

| Priority | Criteria | Action |
|----------|----------|--------|
| **P0** | Missing frontmatter (`---` count < 2) | Add frontmatter immediately |
| **P1** | Missing core elements (🔴检查点, 失败模式, 🚫黑名单) | Add missing sections |
| **P2** | Contains soft wording ("建议/可以考虑/灵活把握") | Replace with concrete instructions |
| **OK** | All elements present | No action needed |

## Mass Patching Pattern

### P1 Skills (Missing Core Elements)

For each P1 skill, append the following sections:

```markdown
## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | [第一步] | [失败条件] → [应对] |
| Phase 2 | [第二步] | [失败条件] → [应对] |
| Phase 3 | [第三步] | [失败条件] → [应对] |
| Phase 4 | [第四步] | [失败条件] → [应对] |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **[失败场景1]** | [触发条件] | [应对方法] |
| **[失败场景2]** | [触发条件] | [应对方法] |
| **[失败场景3]** | [触发条件] | [应对方法] |

## 🚫 反例与黑名单

| 禁止操作 | 问题 | 正确做法 |
|----------|------|---------|
| **[禁止操作1]** | [问题描述] | [正确做法] |
| **[禁止操作2]** | [问题描述] | [正确做法] |
| **[禁止操作3]** | [问题描述] | [正确做法] |

## 验证清单

- [ ] [验证项1]
- [ ] [验证项2]
- [ ] [验证项3]
- [ ] [验证项4]
- [ ] [验证项5]

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| [新版本] | [日期] | 补充🔴检查点、🔴失败模式编码、🚫反例与黑名单、验证清单 |
| [旧版本] | [旧日期] | [旧变更] |
```

### P2 Skills (Soft Wording)

Replace soft wording with concrete instructions:

| Soft Wording | Concrete Replacement |
|--------------|---------------------|
| "建议" | "要求" or "必须" |
| "可以考虑" | "可选" or "根据情况" |
| "灵活把握" | "根据具体场景调整" |
| "建议穿" | "穿" |
| "建议提前" | "提前" |
| "建议每" | "每" |
| "建议策略" | "处理策略" |
| "次要建议" | "次要优化" |
| "明确建议" | "明确结论" |
| "建议90%+" | "要求90%+" |

## Audit Workflow

1. Run the audit script to get priority classification
2. Fix P0 skills first (critical)
3. Fix P1 skills (missing core elements)
4. Fix P2 skills (soft wording)
5. Verify all skills pass the audit

## Key Findings

- External package skills (markdown-viewer, hyperframes, remotion, etc.) often lack core elements
- Self-built skills are more likely to have complete structure
- Soft wording is common in productivity and research skills
- The audit script should be run periodically (weekly/monthly)