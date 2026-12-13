---
name: product-differentiation-tiktok
version: 1.0.0
author: Nexscope AI
description: "TikTok Shop product differentiation strategy tool. Analyze viral product trends, competitor affiliate strategies, content performance, and identify differentiation opportunities. Includes TikTok-specific metrics like engagement rate, viral potential, and creator collaboration insights. No API key required."
metadata: {"nexscope":{"emoji":"🎯","category":"ecommerce"}}
---

# Product Differentiation — TikTok Shop 🎯

Develop winning product differentiation strategies for TikTok Shop.

## Installation

```bash
npx skills add nexscope-ai/eCommerce-Skills --skill product-differentiation-tiktok -g
```

## Features

- **Competitor Matrix** — Side-by-side product comparison
- **Viral Analysis** — Trending product patterns
- **Pain Point Mining** — Extract issues from reviews/comments
- **USP Extraction** — Identify unique selling points
- **Creator Strategy** — Affiliate collaboration insights
- **Action Plan** — Prioritized improvement roadmap

## TikTok-Specific Analysis

| Dimension | Method | Output |
|-----------|--------|--------|
| Viral Potential | Trend analysis | Virality score |
| Content Style | Video analysis | Hook patterns |
| Creator Fit | Niche matching | Ideal creators |
| Price Sweet Spot | Impulse buy analysis | Optimal pricing |
| Comment Sentiment | Comment NLP | Pain points |

## Progressive Analysis Levels

| Level | Required Data | Unlocked Analysis |
|-------|---------------|-------------------|
| **L1 Basic** | Product info | Basic comparison |
| **L2 Viral** | + Competitor content | Viral pattern analysis |
| **L3 Engagement** | + Comments/reviews | Sentiment analysis |
| **L4 Complete** | + Sales data | Full strategy & action plan |

## Usage

### Interactive Mode

```bash
python3 scripts/analyzer.py
```

### With Parameters

```bash
python3 scripts/analyzer.py '{
  "your_product": "Wireless Earbuds",
  "competitors": ["shop_id_1", "shop_id_2"],
  "category": "Electronics"
}'
```

## Output Example

```
🎯 TikTok Shop Differentiation Report

Product: Wireless Earbuds
Category: Electronics
Competitors Analyzed: 3

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 COMPETITOR COMPARISON

Attribute       | You  | Comp A | Comp B | Comp C
─────────────────────────────────────────────────
Price           | $25  | $20    | $30    | $18
Affiliate Rate  | 15%  | 20%    | 10%    | 25%
Avg Views       | 50K  | 200K   | 30K    | 150K
Engagement      | 5%   | 8%     | 3%     | 7%
Review Score    | 4.5  | 4.2    | 4.6    | 4.0

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔥 VIRAL PATTERNS (top performers)

1. Unboxing ASMR hooks
2. "You need this" format
3. Before/after demos
4. Creator authenticity

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

😤 TOP PAIN POINTS (from comments)

1. 🔴 Battery not as claimed (mentioned 45x)
2. 🔴 Sound quality issues (mentioned 32x)
3. 🟡 Shipping delays (mentioned 28x)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✨ DIFFERENTIATION OPPORTUNITIES

1. ⭐ Honest battery claims (build trust)
2. ⭐ Sound demo in content
3. ⭐ Fast shipping highlight
4. ⭐ Higher affiliate rate for top creators

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 ACTION PLAN

Priority | Action                    | Impact
─────────────────────────────────────────────
HIGH     | Create ASMR unboxing      | +50% views
HIGH     | Partner with nano-creators | +30% sales
MEDIUM   | Increase affiliate rate   | +20% reach
LOW      | Add comparison content    | +10% CVR
```

## TikTok Strategy Framework

```
Competitor Product Analysis
      ↓
Viral Content Pattern Mining
      ↓
Comment/Review Sentiment
      ↓
Creator Strategy Development
      ↓
Content Differentiation Plan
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
