---
name: polymarket
description: "Query Polymarket: markets, prices, orderbooks, history. 触发词：polymarket, prediction market, betting odds, market probability"
---

# Polymarket — Prediction Market Data

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

Query prediction market data from Polymarket using their public REST APIs. All endpoints are read-only and require zero authentication.

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 搜索前 | 确认搜索关键词明确 |
| **CHECKPOINT-2** | 获取价格前 | 确认 clobTokenIds 有效 |
| **CHECKPOINT-3** | 展示前 | 确认价格解析正确 |
| **STOP** | 市场不存在 | 提示用户检查市场名称 |

---

## 何时使用

- 用户询问预测市场、投注赔率或事件概率
- 用户想知道 "X发生的概率是多少？"
- 用户询问 Polymarket 具体市场
- 用户想要市场价格、订单簿或价格历史

---

## 核心概念

| 概念 | 说明 |
|------|------|
| **Events** | 包含一个或多个 Markets（1:多关系） |
| **Markets** | 二元结果，Yes/No 价格在 0.00-1.00 之间 |
| **价格=概率** | 价格 0.65 表示市场认为 65% 可能 |
| **outcomePrices** | JSON编码数组，如 `["0.80", "0.20"]` |
| **clobTokenIds** | JSON编码数组，两个token ID [Yes, No] |
| **conditionId** | 十六进制字符串，用于价格历史查询 |
| **Volume** | 以 USDC（美元）计 |

---

## 三个公共API

| API | 地址 | 用途 |
|-----|------|------|
| **Gamma API** | `gamma-api.polymarket.com` | 发现、搜索、浏览 |
| **CLOB API** | `clob.polymarket.com` | 实时价格、订单簿、历史 |
| **Data API** | `data-api.polymarket.com` | 交易、未平仓头寸 |

---

## 典型工作流程

```
1. 使用 Gamma API 的 public-search 端点搜索
2. 解析响应 — 提取事件及其嵌套的市场
3. 展示市场问题、当前价格（百分比）、交易量
4. 如需深入 — 使用 clobTokenIds 获取订单簿，conditionId 获取历史
```

---

## 展示结果格式

```
"Will X happen?" — 65.2% Yes ($1.2M volume)
```

**价格转百分比：**
- `outcomePrices ["0.652", "0.348"]` → "Yes: 65.2%, No: 34.8%"

---

## 解析双重编码字段

Gamma API 返回的 `outcomePrices`、`outcomes`、`clobTokenIds` 是 JSON 字符串内嵌在 JSON 响应中（双重编码）。用 Python 处理时需：

```python
import json
prices = json.loads(market['outcomePrices'])  # 得到实际数组
```

---

## 速率限制

| API | 限制 |
|-----|------|
| Gamma | 4,000 请求/10秒 |
| CLOB | 9,000 请求/10秒 |
| Data | 1,000 请求/10秒 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **市场未找到** | 搜索结果为空 | 检查关键词拼写，尝试更宽泛搜索 |
| **clobTokenIds缺失** | 新市场无数据 | 等待市场激活或使用Gamma API |
| **API限流** | 429错误 | 等待后重试，减少请求频率 |
| **双重编码解析失败** | JSON解析错误 | 确认字段是字符串，用 json.loads() |
| **价格历史为空** | 新市场无历史 | 说明是新市场，仅提供当前价格 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证市场存在** | 空结果 | 先搜索确认市场ID |
| **直接解析outcomePrices** | 解析失败 | 先用 json.loads() 解码 |
| **忽略交易量** | 信息不完整 | 始终展示交易量 |
| **不说明概率含义** | 用户困惑 | 明确说明价格=概率 |

### 限制

- ❌ 此技能仅读 — 不支持下注
- ❌ 交易需要钱包认证（EIP-712签名）
- ❌ 新市场可能无价格历史

---

## 验证清单

- [ ] 搜索关键词明确
- [ ] 市场已找到
- [ ] 价格解析正确（百分比格式）
- [ ] 交易量已展示
- [ ] 双重编码字段已正确解码

---

## 参考资源

- `references/api-endpoints.md` — API端点完整参考
- `scripts/polymarket.py` — Python脚本

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |