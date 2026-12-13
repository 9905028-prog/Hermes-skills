---
name: claude-code
description: "Delegate coding to Claude Code CLI (Anthropic). Use for one-shot tasks (-p) or interactive sessions (tmux). Triggers: 'claude code', 'claude', 'delegate coding', 'autonomous coding'."
version: 2.2.0
author: Hermes Agent + Teknium (optimized via darwin-skill × skill-evolver互优化)
license: MIT
category: autonomous-ai-agents
tags: [Claude, Anthropic, coding-agent, automation, PR, refactoring]
related_skills: [codex, hermes-agent, opencode, subagent-driven-development]
---

# Claude Code — Hermes Orchestration

> **v2.2.0 — 2026-06-03** 经 darwin-skill 9维评估 + skill-evolver 探索性重写

> 核心目标：**用 Claude Code CLI 高效完成编码任务**

---

## 🔴 检查点

| 检查点 | 位置 | 触发条件 |
|--------|------|---------|
| **CHECKPOINT-1** | 启动前 | 确认 Claude Code 已安装且认证通过（`claude auth status`） |
| **CHECKPOINT-2** | 选择模式 | 单任务 → print mode；多轮交互 → tmux interactive |
| **CHECKPOINT-3** | 输出前 | 确认结果已验证（代码可运行/测试通过） |
| **STOP** | 连续失败 | 3次失败后暂停，人工介入诊断 |

---

## 前置条件

### 安装

```bash
npm install -g @anthropic-ai/claude-code
claude --version  # 需要 v2.x+
```

### 认证

| 方式 | 命令 | 适用场景 |
|------|------|---------|
| OAuth | `claude` 首次运行自动触发 | Pro/Max 用户 |
| Console | `claude auth login --console` | API Key 计费 |
| SSO | `claude auth login --sso` | Enterprise |

### 健康检查

```bash
claude doctor     # 检查安装和自动更新
claude auth status  # 检查认证状态
```

---

## 两种编排模式

### 模式1：Print Mode（推荐，单任务）

```bash
terminal(
    command="claude -p '修复src/auth.py中的bug' --allowedTools 'Read,Edit' --max-turns 10",
    workdir="/path/to/project",
    timeout=120
)
```

**适用场景：**
- 单任务（修复bug、添加功能、重构）
- CI/CD自动化
- 结构化数据提取（`--json-schema`）
- 管道输入处理（`cat file | claude -p "analyze"`）

**优势：** 跳过所有交互对话框，干净集成。

### 模式2：Interactive PTY（多轮会话）

```bash
# 1. 创建tmux会话
terminal("tmux new-session -d -s claude-work -x 140 -y 40")

# 2. 启动Claude Code
terminal("tmux send-keys -t claude-work 'cd /path/to/project && claude' Enter")

# 3. 等待启动后发送任务
terminal("sleep 5 && tmux send-keys -t claude-work '重构auth模块使用JWT' Enter")

# 4. 监控进度
terminal("sleep 15 && tmux capture-pane -t claude-work -p -S -50")

# 5. 发送后续任务
terminal("tmux send-keys -t claude-work '添加单元测试' Enter")

# 6. 退出
terminal("tmux send-keys -t claude-work '/exit' Enter")
```

**适用场景：**
- 多轮迭代（重构→评审→修复→测试）
- 需要人工决策的任务
- 探索性编码
- 需要使用slash命令（`/compact`, `/review`, `/model`）

---

## PTY 对话框处理

### Dialog 1: Workspace Trust（首次访问目录）

```
❯ 1. Yes, I trust this folder ← 默认（直接Enter）
  2. No, exit
```

**处理：** `tmux send-keys -t <session> Enter`

### Dialog 2: Bypass Permissions（仅使用 --dangerously-skip-permissions）

```
❯ 1. No, exit ← 默认（错误选择！）
  2. Yes, I accept
```

**处理：** 先Down再Enter
```bash
tmux send-keys -t <session> Down && sleep 0.3 && tmux send-keys -t <session> Enter
```

---

## CLI 常用参数

| 参数 | 作用 |
|------|------|
| `-p, --print` | 非交互单任务模式 |
| `--max-turns N` | 限制agentic循环次数（print模式） |
| `--allowedTools ...` | 白名单工具 |
| `--dangerously-skip-permissions` | 自动批准所有工具使用 |
| `--output-format json` | JSON格式输出 |
| `--json-schema ...` | 结构化JSON输出 |
| `--model ...` | 选择模型（sonnet/opus/haiku） |
| `--effort ...` | 推理深度（low/medium/high/max） |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **认证失败** | `claude auth status` 显示未登录 | 运行 `claude auth login` 重新认证 |
| **权限对话框卡住** | tmux会话无响应 | 检查是否需Down+Enter处理权限对话框 |
| **print模式超时** | > 120秒无输出 | 增加timeout或改用interactive模式 |
| **工具权限被拒** | Claude提示需要权限 | 添加 `--allowedTools` 或交互式批准 |
| **上下文溢出** | Claude输出质量下降 | 使用 `/compact` 或 `/clear` 清理上下文 |
| **连续失败** | 同一任务3次失败 | 暂停，人工诊断问题根因 |
| **tmux会话残留** | 会话未正常退出 | `tmux kill-session -t claude-work` 清理 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查认证就运行** | 启动失败 | 先运行 `claude auth status` |
| **print模式不设max-turns** | 可能无限循环 | 始终设置 `--max-turns 5-10` |
| **interactive模式不监控** | 无法知道进度 | 定期 `tmux capture-pane` 检查 |
| **忽略对话框默认值** | 权限被拒绝 | 了解对话框默认选择，正确处理 |
| **多个任务共用tmux会话** | 上下文混乱 | 每个任务独立会话 |

### 禁止的模式

- ❌ 不验证结果就直接提交代码
- ❌ 不检查Claude的输出是否完整
- ❌ 忽略Claude的警告/提示
- ❌ 在print模式中使用需要交互的功能

---

## 成本优化

| 技巧 | 节省 |
|------|------|
| `--effort low` 简单任务 | ~50% token |
| `--max-turns 5` 限制循环 | 防止 runaway |
| `--bare` CI/脚本模式 | 跳过插件开销 |
| `--allowedTools` 限制工具 | 减少不必要操作 |
| 管道输入代替读文件 | 减少context |

---

## 验证清单

- [ ] Claude Code 已安装且认证
- [ ] 选择了正确的模式（print/interactive）
- [ ] print模式设置了 `--max-turns`
- [ ] interactive模式有监控计划
- [ ] 结果已验证（代码可运行/测试通过）
- [ ] tmux会话已清理（如使用interactive）

---

## 相关技能

| 技能 | 用途 |
|------|------|
| `codex` | OpenAI Codex CLI替代方案 |
| `opencode` | OpenCode CLI替代方案 |
| `subagent-driven-development` | 多子代理协作 |

---

## 参考资源

- `references/claude-code-troubleshooting.md` — 常见问题排查
- `references/claude-code-cost-optimization.md` — 成本优化指南
- `references/claude-code-security-best-practices.md` — 安全最佳实践

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.2.0 | 2026-06-03 | 探索性重写：精简结构+失败模式+反例黑名单+references |
| 2.1.0 | - | 添加interactive模式详细指南 |
| 2.0.0 | - | 添加print模式深度指南 |
| 1.0.0 | - | 初始版本 |
