---
name: self-improving-meta-skill
description: "Self-Improving 元技能 — 自动捕获命令执行错误、工具失败、用户纠正和API失败模式，记录到patterns.json，阈值触发自动修补技能或创建新技能。配合cron定时生成改进报告。触发词：self-improve, 自我改进, 自进化, 错误模式, 用户纠正, 自动修补, error pattern, user correction。Do NOT use for: 一次性错误（需同一模式≥2次才触发修补，单次直接用 skill_manage 修）、通用事实记忆（走 memory 工具）、手工改写单个 SKILL.md（走 skill_manage patch）。"
---

# Self-Improving Meta-Skill

> **v1.0.0 — 2026-08-02** — 基于 Hermes Agent 现有基础设施（memory + fact_store + skill_manage + darwin-skill + skill-evolver）构建的自我进化闭环。启发自 ClawHub self-improving-agent（47万下载）。

---

## 核心理念

**不再等用户告诉我要改进，而是自己发现改进机会。**

```
┌─────────────────────────────────────────────────────┐
│              Self-Improving 闭环                      │
├─────────────────────────────────────────────────────┤
│                                                      │
│  错误/纠正发生 ──► 记录模式到 patterns.json            │
│       │                                              │
│       ▼                                              │
│  阈值检查 (count ≥ N) ──► 自动触发修补或创建技能       │
│       │                                              │
│       ▼                                              │
│  Cron 定时报告 ──► 推送改进要求给用户                  │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| **记录** | 错误/纠正发生时 | 无需确认，自动记录 |
| **阈值触发** | 同一模式出现 ≥2 次 | 需确认修补方案后再执行 |
| **自动修补** | 生成 skill patch 前 | 展示 diff，用户确认 |
| **创建新技能** | 同一模式出现 ≥3 次且无关联技能 | 用户确认创建 |
| **Cron报告** | 推送前 | 无待处理动作则静默跳过 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| patterns.json 损坏 | JSONDecodeError | 重建空数据库，旧数据备份到 patterns.json.bak |
| 脚本找不到技能路径 | find_skill_path 返回 None | 提示用户手动指定技能路径 |
| 修补写入失败 | write_file 报错 | 记录失败原因到 patterns.json 的 failed_patches 字段 |
| 自动修补不合理 | 用户拒绝修补 | 标记该模式为 "user_rejected"，降级不再自动触发 |
| 重复推送 | 用户抱怨"别老推" | 将 cron 频率从每周改为每月，或仅异常时推送 |
| 数据膨胀 | patterns.json 超过 1MB | 归档半年以上的已解决模式到 archive/ 目录 |

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 用户纠正一次就自动改技能 | 必须 ≥2 次同一模式才触发 |
| 不展示 diff 直接修补 | 修补前必须展示变更内容让用户确认 |
| 记录模式时包括隐私信息（路径、密码） | 只记录通用签名（如 "numpy version conflict"） |
| 忽略用户明确拒绝的修补 | 标记为 "user_rejected"，不再对该模式自动触发 |
| 每次错误都推送给用户 | 仅在阈值触发或有新修补要求时推送 |
| 数据越积越多不清理 | 每月归档一次已解决的旧模式 |

---

## 工作流

### 1. 记录模式（自动触发）

当以下情况发生时，自动调用 `record` 命令：

**终端命令失败：**
```bash
# 命令失败时的签名（在脚本中自动调用）
python ~/.hermes/skills/self-improving-meta-skill/scripts/self_improve.py record '{
  "type": "terminal_error",
  "signature": "numpy version conflict between hermes venv and workbuddy",
  "context": "cd ~/Documents/workboddy/sales-dashboard && PYTHONPATH=... python etl.py failed with numpy ABI version mismatch",
  "correction": "PYTHONPATH must exclude hermes venv, use workbuddy python directly",
  "skill": "data-application-optimization"
}'
```

**用户纠正：**
```bash
# 当用户纠正了你的做法时
python ~/.hermes/skills/self-improving-meta-skill/scripts/self_improve.py record '{
  "type": "user_correction",
  "signature": "restart-hermes must use powershell independent process, not schtasks",
  "context": "用户要求重启Hermes，我用了错误的方式",
  "correction": "powershell.exe -Command \"Start-Process powershell.exe ... -WindowStyle Hidden\"",
  "skill": "hermes-restart"
}'
```

**API 失败：**
```bash
python ~/.hermes/skills/self-improving-meta-skill/scripts/self_improve.py record '{
  "type": "api_failure",
  "signature": "glm-4-flash timeout >60s",
  "context": "custom glm-4-flash provider consistently times out",
  "correction": "remove from config, use sensenova-flash-lite or deepseek-v4-flash instead",
  "skill": "model-switching"
}'
```

### 2. 阈值检查

当脚本的 `record` 命令被调用后，自动检查阈值：

```python
# 内部逻辑（在 self_improve.py 中）
# count >= 2 → 提示修补关联技能
# count >= 3 → 要求创建新技能（如果无关联技能）
```

### 3. 自动修补流程

当同一模式出现 ≥2 次且有对应技能时：

1. 展示修补要求（diff 格式）
2. 等待用户确认
3. 确认后执行 `skill_manage(action='patch')`
4. 标记该模式为已解决 + 已修补

### 4. 每周报告（Cron 任务）

```bash
# 每周日 08:00 生成报告
python ~/.hermes/skills/self-improving-meta-skill/scripts/self_improve.py report
```

---

## 脚本说明

### `scripts/self_improve.py`

核心脚本，支持以下命令：

| 命令 | 用途 | 输出 |
|------|------|------|
| `record '{...}'` | 记录错误/纠正事件 | 确认消息 |
| `report` | 生成完整改进报告 | 保存到 `~/.hermes/self-improve/reports/` |
| `check` | 检查阈值并输出待处理动作 | JSON 格式的 actions 列表 |
| `stats` | 输出统计数据 | 键值对 |

### 数据文件

**`~/.hermes/self-improve/patterns.json`**

```json
{
  "version": 2,
  "patterns": [
    {
      "signature": "numpy version conflict between hermes venv and workbuddy",
      "type": "terminal_error",
      "count": 3,
      "first_seen": "2026-07-20 10:30:00",
      "last_seen": "2026-08-01 14:22:00",
      "contexts": ["..."],
      "corrections": ["PYTHONPATH must exclude hermes venv"],
      "related_skills": ["data-application-optimization"],
      "patched_skill": "data-application-optimization",
      "resolved": true
    }
  ],
  "meta": {
    "last_updated": "2026-08-02 08:00:00",
    "total_incidents": 47
  }
}
```

---

## 集成进我的日常行为

**每次用户纠正我时，我应该：**
1. 记录到 memory（现有习惯）
2. 同时调用 `self_improve.py record` 记录模式签名
3. 如果签名已存在（count≥2），检查是否需要修补技能

**每次命令执行失败时，我应该：**
1. 记录错误模式到 patterns.json
2. 检查是否有已记录的纠正方案
3. 如果有，直接应用纠正方案

**每次使用技能前，我应该：**
1. 快速检查 patterns.json 中是否有该技能的已知失败模式
2. 如果有，跳过已知的坑

**每次完成记忆相关任务后，我应该：**
1. 检查 MEMORY.md/USER.md 容量是否超限
2. 运行 `memory_maintenance.py check` 检测重复/过时内容
3. 如有低风险过时内容，自动清理（auto-clean）
4. 如有高风险变更，展示 diff 等待确认

---

## 验证清单

- [ ] `scripts/self_improve.py` 可执行
- [ ] `record` 命令能正确写入 patterns.json
- [ ] `report` 命令能生成结构化报告
- [ ] `check` 命令能正确检测阈值触发
- [ ] 阈值 2 次触发修补提示
- [ ] 阈值 3 次触发创建新技能提示
- [ ] 用户拒绝后标记 user_rejected
- [ ] 报告不含隐私信息
- [ ] Cron 任务配置正确

---

## 触发词

self-improve | 自我改进 | 自进化 | 错误模式 | 用户纠正 | 自动修补 | error pattern | user correction | 自我复盘 | 我学到了什么 | 这个错误我见过

---

## 参考资源

- ClawHub self-improving-agent: 47万下载，评分4.9/5.0
- Proactive Agent: 17.2万下载，通过WAL协议和自主Cron让代理主动服务
- `darwin-skill` — 用于评估修补后的技能质量
- `skill-evolver` — 用于对比式更新和四类归因
- `skill-evolution-system` — 生命周期管理

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-08-02 | 初始版本：记录模式、阈值触发、自动修补、Cron报告 |
| 1.1.0 | 2026-08-05 | 新增自动检测能力：watch/learn 命令，30+ 错误模式签名，自动捕获终端输出中的错误 |