---
name: vps-watchdog
description: VPS探活监控与误报裁决。Use when 检查VPS状态/探活误报/掉线告警、维护watchdog。
version: 1.0.0
author: Hermes Agent
license: MIT
category: devops
metadata:
  hermes:
    tags: [vps, watchdog, monitoring, ssh, false-positive]
    related_skills: [proxy-server, cron-job, devops]
---

# VPS 探活监控与误报裁决

双 VPS（remote1/remote2）Mac 侧 cron 探活：`*/15` 任务，脚本 `~/.hermes/scripts/vps_watchdog.py`，状态 `/tmp/hermes-watch-state.txt`，历史 `/tmp/hermes-watch-history.json`。VPS 侧服务健康由 VPS 本机 cron 写 `/home/opc/hermes-watch/status.json`（xray 状态/端口/出口/ts）。

## When to Use

触发词："检查VPS状态"、"探活误报"、"VPS掉线告警"、"看VPS监控"、用户报告"VPS/代理连不上"、维护/重写 vps_watchdog.py 或 watchdog cron。不适用：VPS 内服务（xray/v2rayng）配置与故障处置 → proxy-server 技能。

## 🔴 常开规则

- **先实测真值再判误报**：不信任告警文本。复刻探活路径（SSH 读 status.json + uptime + xray + 出口）确认机器真活着，才能下"误报"结论；机器真挂则直接走故障处置，不改探活逻辑。
- **告警先分类再定修法**：瞬断（SSH 层抖动、Mac 唤醒、运营商瞬断）→ 改重试/分级/TCP 兜底逻辑；持续性问题（密钥失效、端口变更、VPS 侧生成器挂）→ 修配置，不要靠加静默阈值压告警。
- **告警必须闭环**：掉线告警后恢复时要有一行恢复消息（仅在 `last_alert` 非空→OK 的跳变处输出），否则用户收到告警无下文。

## 误报裁决流程

1. 真值（逐台）：`ssh -o BatchMode=yes -o ConnectTimeout=8 -o IdentitiesOnly=yes -i ~/.ssh/id_remoteN opc@host 'cat /home/opc/hermes-watch/status.json; uptime; systemctl is-active xray'`
2. 告警史：`grep '探活异常' ~/.hermes/cron/output/<watchdog任务id>/*.md` + `/tmp/hermes-watch-history.json` 的 last_alert，按 detail 分类（UNREACHABLE / machine-up-ssh-fail / svc:…）。
3. 定根因：区分瞬断 vs 持续；瞬断才动探活逻辑。
4. 修脚本 → 仿真测边界（见下）→ 真跑一次确认 rc/state。

## 探活设计规则（重写时必须满足）

- **SSH 层**：单轮内 3 次尝试、间隔 3s；RC≠0、TIMEOUT、INVALID_JSON 全部进重试循环，禁止单次失败立即判死——这是旧版误报的第一坑。
- **双层判活**：SSH 全败后 TCP 端口探测兜底。TCP 可达=机器活着→记 DEGRADED（不算掉线）；TCP 不可达=DOWN。
- **分级阈值**：DOWN 连续 2 轮（30min）告警，真掉线要快；DEGRADED 连续 3 轮（45min）告警，滤 SSH/服务层瞬断。只在 `== 阈值` 那轮告警，不重复刷屏。
- 机器可达（degraded 路径）必须清零 DOWN 计数。
- 设计依据与决策表见 `references/watchdog-design.md`。

## 客户端"连不上"分诊（区别于探活误报）

用户说"连不上"时先跑服务端真值三件套：SSH 读 status.json + `systemctl is-active xray` + Mac 侧 `nc -z -w5 <ip> <port>`（顺带查证书 `-enddate` 是否过期）。全绿 ⇒ 根因在客户端（v2rayng 参数/证书验证/本机网络），提取 xray 现役对外参数交用户核对；提取与处置走 proxy-server 技能（"客户端连不上排查"节）。

## 边界仿真测试（不碰生产）

- 测试脚本 import 模块并 monkey-patch `VPS_CONFIG`/`STATE_FILE`/`HISTORY_FILE`（指向 /tmp 测试文件），用 subprocess 逐轮跑 `main()` 验证：
  - DOWN 路径：host=10.255.255.1（TEST-NET 必不可达）→ 第 1 轮静默 rc=0，第 2 轮告警 rc=1，第 3 轮不重复告警；
  - DEGRADED 路径：本地起 socket listener，host=127.0.0.1+该端口、key 指向不存在文件（SSH 必败）→ 前 2 轮静默，第 3 轮告警。
