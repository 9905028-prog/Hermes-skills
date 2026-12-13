---
name: ascii-video
description: "ASCII video: convert video/audio to colored ASCII MP4/GIF. 触发词：ascii video, ascii animation, text video"
---

# ASCII Video Production Pipeline

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 编码前 | 确认创意概念明确（情绪、视觉故事、颜色世界） |
| **CHECKPOINT-2** | 渲染前 | 确认依赖已安装（Python 3.10+, NumPy, SciPy, Pillow, ffmpeg） |
| **CHECKPOINT-3** | 输出前 | 确认视觉连贯性（所有场景属于同一视频） |
| **STOP** | 依赖缺失 | 安装缺失依赖 |

---

## 创意标准

这是视觉艺术。ASCII 字符是媒介，电影是标准。

**编码前**：明确创意概念。情绪是什么？视觉故事是什么？什么让 THIS 项目与众不同？

**首次渲染必须完美**：输出必须视觉上引人注目，无需修改轮次。

**超越参考词汇**：效果目录、着色器预设、调色板库是起点词汇。

**主动创意**：如果参考中没有所需内容，构建它。包含至少一个用户未要求但会欣赏的视觉时刻。

**统一美学优于技术正确**：所有场景必须有统一的视觉语言。

**密集、分层、深思熟虑**：每一帧都应奖励观看。永不平黑背景。

---

## 模式

| 模式 | 输入 | 输出 |
|------|------|------|
| **Video-to-ASCII** | Video file | ASCII 重建源视频 |
| **Audio-reactive** | Audio file | 音频驱动的生成视觉 |
| **Generative** | Seed params | 程序化 ASCII 动画 |
| **Hybrid** | Video + audio | 带音频反应叠加的 ASCII 视频 |
| **Lyrics/text** | Audio + text/SRT | 定时文本与视觉效果 |
| **TTS narration** | Text + TTS API | 旁白视频 |

---

## 技术栈

| 层 | 工具 | 用途 |
|----|------|------|
| Core | Python 3.10+, NumPy | 数学、数组操作、向量化效果 |
| Signal | SciPy | FFT、峰值检测 |
| Imaging | Pillow (PIL) | 字体光栅化、帧解码 |
| Video I/O | ffmpeg (CLI) | 解码输入、编码输出 |
| Parallel | concurrent.futures | 并行渲染 |
| TTS | ElevenLabs API | 旁白生成 |
| Optional | OpenCV | 视频帧采样 |

---

## 流程

```
INPUT → ANALYZE → SCENE_FN → TONEMAP → SHADE → ENCODE
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **依赖缺失** | 导入错误 | 安装缺失依赖 |
| **亮度不足** | 画面太暗 | 用 tonemap() 而非线性乘法 |
| **ffmpeg 死锁** | 渲染卡住 | 不将 stderr 管道化 |
| **字体不兼容** | 字符不显示 | 验证调色板 |
| **视觉不连贯** | 场景割裂 | 统一视觉语言 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不规划创意** | 输出平庸 | 先明确创意概念 |
| **用线性乘法调亮度** | 高光裁剪 | 用 tonemap() |
| **ffmpeg stderr 管道化** | 死锁 | 重定向到文件 |
| **平黑背景** | 视觉平淡 | 始终有背景纹理 |
| **全视频用同一配置** | 单调 | 每场景不同配置 |

### 亮度规则

- ❌ 不要 `canvas * N` — 会裁剪高光
- ✅ 用 `tonemap()` — 自适应亮度归一化
- ✅ 默认 gamma=0.75，暗场景用 screen 混合

---

## 验证清单

- [ ] 创意概念已明确
- [ ] 依赖已安装
- [ ] 亮度检查通过（`canvas.mean() > 8`）
- [ ] 视觉连贯
- [ ] 每场景有变化

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |