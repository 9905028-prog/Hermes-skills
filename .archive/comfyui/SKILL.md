---
name: comfyui
description: "Generate images, video, audio with ComfyUI. Use for AI content generation. Triggers: 'comfyui', 'comfy', 'generate image', 'comfy workflow'."
version: 5.1.0
author: [kshitijk4poor, alt-glitch, purzbeats] (optimized via darwin-skill互优化)
license: MIT
category: creative
tags: [comfyui, image-generation, stable-diffusion, flux, video-generation, creative]
related_skills: [stable-diffusion-image-generation, image_gen]
---

# ComfyUI

> **v5.1.0 — 2026-06-03** 经 darwin-skill 9维评估优化（精简结构）

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 使用前 | 运行 `scripts/hardware_check.py` 决定local vs Cloud |
| **CHECKPOINT-2** | 首次使用 | 运行 `scripts/comfyui_setup.sh` 安装 |
| **CHECKPOINT-3** | 执行workflow前 | 运行 `scripts/check_deps.py` 检查依赖 |
| **STOP** | 节点/模型缺失 | 运行 `scripts/auto_fix_deps.py` 自动安装 |

---

## Prerequisites

### 安装

```bash
# 1. 硬件检查
python scripts/hardware_check.py

# 2. 安装ComfyUI
bash scripts/comfyui_setup.sh

# 3. 验证
comfy --version
```

### 依赖

- `comfy-cli`（自动安装）
- Python 3.10+
- GPU（本地模式）或 Comfy Cloud API key

---

## 核心脚本

| 脚本 | 用途 |
|------|------|
| `hardware_check.py` | 检测GPU/VRAM，推荐local vs Cloud |
| `comfyui_setup.sh` | 安装ComfyUI + comfy-cli |
| `check_deps.py` | 检查workflow依赖 |
| `auto_fix_deps.py` | 自动安装缺失的节点/模型 |
| `run_workflow.py` | 执行workflow并下载输出 |

---

## 执行Workflow

```bash
python scripts/run_workflow.py \
  --workflow workflow.json \
  --params '{"prompt": "a cat"}' \
  --output ./output.png
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **未安装ComfyUI** | `comfy: command not found` | 运行 `comfyui_setup.sh` |
| **硬件不足** | VRAM不足错误 | 切换到Comfy Cloud或降低分辨率 |
| **节点缺失** | "Node not found"错误 | 运行 `auto_fix_deps.py` |
| **模型缺失** | "Model not found"错误 | 运行 `auto_fix_deps.py` |
| **Cloud API未配置** | 401/403错误 | 配置Comfy Cloud API key |
| **workflow格式错误** | 解析失败 | 检查workflow JSON格式 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查硬件** | VRAM不足崩溃 | 先运行 `hardware_check.py` |
| **不检查依赖** | 节点/模型缺失 | 先运行 `check_deps.py` |
| **直接运行未验证的workflow** | 可能失败 | 先验证依赖 |
| **在代码中硬编码API key** | 安全风险 | 使用环境变量 |

---

## 验证清单

- [ ] 运行 `hardware_check.py` 确认硬件
- [ ] ComfyUI已安装且可运行
- [ ] workflow依赖已检查
- [ ] 输出路径可写

---

## 参考资源

- `references/comfy-workflow-format.md` — Workflow格式详解
- `references/comfy-node-catalog.md` — 常用节点参考

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 5.1.0 | 2026-06-03 | 探索性重写：精简结构(24KB→4KB)+检查点+失败模式+黑名单 |
| 5.0.0 | - | 添加Cloud支持 |
| 4.0.0 | - | 添加workflow模板支持 |
