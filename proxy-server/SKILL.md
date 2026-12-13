---
name: proxy-server
version: 1.0.0
description: 代理服务器管理——V2Ray/Xray-core 部署、配置、故障排查。覆盖 CentOS 7/Ubuntu 上的 v2ray/vless/trojan/hysteria 协议升级与 REALITY 配置生成。
triggers: v2ray, xray, proxy server, vless, reality, shadowsocks, v2rayng, QR code, 连不上代理
---

# Proxy Server Management

## Overview
Manage VPS proxy servers: deploy Xray-core, configure VLESS+REALITY protocols, generate client configs, and troubleshoot connectivity issues.

## Always-On Rules

1. **确认公网IP再配置**：通过 `curl -s ifconfig.me` 获取实际公网 IP，不要假设 SSH 别名等于公网 IP。服务器可能在 NAT 后面。
2. **IPv4 强制绑定**：Xray-core 默认只监听 IPv6 (`[::]:443`)，必须添加 `"listen": "0.0.0.0"` 才能接受 IPv4 连接。这是最常见的"服务运行但连不上"原因。
3. **端口需同时在防火墙开放**：iptables + firewalld 都要检查。用 `nc -zv <IP> <port>` 验证外部可达性。
4. **REALITY 无需域名证书**：使用 SNI 伪装（如 `www.microsoft.com`），客户端不需要上传证书。
5. **REALITY `dest` 必须指向真实外部网站**：`"dest": "www.microsoft.com:443"`（或其他公网可达域名:443），**绝不能指向服务器自身域名/IP**。握手成功后服务端会回连 `dest`，指向自己会导致 `connection refused` 进而切断客户端连接，现象为"连不上"或"获取指纹证书失败"。
6. **二维码格式**：VLESS REALITY URL 格式：`vless://<uuid>@<ip>:<port>?type=tcp&flow=xtls-rprx-vision&sni=<domain>&fp=chrome&security=reality&shortid=<id>&pbk=<public_key>`
7. **备份优先**：升级前备份原配置文件到 `/etc/v2ray/config.json.bak.<timestamp>`。

## Procedure

### 1. 环境检查
```bash
ssh <server> "curl -s ifconfig.me && echo && curl -s https://ip.sb && echo"
ssh <server> "sudo systemctl status v2ray --no-pager | head -5"
```

### 2. 安装 Xray-core
```bash
# Download latest release
curl -L https://github.com/XTLS/Xray-core/releases/latest/download/Xray-linux-64.zip -o /tmp/xray.zip
unzip /tmp/xray.zip -d /usr/local/bin/xray
chmod +x /usr/local/bin/xray/xray

# Generate REALITY keys
sudo /usr/local/bin/xray/xray x25519
```

### 3. 生成配置
创建 `/etc/xray/config.json`，关键配置：
- `"listen": "0.0.0.0"` 必须添加
- REALITY `publicKey` 从 x25519 输出获取
- `privateKey` 同步保存（客户端需要）
- `shortId` 可留空或随机生成

### 4. 配置 systemd 服务
```ini
[Unit]
Description=Xray-core Service
After=network.target

[Service]
ExecStart=/usr/local/bin/xray/xray run -config /etc/xray/config.json
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

### 5. 开放防火墙
```bash
# iptables
sudo iptables -I INPUT 1 -p tcp --dport <port> -j ACCEPT

# firewalld (if active)
sudo firewall-cmd --permanent --add-port=<port>/tcp
sudo firewall-cmd --reload
```

### 6. 验证连接
```bash
nc -zv <public_ip> <port>  # 从本地测试外部可达性
ssh <server> "sudo netstat -tlnp | grep <port>"  # 确认监听 IPv4
```

### 7. 生成二维码
使用 Python qrcode 库生成 PNG 图片：
```python
import qrcode
url = f"vless://<uuid>@<ip>:<port>?type=tcp&flow=xtls-rprx-vision&sni=www.microsoft.com&fp=chrome&security=reality&shortid=<id>&pbk=<pubkey>"
qrcode.new(url).save(f"xray_remote_{id}_qr.png")
```

## 客户端"连不上"排查（先服务端后客户端）

用户报告"代理连不上"时，先证服务端清白，再查客户端，顺序不要反：

1. 服务端五连检：`ssh` 读 `/home/opc/hermes-watch/status.json`（xray/端口/出口新鲜度）→ `uptime` + `systemctl is-active xray` → Mac 侧 `nc -z -w5 <ip> <port>` → 证书 `openssl x509 -noout -text`（重点 `-enddate` 是否过期）→ xray 访问日志 tail 看客户端 IP 是否真连上来过。
2. 五连检全绿 ⇒ 根因在客户端（v2rayng 配置/网络），把 xray 现役对外参数交给用户核对，不要再动服务端。
3. 现役参数提取：活跃配置路径**必须从 systemd unit 读**——`systemctl cat xray | grep ExecStart`（本机实为 `/etc/xray/config_8080.json`、`/etc/xray/config_31535.json`；`/etc/xray/config.json` 是 443 遗留旧文件，读了会误导）。配置是 root:600，opc 免密 sudo 只稳定走 `sudo -n cat` 取全文回本地解析；不要 `sudo python3 -c` 远端解析（可能静默空输出、非零码被外层吞掉）。
4. TLS 证书为自签 CN=trojan、无 SAN ⇒ 客户端必须跳过证书验证（v2rayng allowInsecure / `&skip-verify=true`），否则 TLS 握手失败表现即"连不上"。证书是否过期查 `-enddate`，不要假设 30 天有效期（现役自签有效至 2036）。
5. 要出二维码/导入链接：现役节点参数与 `trojan://` URL 格式在 `references/fallback-trojan.md` 顶部"现役状态"节。

- **Clash Verge / v2rayNG 订阅节点数不一致（2026-12-03）**：两客户端若节点数差异大（如 63 vs 153），**首先核对订阅链接是否一致**。转换服务（如 pages.dev/subconverter）会过滤不支持的协议；Mihomo 内核对 `http` 类型代理兼容性差，会静默丢弃。解决：机场后台分别取 Clash 原生 YAML 与 V2Ray 原生链接，各自填入对应客户端。检查 `netstat -tlnp` 确认监听 `0.0.0.0:port` 而非 `[::]:port`。
- **公网 IP 不匹配**：SSH 别名指向的内网 IP 可能不是公网 IP。务必用 `curl ifconfig.me` 确认。
- **firewall-cmd vs iptables**：CentOS 7 可能同时运行两者，只开一个不够。
- **短 ID 冲突**：多个服务器使用相同 `shortId` 会导致连接失败，每个服务器应独立生成。
- **活跃 xray 配置不在默认路径**：`systemctl cat xray` 读 ExecStart；本机是 `/etc/xray/config_<port>.json`，`config.json` 是 443 遗留，勿读错文件下结论。
- **root:600 配置**：远端取文件用 `sudo -n cat`（opc 免密）后本地解析；`sudo python3 -c` 远端执行可能静默失败（空输出+rc 被外层循环吞）。
- **老 OpenSSL 1.0.2**：CentOS 7 的 `openssl x509` 不支持 `-ext subjectAltName`，改用 `-noout -text` 后 grep Subject/SAN/Not After。
- **自签 TLS trojan 必须客户端跳过证书验证**：CN=trojan 无 SAN，v2rayng 不开 allowInsecure 就握手失败——"服务 active 但连不上"第二常见根因（第一是 listen 未绑 0.0.0.0，见常开规则 2）。
- **Clash Verge 增强片段修改后重启不一定生效**：写 `profiles/<uid>.yaml` 的 `option:` 引用子文件（`rW9iyCPXWqxR.yaml` 等）后，单纯重启 Clash Verge 不一定重新 merge 增强片段。正确做法：①告知用户手动在 UI 点"更新订阅"；②或构造全量 config 走 unix socket 热重载（基座取 `GET /configs` 运行时字段，勿只拿订阅 YAML 打底——会丢 TUN auto-route）。验证：查 `/rules` + 出站实测。
- **Clash Verge verge-mihomo 以 root 跑，普通用户 pkill 无权限**：返回 `Operation not permitted`。**不要反复尝试 pkill**。可行路径：告知用户手动 quit+reopen；或走 `PUT /configs` 热重载（不改进程）。
- **openrouter 走 DIRECT（全球直连）被 GFW 干扰，应走 🚀 节点选择（2026-11-21 晚二次实测）**：同日早些 A/B 测「直连略优」并往 `rW9iyCPXWqxR.yaml` prepend 加 `DOMAIN-SUFFIX,openrouter.ai,🎯 全球直连`；**数小时后直连完全死透**（curl 到 openrouter 真实 IP 104.18.2.115/104.18.3.115 均 HTTP 000），而 🚀 节点选择（优选域名-12，Vless 295ms）对 YouTube/Google 均 200。DIRECT 对 openrouter 不可靠——GFW TLS 干扰随时变。已把该规则改回 `DOMAIN-SUFFIX,openrouter.ai,🚀 节点选择`（改片段后须 PUT /configs 或重启 Verge 才生效）。**直连/代理谁优随节点池状态时变，沉淀方法不沉淀当日结论**（见 clash-verge-rev-client.md「直连 vs 代理 A/B 批量对比」)。

## REALITY 专项排查清单

**参数对齐表（客户端↔服务端必须一致）**：

| 参数 | 客户端 URL 字段 | 服务端配置路径 | 备注 |
|------|----------------|----------------|------|
| 公钥 | `pbk` | `realitySettings.publicKey` / `privateKey` 推导 | 客户端填公钥，服务端存私钥；用 X25519 推导 |
| SNI | `sni` | `realitySettings.serverNames[]` | 任一值匹配即可 |
| 短ID | `shortid` | `realitySettings.shortIds[]` | 任一值匹配；建议各服务器唯一 |
| 指纹 | `fp` | 隐式（默认 chrome） | 客户端显式填 `chrome` |
| 流控 | `flow` | `clients[].flow` | 必须均为 `xtls-rprx-vision` |
| 目标站 | 无（客户端不填） | `realitySettings.dest` | **必须是真实外部站点:443，如 `www.microsoft.com:443`** |

