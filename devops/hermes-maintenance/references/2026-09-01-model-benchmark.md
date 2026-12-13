# 2026-09-01 Model Benchmark — agnes + LongCat 实测

> 触发：用户在备份 config 中发现 agnes / LongCat 两个新 provider 的 API key，要求加入 config 并实测所有模型选主模型。
> 方法：同一道编程+推理混合题，直接 API POST `/chat/completions`，记录总耗时、`content` 字数、`reasoning_content` 字数、`message` 字段键集合。

## 题目（综合能力基准，非 ping）

```
请用中文简要回答：
1. Python 中 list 的 sort() 和 sorted() 区别？
2. 写一个一行代码实现冒泡排序。
3. 用一句话总结 TCP 三次握手。
```

## 结果矩阵（非流式请求，Hermes Python 3.13.12）

| 模型 | Provider | 总耗时 | content 字数 | reasoning 字数 | message 字段 | 结论 |
|------|----------|--------|-------------|----------------|--------------|------|
| **agnes-2.5-flash** | agnes | **2.8s** | **722** | — | `content, role` | ✅ 直接给答案 |
| **agnes-2.5-pro** | agnes | 3.1s | 0 | 916 | `content, role, reasoning_content` | ⚠️ reasoning-only |
| deepseek-v4-flash | sensenova-deepseek | 5.0s | 0 | 1262 | `role, content, reasoning_content` | ⚠️ reasoning-only |
| LongCat-2.0 | longcat | 10.2s | 0 | 739 | `role, reasoning_content` | ⚠️ reasoning-only |
| sensenova-6.7-flash-lite | sensenova-flash | 17.9s | 0 | 0 | `role, reasoning` | ❌ 慢 + 无输出 |

## 关键结论

**只有 agnes-2.5-flash 把完整结论写进 `content`。** 其他模型都只把答案写进 `reasoning_content`（思维链字段），`content` 为空字符串。

- **主模型应选 agnes-2.5-flash**：2.8s + 直接给结论。主模型的高频角色（日常任务、任务分配下达）要"给结论、不绕弯"，reasoning-only 模型把大量 token 耗在思维链上、最终 `content` 空，Hermes 虽会尝试把 reasoning 当正文用，但话痨且浪费。
- **deepseek-v4-flash**（旧主模型）虽然 5.0s 快，但 reasoning-only，不适合做日常主模型。更适合复杂推理子任务。
- **agnes-2.5-pro** 质量略高但 3.1s 且 reasoning-only，适合深度任务，不适合主模型。
- **LongCat-2.0** 10.2s 偏慢，且只有 reasoning_content，做 fallback 兜底即可。
- **sensenova-6.7-flash-lite** 17.9s 又慢又无可见输出，fallback 链中优先级最低。

## 速度排序（TTFT 流式实测，另一轮）

| 模型 | TTFT | 总耗时 |
|------|------|--------|
| agnes-2.5-pro | 0.6s | 3.5s |
| agnes-2.5-flash | 0.7s | 1.9s |

## 测试陷阱（写入主技能）

1. **跨 provider 响应结构不同**：`message` 的键集合不同，取字段前先用 `list(msg.keys())` 探明。统一 `msg.get('content') or msg.get('reasoning_content') or msg.get('reasoning')`。
2. **reasoning-only 模型**：`content` 为空、`reasoning_content` 有值 = 模型正常回答，不是失败。基准测试要区分"content 字数"和"reasoning 字数"两列，否则误判。
3. **流式 vs 非流式**：非流式（`stream=false`）返回完整 `message`，便于解析；流式（TTFT）对 reasoning 分块分散，解析成本高。
4. **系统 Python 3.14 SSL 坑**：`/usr/bin/python3` 的 urllib 会报 `CERTIFICATE_VERIFY_FAILED`，基准测试用 Hermes 自身 Python 或 `ssl._create_unverified_context()`。
5. **Agnes 连通性偶发**：同一 key 同一模型，前一次 HTTP 426、重试一次即 200。加 provider 前至少重试 2-3 次。
6. **Agnes 模型全名**：`2.5-flash` 实际全名 `agnes-2.5-flash`，GET `/models` 拿到清单后再测。

## 已执行的 config 变更

- 新增 `providers.longcat`（base_url + api_key）
- 新增 `providers.agnes`（base_url + api_key）
- `fallback_providers` 重建为 8 项：
  ```
  1. sensenova-6.7-flash-lite (sensenova-flash)
  2. openrouter/free (openrouter)
  3. minimaxai/minimax-m2.7 (nvidia)
  4. minimax/minimax-m3:free (openrouter)
  5. agnes-2.5-flash (agnes)
  6. deepseek-v4-flash (sensenova-deepseek)
  7. LongCat-2.0 (longcat)
  8. inclusionai/ling-3.0-flash-fin:free (openrouter)
  ```
- `model.aliases` 新增：`agnes-text` → `agnes-2.5-flash`，`agnes-pro` → `agnes-2.5-pro`，`agnes-image` → `agnes-image-2.5-flash`，`agnes-video` → `agnes-video-2.5-flash`
- ⚠ 注意：`model.main` 当时为 `None`，`model.default` 为 `deepseek-v4-flash`。用户最后问主模型推荐，**尚未执行切换**（等待用户最终指令）。

## Agnes 完整模型清单（GET /models）

- 文本：`agnes-2.5-flash` / `agnes-2.5-pro` / `agnes-2.0-flash` / `agnes-2.5-pro-alpha` / `agnes-2.5-pro-beta`
- 图像：`agnes-image-2.5-flash` / `agnes-image-2.1-flash`
- 视频：`agnes-video-2.5` / `agnes-video-2.5-flash` / `agnes-video-v2.0`

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-09-01 | 初始：5 模型综合基准 + agnes/LongCat 实测 + 主模型推荐数据 |