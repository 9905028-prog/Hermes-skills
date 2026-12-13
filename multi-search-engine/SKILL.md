---
name: multi-search-engine
description: Multi search engine integration with 16+ engines (7 CN + 9 Global). Tavily, Bing, Brave, DDGS, Exa, etc. Triggers: multi search, 多引擎搜索, search fallback
version: "1.0.0"
category: research
tags: [search, multi-engine, fallback, tavily]
author: Hermes Agent
license: MIT
---

# Multi Search Engine

集成 16+ 搜索引擎，支持国内和国际平台。

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 引擎可用性 | 所有引擎不可用 → 报告错误 |
| Phase 2 | 结果验证 | 返回空结果 → 切换引擎重试 |
| Phase 3 | 去重验证 | 结果重复率 > 50% → 调整搜索策略 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| API 限流 | HTTP 429 | 等待后重试，降低频率 |
| 引擎超时 | > 30s 无响应 | 切换到下一个引擎 |
| 结果为空 | 0 条返回 | 放宽关键词或换引擎 |
| 反爬拦截 | 验证码/403 | 添加延迟，轮换 User-Agent |
| 搜索引擎不可用 | check_fn 返回 False | 配置 API key 或换后端 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 不验证搜索结果 | 检查返回数量和格式 |
| 单引擎死磕 | 设置 fallback 链 |
| 忽略速率限制 | 添加延迟和重试机制 |

## 验证清单

- [ ] 至少一个引擎可用
- [ ] 搜索结果非空
- [ ] 结果已去重
- [ ] 来源可信

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-09-06 | 初始版本 |
