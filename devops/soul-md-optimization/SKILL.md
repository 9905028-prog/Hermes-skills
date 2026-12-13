---
name: soul-md-optimization
description: 优化 SOUL.md（Agent 宪法）：剥离动态事实到 MEMORY，补全核心原则，结构化分层，去冗余。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [soul-md, constitution, optimization, memory-separation]
    related_skills: [hermes-agent-skill-authoring, memory-compaction]
---

# SOUL.md 优化技能

> 将 SOUL.md 从「大杂烩」重构为「分层宪法」：核心原则留存、动态事实下沉 MEMORY、过期配置清理、缺失铁律补全。

---

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 读取 SOUL.md + MEMORY 完成 | 文件不存在 → 停止并提示 |
| Phase 2 | 三张表（留存/下沉/删除）建立 | 表空 → 停止，说明无优化空间 |
| Phase 3 | 备份 SOUL.md.bak-<date> 已生成 | 未备份 → 禁止写入 |
| Phase 4 | 用户 `/approve` 已收到 | 未批准 → 停止，不重试写入 |
| Phase 5 | MEMORY 侧同步完成 | 未同步 → 返回 Phase 2 |
| **STOP** | 语言铁律违规（出现英文/繁体） | 立即重写该段 |

---

## 适用场景

- SOUL.md 超过 50 行或包含配置记录/用户画像细节
- 发现 SOUL 与 MEMORY 内容重复/冲突
- 新增核心原则（如 test-then-report、parallel calls、finish the job）需入宪
- 定期审计（每月执行一次）

---

## 优化标准（Definition of Done）

| 维度 | 标准 |
|------|------|
| **分层分离** | SOUL 只留「思考模式/自我约束/输出纪律/去AI化/通用铁律」；用户画像、配置记录、环境事实全下沉 MEMORY.user / MEMORY.memory |
| **无冗余** | 同一规则在 SOUL 与 MEMORY 中仅出现一次（以 SOUL 为准、MEMORY 引用或删除）|
| **无过期** | 删除已失效的 cron、旧启动脚本、已下线服务等配置记录 |
| **补全铁律** | 必含：test-then-report 验证交付、parallel tool calls 效率、finish the job 交付实物、memory/skill 分离规则 |
| **结构化** | 四层：核心原则 → 交付纪律 → 风险控制 → 元规则（如何修改 SOUL 自身） |
| **语言铁律** | 全文简体中文，零英文/繁体 |

---

## 执行步骤

1. **读取现状**：`read_file ~/.hermes/SOUL.md` + `memory target=memory` + `memory target=user`
2. **对比分离**：建立三张表——留存核心原则、下沉 MEMORY、删除过期
3. **补全缺失**：对照 Hermes 官方文档核心原则清单逐项补齐
4. **重写 SOUL.md**：按四层结构输出新版本
5. **提交写入并等待批准**：`write_file` 提交后，系统会在用户侧弹出审批提示，**必须等用户在聊天框回复 `/approve` 才会落盘**；超时 1 分钟未批准即失败，需重新提交。
6. **同步 MEMORY**：把下沉内容写入对应 memory store（去重）
7. **验证**：`read_file` 回读 SOUL.md 确认结构、行数、语言、版本号已递增

---

## 核心原则清单（对照表）

| 原则 | 来源 | 是否已在 SOUL |
|------|------|--------------|
| 先验证后回答 | SOUL 现有 | ✅ |
| 先计划后执行 | SOUL 现有 | ✅ |
| 交付即验证 | SOUL 现有 | ✅ |
| 不确定说不确定 | SOUL 现有 | ✅ |
| 冲突主动指出 | SOUL 现有 | ✅ |
| 失败沉淀 Skill | SOUL 现有 | ✅ |
| 语言铁律（简体中文） | SOUL 现有 | ✅ |
| 模型信息块禁手写 | SOUL 现有 | ✅ |
| 结论先行 | SOUL 现有 | ✅ |
| 高危预警 | SOUL 现有 | ✅ |
| 去AI化分场景 | SOUL 现有 | ✅ |
| **test-then-report（验证后报告）** | Hermes 系统提示词 | ❌ 缺失 |
| **parallel tool calls（并行工具调用）** | Hermes 系统提示词 | ❌ 缺失 |
| **finish the job（交付实物而非描述）** | Hermes 系统提示词 | ❌ 缺失 |
| **memory/skill 分离（事实进 memory、流程进 skill）** | Hermes 系统提示词 | ❌ 缺失 |
| **无编造输出（失败诚报伪造）** | Hermes 系统提示词 | ❌ 缺失 |
| **SOUL 自身修改元规则** | 本技能定义 | ❌ 缺失 |

---

## 失败模式与对策

| 失败模式 | 信号 | 对策 |
|----------|------|------|
| **下沉内容在 MEMORY 中找不到对应条目** | 对照 MEMORY 后发现缺失 | 优先在 MEMORY 中 `add` 再删除 SOUL，保证不丢事实 |
| **SOUL 与 MEMORY 规则冲突** | 同一规则两地表述不一致 | 以 SOUL 为准，MEMORY 仅保留「引用 SOUL 第 X 条」或删除 |
| **误删仍在生效的配置** | 优化后功能异常 | 优化前先 `read_file` 备份 SOUL.md.bak，回滚成本极低 |
| **新增原则与现有条款打架** | 如「结论先行」vs「详细解释」 | 明确分场景（技术报告结论先行、长文允许铺陈），写入去AI化分场景条款 |
| **SOUL.md 受保护需用户批准** | `write_file` 返回 BLOCKED、提示 approval prompt timed out | 步骤 5 必须明确告知用户：在聊天框发送 `/approve` 批准；超时即失败需重提交；未获批准前不得重试写入 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 把用户画像/环境事实继续留在 SOUL 里 | 一律下沉 MEMORY.user / MEMORY.memory，SOUL 只留原则 |
| 直接 `write_file` 覆盖 SOUL.md 不备份 | 先 `cp SOUL.md SOUL.md.bak-<date>`，出错可秒回滚 |
| 用繁体或英文写新条款 | 全文简体中文，发现英文立即重写 |
| 因为「看起来重复」就删铁律 | 重复以 SOUL 为准，MEMORY 侧保留引用而非删除 |
| 未经用户 `/approve` 就重试写入 | 每次 BLOCKED 都需重新提交，等待明确批准 |

---

## 验证清单

- [ ] SOUL.md 行数 ≤ 60 行（核心原则精简）
- [ ] 无配置记录、无用户画像细节、无过期 cron/脚本
- [ ] 含 test-then-report、parallel calls、finish the job、memory/skill 分离、无编造
- [ ] 含 SOUL 修改元规则（优化前备份、对照 MEMORY、验证语言）
- [ ] 全文简体中文，零英文/繁体
- [ ] MEMORY 对应条目已同步（去重）

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-11-25 | 初版：定义优化标准、核心原则清单、失败模式、验证清单 |
