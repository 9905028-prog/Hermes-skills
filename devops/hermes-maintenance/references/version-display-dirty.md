# `hermes --version` 显示 `.dirty` 的诊断与修复

## 机制（version_info.py 解析顺序）
`hermes_cli/version_info.py` 的 `get_version_info()` 按 ①install-stamp.json（权威）→ ②live git → ③unknown 解析。`.dirty` 后缀只可能来自 ②——即该环境**没有合法的 install-stamp.json**，回退到 `git status --porcelain` 判 dirty。

## 为什么 live git 会判 dirty
CLI 实际跑在 **gateway 环境的 workspace**（editable install，由 `gateway.pid` 反查真实 venv 路径再取同级 workspace）。pm 构建会把该工作区 git 树**剪枝**：缺约 1.9 万个非运行时文件（`.github/`、`docs/`、`evals/`、`tests/` 等，全非 `.py` 运行时）+ `pyproject.toml`/`uv.lock` 被 uv 重排格式 → `git status --porcelain` 非空 → dirty=true。这是 pm 设计上的正常现象，**不是用户改动**；`git status` 报大量 `D` 属预期。

## 判别缺失文件来源：剪枝 vs partial clone blob 缺失（关键）
缺失的约 2 万个文件可能来自**两种不同机制**，处理方式相反，动手前必须判别：

| 判别项 | 剪枝（pm 设计，无需恢复） | partial clone blob 缺失（需恢复） |
|--------|--------------------------|-------------------------------|
| `git cat-file -e <path>` | 返回 OK（blob 在本地对象库） | 返回 **NO-OBJ**（blob 不在本地） |
| `git config --get remote.origin.partialclonefilter` | 空 | `blob:none`（按需拉取） |
| `git ls-files` 数 vs `git ls-tree -r HEAD` 数 | index 已剪枝，< HEAD 数 | 相等（index 完整，仅 worktree 缺） |
| 恢复方式 | `git checkout -- <path>` 本地即可 | 需网络从 promisor remote 拉 blob |

**partial clone 路径的根因**：`blob:none` clone 在 checkout 时按需从远程拉 blob；**直连 GitHub 被墙**（国内镜像偏好下常见）→ 大量 blob 拉取失败 → 文件从未落到磁盘 → git 视作已删除。同机多个 install 目录会同时出现此现象。

**恢复的正确姿势**（仅 blob 缺失时）：先 `git config http.proxy=http://127.0.0.1:7897`（走 Clash，git 不读系统代理），再 `git checkout -- <path>` 或 `git checkout .`；恢复后 `git status --porcelain | wc -l` 应大幅回落。

## uv.lock 被镜像源整体改写（国内镜像偏好特有）
`uv.lock` 在工作区被重排时，**所有 `registry` 会从 `pypi.org` / `files.pythonhosted.org` 整体改写为国内镜像**（如 `pypi.tuna.tsinghua.edu.cn`），同时删除 `exclude-newer` 配置段、`supported-markers` 收窄到本机平台（如 `platform_machine == 'arm64' and sys_platform == 'darwin'`）。**依赖版本号不变**——逐包比对 HEAD vs 工作区应为 0 个版本变化。

- 判别：`grep -c 'tuna.tsinghua' uv.lock` > 0 即被镜像改写；`git diff HEAD -- uv.lock` 的注册源全变、版本全同。
- 这是国内镜像偏好的**预期痕迹**，不是故障；下次 `hermes pm` / `uv lock` 会重新改写，属正常复发。
- 升级前若需 git 树干净：`git checkout HEAD -- uv.lock pyproject.toml` 复位这两个文件（其余缺失文件按上表判别决定是否恢复）。

## 修复：写权威 install-stamp.json
在该 workspace 根目录写 `install-stamp.json`（schemaVersion=2），让解析走 stamp 优先通道。

