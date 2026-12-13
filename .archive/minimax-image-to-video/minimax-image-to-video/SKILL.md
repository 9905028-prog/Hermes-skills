---
name: minimax-image-to-video
description: "Animate an image through Hermes Web UI using the MiniMax image-to-video API. Use for MiniMax图生视频、Hailuo动画、图片转视频、i2v."
version: 1.0.0
author: Ekko
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [MiniMax, image-to-video, video-generation, media]
prerequisites:
  commands: [curl]
---

# MiniMax Image To Video

Use this skill when the user wants to animate an image with MiniMax.

If the Hermes Web UI endpoint returns an authentication, connection, or generation error, stop and report that error to the user.

## Workflow

Call the local Hermes Web UI media endpoint. The server resolves the selected profile's MiniMax API key, creates an image-to-video task through the official v1 API, polls it, downloads the finished mp4, and optionally saves it to a requested path.

Endpoint:

```bash
POST <Hermes Web UI base URL>/api/studio/media/minimax-image-to-video
```

Resolve the Hermes Web UI base URL in this order:

1. `HERMES_WEB_UI_URL`, if set.
2. `http://127.0.0.1:${PORT}`, if `PORT` is set.
3. `http://127.0.0.1:8648`.

Use `http://127.0.0.1:8647` for the development API backend and `http://127.0.0.1:6060` for the default Docker Compose external URL.

Always send the Hermes Web UI server bearer token. Resolve it in this order:

1. `AUTH_TOKEN`, if set.
2. `${HERMES_WEB_UI_HOME}/.token`, if `HERMES_WEB_UI_HOME` is set.
3. `${HERMES_WEBUI_STATE_DIR}/.token`, if `HERMES_WEBUI_STATE_DIR` is set.
4. `~/.hermes-web-ui/.token`.

If the run instructions include `[Current Hermes profile: <name>]`, send the exact profile in `X-Hermes-Profile`. If no profile is provided, omit that header.

Required JSON fields:

- One image input: `image_url`, `image_base64` with `mime_type`, or `image_path`.

Optional JSON fields:

- `prompt`: motion and style instructions, up to 2000 characters.
- `model`: defaults to `MiniMax-Hailuo-2.3`. Supported values are `MiniMax-Hailuo-2.3`, `MiniMax-Hailuo-2.3-Fast`, `MiniMax-Hailuo-02`, `I2V-01-Director`, `I2V-01-live`, and `I2V-01`.
- `duration`: defaults to 6 seconds. Hailuo models also support 10 seconds at compatible resolutions.
- `resolution`: defaults to `768P` for Hailuo models and `720P` for I2V models. `1080P` is limited to 6-second videos.
- `prompt_optimizer`, `fast_pretreatment`, and `callback_url`: supported request options.
- `aigc_watermark`: optional China-region watermark flag.
- `region`: `global_en` or `cn_zh`. When omitted, the server infers the region from the selected profile provider (`minimax` or `minimax-cn`).
- `output_path`: local mp4 destination; the server media directory is used when omitted.
- `timeout_ms`: maximum polling time; defaults to 600000.

Example:

```bash
TOKEN="${AUTH_TOKEN:-}"
if [ -z "$TOKEN" ] && [ -n "${HERMES_WEB_UI_HOME:-}" ] && [ -f "$HERMES_WEB_UI_HOME/.token" ]; then
  TOKEN="$(cat "$HERMES_WEB_UI_HOME/.token")"
fi
if [ -z "$TOKEN" ] && [ -n "${HERMES_WEBUI_STATE_DIR:-}" ] && [ -f "$HERMES_WEBUI_STATE_DIR/.token" ]; then
  TOKEN="$(cat "$HERMES_WEBUI_STATE_DIR/.token")"
fi
if [ -z "$TOKEN" ] && [ -f "$HOME/.hermes-web-ui/.token" ]; then
  TOKEN="$(cat "$HOME/.hermes-web-ui/.token")"
fi
if [ -z "$TOKEN" ]; then
  echo "Missing Hermes Web UI token." >&2
  exit 1
fi

BASE_URL="${HERMES_WEB_UI_URL:-http://127.0.0.1:${PORT:-8648}}"
BASE_URL="${BASE_URL%/}"

curl -sS -X POST "$BASE_URL/api/studio/media/minimax-image-to-video" \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "prompt": "Add a gentle camera push while the clouds drift across the sky",
    "image_url": "https://example.com/source.png",
    "duration": 6,
    "output_path": "/absolute/path/to/output.mp4"
  }'
```

If the response has `code: "missing_minimax_token"`, tell the user to configure the MiniMax API-key provider for the selected profile. International profiles use `MINIMAX_API_KEY`; China profiles use `MINIMAX_CN_API_KEY`. MiniMax Coding Plan OAuth credentials do not authorize video generation.

Return the generated `output_path`.

## 触发词

MiniMax图生视频、Hailuo动画、图片转视频、i2v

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
