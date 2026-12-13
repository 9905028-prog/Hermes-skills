---
name: proxy-client-subscription-diagnosis
description: clash verge 节点少, v2rayng 订阅数对比。诊断多客户端订阅节点不一致。
version: 1.0.0
author: Hermes Agent
license: MIT
---

# 代理客户端订阅节点数不一致诊断

## 触发时机
用户报告不同代理客户端（Clash Verge、v2rayNG、Shadowrocket 等）在同一订阅链接下显示的节点数不一致，或 Clash Verge 更新订阅后节点数少于预期。

## 核心原则
- 先抓原始订阅内容，再对比客户端显示，不要只信客户端 UI 数字。
- 同一订阅链接按不同 `target` 参数返回的格式和节点数可能不同（clash / clashmeta / v2ray / base64）。
- Clash Verge（Mihomo 内核）和 v2rayNG（Xray 内核）对协议支持不同，节点丢失通常集中在内核不支持的协议类型上。
- 不要把私有订阅链接贴到公网在线转换站——订阅 URL 等同 bearer 凭证。

## 诊断流程（按顺序执行）

### 步骤 1：确认两客户端是否使用同一订阅链接
- Clash Verge：配置 → 配置 URL，记录完整链接。
- v2rayNG：侧边栏 → 订阅分组 → 编辑 → 订阅地址，记录完整链接。
- 若链接不一致 → 根因已找到，各自配对应格式的链接即可，停止。

### 步骤 2：抓取订阅原始内容并按格式拆解
在可控环境（本地 curl）请求订阅链接，分别尝试：
```
curl -s <订阅URL>?target=clash       → Clash YAML
curl -s <订阅URL>?target=clashmeta   → Clash Meta YAML
curl -s <订阅URL>?target=v2ray       → V2Ray share-links
curl -s <订阅URL>?target=base64      → Base64 编码
```
对每个返回：
- Clash YAML：统计节点数（数 `  - name:` 行），统计协议分布（提取 `type:` 字段）。
- V2Ray：统计 share-link 行数（vmess:// vless:// trojan:// 等）；若为 base64 先解码再统计。

### 步骤 3：对比客户端显示与原始节点数
- Clash Verge 显示数 < Clash YAML 原始数 → 差额即被 Mihomo 过滤/未识别的类型。
- v2rayNG 显示数 > 该链接 V2Ray 格式原始数 → v2rayNG 配了其他订阅或叠加分组，不是同一链接。

### 步骤 4：定位被丢弃节点的协议类型
- Clash YAML `  - name:` 总数 − Clash Verge 显示数 = 丢失节点数。
- 检查丢失节点的 `type:`，常见被 Mihomo 丢弃：http、snell、tuic 等非标准 Clash 协议。

## 常见根因与修复

| 现象 | 根因 | 修复 |
|---|---|---|
| Clash Verge 节点少于原始 Clash YAML 节点 | Mihomo 不识别某些 `type`（http、snell），静默丢弃 | 机场后台取 Clash/Meta/YAML 专用输出链接填入 Clash Verge；或接受缺失 |
| v2rayNG 节点数远高于该链接 V2Ray 格式原始数 | v2rayNG 用了不同订阅或叠加分组 | 确认 v2rayNG 订阅地址，统一用机场原生 V2Ray/Xray 输出 |
| 两客户端链接不一致 | 分别配了不同格式链接 | 各用客户端原生支持的格式，不要强行同一链接 |

## 用户偏好（本用户固定）
- 结论先行，不派手动作业，优先脚本化/自动化方案。
- 所有任务先优化提示词再执行。
- 结构化报告：what changed → verified → not (why) → remaining risks。
- 微信收视觉化输出优于文本文件。

## 常见陷阱
- macOS BSD grep 不支持 `-P`，提取模式用 `grep -E`、`awk` 或 `sed`。
- ADB 无线调试端口不一定是 5555，部分 ROM 随机分配，需在"开发者选项 → 无线调试"看实际端口；先 `connect_ex` 探端口再 `adb connect`。
- 同一时间只开一个 VPN 客户端，否则抢 VPN 插槽导致其中一个无流量。
- 判断节点丢失前必须先拿到原始订阅内容，仅凭客户端 UI 数字无法区分"解析丢弃"与"链接不同"。

## 验证清单
- [ ] 两客户端订阅链接已确认一致或分别记录
- [ ] 原始订阅已按 target=clash 与 target=v2ray 分别抓取
- [ ] Clash YAML 节点数与 Clash Verge 显示数已对比，差额已解释
- [ ] v2rayNG 显示数与该链接 V2Ray 格式原始数已对比

## 相关支持文件
- references/subscription-format-comparison.md — 订阅格式对比表与协议兼容性速查


## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收任务 | 确认需求明确、必要输入已就位 |
| **CP-2** | 执行前 | 校验前置条件与依赖（命令/路径/权限） |
| **CP-3** | 完成后 | 验证输出并回读确认 |
| **STOP** | 遇到阻碍 | 暂停并说明原因，不强行继续 |


## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| 前置命令缺失 | `command not found` | 先 `command -v <cmd>` 探测，缺失则给替代方案 |
| 目标路径不存在 | `FileNotFoundError` / 目录缺失 | 停下报告，不自动创建父目录 |
| 输出为空 | stdout 空串 | 视为失败，换数据源或报告，不静默通过 |
| 外部依赖超时 | >30s 无响应 | 重试 1 次，仍失败则中止并说明 |


## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|---------|
| 把用户动作推回给用户 | 优先脚本化自动完成 |
| 忽略失败静默通过 | 失败必须显式报告 |
| 用模糊措辞代替阈值 | 写具体数字/格式/示例 |
| 未验证就宣称成功 | 回读文件/进程/接口再下结论 |


## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-12-06 | 每周维护巡检补齐核心要素（检查点/失败模式/黑名单/验证清单） |
| 1.0.0 | - | 初始版本 |
