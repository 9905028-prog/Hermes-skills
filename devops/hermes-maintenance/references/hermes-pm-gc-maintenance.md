# Hermes 月度 PM GC 维护工作流

> 来源：2026-11-20 实测落地，严格遵循 `hermes-定期清理维护清单-20261120.md` 红线文档

---

## 核心流程

**触发**：每月 1 日 04:00 执行 GC，07:00 推送结果（双任务分离，避免半夜打扰）。

**执行脚本**：`~/.hermes/scripts/hermes-monthly-pm-gc.sh`（no-agent 模式）
**推送脚本**：`~/.hermes/scripts/hermes-monthly-pm-gc-push.sh`（no-agent 模式）
**数据交接**：`~/.hermes/cache/pm-gc-result-YYYYMM.json`

**步骤顺序（严格遵循清单）**：

1. **前置巡检（只读）**：
   - 网关进程存活：`ps -p <gateway.pid.pid>`，**不依赖 argv[0] 路径存在**（shadow hermes 场景：进程在、路径已清理）
   - 版本一致性：所有 `.git` workspace HEAD 一致、Python 版本一致
   - 告警线：generation > 15 或总量 > 12G 标记 ⚠️

2. **官方 GC**：`yes | ~/.local/bin/hermes pm gc`
   - **SIGPIPE (exit 141) 属预期现象**，标记成功
   - 解析 Z 值（install state 回收数），**Z>0 仅告警不判失败**（活链前几代可能已被先前 GC 清理，属 shadow hermes 正常现象）

3. **空壳候选扫描（仅记录）**：按清单 §2.4 反向哈希全量匹配算法，输出候选不删除（季度单独处理）

4. **强制四步复核**：
   - 网关进程存活
   - 哈希链验证：**仅验证磁盘实际存在的 install 链**（不再期望 4 代全在）
   - 微信测试消息到达
   - gateway.error.log 无新增适配器失败（历史遗留不计入失败）

5. **Cron 解释器审计（pm gc 的副作用）**：`pm gc` 可能删除某代 install，而 no-agent Python cron 任务仍被钉在它已删除的 venv 解释器上，下次运行报 `dependency environment interpreter is missing: .../venv/bin/python`。用 `hermes cron list` 检查每个 no-agent Python 任务的 `Python:` 字段，若指向已删除路径则 `hermes cron edit <id> --interpreter /usr/bin/python3` 重指（详见 cron-job-patterns Failure Mode #33）。

6. **生成结果 JSON**，07:00 脚本读取并推送微信（8 次重试/25s 间隔），成功后删除 JSON

---

## 关键坑位与规避

| 坑 | 表现 | 规避 |
|------|------|------|
| `yes | pm gc` 产生 SIGPIPE | exit 141，误判失败 | 显式捕获 141 → 置 0，视为成功 |
| shadow hermes：argv[0] 路径不存在但进程存活 | 旧版检查 `-x $argv0` 失败 | 改用 `ps -p $pid` 判断进程存活 |
| 哈希链验证期望 4 代全 MATCH | 磁盘仅剩 1 代（前几代已被 GC 清理） | 仅遍历现存 `inputs/.project-root` 的 install，验证这些即可 |
| Z>0 直接判失败 | 活链前几代 install state 已被回收，属正常 | Z>0 仅 ⚠️ 告警，不计入 OVERALL 失败 |
| 半夜推送打扰用户 | 04:00 任务直接推送 | 拆分为 04:00 执行 + 07:00 推送两个 cron，JSON 交接 |
| 微信推送失败（iLink 限流） | 单次推送即失败 | 8 次重试/25s 间隔，失败保留 JSON 供下次重试 |
| `pm gc` 删除 install 后 no-agent Python cron 任务报 interpreter missing | `dependency environment interpreter is missing: .../venv/bin/python` | `hermes cron edit <job_id> --interpreter /usr/bin/python3`，用 `hermes cron list` 审计所有 no-agent Python 任务的 `Python:` 字段（见 cron-job-patterns Failure Mode #33） |

---

## 定时任务注册

```bash
# 执行任务（04:00）
hermes cron create \
  --name "Hermes 月度 PM GC 维护" \
  --deliver "weixin:o9cq80ylG83jweCSITObdlwWhugI@im.wechat" \
  --script "hermes-monthly-pm-gc.sh" \
  --no-agent \
  --timezone "Asia/Shanghai" \
  "0 4 1 * *"

# 推送任务（07:00）
hermes cron create \
  --name "Hermes 月度 PM GC 结果推送" \
  --deliver "weixin:o9cq80ylG83jweCSITObdlwWhugI@im.wechat" \
  --script "hermes-monthly-pm-gc-push.sh" \
  --no-agent \
  --timezone "Asia/Shanghai" \
  "0 7 1 * *"
```

---

## 关键文件清单

| 文件 | 用途 |
|------|------|
| `~/.hermes/scripts/hermes-monthly-pm-gc.sh` | 04:00 执行主维护脚本（GC+巡检+复核→写 JSON） |
| `~/.hermes/scripts/hermes-monthly-pm-gc-push.sh` | 07:00 读取 JSON 推送微信 |
| `~/.hermes/cache/pm-gc-result-YYYYMM.json` | 两脚本间数据交接文件 |
| `~/.hermes/logs/hermes-monthly-pm-gc.log` | 执行日志 |

---

## 红线文档要求（不可违背）

1. **只清层 ②③④**：generations、PM runtime generations、store 下载缓存，**严禁动层 ① install 派生链**
2. **首选 `hermes pm gc`**（官方 GC，源码自动保护活链）
3. **空壳清理必须用 `/usr/bin/trash`（废纸篓）**，每批 ≤5 项，预留 7 天观察期，先算 `live_keys` 再判
4. **state.db WAL/vacuum 不在清单范围内，属于层 ① 关联，严禁动**
5. **删除链上任意一代会断掉 `.project-root` 解析链，直接导致网关启动失败**
6. **四步强制复核**：重读 gateway.pid → 重跑哈希链验证 → 四平台测试消息 → 检查 error.log 无新增适配器失败
7. **任何异常先报告，不自行修复**

---

## 版本记录

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-11-20 | 首次落地：月度 PM GC 双任务分离、SIGPIPE 141 处理、shadow hermes 进程存活判定、哈希链仅验证现存 install、Z>0 仅告警、JSON 交接、07:00 推送