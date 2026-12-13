# 离线维护窗口与 doctor 哨兵

何时读：用户说「安排 doctor --fix」/「下次重启把 doctor 修一下」/维护窗口推送失败 / doctor rc=1 到底要不要管。

## 通道选择（必须先于任何重启动作）

看哨兵文件存在性，不看用户措辞：

```bash
ls ~/.hermes/DOCTOR_FIX_PENDING
```

- **存在** → 走维护通道：`/bin/launchctl load ~/Library/LaunchAgents/ai.hermes.oneshot-maintenance.plist`（停网关 → 离线维护 → 重启 → 推送，并消费哨兵）。
- **不存在** → 普通重启走 `ai.hermes.oneshot-restart.plist` 即可。

⚠️ 走错通道 = 哨兵永不消费，`hermes doctor` 永远只诊断不修复。判断依据是文件存在性，不是用户措辞。

## 为什么 doctor 必须离线跑

`hermes doctor`、`doctor --fix`、`sessions optimize-storage` 都会打开或轮转 state.db 的 WAL 世代；网关在线时被 state-db-writer-guard 拦，拦一次就整轮白跑。

维护脚本的安全门：**先确认 `pgrep -f "gateway run"` 为空（`GWDOWN=1`）才允许执行这些步骤**，否则跳过全部维护步骤、直接进重启段。宁可跳过维护，也不能污染活网关持有的 WAL inode。

## doctor 与 doctor --fix 的差别

- 裸 `hermes doctor` = 只诊断、打印建议清单。**退出码 1 属正常**（有未通过项即 rc=1，不等于故障）。
- `hermes doctor --fix` = 诊断并尝试自动修复（config seeder、launcher 修复等），耗时明显更长。用一次性哨兵消费后删除，避免以后每次维护窗口都拖长。

## doctor rc=1 的分类裁决表

| doctor 提示 | 处理 | 原因 |
|---|---|---|
| 插件被升级关掉（如 holographic） | 先 `hermes plugins list` 看状态 | 常已自愈为 enabled，不必专门重启去修 |
| 缺 API key（Firecrawl / Browserbase 等） | 只启用该后端时才 `hermes setup` | 没在用的后端不用管 |
| Repair or reinstall the launcher | 交给下次维护窗口 | 模板化措辞，网关在线时无法真跑 doctor 判定 |
| Check network connectivity | 忽略 | 联网正常时就是模板建议 |

## 哨兵机制的标准写法

一次性哨兵在维护脚本里的分支 + 消费自删：

```bash
DFLAG="$HOME/.hermes/DOCTOR_FIX_PENDING"
DOCTOR_MODE="(只诊断)"
# …在离线维护段内…
if [ -f "$DFLAG" ]; then
  DOCTOR_MODE="--fix"
  step "doctor --fix (一次性哨兵)" 420 "$HERMES" doctor --fix || RC_DOCTOR=$?
  rm -f "$DFLAG"
else
  step "doctor" 180 "$HERMES" doctor || RC_DOCTOR=$?
fi
```

哨兵文件本身写清：作用、触发命令、撤销命令（`rm ~/.hermes/DOCTOR_FIX_PENDING`）。这样未来会话能自解释，不用回翻记忆。

## 维护窗口的推送必须送达，否则等于没交付

经典故障：脚本等 weixin `Connected` 时间戳的**上限太短**（15s），而微信通道重连常在 30–60s 后才完成 → 推送抢跑、重试几次仍全失败（日志见 `push OK=0`）。

修法：加大等待上限（45s）+ 加重试次数（8 次 / 25s），**不是删掉推送**。

判据：维护日志尾部出现 `push OK=1` 且能看到 `weixin reconnected at HH:MM:SS`；只有 `push OK=0` 说明用户根本没收到结果，本次维护无从验证。

## 改维护脚本的纪律

1. 改前先备份：`cp gw-oneshot-maintenance.sh gw-oneshot-maintenance.sh.bak-$(date +%Y%m%d_%H%M%S)`。
2. 改后 `bash -n` 过语法；再用**分支干跑**验证决策点（如 `[ -f "$DFLAG" ] && echo "判定=--fix"`），不要为验证而真触发一次维护窗口。
3. 脚本必须 bash 3.2 兼容（macOS 自带 bash），别用关联数组 / `mapfile` 等 bash 4+ 语法。
4. 维护窗口是高危路径（kill -9 网关 + launchd bootout），任何改动都要保证**重启段无条件执行**——维护步骤全 best-effort，失败不得阻塞重启。
5. 改完脚本必须告知用户：下次重启必须走维护通道才会消费哨兵，否则永远不生效。