# Hermes Skills 命令参考

## 技能管理命令

### 查看技能列表
```bash
hermes skills list                    # 列出所有已安装技能
hermes skills list --enabled-only     # 只显示已启用的技能
hermes skills list --source hub       # 只显示hub安装的技能
```

### 技能配置（交互式）
```bash
hermes skills config                  # 交互式配置技能启用/禁用
# → 选择平台（1. All platforms）
# → 选择 "1. Toggle individual skills" 或 "2. Toggle by category"
```

**注意：** `hermes skills config` 是交互式 TUI，无法通过脚本批量执行。

---

## 技能归档/恢复（推荐）

### 归档（禁用）技能
```bash
hermes curator archive <skill-name>   # 归档单个技能
hermes curator archive --all          # 归档所有（谨慎使用）
```

### 恢复（启用）技能
```bash
hermes curator restore <skill-name>   # 恢复单个技能
hermes curator restore --all          # 恢复所有已归档技能
```

### 查看归档状态
```bash
hermes curator status                 # 查看curator状态和统计
hermes curator list-archived          # 列出所有已归档技能
```

### 核心概念

| 概念 | 说明 |
|------|------|
| **归档（archive）** | 技能保留在磁盘，但不加载到prompt中 |
| **恢复（restore）** | 重新启用已归档的技能 |
| **核心技能** | 永不自动归档的技能（白名单） |
| **curator** | 后台任务，定期自动归档90天未使用的技能 |

---

## 批量操作脚本

使用 `scripts/skill-batch-manager.sh` 进行批量操作：

```bash
# 禁用所有不常用技能
bash ~/.hermes/scripts/skill-batch-manager.sh disable

# 启用所有已禁用技能
bash ~/.hermes/scripts/skill-batch-manager.sh enable

# 启用所有已归档技能（包括其他技能）
bash ~/.hermes/scripts/skill-batch-manager.sh enable-all

# 查看状态
bash ~/.hermes/scripts/skill-batch-manager.sh status

# 列出技能
bash ~/.hermes/scripts/skill-batch-manager.sh list
```

---

## 核心保护技能（永不自动归档）

```
hermes-agent
hermes-maintenance
skill-evolution-system
skill-evolver
darwin-skill
agent-orchestration
browser-automation
code-review
security-review
effective-communication
hermes-extension
plan
```

---

## 失败模式

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| `hermes skills config` 无法脚本化 | 交互式TUI | 使用 `hermes curator archive/restore` |
| 技能归档后找不到 | 未加载到prompt | 使用 `hermes curator restore` 恢复 |
| 误归档核心技能 | 未检查白名单 | 使用白名单机制，硬编码核心技能 |

---

*文档生成时间: 2026-06-21*
*关联技能: weekly-skill-cleanup*
