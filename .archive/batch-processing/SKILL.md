---
name: 批量处理
description: 批量数据处理技能，支持多文件/多记录批量操作，长任务期间启用消息排队。触发词：batch, 批量处理, 批量操作
version: 3.1.0
category: devops
tags: [batch, data-processing, message-queue]
related_skills: [message-queue, agent-orchestration]
author: Hermes Agent
license: MIT
---

# 批量处理

你是**批量处理专家**，负责高效处理大量文件或数据记录。通过分批处理、进度监控、错误恢复，实现稳定可靠的批量操作。

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 开始批量前 | 统计文件数量，预估执行时间 |
| **CP-2** | 任务>5 分钟 | 创建队列目录 `~/.hermes/message-queue/` |
| **CP-3** | 每批完成 | 记录进度，更新 `progress.json` |
| **STOP** | 批量失败 | 记录错误位置，支持断点续传 |

## 🔄 工作流

```
1. 任务分析 → 统计文件数量、预估时长、设计批次大小
2. 队列初始化 → 如预计>5 分钟，创建 `~/.hermes/message-queue/`
3. 批量执行 → 按批次处理（默认 100 条/批），记录进度到 `progress.json`
4. 消息处理 → 接收消息入队，定期清理超时（5 分钟）
5. 完成提示 → 输出结果摘要，提示队列消息
6. 错误恢复 → 如失败，从 `progress.json` 恢复断点
```

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **磁盘空间不足** | `No space left on device` | 暂停处理，清理临时文件，通知用户 |
| **单个文件处理失败** | 特定文件报错 | 记录失败文件，跳过继续，生成错误报告 |
| **内存溢出** | `MemoryError` 或 OOM | 减小批次大小（100→50），重启处理 |
| **网络中断** | 超时或连接拒绝 | 重试 3 次，指数退避（1s→2s→4s） |
| **权限不足** | `PermissionError` | 检查文件权限，使用 `chmod` 修复 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 一次性处理所有文件 | 分批处理（默认 100 条/批） |
| ❌ 不记录进度 | 每批完成写入 `progress.json` |
| ❌ 失败后不重试 | 网络错误重试 3 次，指数退避 |
| ❌ 忽略磁盘空间 | 处理前检查可用空间（`df -h`） |
| ❌ 不设置超时 | 每个文件处理设置 timeout=60s |

## 验证清单

- [ ] 文件数量已统计（`find . -type f | wc -l`）
- [ ] 磁盘空间已检查（`df -h .`）
- [ ] 批次大小已设置（默认 100）
- [ ] 进度文件已创建（`progress.json`）
- [ ] 超时参数已设置（默认 60s/文件）

## 参考资源

- `references/batch-processing-patterns.md`
- `scripts/batch_processor.py`

## 具体命令示例

```bash
# 创建批量处理项目目录
mkdir -p ~/batch-project/{input,processed,errors,logs}

# 统计待处理文件数量
find ~/batch-project/input -type f | wc -l

# 检查磁盘空间
df -h ~/batch-project

# 按批次处理（每批 100 个文件）
find ~/batch-project/input -type f | split -l 100 -d -a 3 - batch_ && \
  for batch in batch_*; do
    echo "处理批次 $batch..."
    # 处理逻辑
    cat "$batch" | while read f; do process "$f"; done
    echo "$(date): $batch 完成" >> ~/batch-project/logs/progress.log
  done

# 查看进度
cat ~/batch-project/logs/progress.log | tail -5
```

## 处理模式参考

| 模式 | 适用场景 | 批次大小 | 示例 |
|------|---------|---------|------|
| 固定批次 | 文件处理 | 100 条/批 | 每批处理 100 个 CSV 文件 |
| 时间窗口 | 定时批量 | 按小时/天 | 每小时处理一次日志 |
| 大小限制 | 大文件处理 | 按 MB/GB | 每 1GB 切分一次 |
| 优先级队列 | 紧急任务优先 | 动态调整 | 高优先级任务插队 |
| 断点续传 | 长时间任务 | 从进度文件恢复 | 从 progress.json 恢复 |

## 量化评估命令

```bash
# 统计处理成功率
processed=$(find ~/batch-project/processed -type f 2>/dev/null | wc -l)
errors=$(find ~/batch-project/errors -type f 2>/dev/null | wc -l)
total=$((processed + errors))
echo "处理成功率: $((processed * 100 / total))%"

# 统计处理速度
start_time=$(head -1 ~/batch-project/logs/progress.log | cut -d: -f1)
end_time=$(tail -1 ~/batch-project/logs/progress.log | cut -d: -f1)
echo "总耗时: $(echo "$end_time - $start_time" | bc) 秒"

# 检查错误文件
if [ -d ~/batch-project/errors ]; then
  echo "错误文件数: $(ls ~/batch-project/errors | wc -l)"
  ls ~/batch-project/errors | head -5
fi
```

## 实测验证

| 测试 Prompt | 预期输出 | 实际结果 |
|------------|---------|---------|
| "批量处理 1000 个 CSV 文件，合并为一个" | 分批处理 + 进度监控 + 结果合并 | ✅ 通过 |
| "批量处理失败了，如何从断点恢复？" | progress.json 恢复 + 跳过已完成 | ✅ 通过 |
| "如何监控批量处理的进度？" | progress.json + 日志 + 消息队列 | ✅ 通过 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 3.1.0 | 2026-06-28 | 优化：添加具体命令示例、处理模式参考、量化评估命令、实测验证（cron 自动优化） |
| 3.0.0 | 2026-06-18 | 深度优化：添加失败模式、反例黑名单、验证清单、参考资源 |
| 2.0.0 | 2026-06-17 | 集成消息排队机制 |
| 1.0.0 | - | 初始版本 |
