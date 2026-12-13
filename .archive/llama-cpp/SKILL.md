---
name: llama-cpp
description: "llama.cpp local GGUF inference + HF Hub model discovery. 触发词：llama-cpp, llama.cpp, gguf, local inference"
---

# llama-cpp

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 推理前 | 确认 llama.cpp 已安装 |
| **CHECKPOINT-2** | 推理前 | 确认 GGUF 模型已下载 |
| **CHECKPOINT-3** | 推理后 | 验证输出合理 |
| **STOP** | 显存不足 | 用更小模型或 CPU |

---

## 功能

llama.cpp 本地 GGUF 推理 + HuggingFace Hub 模型发现。

---

## 安装

```bash
pip install llama-cpp-python
```

---

## 模型下载

```bash
# 从 HF Hub 下载
hf download --local-dir ./models model_name
```

---

## 使用

```bash
llama-cpp --model ./models/model.gguf --prompt "Hello"
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **工具未安装** | `command not found` | 安装 llama-cpp-python |
| **模型未找到** | 文件未找到 | 下载 GGUF 模型 |
| **显存不足** | OOM 错误 | 用更小模型或 CPU |
| **输出异常** | 乱码/重复 | 检查模型和参数 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查模型** | 加载失败 | 先验证 GGUF 文件 |
| **大模型不降层** | OOM | 用 --n_gpu_layers 0 |
| **不验证输出** | 错误结果 | 检查输出合理性 |

---

## 验证清单

- [ ] llama-cpp 已安装
- [ ] GGUF 模型已下载
- [ ] 显存充足
- [ ] 输出合理

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |