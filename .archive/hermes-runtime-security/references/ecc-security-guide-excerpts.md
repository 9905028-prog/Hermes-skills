# ECC Security Guide — 关键摘录

来源：[ECC/the-security-guide.md](https://github.com/affaan-m/ECC/blob/main/the-security-guide.md)
日期：2026-07-21

## 核心攻击面

| 攻击向量 | 说明 |
|---------|------|
| WhatsApp / 消息渠道 | 对抗者通过已知号码发送 jailbreak |
| 邮件附件 / PDF | 嵌入隐藏指令，agent OCR 后执行 |
| GitHub PR 审查 | 隐藏 diff 评论注入 |
| MCP 服务器 | 工具中毒、上下文注入、命令注入、影子 MCP |
| 记忆污染 | 隐藏指令写入记忆，下次会话激活 |

## 统计数据（2026）

| 数据 | 来源 |
|------|------|
| CVSS 8.7 RCE（CVE-2025-59536） | Check Point / Claude Code |
| 31 公司 / 14 行业 | Microsoft 记忆污染报告 |
| 36% 技能含 prompt injection | Snyk ToxicSkills 扫描 3,984 个 |
| 1,467 恶意 payload 发现 | Snyk |
| 17,470 OpenClaw 实例暴露 | Hunt.io |

## 三层防御框架

1. **隔离（Sandboxing）**
   - 分离 agent 身份（专用邮箱/账号）
   - 不可信任务在容器/VM 中执行
   - 默认禁止出站网络
   - 限制工具和路径（deny rules）

2. **消毒（Sanitization）**
   - 隐藏 Unicode 字符检测（零宽空格、bidi 控制字符）
   - HTML 注释 / base64 隐藏块扫描
   - 所有外部内容预处理

3. **审批边界（Approval Boundaries / Least Agency）**
   - 无沙箱 shell 命令 → 需审批
   - 网络出站 → 需审批
   - 读取凭据路径 → 需审批
   - 工作区外写入 → 需审批
   - 工作流派发 → 需审批

## Hermes 对应加固

| ECC 建议 | Hermes 实现 |
|---------|------------|
| GateGuard 硬拦截 | `tool_loop_guardrails.hard_stop_enabled: true` |
| 隔离 blast radius | `tool_loop_guardrails` 自动终止循环 |
| 最小权限 | `disabled_toolsets` 按场景禁用 |
| 心跳检测 | watchdog + cron 守护进程 |
| 记忆卫生 | memory 不存 secrets |

## 关键原则

> "You're cutting your own brake lines and hoping for the best."
> — 如果一个工作流自动批准了所有高风险操作，你就没有真正的 autonomy，
> 只是在赌不会出事故。

> "Never let the convenience layer outrun the isolation layer."
