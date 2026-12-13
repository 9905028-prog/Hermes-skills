---
name: clawhub
description: "ClawHub - The public skill registry for OpenClaw. Browse, search, and install agent skills published by the community. Do NOT use for: creating/updating local skills (use skill_manage), Hermes's built-in skills, or running a skill's contents (install then use)."
metadata:
  openclaw:
    requires:
      optionalEnv: []
    trust: medium
---

# ClawHub

**ClawHub** is the public skill registry for OpenClaw — a place to discover, browse, and install agent skills.

## What You Can Do

- Browse skills and render their `SKILL.md`
- Search via embeddings (vector index)
- Star + comment on skills
- Publish new skill versions with changelogs

## Access

- Website: https://clawhub.ai
- GitHub: https://github.com/openclaw/clawhub
- Discord: https://discord.gg/clawd

## Usage

When you need to find a skill for a specific task:
1. Check if the skill already exists in your local `~/.hermes/skills/`
2. If not, search ClawHub or GitHub for relevant skills
3. Install via `hermes skills install <identifier>` or manual download

## 中国网络环境替代方案

当 `hermes skills install` 超时时（常见于国内网络），使用手动创建方案：

- 查看 ClawHub 网页提取 SKILL.md 内容
- 手动创建 `~/.hermes/skills/<skill-name>/SKILL.md`
- 参考：`references/china-network-fallback.md`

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
| v1.1 | 2026-09-01 | 补充🔴检查点、🔴失败模式编码、🚫反例与黑名单、验证清单 |
| v1.0 | 初始版本 | 基础功能实现 |
