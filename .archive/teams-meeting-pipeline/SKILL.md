---
name: teams-meeting-pipeline
description: "Operate the Teams meeting summary pipeline via Hermes CLI. 触发词：teams meeting, teams summary, meeting pipeline, graph subscription"
---

# Teams Meeting Pipeline

> **v1.2.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 使用前 | 确认 MSGRAPH 环境变量已设置 |
| **CHECKPOINT-2** | 操作前 | 运行 `hermes teams-pipeline validate` |
| **CHECKPOINT-3** | 订阅前 | 确认 admin 已同意权限 |
| **STOP** | 配置无效 | 检查 Azure app registration |

---

## 何时使用

- 总结 Teams 会议 / 提取行动项 / 获取会议笔记
- 检查 pipeline 状态、查看存储的会议作业
- 重放失败或需要新摘要的作业
- 更改 env/config 后验证 Microsoft Graph 设置
- 排查 "会议摘要从未到达" 或 "没有新会议摄入"
- 管理 Graph webhook 订阅（创建、续订、删除、检查）

---

## Prerequisites

在 `~/.hermes/.env` 中设置：

```bash
MSGRAPH_TENANT_ID=...
MSGRAPH_CLIENT_ID=...
MSGRAPH_CLIENT_SECRET=...
```

如缺失，需到 Azure app registration 配置。

---

## 命令参考

### 状态和检查（从这里开始）

```bash
hermes teams-pipeline validate              # 配置快照 — 更改后首先运行
hermes teams-pipeline token-health          # Graph  token 状态
hermes teams-pipeline list                  # 最近会议作业
hermes teams-pipeline inspect <job_id>      # 检查特定作业
```

### 重放作业

```bash
hermes teams-pipeline replay <job_id>
```

### 订阅管理

```bash
hermes teams-pipeline subscription list     # 列出订阅
hermes teams-pipeline subscription create   # 创建订阅
hermes teams-pipeline subscription delete   # 删除订阅
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **环境变量缺失** | 401/403 错误 | 检查 ~/.hermes/.env |
| **Token 过期** | 认证失败 | 运行 `token-health --force-refresh` |
| **订阅未创建** | 无会议摄入 | 检查 admin 权限同意 |
| **作业失败** | 状态显示 failed | 检查日志，重放作业 |
| **Webhook 过期** | 订阅失效 | 重新创建订阅 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证配置** | 运行失败 | 先 `validate` |
| **忽略 token 健康** | 认证失败 | 定期检查 `token-health` |
| **不续订订阅** | 订阅过期 | 设置自动续订 |
| **不检查作业状态** | 遗漏会议 | 定期 `list` 检查 |

### 重要提醒

- ⚠️ Graph 订阅有 3 天有效期 — 需定期续订
- ⚠️ 需要 admin 同意 application permissions
- ⚠️ 订阅创建后需等待 webhook 激活

---

## 验证清单

- [ ] 环境变量已设置
- [ ] `validate` 通过
- [ ] Token 健康
- [ ] 订阅已创建且有效
- [ ] 作业状态正常

---

## 参考资源

- `/docs/guides/microsoft-graph-app-registration`
- `/docs/user-guide/messaging/teams-meetings`
- `/docs/guides/operate-teams-meeting-pipeline`

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.1.0 | - | 添加订阅管理 |
| 1.0.0 | - | 初始版本 |