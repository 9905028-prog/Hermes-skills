---
name: continuous-learning
description: 持续学习技能。从会话和编码任务中自动提取可复用模式，保存为技能。源自 ECC continuous-learning-v2 的 instinct 机制。
origin: ECC v2.0 / continuous-learning-v2
version: 1.1.0
---

# 持续学习

从会话中自动提取可复用模式，保存为技能供未来使用。

## 核心机制

借鉴 ECC 的 instinct 模型：

1. **观察** — 在任务完成后提取可复用的模式
2. **打分** — 置信度评分（0.3~0.9）
3. **保存** — 原子化的习惯/模式
4. **升级** — 相关模式聚类为完整技能

## 何时使用

- 完成复杂任务后（5+ 次工具调用）
- 发现了以下模式的重复出现：
  - 错误解决方案（`error_resolution`）
  - 用户纠正（`user_corrections`）
  - 框架/库变通方案（`workarounds`）
  - 有效的调试技术（`debugging_techniques`）
  - 项目特定约定（`project_specific`）

## instinct 格式

```yaml
# ~/.hermes/skills/learned/<name>.md
id: prefer-functional-style
trigger: "编写新函数时"
confidence: 0.7
domain: "code-style"
source: "project-xxx"
---

# Prefer Functional Style

## Action
在合适时使用函数式模式替代类模式。

## Evidence
- 观察了 5 次函数式偏好
- 用户曾纠正基于类的方案
```

## 置信度评分

| 分数 | 含义 | 行为 |
|------|------|------|
| 0.3 | 试探性 | 提示但不强制 |
| 0.5 | 适度 | 相关时应用 |
| 0.7 | 强 | 自动批准应用 |
| 0.9 | 几乎确定 | 核心行为 |

**置信度增加**当：
- 模式重复观察到
- 用户未纠正提示的行为

**置信度降低**当：
- 用户明确纠正
- 模式长时间未观察到

## 模式检测指南

| 模式类型 | 示例 | 操作 |
|----------|------|------|
| error_resolution | pip 安装失败 → 换国内源 | 保存为 workaround |
| user_corrections | "不要用 cat" → 用 read_file | 保存习惯 |
| workarounds | Windows 路径用 MSYS | 保存到 skill |
| debugging_techniques | 分步二分法定位 bug | 保存流程 |
| project_specific | 项目用 pytest + xdist | 保存到 memory |

## 作用域规则

| 模式类型 | 作用域 | 示例 |
|----------|--------|------|
| 语言/框架约定 | project | "用 pytest"，"用 Next.js App Router" |
| 代码风格 | project | "用函数式"、"优先 dataclass" |
| 安全实践 | **global** | "验证用户输入"、"净化 SQL" |
| 通用最佳实践 | **global** | "先写测试"、"始终处理错误" |
| 工具工作流偏好 | **global** | "先读再写"、"grep 替代查找" |
| Git 实践 | **global** | "Conventional Commits" |

## 生命周期

```
观察 → 模式检测 → instinct (0.3) → 多次确认 → instinct (0.7) → 技能
                                         ↑ 置信度提升                  ↓
                                    用户纠正 → instinct (0.3)    更新/删除
```

## 与其他技能集成

- `skill-evolution-system` — 管理技能生命周期
- `darwin-skill` — 自动评估技能质量
- `effective-communication` — 遵循已有的通信规范
- `verification-workflow` — cron 任务输出验证

## 支持文件

- `references/cron-debugging.md` — Cron 任务中断诊断指南
- `references/cron-prompt-simplification.md` — Cron prompt 简化策略
- `references/windows-path-fix.md` — Windows 路径处理注意事项
- `references/yahoo-finance-403.md` — Yahoo Finance API 403 错误规避指南

## 失败模式

| 场景 | 触发 | 缓解 |
|------|------|------|
| 过保存 | 每次任务都保存 | 只保存真正可复用的模式 |
| 置信度膨胀 | 单个实例高置信度 | 需要多次确认才提升 |
| 过时模式 | 项目演变但 instinct 未更新 | 置信度随时间衰减 |
| 跨项目污染 | React 习惯带到 Python | 检查作用域分配 |
| **cron 任务被中断** | 复杂 cron 任务（大量数据抓取 + 图表生成）输出只有 prompt 模板 | 检查输出文件大小/行数；拆分任务；增加超时 |
| **cron 任务未推送** | `deliver: "origin"` 仅回传会话上下文，后台 cron 无活跃会话 | 设置 `deliver: "weixin"` 主动推送 |
| **cron 任务"ok"但内容为空** | `hermes cron list` 显示 `ok` 但输出文件只有 prompt | 检查 `~/AppData/Local/hermes/cron/output/<job_id>/` 文件大小；只有 prompt 说明被中断 |
| **Yahoo Finance API 403** | 直接 curl/python 请求 Yahoo Finance | 使用浏览器工具模拟，或改用新浪财经/Investing.com API |

## 验证清单

- [ ] 模式是否可复用（非一次性）？
- [ ] 模式是否有明确的触发条件？
- [ ] 置信度是否反映了真实确信度？
- [ ] 作用域是 project 还是 global？
- [ ] 是否有反例或冲突模式？

## 🔴 检查点设计

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 保存前 | 确认模式可复用（非一次性） |
| **CP-2** | 置信度 | 单次观察 ≤0.3，多次确认才提升 |
| **CP-3** | 作用域 | 明确区分 project vs global |
| **CP-4** | 冲突检查 | 检查是否有冲突或过时的模式 |
| **STOP** | 置信度 >0.5 但仅单次观察 | 降低到 0.3，需要更多确认 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 每次任务都保存模式 | 只保存真正可复用的模式 |
| ❌ 单次观察高置信度 | 需要多次确认才提升置信度 |
| ❌ 项目习惯带到其他项目 | 检查作用域，project 模式不跨项目 |
| ❌ 忽略用户纠正 | 用户纠正后降低置信度 |
| ❌ 保存无触发条件的模式 | 必须有明确的触发条件 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-08 | 源自 ECC continuous-learning-v2 |