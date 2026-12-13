# Hermes 月度 PM GC 维护流程

> 依据 `hermes-定期清理维护清单-20261120.md`（用户 2026-11-20 制定），每月执行一次官方 GC + 强制复核。

---

## 触发与时间

- **执行**：每月 1 日 04:00（低负载时段）
- **推送**：每月 1 日 07:00（避免半夜打扰，用户偏好）
- **Cron 任务**：
  - `82270d93989a` — Hermes 月度 PM GC 维护（执行，no-agent）
  - `f90dbcbb4a8a` — Hermes 月度 PM GC 结果推送（推送，no-agent）

---

## 两阶段工作流

### 阶段 1：04:00 执行 GC + 巡检 + 复核（`hermes-monthly-pm-gc.sh`）

**输出**：结果交接文件 `~/.hermes/cache/pm-gc-result-YYYYMM.json`

**步骤**：

1. **前置巡检（只读）**：
   - 网关进程存活：`ps -p PID`（argv[0] 路径可能不存在 —— shadow hermes 现象）
   - 版本一致性：所有带 `.git` 的 workspace HEAD 一致，Python 版本一致
   - install/generation 数量体积：告警线 gen > 15 或总量 > 12G

2. **官方 GC**：`yes | ~/.local/bin/hermes pm gc`
   - **exit 141 = SIGPIPE（yes 管道破裂）属预期现象，标记成功**
   - 解析输出 `gc: removed N, kept M; removed X dep gen, Y PM rt gen, Z install state`
   - **Z > 0 仅告警（活链前几代可能已被先前 GC 清理，属 shadow hermes 正常），不判失败**

3. **空壳候选扫描（仅记录，不删）**：跑清单 §2.4 反向哈希全量匹配脚本，输出候选列表，留待季度人工判定

4. **强制四步复核（全过才算通过）**：
   - 重读 `gateway.pid` 确认进程存活
   - 哈希链验证：仅验证磁盘实际存在的 install 链（当前仅 ff2b13d6 一代）
   - 微信测试消息到达
   - `gateway.error.log` 无新增 `Platform adapter creation failed`

5. **写结果 JSON**（含各步骤 rc、总体 overall、关键指标）

### 阶段 2：07:00 推送微信汇总（`hermes-monthly-pm-gc-push.sh`）

- 读取结果 JSON
- 推送微信（8 次/25s 重试，应对 iLink 限流）
- 成功后删除 JSON，失败保留供下次重试

---

## 关键约束（清单铁律）

| 约束 | 说明 |
|------|------|
| **仅清层 ②③④** | generations、PM runtime generations、store 下载缓存，**严禁动层 ① install 派生链** |
| **首选官方 GC** | `hermes pm gc` 自动保护活链，不用自写清理脚本 |
| **空壳用 trash** | 必须用 `/usr/bin/trash`（废纸篓），每批 ≤5 项，预留 7 天观察期 |
| **state.db 不动** | WAL checkpoint/vacuum 不在清单范围内，**严禁动** |
| **异常先报告** | 任何异常先报告，不自行修复 |
| **结果交接** | 执行脚本写 JSON，推送脚本读 JSON，解耦执行与通知 |

---

## 常见坑与对策

| 坑 | 表现 | 对策 |
|------|------|------|
| `yes | pm gc` exit 141 | 被误判为失败 | **141 = SIGPIPE 属预期现象，标记成功** |
| argv[0] 路径不存在 | 误判网关离线 | 改为 `ps -p PID` 判断进程存活（shadow hermes） |
| 哈希链期望 4 代 | 磁盘仅 1 代 | 仅验证磁盘实际存在的链 |
| Z > 0 | 被误判为活链受损 | 仅告警，不判失败（shadow hermes 正常现象） |
| 半夜推送打扰用户 | 用户投诉 | 两阶段 cron：04:00 执行，07:00 推送 |

---

## 验证清单

- [ ] 04:00 脚本运行 exit 0
- [ ] 结果 JSON 生成在 `~/.hermes/cache/pm-gc-result-YYYYMM.json`
- [ ] 07:00 推送脚本运行 exit 0
- [ ] 微信收到单条汇总消息
- [ ] 汇总含：前置巡检、GC 结果、空壳候选、四步复核、总体结果
- [ ] 推送成功后 JSON 被删除

---

## 相关文件

| 文件 | 用途 |
|------|------|
| `~/.hermes/scripts/hermes-monthly-pm-gc.sh` | 04:00 执行主脚本 |
| `~/.hermes/scripts/hermes-monthly-pm-gc-push.sh` | 07:00 推送脚本 |
| `~/.hermes/cache/pm-gc-result-YYYYMM.json` | 两脚本间交接文件 |
| `~/.hermes/logs/hermes-monthly-pm-gc.log` | 执行日志 |
| 清单文档 | `/Users/zhangqing/Documents/workbuddy/hermes-定期清理维护清单-20261120.md` |
