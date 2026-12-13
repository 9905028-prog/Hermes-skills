---
name: huggingface-hub
description: "HuggingFace hf CLI: search/download/upload models and datasets. Use for ML model management. Triggers: 'huggingface', 'hf hub', 'download model', 'upload model', 'hf cli'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: mlops
tags: [HuggingFace, Models, Datasets, ML, CLI, Hub]
homepage: https://huggingface.co/docs/hub
related_skills: [mlops, llama-cpp]
---

# HuggingFace Hub CLI

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 操作前 | 确认 `huggingface-cli` 已安装 |
| **CHECKPOINT-2** | 上传/私有操作前 | 确认已登录HuggingFace |
| **CHECKPOINT-3** | 下载前 | 确认模型/数据集ID正确 |
| **STOP** | 未登录 | 运行 `huggingface-cli login` |

---

## Prerequisites

### 安装

```bash
pip install huggingface_hub
# 或
pip install --upgrade huggingface_hub
```

### 验证

```bash
huggingface-cli --version
```

---

## 认证

### 登录

```bash
huggingface-cli login
```

按提示输入token（从 https://huggingface.co/settings/tokens 获取）。

### 验证登录状态

```bash
huggingface-cli whoami
```

### 注销

```bash
huggingface-cli logout
```

---

## 常用操作

### 搜索模型

```bash
huggingface-cli search model "text generation" --limit 5
huggingface-cli search model "llama" --sort downloads
```

### 下载模型

```bash
# 下载整个仓库
huggingface-cli download meta-llama/Llama-2-7b --local-dir ./llama-2-7b

# 下载特定文件
huggingface-cli download meta-llama/Llama-2-7b --include "model*.safetensors"

# 使用token下载私有模型
huggingface-cli download owner/private-model --token $HF_TOKEN
```

### 上传模型

```bash
# 创建仓库（如不存在）
huggingface-cli repo create my-model --private

# 上传文件
huggingface-cli upload my-model ./local-folder --folder

# 上传单个文件
huggingface-cli upload my-model ./model.safetensors --file model.safetensors
```

### 数据集操作

```bash
# 下载数据集
huggingface-cli download datasets/squad --local-dir ./squad

# 上传数据集
huggingface-cli upload datasets/my-dataset ./data --folder
```

---

## LFS大文件

对于大文件（>50MB），使用Git LFS：

```bash
# 配置LFS
git lfs install

# 跟踪大文件
git lfs track "*.safetensors"
git lfs track "*.bin"
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未登录** | 401 Unauthorized | 运行 `huggingface-cli login` |
| **模型ID错误** | 404 Not Found | 验证模型ID |
| **权限不足** | 403 Forbidden | 检查token权限 |
| **LFS配置缺失** | 大文件上传失败 | 配置git lfs |
| **网络超时** | 下载失败 | 重试或使用镜像 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证登录状态** | 认证失败 | 先 `huggingface-cli whoami` |
| **不检查模型ID** | 404错误 | 先搜索确认ID |
| **不配置LFS** | 大文件上传失败 | 先 `git lfs install` |
| **在代码中硬编码token** | 安全风险 | 使用环境变量 |

---

## 验证清单

- [ ] `huggingface-cli --version` 显示版本
- [ ] `huggingface-cli whoami` 显示用户
- [ ] 模型/数据集ID正确
- [ ] Token权限足够（如需要）

---

## 参考资源

- `references/hf-cli-commands.md` — CLI命令参考
- `references/hf-token-scopes.md` — Token scopes

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