**公钥推导（仅有私钥时）**：
```python
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
import base64
def priv_to_pub(priv_b64):
    pad = '=' * (-len(priv_b64) % 4)
    priv_bytes = base64.urlsafe_b64decode(priv_b64 + pad)
    pub_bytes = X25519PrivateKey.from_private_bytes(priv_bytes).public_key().public_bytes_raw()
    return base64.urlsafe_b64encode(pub_bytes).decode().rstrip('=')
```

**REALITY 调试步骤**：
1. 服务端配置 `"loglevel": "debug"` → `systemctl restart xray`
2. 客户端发起连接（或本地 xray 客户端连服务端自测）
3. `sudo journalctl -u xray -f --no-pager` 观察关键日志：
   - `REALITY: failed to dial dest: dial tcp <IP>:443: connect: connection refused` → `dest` 指向自身，改为外部站点
   - `REALITY: processed invalid connection: failed to read client hello` → 客户端参数不匹配（pbk/sni/shortId/flow/fp），核对上表
4. 调试完改回 `"loglevel": "warning"` 并重启

**本地自测模板**（服务器上跑，验配置能否跨 REALITY 握手）：
```json
{
  "log": {"loglevel": "debug"},
  "inbounds": [{"port": 10808, "listen": "127.0.0.1", "protocol": "socks", "settings": {"udp": true}}],
  "outbounds": [{"protocol": "vless", "settings": {"vnext": [{"address": "127.0.0.1", "port": <服务端口>, "users": [{"id": "<uuid>", "flow": "xtls-rprx-vision", "encryption": "none"}]}]}, "streamSettings": {"network": "tcp", "security": "reality", "realitySettings": {"serverName": "<sni>", "fingerprint": "chrome", "publicKey": "<pbk>", "shortId": "<shortId>"}}}]
}
```
跑法：`sudo /usr/local/bin/xray/xray run -config /tmp/client_test.json & sleep 3 && curl -x socks5://127.0.0.1:10808 https://www.google.com`

## 订阅链接生成（图片交付）

用户要求"发图片"时，用 `~/.hermes/scripts/gen_vps_qr.py` 生成二维码 PNG：

**命令**：`python3 ~/.hermes/scripts/gen_vps_qr.py`
**输出**：`~/.hermes/cache/scratch/v2ray_qr_<name>_<port>.png`
**投递**：`hermes send -t weixin "MEDIA:<path>"` 逐张发送，勿静默。

⚠️ **端口必须从 status.json 读**（`/home/opc/hermes-watch/status.json`），不要假设 443。现役端口：remote1=8080，remote2=31535。

## References
- `references/protocol-comparison.md` — 协议特性对比（VLESS/VMess/Trojan/Hysteria2）
- `references/reality-config-cheatsheet.md` — REALITY 配置参数速查表
- `references/fallback-trojan.md` — 现役 Trojan 节点参数与订阅格式
- `references/clash-verge-rev-client.md` — 本地客户端：Clash Verge Rev + TUN 配双 VPS trojan（装/节点/TUN 认证墙/排障/**每日自动优化**/订阅源减节点判因/**Clash profile→v2rayng 链接导出**）
- `references/endpoint-connectivity-diagnosis.md` — LLM 端点连通性诊断 + 路由决策：agent.log error_type 定层（网络/限流/凭证）、直连 vs 代理无凭证计时、VPS 中转 3 段延迟基准；定 直连/代理/VPS 中转
- `scripts/net_ab_bench.sh` — 直连 vs 代理 A/B 批量连通性对比（URL/次数/代理参数化，写 /tmp/net_bench/*.csv；解析坑见 clash-verge-rev-client.md「直连 vs 代理 A/B 批量对比」）
- `scripts/verify_clash_rules.sh` — 验证 Clash Verge 增强片段修改是否生效（查 rules + 出站实测直连/代理延迟）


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
| v1.4 | 2026-11-20 | clash-verge-rev-client.md：新增「外科式注入 VPS 节点到现役订阅（增强片段+PUT /configs）」节：增强片段 append 节点/组/prepend 规则、全量 config 基座必取 GET /configs 保留 tun、mihomo /proxies 套 {proxies:{}} 一层 len 误判、加组后必实测目标延迟确认路由真切换（live group≠routed） |
| v1.3 | 2026-11-17 | clash-verge-rev-client.md：新增「Clash profile→v2rayng 订阅链接导出」整节（URL 模板/嵌套块解析坑/sni 双值回退/存活标注/文件交付）；补「区域参数不影响节点数」「上游主动下架判定」「单次 delay 不可靠」「多线-01 归属」四条 |
| v1.2 | 2026-11-17 | clash-verge-rev-client.md：新增「脚本已内建 VPS 备用拉取通道」与「订阅内容缩水静默覆盖」两条规则 |
| v1.1 | 2026-09-12 | 周维护补齐达尔文核心结构（检查点/失败模式/黑名单/验证清单/版本历史） |
| v1.0 | - | 初始版本 |
