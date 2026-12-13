# 非 git 仓库环境下的批量补丁棘轮替代方案

## 问题
darwin-skill 的棘轮机制依赖 git 分支 + commit + 回滚。当 `~/.hermes` 不是 git 仓库时，`git branch` / `git commit` / `git revert` 均不可用，无法自动回滚退步的补丁。

## 替代方案：文件备份 + 重新扫描验证

### 步骤
1. **干-run**：先跑 `python3 scripts/batch_patch_core_elements.py --dry-run --p0`（或 `--p1`），确认待补文件列表和缺失要素。
2. **备份**：将所有待补文件完整复制到临时目录（如 `/tmp/darwin_full_backup`），保留目录结构。
3. **补丁**：执行 `python3 scripts/batch_patch_core_elements.py --p0` 或 `--p1` 进行补丁式追加，不整体重写。
4. **重扫**：再次运行 `python3 scripts/skill_full_scan.py`，对比前后 `OK/P0/P1` 计数，确认分数严格提升。
5. **回滚**：如任一文件补完后输出退化或扫描未提升，从备份目录覆盖恢复对应文件。

### 验证判据
- `OK` 数量必须增加，`P0` 必须清零或减少。
- 任何 `after_score <= before_score` 的变更必须回滚。

### 适用条件
- 技能库根目录不是 git 仓库，或 git 操作被守卫/权限拦截。
- 补丁为追加式（append footer），不修改原有正文，降低回滚复杂度。