# 版本核验（回答「当前版本 / 是否最新」）

用户问「现在是什么版本 / 是不是最新」时的标准流程。核心：**版本只从 install 目录读，别从任意 hermes 检出树读**。

## 一句话结论

```bash
# gateway 实际跑的版本（权威）：
<gateway-env>/venv/bin/hermes --version
# 例：Hermes Agent v0.23.2+853.gf7e2898.dirty (2026.9.24) · local f7e2898aaefc

# 一次给全 baseVersion/displayVersion/dirty/commit/distance：
cat <gateway-env>/workspace/install-stamp.json
```

## 定位 gateway 实际 env（别拿目录名/字母序猜）

`ls environments/` 的第一个目录 ≠ gateway 在用的 env（有多个 upgrade 残留）。用进程链反查：

```bash
GW_PID=$(python3 -c "import json;print(json.load(open('$HOME/.hermes/gateway.pid'))['pid'])")
GW_VENV=$(ps -o command= -p "$GW_PID" | grep -oE '/[^ ]+/venv/bin/hermes' | head -1)
GW_ENV=$(dirname "$(dirname "$GW_VENV")")
GW_WS="$GW_ENV/workspace"
```

## 三个易错陷阱

1. **install-stamp.json 才是权威版本来源**（不是 venv dist-info / pyproject.toml）。纯文件读，gateway 在线**不被** state-db-writer-guard 拦——guard 只拦含 `state.db` 字面量、或模块式 `python -m hermes_cli` / `import hermes_cli` 的命令。`hermes --version`（CLI 二进制）同样不被拦。
2. **PATH 上的 hermes 与 gateway 的 hermes 可能报不同 dirty**：`~/.local/bin/hermes --version`（PATH CLI env）与 `<gateway env>/venv/bin/hermes --version`（gateway env）同为某 commit 时 dirty 状态可能不同（实测同 f7e2898：CLI 报 upstream 无 dirty、gateway 报 local `.dirty`）。答「当前版本」以 **gateway env** 的 `hermes --version` + 该 env 的 install-stamp.json 为准。dirty 常因 workspace 里未跟踪/被删文件（`git status` 大量 D 状态）所致，不影响运行，别去追。
3. **别在任意 hermes 检出树上 `git describe`**：`~/workspace` 等非 install 检出 HEAD 可能是 pre-upgrade 快照（实测 `13d5b50 pre-upgrade snapshot 2026-11-04`），`git describe` 报 `13d5b50-dirty` 而非真实 `v0.23.2+853.gf7e2898`。install workspace 的 `.git` 是指向另一 install git 目录的符号链接（共享对象机制），别据此猜版本。

## 版本数字语义

`vX.Y.Z+N`：N = install 时 commit 距 tag 的距离（distance）。`displayVersion` 的 `.dirty` 后缀 = 工作树有未提交改动，**不代表**代码旧。判「是否最新」：fetch 上游镜像后 `git rev-list --count HEAD..<remote>/main`（0 = 最新），或用 CLI `hermes --version` 的 `Up to date` 行。

## 相关

- §1.17 多 install 双环境分裂核验：双 install 代码同步用包目录 diff（`hermes_cli/` 零差异 = 同步），整树 diff 是噪声。
- state-db-writer-guard 拦命令的反例表见 `references/state-db-guard-hook-recovery.md`。
