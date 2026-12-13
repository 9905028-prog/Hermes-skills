---
name: youtube-watcher
description: Fetch and read transcripts from YouTube videos. Use when you need to summarize a video, answer questions about its content, or extract information from it.
author: michael gathara
version: 1.0.0
triggers:
  - "watch youtube"
  - "summarize video"
  - "video transcript"
  - "youtube summary"
  - "analyze video"
metadata: {"bot":{"emoji":"📺","requires":{"bins":["yt-dlp"]},"install":[{"id":"brew","kind":"brew","formula":"yt-dlp","bins":["yt-dlp"],"label":"Install yt-dlp (brew)"},{"id":"pip","kind":"pip","package":"yt-dlp","bins":["yt-dlp"],"label":"Install yt-dlp (pip)"}]}}
---

# YouTube Watcher

Fetch transcripts from YouTube videos to enable summarization, QA, and content extraction.

## Usage

### Get Transcript

Retrieve the text transcript of a video.

```bash
python3 {baseDir}/scripts/get_transcript.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

## Examples

**Summarize a video:**

1. Get the transcript:
   ```bash
   python3 {baseDir}/scripts/get_transcript.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
   ```
2. Read the output and summarize it for the user.

**Find specific information:**

1. Get the transcript.
2. Search the text for keywords or answer the user's question based on the content.


## 🔴 检查点设计

| 阶段 | 检查点 | STOP 条件 |
|------|--------|----------|
| 执行前 | 确认 yt-dlp 已安装 | yt-dlp not found → pip/brew 安装 |
| 转录获取 | 脚本返回非空内容 | 返回空/error → 检查视频是否有字幕 |
| 内容提取 | transcript 包含关键词 | 未找到 → 搜索全文或告知用户 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| yt-dlp 未安装 | Command not found | `brew install yt-dlp` 或 `pip install yt-dlp` |
| 视频无字幕 | 脚本返回错误 | 告知用户该视频无可用字幕 |
| 网络超时 | 请求卡住 | 重试或提示检查网络 |
| 视频已删除 | 404/Error | 告知用户视频不可用 |
| 非 YouTube URL | 无效 URL 格式 | 提示用户输入有效 YouTube 链接 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 假设所有视频都有字幕 | 检查脚本返回值，无字幕则报告 |
| 忽略 yt-dlp 安装状态 | 执行前确认依赖已安装 |
| 用错误 URL 格式调用 | 验证 URL 为有效 YouTube 链接 |

## 验证清单

- [ ] frontmatter 包含 name/description/author/version/triggers
- [ ] 含 🔴 检查点表格
- [ ] 含 🔴 失败模式表格
- [ ] 含 🚫 黑名单
- [ ] 含验证清单
- [ ] 含版本历史
- [ ] 无软化措辞
- [ ] 有具体命令示例

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-09-02 | 新增检查点/失败模式/黑名单/验证清单/版本历史（darwin-skill 修复） |
| v1.0 | 未知 | 初始版本 |
## Notes

- Requires `yt-dlp` to be installed and available in the PATH.
- Works with videos that have closed captions (CC) or auto-generated subtitles.
- If a video has no subtitles, the script will fail with an error message.
