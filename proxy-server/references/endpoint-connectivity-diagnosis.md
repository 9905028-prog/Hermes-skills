# 端点连通性诊断 + 路由决策（直连 / 代理 / VPS 中转）

Use when a provider/model endpoint (LLM API：agnes、openrouter 等) 慢、超时、时断时通，需判定 (a) 故障属 网络层 / 限流 / 凭证 哪一层，(b) 流量该走 直连 / Clash 代理 / VPS 中转。结论交给 clash-verge-rev-client.md 与 fallback-trojan.md 执行。分层判定靠 agent.log 的 error_type + 无凭证计时探测，不重发带凭证请求。

## Step 1 — agent.log 取证（定层 + 持续 vs 偶发）
```bash
 grep "API call failed" ~/.hermes/logs/agent.log | grep -i <provider> \
   | grep -oE "^[0-9-]+ [0-9:]+|error_type=[A-Za-z]+" | paste - - | tail -30
 grep -c "API call #[0-9]*: model=<model>" ~/.hermes/logs/agent.log            # 成功总量
 grep "API call failed" ~/.hermes/logs/agent.log | grep -c -i <provider>       # 失败总量
```
分层（无需再发带凭证请求）：`APITimeoutError`/`APIConnectionError` = 网络层；`RateLimitError` = 限流（看额度）；`401/403` = 凭证（去 provider 控制台看状态，别折腾网络）。失败率高且跨多天 = 持续；集中在个别时刻 = 偶发抖动。

## Step 2 — 直连 无凭证计时（网络层实测）
各打 3 次看稳定性而非单次；结果丢弃到 /dev/null，只看计时。code=404 也代表 TCP+TLS 通了、服务端活着，比 000/超时 好。
```bash
 curl -o /dev/null -s --noproxy '*' -w "code=%{http_code} connect=%{time_connect}s total=%{time_total}s\n" --max-time 15 "<provider base_url>"
```
再对比走本机 Clash 混合端口的结果（端口/节点见 clash-verge-rev-client.md）。判读：`.cn` 域名（如 api.agnes-ai.cn）直连 ~5ms 即通，**不需代理**；`.ai`/海外域名（如 openrouter.ai）被墙，直连时通时断，**且现役节点未必对它最快**——节点多按 YouTube/Cloudflare 调优，须对目标端点单独实测。

### Step 2b — Clash TUN 自动路由模式下的“假直连”陷阱（2026-11-22 固化）
**当 TUN 配置 `auto-route: true` + `dns-hijack: ["any:53"]` 时，本机不存在真正的直连**：
- 所有域名解析返回 fake-IP（`198.18.0.x`），`dig @8.8.8.8 openrouter.ai` 也返回 fake-IP（TUN 劫持 UDP 53）。
- 路由表被 TUN 接管：`default` 走物理网卡，但 `1/0/2/7/.../128/1` 全走 `utun4`（198.18.0.1）。**DIRECT 组在 TUN 下 = 走系统路由表 = 经 utun4**，而非真实物理直连。
- Clash 规则把 `openrouter.ai` 送 `🎯 全球直连`，该组仅含 `DIRECT` → 流量经 utun4 → 出口路径不可控 → TLS Client Hello 发出 5s 无 Server Hello → `SSL_ERROR_SYSCALL`。
- **验证方法**：`curl --resolve 'openrouter.ai:443:104.18.32.48' https://openrouter.ai` 绕过 DNS 直连真实 IP，**仍失败** = 问题在路由层而非 DNS。
- **对照**：同一 TUN 下 `github.com`/`httpbin.org` 走 `🚀 节点选择`（有代理节点）= 通。**结论：TUN auto-route 下 "直连" 是伪命题，需显式送有代理节点的组（如 `🚀 节点选择` 或 `OpenRouter-VPS`）。**

## Step 3 — VPS 中转延迟基准（3 段法）
评估"走 VPS 出口"比直连加多少延迟、省多少超时：
1. **Mac→VPS 单跳 RTT**：`ping -c 4 <vps_ip>` 取 round-trip avg（海外 VPS 常 300-400ms）。
2. **VPS→端点 裸延迟**（VPS 走干净国际出口，无凭证计时）：
```bash
ssh -o BatchMode=yes -o ConnectTimeout=8 <vps-alias> 'U=<url>; for i in 1 2 3 4; do curl -o /dev/null -s -w "code=%{http_code} total=%{time_total}s\n" --max-time 15 "$U"; sleep 1; done' 2>/dev/null
```
3. **折算**：走 VPS 中转一个请求的网络部分 ≈ Mac→VPS 单程(~RTT/2) + VPS→端点(往返) + 隧道开销。对比 Step 2 直连的 total/超时率，判断"加几十~几百 ms 固定延迟换稳定+消除长尾超时"是否划算（通常划算）。VPS 可互备（主 + 备 双出口）。

## Step 4 — 完整诊断流程（Clash TUN 环境下端点不通排查）
当 Step 2 直连与代理均失败（HTTP 000 / TLS 握手超时），按以下顺序定界：**先证 VPS 出口清白，再证本地路由/规则**
1. **确认 TUN 状态与路由**：`ifconfig utun4`（应 UP/RUNNING），`netstat -rn | grep utun4`（应有 1/2/4/8/16/32/64/128 段全走 utun4）。
2. **确认 DNS 劫持**：`dig @8.8.8.8 <domain> +short` 返回 `198.18.0.x` = fake-IP 劫持生效；`dig @114.114.114.114` 同 = 全 DNS 被劫持。
3. **查 Clash 规则路由**：`curl -s --unix-socket <sock> http://localhost/rules` 找目标域名命中的规则与目标组。
4. **查目标组成员**：`curl -s --unix-socket <sock> http://localhost/proxies/<URL编码组名>` 看 `all` 列表——**若仅含 DIRECT，在 auto-route 下无法真直连**。
5. **真实 IP 绕测**：`curl --resolve '<domain>:443:<真实IP>' https://<domain>`（真实 IP 可从 VPS `dig +short <domain> A` 获）。仍失败 = 路由层问题，非 DNS。
6. **VPS 直连验证**：`ssh <vps> "curl -v --max-time 10 https://<domain>"` 返回 200 + TLS 握手成功 = VPS 出口清白，问题在本地链路。
7. **修正**：把规则目标组改为含代理节点的组（`🚀 节点选择` 或 `OpenRouter-VPS`），或增强片段注入 VPS 节点组 + 规则（见 clash-verge-rev-client.md「外科式注入」）。

## 路由决策表
| 信号 | 结论 |
|------|------|
| 直连快且稳（.cn） | 直连即可，别套代理 |
| 直连被墙/不稳，现役代理节点也差，VPS 出口 0.2s 级稳定 | 走 VPS 中转（Clash 加 VPS 出口节点，或 SSH 隧道）|
| 200 但慢 | 上游 / free tier 本身慢，非网络；换更强节点或接受 |
| 401/403 | 凭证问题，去控制台，别折腾网络 |
| 仅 RateLimitError | 限流，看额度，非网络 |
| TUN auto-route 下 DIRECT 组全死、VPS 出口通 | 修规则送有代理节点的组、或注入 VPS 组 |

## Pitfalls
- **provider 变量不在家目录 `~/.env`（常不存在）；认准 config.yaml `providers:` 引用的 env 文件（Hermes 主配置目录下）**，否则会误判"未配置"。
- **VPS 用 SSH 别名连，别裸 `user@ip`**（per-host 专用身份，裸 IP 走默认身份会 publickey 拒绝）。
- **macOS `ping` 对 unicast 拒绝 `-T`（大写）**（报 `-I,-L,-T flags cannot be used with unicast`）。用 `ping -c N <ip>` 再 grep round-trip；取不到时退回 SSH 建连耗时估算 RTT。
- **代理 vs 直连对比必须 `--noproxy '*'` 强制直连**，否则系统代理污染基线、对比失真。
- **现役 Clash 节点对某端点慢 ≠ 代理方案差**：节点按 YouTube/Cloudflare 调的，换目标端点须重新实测；根治就走 VPS 出口。
- **VPS 中转未必比直连快（实测修正「通常划算」）**：VPS→端点 0.2s + Mac→VPS `nc` 建连通 + ping ~370ms，**不代表** Mac→VPS→端点走 trojan 会快——实测 openrouter 经 VPS 出口仍 **20s 超时**（对照直连 4-6s）。三段各自快是假信号：跨墙 **trojan 数据流**（TLS over GFW）被干扰到 10-20s，尽管 TCP 握手通、VPS 侧干净。**判 VPS 中转是否划算，必须实测「Mac→VPS→端点」全链路**（经真实代理端口 `curl -x <mixed-port> <端点>` 计时），不能靠分段值相加；全链路慢且不优于直连时，直连/换节点才是正解，别默认「VPS 中转更优」。
- **TUN auto-route + dns-hijack 下不存在真直连**：`auto-route: true` + `dns-hijack: ["any:53"]` 时，`DIRECT` 组 = 走系统路由表 = 经 utun4，**所有流量（含 DIRECT）均经 TUN 隧道**；fake-IP 解析 + TUN 路由劫持 = 无法用 `--noproxy '*'` 绕过。诊断时必须先看 `netstat -rn` 确认路由表被 TUN 接管程度，再看 Clash 规则把目标送哪个组。**"直连 2 次 → 代理 2 次 → fallback" 策略在 TUN 开启时不可行**，因为第一步"直连"实际上仍走 TUN。**可行替代**：显式配置 SSH 隧道直达 VPS（绕过 Clash），或修 Clash 规则送含代理节点的组。**判直连是否真直连的唯一标准**：`curl --noproxy '*' --resolve 'domain:443:<真实IP>'` 能否在 5s 内完成 TLS 握手。**
