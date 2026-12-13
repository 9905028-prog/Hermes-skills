---
name: songwriting-and-ai-music
description: "Songwriting craft and Suno AI music prompts. 触发词：songwriting, suno, ai music, music prompts, lyrics"
---

# Songwriting & AI Music

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 创作前 | 确认歌曲结构明确（verse/chorus/bridge） |
| **CHECKPOINT-2** | 创作前 | 确认风格/情绪/ tempo 已定义 |
| **CHECKPOINT-3** | 输出前 | 确认歌词和提示一致 |
| **STOP** | 结构不明 | 先定义歌曲结构 |

---

## 歌曲结构

| 部分 | 功能 | 长度 |
|------|------|------|
| **Intro** | 引入情绪 | 4-8 bars |
| **Verse** | 叙述故事 | 8-16 bars |
| **Chorus** | 核心信息，高潮 | 4-8 bars |
| **Bridge** | 转折，新视角 | 4-8 bars |
| **Outro** | 收尾 | 4-8 bars |

---

## Suno AI 提示技巧

1. **风格明确** — "indie folk, acoustic guitar, male vocal"
2. **情绪清晰** — "melancholic, introspective"
3. **结构提示** — "verse-chorus-verse-chorus-bridge-chorus"
4. **歌词格式** — 用 [Verse], [Chorus] 标记

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **结构混乱** | 歌曲无层次 | 用 [Verse]/[Chorus] 标记 |
| **风格模糊** | 输出不一致 | 明确风格描述 |
| **歌词过长** | 被截断 | 分段生成 |
| **情绪不一致** | 歌曲割裂 | 统一情绪描述 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **无结构标记** | 歌曲混乱 | 用 [Verse]/[Chorus] 标记 |
| **风格模糊** | 输出不一致 | 明确风格描述 |
| **歌词无分段** | 难以生成 | 分段生成 |
| **情绪矛盾** | 歌曲割裂 | 统一情绪 |

---

## 验证清单

- [ ] 歌曲结构明确
- [ ] 风格/情绪已定义
- [ ] 歌词有结构标记
- [ ] 提示与歌词一致

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |