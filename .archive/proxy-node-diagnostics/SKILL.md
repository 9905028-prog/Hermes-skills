---
name: proxy-node-diagnostics
version: 1.0.0
author: Hermes Agent
license: MIT
description: "Use when 订阅/代理节点连不上、客户端报 closed pipe。分层诊断定位故障层。"
tags: [proxy, vless, subscription, xray, diagnostics, websocket]
related_skills: [proxy-server]
---

# 订阅/节点客户端侧诊断

## When to Use

用户报"订阅链接/代理节点连不上"、或客户端（v2rayNG、v2rayN、clash、Hiddify）报 `io: read/write on closed pipe`、连上 443 但打不开网页时，用本技能做客户端侧分层诊断，区分"订阅/面板可达"与"节点数据层存活"。服务端部署、安装、REALITY 配置生成等问题走 proxy-server 技能，本技能只负责"拿到订阅后为什么不通"。

## 分层诊断顺序（在 macOS/本地执行）

| 层 | 命令 | 通过判据 |
|---|---|---|
| 1 面板 | `curl -sS -o /tmp/sub.out -w '%{http_code} %{size_download}' <订阅链接>` | 200；面板页常返回 HTML 面板而非数据，别把 HTML 当订阅 |
| 2 订阅数据 | 客户端 URL 多为 `<链接>/sub`（面板按 UA 自动识别；`-A "Xray-core"` 保险）：`curl -s <链接>/sub \| base64 -d` | 解码出 `vless://` 等节点；提取 host/sni/path/ech/ed 参数 |
| 3 网络 | `dig +short <node_host>` + `nc -zv <host> 443` | 有 A 记录且 443 通 |
| 4 WS 升级 | `scripts/vless-probe.py` 做 upgrade→首帧 | `HTTP/1.1 101 Switching Protocols` |
| 5 VLESS 数据层（决定性） | 同脚本首帧后回包 | 服务端回 version=0x00；回 0x88 关闭帧 = 数据层被拒 |

**第 4 层通过不代表节点可用**：CF 边缘可正常代理 WS 升级，而背后的 Worker/VLESS 中继已死——此时 101 正常但首帧即被拒。判定必须做到第 5 层（或第 6 层端到端）。

### 第 5 层特征签名（判"节点后端死"）

- 发 VLESS 首帧（`00 01 04 01 01 01 01 00 50`，WS masked 帧）后收 `b'\x88\x00'` = 服务端 WS close。
- Xray 客户端日志 `failed to decode response header > proxy/vless/encoding: unexpected response version. Expecting 0 but actually 72`：72=0x48='H'，数据通道里回了 HTTP 响应体 → 中继返回错误页，节点死。
- 客户端 v2rayN/v2rayNG 的 `io: read/write on closed pipe` 与此同因：管道建立后被对端关闭。
- 交叉验证：≥3 个节点域名 × 不同 path 变体全被数据层拒 → 判"服务方后端故障"，勿归因用户网络或客户端配置。

## 端到端验证（最硬证据，可选）

```bash
# macOS arm64；资产名带 -v8a 后缀（Xray-macos-arm64.zip 已 404，先查 API 再下）
curl -sL https://gh-proxy.com/https://api.github.com/repos/XTLS/Xray-core/releases/latest | grep -o 'Xray-macos-[a-z0-9-]*.zip' | sort -u
curl -sL https://gh-proxy.com/https://github.com/XTLS/Xray-core/releases/latest/download/<资产名> -o /tmp/xray.zip
unzip -o -q /tmp/xray.zip -d /tmp/xraybin && chmod +x /tmp/xraybin/xray
```

Xray ≥v26 客户端 VLESS 出站配置（旧 `servers`/平铺写法已废弃，schema 会报错）：

```json
{
  "inbounds": [{"listen":"127.0.0.1","port":10808,"protocol":"socks","settings":{"udp":false}}],
  "outbounds": [{"protocol":"vless","settings":{"vnext":[{
    "address": "<node_host>", "port": 443,
    "users": [{
      "id": "<uuid>", "encryption": "none",
      "wsOptions": {"headers": {"Host": "<sni>"}, "path": "<path>"},
      "tlsSettings": {"serverName": "<sni>", "fingerprint": "chrome"}
    }]
  }]},"tag":"t"}]
}
```

要点：`users` 必为数组且每用户带 `encryption: "none"`；`wsOptions`/`tlsSettings` 挂在 user 层不在 vnext 顶层；先 `xray -test -c cfg.json` 过 schema 再跑。Hermes terminal 拒 shell `&` 后台，xray 进程用 `terminal(background=true)` 起，读 `process_manage(action="log")`。

测：`curl -s --max-time 25 -x socks5h://127.0.0.1:10808 https://www.google.com/generate_204`。

## 订阅参数速读

- `path=/?ed=2048` 或 URL 带 `ed=`：Xray E2E（端到端加密）depth。官方 Xray 不含 E2E 模块；E2E 节点须用支持 E2E 的客户端（v2rayNG 新版）。不带 ed 的 path 变体走普通 VLESS——诊断时两种变体都要测。
- `ech=cloudflare-ech.com+https://223.5.5.5/dns-query`：客户端 `tlsSettings` 配 `"echConfigList": "<同值>"` + `"echForceQuery": "full"`（格式 `<可获取 CF ECH 的域名>+<可用 DoH 端点>`）。

## 环境坑

- macOS 无 `timeout` 命令：`timeout: command not found` 会让管道前置命令静默失败、产生假空输出——空输出先怀疑命令被截断再怀疑网络。
- 大订阅（200+ 节点）解析：节点 host 取 `vless://uuid@host:port` 中最后一个冒号前段（`rsplit(':',1)`），直接 `split(':')` 会误切异常段。
- gh-proxy/ghfast 代理 GitHub 下载：404 先查 release API 拿真实资产名；裸 curl GitHub 原站可能卡死，走镜像。
