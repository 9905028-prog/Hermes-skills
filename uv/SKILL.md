---
name: uv
version: 2.0
description: Python package & env management with uv.
author: hermes-agent
license: MIT
hermes:
  tags:
    - python
    - package-manager
    - environment
  related_skills: []
---

## When to Use
Use this skill whenever you need to install Python packages, create or sync virtual environments, manage Python interpreter versions, or run scripts in a project-scoped Python environment using `uv`. It applies to Hermes automation scripts, personal projects, and CI/Docker builds that use `uv`.

always-on-rules:
- **Prefer uv over pip**: All new Python package installations, environment setup, and dependency locking use `uv` commands. Never invoke `pip install` when `uv` can achieve the same result.
- **Self‑update guard**: Before any long‑running task that may depend on a specific uv version, run `uv self update` and verify the output version. If the command fails, abort and notify the user rather than proceeding with a potentially stale version.
- **CI pinning**: In CI/Docker, pin the uv version explicitly (e.g., `UV_PYTHON=3.12 uv self install-requires` or pin the binary hash) to avoid minor‑version breaking changes that the `0.x` line introduces.
- **Cache awareness**: `uv` uses a global cache; after a `uv self update` or system reinstall, run `uv cache clean` if package installs suddenly become slow.
- **Path consistency**: Ensure `$HOME/.local/bin` (or the directory where `uv` is installed) is on `$PATH` before running any `uv` command. A missing PATH entry is the most common cause of "command not found".

procedure:
1. **Check version** – `uv --version`. Record the output; if it differs from the expected baseline, run step 2.
2. **Self‑update (if needed)** – `uv self update`. Wait for "success: Upgraded uv from vX.Y.Z to vA.B.C!". Verify the new version with step 1.
3. **Python version management** –
   - Install a specific interpreter: `uv python install 3.12`.
   - List available versions: `uv python list --available`.
   - Set the default for the session: `uv python default 3.12` (or let the project's `pyproject.toml` decide).
4. **Project initialization (if starting fresh)** – `uv init <project-name>`. This creates a directory with `pyproject.toml`, `.gitignore`, and a basic structure.
5. **Add dependencies** –
   - For runtime deps: `uv add <package>`.
   - For dev deps: `uv add --group dev <package>`.
   - Both commands automatically update `pyproject.toml` and generate/refresh `uv.lock`.
6. **Synchronize the environment** – `uv sync`. This installs exactly the versions locked in `uv.lock` and creates/adjusts the virtual environment.
7. **Run a script in the project environment** – `uv run <script>.py`. No need to `source` activate a venv.
8. **Global CLI tools** – `uv tool install <tool>` (e.g., `uv tool install ruff`). These are installed once and available PATH‑wide.
9. **Cache cleanup (optional, on slowdown)** – `uv cache clean`.

pitfalls:
- **Drifting version**: Not running `uv self update` before a CI run can lock you to an outdated uv that mis‑behaves with new Python features.
- **Cache stale after update**: After `uv self update`, the old cache may still be used; run `uv cache clean` if installs become unexpectedly slow.
- **PATH omission**: If `uv` is not on the path, all commands fail silently; always verify `which uv` or `echo $PATH` before scripting.
- **Breaking changes in 0.x**: Minor releases can change cache format, default Python version, or command output. Pin the uv version in CI (see always‑on‑rules).
- **Mixing pip and uv**: Running `pip install` after `uv add` can leave the lock file out of sync. Stick to one tool per project.

references: []


## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收任务 | 确认需求明确、必要输入已就位 |
| **CP-2** | 执行前 | 校验前置条件与依赖（命令/路径/权限） |
| **CP-3** | 完成后 | 验证输出并回读确认 |
| **STOP** | 遇到阻碍 | 暂停并说明原因，不强行继续 |


## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| 前置命令缺失 | `command not found` | 先 `command -v <cmd>` 探测，缺失则给替代方案 |
| 目标路径不存在 | `FileNotFoundError` / 目录缺失 | 停下报告，不自动创建父目录 |
| 输出为空 | stdout 空串 | 视为失败，换数据源或报告，不静默通过 |
| 外部依赖超时 | >30s 无响应 | 重试 1 次，仍失败则中止并说明 |


## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|---------|
| 把用户动作推回给用户 | 优先脚本化自动完成 |
| 忽略失败静默通过 | 失败必须显式报告 |
| 用模糊措辞代替阈值 | 写具体数字/格式/示例 |
| 未验证就宣称成功 | 回读文件/进程/接口再下结论 |


## 验证清单

- [ ] 前置命令/依赖已确认可用
- [ ] 目标文件已存在并已先读再写
- [ ] 输出已回读验证，非空且符合预期
- [ ] 失败分支有明确报告，未静默


## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-12-06 | 每周维护巡检补齐核心要素（检查点/失败模式/黑名单/验证清单） |
| 1.0.0 | - | 初始版本 |
