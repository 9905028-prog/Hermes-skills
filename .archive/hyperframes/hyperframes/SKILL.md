---
name: hyperframes
description: "Create AI videos with HyperFrames in Hermes using HTML, CSS, and JavaScript compositions, then validate and render them to MP4. Use for short video intros, cinematic trailers, product promos, subtitle animations, HUD/tech visuals, web-to-video work, and motion graphics. Use for 30秒竖屏视频、HTML视频合成、字幕动画、HUD科技视觉、网页转视频、motion graphics."
version: 1.0.0
author: Ekko
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [hyperframes, ai-video, html-video, animation, motion-graphics, mp4]
prerequisites:
  commands: [node, npx]
---

# HyperFrames

Use this skill when the user asks Hermes to make a video with HyperFrames, such as a 30-second vertical video, a short intro, a cinematic micro-trailer, a product promo, animated captions, HUD-style tech visuals, a website-to-video piece, or an HTML/CSS/JS motion graphics render.

HyperFrames treats HTML as the video source of truth. Build video scenes as HTML compositions with CSS layout and JavaScript animation, validate the layout, then render the result to MP4.

## Setup

If HyperFrames is not installed or the official skill is missing, install it first:

```bash
hermes skills install official/creative/hyperframes
```

Use `npx hyperframes` for project operations. HyperFrames requires Node.js and FFmpeg. If rendering or preview fails, run:

```bash
npx hyperframes doctor
```

## Workflow

1. Convert the user's request into a short production brief: duration, aspect ratio, target platform, language, style, music or voiceover needs, and final output path.
2. For incomplete briefs, make reasonable defaults. Use 1080x1920 for vertical short video, 1920x1080 for horizontal video, 30 fps, and MP4 output.
3. Create or reuse a HyperFrames project:

```bash
npx hyperframes init my-video --non-interactive
```

4. Write the composition in HTML/CSS/JS. Make the static hero frame layout correct before adding animation.
5. Validate before rendering:

```bash
npx hyperframes lint
npx hyperframes inspect --samples 15
```

6. Preview when useful:

```bash
npx hyperframes preview
```

7. Render the final video:

```bash
npx hyperframes render --output final.mp4 --quality standard
```

Use `--quality draft` for fast iteration and `--quality high` for final delivery when the user asks for a polished export.

## Composition Rules

- Use a root element with `data-composition-id`, `data-width`, and `data-height`.
- Use `data-start`, `data-duration`, and `data-track-index` for timed clips.
- Register GSAP timelines synchronously on `window.__timelines`.
- Use CSS as the final layout state, then animate from or to that state.
- Keep media playback under the HyperFrames runtime. Do not manually call `play()`, `pause()`, or seek media.
- Avoid nondeterministic animation logic such as `Math.random()` or `Date.now()` unless using a seeded generator.
- Do not use infinite repeats. Calculate finite repeat counts from the composition duration.
- Check that text, captions, UI panels, and HUD elements stay inside the frame on every inspected timestamp.

## Delivery

When finished, tell the user:

- the rendered MP4 path;
- the preview URL if a preview server is running;
- any assumptions made about duration, aspect ratio, style, narration, or music;
- any validation issues that remain unresolved.

Do not stop after writing HTML. A HyperFrames task is only complete after the composition has been checked with `lint` and `inspect`, and rendered to an MP4 unless the user explicitly asks for source files only.

## 触发词

30秒竖屏视频、HTML视频合成、字幕动画、HUD科技视觉、网页转视频、motion graphics

## 🔴 检查点设计（显性标记）

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| 执行前 | 输入/环境确认（凭据、依赖、项目就绪） | 缺失 → 先补齐再执行 |
| 生成/渲染后 | 产物验证（文件存在、格式正确、抽查内容） | 验证失败 → 不交付 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 凭据缺失 | 响应含 missing token/key/provider 类错误码 | 提示用户配置对应 provider/key，不猜测、不用内置工具兜底 |
| 依赖未安装 | npx command not found / 项目不存在 | 按 Setup 章节先安装，再重跑 |
| 渲染/生成失败 | 非零退出、超时、产物 0 字节 | 先跑诊断命令（doctor/lint），修复后最多重试 1 次，仍失败如实上报 blocker |
| 环境不支持 | FFmpeg/browser 缺失 | 报告缺失项与安装命令，不伪造产物 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 只写源码不渲染/不验证就宣布完成 | 交付必须含实际产物（MP4/渲染图）或明确标注"仅源码" |
| 凭据缺失时改用其它内置工具兜底 | 停止并报告该技能专属错误码 |
| 伪造输出（编造产物路径/成功结果） | 如实报告失败原因 |
| 无限循环重试失败步骤 | 最多重试 1 次，仍失败即停 |

## 验证清单

- [ ] 前置依赖/凭据就绪
- [ ] 产物实际生成且非空
- [ ] 已按技能专属诊断命令检查
- [ ] 交付说明含假设与残留问题

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-09-12 | 周维护：补充 🔴检查点 / 🔴失败模式 / 🚫黑名单 / 验证清单 / 版本历史 / 触发词（darwin 标准结构） |
