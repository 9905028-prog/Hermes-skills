---
name: verification-workflow
description: 验证工作流。提交前检查清单、自动化检查（lint/typecheck/test/build）、覆盖率验证、预提交钩子模式。
origin: ECC v2.0 / coding-standards + testing rules
version: 1.1.0
---

# 验证工作流

在标记代码完成之前，必须通过完整的验证流程。

## 核心原则

- **验证后才报** — 运行检查前不声称"完成"
- **绝不相信"看起来不错"** — 用实际检查结果说话
- **失败即阻止** — 任何检查失败必须解决

## 完整验证流程

```
1. Lint — 代码风格检查 (ruff/eslint/golangci-lint)
2. Typecheck — 类型检查 (mypy/tsc/go vet)
3. Test — 运行测试套件
4. Coverage — 验证最低 80%
5. Build — 能否编译/构建？
6. Review — 代码审查通过？
7. Security — 安全检查通过？
```

## 提交前检查清单

### 🔴 必须通过检查

- [ ] Lint 通过（无 error）
- [ ] 类型检查通过
- [ ] 测试全部通过
- [ ] 覆盖率 ≥ 80%
- [ ] 构建成功
- [ ] 无硬编码凭据
- [ ] 无 console.log/debug 语句

### 🟡 应该检查

- [ ] 新代码有测试覆盖
- [ ] 文档已更新
- [ ] CHANGELOG 已更新
- [ ] 无 TODO/FIXME 未关联 issue

## 语言特定命令

```bash
# Python
ruff check .           # lint
mypy .                 # typecheck
pytest --cov=.         # test + coverage

# TypeScript/Node
npx tsc --noEmit       # typecheck
npx eslint .           # lint
npx vitest run --coverage

# Go
golangci-lint run      # lint
go vet ./...           # vet
go test -cover ./...   # test + coverage

# Rust
cargo clippy           # lint
cargo build            # build
cargo test             # test
```

## 审查前要求

在请求审查前确保：

- [ ] 所有自动化检查已通过
- [ ] 合并冲突已解决
- [ ] 分支已与目标分支同步

## 批准标准

| 状态 | 条件 |
|------|------|
| ✅ 批准 | 无 CRITICAL/HIGH 问题，所有检查通过 |
| ⚠️ 警告 | 有 HIGH 但无 CRITICAL（可谨慎合并） |
| 🚫 阻止 | 有 CRITICAL 问题或检查失败 |

## 报告格式

```
## 验证报告

| 检查项 | 结果 |
|--------|------|
| Lint   | pass |
| Typecheck | pass |
| Test   | pass (142/142) |
| Coverage | pass (87%) |
| Build  | pass |
| Security | pass |
| Review | warn (2 HIGH) |

**结论**: ⚠️ 可合并（解决 2 个 HIGH 后更佳）
```

## 失败模式

| 场景 | 触发 | 缓解 |
|------|------|------|
| 跳过检查 | 声称"看起来没问题" | 必须实际运行命令 |
| 拼写错误 | 输错命令名 | 用搜索工具找到正确命令 |
| 环境缺失 | lint 工具未安装 | 安装或记录缺少的检查 |
| 误报 | lint 规则过于严格 | 记录特定规则的豁免 |
| 声称结果 | 未运行即报告通过 | 绝不报告未运行的检查 |
| **cron 任务"ok"但内容不完整** | `hermes cron list` 显示 `ok` | 检查输出文件大小和行数；只有 prompt 模板说明任务被中断 |
| **cron 任务超时/被中断** | 复杂任务（大量数据抓取 + 图表） | 拆分任务为多个 cron；增加超时时间 |
| **hermes cron run 不立即执行** | 调用 `hermes cron run <job_id>` | 任务会在下一个调度周期执行，非立即运行 |
| **Yahoo Finance API 403** | 直接 curl/python 请求 Yahoo Finance | 使用浏览器工具模拟，或改用新浪财经/Investing.com |
| **cron 任务输出只有 prompt 模板** | 输出文件约 179 行，以 `## Response` 结尾但无实际内容 | 检查文件大小；复杂 prompt 超时 → 简化 prompt 或拆分任务 |
| **hermes cron update 报错** | `hermes cron update <job_id> --prompt "..."` 报错 `'<' not supported between instances of 'str' and 'int'` | 这是 cron 系统的已知 bug；改用 `hermes cron edit` 或直接修改 prompt 文件 |

## 反例（不可为）

```
# BAD: 未运行就说通过
"测试通过了" → 实际未运行
"代码格式没问题" → 实际未检查

# GOOD: 运行后报告
"运行 pytest，142/142 通过，覆盖率 87%"
"eslint 无 error，3 个 warning"
```

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 未运行检查就说通过 | 必须实际运行命令 |
| ❌ 声称"看起来没问题" | 用实际检查结果说话 |
| ❌ 拼错命令名 | 用搜索工具找到正确命令 |
| ❌ 环境缺失时跳过检查 | 安装或记录缺少的检查 |
| ❌ 复杂 cron 任务不拆分 | 拆分任务、增加超时 |
| ❌ `hermes cron run` 以为立即执行 | 任务在下一个调度周期执行 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-08 | 源自 ECC 验证体系 |

## 支持文件

- `references/python-script-fix.md` — Windows 环境下 python3→python 修复指南
- `references/cron-debugging.md` — Cron 任务输出验证指南
---

## 验证清单

- [ ] 代码变更已通过 lint/typecheck
- [ ] 测试套件已运行
- [ ] 配置变更已运行 hermes doctor
- [ ] 非确定性输出已用 diff 验证
- [ ] 未通过检查前未声称完成

