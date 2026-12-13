# Batch Optimization Patterns

> **来源**：2026-06-03 会话 — darwin-skill × skill-evolver 互优化

---

## 互优化流程

```
Phase 0: 自我优化
  darwin-skill ──► 注入 skill-evolver 机制（四类失败归因 + 分叉点补丁）
  skill-evolver ──► 注入 darwin-skill 机制（9维rubric + 棘轮机制）

Phase 1: 批量优化
  1. 扫描所有 SKILL.md，识别已优化/未优化状态
  2. 按优先级分批处理（高 → 中 → 低）
  3. 统一应用优化模式

Phase 2: 报告生成
  生成结构化优化报告，记录每个技能的变更
```

---

## 统一优化模式

每个技能统一添加以下结构：

| 结构 | 内容 | 目的 |
|------|------|------|
| **🔴 检查点表格** | 3-4个检查点 + STOP条件 | 防止错误操作 |
| **🔴 失败模式编码** | 失败场景 + 触发信号 + 应对策略 | 快速故障诊断 |
| **🚫 反例与黑名单** | 禁止操作 + 正确做法 | 预防常见错误 |
| **验证清单** | 操作前检查项 | 确保操作正确 |
| **版本历史** | 版本变更记录 | 追踪优化历史 |

---

## 优先级分类

| 优先级 | 分类 | 数量 | 处理策略 |
|--------|------|------|----------|
| 🔴 高 | software-development, github, autonomous-ai-agents, productivity, research, mlops | ~40 | 完整优化 |
| 🟡 中 | devops, email, media, mcp, data-science | ~15 | 基础优化 |
| ⚪ 低 | creative, apple, gaming, red-teaming, social-media | ~20 | 简化优化或后续处理 |

---

## 优化状态检查

扫描所有 SKILL.md，检查是否包含：
- `## 🔴 检查点` 或 `## 🔴 检查点设计`
- `## 🔴 失败模式编码`
- `## 🚫 反例与黑名单`
- `## 验证清单`

已优化的技能通常标记为 `v2.x` 或 `darwin-skill优化`。

---

## 优化报告模板

```markdown
# Skill Optimization Report — {date}

## 优化总结

### 阶段一：自我优化
| 技能 | 优化内容 |

### 阶段二：对其他技能优化
| 技能 | 分类 | 优化内容 |

## 优化统计
| 指标 | 数值 |
|------|------|
| 自我优化技能数 | X |
| 其他技能优化数 | Y |
| 总计优化技能数 | Z |

## 版本记录
| 日期 | 操作 | 版本 |
```

---

## 经验教训

1. **批量优化的工具限制** — 单次会话工具调用有限制，需要分批处理
2. **用户偏好嵌入** — 用户偏好简洁直接的回答，应嵌入 effective-communication 技能
3. **低优先级技能处理** — creative/apple/gaming 分类技能使用率较低，可简化处理

---

## 后续建议

1. **验证优化效果** — 运行 darwin-skill 对优化后的技能进行9维评估
2. **用户反馈收集** — 在实际使用中验证优化效果
3. **持续迭代** — 根据使用反馈进一步微调

---

## 优化记录

| 日期 | 批次 | 优化技能数 | 覆盖率 |
|------|------|-----------|--------|
| 2026-06-03 | 第1批：互优化 + 批量优化 | 39 | 37.1% |
| 2026-06-04 | 第2批：apikey-image-gen, grok-image-to-video, hyperframes, markdown-viewer, remotion, hermes-web-ui-maintenance | 6 | **100%** |