# 输出中断问题诊断与修复

> **日期**：2026-06-09  
> **来源**：会话中多次出现输出中断，经诊断发现 5 个根因

---

## 根因总览

| # | 根因 | 配置项 | 修复前 | 修复后 |
|---|------|--------|--------|--------|
| 1 | 消息长度硬限制 | `compression.hygiene_hard_message_limit` | 400 行 | **800 行** |
| 2 | 工具输出截断 | `tool_output.max_bytes` | 50,000 | **100,000** |
| 3 | 工具输出截断 | `tool_output.max_lines` | 2,000 | **4,000** |
| 4 | 工具输出截断 | `tool_output.max_line_length` | 2,000 | **4,000** |
| 5 | 上下文压缩阈值过高 | `compression.threshold` | 0.9 (90%) | **0.75 (75%)** |
| 6 | 最近消息保护不足 | `compression.protect_last_n` | 30 | **50** |
| 7 | 流式输出关闭 | `gateway.streaming.enabled` | false | **true** |

---

## 修复命令

```bash
# 1. 消息长度限制
hermes config set compression.hygiene_hard_message_limit 800

# 2. 工具输出限制
hermes config set tool_output.max_bytes 100000
hermes config set tool_output.max_lines 4000
hermes config set tool_output.max_line_length 4000

# 3. 上下文压缩
hermes config set compression.threshold 0.75
hermes config set compression.protect_last_n 50

# 4. 流式输出（需重启网关）
hermes config set gateway.streaming.enabled true
# 重启网关：hermes gateway restart（需在网关外部执行）
```

---

## 验证方法

```bash
hermes config show | grep -E "Threshold|hygiene|tool_output|streaming"
```

---

## 预防措施

1. **生成 tool calls 时务必附带响应文本** — 不能只有 tool calls 没有内容
2. **长回复分块输出** — 超过 400 行时主动分段
3. **工具输出过大时** — 用 `offset/limit` 分页读取，避免一次性加载
4. **复杂任务拆分** — 避免单次调用产生超大输出

---

## Memory 管理

| 问题 | 诊断 | 修复 |
|------|------|------|
| Memory 接近满额（98%） | 9 条条目占 2,825/3,000 字符 | 合并 3 条 Cron 相关条目为 1 条，释放 ~750 字符 |
| Memory 上限过低 | `memory_char_limit: 3000`, `user_char_limit: 1500` | 提升至 `10000` / `5000` |

### 合并策略

- 将多条相关但分散的条目合并为一条"汇总"条目
- 保留核心信息，删除冗余细节
- 优先级：用户偏好 > 环境配置 > 临时诊断

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-09 | 初始创建，记录 5 根因诊断 + 7 项修复 + memory 管理策略 |
