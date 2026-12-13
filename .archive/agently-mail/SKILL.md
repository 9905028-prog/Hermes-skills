---
name: agently-mail
description: "Agently Mail 登录恢复与邮箱找回。Triggers: agent邮箱, agently-cli"
version: "1.2.0"
category: productivity
tags: [agently, mail, tencent, cli]
---

# Agently Mail 接入与登录恢复

腾讯 QQ 邮箱团队的 Agent 专属邮箱服务（agent.qq.com，如 xxx@agent.qq.com）：一个 Agent 一个隔离邮箱，邮箱本体存在腾讯服务端——**本地清掉 CLI/token 不会丢邮箱本身**，找回 = 重装 CLI + 重新扫码授权。Hermes 在官方适配名单内。

## 🔴 扫码前的铁律（防死码循环）

**绝不在用户扫码间隙重开 `auth login`。** 每重开一次就签发一个新 device code 并作废上一个——用户扫的往往是被你作废的旧码，表现为"扫了还是 expired"、循环全白费。正确姿势：一个 login 进程（或 curl 轮询）保持存活，让用户扫那个**当前**码，扫完自动收尾。用户回报"扫过了/失效了"时，第一反应先 `auth status` 确认仍 not_logged_in，再判断用户扫的是不是**最新**那个码，而不是立刻发新链接。

## 恢复流程（按序执行）

0. 诊断基线：`agently-cli auth status`（返回 `logged_in: true/false`，不碰网络）——先确认确实是未登录再走恢复，避免把"已登录但限流"误判成要重扫码。
1. 检查 CLI：`which agently-cli`；没有则装（国内镜像）：
   ```bash
   npm install -g @tencent-qqmail/agently-cli --registry=https://registry.npmmirror.com
   ```
   命令入口是 `agently-cli`（不是 agently-mail）；子包含平台二进制（darwin-arm64 等），安装慢属正常。
2. 试免登录恢复：`agently-cli auth refresh` → 再 `agently-cli +me`。成功即结束。
3. 失败（"authorization required"）= 本地无 token → 走扫码：
   - `agently-cli auth login` 输出 device-code 授权链接（`agent.qq.com/page/oauth?oauth_type=device&user_code=…`），**device code 有效期约 600 秒（10 分钟）**，超时后 login 进程自己退出并报 "authorization expired"
   - 用户手机打开链接微信扫码并**点"确认授权"**选目标邮箱——扫码只是第一步，服务端收到的是"确认授权"动作；只扫码不点确认，code 到期同样作废
   - 登录进程持续轮询服务端；授权成功后进程自动退出，token 写入 macOS keychain（keychain 里未必查得到独立条目，属正常；`+me` 能通即成功）
4. 验证：裸跑 `agently-cli +me`（不带任何环境变量）返回账号 → `auth status` 显示 `logged_in: true` → `message +list` 通读一封。裸跑能通 = token 确实在 keychain（service=`agently-cli/agents/hermes`），之后所有调用都不用注入 token。
5. 写操作（send/reply）两阶段：第一次返回 `confirmation_required` + `confirmation_token`，核对摘要（from/to/subject）后带 `--confirmation-token <ctk_xxx>` 重跑同一命令，返回 `queued: true` 即投递入队成功。注意 `message +search` 只查收件箱、查不到发件箱，别用它验证刚发出的信。

## 🔑 curl device flow（进程兜底路径，token 兑换已验证）

`auth login` 交互式流程首选；仅当需要免进程签发新鲜 code 时用 curl 直连（`auth login --verbose` 也能看 poll 时序）：

```bash
# ① 签发 600s code（注意：device_code 不在响应顶层，藏在 poll_url 的 query 里）
R=$(curl -s -A "agently-cli/…" "https://auth.agent.qq.com/oauth/device?func=1")
# browser_url=给用户扫的链接；func=2&device_code=… 轮询，授权后返回 token JSON
```

curl 路径拿到的 token **不会自动进 keychain**——须落盘 `~/.agently-cli/creds/access-token.json` 后每次调用注入 `AGENTLY_ACCESS_TOKEN=*** 能免注入的只有官方 `auth login` 成功后的 keychain 写入。

## 🔴 解析 CLI 输出

`agently-cli` 会在 JSON 之后向 stderr 追加 `tip:` 行（如 `tip: agently-cli message +read --id …`）。解析 stdout 前必须丢 stderr（`> out.json 2>/dev/null`）或剥掉 tip 行——`2>&1` 合并流会让 `json.loads` 报 `Extra data`（那不是截断，是流混）。

## 🔴 失败模式

| 场景 | 信号 | 处理 |
|------|------|------|
| device code 过期 | login 日志 "authorization expired" | 重新跑 `auth login` 生成新链接。**用户扫码前不要把旧 login 进程杀掉重开——杀掉后旧 code 作废，用户扫的是死码，循环往复全白费。正确姿势：一个 login 进程保持存活轮询，用户扫完自动退出** |
| 连续 2 次 code 过期（用户说已扫码/已授权） | 每次都是 600s 后 expired | **停止重发新链接**——再发只是换个死码。先 `auth status` 确认 still not_logged_in，再向用户确认两件事：①手机页面是否真的打开了那个**当前**链接（旧链接扫了等于没扫）②扫码后是否点了"确认授权"。都确认过仍过期，改用 `auth login --verbose`（打印 poll 时序日志）再试一轮定位轮询是否卡住；仍失败就收口为"登录态需用户方便时手动扫一次"，不再空转循环 |
| 多轮扫码全 expire，且每轮 agent 都重开了 login 进程 | 每轮 ~600s 后 expired，用户坚持已扫 | **根因是 agent 在用户扫码间隙杀/重开了 `auth login`**，作废了用户刚扫的码。修法见上方"扫码前的铁律"：保持单一轮询端不重开。想彻底摆脱"login 进程必须存活"约束，可改用 curl 直接驱动 device flow（见下），签发方不随进程死而复生 |
| 想拿一个保证新鲜有效的授权链接 / 怀疑 CLI 进程是瓶颈 | login 进程已退、或想免进程 | device-flow 端点可 curl 直接调（不经 `auth login`）：`GET https://auth.agent.qq.com/oauth/device?func=1` 签发一个新 600s code（响应顶层字段为 `scan_url/poll_url/browser_url/input_code/expires_in`，**device_code 藏在 poll_url 的 query 里，不在顶层**），`?func=2&device_code=…` 为轮询端点，授权后返回 token JSON（含 access_token + refresh_token）。token 兑换端点已实测；落盘 + `AGENTLY_ACCESS_TOKEN` 注入见上节 curl device flow |
| 用户反馈"链接失效" | 旧 code 已过期 | 重新签发 func=1 新 code 给用户（curl 路径下无需 pkill 任何进程）；若走 `auth login` 路径则先 pkill 旧进程再重开，并明确告知旧链接作废 |
| 扫码后页面报"登录链接已经使用" | device code 一次性：前次失败轮询已消耗或重复扫码 | 别在死码上重试，直接重新签发 |
| 找邮箱痕迹 | 搜不到配置 | 邮箱在服务端；本机痕迹只有 `~/.agently-cli/` 与 keychain token。`.env` 里 EMAIL_* 全注释、config 无 email 段都属正常 |
| 技能清理后残留空壳目录 | `~/.hermes/skills/email/` 只剩 DESCRIPTION.md | 那是被删技能的空壳，不是配置 |

## 常用命令

- `auth status`（本地登录态诊断，不发网络请求）/ `auth login [--verbose]`（--verbose 打印 poll 时序日志）/ `auth refresh` / `auth logout`
- device-flow 端点（curl 直调，`-A "agently-cli/…"`）：`GET auth.agent.qq.com/oauth/device?func=1`（签发，device_code 在 poll_url query 内）/ `?func=2&device_code=…`（轮询拿 token JSON）；token 落盘 `~/.agently-cli/creds/access-token.json` 经 `AGENTLY_ACCESS_TOKEN` 注入（官方 `auth login` 成功则直接写 keychain，service=`agently-cli/agents/hermes`，裸跑即可）
- `+me`（当前账号）/ `message +list / +read --id / +search --q（仅收件箱）/ +watch`
- `message +send / +reply --id … --body …`（写操作两阶段：先返回 confirmation_token，核对摘要后带 `--confirmation-token` 重跑；`queued: true` = 入队成功）
- 解析任何 CLI JSON 输出：先 `> out.json 2>/dev/null` 丢 stderr（CLI 会追加 `tip:` 行，合并流会让 json.loads 报 Extra data）
- `attachment +upload / +download`

## 注意

- 内测限流（如每日 50 封）；具体限额以服务页为准。
- 登录态被清掉的常见诱因：技能库清理/重装误删凭证；Hermes 升级不影响邮箱本体。

## ⏳ Token 过期与重扫（自动化边界，v1.2.0）

- access_token 短时效，refresh_token 更长（具体时长未验证，勿在报告中写死数字）。CLI 两者都存 keychain，并在**下次 API 调用时透明自动续期**（二进制含 auto_refresh/refresh_token 处理逻辑；"过期→自动刷新→继续可用"闭环未端到端观察过，属设计行为而非已验证事实——首次遇到 "authorization required" 时先跑 `auth refresh` 区分可刷新与真失效）。
- 只有 4 种触发需要重扫码：① refresh_token 自身过期 ② `auth logout`/服务端吊销 ③ keychain 条目被删（技能清理/重装） ④ 换机/换 workspace。重认证在设计上只能微信扫码（device flow 无密码通道），**"重扫"本身无法自动化，能自动化的只有"检测+提醒"**：每日 cron 跑 `agently-cli +me`（走网络），`ok:true` = 健康（含自动续期成功）；`authorization required` = 立即 curl func=1 取新链接并推送微信提醒用户扫一次（约 1 分钟），避免邮箱静默失效。
- 向用户报状态时区分三种情形：a) access 过期但自动续期成功（正常，无需动作）b) 需手动重扫（给链接）c) 凭证被删/吊销（重扫并排查谁清的）。
- keychain 条目查法：`security dump-keychain | grep -iE "agently"`，正常应见 service=`agently-cli/agents/hermes`（与 `com.tencent.ima.account` 各管各的，不冲突）。沙箱/受限会话内 `dump-keychain` 全量导出可能挂起（60s 跑不完）——改用 `security find-generic-password -s agently-cli/agents/hermes` 精确查单条目，秒回；仍失败则以 `agently-cli +me` 实际可用性为准。
