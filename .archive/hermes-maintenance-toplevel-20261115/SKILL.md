---
name: hermes-maintenance
version: 1.0.0
description: Use when 维护 Hermes Agent 自身——重启、升级、配置优化、技能管理、备份恢复、VPS探活。覆盖日常运维全流程，基于长期排障经验沉淀。
author: Hermes Agent + 用户
license: MIT
metadata:
  hermes:
    tags: [hermes, maintenance, restart, upgrade, config, backup, vps, watchdog]
    related_skills: [gateway-restart-guide, proxy-server, hermes-config-optimization, devops]
---

# Hermes 运维维护技能

## Overview

Hermes Agent 自身的维护手册——从重启 Gateway 到升级、配置优化、技能归档、备份恢复、VPS 探活。所有操作均基于长期排障经验，避免重复踩坑。

> **路由声明（2026-11-04）**：若用户只是要求「执行升级 / 更新 Hermes」，**不要用本技能的升级章节**，
> 改用技能 `hermes-update-trigger`（唯一动作：`bash ~/.hermes/scripts/hermes-update-request.sh`）。
> 网关在线时，本技能里涉及网关生命周期的命令会被 `state-db-writer-guard` 按命令文本拦截，
> 反复重试只会导致升级永远不执行。本技能仅用于配置变更、备份恢复、排障等其它运维场景。

## When to Use

触发词：重启 Hermes、Gateway 重启、配置变更、技能整理、备份恢复、VPS 探活、排障

**不使用 for：**
- 用户业务任务（财务、审计、新闻采集等）→ 用对应业务 Skill
- 浏览器操作 → 用 agent-browser 或 browser-use

## 核心原则

1. **先验证后操作**：任何不确定路径/API，先查工具确认
2. **备份优先**：改配置前备份到 `~/workspace/hermes-config/config.yaml.bak-<ts>`
3. **交付即验证**：做完必须给出"怎么检查是否生效"
4. **输出中断是痛点**：主动诊断修复，完整交付

## 1. Gateway 重启

### 标准重启（带守卫）

```bash
# 使用守卫脚本，自动处理进程清理和启动
launchctl load ~/Library/LaunchAgents/ai.hermes.oneshot-restart.plist
```

### 验证重启成功

判据（必须全部满足）：
1. `gateway.pid` 文件有**新** PID（非字面量）
2. 日志包含「新 gateway 存活 pid=NNNN」
3. `curl http://localhost:8648/health` 返回 200

```bash
# 检查 PID
cat ~/.hermes/gateway.pid
# 检查日志
grep "新 gateway 存活" ~/.hermes/logs/agent.log | tail -1
# 检查健康
curl -s http://localhost:8648/health
```

### 禁止操作

- Gateway 在线时禁跑 `hermes gateway restart/stop`、`cron show`、`sqlite3` 等会开/轮换 state.db WAL 的命令
- 放行：`gw-oneshot-restart.sh` 和 `hermes-update-mirror.sh`

## 2. 配置优化

### 渠道模型路由

改 `channel_overrides` 后**必须重启 Gateway**才能生效。

验证方法（金标准）：
```bash
# 不能靠 config get，必须看实际日志
grep "conversation turn platform=<x> model=..." ~/.hermes/logs/agent.log
```

陷阱：
- override 目标 == 全局 default 时日志无法自证，须开 `runtime_footer` 或跨平台对照
- `model.base_url` 须与 provider 实际 base_url 一致，否则回落 256K

## 3. 技能管理

### 技能盘点流程

```bash
# 列出所有技能
find ~/.hermes/skills -name SKILL.md | sort

# 统计使用频率（从日志）
grep -o 'skill_view.*?name=\w+' ~/.hermes/logs/agent.log | sort | uniq -c | sort -rn
```

### 技能归档

```bash
# 归档不常用技能（默认 dry-run）
hermes curator archive <skill-name>
# 实际应用
hermes curator archive <skill-name> --apply
# 查看归档历史
hermes curator list-archived
# 恢复
hermes curator restore <skill-name>
```

## 4. 备份恢复

### 双 VPS 备份

