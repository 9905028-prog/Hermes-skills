---
name: hermes-runtime-security
description: >
  硬化工 Hermes Agent 运行时安全：工具循环护网、文件信任窗口、凭据加固、
  SSH 密钥权限、心跳检测、Agent 隔离层。用于 Hermes 配置安全审计和加固。
  触发词：Hermes 安全、安全加固、配置审查、SSH 密钥权限、护网、GateGuard。
origin: ECC v2.0 / the-security-guide.md + session findings 2026-07-21
version: 1.0.0
---

# Hermes 运行时安全加固

Hermes Agent 是一个高权限代理（终端、文件、网络、SSH、cron），运行时安全
配置错误可导致 RCE、凭据泄露、工作区损坏。本技能将安全加固分为可操作的层级。

---

## 🧠 核心原则（源自 ECC security-guide）

> *"Build as if malicious text will get into context. Build as if a tool
> description can lie. Build as if a repo can be poisoned. Build as if the
> model will occasionally lose the argument. Then make sure losing that argument
> is survivable."*

1. **Guard rails > trust** — 不要只靠系统提示词，用配置硬限制兜底
2. **Least agency** — 只给 agent 完成任务所需的最小权限
3. **Fail closed** — 出错时默认拒绝，不默认通过
4. **隔离爆炸半径** — agent 被入侵后，blast radius 越小越好

---

## 安全加固层（从外到内）

### 层 1：工具循环护网（Tool Loop Guardrails）

防止 agent 进入死循环（连续失败不退出），这是 ECC GateGuard 的 Hermes 等价物。

```yaml
# Hermes config.yaml
tool_loop_guardrails:
  hard_stop_enabled: true       # 硬停止（关键：开启）
  hard_stop_after:
    exact_failure:        3     # 相同命令连续失败 3 次直接停止
    idempotent_no_progress: 3   # 3 次无进展停止
    same_tool_failure:     5    # 同一工具连续失败 5 次停止
  warn_after:
    exact_failure:        2     # 第 2 次警告
    idempotent_no_progress: 2
    same_tool_failure:     3
  warnings_enabled: true
```

**加固要求：** `hard_stop_enabled: true`（默认常为 false）

> 默认 `hard_stop_enabled: false` 只发警告但不终止循环。
> 加固后，失败阈值从 5/5/8 收紧到 3/3/5，更快中止异常循环。

### 层 2：文件信任窗口（File Trust Window）

减少恶意文件被自动信任的时间窗口：

```yaml
gateway:
  strict: true                       # 严格模式：禁止绕过安全确认
  trust_recent_files: true
  trust_recent_files_seconds: 300   # 从默认 600 收紧到 300
```

### 层 3：SSH 密钥权限（Linux/Windows Git Bash）

**Linux：** `chmod 600 ~/.ssh/id_remote1` — 强制执行

**Windows Git Bash：** `chmod 600` 不修改 Windows ACL，
仅影响 Unix 兼容工具。Windows 真正保护依赖 ACL：

```bash
# Windows: 通过 PowerShell 设置 ACL
icacls "$HOME\.ssh\id_remote1" /inheritance:r /grant "${USERNAME}:(F)"
```

临时密钥文件（`*_lf`、`*_tmp`、`config.bak`）必须删除。

### 层 4：cpolar Token 管理

Token 以明文存储在 `~/.cpolar/cpolar.yml`，
同时备份到 `~/.hermes/.env` 作为冗余：

```bash
# 备份到 .env（Hermes secrets 机制）
echo "CPOLAR_TOKEN=<token>" >> ~/.hermes/.env

# cpolar 程序仍需 token 在 cpolar.yml（不可删除）
# 但应定期轮换 token
```

### 层 5：记忆卫生（Memory Hygiene）

记忆文件是持久化攻击面：

- 不在 memory 中存储 API key / 密码
- 记忆仅存**事实**，不存**指令**
- 接触外部文档/附件后，清理相关记忆条目
- 长期运行时定期 review 记忆内容

### 层 6：心跳检测（Heartbeat / Dead-Man Switch）

对长期运行的后台服务，使用 watchdog + cron 检测：

```bash
# watchdog 脚本示例
PID=$(pgrep -f "hermes gateway" || true)
if [ -z "$PID" ]; then
  echo "Gateway down — restarting"
  hermes gateway start
fi
```

---

## 🔴 检查点设计

| 检查点 | 触发 | 行动 |
|--------|------|------|
| CP-1 护网 | Hermes 首次配置或升级后 | 确认 `hard_stop_enabled: true` |
| CP-2 凭据 | 连接 SSH 或新 provider | 检查密钥权限 + .env 是否泄露 |
| CP-3 文件信任 | 升级/迁移后 | 确认 `trust_recent_files_seconds <= 300` |
| CP-4 记忆 | 接触外部内容后 | 清理记忆中的敏感内容 |
| STOP | 发现 CRITICAL 漏洞 | 立即停止，修复后继续 |

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ `hard_stop_enabled: false` | 必须开启硬停止 |
| ❌ SSH 密钥权限 644 | `chmod 600` |
| ❌ 临时密钥文件不删除 | 立即清理 |
| ❌ `trust_recent_files_seconds: 600+` | 收紧到 300 |
| ❌ `gateway.strict: false` | 设为 true |
| ❌ 在 memory 中存密码 | 用 .env secrets |

---

## 🔧 常见加固命令速查

```bash
# 开启硬停止 + 收紧阈值
hermes config set tool_loop_guardrails.hard_stop_enabled true
hermes config set tool_loop_guardrails.hard_stop_after.exact_failure 3
hermes config set tool_loop_guardrails.hard_stop_after.idempotent_no_progress 3
hermes config set tool_loop_guardrails.hard_stop_after.same_tool_failure 5

# 收紧文件信任窗口
hermes config set gateway.trust_recent_files_seconds 300
hermes config set gateway.strict true

# SSH 密钥（Linux）
chmod 600 ~/.ssh/id_*

# 清理临时密钥文件
rm -f ~/.ssh/*_lf ~/.ssh/*_tmp ~/.ssh/config.bak ~/.ssh/known_hosts.old
```

---

## 参考

- ECC Security Guide: <https://github.com/affaan-m/ECC/blob/main/the-security-guide.md>
- OWASP MCP Top 10: <https://owasp.org/www-project-mcp-top-10/>
- AgentShield: <https://github.com/affaan-m/agentshield>
- Hermes 配置: `~/.hermes/config.yaml`

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-07-21 | 新建，基于 ECC security-guide + 本次会话加固实践 |
## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 命令/工具不可用 | command not found / exit != 0 | 降级到替代命令；仍失败则报告用户 |
| 网络/API 请求超时 | timeout / connection refused | 重试 2 次（指数退避）；仍失败则返回错误摘要 |
| 文件/路径不存在 | FileNotFoundError | 确认路径或提示用户手动创建 |
| 输出为空/异常 | 结果长度 < 阈值 / 格式不对 | 重新执行 + 检查参数；仍异常则停止 |

## 验证清单

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理
