---
name: agent-orchestration
description: 多代理并行编排模式。根据任务类型自动选择代理角色，支持并行执行独立任务。源自 ECC 的 AGENTS.md 和 agents/ 体系。
origin: ECC v2.0
version: 1.1.0
---

# Agent 编排技能

基于 ECC 的 49 个专用代理体系，为 Hermes Agent 提供多角色协作模式。

## 核心原则

1. **Agent-First** — 优先委托给专用代理处理领域任务
2. **并行优先** — 对独立操作使用并行执行，而非顺序
3. **多视角分析** — 复杂问题使用分角色子代理

## 代理角色决策树

```
任务类型 → 选择代理
│
├── 复杂功能/重构 → planner (规划)
├── 系统设计/架构 → architect (架构)
├── 新功能/bug修复 → tdd-guide (TDD)
├── 代码编写后 → code-reviewer (审查)
├── 安全敏感代码 → security-reviewer (安全)
├── 构建失败 → build-error-resolver (修复)
├── 文档更新 → doc-updater (文档)
├── 性能优化 → performance-optimizer (性能)
├── 死代码清理 → refactor-cleaner (清理)
└── 自主循环 → loop-operator (循环控制)
```

## 并行执行模式

**适用场景**：独立操作、多视角分析

```markdown
# 好：并行执行
同时启动 3 个子代理：
1. 代理 1：认证模块安全分析
2. 代理 2：缓存系统性能审查  
3. 代理 3：工具类型检查

# 坏：不必要的顺序
先代理 1，然后代理 2，然后代理 3
```

## 多视角分析框架

对于复杂问题，使用分角色子代理：

| 角色 | 关注点 |
|------|--------|
| 事实审查者 | 验证前提假设是否正确 |
| 高级工程师 | 技术实现可行性 |
| 安全专家 | 安全漏洞、OWASP Top 10 |
| 一致性审查者 | 与现有代码风格一致性 |
| 冗余检查者 | 识别重复代码、过度设计 |

## 代理调用模板

```markdown
## 子代理 1: [角色名称]
**目标**: [具体任务]
**上下文**: [相关文件、错误信息]
**约束**: [时间、资源限制]
```

## 置信度过滤

报告问题时应用置信度过滤：

- **报告**：>80% 确定是真实问题
- **跳过**：风格偏好（除非违反项目规范）
- **跳过**：未更改代码中的问题（除非 CRITICAL 安全）
- **合并**：相似问题合并报告（如 "5 个函数缺少错误处理"）

## 与其他技能集成

- `code-review` — 代码编写后自动触发审查
- `tdd-workflow` — 新功能强制先写测试
- `security-review` — 安全敏感代码强制审查
- `continuous-learning` — 从代理协作中学习模式
- `hermes-web-ui-maintenance` — 后台服务守护与自动重启

## 失败模式

| 失败场景 | 触发条件 | 缓解措施 |
|----------|----------|----------|
| 代理选择不当 | 任务类型模糊 | 使用 planner 先规划 |
| 并行过度 | 任务有依赖 | 检查依赖关系，顺序执行 |
| 上下文丢失 | 子代理无历史 | 通过 context 字段传递关键信息 |
| 结果验证缺失 | 子代理自报成功 | 要求返回可验证 handle（URL、ID、路径） |

## 验证清单

- [ ] 任务是否适合并行？（独立操作）
- [ ] 代理角色是否匹配任务类型？
- [ ] 是否传递了足够的上下文？
- [ ] 是否要求了可验证的输出？
- [ ] 是否设置了合理的置信度过滤？

## 🔴 检查点设计

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 任务开始前 | 确认任务是否适合并行（独立操作） |
| **CP-2** | 代理选择 | 从决策树中选择匹配角色的代理 |
| **CP-3** | 委托前 | 通过 context 字段传递足够的上下文信息 |
| **CP-4** | 委托时 | 要求子代理返回可验证的 handle（URL、ID、路径） |
| **STOP** | 发现依赖关系 | 有依赖的任务必须顺序执行，不能并行 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 并行执行有依赖的任务 | 先检查依赖关系，有依赖则顺序执行 |
| ❌ 子代理无上下文 | 通过 context 字段传递关键文件、错误信息 |
| ❌ 接受子代理自报"成功" | 要求返回可验证 handle（URL、ID、绝对路径） |
| ❌ 报告风格偏好问题 | 置信度过滤，>80% 确定才报告 |
| ❌ 报告未更改代码中的问题 | 除非 CRITICAL 安全，否则跳过 |

## Service Watchdog 模式

**适用场景**：长期运行的后台服务（dashboard、api_server、evolve_server 等）需要自动守护，防止意外退出。

### 实现步骤

1. **编写 watchdog 脚本**（`~/.hermes/scripts/<service>-watchdog.sh`）
   ```bash
   #!/usr/bin/env bash
   set -euo pipefail
   LOG_DIR="$HOME/.hermes/cron/<service>-logs"
   mkdir -p "$LOG_DIR"
   
   # 检测进程
   if ! ps aux | grep -v grep | grep -q "your-command"; then
       echo "[$(date)] 启动服务..." >> "$LOG_DIR/service.log"
       nohup your-command >> "$LOG_DIR/service.log" 2>&1 &
   fi
   ```

2. **创建 cron 任务**（每 5 分钟检查）
   ```
   hermes cron create "5m" "检查服务是否运行" --name "<service> 守护" --deliver origin --no-agent --script <service>-watchdog.sh
   ```

3. **端口冲突处理**：如果默认端口被占用，更换端口（如 8000→8002），并更新 watchdog 脚本

### 验证清单

- [ ] watchdog 脚本已写入 `~/.hermes/scripts/`
- [ ] cron 任务已创建并验证 `hermes cron list`
- [ ] 日志目录已创建 `~/.hermes/cron/<service>-logs/`
- [ ] 手动测试：`bash <script>` 后确认进程启动
- [ ] 端口无冲突：`netstat -ano | grep <port>`

## Cron 推送限流诊断

**症状**：Cron 任务执行成功（`ok`），但 `⚠ Delivery failed: Weixin send failed: iLink sendmessage rate limited: ret=-2`

**根因**：微信 iLink 接口有**每日消息配额上限**，不是单纯的时间间隔问题。即使任务间隔 15~60 分钟，只要一天内推送次数超过配额，后续全部限流。

**解决方案**：

| 方案 | 操作 | 适用场景 |
|------|------|---------|
| 合并同类任务 | 将相似任务合并为一个，减少推送次数 | 多个任务推送内容相似 |
| 拉开时间间隔 | 将多个推送任务分散到不同时间点 | 任务内容不同，需分别推送 |
| 本地 fallback | 配置 cron 同时保存本地文件 | 推送失败时仍有记录 |

**推荐**：优先合并同类任务（天气+新闻、盘前+期货等），将每日推送从 5~8 次降至 3~4 次。

**验证**：`hermes cron list` 查看 `Last run` 状态和 `Delivery failed` 提示

### Cron 任务 `--repeat` 参数限制

**问题**：`hermes cron edit <job_id> --repeat forever` 报错 `invalid int value`

**原因**：`--repeat` 参数只接受整数（重复次数），不接受 `forever` 字符串。

**解决方案**：
- 创建时使用 `--repeat forever`（create 命令支持）
- 编辑时改用 `--schedule "5m"` 保持循环调度，无需 `--repeat` 参数
- 或者创建时直接指定 `--repeat forever`，之后只修改 schedule 而不碰 repeat

| 操作 | 命令 |
|------|------|
| 创建循环任务 | `hermes cron create "5m" "..." --name "xxx" --repeat forever` |
| 修改现有任务 | `hermes cron edit <job_id> --schedule "5m"`（不要加 `--repeat`） |

**验证**：`hermes cron list` 查看 `Repeat: ∞` 确认任务为无限循环

### hermes cron create 命令要点

**必需参数**：`hermes cron create` **必须**提供以下之一：
- `--skill <skill_name>`（关联技能）
- 或 positional prompt 参数

**不存在的参数**：`--enabled-toolsets` **不是** `cron create` 的合法参数。工具集由关联的 skill 自动决定。

**多行提示词问题**：Positional prompt 参数无法处理多行文本（shell 会拆成多个参数）。

```bash
# ✅ 正确：--script + --skill 组合
hermes cron create "30 7 * * *" --name "任务名" --deliver weixin \
  --script script_name.py --skill some-skill

# ❌ 错误：多行 prompt 作为 positional 参数
hermes cron create "30 7 * * *" --name "任务名" --deliver weixin "$(cat prompt.md)"
```

**脚本模式**：使用 `--script` 时，脚本输出会作为 agent 的 prompt 上下文注入。脚本应输出任务指令文本。

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.3.0 | 2026-06-28 | 新增 iLink 每日配额根因分析、任务合并方案、hermes cron create 命令要点（--script+--skill 组合、--enabled-toolsets 非法参数） |
| 1.2.1 | 2026-06-10 | 新增 Cron 任务 `--repeat forever` 替代方案（改用 `--schedule "5m"` 实现持续循环） |
| 1.2.0 | 2026-06-10 | 新增 Service Watchdog 模式（后台服务自动守护）、Cron 推送限流诊断 |
| 1.1.0 | 2026-06-09 | 新增🔴检查点设计、🚫反例黑名单 |
| 1.0.0 | 2026-06-08 | 初始版本，源自 ECC AGENTS.md |