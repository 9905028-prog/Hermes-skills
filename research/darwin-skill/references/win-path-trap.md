# Windows 双路径技能目录陷阱

> 发现：2026-07-15 · 全量扫描 190 技能时扫描了错误目录

---

## 问题

**Windows + MSYS (git-bash) 环境下存在两个 skills 目录：**

| 路径 | 特征 | 技能数 |
|------|------|--------|
| `~/.hermes/skills`（MSYS） | 可能是 symlink、空目录、或只含空 SKILL.md（0行） | 0-10 |
| `C:/Users/<user>/AppData/Local/hermes/skills/`（Windows 原生） | 真实库，全部 190 个 SKILL.md 完整内容 | 190 |

扫描脚本若用 `os.path.expanduser("~/.hermes/skills")` 在 MSYS 环境下会走到 MSYS 路径，
**错误报告 190/190 通过**，实际生产库有 17 个 P0/P1 技能缺失核心元素。

## 根因

- MSYS `/c/Users/...` 路径解析为 `C:\c\Users\...`（双根错误），导致 `write_file`/`patch` 写错目标
- `os.path.expanduser("~")` 在 MSYS 中返回 `/c/Users/<user>`，技能目录在此展开时不一定指向真实库

## 诊断命令

```python
# 确认 ~ 展开到哪里
python -c "import os; print(os.path.expanduser('~/.hermes/skills'))"

# 比较两个目录的 SKILL.md 行数
python -c "
import os
p1 = os.path.expanduser('~/.hermes/skills')
p2 = 'C:/Users/' + os.path.basename(os.path.expanduser('~')) + '/AppData/Local/hermes/skills'
for label, d in [('MSYS', p1), ('AppData', p2)]:
    n = sum(1 for _,_,fs in os.walk(d) for f in fs if f == 'SKILL.md')
    print(f'{label}: {n} SKILL.md files')
"
```

**行数接近真实库（~190）的那个路径才是目标。**

## 修补规则

| 工具 | 正确路径形式 |
|------|-------------|
| `write_file` / `patch` | `C:/Users/<user>/AppData/Local/hermes/skills/...`（Windows 原生，斜杠分隔） |
| `terminal`（bash） | `cd /c/Users/<user>/AppData/Local/hermes/skills` 或 `cd ~/.hermes/skills`（如 MSYS 指向真实库） |
| Python 脚本 | 用 `C:/Users/...` 或 `os.path.join(os.environ['LOCALAPPDATA'], 'hermes', 'skills')` |

## 本次影响

- 扫描脚本 `skill_scan_v1.py` 误扫描 MSYS 空目录，报告 190/190 通过
- 批量修补脚本 `skill_patch_all.py` 写到 MSYS 空目录，7 个 P0 技能修补失败
- `searxng-selfhost` 用 `patch` 工具直接修（走 Windows 路径）成功
- 最终用 `skill_patch_v2.py`（写 `C:/Users/...` 路径）一次性修补成功

## 预防

1. **Phase 0 第一步永远做双路径确认**（已写入 darwin-skill SKILL.md Phase 0）
2. **扫描脚本用固定 Windows 路径**而非 `~` 展开
3. **patch/write_file 用 `C:/Users/...` 格式**，不用 `/c/Users/...`

---

## 修复验证（2026-07-15 最终结果）

```
Patched 17 skills (12 via patch tool / 5 via Python terminal):
  .archive/searxng-selfhost          +1 [version_history]
  annual-reports-download-skill      +5 [checkpoint,failure_mode,blacklist,verification,version_history]
  chenyiwei-bbs                      +5
  honcho                             +5
  lbo-model                          +5
  mcporter                           +5
  platform-delivery                  +5
  loop-progress                      +4 [checkpoint,failure_mode,blacklist,verification]
  office-excel/finance-excel-expert  +2 [failure_mode,verification]
  software-development/verification-workflow +1 [verification]
  agency-agents/data-consolidation-agent  (soft words cleanup)
  prompt-optimizer                   (verification checklist added)
  .archive/architecture-diagram      (soft words cleanup)
  .archive/kanban-codex-lane         (soft words cleanup)
  .archive/maps                      (soft words cleanup)
  autonomous-ai-agents/hermes-agent  (soft words cleanup)
  research/darwin-skill              (soft words cleanup)
  research/a-share-review            (soft words cleanup)

Final scan: 190/190 PASS
```
