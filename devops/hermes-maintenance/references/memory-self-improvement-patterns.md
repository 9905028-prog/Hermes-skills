# Memory Self-Improvement Patterns

> **设计缺口记录（2026-09-03）**：当前 `self-improving-meta-skill` 只关注错误模式和技能修补，缺少对记忆系统的维护能力。用户明确反馈应补充。

## 当前能力 vs. 应有能力

| 能力 | 当前状态 | 应有行为 |
|------|---------|---------|
| **MEMORY.md 容量监控** | ❌ 无 | 超过阈值自动告警（>10K chars） |
| **重复内容检测** | ❌ 无 | 识别并合并相似条目 |
| **过时内容清理** | ❌ 无 | 删除过期信息（如已完成的 cron 任务、已修复的问题） |
| **结构优化** | ❌ 无 | 按主题归类，便于检索 |
| **USER.md 精简** | ❌ 无 | 移除重复偏好，合并同类项 |
| **Token 消耗估算** | ❌ 无 | 计算 memory 注入的 token 成本 |

## 建议的自检规则

```
记忆自检（每次对话开始前或每周定时执行）：
├─ MEMORY.md > 10K chars → 触发精简建议
├─ USER.md > 5K chars → 触发精简建议  
├─ 发现重复条目 → 合并去重建议
├─ 发现过时条目（如"已修复"、"已完成"状态）→ 建议删除
└─ 生成精简报告 → 推送给用户确认
```

## Token 消耗机制

### 当前注入方式

Hermes 的 Holographic Memory 机制：
- MEMORY.md + USER.md 内容会被注入到 system prompt
- 每个新会话开始前，这些记忆都会作为 context 发送
- 当前约 **6,858 tokens** 的基础开销（MEMORY.md ~4,632 + USER.md ~1,936）

### 扩容影响估算

| 假设 MEMORY.md 增至 | 约 tokens | context 占用 |
|---------------------|-----------|-------------|
| 当前（14K chars） | ~4,632 | 可控 |
| 50K chars | ~16,000 | 明显 |
| 100K chars | ~33,000 | 可能触发压缩 |

Hermes 有 **75% 压缩阈值**保护——超过会自动压缩旧记忆，保留最近 50 条。

### SOUL.md 容量评估

- 当前 870 bytes ≈ 290 tokens
- 作用：Agent 人设/行为规则，不是记忆存储
- 建议保持精简（200-500 tokens），扩展空间有限

## 维护触发条件

| 检查项 | 触发条件 | 动作 |
|--------|---------|------|
| 容量超限 | MEMORY.md > 10K 或 USER.md > 5K | 提示精简 |
| 重复条目 | 相同主题出现 2+ 次 | 合并建议 |
| 过时信息 | 条目含已完成状态 | 建议删除 |
| 结构混乱 | 无分隔符或分隔符不一致 | 建议规范化 |

## Cron 定时任务建议

```yaml
# 每周日 08:00 执行记忆整理
name: 记忆整理
schedule: 0 8 * * 0
script: cron_memory_maintenance.py
deliver: origin
```

## 自动执行规则

| 风险等级 | 操作 | 是否需要确认 |
|---------|------|-------------|
| 低风险 | 删除明确过时的条目（如"已修复：sensenova API"） | 否 |
| 中风险 | 合并重复条目 | 展示 diff，等待确认 |
| 高风险 | 改变记忆结构 | 必须用户确认 |

## 与 Mnemosyne 的对比参考

| 特性 | Hermes 内置 Memory | Mnemosyne |
|------|-------------------|-----------|
| 存储 | 分片 flat files | SQLite + FTS5 + 向量索引 |
| 召回方式 | 全文扫描 + 哈希编码 | 混合搜索（向量50% + FTS5 30% + 重要性20%）|
| Token 效率 | 固定注入全部 memory 文件 | 冷热分层，按需检索 |
| 一致性 | 无校验 | SHA-256 哈希链账本 |
| 中文优化 | 通用 | Bigram分词 + 同义词库 |
| 自动整理 | 手动压缩 | 定时梦境 Consolidation |

**评估结论**：短期保持现状，中期观望（Mnemosyne 版本迭代快，等 v4.0 稳定后再评估）。

## 实施建议

1. **扩展 `self-improving-meta-skill`**：添加 Memory Maintenance 模块
2. **创建 `cron_memory_maintenance.py`**：自动化记忆整理脚本
3. **配置 Cron 任务**：每周自动执行记忆自检和清理

---

**相关技能**：
- `self-improving-meta-skill` — 需用户运行 `hermes curator adopt self-improving-meta-skill` 后才可编辑
- `hermes-maintenance` — 当前可编辑的技能，包含记忆清理基础流程
