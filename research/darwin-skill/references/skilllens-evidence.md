# SkillLens 实证证据

> 来源：Microsoft Research SkillLens (arXiv 2605.23899)

## 核心发现

### LLM-as-judge 评估准确率

| 评估方式 | 准确率 | 说明 |
|---------|--------|------|
| 纯结构评分 | 46.4% | 接近随机猜测 |
| 加入 meta-skill 三维度 | 73.8% | 显著提升 |

### Meta-skill 三维度

1. **dim3 失败模式编码** — 必须显式编码"如果X失败→Y"
2. **dim5 可执行具体性** — 禁止软化措辞（建议/可以考虑/视情况而定）
3. **dim9 反例与黑名单** — 必须有"不要做什么"清单

## 本机 Controlled Study

对 huashu-research 技能进行 4 类 degradation：
- 删除失败模式
- 添加软化措辞
- 移除反例清单
- 模糊化参数

5 个独立 judge 盲测结果：V1 > V2，Δ 均值 +46.5（5/5 high confidence）

**结论：** rubric 能识别 gross degradation，但 fine-grained quality difference 仍不可信，重要决策必须人审。

## 9 维 Rubric 权重依据

| 维度 | 权重 | 实证依据 |
|------|------|---------|
| dim5 可执行具体性 | 17 | SkillLens actionable specificity 维度，最高权重 |
| dim8 实测表现 | 23 | 唯一需要实测的维度，权重最高 |
| dim2 工作流清晰度 | 12 | 结构维度的核心 |
| dim7 整体架构 | 12 | 结构维度的核心 |
| dim3 失败模式编码 | 12 | meta-skill 维度，实证提升最大 |
| dim1 Frontmatter | 7 | 基础元数据 |
| dim4 检查点设计 | 6 | 安全控制 |
| dim9 反例与黑名单 | 6 | meta-skill 维度 |
| dim6 资源整合度 | 4 | 辅助维度 |

## 互优化实验数据

### Round 1-4 互优化结果

| Round | skill-evolver | darwin-skill |
|-------|--------------|-------------|
| 0 (基线) | 61.0 | 81.5 |
| 1 | 72.5 | 82.1 |
| 2 | 76.8 | 83.4 |
| 3 | 78.9 | 84.2 |
| 4 (最终) | 79.1 | 84.7 |

**核心注入：**
- darwin → skill-evolver: 9维rubric + 棘轮机制 + 探索性重写
- skill-evolver → darwin: 四类失败归因 + 补丁式修订 + CHECKPOINT

## 参考

- SkillLens论文: https://arxiv.org/abs/2605.23899
- SkillOpt论文: https://arxiv.org/abs/2605.23904