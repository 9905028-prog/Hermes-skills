---
name: git-workflow
description: Git 工作流规范。Conventional Commits、分支策略、PR 流程、提交检查清单。源自 ECC rules/zh/git-workflow.md。
origin: ECC v2.0 / rules/zh/git-workflow.md
version: 1.1.0
---

# Git 工作流

编码级 Git 工作流规范。

## 提交格式

### Conventional Commits

```
<type>: <description>

# 在有多行变更时附加 body
<type>: <description>

<body>
```

### 类型

| 类型 | 用途 |
|------|------|
| `feat` | 新功能 |
| `fix` | Bug 修复 |
| `refactor` | 重构（不新增功能也不修复 bug） |
| `docs` | 文档变更 |
| `test` | 添加或修改测试 |
| `chore` | 构建、配置、工具变更 |
| `perf` | 性能优化 |
| `ci` | CI 配置变更 |

### 示例

```
feat: add user authentication
fix: resolve N+1 query in order listing
refactor: extract validation logic to service layer
test: add coverage for user creation edge cases
docs: update API endpoints in README
chore: upgrade pytest to 8.0
```

## 分支策略

```
main          ← 生产分支
  ├─ staging  ← 预发布分支
  │    └─ feature/xxx  ← 功能分支
  │    └─ fix/xxx      ← 修复分支
  └─ develop  ← 开发主分支
       └─ feature/xxx
       └─ fix/xxx
```

| 分支命名 | 来源 | 合并目标 | 说明 |
|----------|------|----------|------|
| `main` | - | - | 生产代码，受保护 |
| `develop` | `main` | `main` | 开发集成 |
| `feature/<name>` | `develop` | `develop` | 新功能 |
| `fix/<name>` | `develop` | `develop` | Bug 修复 |
| `release/<version>` | `develop` | `main` + `develop` | 发布准备 |

## PR 流程

1. **分支** — 从 `develop` 切出 `feature/xxx`
2. **提交** — Conventional Commits 格式，多频率小提交
3. **同步** — `git rebase develop` 保持更新
4. **审查** — 提交 code-review 后推送
5. **合并** — squash merge 到 `develop`
6. **发布** — `release/vX.Y.Z` 合并到 `main`

## 提交前检查清单

运行以下命令后提交：

- [ ] lint 检查通过
- [ ] 类型检查通过
- [ ] 测试全部通过
- [ ] 无硬编码凭据（grep 确认）
- [ ] 无 console.log / debug 语句
- [ ] .env 文件不在 git 中
- [ ] 提交消息符合 Conventional Commits

## 代码审查集成

在推送前应使用 `code-review` 技能：

```
# 提交前
1. code-review 审查更改
2. 修复所有 CRITICAL/HIGH 问题
3. 提交（atomic commit）
4. 推送到远程
```

## 反例

```
# BAD: 非标准提交消息
update files
fix bug
WIP
asdf

# BAD: 大提交混杂多个功能
# BAD: 提交中包含凭据
# BAD: 直接推送到 main
```

## 验证清单

- [ ] 提交消息格式正确？
- [ ] 分支命名规范？
- [ ] 提交前检查通过？
- [ ] 代码审查通过？
- [ ] 无凭据泄露？

## 🔴 检查点设计

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 分支前 | 确认从正确的源分支切出（feature 从 develop） |
| **CP-2** | 提交前 | 运行提交前检查清单（lint/typecheck/test/凭据扫描） |
| **CP-3** | 提交消息 | 符合 Conventional Commits 格式 |
| **CP-4** | 推送前 | 运行 `code-review` 技能审查更改 |
| **STOP** | 发现凭据在 diff 中 | 立即撤销提交，轮换凭据 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **提交消息不规范** | `update files` | 改为 `type: description` 格式 |
| **大提交混杂功能** | 单次提交 >50 行变更 | 拆分为 atomic commits |
| **直接推送到 main** | `git push origin main` | 从 feature 分支通过 PR 合并 |
| **凭据泄露** | diff 中包含 API key | 撤销提交，轮换凭据，检查 git history |
| **合并冲突** | `git merge` 冲突 | 先 `git rebase develop` 解决冲突 |
| **跳过 code-review** | 直接推送 | 强制先运行 `code-review` 技能 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 非标准提交消息（`update files`） | 使用 Conventional Commits 格式 |
| ❌ 大提交混杂多个功能 | 拆分为 atomic commits |
| ❌ 提交中包含凭据 | 使用环境变量，.gitignore 排除 .env |
| ❌ 直接推送到 main | 通过 feature 分支 + PR 合并 |
| ❌ 跳过 code-review 直接推送 | 提交前必须运行 `code-review` |
| ❌ `git merge` 产生冲突不解决 | 先 `git rebase develop` 保持同步 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-08 | 源自 ECC git-workflow.md |