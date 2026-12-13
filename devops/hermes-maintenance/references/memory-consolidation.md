# Memory Consolidation Patterns

## memory 工具批量操作要点（2026-07-31 实测）

### 1. all-or-nothing 机制

memory 批量操作（`operations` 数组）是**原子提交**：任一条匹配失败，整批不执行，所有操作回滚。

```python
# 错误：某条匹配不到 → 整批失败
memory(operations=[
  {"action": "remove", "old_text": "不存在的文本"},  # ← 失败
  {"action": "remove", "old_text": "存在的文本"},      # ← 也被回滚
])
```

### 2. substring 冲突陷阱

如果两条 memory 条目 A 和 B，其中 B 的开头是 A 的精确前缀（B = A + 额外内容），用 A 作为 `old_text` 会**同时匹配两条**，报错 `matched multiple distinct entries`。

**解决**：用 A 独有的结尾字符串（不含在 B 里的部分）作为 `old_text`，或直接用 B 独有的中间段落。

示例：
```
条目1（短）：用户关注商品期货投资...\n用户偏好设置自动化守护机制（cron任务、watchdog脚本、后台服务自动重启）。

条目2（长）：用户关注商品期货投资...\n用户偏好设置自动化守护机制（cron任务、watchdog脚本、后台服务自动重启）。\n用户偏好中文沟通...
```

`old_text="用户偏好设置自动化守护机制（cron任务、watchdog脚本、后台服务自动重启）。"` → 只匹配条目1

### 3. 系统防循环保护

memory 工具同一回合内多次失败会触发防循环保护（约4次失败后），禁止继续调用 memory。此时应停手，下次会话再处理剩余条目。

### 4. 推荐策略

- **先批量移除确定不会冲突的条目**（独立条目、无子串关系）
- **对子串冲突的条目单独处理**（不用 batch，用单条 `remove`）
- **一次清理不超过 15-20 条**，避免触发防循环保护
- **USER.md 内容**通过 memory(target='user') 清理，与 memory(target='memory') 是分开的桶

### 5. 效果对比

| 指标 | 初始 | 清理后 |
|------|------|--------|
| 字符使用 | 9,275 / 10,000 (92%) | 2,129 / 10,000 (21%) |
| 条目数 | 30 | 6 |

## 未管理 Skill 归档

### curator list-unmanaged 输出解读

- `activity=0 last_activity=never` → 从未使用，可安全归档
- `activity=N last_activity=Xd ago` → 有使用但长期未活跃

### 批量归档

```bash
for s in api-design audiocraft-audio-generation download-annual-reports ...; do
  hermes curator archive $s 2>&1
done
```

注意：`curator archive` 在找不到完全匹配时可能 fallback 到最近似的，输出路径可能与原 skill 名不同（如 `audiocraft-audio-generation` 归档为 `audiocraft-20260731124555`）。