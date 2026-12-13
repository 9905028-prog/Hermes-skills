---
name: heartmula
description: "HeartMuLa: Suno-like song generation from lyrics + tags. 触发词：heartmula, generate music, ai song, music generation, suno alternative"
---

# HeartMuLa - Open-Source Music Generation

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

HeartMuLa is a family of open-source music foundation models (Apache-2.0) that generates music conditioned on lyrics and tags, with multilingual support.

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 安装前 | 确认 Python 3.10 可用 |
| **CHECKPOINT-2** | 生成前 | 确认模型已下载 |
| **CHECKPOINT-3** | 生成前 | 确认歌词和标签文件已准备 |
| **STOP** | VRAM不足 | 启用 lazy_load 或降低质量 |

---

## 模型组件

| 组件 | 说明 |
|------|------|
| **HeartMuLa** | 音乐语言模型（3B/7B），从歌词+标签生成 |
| **HeartCodec** | 12.5Hz 音乐编解码器，高保真音频重建 |
| **HeartTranscriptor** | 基于Whisper的歌词转录 |
| **HeartCLAP** | 音频-文本对齐模型 |

---

## 硬件要求

| 配置 | VRAM要求 | 说明 |
|------|----------|------|
| **最低** | 8GB | 启用 `--lazy_load true` |
| **推荐** | 16GB+ | 单GPU舒适使用 |
| **多GPU** | 任意 | `--mula_device cuda:0 --codec_device cuda:1` |
| **3B+lazy_load** | ~6.2GB峰值 | 模型加载/卸载 |

---

## 安装步骤

### 1. 克隆仓库

```bash
cd ~/
git clone https://github.com/HeartMuLa/heartlib.git
cd heartlib
```

### 2. 创建虚拟环境

```bash
uv venv --python 3.10 .venv
. .venv/bin/activate
uv pip install -e .
```

### 3. 修复依赖兼容性问题

```bash
# 升级 datasets（旧版与pyarrow不兼容）
uv pip install --upgrade datasets

# 升级 transformers（与huggingface-hub 1.x兼容）
uv pip install --upgrade transformers
```

### 4. 补丁源代码（transformers 5.x必需）

**补丁1 - RoPE cache修复** 在 `src/heartlib/heartmula/modeling_heartmula.py` 的 `setup_caches` 方法中添加：

```python
from torchtune.models.llama3_1._position_embeddings import Llama3ScaledRoPE
for module in self.modules():
    if isinstance(module, Llama3ScaledRoPE) and not module.is_cache_built:
        module.rope_init()
        module.to(device)
```

**补丁2 - HeartCodec加载修复** 在 `src/heartlib/pipelines/music_generation.py` 中：

为所有 `HeartCodec.from_pretrained()` 调用添加 `ignore_mismatched_sizes=True`。

### 5. 下载模型检查点

```bash
cd heartlib
hf download --local-dir './ckpt' 'HeartMuLa/HeartMuLaGen'
hf download --local-dir './ckpt/HeartMuLa-oss-3B' 'HeartMuLa/HeartMuLa-oss-3B-happy-new-year'
hf download --local-dir './ckpt/HeartCodec-oss' 'HeartMuLa/HeartCodec-oss-20260123'
```

---

## 使用

### 基本生成

```bash
cd heartlib
. .venv/bin/activate
python ./examples/run_music_generation.py \
  --model_path=./ckpt \
  --version="3B" \
  --lyrics="./assets/lyrics.txt" \
  --tags="./assets/tags.txt" \
  --save_path="./assets/output.mp3" \
  --lazy_load true
```

### 输入格式

**Tags**（逗号分隔，无空格）：
```
piano,happy,wedding,synthesizer,romantic
```

**Lyrics**（使用括号结构标签）：
```
[Intro]

[Verse]
Your lyrics here...

[Chorus]
Chorus lyrics...

[Bridge]
Bridge lyrics...

[Outro]
```

### 关键参数

| 参数 | 默认 | 说明 |
|------|------|------|
| `--max_audio_length_ms` | 240000 | 最大长度（240s = 4分钟） |
| `--topk` | 50 | Top-k采样 |
| `--temperature` | 1.0 | 采样温度 |
| `--cfg_scale` | 1.5 | Classifier-free guidance |
| `--lazy_load` | false | 按需加载/卸载模型 |
| `--mula_dtype` | bfloat16 | HeartMuLa数据类型 |
| `--codec_dtype` | float32 | HeartCodec数据类型 |

### 性能

- RTF ≈ 1.0 — 4分钟歌曲约需4分钟生成
- 输出：MP3, 48kHz立体声, 128kbps

---

## GPU/CUDA

- 默认使用 CUDA（`--mula_device cuda --codec_device cuda`）
- `torch==2.4.1` 内置 CUDA 12.1 支持
- 无GPU？可用 CPU 模式（`--mula_device cpu`），但极慢（30-60分钟 vs 4分钟）

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **VRAM不足** | OOM错误 | 启用 `--lazy_load true` |
| **模型未下载** | 文件未找到 | 运行下载命令 |
| **依赖冲突** | 导入错误 | 应用依赖修复和补丁 |
| **Triton不可用** | macOS错误 | Linux/CUDA仅支持GPU加速 |
| **标签被忽略** | 输出与标签不符 | 调整标签顺序，已知问题#90 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **对HeartCodec用bf16** | 音频质量下降 | 用 fp32（默认） |
| **不启用lazy_load** | VRAM溢出 | 8GB以下必须启用 |
| **标签含空格** | 解析错误 | 逗号分隔无空格 |
| **歌词无结构标签** | 生成质量差 | 使用 [Verse]/[Chorus] 等标签 |

### 已知问题

- ❌ 标签可能被忽略（#90）— 歌词主导
- ❌ Triton macOS不可用 — Linux/CUDA仅
- ❌ RTX 5080不兼容 — 上游issue

---

## 验证清单

- [ ] Python 3.10 可用
- [ ] 虚拟环境已激活
- [ ] 依赖冲突已修复
- [ ] 源代码补丁已应用
- [ ] 模型已下载
- [ ] 歌词和标签文件已准备

---

## 参考资源

- Repo: https://github.com/HeartMuLa/heartlib
- Models: https://huggingface.co/HeartMuLa
- Paper: https://arxiv.org/abs/2601.10547
- License: Apache-2.0
- Online Demo: https://heartmula.github.io/

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |