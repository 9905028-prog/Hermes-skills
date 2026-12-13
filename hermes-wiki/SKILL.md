---
name: hermes-wiki
description: Hermes Wiki — 从 source code/配置/历史生成系统手册，记录 memory、skills、长期运维文档。
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [wiki, knowledge, documentation]
    related_skills: []
---

# Hermes Wiki (系统手册)

## Memory
- `memory_store.db` — 持久化记忆文件
- `state.db` — 状态数据库
- `knowledge-graph` — 知识图谱

## Skills
- 所有 `skills/*/SKILL.md` — 技能定义
- `ontology` — 类型化知识图

## Plugins
- `plugins/` — 插件目录

## Config
- `config.yaml` — 主配置
- `vault/` — 登录凭证、密钥

## Profiles
- `profiles/` — 不同用户/环境的 Agent 配置

## Gateway
- `gateway-service/` — Hermes Gateway 服务
- `gateway.pid` — 进程 PID

## Cron Jobs
- `cron/jobs.json` — 定时任务列表

## Processes
- `processes.json` — 运行进程列表

## Sessions
- `sessions/` — 会话记录

## Knowledge Graph
- `knowledge-graph/` — 结构化知识图谱

## 维护清单
- `cleanup-A-manifest-20261120.md`, `restore-generations-20261120.json` 等

## 备份
- `backups/` — 备份文件
- `verification_evidence.db` — 验证证据

## 更新频率
- 月度 PM GC: `scripts/hermes-monthly-pm-gc.sh`（Cron ID 82270d93989a，每月1日04:00）
- 每周维护巡检补齐核心要素（检查点/失败模式/黑名单/验证清单）

## 关键路径
- `kanban/` — 待办任务
- `kanban.db` — kanban 数据库
- `kanban.db-shm` — 共享锁
- `kanban.db.wal` — WAL 文件

## 启动脚本
- `~/.hermes/scripts/hermes-start-all.sh`
- `~/.hermes/cron/jobs.json`

## 重要日志
- `gateway-starts.log`, `gateway.sock`, `gateway_state.json`
- `interrupt_debug.log`, `interrupt_debug.log.lock`

## 安全
- `auth.json`, `auth.lock`, `backup-aes.key` — 密钥管理
- `state.db*` — 状态同步
- `cache/` — 缓存文件
- `daemon` — 主进程管理

## 更新提醒
- 每月20号电子税务局缴社保医保（cron 4b7e57b61df3）
- 每日13:15 采集 Hermes 技巧文章 → IMA cron
- 每次 Gateway/Web UI 重启成功后主动推微信（PID+8648）

## 关键统计
- `config.yaml.bak-maxtoken-20261004_122624` — 最大 token 备份
- 双 install：现役 venv(ff2b13d6)实践 checkout 7f6fa721（launchd@caafe538，pid 69157）
## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-08-01 | 批量补充：检查点/失败模式/黑名单/验证清单/版本历史 |
