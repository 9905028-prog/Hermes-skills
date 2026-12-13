---
name: amazon-review-checker
version: 1.0.0
description: "Amazon review authenticity analyzer. Detect fake reviews, suspicious patterns, and rating manipulation. Includes time clustering detection, content similarity analysis, rating distribution checks, and verified purchase validation. Progressive analysis with L1-L4 depth levels. No API key required."
metadata: {"nexscope":{"emoji":"🔍","category":"ecommerce"}}
---

# Amazon Review Checker 🔍

Review authenticity analyzer — detect fake reviews, suspicious patterns, and rating manipulation.

## Installation

```bash
npx skills add nexscope-ai/eCommerce-Skills --skill amazon-review-checker -g
```

## Features

- **Authenticity Score** — 0-100 comprehensive rating
- **Suspicious Pattern Detection** — Time clustering, content similarity, rating anomalies
- **Fake Review Flagging** — Mark high-risk reviews with explanations
- **Progressive Analysis** — More data = deeper insights

## Progressive Analysis Levels

| Level | Required Data | Unlocked Analysis |
|-------|---------------|-------------------|
| **L1 Basic** | Review content | Similarity, length, keywords |
| **L2 Advanced** | + Review date | Time clustering detection |
| **L3 Deep** | + Star rating | Rating distribution analysis |
| **L4 Complete** | + VP status | Verified purchase validation |

## Detection Dimensions

| Dimension | Weight | Method |
|-----------|--------|--------|
| Time Clustering | 25% | Sliding window + burst detection |
| Content Similarity | 20% | N-gram + Jaccard similarity |
| Rating Distribution | 20% | Chi-square test vs natural distribution |
| VP Ratio | 15% | Compare to category benchmark |
| Review Length | 5% | Entropy analysis |
| Suspicious Keywords | 5% | Keyword pattern matching |

## Risk Levels

| Score | Level | Description |
|-------|-------|-------------|
| 70-100 | ✅ Low Risk | Reviews appear authentic |
| 50-69 | ⚠️ Medium Risk | Some concerns found |
| 30-49 | 🔴 High Risk | Multiple red flags |
| 0-29 | 💀 Critical | Likely mass fake reviews |

## Usage

### Method 1: Paste Reviews

Paste reviews directly in conversation:

```
Check these reviews:

5 stars - Great product! Works perfectly.
5 stars - Amazing! Best purchase ever.
1 star - Not as described.
```

### Method 2: JSON Input

```bash
python3 scripts/analyzer.py '[
  {"content": "Great product!", "rating": 5, "date": "2024-01-15", "verified_purchase": true},
  {"content": "Amazing!", "rating": 5, "date": "2024-01-15", "verified_purchase": false}
]'
```

### Method 3: Demo Mode

```bash
python3 scripts/analyzer.py --demo
```

## Output Example

```
📊 Review Authenticity Report

ASIN: B08XXXXX
Reviews: 10
Analysis Level: L4

━━━━━━━━━━━━━━━━━━━━━━━━

Authenticity Score: 66/100 ⚠️

Medium Risk - Some concerns found.

━━━━━━━━━━━━━━━━━━━━━━━━

Detection Dimensions

🔴 Time Clustering: 70/100
   Max 6 reviews within 48h

✅ Content Similarity: 24/100
   Found 0 highly similar review groups

━━━━━━━━━━━━━━━━━━━━━━━━

High-Risk Reviews (Top 3)

1. Risk 75% - "Perfect!"
   Reason: Too short, non-VP, templated 5-star

🔍 Want more accurate analysis? Add:
• Reviewer info → Unlock "Account Profile Analysis"
```

## Interaction Flow

```
User Input (any format)
        ↓
Smart field detection
        ↓
Analyze with available data
        ↓
Results + depth suggestions
        ↓
User continues or ends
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
