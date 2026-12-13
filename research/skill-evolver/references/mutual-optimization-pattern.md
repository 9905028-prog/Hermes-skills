# Mutual Optimization Patterns

> **来源**：2026-06-03 会话 — darwin-skill × skill-evolver 互优化

---

## 互优化理念

让两个元技能互相注入核心机制，实现共同进化：

```
darwin-skill ──► 注入 skill-evolver:
  ✅ 四类失败归因（Discovery/Optimization/SkillDefect/ExecutionError）
  ✅ 补丁式修订（只改被证据指向的内容）
  ✅ CHECKPOINT检查点（显性标记）

skill-evolver ──► 注入 darwin-skill:
  ✅ 9维rubric评分（结构+效果+meta-skill）
  ✅ 棘轮机制（只保留改进，自动回滚退步）
  ✅ 探索性重写（突破局部最优）
```

---

## 互优化流程

### Phase 0: 自我优化

```
1. darwin-skill 自我优化
   - 注入 skill-evolver 的四类失败归因
   - 注入分叉点补丁机制
   - 添加🔴检查点表格

2. skill-evolver 自我优化
   - 注入 darwin-skill 的9维rubric评分
   - 注入棘轮机制
   - 添加🔴检查点表格
```

### Phase 1: 批量优化

```
1. 扫描所有 SKILL.md
2. 识别已优化/未优化状态
3. 按优先级分批处理
4. 统一应用优化模式
```

### Phase 2: 报告生成

```
生成结构化优化报告：
- 自我优化内容
- 批量优化统计
- 版本记录
```

---

## 实验结果（2026-06-03）

| 指标 | 数值 |
|------|------|
| 自我优化技能 | 2（darwin-skill, skill-evolver） |
| 批量优化技能 | 28 |
| 未优化（低优先级） | ~18（creative/apple/gaming） |

---

## 注入内容详情

### darwin-skill → skill-evolver

| 注入项 | 说明 |
|--------|------|
| 四类失败归因 | Discovery/Optimization/SkillDefect/ExecutionError |
| 补丁式修订 | 只改被证据指向的内容，不整体重写 |
| CHECKPOINT检查点 | 显性标记关键决策点 |

### skill-evolver → darwin-skill

| 注入项 | 说明 |
|--------|------|
| 9维rubric评分 | 结构59分 + 效果35分 + meta-skill 6分 |
| 棘轮机制 | 分数只能涨不能跌 |
| 探索性重写 | 连续触顶时生成多策略重写方案 |

---

## 后续建议

1. **持续互优化** — 定期让两个技能互相评估和注入
2. **扩展到其他技能** — 将互优化模式应用到其他元技能
3. **效果验证** — 通过实际使用验证优化效果