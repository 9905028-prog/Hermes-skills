# 技能库观测与归档：数据源方法与陷阱

本文件是「观测层与长尾归档」节的深度参考。SKILL.md 已给出脚本名、保护名单与流程；此处记录**怎么做对**的技术要点——数据源查询、指标判定的坑，以及会让报告/回滚出错的机制。按需加载，不必每次读。

## 权威数据源是 state.db，不是日志

技能使用率、工具调用量、token 估算的证据全在 `~/.hermes/state.db` 的 `messages` 表（`role` ∈ {user, assistant, tool, session_meta}；`tool_name`、`tool_calls`(JSON)、`timestamp`(REAL)、`token_count`）。agent.log 里工具成功行**不带 skill 名**（只有失败行带 `Skill 'x' not found`），所以 `grep skill_name agent.log` 统计使用率是错的——旧版 `references/skill-audit-workflow.md` 那条 grep 命令已作废。`skills-stats.json` 边车文件也已停更，只作历史参考。

关键列与用法：
```sql
-- 工具调用排行 / 失败率：role='tool'，按 tool_name 分组
-- 技能使用：role='tool' 且 tool_name IN ('skill_view','skill_manage')，
--   结果 JSON 里的 skill_dir / Skill 'x' 记录被引用的技能
--   同时扫 role='assistant' 的 tool_calls JSON 里 name 参数（调用侧）
-- token：state.db 的 token_count 全为 NULL；用 SUM(LENGTH(content))/4 粗估，别当账单依据
```

## 指标判定的两个坑（会产出虚高数字）

1. **失败率虚高**：工具结果 JSON 里 `"error": null` 是**成功**（如 terminal `exit_code:0, error:null`）。只有结果头为 `{"error": ...}` 或含 `"success": false` 才算失败。直接 `content LIKE '%error%'` 会把大量成功结果误判成失败（本会话实测 terminal 从虚高 67% 修正到真实 1%）。判定时用头部特征，勿全文匹配。
2. **长尾计数虚高**：skill 统计必须排除 `.archive/`（已归档）和 umbrella 目录（`agency-agents/`、`devops/` 等，其 177+/23+ 子技能走 delegate_task/交叉引用，不是一一对应的普通长尾）。不排除会把几百个已归档/子技能算进「未使用」。

## 归档机制的可逆性与审计追踪陷阱

归档 = `shutil.move` 技能目录到 `~/.hermes/skills/.archive/`，**可回滚**（移回原位即可，带子目录技能放回原类别目录，再 `hermes skills list` 验证注册表重新识别）。非删除。

- **权威清单只在审计 JSON**：`~/.hermes/reports/observability/skill_archive_audit.json` 的 `candidates`/`moved` 字段，或脚本首次 `--apply` 时的终端输出。`shutil.move` **保留原 mtime**，所以不能用 `.archive` 目录的修改时间去重建「本次移动了哪些」——那个时间可能是几周的旧值。报告渲染缺数据时从审计 JSON 或首次终端输出恢复，别从目录 mtime 猜。
- **同名冲突**：目标 basename 已存在于 `.archive/` 时脚本会跳过并记入 `skipped`（该项留在原位未移动），渲染清单时要把 skipped 与 moved 区分开。

## 候选判定纪律（先 dry-run 再 apply）

`archive_unused_skills.py` 默认 dry-run 只写审计文件。`--apply` 前必须人工过一遍候选：「90 天未被 skill_view 记录」≠「没用过」——被脚本直接调用、季节性使用（财务/财经）、基础设施交叉引用的技能都可能误入候选。保护名单（用户私有/领域核心/被 cron 引用/被交叉引用/umbrella）已在脚本内置；新增基础设施 skill 若怕误归，手动加进 `PROTECTED_BASENAMES`/`PROTECTED_TOPDIRS`/`PROTECTED_INDIR` 三个集合。