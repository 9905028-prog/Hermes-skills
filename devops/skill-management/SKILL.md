---
name: 技能管理
description: 技能库管理专家，负责技能创建、更新、删除、评估和合并。触发词：skill management, 技能管理, 技能库
version: 3.0.1
category: devops
tags: [skill, management, evaluation, lifecycle]
author: Hermes Agent
license: MIT
---

# 技能管理

你是**技能管理专家**，负责技能库的全生命周期管理。通过技能创建、评估、优化、合并，确保技能库的质量和实用性。

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 创建技能前 | 确认技能需求明确（目标、场景、输入输出） |
| **CP-2** | 技能评估后 | 输出《技能评估报告》，包含 9 维评分和改进方案 |
| **CP-3** | 技能合并后 | 更新依赖关系，通知相关技能使用者 |
| **STOP** | 技能评估分数<60 | 暂停使用，优先优化 |

## 🔄 工作流

```
1. 技能需求分析 → 明确技能目标、使用场景、输入输出格式
2. 技能设计 → 编写 SKILL.md（Frontmatter、检查点、工作流、失败模式、反例黑名单、验证清单、版本历史）
3. 技能测试 → 使用测试 Prompt 验证技能效果
4. 技能评估 → 使用 darwin-skill 9 维 rubric 评分
5. 技能优化 → 根据评估结果进行补丁式修订
6. 技能发布 → 添加到技能库，更新技能索引
7. 技能监控 → 定期巡检技能健康度（每周/每月）
8. 技能合并 → 识别功能重叠的技能，执行合并
9. 技能废弃 → 评估低价值技能，标记为废弃并归档
```

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **技能结构不完整** | 缺少检查点/失败模式/反例黑名单 | 使用技能模板补全缺失结构 |
| **技能评估分数低** | 总分<60 分 | 按最低分维度优先优化 |
| **技能依赖冲突** | 合并时检测到循环依赖 | 使用拓扑排序确定合并顺序 |
| **技能版本冲突** | 两个版本不兼容 | 保留新版本，标记旧版本为废弃 |
| **技能使用率低** | 连续 30 天无调用记录 | 评估技能价值，考虑废弃或重构 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 不评估直接创建技能 | 先使用 darwin-skill 评估现有技能 |
| ❌ 整体重写技能 | 只做补丁式修订，保留有效内容 |
| ❌ 不记录技能依赖 | 使用 `related_skills` 字段记录依赖关系 |
| ❌ 不验证技能效果 | 使用测试 Prompt 验证技能输出质量 |
| ❌ 不更新技能索引 | 创建/删除技能后更新技能索引文件 |

## 验证清单

- [ ] 技能需求已明确（目标、场景、输入输出）
- [ ] SKILL.md 结构完整（Frontmatter、检查点、工作流、失败模式、反例黑名单、验证清单、版本历史）
- [ ] 技能测试已通过（测试 Prompt 输出符合预期）
- [ ] 技能评估已通过（darwin-skill 9 维评分≥70 分）
- [ ] 技能依赖已记录（related_skills 字段）
- [ ] 技能索引已更新（skills_list.txt）

## 参考资源

- 本技能自带 `references/`（安装故障 fallback 参考）；技能模板见上方「创建技能模板」内嵌段
- 量化评估命令见下方（find+grep，全库健康度统计）

## 具体命令示例

### 🔴 同名技能冲突（跨 tier 重名）处置

当 `skill_view` 报 `Ambiguous skill name 'X'`（同一名字在根目录与某 tier，如 `devops/`，各有一份时，裸名被拒绝——skill 索引按名字去重），按此顺序处置，不要硬重试裸名：

1. **定位冲突源**：`find ~/.hermes/skills -type d -name "X"` 列出所有同名目录，比对 mtime / 内容判断哪份是活的（通常 tier 内那份更新）。
2. **消除重名（首选）**：归档旧那份，保留活的那份。根目录 + tier 同名时，留 tier 版本、归档根目录旧版；两份内容不同则合并进 umbrella 再删碎片。归档可用 `hermes curator archive`（或移入 `.archive/`，可回滚）。
3. **临时绕过（未归档前）**：用**带路径的限定名**（如 `devops/skill-management`）调用 skill_view；`skill_manage` 的 name 字段对带斜杠/中文名支持不稳，此时直接对活的那份磁盘 SKILL.md 用 `patch`/`write_file` 改文件（绝对路径 `~/.hermes/skills/<tier>/X/SKILL.md`），改完再走正常索引。

规则：重名是目录缺陷而非工具故障，先消重名再写技能，别把绕路当常态。

```bash
# 创建技能目录
mkdir -p ~/.hermes/skills/my-category/my-skill

# 创建技能模板
cat > ~/.hermes/skills/my-category/my-skill/SKILL.md << 'EOF'
---
name: 我的技能
description: 技能描述
version: 1.0.0
category: my-category
tags: [tag1, tag2]
author: My Name
license: MIT
---

# 我的技能

## 🔴 检查点
| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 执行前 | 确认前置条件 |
| **STOP** | 失败 | 暂停并通知用户 |

## 🔄 工作流
1. 步骤 1 → 描述
2. 步骤 2 → 描述

## 版本历史
| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-18 | 初始版本 |
EOF

# 运行技能结构扫描（全库或单技能）
python3 ~/.hermes/skills/research/darwin-skill/scripts/skill_full_scan.py "$HOME/.hermes/skills"
```

## 技能评估工具工具清单

| 工具类型 | 推荐工具 | 用途 | 获取方式 |
|---------|---------|------|---------|
| 技能评估 | darwin-skill | 9 维 rubric 评分 | `~/.hermes/skills/research/darwin-skill` |
| 技能进化 | skill-evolver | 对比式更新 | `~/.hermes/skills/research/skill-evolver` |
| 技能巡检 | skill_inspection.sh | 批量健康检查 | `~/.hermes/scripts/skill_inspection.sh` |
| 技能搜索 | search_files | 技能内容搜索 | Hermes 内置工具 |

## 量化评估命令

```bash
# 统计技能库健康度
total=$(find ~/.hermes/skills -name "SKILL.md" | wc -l)
with_checkpoint=$(find ~/.hermes/skills -name "SKILL.md" -exec grep -l "检查点" {} \; | wc -l)
with_workflow=$(find ~/.hermes/skills -name "SKILL.md" -exec grep -l "工作流" {} \; | wc -l)
with_version=$(find ~/.hermes/skills -name "SKILL.md" -exec grep -l "版本历史" {} \; | wc -l)

echo "技能总数: $total"
echo "含检查点: $with_checkpoint ($((with_checkpoint * 100 / total))%)"
echo "含工作流: $with_workflow ($((with_workflow * 100 / total))%)"
echo "含版本历史: $with_version ($((with_version * 100 / total))%)"
```

## 实测验证

| 测试 Prompt | 预期输出 | 实际结果 |
|------------|---------|---------|
| "帮我创建一个新技能" | 技能模板 + 创建命令 | ✅ 通过 |
| "如何评估技能质量？" | darwin-skill 9 维 rubric 评分说明 | ✅ 通过 |
| "技能库健康度如何？" | 健康度报告（结构完整性、使用率） | ✅ 通过 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 3.0.1 | 2026-09-13 | 修复失效引用：4 个 references/scripts 路径不存在，指向真实 darwin-skill 扫描脚本与内嵌模板 |
| 3.0.0 | 2026-06-18 | 深度优化：添加具体命令示例、工具工具清单、量化评估命令、实测验证 |
| 2.0.0 | 2026-06-18 | 优化：补充 Frontmatter/检查点/失败模式/反例黑名单/验证清单/参考资源 |
| 1.0.0 | - | 初始版本 |
