# 订阅格式对比：Clash YAML vs V2Ray Share-Link

| 格式 | 适用客户端 | 节点统计方式 | 常见过滤问题 |
|---|---|---|---|
| Clash YAML (`target=clash`) | Clash Verge, Clash Meta, Mihomo | 数 `  - name:` 行 | Mihomo 对 http/snell/tuic 等非标准类型支持不全 |
| Clash Meta YAML (`target=clashmeta`) | Clash Meta for Android, Mihomo Party | 同上 | 同上 |
| V2Ray share-links (`target=v2ray`) | v2rayNG, v2rayN | 数 share-link 行（vmess:// vless:// trojan://） | Clash 专用字段（策略组、Provider、Rule-Set）不传递 |
| Base64 (`target=base64`) | 兼容 Base64 解码的客户端 | 解码后数 share-link 行 | 编码层可能丢失部分元数据 |

## 通用规则

同一订阅链接按 `target=clash` 与 `target=v2ray` 请求时节点数常不一致：
- `target=clash` 通常含全部节点（包括 Clash 独有类型），字段更复杂。
- `target=v2ray` 通常只含 V2Ray 内核支持的协议，节点数可能更少。
- Clash Verge 显示数 < `target=clash` 原始数 → 差额是 Mihomo 未识别的类型。
- v2rayNG 显示数 > 该链接 `target=v2ray` 原始数 → v2rayNG 配了别的订阅或叠加分组。

## 协议兼容性速查

| 协议 | Clash Verge (Mihomo) | v2rayNG (Xray) | 备注 |
|---|---|---|---|
| VMess | 支持 | 支持 | 两边均可 |
| VLESS | 支持 | 支持 | Reality/Vision 需核对内核版本 |
| Trojan | 支持 | 支持 | 两边均可 |
| HTTP | 部分/不支持 | 不支持 | 常被 Mihomo 静默丢弃 |
| Snell | 不支持 | 不支持 | 专用协议，跨客户端不可用 |
| TUIC | 不支持 | 支持 | 需较新 Xray |
| Hysteria2 | 支持 | 支持 | 需较新内核 |

## 维护提示
按 TOPIC 扩展本文件，不要新建 per-incident 文件；不记录具体会话数据。