```json
{
  "schemaVersion": 2,
  "commit": "<HEAD 全 SHA>",
  "commitDate": <git log -1 --format=%ct HEAD 的 epoch 秒>,
  "branch": "main",
  "builtAt": "<当前 UTC ISO8601>",
  "dirty": false,
  "source": "git",
  "distribution": null,
  "updateMechanism": "self",
  "baseVersion": "0.23.2",
  "displayVersion": "0.23.2+11.g458a004",
  "distance": 11,
  "payload": "bootstrap",
  "tag": null
}
```

取值来源：`commit`/`commitDate`/`baseVersion`/`distance`/`displayVersion` 从 `hermes version` 或 `git describe --tags` + `git log -1 --format='%H %ct'` 读取。`updateMechanism` 必须是 `UPDATE_MECHANISMS` 之一（self / app-installer / electron-updater / external / microsoft-store），`payload` 不能是 `light`，`commit` 不能全零——任一不满足会被 reader 拒收并回退 live git。

## 验证
```bash
hermes --version   # 应无 .dirty
hermes version     # 应显示 Up to date
```

- 强验证：`hermes --version` 的版本串应等于 stamp 的 `displayVersion`（如 `0.23.4+135.g6e447b2c2f`），证明走了 stamp 通道；仅「无 .dirty」不充分。
- gateway 进程内版本横幅按进程缓存，运行中的 gateway 仍显示旧横幅；**勿仅为刷新横幅重启 gateway**（重启走 oneshot 通道并触发微信推送，为版本字符串不值），下次例行重启自然刷新。

## 禁忌与复发
- **stamp 用文件编辑工具（write_file/patch）写，勿用 shell heredoc/复合命令**：含 `python3 -c`/import workspace 包的复合 shell 命令会被 guard 拦（确认超时）；拆成最小只读命令（git rev-parse/log、grep）取数 + write_file 落盘。- **勿盲用 `git checkout -- .` 恢复那 1.9 万个文件**：先按上表判别。剪枝型（blob 在本地）恢复只膨胀磁盘、无必要；仅 partial clone blob 缺失型才值得恢复，且必须走代理（git 不读系统代理，需 `git config http.proxy`）。
- 下次 `hermes update` 若重新剪枝且不带 stamp，`.dirty` 会复现；重写同型 stamp 即可。注意：`source=git` 且工作区含 `.git` 时，reader 会用 live HEAD 校验 stamp 的 `commit`——升级后 stamp 里 commit 过期会被**静默拒收**回退 live git，这正是 `.dirty` 复现的机制；升级后按新 HEAD 重写。
- 只修**现役环境**的 workspace（gateway.pid 反查那个）；其他残留 env（如旧批次、含真实本地改动的那棵）不要 stamp，`dirty=false` 会对它们造假。
- **真实改动 vs 镜像改写签名判别**：dirty 的 `M` 文件若**集中在 `pyproject.toml`/`uv.lock` 两个文件**，是镜像改写（可安全 `git checkout HEAD --` 复位）；若 `M` 出现在**运行时源码（`agent/*.py`、`gateway/*.py` 等，数量可达数百）**，是**真实代码改动/实验残留**，**绝不能 `git checkout` 复位**（会覆盖有价值的本地修改）。
- **非现役 install 的 dirty 不要顺手清理**：机器上常有多个 install 目录（旧批次/备用），gateway 只跑其中一棵。对非现役树的 dirty，先看 `M` 签名——若集中在运行时源码，多半是真实改动，**保持不动**，只向用户报告并让其决定；不要因为「消除 dirty」的冲动盲清。
- 判别是否现役：`ps -eo pid,args | grep 'hermes gateway run'` 的 argv 里 workspace 路径，或 `hermes --version` 的 Install directory 字段。**现役 install 目录会随升级变化**（pm 可能切到新 install 目录），旧记忆/旧 stamp 样例可能指向已退场 install——每次动手前重新反查，勿凭旧路径写 stamp。
- 若 `dirty` 显示由**镜像改写过的 uv.lock** 贡献，复位该文件即可（见上），不要当故障反复折腾。
