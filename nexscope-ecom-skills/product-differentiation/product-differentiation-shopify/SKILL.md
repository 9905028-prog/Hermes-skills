---
name: product-differentiation-shopify
version: 1.0.0
author: Nexscope AI
description: "Shopify/DTC product differentiation strategy tool. Analyze competitor stores, extract pain points from reviews, identify brand positioning opportunities, and generate actionable differentiation strategies. Includes DTC-specific metrics like CAC, LTV, and brand story analysis. No API key required."
metadata: {"nexscope":{"emoji":"🎯","category":"ecommerce"}}
---

# Product Differentiation — Shopify/DTC 🎯

Develop winning product differentiation strategies for Shopify and DTC brands.

## Installation

```bash
npx skills add nexscope-ai/eCommerce-Skills --skill product-differentiation-shopify -g
```

## Features

- **Competitor Matrix** — Side-by-side store comparison
- **Pain Point Mining** — Extract issues from competitor reviews
- **USP Extraction** — Identify brand differentiators
- **Brand Positioning** — Market positioning strategy
- **Value Proposition** — Unique value messaging
- **Action Plan** — Prioritized improvement roadmap

## DTC-Specific Analysis

| Dimension | Method | Output |
|-----------|--------|--------|
| Brand Story | Narrative analysis | Story gaps |
| Price Position | Price-value mapping | Positioning quadrant |
| Visual Identity | Design comparison | Differentiation opportunities |
| Social Proof | Review/UGC analysis | Trust signals |
| Ad Creative | Ad copy analysis | Messaging gaps |

## Progressive Analysis Levels

| Level | Required Data | Unlocked Analysis |
|-------|---------------|-------------------|
| **L1 Basic** | Store info | Basic comparison matrix |
| **L2 Pain Points** | + Competitor reviews | Pain point analysis |
| **L3 USP** | + Your reviews | Selling point extraction |
| **L4 Complete** | + Ad/social data | Full strategy & action plan |

## Usage

### Interactive Mode

```bash
python3 scripts/analyzer.py
```

### With Parameters

```bash
python3 scripts/analyzer.py '{
  "your_store": "yourbrand.com",
  "competitors": ["competitor1.com", "competitor2.com"],
  "category": "Skincare"
}'
```

## Output Example

```
🎯 Shopify/DTC Differentiation Report

Brand: YourBrand
Category: Skincare
Competitors Analyzed: 3

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 COMPETITOR COMPARISON

Attribute       | You  | Comp A | Comp B | Comp C
─────────────────────────────────────────────────
Price Point     | $$   | $$$    | $      | $$
Brand Story     | ⭐⭐  | ⭐⭐⭐  | ⭐     | ⭐⭐
Social Proof    | 500  | 2000   | 100    | 800
Free Shipping   | $50+ | $75+   | $25+   | None
Subscription    | ✅   | ✅     | ❌     | ✅

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

😤 TOP PAIN POINTS (competitor reviews)

1. 🔴 Expensive shipping (mentioned 42x)
2. 🔴 Slow delivery (mentioned 35x)
3. 🟡 Inconsistent quality (mentioned 22x)
4. 🟡 Poor customer service (mentioned 18x)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✨ DIFFERENTIATION OPPORTUNITIES

1. ⭐ Lower free shipping threshold
2. ⭐ Stronger brand story/mission
3. ⭐ Better customer service messaging
4. ⭐ Quality guarantee program

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 ACTION PLAN

Priority | Action                    | Impact
─────────────────────────────────────────────
HIGH     | Revamp brand story page   | +20% CVR
HIGH     | Add quality guarantee     | +15% trust
MEDIUM   | Lower free ship threshold | +10% AOV
LOW      | Launch referral program   | +5% LTV
```

## DTC Strategy Framework

```
Competitor Store Analysis
      ↓
Review & UGC Mining
      ↓
Brand Story Gap Analysis
      ↓
Value Proposition Development
      ↓
Positioning Strategy
      ↓
Action Plan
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
