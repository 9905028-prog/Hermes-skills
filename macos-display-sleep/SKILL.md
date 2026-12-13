---
name: macos-display-sleep
description: 关闭 macOS 屏幕，并诊断合盖/空闲/Deep Idle 睡眠把 Hermes 全平台冻断。触发词：关闭屏幕、灭屏、息屏、掉线、离线、Deep Idle、Clamshell。
version: 1.0.0
---

# macOS 关闭屏幕

## 触发场景
- 用户要求关闭/熄灭屏幕
- 用户要求屏幕休眠
- 用户说"息屏"、"灭屏"

## 执行命令
```bash
pmset displaysleepnow
```

## 注意事项
- 立即生效，无需确认
- 唤醒方式：按键或移动鼠标

## ⚠️ 关屏 / 合盖会连带系统休眠 → Hermes 全平台掉线

`pmset displaysleepnow` 只关显示器，但显示器休眠与合盖都会连带触发系统级睡眠。Hermes 网关跑在同一台机器上，睡眠期间所有 websocket/长连接服务（微信 iLink、飞书、QQ bot、企微、WorkBuddy 同步）一起冻住，手机端表现为"agent 下线 / 不回消息"。

**三条触发路径互相独立——`pmset sleep 0` 只挡第一条**：

| 路径 | 触发条件 | `sleep=0` 能挡住吗 |
|---|---|---|
| 空闲睡眠 | 灭屏后无人操作（`sleep=1` 时灭屏约 1 分钟后触发） | ✅ 能（本机已配 `sleep 0`） |
| Maintenance Sleep / Deep Idle | 进入深睡后每 ~927s 循环：睡 ~927s → DarkWake ~45s 维护窗口 → 再睡（插电也会） | ❌ 挡不住，只有持续用户交互或 disablesleep |
| Clamshell Sleep（合盖） | 合上盖子 | ❌ 独立路径，与 `sleep` 值无关 |

**⚠️ 用户报"掉线"时第一步查这个（比翻 Hermes 日志更省）**：

```bash
pmset -g log | grep -E "Entering Sleep|DarkWake" | tail -40      # 睡眠循环、每轮时长、HibernateStats 是否递增
pmset -g assertions | grep -E "PreventSystemSleep|UserIsActive"   # 现在醒着吗（lidopen active = 有人在用）
pmset -g | grep -E "^ sleep|hibernatemode|displaysleep|standby"   # 策略基线
```

睡眠时段与 `errors.log` 里 Lark `keepalive ping timeout`、WeCom / QQBot `websocket closed`、`agent.stream_diag` `Stream stale for NNNs` **一一对齐即坐实**——此时不要去动模型或 provider 配置。

**⚠️ 假象陷阱**：`agent.log` 里 `API call ... latency=9xx s` 在这种场景下**不是模型变慢**，是流式响应在睡眠期间被冻住、唤醒后才被 stale-kill。同一行 `ttfb` 正常（1–5s）+ 唤醒后紧接着的重试几秒完成 = 睡眠；真 provider 故障连 ttfb 也会异常。

**恢复**：唤醒（按键/触控板）后各平台 1~3 分钟内自动重连，**无需手动重启**；验证 = `pmset -g log` 确认休眠时段 + `gateway.log` 看各平台 Reconnected 时间戳。

**预防选项（按风险升序）**：
1. 离机不合盖、保持键鼠交互（零风险）
2. `nohup caffeinate -i > /dev/null &` 再关屏——挡 idle / Maintenance Sleep；**合盖是否被挡住必须实测**：合盖 3 分钟后 `pmset -g log | tail -5` 看有没有新 Sleep 条目。用完 `pkill -f "caffeinate -i"`
3. `sudo pmset -a disablesleep 1` 合盖也不睡（插电环境风险低，`sudo pmset -a disablesleep 0` 回退）——系统级电源策略变更，动手前先征询用户
4. gateway 迁 VPS，本机睡眠与 Hermes 解耦（彻底，工作量大）

## 🔴 Checkpoint Design / 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| 执行前 | 确认任务目标与输入 | 输入不完整 → 停止并索取 |
| 关键操作 | 涉及覆盖/删除/发布前 | 高风险 → 先确认再执行 |
| 交付 | 完成自检 | 验证未通过 → 修复后重新交付 |

## 🔴 Failure Modes / 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 工具/命令报错 | 非零退出码或异常堆栈 | 读取 stderr，定位根因后重试；3次失败停止并报告 |
| 外部依赖不可用 | 网络/服务无响应 | 换备用方案（镜像/缓存/降级），不可用则如实报告 |
| 结果不符合预期 | 输出与宣称能力不符 | 回退到基线版本，记录退化原因 |

## 🚫 Anti-patterns / 黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 静默失败（吞掉错误不报告） | 出错必须显式报告 + 给出下一步 |
| 凭猜测编造输出/结果 | 只报告实际工具执行结果 |
| 一次改多处、无法归因 | 单维度补丁式修订，改一处验一处 |

## 验证清单 / Verification Checklist

- [ ] 工具实际执行成功（非猜测）
- [ ] 输出符合任务要求
- [ ] 失败场景有 fallback 路径
- [ ] 已向用户报告关键结果与剩余风险

## 版本历史 / Version History

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.3 | 2026-10-12 | 从"电池模式"扩成通用睡眠掉线诊断：三条触发路径表（空闲 / Maintenance Sleep 深睡循环 / 合盖 Clamshell，强调 `sleep=0` 只挡第一条、合盖是独立路径）；用户报掉线的第一步 `pmset` 三查命令；日志对齐坐实判据（Lark keepalive timeout / WeCom、QQBot websocket closed / Stream stale）；"`API call latency=9xx s` 不是模型慢而是流被冻住"假象陷阱（判据 ttfb 正常 + 唤醒后重试秒完成）；预防选项按风险升序并修正 caffeinate 局限（挡不住合盖，须实测验证）；description 触发词扩到掉线/下线/离线场景 |
| v1.2 | 2026-10-05 | 补充电池模式下系统休眠连带掉线坑 + caffeinate 防休眠方案（用户实测 workbuddy/agent 下线） |
| v1.1 | 2026-09-12 | 周维护补齐达尔文核心结构（检查点/失败模式/黑名单/验证清单/版本历史） |
| v1.0 | - | 初始版本 |
