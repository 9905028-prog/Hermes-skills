# 探活状态机与决策表

## 状态转移

| 观察结果 | 状态 | 计数动作 | 告警 |
|---|---|---|---|
| SSH 成功 + status.json 干净 | ok | 两计数清零 | 若 last_alert 非空 → 输出一行恢复 |
| SSH 成功 + issues（xray/port/egress/stale） | degraded | degraded+1，down 清零 | degraded==3 告警 |
| SSH 全败 + TCP 可达 | degraded（machine-up-ssh-fail） | 同上 | degraded==3 告警 |
| SSH 全败 + TCP 不可达 | down | down+1，degraded 清零 | down==2 告警 |

## 阈值依据（15min 轮次）

- DOWN=2 轮（30min）：单轮误报滤掉；真掉线 30min 内必须报，够快。
- DEGRADED=3 轮（45min）：SSH 层瞬断（Mac 深睡唤醒、运营商 NAT 表超时）通常 45min 内自愈；密钥真坏则 45min 后告警，可接受。
- 只在 `== 阈值` 那轮告警：持续故障不重复刷屏（与原设计一致）。

## detail 分类 → 处置

- `UNREACHABLE`：真掉线或本地网络/Mac 问题。先查 Mac 侧网络与唤醒状态，再查 VPS 控制台。
- `machine-up-ssh-fail`：机器活着 SSH 层坏。查密钥、sshd、安全组；别把机器当掉线处置。
- `svc:status-stale`：SSH 通但 VPS 侧 status.json 过期——VPS 本机生成器 cron 挂了；SSH 进 VPS 查其 cron/脚本，机器本身是活的，不当掉线报。
- `svc:xray=/port-closed/no-egress`：服务层问题 → proxy-server 技能。

## 单轮内重试语义

SSH 3 次尝试（间隔 3s）覆盖瞬断；只有 3 次全败才走 TCP 兜底判定。RC≠0 不重试立即判死是旧版误报根因，禁止回退。
