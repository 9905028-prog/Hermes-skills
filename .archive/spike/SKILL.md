---
name: spike
description: "Throwaway experiments to validate an idea before build. Use for feasibility validation. Triggers: 'spike', 'prototype', 'experiment', 'feasibility', 'proof of concept'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: software-development
tags: [spike, prototype, experiment, feasibility, throwaway, exploration, research, planning, mvp, proof-of-concept]
related_skills: [sketch, writing-plans, subagent-driven-development, plan]
---

# Spike

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 分解前 | 确认用户想法可分解为2-5个可行性问题 |
| **CHECKPOINT-2** | 执行前 | 确认每个spike有明确的可观察输出 |
| **CHECKPOINT-3** | 完成前 | 汇总所有spike结果给出verdict |
| **STOP** | 问题不可观察 | 重新定义spike问题 |

---

## 核心方法

```
decompose  →  research  →  build  →  verdict
   ↑__________________________________________↓
                  iterate on findings
```

---

## 何时使用

- 用户想 "feel out an idea" 再commit到真实构建
- 验证可行性、比较方案、发现研究无法回答的未知

### 何时不使用

- 答案可从文档/代码读取 → 直接research，不build
- 工作是production路径 → 用 `writing-plans` / `plan`
- 想法已验证 → 直接implementation

---

## 分解

将用户想法分解为 **2-5个独立可行性问题**。每个问题是一个spike。

### Spike表格

| # | Spike | Validates (Given/When/Then) | Risk |
|---|-------|----------------------------|------|
| 001 | websocket-streaming | Given a WS connection, when LLM streams tokens, then client receives chunks < 100ms | High |
| 002a | pdf-parse-pdfjs | Given a multi-page PDF, when parsed with pdfjs, then structured text is extractable | Medium |
| 002b | pdf-parse-camelot | Given a multi-page PDF, when parsed with camelot, then structured text is extractable | Medium |

### Spike类型

- **standard** — 一种方案回答一个问题
- **comparison** — 同一问题，不同方案（共享编号，字母后缀 `a`/`b`/`c`）

### 好spike问题

具体可行性 + 可观察输出。

### 坏spike问题

太宽泛、无观察输出、或只是"read the docs about X"。

### 按风险排序

最可能杀死想法的spike先运行。

---

## 执行

### 1. Research

```bash
web_search(query="websocket streaming latency benchmarks")
web_extract(urls=["https://..."])
```

### 2. Build

```python
# 编写最小可运行代码
write_file(path="spike_websocket.py", content=...)
terminal(command="python spike_websocket.py")
```

### 3. Verdict

汇总所有spike结果，给出明确结论：

```
Verdict: WebSocket streaming is feasible with < 100ms latency using library X.
Recommendation: Proceed with implementation using approach 001.
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **spike问题不可观察** | 无法验证结果 | 重新定义spike问题 |
| **spike范围太大** | 无法在合理时间完成 | 拆分为更小的spike |
| **未排序风险** | 高風險spike最后运行 | 按风险排序 |
| **无明确verdict** | 结论模糊 | 给出明确结论 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **spike问题太宽泛** | 无法验证 | 定义具体可观察输出 |
| **不排序风险** | 浪费时间 | 高風險先运行 |
| **无明确结论** | 用户无法决策 | 给出明确verdict |

---

## 验证清单

- [ ] 分解为2-5个可行性问题
- [ ] 每个spike有明确可观察输出
- [ ] 按风险排序
- [ ] 汇总给出明确verdict

---

## 参考资源

- `references/spike-patterns.md` — Spike模式
- `references/spike-examples.md` — 示例

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
