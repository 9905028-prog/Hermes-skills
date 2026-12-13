# 取代码通道：GitHub 直连与镜像全死时

适用场景：`git ls-remote https://github.com/NousResearch/hermes-agent.git HEAD` 超时 / 502 / 过慢，且国内镜像同期失效（GitHub 直连 outage 常连带镜像 502）。Hermes 此时报 `✗ GitHub appears to be having an outage`。

## 通道优先级（本机实测）

| 通道 | 状态 | 说明 |
|---|---|---|
| VPS 跳板（本机 remote2） | ✅ 稳定 | VPS 直连 GitHub 正常，本地经 SSH fetch |
| GitHub 直连 | 不稳定 | outage 期间 fetch 直接失败 |
| ghproxy.net（本机 origin/upstream 指向） | 不稳定 | 502，或 `Operation too slow. Less than 1000 bytes/sec` |
| gh-proxy.com / mirror.ghproxy.com / ghfast.top | 不可用 | DNS 死，或 `git ls-remote` 无可用 ref |

先并行探测再动手改 remote：探测全灭就不该停服务，直接中止并如实上报（与 SKILL.md「第 0 步安全中止」同理）。

慢速通道要让它**快速失败**而不是干等：

```bash
git -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=30 ls-remote <url> HEAD
```

## VPS 跳板配方

前提：VPS 上有一份 origin 直指 GitHub 的 clone（本机现成：remote2 `~/gitbridges/hermes-agent`）。

```bash
# 1) VPS 侧刷新到 GitHub 最新
ssh remote2 'cd ~/gitbridges/hermes-agent && \
  git fetch -q origin +refs/heads/main:refs/remotes/origin/main && \
  git reset -q --hard origin/main && git rev-parse main'

# 2) 本地验证通路
git fetch ssh://remote2/home/opc/gitbridges/hermes-agent main:refs/remotes/vps/main

# 3) 临时切 remote，让 hermes update 走 VPS
#    upstream 与 origin 都要切：update 对 main 优先取 upstream，失败才回退 origin
git remote set-url origin   ssh://remote2/home/opc/gitbridges/hermes-agent
git remote set-url upstream ssh://remote2/home/opc/gitbridges/hermes-agent
```

升级后必须还原 remote，否则下次直连恢复后仍绕道 VPS。还原步骤要放在 update 退出码判断**之前**——update 失败也会走还原。

## 坑

- **裸 `git fetch origin main` 不会更新 `origin/main`**：它只写 FETCH_HEAD，随后 `git reset --hard origin/main` 后 HEAD 仍是旧值，会误判成「跳板刷新失败」或「本地已是最新」。必须显式 refspec `+refs/heads/main:refs/remotes/origin/main`；`+` 允许非快进，depth-1 clone 换尖时是必需的。Hermes 自己的 updater 在 `_fetch` 里就按 `tracking_refspec()` 拼这条，可对照实现。
- **SSH 必须走 `~/.ssh/config` 别名**（本机 remote1 / remote2）：直接 `opc@<IP>` 报 `Permission denied (publickey,…)`，因为 IdentityFile 只在别名下配置。
- **ssh 输出管道重定向**：`ssh … >>$LOG 2>&1 | grep MARK` 会让 grep 只看 stderr（stdout 已被送进日志文件），永远匹配失败、把成功判成失败。改成 `{ ssh …; } >>$LOG 2>&1 | grep MARK`。
- **remote 里残留的临时 remote**（如上面第 2 步的 `vps`）用完删掉，否则下次 `git remote -v` 混淆。
- macOS 无 `timeout` 命令；要限时就靠上面的 `http.lowSpeedLimit`，或后台跑 + 主动查状态。
- partial clone（`blob:none`）不需要额外处理：commit/tree 对象完整，`git log OLD..NEW` 与简报生成都能用；blob 按需取，不影响 merge。

## 验证状态

已实测通过：VPS 刷至上游最新、本地经 SSH fetch 成功、`hermes update` 经 SSH remote 报出 `Found N new commit(s)` 并进入 Pulling 阶段。

**尚未走完**：依赖重装与服务重启的完整收尾。升级在排水自锁处停下（见 SKILL.md「update 排水自锁」）。按这套通道升级前，先安排好排水自锁的处理（结束触发会话 / kill update / `--no-gateway-restart`），否则取到代码也装不上。
