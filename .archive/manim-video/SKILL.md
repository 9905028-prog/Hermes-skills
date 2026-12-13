---
name: manim-video
description: "Manim CE animations: 3Blue1Brown math/algo videos. 触发词：manim, math animation, 3blue1brown, video production"
---

# Manim Video Production Pipeline

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 编码前 | 确认叙事弧线和"aha moment"已明确 |
| **CHECKPOINT-2** | 渲染前 | 确认 LaTeX 和 ffmpeg 已安装 |
| **CHECKPOINT-3** | 输出前 | 确认视觉语言一致（颜色、排版、动画速度） |
| **STOP** | 依赖缺失 | 运行 `scripts/setup.sh` |

---

## 创意标准

这是教育电影。每一帧都在教学。

**编码前**：明确叙事弧线。纠正什么误解？"aha moment"是什么？

**几何优先于代数**：先展示形状，再展示公式。

**首次渲染必须完美**：输出必须视觉上清晰美观，无需修改轮次。

**透明度分层引导注意力**：主要元素 1.0，上下文元素 0.4，结构元素 0.15。

**呼吸空间**：每个动画后需要 `self.wait()`。

---

## 前置条件

```bash
# 运行设置脚本验证依赖
bash scripts/setup.sh

# 需要：Python 3.10+, Manim CE v0.20+, LaTeX, ffmpeg
```

---

## 模式

| 模式 | 输入 | 输出 |
|------|------|------|
| **Concept explainer** | Topic/concept | 带几何直觉的动画解释 |
| **Equation derivation** | Math expressions | 逐步动画证明 |
| **Algorithm visualization** | Algorithm description | 带数据结构的逐步执行 |
| **Data story** | Data/metrics | 动画图表、比较、计数器 |
| **Architecture diagram** | System description | 组件构建与连接 |
| **Paper explainer** | Research paper | 关键发现和动画方法 |
| **3D visualization** | 3D concept | 旋转表面、参数曲线、空间几何 |

---

## 技术栈

| 层 | 工具 | 用途 |
|----|------|------|
| Core | Manim CE | 场景渲染、动画引擎 |
| Math | LaTeX | 公式渲染 |
| Video I/O | ffmpeg | 场景拼接、格式转换 |
| TTS | ElevenLabs / Qwen3-TTS | 旁白配音（可选） |

---

## 流程

```
PLAN --> CODE --> RENDER --> STITCH --> AUDIO --> REVIEW
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **LaTeX 未安装** | 渲染错误 | 安装 texlive-full 或 mactex |
| **ffmpeg 缺失** | 视频无法生成 | 安装 ffmpeg |
| **内存不足** | OOM 错误 | 降低分辨率或分段渲染 |
| **动画混乱** | 视觉混乱 | 简化场景，分层渲染 |
| **渲染时间过长** | 超时 | 降低质量或分段渲染 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不规划叙事** | 视频无教育价值 | 先写叙事弧线 |
| **一次性渲染所有** | 内存溢出 | 分段渲染 |
| **不检查依赖** | 渲染失败 | 先运行 `setup.sh` |
| **忽略视觉一致性** | 视觉混乱 | 统一颜色、排版、动画速度 |

### 视觉原则

- ❌ 不要平白背景 — 始终有构图层次
- ❌ 不要随机颜色 — 统一色温
- ❌ 不要 rushed animation — 每个关键揭示后等待

---

## 验证清单

- [ ] 叙事弧线已明确
- [ ] Manim 已安装
- [ ] LaTeX 已安装
- [ ] ffmpeg 已安装
- [ ] 视觉语言一致
- [ ] 首次渲染完美

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |