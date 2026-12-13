# 技能自进化系统架构概览

## 整体架构

```
技能自进化基础设施
├── stats/                          # 方向1: 技能统计边车文件
│   └── skills-stats.json           # 独立于SKILL.md的元数据存储
├── lifecycle/                      # 方向2: 技能生命周期管理
│   └── lifecycle-config.json       # 状态流转配置
├── merge-queue/                    # 方向3: 技能合并队列
│   └── merge-queue.json            # 伞状合并候选
├── shadow-review/                  # 方向4: 影子复盘模板
│   └── shadow-review-template.json # 复杂任务复盘流程
├── skill-evolution-engine.py       # 核心引擎
├── check-lifecycle.sh              # 生命周期检查器
├── generate-merge-suggestions.sh   # 合并建议生成器
└── README.md                       # 本文件
```

## 四大改进方向

### 1️⃣ 技能统计边车文件

**目标**: 独立于SKILL.md正文的元数据存储

**实现**:
- `stats/skills-stats.json` 记录每个技能的：
  - 使用次数 (`use_count`)
  - 首次/最后使用时间 (`first_used`, `last_used`)
  - 成功率 (`success_rate`)
  - 错误计数 (`error_count`)
  - 生命周期状态 (`status`)

**使用方式**:
```python
from hermes_tools import record_skill_use

# 记录技能使用
record_skill_use("hermes-agent", success=True)
record_skill_use("browser-automation", success=False)

# 获取统计
stats = get_skill_stats("hermes-agent")
```

---

### 2️⃣ 技能生命周期状态管理

**目标**: 自动流转技能状态，避免技能库膨胀

**状态流转**:
```
active (活跃) → stale (陈旧, 30天未使用) → archived (归档, 90天未使用)
```

**自动规则**:
- 30天未使用 → 标记为 `stale`
- 90天未使用 → 自动归档为 `archived`
- 再次使用 → 激活为 `active`

**使用方式**:
```bash
# 手动检查
~/.hermes/skill-evolution/check-lifecycle.sh

# Cron调度（每周）
0 9 * * 1 ~/.hermes/skill-evolution/check-lifecycle.sh
```

---

### 3️⃣ 技能合并队列

**目标**: 伞状合并解决技能碎片化问题

**合并策略**:
```
多个窄技能 → 伞状主技能 + 支撑文件
```

**示例**:
```
github-pr-workflow + github-issues + github-code-review
  → github-workflow (主技能)
    └── references/
        ├── pr-guide.md
        ├── issue-guide.md
        └── review-checklist.md
```

**使用方式**:
```bash
# 生成合并建议
~/.hermes/skill-evolution/generate-merge-suggestions.sh

# Cron调度（每周）
0 10 * * 1 ~/.hermes/skill-evolution/generate-merge-suggestions.sh
```

---

### 4️⃣ 影子复盘模式

**目标**: 复杂任务后自动复盘，沉淀经验

**触发条件**:
- 工具调用次数 ≥ 10次
- 任务耗时 ≥ 120秒
- 错误次数 ≥ 2次

**复盘流程**:
1. 任务目标回顾
2. 工具调用分析
3. 错误模式识别
4. 经验提炼
5. 技能更新建议
6. 记忆沉淀

**使用方式**:
```python
from hermes_tools import check_shadow_review_trigger, get_shadow_review_prompt

# 检查是否触发复盘
if check_shadow_review_trigger(tool_calls=15, duration_seconds=180, errors=1):
    # 生成复盘提示
    prompt = get_shadow_review_prompt("任务摘要")
    # 执行复盘...
```

---

## 核心引擎

### SkillEvolutionEngine

```python
from hermes_tools import SkillEvolutionEngine

engine = SkillEvolutionEngine()

# 记录技能使用
engine.record_skill_use("hermes-agent", success=True)

# 获取技能统计
stats = engine.get_skill_stats("hermes-agent")

# 获取所有技能摘要
summary = engine.get_all_skills_summary()
```

### 便捷函数

```python
from hermes_tools import (
    record_skill_use,        # 记录技能使用
    get_skill_stats,         # 获取技能统计
    check_shadow_review_trigger,  # 检查是否触发复盘
    get_shadow_review_prompt  # 生成复盘提示
)
```

---

## Cron调度建议

```bash
# 每周一 9:00 - 生命周期检查
0 9 * * 1 ~/.hermes/skill-evolution/check-lifecycle.sh

# 每周一 10:00 - 合并建议生成
0 10 * * 1 ~/.hermes/skill-evolution/generate-merge-suggestions.sh

# 每周日 8:00 - 影子复盘触发（可选）
0 8 * * 0 ~/.hermes/skill-evolution/check-lifecycle.sh
```

---

## 与原文档的对应关系

| 原文档概念 | 本实现 |
|-----------|--------|
| 三层引擎 | 核心引擎 + 生命周期检查器 + 合并建议生成器 |
| 影子Agent | `shadow-review-template.json` + 触发器 |
| 边车文件 | `stats/skills-stats.json` |
| 伞状合并 | `merge-queue/merge-queue.json` |

---

## 后续改进方向

1. **影子复盘集成**: 在复杂任务完成后自动触发复盘
2. **技能相似度算法**: 更精确的技能匹配和合并建议
3. **可视化Dashboard**: 技能使用趋势图表
4. **用户通知**: 状态变更时推送通知
5. **技能推荐**: 基于使用数据推荐相关技能