- 测完清理 /tmp 测试文件；跑一次生产确认 state=OK。

## 坑

- macOS 无 GNU `timeout`：ssh 探活用自带的 `-o ConnectTimeout`，不要 `timeout N ssh …` 包装（rc 127 全废）。
- no_agent cron 脚本任务每次运行读文件：改脚本立即生效，无需重启 gateway。
- /tmp 状态文件 Mac 重启会丢：只重置连续计数，下轮自动重建，无需特殊处理。
- SSH_RC255 既可能是瞬断也可能是密钥/sshd 持续坏：DEGRADED 阈值（45min）内自然区分——持续坏会到阈值告警，瞬断会被 3 次重试消化。
- 服务层问题（xray/端口/证书）处置走 proxy-server 技能，本技能只管探活逻辑。
- **Oracle Cloud Agent 插件内存膨胀**：remote2 等实例可能启用 oci-wlp、gomon、runcommand 等监控插件，各占 50-60M 内存，导致总内存占用比同配置实例高 2 倍（~180M 差值）。通过 `ps aux --sort=-%mem` 可识别。可通过 `/etc/oracle-cloud-agent/agent.yml` 配置 `plugins.disabled` 禁用非必要插件，重启 oracle-cloud-agent 服务释放内存。
- **VPS 侧 hermes_watch.sh 缺失导致 status.json 过期**：VPS 本机 cron 未配置 hermes_watch.sh 定期执行，导致 status.json 时间戳停留在数周前，探活判为 DEGRADED (status-stale)。恢复：将 hermes_watch.sh 加入 VPS crontab `*/10 * * * * bash /home/opc/hermes-watch/hermes_watch.sh >/dev/null 2>&1`，并手动执行一次刷新时间戳。

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 单次 SSH 失败即判死（旧版第一坑） | 一轮 SSH RC≠0 就写 DOWN | 单轮内 3 次尝试、间隔 3s，RC≠0/TIMEOUT/INVALID_JSON 全进重试；全败后才判 |
| SSH 抖动被判持续掉线 | 告警 detail=UNREACHABLE，但 VPS 侧 status.json 时间戳正常 | 双层判活：TCP 可达→记 DEGRADED 不算掉线；TCP 不可达→DOWN |
| 密钥失效被当成瞬断 | SSH_RC255 连续出现，TCP 仍可达 | 依赖 DEGRADED 阈值（45min）自然区分，不放宽阈值 |
| 告警刷屏 | 同一 DOWN 连续多轮告警 | 只在 `== 阈值` 那轮告警，恢复时只在 last_alert 非空→OK 跳变处发一行恢复消息 |
| 静默吞错 | 告警发出后无下文 | 掉线→恢复必须闭环输出一行恢复消息 |
| `timeout N ssh …` 包装 | rc 127 | macOS 无 GNU timeout，改用 `ssh -o ConnectTimeout=8` |
| 仿真测试污染生产 | 测试改了真 state 文件 | 测试必须 monkey-patch `STATE_FILE`/`HISTORY_FILE` 指向 /tmp，测完清理并真跑一轮确认 state=OK |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 信任告警文本直接判"误报" | 先复刻探活路径拿真值（SSH 读 status.json + uptime + xray + 出口）再裁决 |
| 用加静默阈值压掉告警 | 先分类：瞬断→改重试/分级/TCP 兜底；持续性→修配置 |
| 单次 SSH 失败立即判死 | 3 次重试 + TCP 兜底后再分级 |
| 把 xray/端口/证书问题当探活问题改脚本 | 服务层走 proxy-server 技能 |
| 生产 state 上直接跑边界测试 | monkey-patch 到 /tmp 测试文件 |
| 加阈值而不做边界仿真 | 先跑 DOWN/DEGRADED 两轮仿真再改 |

## 验证清单

- [ ] 三件套真值已取（status.json / systemctl is-active xray / nc -z 端口）
- [ ] 告警按 UNREACHABLE / machine-up-ssh-fail / svc:… 分类完毕
- [ ] 改脚本后 DOWN 与 DEGRADED 两条边界均已仿真通过
- [ ] 真跑一轮，rc 与 state 符合预期
- [ ] 恢复消息在跳变点闭环输出
- [ ] /tmp 测试文件已清理

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-10-25 | 每周技能维护补齐结构：🔴失败模式编码、🚫反例与黑名单、验证清单、版本历史（内容与原有"探活设计规则/坑"一致，未新增技术结论） |
| 1.0.0 | 初版 | 双 VPS 探活 + 误报裁决 + 边界仿真测试 |
