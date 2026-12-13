---
metadata:
  hermes:
    tags: [hermes, upgrade, selfcheck, doctor, fallback, cron]
    related_skills: [devops/hermes-maintenance, test-then-report]
---

# 升级前/后自检三件套（只读，30 秒跑完）

> 配合 SKILL.md §3.0 使用。所有命令均为只读，无副作用，可在 gateway 在线时安全执行。

## When to Use

- 每次 `hermes update` 前后（升级简报数据源）
- 升级/重启后验证 gateway 真实状态
- doctor 报 ✗ 需要判真伪时
- PM GC 之后例行检查

## 命令清单

```bash
# ① 这次升级会打断谁（只读预演）
hermes update --plan
# 输出三行有用信息：安装方式 / 版本 commit / 要重启的服务（个数+PID+重启方式）
# 安装方式 "unknown" = 脚本装非 git 装，"检查更新"类功能不可用，属正常

# ② 退路有没有（必须加 --live 才真发请求）
hermes fallback list          # 看链条结构和节点数
hermes fallback check --live  # 逐节点真发 1 个请求，返回 latency + ready
# ⚠️ 默认 check 是静态（只验 config+auth），rc=0 ≠ 链是活的

# ③ 跑着的服务是真在干还是假在跑（先落文件再 grep）
hermes doctor > /tmp/doctor.txt 2>&1
grep -cE '✗|⚠' /tmp/doctor.txt    # 要 grep 的失败项，不是数 ✓
grep -c 'no .env' /tmp/doctor.txt  # 空壳（运行但无凭据）计数，0 为健康

# ④ 定时任务还活着吗（含 GC 交叉坑）
hermes cron list | grep -E 'Last failure|interpreter is missing'
# "recovered since" = 自愈过但没写最终结果，失败记录本身要读
```

## 数字怎么读（对照表）

| 输出 | 实际含义 | 不该怎么做 |
|------|---------|------------|
| `fallback check` rc=0 + "ready (static)" | 只验了 config+auth，没发请求 | 不加 --live 就宣称链健康 |
| `hermes doctor` 打了 N 个 ✓ | 进程活着，**不等于能干活** | 数 ✓ 当健康信号 |
| doctor 报 ✗ "No credentials for provider X" | 可能是误报（见下） | 直接判 provider 坏 |
| `cron list` "recovered since" | 自愈过的那次没写最终结果 | 当无事故忽略 |

## doctor ✗ 误报判定流程

1. 看到 `✗ No credentials found for provider 'X'`
2. 看 config.yaml 里 providers.X.api_key 字段
3. 若值为 `${ENV_VAR_NAME}` 开头 → 间接引用 env 变量
4. 在 hermes env 文件里确认该 env 变量存在（只 grep 变量名，值打码不展示）
5. 变量存在 → 判**误报**（doctor 静态检查不解析 ${} 引用），记录到本技能
6. 变量不存在 → 真故障，走正常排障

**已知误报案例**：nvidia provider（key 变量 HERMES_NVIDIA_KEY，config.yaml 用 `${HERMES_NVIDIA_KEY}` 间接引用，2026-11-24 用户确认）。

## GC × cron 交叉坑

`hermes pm gc` 清理旧 install generation 后：
- 若某 cron no-agent 任务的 runtime 解释器 pin 到被 GC 的 venv → 报 `"dependency environment interpreter is missing"`
- 该任务自愈后**不写最终结果**（"recovered since"）
- 检测：`hermes cron list | grep 'interpreter is missing'`
- 修复：重 pin 该任务到现存 venv（改 job 的 python 路径配置）
- **例行**：每次 PM GC 后必跑此 grep，命中即修

## live 探测替代方案（避免审批阻塞）

| 用途 | 首选 | 原因 |
|------|------|------|
| 验 fallback 链真活 | `hermes fallback check --live` | 无审批，直接发请求 |
| 验主模型（global default） | 同上，看链条首节点 latency | 主模型在链条内 |
| 快速单模型探测 | 同上，grep 目标模型行 | 无需 chat -Q 审批 |
| 金标准（用户指定 provider） | `hermes chat -Q` | 会触发高危审批，仅在用户明确授权时用 |