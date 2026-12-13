---
name: audiocraft
description: "AudioCraft (MusicGen, AudioGen) for audio generation. 触发词：audiocraft, musicgen, audio generation, text to audio"
---

# AudioCraft

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 生成前 | 确认 Audiocraft 已安装 |
| **CHECKPOINT-2** | 生成前 | 确认模型已下载 |
| **CHECKPOINT-3** | 生成后 | 验证音频文件有效 |
| **STOP** | 显存不足 | 用更小模型或 CPU |

---

## 功能

AudioCraft（MusicGen, AudioGen）音频生成。

---

## 安装

```bash
pip install audiocraft
```

---

## 使用

```bash
python -m audiocraft.musicgen --text "a relaxing jazz piece" --output output.wav
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **工具未安装** | `command not found` | 安装 audiocraft |
| **模型未下载** | 文件未找到 | 下载模型 |
| **显存不足** | OOM 错误 | 用 small 模型或 CPU |
| **输出无效** | 音频损坏 | 检查参数和重新生成 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查显存** | OOM | 先检查可用显存 |
| **用大模型不降质量** | OOM | 用 small 模型 |
| **不验证输出** | 损坏音频 | 检查音频文件 |

---

## 验证清单

- [ ] audiocraft 已安装
- [ ] 模型已下载
- [ ] 显存充足
- [ ] 音频文件有效

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |