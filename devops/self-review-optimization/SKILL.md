---
name: 自我审查与优化
description: 定期全维度审查 Hermes 技能库、记忆、配置、cron 任务，输出优化项与风险清单。每月自动执行一次。
version: 1.0.0
category: devops
tags: [self-review, optimization, audit, cron, maintenance]
author: Hermes Agent
license: MIT
---

# 自我审查与优化

定期对 Hermes Agent 的核心资产进行全维度审查：**技能库健康度、记忆瘦身、配置漂移、cron 任务存活、依赖版本、日志异常**。输出结构化报告，推送至微信。

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 执行前 | 确认无其他维护任务并行（避免 gc/doctor 冲突） |
| **CP-2** | 技能库扫描 | 结构完整性 < 80% → 标记需修复技能 |
| **CP-3** | 记忆体检 | memory/user 超 80% 上限 → 触发 memory-compaction 技能 |
| **CP-4** | 配置漂移 | config.yaml 与运行时不一致 → 记录差异 |
| **CP-5** | cron 存活 | 任务 > 7 天未成功执行 → 标记失效 |
| **CP-6** | 依赖版本 | 关键包落后上游 > 2 个 minor → 必须升级 |
| **CP-7** | 日志异常 | 近 7 天 ERROR/WARN > 50 条/天 → 根因排查 |
| **STOP** | 任意检查点报 critical | 暂停常规优化，优先处理阻断项 |

## 🔄 工作流

```mermaid
flowchart TD
    A[开始审查] --> B[技能库结构扫描]
    B --> C[记忆使用率体检]
    C --> D[配置一致性校验]
    D --> E[cron 任务存活巡检]
    E --> F[关键依赖版本对比]
    F --> G[日志异常聚合]
    G --> H[生成结构化报告]
    H --> I[写入交接文件]
    I --> J[晨间推送微信]
```

### 1. 技能库结构扫描（darwin-skill 全量扫描）
- 统计：总技能数、含检查点/工作流/版本历史/失败模式/反例黑名单/验证清单的占比
- 识别：结构不完整技能（缺 ≥2 项必需段）、同名冲突、废弃未归档技能
- 输出：`skill_audit_YYYYMM.json`

### 2. 记忆使用率体检
- 读取 `~/.hermes/memories/memory.md`、`~/.hermes/memories/user.md` 字符数与上限
- 超 80% → 给出瘦身候选条目（按最后引用时间、信息密度排序）
- 超 95% → 标记 critical，立即执行 `memory-compaction` 技能

### 3. 配置一致性校验
- 对比 `config.yaml` 与运行时生效值（`hermes config get` / 进程环境变量）
- 重点字段：`model_overrides`、`channel_overrides`、`stt.provider`、`delegation.backend`、`max_tokens`
- 差异记入报告 `config_drift_YYYYMM.json`

### 4. cron 任务存活巡检
- 列出所有 cron（`cronjob_manage list` / `crontab -l`）
- 交叉验证：最近成功执行时间、最近报错、推送是否到达
- 标记：>7天无成功执行=失效、>3天报错=异常、推送失败=投递问题

### 5. 关键依赖版本对比
- 核心包：`hermes`、`mihomo`、`node`、`pnpm`、`python`、`git`
- 对比本地版本与上游最新稳定版（GitHub API / 官网）
- 落后 ≥2 minor → 升级入报告

### 6. 日志异常聚合
- 扫描 `~/.hermes/logs/agent.log`、gateway 日志、cron 输出目录
- 统计近 7 天 ERROR/WARN 频次、Top 5 错误模式
- 关联已知问题库（MEMORY 中的固化教训），未匹配者标记为新异常

### 7. 生成结构化报告
输出 `~/.hermes/cache/self-review-result-YYYYMM.json`，字段：
```json
{
  "timestamp": "2026-11-23 04:30:12 CST",
  "period": "2026-11",
  "skill_audit": { "total": 42, "complete_pct": 85, "incomplete": ["skill-a", "skill-b"], "conflicts": [], "deprecated": [] },
  "memory": { "memory_pct": 92, "user_pct": 53, "candidates_for_compaction": ["entry-x", "entry-y"] },
  "config_drift": [ { "field": "model_overrides.agnes.max_tokens", "file": 200000, "runtime": 65536 } ],
  "cron_health": { "total": 12, "healthy": 9, "stale": ["job-id-1"], "erroring": ["job-id-2"], "push_failed": [] },
  "dependency": [ { "pkg": "mihomo", "local": "v1.18.7", "upstream": "v1.19.0", "delta_minor": 1 } ],
  "log_anomalies": { "error_per_day": 12, "warn_per_day": 45, "top_patterns": ["state-db-writer-guard", "gateway restart loop"], "new_unmatched": ["新异常模式1"] },
  "risks": ["记忆即将溢出", "技能库结构完整性下降", "config drift 3 项"],
  "actions": ["执行 memory-compaction", "补全 2 个技能必需段", "同步 model_overrides 到运行时"]
}
```

## 📦 交接文件规范

- 路径：`~/.hermes/cache/self-review-result-YYYYMM.json`
- 按月分文件，避免跨月污染
- 执行脚本写入，推送脚本读取后删除
- 推送失败保留文件，供下次重试

## ⏰ Cron 任务设计（两阶段模式）

### 任务 A：执行（每月 1 日 04:00）
- 模式：`no-agent`
- 脚本：`scripts/self-review-exec.sh`
- 产出：交接 JSON

### 任务 B：推送（每月 1 日 07:00）
- 模式：`no-agent`
- 脚本：`scripts/self-review-push.sh`
- 重试：8 次 / 25s 间隔（应对 iLink 限流）
- 成功后删除交接文件

## 🔧 依赖工具

| 工具 | 用途 | 备选 |
|------|------|------|
| `darwin-skill` | 技能库全量扫描评分 | `skill_manage` 统计命令 |
| `cronjob_manage` | cron 列表/状态查询 | `crontab -l` |
| `hermes config get` | 运行时配置读取 | 直接读 `config.yaml` |
| `git` / `curl` | 上游版本对比 | 官网版本页 |
| `jq` | JSON 处理 | Python json 模块 |

## 🚫 反模式

| 禁止 | 原因 |
|------|------|
| 执行脚本内直接 `hermes send` 推送 | 推送时间不可控，可能半夜打扰 |
| 推送失败不重试 | iLink 限流极易触发 |
| 交接文件固定名不含月份 | 跨月运行会读到上月残留结果 |
| 推送成功不删除交接文件 | 下次会重复推送旧结果 |
| 审查期间并行运行 gc/doctor | 状态污染、锁冲突、结果不可信 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-11-23 | 初始版本：全维度审查流程、两阶段 cron、交接文件规范 |