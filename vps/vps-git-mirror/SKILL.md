---
name: vps-git-mirror
version: 1.2
description: VPS 渠道已由用户要求禁用。避免直连 GitHub 失败，仅作备用参考。
---
# VPS Git Mirror — Hermes Agent 升级源

触发：用户要求升级 Hermes Agent 且本机无法直连 GitHub（无科学上网）。

## 架构（2026-10-27 已禁 VPS，仅参考）
- remote2 (IBM 146.56.175.137): `~/gitbridges/hermes-agent` 完整 clone，能直连 GitHub 拉最新 main（实测 fetch 到上游 HEAD）
- remote1 (腾讯云 152.70.251.129): `~/gitbridges/hermes-agent` 镜像（与 remote2 同步）
- 本机 origin 当前配置：**官方 GitHub → gh-proxy.com**（已剔除 VPS 渠道）
  - `git fetch origin` 自动按序尝试
  - **第一 url 必须官方**（保 `_is_fork=False`，否则 hermes update 误判 fork）
- 两 VPS 每日 `git fetch -q origin` 刷新镜像（VPS 端 cron）

## 关键坑（git 1.8 / insteadOf）
- **VPS git 是 1.8，不支持 `git -C`**：VPS 上必须用 `cd ~/gitbridges/hermes-agent && git ...`（`vps_upgrade_flow.sh` 已修）
- **全局 `~/.gitconfig` 禁止加 `url.<mirror>.insteadOf=https://github.com/`**：会把官方 URL 静默重写为镜像，破坏 `_is_fork` 判定 + 单点故障（2026-10-27 实踩）
- 本机 ssh 走 `~/.ssh/config` 别名（remote1/remote2 有专属 IdentityFile），直连 IP 会 Permission denied

## 当前升级逻辑
本机 origin = [官方 GitHub, gh-proxy.com]，直接配置，不再走 VPS。

## 检查方法
- `git -C ~/.hermes/hermes-agent config --get-all remote.origin.url`（当前应为官方 + gh-proxy.com 两项）
- `git -C ~/.hermes/hermes-agent remote get-url origin`（第一 url 应为官方）
- `ssh remote2 'cd ~/gitbridges/hermes-agent && git rev-parse HEAD'`（仅 VPS 镜像状态，不再用于升级）

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 参数/输入确认完成 | 输入无效 → 停止，要求用户澄清 |
| Phase 2 | 核心操作执行完成 | 执行失败 → 触发 fallback 路径 |
| Phase 3 | 输出/结果交付 | 输出为空或异常 → 停止，报告错误 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 命令/工具不可用 | command not found / exit != 0 | 降级到替代命令；仍失败则报告用户 |
| 网络/API 请求超时 | timeout / connection refused | 重试 2 次（指数退避）；仍失败则返回错误摘要 |
| 文件/路径不存在 | FileNotFoundError | 确认路径或提示用户手动创建 |
| 输出为空/异常 | 结果长度 < 阈值 / 格式不对 | 重新执行 + 检查参数；仍异常则停止 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 未确认输入就执行有副作用的命令 | 先展示将要执行的命令，确认后再执行 |
| 忽略失败信号继续执行 | 遇到非零 exit code 立即停止 |
| 使用模糊/软化措辞描述操作步骤 | 使用具体命令、具体参数、具体路径 |

## 验证清单

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-08-01 | 批量补充：检查点/失败模式/黑名单/验证清单/版本历史 |
