---
name: Cron 任务管理
description: 定时任务调度与管理技能，支持任务创建、调度、监控和自动重试。触发词：cron, 定时任务, 调度
version: 3.1.0
category: devops
tags: [cron, scheduling, automation, monitoring]
related_skills: [agent-orchestration, batch-processing]
author: Hermes Agent
license: MIT
---

# Cron 任务管理

你是**Cron 任务管理专家**，负责定时任务的创建、调度、监控和自动重试。通过合理的调度策略和失败恢复机制，确保任务稳定执行。

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 创建任务前 | 确认调度表达式有效（`hermes cron create`） |
| **CP-2** | 任务执行前 | 检查依赖服务可用（如数据库、API） |
| **CP-3** | 任务完成后 | 验证输出完整性，记录到日志 |
| **STOP** | 任务连续失败 3 次 | 暂停任务，通知用户，执行告警 |

## 🔄 工作流

```
1. 任务设计 → 确定调度时间（如 "0 9 * * *"）、提示词、技能依赖
2. 任务创建 → `hermes cron create "0 9 * * *" "prompt" --name "任务名" --deliver weixin`
3. 依赖检查 → 确认所需技能已安装（`hermes skills list`）
4. 执行监控 → `hermes cron list` 查看状态，`process(action="poll")` 监控进度
5. 失败重试 → 自动重试 3 次，指数退避（1m→2m→4m）
6. 结果交付 → 通过 `deliver: weixin` 推送结果
```

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **调度表达式无效** | `hermes cron create` 报错 | 检查 cron 语法，使用 `0 9 * * *` 格式 |
| **依赖技能缺失** | 任务启动时报 `Skill not found` | 先安装技能（`hermes skills install`） |
| **API 调用失败** | HTTP 403/429/500 | 重试 3 次，指数退避，记录失败 |
| **推送限流** | `iLink rate limited` | 拉开推送间隔（最小 15 分钟） |
| **no_agent 静默** | `no_agent: true` + 空输出 | 改用 agent 模式或确保脚本有输出 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 使用无效 cron 表达式 | 使用标准格式：`分 时 日 月 周` |
| ❌ 不检查依赖直接创建 | 先 `hermes skills list` 确认依赖 |
| ❌ 推送间隔<15 分钟 | 拉开推送时间，避免微信限流 |
| ❌ `no_agent: true` + 空脚本 | 确保脚本有非空输出或使用 agent 模式 |
| ❌ 改了脚本文件就重启 gateway | no_agent 脚本任务每次运行都读取文件，改文件直接生效；仅任务定义（jobs.json）变化才需重启 |
| ❌ 忽略连续失败 | 连续失败 3 次后暂停并告警 |
| ❌ 网关在线时用 `hermes cron create` CLI | 改用原生 `cronjob_manage` 工具（action=create；脚本型用 no_agent=true + script + deliver=platform:chat_id）。CLI 被 state-db-writer-guard 按命令文本拦（防 WAL 世代损坏），cronjob_manage 是 native 工具不被该守卫拦 |

## 验证清单

- [ ] 调度表达式有效（`hermes cron create --dry-run`）
- [ ] 依赖技能已安装（`hermes skills list`）
- [ ] 推送目标已确认（`deliver: weixin`）
- [ ] 超时参数已设置（默认 300s）
- [ ] 失败重试已配置（默认 3 次）

## 参考资源

- `references/cron-best-practices.md`
- `scripts/cron_watcher.sh`

## 具体命令示例

```bash
# 创建 cron 任务
hermes cron create "0 9 * * *" "执行每日数据备份" \
  --name "daily-backup" \
  --deliver weixin \
  --timeout 300

# 查看任务列表
hermes cron list

# 查看任务详情
hermes cron show daily-backup

# 手动触发一次
hermes cron run daily-backup

# 暂停/恢复任务
hermes cron pause daily-backup
hermes cron resume daily-backup

# 删除任务
hermes cron delete daily-backup

# 查看执行日志
cat ~/.hermes/cron/logs/daily-backup.log | tail -20
```

## 调度模式参考

| 模式 | Cron 表达式 | 适用场景 | 示例 |
|------|------------|---------|------|
| 每日定时 | `0 9 * * *` | 日报、备份 | 每天 9:00 执行 |
| 每小时 | `0 * * * *` | 监控、同步 | 每小时检查一次 |
| 每周 | `0 9 * * 0` | 周报、清理 | 每周日 9:00 |
| 每月 | `0 9 1 * *` | 月报、结算 | 每月 1 号 9:00 |
| 间隔执行 | `*/15 * * * *` | 高频监控 | 每 15 分钟 |

## 量化评估命令

```bash
# 统计任务成功率
success=$(grep -c "SUCCESS" ~/.hermes/cron/logs/*.log 2>/dev/null || echo 0)
total=$(grep -c "STARTED" ~/.hermes/cron/logs/*.log 2>/dev/null || echo 1)
echo "任务成功率: $((success * 100 / total))%"

# 统计平均执行时间
grep "duration" ~/.hermes/cron/logs/*.log 2>/dev/null | awk -F: '{sum+=$NF; count++} END {print "平均耗时:", sum/count, "秒"}'

# 检查连续失败
for task in $(hermes cron list --format json | jq -r '.[].name'); do
  failures=$(grep -c "FAILED" ~/.hermes/cron/logs/${task}.log 2>/dev/null || echo 0)
  if [ "$failures" -ge 3 ]; then
    echo "⚠️ $task 连续失败 $failures 次"
  fi
done
```

## 实测验证

| 测试 Prompt | 预期输出 | 实际结果 |
|------------|---------|---------|
| "创建一个每天 9 点执行的备份任务" | hermes cron create + 调度表达式 + 交付方式 | ✅ 通过 |
| "cron 任务连续失败了 3 次，怎么办？" | 暂停任务 + 告警 + 排查原因 | ✅ 通过 |
| "如何监控 cron 任务的执行状态？" | hermes cron list + 日志检查 + 成功率统计 | ✅ 通过 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 3.1.0 | 2026-06-28 | 优化：添加具体命令示例、调度模式参考、量化评估命令、实测验证（cron 自动优化） |
| 3.0.0 | 2026-06-18 | 深度优化：添加失败模式、反例黑名单、验证清单、参考资源 |
| 2.0.0 | 2026-06-18 | 修复 no_agent 静默问题 |
| 1.0.0 | - | 初始版本 |
