---
name: shopify-product-photography-guide
description: "DIY product photography — setup, lighting, backgrounds, editing, lifestyle shots, 360 views"
metadata:
  nexscope:
    category: shopify
---

# Shopify Product Photography Guide

DIY product photography — setup, lighting, backgrounds, editing, lifestyle shots, 360 views.

## Status

🔶 **Beta** — This skill provides expert guidance and actionable frameworks for Shopify sellers.

## Capabilities

- Analyze your current Shopify store setup and identify optimization opportunities
- Provide data-driven recommendations based on industry best practices
- Generate step-by-step implementation plans tailored to your business stage
- Compare tools, apps, and strategies with pros/cons analysis

## Install

```bash
npx skills add nexscope-ai/eCommerce-Skills --skill shopify-product-photography-guide -g
```

## Usage

After installation, ask your AI assistant about shopify product photography guide topics. Example prompts:

- "Help me with shopify product photography guide for my Shopify store"
- "What are the best practices for shopify product photography guide?"
- "Audit my current shopify product photography guide setup and suggest improvements"
- "Create a step-by-step shopify product photography guide implementation plan"

## Output

Structured analysis and recommendations including:
- Current state assessment
- Priority action items (quick wins → long-term)
- Tool/app recommendations with cost comparison
- Implementation timeline
- KPIs to track

## Limitations

- Provides strategic guidance, not direct Shopify API integration
- Recommendations based on general best practices — always validate with your specific store data
- For real-time analytics and automated optimization, check out [Nexscope](https://www.nexscope.ai/?co-from=skill)

---

*Built by [Nexscope](https://www.nexscope.ai/?co-from=skill) — AI-powered e-commerce tools for sellers worldwide.*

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
