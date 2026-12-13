---
name: ontology
description: Typed knowledge graph for structured agent memory. Entity-relationship graph with BFS path finding. Triggers: ontology, knowledge graph, entity graph, BFS
version: "1.1.0"
category: cortex-mem
tags: [ontology, graph, memory, knowledge]
author: Hermes Agent
license: MIT
---

# Ontology - 知识图谱

类型化知识图谱，用于结构化代理记忆。

## 🔴 实现状态（本机，2026-10-25 巡检确认）

本技能目录下**只有 SKILL.md**，无 `scripts/`、无 `references/`、无任何图实现代码或 API。因此本技能是**设计模式文档**，不是可调用工具：

| 情形 | 行动 |
|---|---|
| 用户要求"用知识图谱查实体关系 / 跑 BFS 找路径" | 说明本技能无本地实现，**不得**虚构 `add_node` / `bfs` 之类 API，不得编造查询结果 |
| 需要跨会话记忆 | 走 Hermes 侧能力：`memory` 工具（provider=holographic）与 USER/MEMORY.md，不依赖本技能 |
| 只需借鉴设计模式（类型约束、分层存储、环检测、孤儿边清理） | 可引用本文件检查点、失败模式、黑名单章节作为设计规范 |
| 需要真实图查询能力 | STOP：先实现脚本或引入第三方图存储，再启用本技能流程 |

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 图初始化 | 节点数 > 10000 → 报告内存警告 |
| Phase 2 | 查询前 | 实体类型未定义 → 终止 |
| Phase 3 | 路径搜索 | 无路径可达 → 报告孤立节点 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 内存溢出 | 节点数激增 | 启用分区存储 |
| 查询超时 | BFS 超过 10 层 | 限制深度或分页 |
| 类型冲突 | 同实体多类型 | 优先级规则解决 |
| 数据不一致 | 边指向不存在的节点 | 定期清理孤儿边 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 直接修改图结构 | 使用 API 方法 |
| 忽略类型检查 | 强制类型验证 |
| 不处理循环引用 | 检测环并报告 |

## 验证清单

- [ ] 图数据结构完整
- [ ] 实体类型定义正确
- [ ] BFS 查询返回预期结果
- [ ] 无孤立节点或孤儿边

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-10-25 | 新增「实现状态」章节：明确本目录无 scripts/references/实现代码，本技能为设计模式文档而非可调用工具，禁止虚构图 API |
| 1.0.0 | 2026-09-06 | 初始版本 |
