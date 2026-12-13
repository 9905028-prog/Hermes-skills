---
name: hermes-s6-container-supervision
description: "Modify, debug, or extend the s6-overlay supervision tree in Hermes Docker image. Use for Docker supervision. Triggers: 's6', 'docker supervision', 's6-overlay', 'hermes docker'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: software-development
tags: [docker, s6, supervision, gateway, profiles]
related_skills: [hermes-agent, hermes-agent-dev]
---

# Hermes s6-overlay Container Supervision

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 修改前 | 确认理解s6监督树结构 |
| **CHECKPOINT-2** | 添加服务前 | 确认服务类型（static/runtime）|
| **CHECKPOINT-3** | 调试前 | 确认容器正在运行 |
| **STOP** | 不理解s6结构 | 先阅读架构文档 |

---

## 何时使用

- 添加/移除Hermes Docker image中的静态服务（如dashboard）
- 诊断per-profile gateway为何不启动/重启/无法在 `docker restart` 后存活
- 理解为何CMD是 `/opt/hermes/docker/main-wrapper.sh`
- 修改 `cont_init.d` 启动脚本
- 更改per-profile gateway的rendered run-script

> 如果只是运行Hermes Agent想用Docker，见 `website/docs/user-guide/docker.md`。

---

## 架构概览

```
/init                                  ← PID 1 (s6-overlay v3.2.3.0)
├── cont_init.d                        ← oneshot setup, runs as root
│   ├── 01-hermes-setup                ← docker/stage2-hook.sh
│   │   ├── UID/GID remap
│   │   ├── chown /opt/data
│   │   ├── chown /opt/data/profiles (every boot)
│   │   ├── seed .env / config.yaml / SOUL.md
│   │   └── skills_sync.py
│   └── 02-reconcile-profiles          ← hermes_cli.container_boot
│       ├── chown /run/service
│       └── walk $HERMES_HOME/profiles/<name>/gateway_state.json
│           → recreate /run/service/gateway-<name>/
│           → auto-start only those with prior_state == "running"
│
├── s6-rc.d (static services)
│   ├── main-hermes/run                ← exec sleep infinity
│   └── dashboard/run                  ← if HERMES_DASHBOARD=1
│
├── /run/service (s6-svscan watches; tmpfs)
│   ├── gateway-coder/                 ← runtime-registered per-profile
│   │   ├── type        ("longrun")
│   │   ├── run         (exec s6-setuidgid hermes hermes -p coder gateway run)
│   │   ├── down        (marker — "registered but don't auto-start")
│   │   └── log/run     (s6-log → $HERMES_HOME/logs/gateways/coder/current)
│   └── ...
│
└── CMD ("main program")               ← /opt/hermes/docker/main-wrapper.sh
    └── routes user args: bare exec | hermes subcommand | hermes (no args)
```

---

## 关键文件

| 文件 | 说明 |
|------|------|
| `/init` | s6-overlay PID 1 |
| `/etc/s6-overlay/s6-rc.d/` | 静态服务定义 |
| `/run/service/` | 运行时注册的服务（tmpfs）|
| `/opt/hermes/docker/main-wrapper.sh` | CMD入口脚本 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **服务不启动** | s6-log显示错误 | 检查run-script |
| **gateway不存活** | 重启后消失 | 检查gateway_state.json |
| **UID/GID错误** | 权限问题 | 检查01-hermes-setup |
| **profile不sync** | 技能未更新 | 检查skills_sync.py |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不理解s6结构就修改** | 破坏监督树 | 先阅读架构 |
| **直接修改/run/service** | 重启后丢失 | 修改s6-rc.d定义 |
| **忽略s6-log** | 问题难定位 | 检查日志 |

---

## 验证清单

- [ ] 理解s6监督树结构
- [ ] 确认服务类型（static/runtime）
- [ ] 修改后测试容器启动
- [ ] 检查s6-log确认服务状态

---

## 参考资源

- `references/s6-overlay-guide.md` — s6-overlay指南
- `references/hermes-docker-architecture.md` — Docker架构

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
