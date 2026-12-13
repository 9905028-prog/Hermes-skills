---
name: slack
description: "Slack messaging workflows through OpenClaw's message tool."
metadata: { "openclaw": { "emoji": "💬", "requires": { "config": ["channels.slack"] } } }
allowed-tools: ["message"]
---

# Slack

Use the `message` tool with `channel: "slack"`. The tool schema lists the actions enabled for the current Slack account; do not assume an action that is not present.

## Workflow

- Prefer stable Slack IDs from context. Sends outside the current conversation use `channel:<id>` or `user:<id>` targets.
- Keep replies in the current thread unless the user asks for a top-level post. For another thread, pass its Slack timestamp as `threadId`; use the same timestamp as `messageId` for message-specific actions.
- Before editing, deleting, pinning, or reacting to an ambiguous message, read the conversation and resolve its exact ID.
- When multiple Slack accounts are configured, pass `accountId` rather than guessing.
- Confirm destructive deletes when the target or intent is unclear.

Slack formatting, mentions, tables, charts, and interactive controls are described automatically by the current `message` tool hints. Follow those hints instead of maintaining a second action or formatting catalog here.

## 🔴 检查点设计

| 阶段 | 检查点 | STOP 条件 |
|------|--------|----------|
| 发送前 | 确认 channel/user ID 存在 | ID 无效 → 用 conversation 读取确认 |
| 操作前 | 读取目标消息上下文 | 消息模糊 → 先 read 再操作 |
| 删除/编辑 | 确认意图和目标 | 不确定 → 请求用户确认 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| Channel not found | message tool 返回 404 | 用 conversation list 查找有效 channel ID |
| Thread ID 过期 | 操作失败 | 重新获取最新 thread timestamp |
| 多账户混淆 | accountId 缺失 | 显式传递 accountId 参数 |
| 消息 ID 歧义 | 多个相似消息 | 读取完整 conversation 确认精确 ID |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 猜测 channel/user ID | 从 context 获取或使用 list 命令 |
| 不读上下文就删除/编辑 | 先 read 确认消息内容 |
| 忽略 accountId 在多账户环境 | 显式指定 accountId |
| 对模糊目标执行破坏性操作 | 先请求用户确认 |

## 验证清单

- [ ] frontmatter 包含 name/description/metadata
- [ ] 含 🔴 检查点表格
- [ ] 含 🔴 失败模式表格
- [ ] 含 🚫 黑名单
- [ ] 含验证清单
- [ ] 含版本历史
- [ ] 无软化措辞

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-09-02 | 新增检查点/失败模式/黑名单/验证清单/版本历史（darwin-skill 修复） |
| v1.0 | 未知 | 初始版本 |
