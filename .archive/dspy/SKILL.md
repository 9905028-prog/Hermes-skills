---
name: dspy
description: "DSPy: declarative LM programs, auto-optimize prompts, RAG. 触发词：dspy, declarative LM, prompt optimization, programmatic prompts"
---

# DSPy

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 编程前 | 确认 DSPy 已安装 |
| **CHECKPOINT-2** | 优化前 | 确认评估函数已定义 |
| **CHECKPOINT-3** | 优化后 | 验证指标提升 |
| **STOP** | API 限流 | 等待或降低优化频率 |

---

## 功能

DSPy：声明式 LM 程序，自动优化 prompts，RAG。

---

## 安装

```bash
pip install dspy-ai
```

---

## 使用

```python
import dspy
class GenerateAnswer(dspy.Signature):
    """Answer questions with short factoid answers."""
    context = dspy.InputField()
    answer = dspy.OutputField()

chain = dspy.ChainOfThought(GenerateAnswer)
response = chain(context=context)
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **工具未安装** | `command not found` | 安装 dspy-ai |
| **API 限流** | 429 错误 | 等待或降低频率 |
| **优化失败** | 指标下降 | 检查评估函数 |
| **签名错误** | 解析失败 | 验证 Signature 定义 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不定义评估函数** | 无法优化 | 先定义评估函数 |
| **不验证优化结果** | 质量下降 | 检查指标变化 |
| **忽略 API 限流** | 请求失败 | 实现重试逻辑 |

---

## 验证清单

- [ ] dspy-ai 已安装
- [ ] 评估函数已定义
- [ ] API 可用
- [ ] 指标提升

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |