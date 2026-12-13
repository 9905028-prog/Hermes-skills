# 智能模型调度策略

> 通过 SOUL.md 规则实现，非 Hermes 内置功能。

## 架构

```
sensenova-flash-lite（主控/编排层）
  ├─ 接收指令 + 判断任务难度
  ├─ 简单/中等 → 自己直接执行（~15s 响应）
  └─ 复杂 → delegate_task 派子代理给更强模型
         ↓
      执行结果返回 → 自己校验质量 → 输出结论
```

## 难度判断标准

| 难度 | 特征 | 示例 |
|------|------|------|
| **简单** | 单轮对话、信息查询、格式转换、简单计算 | hello、天气、翻译、简单解释 |
| **中等** | 2-5轮推理、数据对比、多条件筛选、轻度分析 | 股市对比、产品推荐、文本摘要 |
| **复杂** | 多轮深度推理、代码生成、架构设计、数据分析报告、长文创作 | 期货分析报告、复杂 Excel 建模、多源数据整合 |

## 关键限制

**`delegate_task` 不会自动切换模型**。子代理默认继承当前会话的 provider/model（sensenova-flash-lite）。要使用不同模型，必须在 `goal` 字段中显式写明：

```python
delegate_task(
    goal="用 provider sensenova-deepseek model deepseek-v4-flash 执行以下任务：..."
)
```

## 子代理模型池（按推荐度排序）

| Provider | 模型 | 响应时间 | 适用场景 |
|----------|------|---------|---------|
| sensenova-deepseek | deepseek-v4-flash | ~15s | 复杂推理、代码、数据分析 |
| nvidia | stepfun-ai/step-3.7-flash | ~19s | 函数调用、结构化推理 |
| nvidia | minimaxai/minimax-m2.7 | ~15s | 长文本生成、创意写作 |
| nvidia | meta/llama-3.3-70b-instruct | ~15-20s | 综合推理、多轮分析 |
| nvidia | mistralai/ministral-14b-instruct-2512 | ~10-15s | 快速中等任务 |
| openrouter | google/gemma-4-31b-it:free | ~25-35s | 免费兜底 |
| openrouter | nvidia/nemotron-3-nano-30b-a3b:free | ~25-35s | 免费兜底 |

## OpenRouter 免费模型清单（2026-07-22）

所有带 `:free` 后缀的模型：

```
google/gemma-4-31b-it:free          # 推荐，质量最稳
google/gemma-4-26b-a4b-it:free
nvidia/nemotron-3-ultra-550b-a55b:free   # 最大最强
nvidia/nemotron-3-super-120b-a12b:free
nvidia/nemotron-3-nano-30b-a3b:free
nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free
nvidia/nemotron-nano-12b-v2-vl:free       # 视觉+对话
nvidia/nemotron-nano-9b-v2:free
openai/gpt-oss-20b:free
poolside/laguna-xs-2.1:free
poolside/laguna-s-2.1:free
poolside/laguna-m.1:free
cohere/north-mini-code:free
nvidia/nemotron-3.5-content-safety:free   # 安全审核，不推荐日常用
openrouter/free                          # 智能路由，自动选最佳
```

## Pitfall

- **不要以为 delegate_task 会自动选模型** — 必须显式指定
- **不要派子代理做简单任务** — 自己直接做更快（~15s vs 子代理开销）
- **校验子代理结果** — 子代理可能理解偏差，主控必须自己判断结果质量
- **不要在 goal 中泄露密钥** — 子代理有完整工具访问权

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-07-22 | 初始创建，基于 SOUL.md 智能模型调度规则 |
