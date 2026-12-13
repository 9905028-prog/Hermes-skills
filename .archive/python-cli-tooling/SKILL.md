---
name: python-cli-tooling
description: 'Use to install a standalone Python CLI tool in a venv.'
version: 1.0
---

# Installing a standalone Python CLI tool for this user

A CLI the user invokes directly from the shell (doc conversion, data tooling, OCR, ...). The hard part is not the install — it is not breaking the shared env the user already relies on.

## When to Use
Triggers: the user asks to install / add a standalone Python tool or CLI they will run from the terminal (e.g. "install markitdown", "add a doc-conversion CLI", OCR / data tools invoked by name).

Do NOT use for:
- MCP servers or plugins wired into Hermes Agent itself -> use `hermes-extension`.
- A dependency only a script imports -> pip install into that script's own venv; no PATH/CLI needed.
- Diagnosing or repairing the user's existing Python env (that is maintenance, not installing a new tool).

Goal: a working command on PATH and a shared env that is left intact.

## Always-on rules
1. **Isolate, never pollute the shared env.** The user's default `python3` is a shared mixed-dependency environment (see `references/shared-python314-dependency-matrix.md`); letting one tool's transitive deps upgrade numpy/requests/Pillow there silently breaks co-installed packages. Use `python3 -m venv ~/.local/<tool>-venv`.
2. **Targeted extras, not `[all]`.** Pick only the extras the task needs. Skip heavy-ML / cloud-key / large-download extras — the user hits pip timeouts and prefers them avoided.
3. **CN mirror first.** `-i https://pypi.tuna.tsinghua.edu.cn/simple`; fallback `https://mirrors.aliyun.com/pypi/simple/`. The user avoids direct PyPI origin.
4. **Ship a one-click rollback** for anything that touched shared state: a small bash script that removes the venv+symlink and restores the shared-env baseline versions. Hand the user the exact command.
5. **Verify on real input** before claiming done: run the CLI against a real file; re-`import` any shared-env sibling you touched to confirm it still loads. Give the user the check, not homework.

## Procedure
1. Probe: `python3 --version` (expect the framework 3.14, no active venv), `command -v <cli>` (already present?), `pip check` baseline.
2. `python3 -m venv ~/.local/<tool>-venv`.
3. `~/.local/<tool>-venv/bin/pip install -U "<pkg>[<needed-extras>]" -i <tsinghua>` (retry with aliyun on network failure; catch a PEP678 externally-managed error and retry with `--user` if the framework Python is marked managed).
4. `mkdir -p ~/.local/bin && ln -sf ~/.local/<tool>-venv/bin/<cli> ~/.local/bin/<cli>`, then `command -v <cli>`. Framework Python's own `bin/` is not on PATH — `~/.local/bin` is; that is the reliable landing spot.
5. Prove it: `~/.local/<tool>-venv/bin/<cli>` on a real sample file.
6. If you had to repair the shared env, pin it back to the baseline in the reference matrix and re-run `pip check` + re-import the affected siblings.

## Pitfalls (attach to the step they affect)
- **Shared-env transitive upgrade** (step 3 if you skip isolation): a new tool pulling numpy/requests/Pillow forward breaks lightrag/arxiv/exa-py. Fix, if hit: pin `requests==2.32.3` — the only value in the overlap of `arxiv ~=2.32.0` and `exa >=2.32.3` — and keep `numpy 1.26.4`. Never let a new tool's transitive deps pick the shared version.
- **"Not on PATH" false positive** (step 4): pip's framework-layout warning is often wrong, but `command -v` is the source of truth; symlink to `~/.local/bin` when the CLI is unreachable.
- **Harmless orphan wheels** (step 6): `pip check` warnings from leftover wheels nothing imports are static-resolution noise — do not churn the shared env just to silence them.
- **Don't hardcode versions beyond the reference baseline**: the matrix drifts as packages update; re-probe with `pip check` at install time.

## 🔴 检查点（显性标记）

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| 步骤 2 | 确认没有活动的 venv | `python3 -m venv` 在活动 venv 内创建会继承 — 必须 `deactivate` 后再建 |
| 步骤 3 | pip install 完成 | 安装失败 → 回退到 `pip check` 诊断，检查 PEP678/网络 |
| 步骤 4 | `command -v <cli>` 返回路径 | 未找到 → 确认 `~/.local/bin` 在 `$PATH` 中，或手动 `export PATH` |
| 步骤 5 | 实测运行 CLI | 运行出错 → 回滚，检查依赖冲突 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| pip install 超时 | 5 分钟无进度 + 网络错误 | 切换清华/阿里镜像；跳过 `[all]` extras |
| PEP678 externally-managed | `error: externally-managed-environment` | 加上 `--break-system-packages` 或重建 venv |
| CLI 安装成功但不可见 | `command -v` 返回空 | 检查 `~/.local/bin` 是否在 PATH，手动添加 |
| 共享环境污染 | `pip check` 报错，sibling 导不进 | 回滚脚本恢复 baseline，重新 `pip check` |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| `pip install --user` 安装全局 CLI | 始终用 `python3 -m venv ~/.local/<tool>-venv` 隔离 |
| 安装 `[all]` extras | 仅安装任务所需 extras，避免拉 heavy-ML 依赖 |
| 不写回滚脚本 | 任何修改共享环境的操作必须附送回滚脚本 |
| 声称完成前不实测 | 必须在真实输入文件上运行 CLI 一次 |

## 验证清单

- [ ] `python3 --version` 返回框架版本（3.14），无活动 venv
- [ ] venv 已创建于 `~/.local/<tool>-venv`
- [ ] `command -v <cli>` 返回 `~/.local/bin/<cli>`
- [ ] CLI 在真实文件上运行成功
- [ ] `pip check` 确认共享环境未受影响
- [ ] 回滚脚本存在于 `~/.local/bin/<cli>.rollback`

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1 | 2026-10-16 | 添加检查点、失败模式、反例黑名单、验证清单 |
| 1.0 | 2026-10-14 | 初始版本 |