每天 03:00 自动推送加密备份到 remote1 + remote2：
- core 件：config/memories/.env/cron（58K，秒级拉回）
- full 件：core + skills + sessions（28M）

### 手动恢复

```bash
# 从 VPS 拉取最新备份
ssh opc@152.70.251.129 "ls -lt /home/opc/hermes-backup/"
# 解密恢复
openssl enc -d -aes-256-cbc -pass file:~/.hermes/backup-aes.key -in hermes-core-*.enc | tar xzf -
```

## 5. VPS 探活

### 脚本位置

`~/.hermes/scripts/vps_watchdog.py`

### 配置

```python
VPS_CONFIG = [
    {'name': 'remote1', 'host': '152.70.251.129', 'key': '~/.ssh/id_remote1'},
    {'name': 'remote2', 'host': '146.56.175.137', 'key': '~/.ssh/id_remote2'}
]
```

### 探活内容

- SSH 连通性（timeout=15s, retries=2）
- Xray 服务状态
- 端口开放检测
- 出口 IP 验证
- 数据新鲜度（ts 字段 > 1500s 标 stale）

### 异常处理

脚本异常时 exit code 1，cron 推送告警到微信。

## 6. Scripts 目录整理

### 分类

| 类型 | 模式 | 数量 |
|------|------|------|
| Cron 任务 | `cron_*.py` | 10 |
| 重启脚本 | `*restart*.sh` | 5 |
| Watchdog | `*watchdog*.py/sh` | 4 |
| 备份恢复 | `hermes-backup*.sh` | 2 |
| 升级脚本 | `*upgrade*.sh` | 4 |
| IMA 相关 | `ima_*.py` | 6 |

### 清理规则

1. 删除 `.bak`、`.patch` 备份文件（保留最新）
2. 合并重复功能的脚本
3. 归档长期不用的脚本到 `.archive/`

## Common Pitfalls

1. **Gateway 重启后被 writer-guard 拦截**
   - 原因：state.db WAL 守卫机制
   - 解决：用 `gw-oneshot-restart.sh` 而非直接 `hermes gateway restart`

2. **SSH 密钥环境变量丢失**
   - 原因：agent 环境变量常丢失
   - 解决：显式指定 `-i ~/.ssh/id_remote1`

3. **Tavily 额度耗尽**
   - 症状：web_search 返回 432
   - 解决：自动降级 keyless/exa，但 web_extract 不降级，需改 curl 直连

4. **搜狗/微信反爬**
   - 症状：CDP 返回 antispider
   - 解决：改用 web_search + web_extract 通路

5. **Hermes 升级时 uv.lock 冲突**
   - 原因：本地 pyproject.toml 改动被 stash pop 回填
   - 解决：先 `git commit` 再 `hermes update --yes`

## Verification Checklist

- [ ] Gateway 重启后 PID 文件更新
- [ ] 配置变更后日志验证生效
- [ ] 技能归档后 `hermes skill list` 确认
- [ ] 备份恢复后核心文件完整性校验
- [ ] VPS 探活脚本 exit code 0

## Version History

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.0 | 2026-09-30 | 初始版本，整合长期排障经验 |

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收维护任务 | 确认操作类型（重启/升级/配置） |
| **CP-2** | 高危操作前 | 备份配置、确认守卫状态 |
| **CP-3** | 操作后 | 验证成功判据全部满足 |
| **STOP** | 守卫拦截 | 改用外部通道（launchctl） |

## 🔴 失败模式

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| Gateway 重启被守卫拦 | `cannot restart` | 用 `gw-oneshot-restart.sh` |
| SSH 密钥丢失 | Permission denied | 显式指定 `-i ~/.ssh/id_*` |
| Tavily 额度耗尽 | HTTP 432 | web_search 自动降级 |
| 搜狗反爬 | antispider | 改用 web_search+web_extract |

## 🚫 黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| Gateway 在线时直接 restart | 用外部 launchd 通道 |
| 不备份直接改配置 | 先备份到 .bak-<ts> |
| 忽略守卫拦截继续执行 | 换用放行路径 |
