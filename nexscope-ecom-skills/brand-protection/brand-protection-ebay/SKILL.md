---
name: brand-protection-ebay
version: 1.0.0
description: "eBay brand protection toolkit. Detect unauthorized sellers, counterfeits, and VeRO violations. Includes price monitoring, trademark abuse detection, VeRO complaint templates, and enforcement guides. No API key required."
metadata: {"nexscope":{"emoji":"🛡️","category":"ecommerce"}}
---

# Brand Protection — eBay 🛡️

Protect your brand from unauthorized sellers and counterfeits on eBay.

## Installation

```bash
npx skills add nexscope-ai/eCommerce-Skills --skill brand-protection-ebay -g
```

## Features

- **Unauthorized Seller Detection** — Find sellers without authorization
- **Price Monitoring** — MAP violation alerts
- **Counterfeit Signals** — Feedback-based fake detection
- **Trademark Abuse** — Listing title/description infringement
- **VeRO Complaint Templates** — eBay's rights owner program
- **Enforcement Guide** — Step-by-step takedown process

## eBay-Specific Detection

| Dimension | Method | Risk Level |
|-----------|--------|------------|
| Unauthorized Sellers | Seller ID monitoring | 🔴 High |
| Price Violations | Below MAP detection | 🔴 High |
| Counterfeit | Feedback keyword analysis | 🔴 High |
| Trademark | Title pattern matching | ⚠️ Medium |

## Risk Levels

| Level | Description | Action |
|-------|-------------|--------|
| 🔴 High | Immediate threat | File VeRO within 24h |
| ⚠️ Medium | Potential concern | Monitor and investigate |
| ✅ Low | Normal activity | Continue monitoring |

## Input Configuration

```json
{
  "brand_name": "YourBrand",
  "trademark_number": "US12345678",
  "vero_enrolled": true,
  "authorized_sellers": ["seller_id_1", "seller_id_2"],
  "protected_item_ids": ["123456789012"],
  "min_price": 29.99
}
```

## Usage

### Detection

```bash
python3 scripts/detector.py
```

### Generate Complaint Templates

```bash
# VeRO complaint
python3 scripts/templates.py vero

# Cease & Desist letter
python3 scripts/templates.py cease-desist

# Test buy guide
python3 scripts/templates.py testbuy
```

## Output Example

```
🛡️ eBay Brand Protection Report

Brand: YourBrand
Items Monitored: 8
Analysis Date: 2024-01-15

━━━━━━━━━━━━━━━━━━━━━━━━

🔴 HIGH RISK ALERTS

Item: 123456789012
├── Unauthorized seller detected
├── Price: $15.99 (MAP: $29.99)
└── Action: File VeRO complaint

━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ COUNTERFEIT SIGNALS

Feedback mentioning "fake": 3
Feedback mentioning "not genuine": 2
Recommendation: Order test buy
```

## VeRO Program

eBay's Verified Rights Owner Program allows brand owners to:
- Report counterfeit listings
- Remove trademark violations
- Protect intellectual property

## Action Workflow

```
Monitor Listings
      ↓
Detect Violation
      ↓
Collect Evidence
      ↓
File VeRO Complaint
      ↓
Track Removal
```

---

**Part of [Nexscope AI](https://www.nexscope.ai/?co-from=skill) — AI tools for e-commerce sellers.**
## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 命令/工具不可用 | command not found / exit != 0 | 降级到替代命令；仍失败则报告用户 |
| 网络/API 请求超时 | timeout / connection refused | 重试 2 次（指数退避）；仍失败则返回错误摘要 |
| 文件/路径不存在 | FileNotFoundError | 确认路径或提示用户手动创建 |
| 输出为空/异常 | 结果长度 < 阈值 / 格式不对 | 重新执行 + 检查参数；仍异常则停止 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 未确认输入就执行有副作用的命令 | 先展示将要执行的命令，确认后再执行 |
| 忽略失败信号继续执行 | 遇到非零 exit code 立即停止 |
| 使用模糊/软化措辞描述操作步骤 | 使用具体命令、具体参数、具体路径 |

## 验证清单

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-08-01 | 批量补充：检查点/失败模式/黑名单/验证清单/版本历史 |
