---
name: test-then-report
description: "完成前必须验证。触发：验证后报告、test-then-report、validate before claim"
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [[testing, verification, reporting, quality]]
---


# Test Then Report

> **v2.0.0 — 2026-06-07** 补充关键结构

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 声称完成前 | 确认已运行相关检查 |
| **CHECKPOINT-2** | 报告前 | 确认报告包含关键结论 + 附加模型执行信息块（模型名称、耗时、Token 用量） |
| **CHECKPOINT-3** | 输出后 | 验证每条消息末尾已附正确模型执行信息块 |
| **STOP** | 检查失败 | 先修复再报告 |

**豁免**：纯查询/阅读/文案任务、用户明确说"不用跑测试"、无代码修改的信息检索任务。

---

## 核心纪律

**Never claim done without verifying.**

### 验证流程

```
完成修改 → 运行检查 → 检查通过? → 是 → 输出报告
                    ↓ 否
                 修复问题 ←─┘
```

### 必须运行的相关检查

| 语言/环境 | 检查命令 | 说明 |
|-----------|---------|------|
| **Python** | `python -m pytest` 或 `pytest` | 单元测试 |
| **Python** | `python -m mypy .` 或 `ruff check` | 类型/lint |
| **LLM 模型直调** | `terminal` 运行 Python 脚本（勿用 `execute_code`） | `execute_code` kernel 不继承 shell 环境变量（如 `NVIDIA_API_KEY` 会读 None）；先 `models.list()` 确认端点真实模型 ID；推理模型（Nemotron 等）优先读 `content`，为空再读 `reasoning_content`，`max_tokens` 建议 ≥200 避免截断 |
| **JavaScript** | `npm run test` 或 `yarn test` | 单元测试 |
| **Go** | `go test ./...` | 单元测试 |
| **Rust** | `cargo test` | 单元测试 |
| **Docker** | `docker build .` | 构建验证 |
| **通用** | `python -c "import <module>"` | 导入验证 |

---

## 模型执行信息块生成（CHECKPOINT-2/3 的具体手段）

CHECKPOINT-2/3 要求报告末尾附模型/耗时/Token 信息块。生成方法按运行上下文分：

- **普通会话**：数据在 `~/.hermes/logs/agent.log` 的 `API call #N:` 行，agent 可用 `grep 'API call' ~/.hermes/logs/agent.log | tail -3` 取最近调用并求和；拿不到标 N/A，不编造。
- **cron agent 任务**：agent 不知道自己的 session id（`local-<uuid>`），必须按任务 ID 解析。用 `python3 ~/.hermes/scripts/cron_get_model_footer.py --job-id <JOB_ID>`（terminal 执行），输出直接追加到响应末尾。若返回 N/A，回退 `grep 'API call' ~/.hermes/logs/agent.log | tail -3`，仍失败则标 N/A 并说明原因。完整机制与坑（Python glob 不展开 `~`、正则容忍可选 `cache=` 字段）见 `cron-job-patterns` Failure Mode #32。

---

## 报告格式

**结论先行，不给作业**

```
What changed       | 修改了哪些文件 + 变更摘要
What was verified  | 跑了哪些检查 + 结果
What wasn't (why)  | 哪些没测 + 原因（环境/依赖/权限）
Remaining risks    | 边缘情况/未覆盖场景
```

### 正确示例 ✅

```
What changed       | 修改了 auth.py 的 JWT 解码函数
What was verified  | pytest tests/test_auth.py - 3/3 通过
What wasn't (why)  | 集成测试因缺少测试数据库未运行
Remaining risks    | 极端 token 长度 > 4096 字符未测试
```

### 错误示例 ❌

```
我帮你修好了 auth.py。请运行测试看看。
→ 这是"给作业"，不验证就推给用户
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **检查未运行** | 报告无"verified"节 | 回溯运行检查 |
| **检查命令不存在** | `command not found` | 标注"无法运行+原因"，尝试替代检查 |
| **测试环境缺失** | `ModuleNotFoundError` | 标注依赖缺失，输出安装命令（如 `pip install <pkg>`） |
| **构建失败** | 非零退出码 | 报告失败详情和具体错误行 |
| **编造检查结果** | 实际未运行但声称通过 | 诚实报告"未验证"，不要编造 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **声称"should work"不验证** | 用户发现 bug | 实际运行检查再报告 |
| **"looks good"后无结果** | 无法复现 | 给出具体检查输出 |
| **推给用户测试** | "请运行试试" | 你自己跑，给出结果 |
| **编造检查结果** | 严重误导 | 诚实报告阻塞原因 |
| **跳过 lint** | 潜在格式问题 | 至少运行相关 lint 工具 |
| **把诊断工具告警当故障上报** | 工具静态检查 ✗ 未对照原始来源（config/凭据文件）复核 | 先复核：如 doctor "No credentials" 但 config 用 `${ENV}` 间接引用且变量存在 → 判误报再报告；误报当故障报给用户会被打回 |

---

## 验证清单

- [ ] 最相关的检查（测试/lint/构建）已运行
- [ ] 报告不包含"请自己试"的说法
- [ ] 报告包含 4 要素（What/Verified/Not/Risks）
- [ ] 未运行项标注了具体原因
- [ ] 剩余风险已说明

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.1.0 | 2026-06-10 | 优化: 修复2处软化措辞为具体指令 |
| 2.0.0 | 2026-06-07 | 补充检查点/失败模式/黑名单/验证清单/版本历史 |
| 2.1.0 | 2026-06-18 | 优化: 清理重复内容/补充缺失结构 |
| 1.0.0 | - | 初始版本 |
## 🔄 工作流

```
1. 接收任务 → 确认需求
2. 执行操作 → 按步骤完成
3. 验证结果 → 检查输出
4. 交付成果 → 输出报告
```

