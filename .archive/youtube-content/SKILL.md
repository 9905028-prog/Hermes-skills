---
name: youtube-content
description: "YouTube transcripts to summaries, threads, blogs. Use for video content processing. Triggers: 'youtube', 'youtube transcript', 'youtube summary', 'video summary', 'yt transcript'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: media
tags: [YouTube, Transcripts, Summaries, Content, Video]
related_skills: [media, search]
---

# YouTube Content Processing

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 处理前 | 确认YouTube视频URL有效 |
| **CHECKPOINT-2** | 提取前 | 确认有可用transcript |
| **CHECKPOINT-3** | 总结前 | 确认transcript已提取 |
| **STOP** | 无transcript | 检查视频是否有字幕 |

---

## 触发条件

- 用户要求 "youtube summary", "youtube transcript", "summarize this video"
- 需要将视频内容转换为文本
- 需要基于视频内容创建博客/线程

---

## 工作流程

### 1. 提取Transcript

```bash
# 使用yt-dlp
yt-dlp --write-auto-sub --convert-subs srt --skip-download "https://youtube.com/watch?v=VIDEO_ID"

# 或使用Python库
python -c "from youtube_transcript_api import YouTubeTranscriptApi; print(YouTubeTranscriptApi.get_transcript('VIDEO_ID'))"
```

### 2. 处理Transcript

```python
# 清理时间戳
import re
clean_text = re.sub(r'\[\d+:\d+\.\d+\]', '', transcript)

# 分段
segments = clean_text.split('\n')
```

### 3. 生成总结

```python
# 使用LLM总结
summary = llm.summarize(transcript, style="blog")
```

### 4. 输出格式

| 格式 | 用途 |
|------|------|
| **Blog post** | 长文博客 |
| **Twitter thread** | 社交媒体线程 |
| **Key points** | 要点总结 |
| **Q&A** | 问答形式 |

---

## 输出模板

### Blog Post

```markdown
# [Video Title] - Key Takeaways

## Overview
[Brief summary of video content]

## Key Points

### 1. [Point 1]
[Details]

### 2. [Point 2]
[Details]

## Conclusion
[Final thoughts]

## Resources
- [Link 1]
- [Link 2]
```

### Twitter Thread

```
1/ [Video Title] - Key Takeaways 🧵

2/ [Point 1]
...

Last/ Conclusion + [Link to video]
```

---

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| **无transcript** | 视频无字幕 | 检查是否有手动字幕 |
| **transcript不完整** | 自动字幕质量差 | 手动校对 |
| **提取失败** | 视频私有/年龄限制 | 检查视频权限 |
| **语言不支持** | 非英语字幕 | 使用翻译工具 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **视频URL无效** | 提取失败 | 验证URL格式 |
| **无transcript** | 空结果 | 检查视频是否有字幕 |
| **transcript不完整** | 内容缺失 | 手动校对或使用多语言 |
| **提取工具失败** | 错误 | 尝试替代工具 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证URL** | 提取失败 | 先检查URL有效性 |
| **不检查transcript可用性** | 空结果 | 先确认有字幕 |
| **直接输出未校对transcript** | 质量差 | 清理和校对 |
| **忽略版权** | 侵权风险 | 仅用于个人学习/合理引用 |

---

## 验证清单

- [ ] YouTube视频URL有效
- [ ] 视频有可用transcript
- [ ] Transcript已提取并清理
- [ ] 总结格式正确
- [ ] 引用视频来源

---

## 参考资源

- `references/youtube-transcript-tools.md` — Transcript提取工具
- `references/content-summarization-patterns.md` — 内容总结模式

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
