# OpenRouter 连通性分层诊断

**场景**：openrouter 接口间歇失败/超时/慢。目的：判定是「网络层」还是「认证/配置」，并定位到具体一环。

## 诊断顺序（先网络后认证，每层留痕）

| 层 | 检查项 | 做法 | 通过标准 |
|----|--------|------|---------|
| 1 认证 | 凭据非空 | 确认 OpenRouter 两个凭据变量均已配置（变量名与检查方法见 SKILL.md 规则3/规则4、检查点设计表） | 两个凭据均非空 |
| 2 DNS/TUN | DNS 是否被劫持 | nslookup openrouter.ai | fake-ip 198.18.x.x = Clash TUN 劫持（正常）；真实公网 IP = 未劫持 |
| 3 连通 | 直连 + 代理各测 5 次 | 直连探测与经混合口代理（127.0.0.1:7897）各 5 次，--max-time 25，记录 http_code、time_appconnect、time_total | 记录 code + tls + total，观察间歇性 |
| 4 节点健康 | 节点→对照端点 | Clash 节点 delay 到 `https://www.gstatic.com/generate_204` | 稳定（2/2 成功）即节点健康 |
| 5 目标路径 | 节点→openrouter | Clash 节点 delay 到 `https://openrouter.ai/api/v1/models` | 与第4层对比判定 |
| 6 网关栈 | 网关 HTTP API 直测 | `curl -X POST http://127.0.0.1:8648/v1/chat/completions -H "Content-Type: application/json" -d '{"model":"openrouter/free","messages":[{"role":"user","content":"ping"}],"provider":"openrouter","max_tokens":5}'` | HTTP 200 + 非 `Unauthorized`（需网关在线） |
| 7 日志佐证 | agent.log 回溯 | `grep -i openrouter ~/.hermes/logs/agent.log \| tail -20` | 近期出现 chat 请求记录、无 `No API key found` |
| 8 金标准 | 真实 provider 栈 | hermes chat 金标准（见 SKILL.md 双关第2关） | exit 0（耗时 >50s 也是「通但劣化」） |

## 关键规则

1. **对照端点隔离根因**：同一批节点分别测目标端点与对照端点。对照稳 + 目标间歇超时 → 问题特定于目标路径（限流/拥塞或目标端自身），非节点死；对照也超时 → 节点池/订阅劣化。
2. **api.openrouter.ai 子域名不存在（NXDOMAIN），OpenRouter 官方 API 地址是主域名路径 `https://openrouter.ai/api/v1`，不要用 `api.` 子域名**：任何脚本/配置写成 `https://api.openrouter.ai/api/v1` 都会 DNS 解析失败（curl HTTP 000 / socket.gaierror errno 8），且**与 OpenRouter 服务端故障无关**——这是纯客户端地址错误。Hermes 的 config.yaml 里 `providers.openrouter.base_url` 用的是主域名，配置无恙；误判常发生在**测试脚本**（如 bench 脚本写死 `api.openrouter.ai`），诊断时先 `grep -rn api.openrouter.ai` 定位到底谁在用，不要据此下「根因是 api 子域名」结论。
   - **⚠️ fake-ip 下的伪装签名（本机实测踩坑）**：在 Clash TUN（DNS 劫持返回 198.18.x.x）环境里，对**不存在的** `api.openrouter.com`/`api.openrouter.ai` 发请求，表现不是 NXDOMAIN/socket 错误，而是 **curl code=000 + TLS handshake failure（`SSL routines:...sslv3 alert handshake failure`，exit 35，connect 很快）**——与「GFW 对真实 API 路径的 QoS 干扰」**视觉上几乎不可区分**。区别的唯一办法：**只测配置里的真实 base_url `https://openrouter.ai/api/v1`（带 `/api/v1` 路径，主域名），绝不测 `api.` 子域**；且先看 agent.log 的 `base_url=` 确认真实调用地址，再用它做 delay 扫描。**用错误 host 扫出「0/67 全挂」是无效结论**，会误报成整条链路被墙。
2. **Clash 控制口是 Unix socket，不是 9090/9097**：`/var/run/clash-verge-service/users/501/verge-mihomo.sock`。常见端口（9090/9097/9091/62789/9099）都不通。用 `curl --unix-socket $SOCK http://localhost/version` 验证，`http://localhost/configs` 读模式/端口。
3. **节点 delay 测试**：`curl --unix-socket $SOCK "http://localhost/proxies/<urlencoded节点名>/delay?url=<urlencoded目标>&timeout=8000"`。返回 `{"delay":N}`（ms）或 `{"message":"Timeout"}` / `{"message":"An error occurred in the delay test"}`（节点死）。节点名需 `urllib.parse.quote`。**组名常含空格**（如「🚀 节点选择」中 🚀 与 节点 之间有空格）——硬编码无空格的 `%F0%9F%9A%80%E8%8A%82%E7%82%B9%E9%80%89%E6%8B%A9` 会返回 `now: None` 造成「选择为空」误判；必须 `quote("🚀 节点选择")` 产出含 `%20` 的编码（`%F0%9F%9A%80%20...`）才读到真实 now 值。
4. **fake-ip 意味着必须走 TUN**：DNS 劫持后所有查询（含 @8.8.8.8 / @1.1.1.1）返回 `198.18.x.x`。直连 fake-ip 若不被 TUN（utunX）捕获则黑hole（conn=0 + 25s 超时）。用 `netstat -rn` 确认 198.18.0.0/16 是否 via 198.18.0.1 经 utunX。
5. **NO_PROXY=* 强制直连，且直连与代理最终汇聚到同一节点组**：gateway 环境有 `NO_PROXY=*`/`no_proxy=*`，HTTP 客户端绕过系统代理直连 → 走 TUN fake-ip 路径，非 7897 系统代理。**但直连与 7897 都按 Clash 规则路由到同一节点选择组**——节点组指向的节点到目标断连时，直连和代理会**同样失败**，此时「换代理测」不能隔离根因；必须用节点 delay 对照（第4-5层）定位到具体节点，再决定换节点还是判目标路径问题。
6. **金标准必须走真实栈**：exit 0 但耗时 >50s 是「通但严重劣化」，算成功不算失败——报告里要注明耗时。
7. **网关在线时第8层（金标准）被 state-db-writer-guard 拦截，改用第6-7层替代**——网关 HTTP API 直测（第6层）+ 日志回溯（第7层）+ 网关健康检查。网关 HTTP API 支持 `provider` 参数显式指定 OpenRouter，绕过 channel_overrides，是验证 OpenRouter 路由是否生效的最直接手段。
8. **认证层双 Key 核对**：config.yaml 里 `api_key: ${HERMES_OPENROUTER_KEY}`，provider 栈读 `OPENROUTER_API_KEY`。两者必须同值且非空。`.env` 缺其一或值不一致 → 网关 HTTP API 返回 401 Unauthorized。

## 判定表

| 证据组合 | 结论 |
|---------|------|
| 节点→对照稳 + 节点→openrouter 间歇超时 | 网络层：openrouter 路径限流/拥塞，或 openrouter 端自身问题 |
| 节点→对照也超时 | 网络层：节点池/订阅劣化（配合扫描节点存活率佐证） |
| 认证空 + 金标准报 No API key found | 认证：补 OpenRouter 凭据 |
| 网关 HTTP API 401 + 双 Key 其一空 | 认证：补 HERMES_OPENROUTER_KEY / OPENROUTER_API_KEY |
| 网关健康 ok + HTTP API 200 + 日志有 chat 记录 | OpenRouter 可用（经网关栈验证） |
| 网关健康 ok + HTTP API 5xx/超时 + 日志有 APITimeoutError | 网络/上游劣化：配合第3-5层定位 |
| 网关健康异常 | 网关故障：走 hermes-maintenance 排查 |
| 金标准 exit 0 但耗时长 | 通但慢：容忍，或换更稳模型/节点 |
| 全层正常但用户报失败 | 查 agent.log 的 APITimeoutError / upstream 漂移，确认是否 fallback 已兜底 |
| GET /models、/key 全 200 + POST 推理端点全 400 Request path cannot be relayed | 本机出站链路被扰（中继拒绝），非账号/全局：差分出口验证（同一 key+请求从 VPS 发），配 fallback 兜底 |

## 失败签名速查（区分「节点死」vs「目标路径问题」）

| 失败签名 | 观测特征 | 归因 |
|---------|---------|------|
| 节点死 | delay 测试返回 `Timeout` / `An error occurred`，**且该节点到对照端点也失败** | 节点池/订阅劣化 → 换节点或等订阅刷新 |
| **错 host 误报** | 测了 `api.openrouter.com`/`api.openrouter.ai`（非真实 API 域），curl 000+TLS 握手失败、exit 35 | 纯客户端地址错误——**重测真实 base_url `openrouter.ai/api/v1`**，勿据此判「被墙」；服务端状态看 status.openrouter.ai（200=服务正常） |
| **服务正常但 API 路径被扰** | status.openrouter.ai 200 + 主页 openrouter.ai 200 + **agent.log 报 `APITimeoutError`（base_url=openrouter.ai/api/v1）** | **服务端没挂**（status 200 即排除宕机），是路径/上游被扰 → 网络层定位（节点 delay 对照），配 fallback 兜底；**不要判「openrouter 宕机」** |
| **openrouter 路径 TLS 断连** | curl code=000、connect 很快（<0.01s）但 total 稳定 ≈**5.0s**、exit 35；verbose 显示 `SSL_connect: SSL_ERROR_SYSCALL`；urllib 报 `[SSL: UNEXPECTED_EOF_WHILE_READING]`（`_ssl.c` 层）；**该节点到对照端点正常（如 gstatic 176ms）** | openrouter 路径特定问题（Cloudflare/上游对代理节点 IP 的 TLS 拦截或拥塞）——非节点死、非 key 失效，**不要据此判模型下架** |
| openrouter 端拥塞 | model_metadata 报 `handshake operation timed out`，HTTP API 5xx/慢 | 上游劣化 → 容忍或配 fallback |
| **路径中继拒绝（cannot be relayed）** | 所有 POST 推理端点（chat/completions / responses / completions）统一 400 `Request path cannot be relayed`；GET /models、/key、/auth/key 全 200；响应头 `x-openrouter-error-origin: client`；UA / 模型名（free 或付费）/ stream 开关均不影响 | **非网络、非 key、非模型**：OpenRouter 中继层拒绝该出站请求。同一 key+请求换 VPS 出口返回正常 200 / 模型下架 404 → 根因在本机出站链路（gateway-run.sh 强制 NO_PROXY='*' 直连 → 大陆出口 IP 被中继层拒）；**修复见下文「cannot be relayed 修复」段**，配 fallback 兜底 |
| 认证失败 | 网关 HTTP API 401 + 双 Key 其一空 | 补 HERMES_OPENROUTER_KEY / OPENROUTER_API_KEY |

> 判读要点：**SSL EOF 约 5.0s 且节点→对照正常**是「目标路径特定问题」的标志性签名（与节点死区分：节点死时对照端点也失败）。多节点同测（优选域名-12/19/02 等）全部同样超时 → 进一步支持「非单节点问题」。

## 节点池扫描（订阅劣化佐证）

逐节点 delay 扫描存活率：循环 `优选域名-NN`，统计 Timeout/error 占比。例：65 节点仅 18 存活（72% 不可达）= 订阅节点池大规模劣化。配合 cron 每日优化输出（`~/.hermes/cron/output/0a0c86e9df3e/`）看节点选择与存活数变化。

## 交付形态

结构化四段（what changed → verified → not why → risks），结论先行。明确区分「网络层 vs 认证/配置」——本次经验：网络层问题（节点池劣化 + openrouter 路径间歇超时），认证/配置正常，fallback 链自动兜底（openrouter/free → sensenova-6.8-flash-lite）。

---

## 现象分类与排查入口（面向用户的快速定位表）

| 场景 | 典型现象 | 核心可能原因 | 首要动作 |
|------|----------|--------------|----------|
| **网页访问** | 打开 openrouter.ai 白屏/超时/证书错误 | DNS 污染、TLS 指纹识别、CDN 节点被墙、浏览器代理未生效 | `dig openrouter.ai @8.8.8.8` 看是否 fake-ip；浏览器访问 ip.sb 确认出口 |
| **API 调用（直连）** | `curl` 返回 000/超时/SSL_ERROR_SYSCALL | GFW 直接封锁 IP/端口、SNIF 嗅探、TCP 重置 | 对照 `curl -v https://openrouter.ai/api/v1/models --max-time 15` 记录 http_code、time_appconnect、time_total |
| **API 调用（走代理）** | 代理返回 000/502/504、极慢、间歇性失败 | **节点挂死/单点汇聚**、节点池劣化、TUN 模式 DNS 劫持返回 fake-ip、协议特征被 QoS | 1) 看 🚀 节点选择当前节点 2) `curl -x http://127.0.0.1:7897 http://httpbin.org/ip` 验证代理 3) Clash 面板存活率 |

## 必须补齐的关键信息（信息不足时拒绝下结论）

| 类别 | 必须提供的信息 |
|------|----------------|
| **错误信息** | 完整报错文本、HTTP 状态码、curl `-w` 耗时输出、是否有 TLS 握手失败 |
| **网络环境** | `curl -v https://openrouter.ai/api/v1/models` 直连 vs `-x http://127.0.0.1:7897` 走代理对比 |
| **代理状态** | 当前 🚀 节点选择是哪个节点、该节点 YouTube 实测延迟、Clash 订阅节点存活数 |
| **服务状态** | OpenRouter 官方状态页、Twitter/X 实时反馈、是否有大规模故障公告 |
| **账号/密钥** | `HERMES_OPENROUTER_KEY` 是否有效、余额/额度、是否被限流（429）、Referer 头是否按要求带上 |
| **Hermes 侧** | `agent.log` 中 `provider=openrouter model=...` 实际路由证据、是否走 `channel_overrides` 覆盖 |

## 分场景检查清单与最小动作

### 1️⃣ 网页访问（浏览器打开 openrouter.ai）
| 检查项 | 命令/方法 | 异常时处理 |
|--------|-----------|------------|
| DNS 解析 | `dig openrouter.ai @8.8.8.8` / `dig @1.1.1.1` | 返回 198.18.x.x fake-ip → Clash TUN 劫持 DNS，改用 DoH/DoT 或绕过 TUN |
| TLS 指纹 | 浏览器开发者工具 Security 面板看证书链 | 证书异常 → 尝试 client-fingerprint=chrome（记忆显示无效，根因是 GFW QoS） |
| 代理生效 | 访问 `https://ip.sb` 看出口 IP | 不走代理 → 检查浏览器代理设置/系统代理/PAC |
| CDN 节点 | 多地 ping/访问 | 特定 CDN 被墙 → 换节点/换协议（Reality/VLESS-TLS 443） |

### 2️⃣ API 调用——直连（不走代理）
| 检查项 | 命令 | 判定标准 |
|--------|------|----------|
| 基础连通性 | `curl -v https://openrouter.ai/api/v1/models --max-time 15` | TCP 握手成功、TLS 完成、HTTP 200 |
| DNS 解析 | `dig api.openrouter.ai` | 返回真实 IP（非 192.18.x.x）|
| 证书验证 | `openssl s_client -connect api.openrouter.ai:443 -servername api.openrouter.ai </dev/null` | 验证链完整、无 SNI 阻断 |
| 实测耗时 | `curl -w "TTFB:%{time_starttransfer}s TOTAL:%{time_total}s" ...` | TTFB < 3s、TOTAL < 10s 视为可用 |

**直连失败典型对策**：
- 直接改走代理（Clash TUN/系统代理/HTTP 代理）
- 若必须直连：换 VPS 中转（xray-reality/VLESS-TLS 443 伪装）、或用 Cloudflare Workers 反代

### 3️⃣ API 调用——走代理（Clash HTTP 7897 / TUN）
| 检查项 | 命令/方法 | 判定标准 |
|--------|-----------|----------|
| 代理端口存活 | `curl -x http://127.0.0.1:7897 http://httpbin.org/ip` | 返回出口 IP、耗时 < 2s |
| 当前 🚀 节点 | Clash 面板/日志看 `🚀 节点选择` 当前选中节点 | 必须是存活、YouTube 实测 < 200ms 的节点 |
| 节点池健康度 | Clash 面板→Proxies 存活数 / 总数 | 存活率 < 30% 需触发订阅更新+节点优化 |
| TUN 模式 DNS | `dig @8.8.8.8 openrouter.ai` 看是否返回 fake-ip | 返回 198.18.x.x → 说明 TUN 劫持，需在 Clash 规则里 `DOMAIN-SUFFIX,openrouter.ai,DIRECT` 或绕过 TUN |
| 实测对比 | 同一请求分别直连/走代理 3 次取中位数 | 代理成功率 < 80% 或 P99 > 15s → 换节点/换协议 |

**代理失败典型对策（按历史故障频次排序）**：
1. **节点单点汇聚** → 所有外网流量汇聚到 🚀 单组，选中节点挂即全断 → **必须**：订阅更新后跑节点优化脚本（`clash_daily_optimize.py`），把 🚀 切到 YouTube 实测最优节点
2. **节点池劣化** → 存活率低、波动大 → 触发订阅更新（内容变才重启 Verge）、把坏节点剔除
3. **TUN DNS 劫持** → fake-ip 导致连不上真实服务器 → Clash 规则加 `DOMAIN-SUFFIX,openrouter.ai,DIRECT` 或关闭 TUN 改 HTTP 代理
4. **协议特征被 QoS** → trojan 端口跨 GFW 被限速/重置 → VPS 侧升级 xray-reality/VLESS-TLS 443 伪装

### 4️⃣ Hermes 侧路由与密钥配置
| 检查项 | 方法 | 异常时处理 |
|--------|------|------------|
| 密钥生效 | `grep HERMES_OPENROUTER_KEY ~/.env` 并 `hermes chat -Q "test" -m openrouter/free` 实发验证 | 401/403 → 密钥失效/额度耗尽，换 key |
| 实际模型路由 | `grep "provider=openrouter" ~/.hermes/logs/agent.log \| tail -5` | 日志显示走别的 provider → 检查 `channel_overrides` 优先级 |
| 超时配置 | `config.yaml` 中 `openrouter.request_timeout_seconds` | 太短（<30s）导致误判超时 → 建议 120-240s |
| fallback 链 | `config.yaml` 模型路由 fallback 顺序 | openrouter 在链末尾且前置模型全挂 → 故障表现为「全挂」，需调整链序或加健康探活 |

## 最小可行排查脚本（一次跑通直连+代理）

```bash
#!/usr/bin/env bash
source ~/.env
KEY="$HERMES_OPENROUTER_KEY"
URL="https://openrouter.ai/api/v1/chat/completions"
HDR=(-H "Authorization: Bearer $KEY" -H "HTTP-Referer: https://hermes-agent.nousresearch.com" -H "Content-Type: application/json")
BODY='{"model":"openrouter/auto","messages":[{"role":"user","content":"hi"}],"max_tokens":10}'

echo "=== 直连 ==="
curl -s -w "HTTP:%{http_code} TTFB:%{time_starttransfer}s TOTAL:%{time_total}s\n" "${HDR[@]}" -d "$BODY" "$URL" --max-time 30

echo "=== 走代理 7897 ==="
curl -s -w "HTTP:%{http_code} TTFB:%{time_starttransfer}s TOTAL:%{time_total}s\n" -x http://127.0.0.1:7897 "${HDR[@]}" -d "$BODY" "$URL" --max-time 30
```

## 状态速照模板（实测后填入）

| 路径 | HTTP | TTFB | 总耗时 | 结论 |
|------|------|------|--------|------|
| 直连 | 200 | ~2.5s | 4-11s | **可用，较稳** |
| 代理 7897 | 200 | ~1.2s | 1.5-2.7s | **可用，当前节点正常** |

> **关键风险**：节点池存活率低（历史 65→17）、单点汇聚、波动大（1/3 概率 20s 超时）。**建议保留直连为兜底**，代理仅作加速；Clash 每日节点优化 cron（08:30）务必保活。

---

## cannot be relayed 修复（SSH 隧道 + gateway-run.sh 条件代理）

**触发**：差分出口验证确认 `400 Request path cannot be relayed` 是本机出站链路问题（VPS 出口同 key 正常）后。

**根因机制**（为什么代理环境变量本身修不好）：`~/.hermes/scripts/hermes-gateway-run.sh` 第 128-133 行原逻辑**强制** `unset` 所有代理变量 + `export NO_PROXY='*'` → Hermes 所有 HTTP 客户端直连 → 大陆出口 IP 被 OpenRouter 中继层拒。所以**只设 `HTTPS_PROXY` 环境变量无效**（gateway-run.sh 启动时会 unset 掉），必须改这个脚本。

**Hermes 代理接线（代码事实，改前确认版本）**：
- `agent/process_bootstrap.py::_get_proxy_from_env` 读 `HTTPS_PROXY / HTTP_PROXY / ALL_PROXY`（任意大小写），`_get_proxy_for_base_url` 再用 `should_bypass_proxy`（`agent/proxy_bypass.py`）按 `NO_PROXY` 匹配 host（CIDR / `*.` 通配 / host:port 均支持）决定是否绕过。
- `utils/env.py::normalize_proxy_url` 把 `socks://` 转成 `socks5://`（httpx 需要）；httpx 0.28.1 实测支持 socks5。
- `agent/auxiliary_client.py::_openai_http_client_kwargs` 调用 `build_keepalive_http_client` 注入 env-only proxy（**不读 macOS 系统代理**）。

**修复步骤（已验证 2026-11-25）**：

1. 建 SSH SOCKS5 隧道到 VPS（出口已验证正常）：
```bash
ssh -o BatchMode=yes -o ExitOnForwardFailure=yes -N -D 10801 remote1   # 后台守护进程；remote1 见 ~/.ssh/config
```
   验证出口：`env -u NO_PROXY -u no_proxy curl -sS --socks5-hostname 127.0.0.1:10801 https://ifconfig.me` 应返回 VPS IP（如 152.70.251.129）。

2. 改 `hermes-gateway-run.sh` 代理段（原「2) 剥离本地代理变量」块）为条件分支：
```bash
OPENROUTER_PROXY="${OPENROUTER_PROXY:-}"
if [ -n "$OPENROUTER_PROXY" ]; then
  export HTTPS_PROXY="$OPENROUTER_PROXY"; export ALL_PROXY="$OPENROUTER_PROXY"
  export NO_PROXY='api.agnes-ai.cn,api.longcat.chat,integrate.api.nvidia.com,token.sensenova.cn,localhost,127.0.0.1'
  export no_proxy="$NO_PROXY"
else
  # 原保守默认：unset 全部代理 + NO_PROXY='*'（全直连）
  for v in http_proxy https_proxy all_proxy ftp_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY FTP_PROXY; do unset "$v" 2>/dev/null || true; done
  export NO_PROXY='*'; export no_proxy='*'
fi
```
   `NO_PROXY` 必须**排除所有国内可达 provider 域名**（api.agnes-ai.cn / api.longcat.chat / integrate.api.nvidia.com / token.sensenova.cn），否则这些也会被导向 VPS 变慢/失败。仅 openrouter.ai 走隧道。

3. 重启 gateway（标准通道，带微信推送）：`rm -f ~/.hermes/restart_in_progress; /bin/launchctl load ~/Library/LaunchAgents/ai.hermes.oneshot-restart.plist`。

4. 验证（金标准走真实栈）：确认 `agent.log` 出现 `provider=custom base_url=https://openrouter.ai/api/v1` 的 turn 且不再 fallback 到 sensenova；或日志 `gateway-run: OPENROUTER_PROXY=... 已启用` 行 + 一次真实 turn 无 BadRequestError。

**隧道保活**：SSH 隧道单点——断则 openrouter No reply，由 fallback 链（sensenova）兜底，不致命但需保活；建议隧道进程随 gateway 守护（launchd）或单独 KeepAlive。

**⚠️ curl 测试陷阱**：本机 shell 有 `NO_PROXY=*`（gateway 环境或用户 shell），`curl --socks5-hostname` 会被 NO_PROXY 匹配**绕过隧道直连**，表现为「隧道看似不通」（ifconfig.me 空 / POST 仍 400）。测隧道必须 `env -u NO_PROXY -u no_proxy curl ...`。

**模型选择陷阱**：`deepseek/deepseek-chat-v3-0324:free` 已下线（404 This model is unavailable for free）；`openrouter/free` 是路由器不是具体模型。经隧道实测 200 的候选：`nvidia/nemotron-3-ultra-550b-a55b:free`、`deepseek/deepseek-v4.1-flash-1017`、`deepseek/deepseek-v4-flash-vision-exp`。