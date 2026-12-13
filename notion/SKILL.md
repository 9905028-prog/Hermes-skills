---
name: notion
description: "Notion CLI/API for pages, Markdown content, data sources, files, comments, search, Workers, and raw API calls."
homepage: https://developers.notion.com/cli/get-started/overview
metadata:
  {
    "openclaw":
      {
        "emoji": "📝",
        "requires": { "anyBins": ["ntn", "curl"] },
        "primaryEnv": "NOTION_API_TOKEN",
        "install":
          [
            {
              "id": "node",
              "kind": "node",
              "package": "ntn",
              "bins": ["ntn"],
              "label": "Install official Notion CLI (npm)",
            },
          ],
      },
  }
---

# Notion

Prefer official `ntn` CLI. Use curl only when `ntn` is unavailable or a raw request is clearer.

## Setup

```bash
npm install -g ntn
ntn --version
ntn login
```

Script/headless auth:

```bash
export NOTION_API_TOKEN=secret_or_ntn_token
export NOTION_API_VERSION=2026-03-11
```

`ntn api` sets `Authorization` and `Notion-Version` automatically. It uses CLI login by default, or `NOTION_API_TOKEN` when set.

## Inspect

```bash
ntn doctor
ntn api ls
ntn api ls --json
ntn api v1/comments --help
ntn api v1/comments --spec -X POST
ntn api v1/comments --docs -X POST
```

## Pages

Markdown-first helpers:

```bash
ntn pages get <page-id>
ntn pages get <page-id> --json
ntn pages create --parent page:<page-id> --content '# Title\n\nBody'
ntn pages create --parent data-source:<data-source-id> < page.md
ntn pages update <page-id> --content '# Updated'
ntn pages update <page-id> < page.md
ntn pages trash <page-id> --yes
```

Notes:

- `pages get` prints Markdown with page properties as frontmatter.
- Content input: `--content`, stdin, or editor in a TTY.
- Parent refs: `page:<id>`, `database:<id>`, `data-source:<id>`.
- For properties/templates/full Pages API, use `ntn api v1/pages`.

## Data sources

```bash
ntn datasources resolve <database-id>
ntn datasources resolve <database-id> --json
ntn datasources query <data-source-id>
ntn datasources query <data-source-id> --limit 50 --json
ntn datasources query <data-source-id> --sort 'Date desc'
ntn datasources query <data-source-id> --filter '{"property":"Done","checkbox":{"equals":true}}'
```

Use `resolve` when you have a database ID. Query needs a data source ID.

## Raw API

```bash
ntn api v1/users/me
ntn api v1/search query=roadmap page_size:=10
ntn api v1/pages 'parent[data_source_id]='"$DS_ID" 'properties[Name][title][0][text][content]=New item'
ntn api "v1/pages/$PAGE_ID" -X PATCH in_trash:=true
ntn api "v1/blocks/$PAGE_ID/children" -X PATCH \
  'children[0][type]=paragraph' \
  'children[0][paragraph][rich_text][0][text][content]=Hello'
```

Input syntax:

- `path=value`: string body field.
- `path:=json`: typed JSON body field.
- `name==value`: query parameter.
- `Header:Value`: request header.
- `--data '<json>'` or stdin JSON for larger bodies.
- Only one body source per request.

## Files

```bash
ntn files create < image.png
ntn files create --filename photo.png --content-type image/png < /tmp/photo
ntn files create --external-url https://example.com/photo.png
ntn files get <upload-id>
ntn files list
```

## Workers

```bash
ntn workers new
ntn workers deploy
ntn workers list --json
ntn workers runs list --json
ntn workers runs logs <run-id>
```

Workers may require Business/Enterprise plan and workspace enablement.

## Curl fallback

```bash
curl -sS "https://api.notion.com/v1/users/me" \
  -H "Authorization: Bearer $NOTION_API_TOKEN" \
  -H "Notion-Version: 2026-03-11" \
  -H "Content-Type: application/json"
```

## Version notes

- Current latest API version: `2026-03-11`.
- Use `in_trash`, not `archived`.
- Append block positioning uses `position`, not flat `after`.
- `transcription` block renamed to `meeting_notes`.
- Databases can contain multiple data sources; page parents generally use `data_source_id`.

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 前置条件确认 | 依赖缺失或路径错误 → 终止并报告 |
| Phase 2 | 执行前验证 | 输出不符合预期 → 检查输入/参数 |
| Phase 3 | 结果校验 | 质量不达标 → 回滚或重试 |
| 每步 | 关键决策点 | 用户需确认高危操作 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 依赖工具不可用 | 命令执行报错或超时 | 检查依赖安装，使用备用方案 |
| 网络请求失败 | HTTP错误/连接超时 | 重试3次，退化为手动处理 |
| 数据源不可达 | API返回空或错误 | 记录错误，尝试备用数据源 |
| 权限不足 | PermissionError | 检查文件权限或提权方式 |
| 输出异常 | 格式错误或内容缺失 | 重新生成，检查输入参数 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 跳过前置检查直接执行 | 先验证环境和依赖 |
| 忽略错误继续处理 | 立即停止，诊断问题 |
| 使用软性措辞（要求/根据情况） | 使用具体参数和明确指令 |
| 不记录执行结果 | 保存日志供后续复盘 |

## 验证清单

- [ ] 前置条件已确认（依赖、权限、路径）
- [ ] 输入参数完整且格式正确
- [ ] 执行过程无异常错误
- [ ] 输出结果符合预期
- [ ] 关键步骤已记录

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-09-01 | 补充🔴检查点、🔴失败模式编码、🚫反例与黑名单、验证清单 |
| v1.0 | 初始版本 | 基础功能实现 |
