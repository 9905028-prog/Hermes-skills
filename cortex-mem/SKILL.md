---
name: cortex-mem
description: "AI-native memory framework — persistent long-term memory system with hierarchical three-tier architecture (L0 Abstract → L1 Overview → L2 Detail). Gives AI agents the ability to remember, learn, and personalize interactions across sessions."
metadata:
  openclaw:
    requires:
      optionalEnv: []
    trust: medium
---

# Cortex Memory

🧠 The AI-native memory framework for building intelligent, context-aware applications.

**Cortex Memory** is a complete, production-ready framework for giving your AI applications a long-term memory. It moves beyond simple chat history, providing an intelligent memory system with a **hierarchical three-tier memory architecture** (L0 Abstract → L1 Overview → L2 Detail) that automatically extracts, organizes, and optimizes information.

## Features

- **Three-tier memory architecture**: L0 Abstract → L1 Overview → L2 Detail
- **Hybrid storage**: Combines virtual-filesystem durability with vector-based semantic search
- **Cross-session recall**: Memories persist across conversations
- **Personalization**: Learns user preferences and adapts over time
- **Rust-built**: High performance and memory safety

## URI Scheme

```
cortex://{dimension}/{path}

Dimensions:
- session/   — Session memories (conversation history, timeline)
- user/      — User memories (preferences, entities, events)
- agent/     — Agent memories (cases, skills)
- resources/ — Knowledge base resources
```

## Usage

1. User asks to remember something important
2. Agent stores information using cortex:// URIs
3. Future sessions automatically load relevant memories
4. AI becomes smarter and more personalized over time

## 🔴 本机适配状态（2026-10-25 巡检确认）

本机 `which cortex-mem` 无输出，`~/.hermes/plugins/` 下无 cortex-mem 插件——该框架**未安装**，`cortex://` URI 在本环境不可写、不可读。

| 情形 | 行动 |
|---|---|
| 用户要求"记住 XXX" | 用 Hermes 侧 `memory` 工具（provider=holographic）写入，不写 `cortex://` URI |
| 用户要求"回忆之前说过什么" | 用 `memory` 工具与记忆检索，不查询 `cortex://` 命名空间 |
| 声称已用 cortex-mem 完成持久化 | 禁止：未安装即不得声称，必须明确报"未安装" |
| 确实需要 cortex-mem | STOP：先按上游 `github.com/sopaco/cortex-mem` 安装，确认 CLI 或插件可用后再启用本流程 |

## Reference

- GitHub: https://github.com/sopaco/cortex-mem
- Docs: https://github.com/sopaco/cortex-mem/tree/main/litho.docs/zh
## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 前置条件确认 | 依赖缺失或路径错误 → 终止并报告 |
| Phase 2 | 执行前验证 | 输出不符合预期 → 检查输入/参数 |
| Phase 3 | 结果校验 | 质量不达标 → 回滚或重试 |
| 每步 | 关键决策点 | 用户需确认高危操作 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 依赖工具不可用 | 命令执行报错或超时 | 检查依赖安装，使用备用方案 |
| 网络请求失败 | HTTP错误/连接超时 | 重试3次，退化为手动处理 |
| 数据源不可达 | API返回空或错误 | 记录错误，尝试备用数据源 |
| 权限不足 | PermissionError | 检查文件权限或提权方式 |
| 输出异常 | 格式错误或内容缺失 | 重新生成，检查输入参数 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 跳过前置检查直接执行 | 先验证环境和依赖 |
| 忽略错误继续处理 | 立即停止，诊断问题 |
| 使用软性措辞（要求/根据情况） | 使用具体参数和明确指令 |
| 不记录执行结果 | 保存日志供后续复盘 |

## 验证清单

- [ ] 前置条件已确认（依赖、权限、路径）
- [ ] 输入参数完整且格式正确
- [ ] 执行过程无异常错误
- [ ] 输出结果符合预期
- [ ] 关键步骤已记录

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.2 | 2026-10-25 | 新增「本机适配状态」章节：cortex-mem 未安装（`which` 无输出、无插件），禁止声称 cortex:// 持久化；长期记忆走 Hermes memory 工具 |
| v1.1 | 2026-09-01 | 补充🔴检查点、🔴失败模式编码、🚫反例与黑名单、验证清单 |
| v1.0 | 初始版本 | 基础功能实现 |
