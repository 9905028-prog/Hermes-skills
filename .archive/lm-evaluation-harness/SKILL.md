---
name: lm-evaluation-harness
description: "Run LM evaluation harness for model benchmarking. 触发词：lm eval, evaluation harness, model benchmark, lm-eval"
---

# LM Evaluation Harness

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 评估前 | 确认模型已加载 |
| **CHECKPOINT-2** | 评估前 | 确认评估任务已选择 |
| **CHECKPOINT-3** | 评估后 | 验证结果合理 |
| **STOP** | 显存不足 | 降低 batch size |

---

## 功能

运行 LM evaluation harness 进行模型基准测试。

---

## 安装

```bash
pip install lm-eval
```

---

## 使用

```bash
lm_eval --model hf --model_args pretrained=model_name --tasks task_name
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **模型加载失败** | 404/权限错误 | 检查模型 ID 和权限 |
| **显存不足** | OOM 错误 | 降低 batch size 或用 --device cpu |
| **任务不存在** | 任务未找到 | 检查任务名称 |
| **结果异常** | 分数不合理 | 检查配置和任务 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查模型可用性** | 加载失败 | 先验证模型可访问 |
| **大模型不降 batch** | OOM | 用 --batch_size 1 |
| **不验证结果** | 错误基准 | 检查分数合理性 |

---

## 验证清单

- [ ] 模型已加载
- [ ] 任务选择正确
- [ ] 显存充足
- [ ] 结果合理

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |