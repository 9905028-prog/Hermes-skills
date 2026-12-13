---
name: weekly-skill-cleanup
description: 每周日自动整理技能，停用不常用技能，用时启用
trigger_words: 技能整理, 技能停用, 技能启用, weekly cleanup, skill cleanup
version: 1.0.0
created: 2026-06-21
---

# 每周技能整理技能

## 功能
每周日自动检查技能使用频率，将长时间未使用的技能暂时停用，节省资源。

## 检查点设计
- [ ] 统计过去7天内各技能的使用次数
- [ ] 识别使用次数为0的技能
- [ ] 生成停用列表（排除核心技能）
- [ ] 执行停用操作
- [ ] 生成报告

## 工作流程

### 1. 统计技能使用情况
```bash
# 搜索过去7天的会话记录，统计技能使用
session_search --query "" --limit 100 --profile default
# 或使用hermes内置命令
hermes skill stats --days 7
```

### 2. 识别不常用技能
- 过去7天使用次数 = 0 的技能
- 排除以下核心技能（永不自动停用）：
  - `hermes-agent` - 系统配置
  - `hermes-maintenance` - 系统维护
  - `skill-evolution-system` / `skill-evolver` - 技能进化
  - `darwin-skill` - 技能优化
  - `agent-orchestration` - 多代理编排
  - `browser-automation` - 浏览器自动化
  - `code-review` - 代码审查
  - `security-review` - 安全审查
  - `effective-communication` - 沟通指导

### 3. 生成停用报告
报告格式：
```
## 技能整理报告 - YYYY-MM-DD

### 已停用技能 (N个)
- skill-name1: 上次使用 X天前
- skill-name2: 上次使用 Y天前

### 保留核心技能 (N个)
- hermes-agent (核心)
- ...

### 手动检查 (N个)
- skill-name3: 上次使用 Z天前（接近阈值）
```

### 4. 执行停用（使用 curator archive）

**推荐方式：使用批量管理脚本**（已创建 `scripts/skill-batch-manager.sh`）

```bash
# 禁用所有不常用技能
bash ~/.hermes/scripts/skill-batch-manager.sh disable

# 启用所有已禁用技能
bash ~/.hermes/scripts/skill-batch-manager.sh enable

# 查看状态
bash ~/.hermes/scripts/skill-batch-manager.sh status
```

**底层命令：**
```bash
# 归档（禁用）单个技能
hermes curator archive <skill-name>

# 恢复（启用）单个技能
hermes curator restore <skill-name>

# 列出已归档技能
hermes curator list-archived
```

### 5. 启用技能

```bash
# 批量启用（推荐）
bash ~/.hermes/scripts/skill-batch-manager.sh enable

# 启用所有已归档技能（包括其他技能）
bash ~/.hermes/scripts/skill-batch-manager.sh enable-all

# 单个启用
hermes curator restore <skill-name>
```

## 失败模式编码

| 失败场景 | 触发条件 | 缓解措施 |
|---------|---------|---------|
| 误停核心技能 | 核心技能列表未排除 | 使用白名单机制，硬编码核心技能 |
| 会话数据不足 | 新安装或数据清理 | 跳过本次整理，记录警告 |
| 命令执行失败 | hermes CLI不可用 | 记录错误，下次重试 |
| **交互式命令无法自动化** | 用户要求脚本批量操作 | **使用 `hermes curator archive/restore` 而非 `hermes skills config`** |
| **用户反感手动操作** | 用户说"不要让我手动" | 必须提供脚本化方案，不能让用户手动点击TUI |

## 关键发现（2026-06-21）

1. **`hermes skills config` 是交互式 TUI**：无法通过脚本批量执行，用户明确要求"不要让我手动操作"
2. **`hermes curator archive` 是正确命令**：可以脚本化批量归档技能
3. **`hermes curator restore` 恢复技能**：归档的技能可随时恢复
4. **批量脚本已创建**：`scripts/skill-batch-manager.sh` 提供 `disable`/`enable`/`status`/`list` 命令
5. **归档 ≠ 删除**：技能被归档后仍保留在磁盘，只是不加载到prompt中

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 统计技能使用频率完成 | 会话数据不可用 → 跳过本次整理 |
| Phase 2 | 识别不常用技能完成 | 核心技能误判 → 暂停，人工确认 |
| Phase 3 | 执行停用操作完成 | curator 命令失败 → 记录错误，下次重试 |
| Phase 4 | 生成报告完成 | 报告生成失败 → 记录警告 |

## 反例与黑名单

### 反例
- ❌ 不区分技能类别，全部按频率停用
- ❌ 停用后不生成报告
- ❌ 无恢复机制

### 黑名单（永不自动停用）
```
hermes-agent, hermes-maintenance, skill-evolution-system, 
skill-evolver, darwin-skill, agent-orchestration, 
browser-automation, code-review, security-review, 
effective-communication, hermes-extension, plan
```

## 验证清单

执行前：
- [ ] 确认当前技能列表
- [ ] 确认会话数据可用

执行后：
- [ ] 检查已停用技能数量
- [ ] 验证报告已生成
- [ ] 确认核心技能未被停用

## 版本历史

| 版本 | 日期 | 变更 |
|-----|------|------|
| 1.0.2 | 2026-06-21 | 修正命令：使用 `hermes curator archive/restore` 替代 `hermes skills config`（交互式TUI），添加批量脚本 `scripts/skill-batch-manager.sh`，记录用户偏好"不要手动操作" |
| 1.0.1 | 2026-06-21 | 修正命令：`hermes skill disable` 不存在，改为 `hermes skills config`（交互式TUI） |
| 1.0.0 | 2026-06-21 | 初始版本 |

## 参考资源

- `references/hermes-skills-commands.md` — hermes skills 命令参考（含启用/禁用流程）
- `scripts/skill-batch-manager.sh` — 批量管理脚本（`disable`/`enable`/`status`/`list` 命令）