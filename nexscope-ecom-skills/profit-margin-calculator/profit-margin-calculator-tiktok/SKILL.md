---
name: profit-margin-calculator-tiktok
version: 1.0.0
description: "TikTok Shop profit margin calculator for sellers. Calculate cost breakdowns including affiliate commissions, platform fees, and FBT costs. Includes return rate analysis for impulse buying patterns. No API key required."
metadata: {"nexscope":{"emoji":"💰","category":"ecommerce"}}
---

# Profit Margin Calculator — TikTok Shop 💰

Calculate product profitability for TikTok Shop sellers — cost breakdowns, profit margins, and affiliate commission analysis.

## Installation

```bash
npx skills add nexscope-ai/eCommerce-Skills --skill profit-margin-calculator-tiktok -g
```

## Cost Components

| Cost Item | Description | Notes |
|-----------|-------------|-------|
| Product Cost | FOB purchase price | - |
| Inbound Shipping | To FBT warehouse | - |
| FBT Fulfillment | Fulfillment by TikTok | Optional |
| **Platform Fee** | 5% | Lower ✅ |
| **Affiliate Commission** | 10-30% | Main cost ⚠️ |
| Advertising | TikTok Ads | - |
| Return Cost | Higher return rate | 5-15% |

## TikTok Characteristics

- **Low platform fee**: Only 5%
- **High affiliate commission**: 10-30%, main cost driver
- **High return rate**: Impulse buying, 5-15% returns
- **Short viral cycle**: Need fast inventory turnover

## Usage

```bash
python3 scripts/calculator.py

python3 scripts/calculator.py '{"selling_price": 19.99, "creator_commission_rate": 0.15, "product_cost": 5}'
```

## Output Example

```
💰 **TikTok Shop Profit Analysis Report**

Selling Price         $19.99   100.0%
────────────────────────────────────────
Product Cost          -$5.00    25.0%
FBT Fulfillment       -$3.50    17.5%
Platform Fee (5%)     -$1.00     5.0%
Affiliate Commission  -$3.00    15.0%  ⬅️ Main cost
...
────────────────────────────────────────
Net Profit            $4.54    22.7%
```

## TikTok Fee Structure

| Fee Type | Rate | Notes |
|----------|------|-------|
| Platform Fee | 5% | Lower than Amazon |
| Affiliate Commission | 10-30% | Varies by influencer tier |
| FBT Fulfillment | ~$3-5/order | Similar to FBA |
| Return Processing | ~$2-3/return | Higher return rate |

## Key Considerations

1. **Affiliate costs are variable** — Top influencers demand higher rates
2. **Plan for returns** — Budget 5-15% return rate
3. **Fast turnover needed** — Viral products have short cycles
4. **Lower platform fees** — 5% vs Amazon's 8-15%

## vs Amazon

| Item | Amazon | TikTok |
|------|--------|--------|
| Platform fee | 8-15% | 5% |
| Affiliate | N/A | 10-30% |
| Return rate | 5-10% | 5-15% |
| Traffic | Search | Content |

---

**Part of [Nexscope AI](https://www.nexscope.ai/?co-from=skill) — AI tools for e-commerce sellers.**

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 参数/输入确认完成 | 输入无效 → 停止，要求用户澄清 |
| Phase 2 | 核心操作执行完成 | 执行失败 → 触发 fallback 路径 |
| Phase 3 | 输出/结果交付 | 输出为空或异常 → 停止，报告错误 |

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
