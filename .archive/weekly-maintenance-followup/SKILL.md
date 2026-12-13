---
name: weekly-maintenance-followup
description: "执行 cron 维护报告的待办。触发词：后续补充、执行后续、pending 维护。"
version: 1.0.0
author: Hermes Agent
license: MIT
category: devops
tags: [cron, maintenance, follow-up, skill, weekly]
metadata:
  hermes:
    tags: [cron, maintenance, follow-up, skill, weekly]
    related_skills: [skill-evolution-system, darwin-skill, cron-job-patterns]
---

# 每周维护后续补充

## When to Use

- 用户说"执行后续补充" / "补一下 pending" 且没有指定具体目标
- 用户引用了本周 cron 报告里的"后续行动清单"
- 上下文为空但用户消息里出现了"后续补充"这个词——先定位是哪一份报告的后续

## 前置
- 若用户没指定报告来源，用 `cronjob_manage action=list` 定位最近运行过的维护类 cron（含 `维护`/`maintenance`/`巡检` 关键字的 job），读取 `~/.hermes/cron/output/<job_id>/` 下最新一份报告
- 若用户已指定（例如"cron 每周技能维护"），直接读对应 job 的最新 output 文件

## 执行流程
1. 读报告尾部"后续行动清单"段落——这是后续补充的权威来源
2. 逐条标记风险与类别：
   - **低风险**：向现有 SKILL.md 追加章节、失败模式补录、版本号+1、checklist 项——直接执行
   - **高风险**：结构性调整（合并/删除技能、修改主流程）、数据删除、涉及生产状态的改动——先停下问用户
3. 执行顺序：**先低风险后高风险**；同一类别批量做（例如 12 个 P0 技能一次性 patch 完再验证）
4. 每项修补完成立即验证：
   - 跑同类扫描工具对比指标（`skill_full_scan.py` 的 P0/P1 计数等）
   - 直接读 3-5 个具体文件抽查（扫描工具的关键词模式有误匹配，见 Pitfall #1）
5. 用固定格式报告：what changed → verified → not why → risks

## 验证纪律
- 扫描输出只是参考，最终必须读文件确认——见 Pitfall #1
- `last_status: ok` / 指标归零不等于改动生效，需要具体证据

## Pitfalls

### 1. 全量扫描输出不可作为唯一依据
- 扫描脚本用正则匹配关键词，常见错报：frontmatter 检测误判（`^---` 只匹配行首，须加 `re.MULTILINE`；检测结束 `---` 时窗口太窄会把 6-7 行的 frontmatter 漏掉）
- 批量 patch 后必须至少读 3 个技能文件直接确认追加到位
- 为什么：关键词扫描给的是摘要，摘要错则批量 patch 可能重复或漏改

### 2. skill_manage 写入被拒就停下
- 触发信号：`refused: not curator-managed` / `refused: pinned` / `refused: user-owned`
- 目标受保护或不属于当前 actor 管理。停止重试；要求用户使用 `hermes curator adopt <name>` 采纳后再处理
- 不要循环重试或改写其他 skill 来绕过

### 3. 批量修改前检查 git 状态
- `cd ~/.hermes/skills && git status --short` 先看当前分支
- 若有未提交内容，先 commit 或 stash 再动
- 每次批量修改后 commit 一个语义清晰的变更（不要合并到无关变更里）

### 4. 报告格式是用户铁律
- 用户固定要四段：what changed → verified → not why → risks
- 少任一段会被纠——每段一句话就够，不合并

## 验证清单
- [ ] 已定位具体报告来源（cron job 或用户指定）
- [ ] 已读报告"后续行动清单"段落
- [ ] 每条行动已按风险分类
- [ ] 高风险项已停下询问，未强行执行
- [ ] 低风险项已执行且**直接读文件抽查** ≥ 3 个
|- [ ] 批量修改后 git commit 单独提交
|- [ ] 报告按 what changed / verified / not why / risks 四段输出

## 🚫 黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 批量 patch 后不读文件抽查 | 至少读 3 个技能确认 |
| 依赖扫描摘要不验证 | 用 read_file 直接确认 |
| 高风险项自行决定 | 停下问用户 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.2 | 2026-10-11 | 补充黑名单（每周技能维护） |
| 1.0.1 | 2026-10-11 | 补充检查点/失败模式（每周技能维护） |

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收后续任务 | 确认报告来源 |
| **CP-2** | 执行前 | 风险评估（低/高） |
| **STOP** | 高风险操作 | 停下问用户 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.1 | 2026-10-11 | 补充检查点/失败模式（每周技能维护） |
