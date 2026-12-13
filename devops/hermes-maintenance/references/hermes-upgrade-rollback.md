# Hermes 升级回滚完整食谱

升级失败后如何干净退出。适用场景：`hermes update` 已经 fast-forward 到上游新 commit，但依赖同步失败（常见原因：本地 pyproject.toml 有改动 → `uv.lock` 与 pyproject 不一致 → `uv sync --locked` 拒绝继续）。

与 `references/ghproxy-domain-migration.md`（升级前主动修 lock）是配套的两面——前者防失败，本文件处理失败后的回退。

---

## 一、识别「半升级」态

以下三个信号同时满足 = 处于半升级：

```bash
cd ~/.hermes/hermes-agent

# 1. 版本带 .dirty 后缀
git describe --tags 2>/dev/null
# 输出形如：v0.21.5+4278.g01d8513.dirty
# .dirty = 工作树有本地改动

# 2. 工作树有大量 M（非只 pyproject 1 行）
git status --short
# 半升级典型：6+ 个 M（本地改动 + 新 commit 上盖回）

# 3. uv.lock 与 HEAD 不一致
git diff --stat HEAD -- uv.lock
# 非空 = 有进程改过 lock（多半是被遗弃会话在循环跑 uv sync）
```

关键日志判据（`~/.hermes/logs/update-mirror.log` 或 `update.log` 末尾）：

```
✗ Source update preparation failed: venv: uv sync exited 1: Resolved 5 packages in XXms
error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided.
RESULT: FAIL
```

---

## 二、回滚前必做：清理被遗弃会话

**背景**：会话触发 `Transient agent failure`（`reason=pending_tool_result`）后，会话可能仍在跑，尤其当它当时正在跑 `uv sync` 或升级脚本时。这类会话还有可能：
- 循环跑 `uv sync`，把 `uv.lock` 改坏
- 在自愈路径里执行 `/bin/launchctl load ai.hermes.oneshot-restart.plist` 自动重启 Gateway
- 从 cron 或其他触发器重生

**清理命令**：

```bash
# 找所有 uv / hermes 相关孤儿进程
pgrep -fl 'uv |hermes-agent.*uv' | head -20

# 杀 uv 直接进程
pkill -9 -f 'uv sync' 2>/dev/null
pkill -9 -f 'uv lock' 2>/dev/null

# 杀 Hermes 终端会话的 shell 包装（hermes-snap-* 是每次 terminal 调用生成的快照脚本）
pkill -f 'hermes-snap-' 2>/dev/null

sleep 2

# 再确认无残留
pgrep -fl 'uv |hermes-snap-' 2>/dev/null | head
```

**重要**：kill 之后立刻跑 `git status --short` 或 `git diff --stat HEAD -- uv.lock`——`uv` 退出前可能已经写了一次 lock，你的下一次 `git reset` 就是它最终产物。看到 `uv.lock` 又变脏就重跑一次 kill 再验证。

---

## 三、备份脏文件（git 之外再加一层）

`git reset --hard` 会硬清工作树，虽然 git 里的历史能查回，但把「当前磁盘内容」物理备份一份更保险——尤其当工作树包含未跟踪文件（如 `pyproject.toml.bak-1790319670`）时。

```bash
cd ~/.hermes/hermes-agent
BK=~/.hermes/rollback-backup-$(date +%Y%m%d-%H%M%S)
mkdir -p "$BK"

# 复制所有 M 和 ?? 文件（保持目录结构）
while IFS= read -r line; do
  status="${line:0:2}"
  file="${line:3}"
  if [ "$status" = " M" ] || [ "$status" = "??" ]; then
    mkdir -p "$BK/$(dirname "$file")"
    cp "$file" "$BK/$file" 2>/dev/null
  fi
done < <(git status --porcelain)

ls -la "$BK/"
```

备份包含：所有修改文件 + 所有未跟踪文件。备份目录名带时间戳，方便日后比对或恢复。

---

## 四、找 pre-upgrade commit

```bash
git log --oneline -10

# 或看 reflog（更准，能看到 stash 和 reset 中间态）
git reflog -20
```

典型 `reflog` 序列：

```
01d85137 HEAD@{0}: merge origin/main: Fast-forward     ← 升级后 HEAD
3d7058fc HEAD@{1}: reset: moving to HEAD              ← 升级前 HEAD 位置（autostash）
...
```

**规则**：`merge origin/main: Fast-forward` 的前一个 commit 就是 pre-upgrade。用 `git reflog` 而不是 `git log`，因为 `git log` 会显示 31 个新 commit 之间的全部历史，找 pre-upgrade 得翻半天。

快速验证：

```bash
git log -1 --format='%H %cs %s' <pre-upgrade-sha>
# 提交日期应该是 hermes update 执行前
```

---

## 五、硬回退

```bash
cd ~/.hermes/hermes-agent
git reset --hard <pre-upgrade-sha>

git log -1 --format='%H %cs %s'
# 确认 HEAD 已回到目标 commit

git status --short
# 应只剩 ?? 未跟踪文件（如 pyproject.toml.bak-*），M 应清空
```

`uv.lock` 会被 git 自动恢复到 pre-upgrade commit 的版本，与 pre-upgrade 的 `pyproject.toml` 内部一致。

---

## 六、重新应用本地必需改动

**为什么必须做**：`git reset --hard` 会连带清掉本地所有必要改动——包括为国内网络环境而加的镜像 URL（如 kittentts wheel 从 `github.com` 改到 `ghfast.top` 或 `gh-proxy.com`）。这些是环境适配，不属于 git 历史，回滚后必须重新加。

**做法**：用 Python 精准 replace，不要用 `git checkout`（HEAD 已经变了，checkout HEAD 会把要保留的行也改回）：

```bash
python3 <<'PY'
import os
p = 'pyproject.toml'
s = open(p).read()
old = 'https://github.com/KittenML/KittenTTS/releases/download/0.8.1/kittentts-0.8.1-py3-none-any.whl'
new = 'https://ghfast.top/https://github.com/KittenML/KittenTTS/releases/download/0.8.1/kittentts-0.8.1-py3-none-any.whl'
if old in s and new not in s:
    open(p, 'w').write(s.replace(old, new))
    print('patched')
else:
    print('already patched or pattern not found')
PY
```

**判断哪些改动必须保留**：
- ✅ 保留：国内网络镜像 URL（ghfast.top / gh-proxy.com / npmmirror）
- ✅ 保留：为 macOS/Windows 环境必需的平台特定配置
- ❌ 回退：临时调试代码、未提交的功能开发、被上游新 commit 修掉的旧代码

备份目录里的 `pyproject.toml` 可以作为对照——diff 一下就能看出哪些改动是本地的、哪些是随新 commit 一起被引入的：

```bash
diff ~/.hermes/rollback-backup-*/pyproject.toml pyproject.toml
```

---

## 七、验证

```bash
cd ~/.hermes/hermes-agent

echo '=== 工作树只应剩预期改动 ==='
git diff --stat

echo '=== uv.lock 应与 HEAD 完全一致 ==='
git diff --stat HEAD -- uv.lock
# 应输出为空

echo '=== 当前 commit + 版本 ==='
git log -1 --format='%H %cs %s'
git describe --tags 2>/dev/null
```

判据：
- `git diff --stat` 只剩你手动 re-apply 的那 1-3 行改动（通常就是 pyproject.toml 的镜像 URL）
- `git diff --stat HEAD -- uv.lock` 空
- 版本号不带 `.dirty` 或只反映你的 1 行改动

---

## 八、Gateway 处理决策

**关键概念**：磁盘回滚 ≠ 进程回滚。Python 进程启动时把源码 `.py` 编译进内存 `sys.modules`，之后磁盘文件变化不影响进程内已经加载的模块。

| Gateway 状态 | 决策 |
|---|---|
| 工作正常（日志继续写、消息正常收） | **让它继续跑**。下次自然重启（cron 升级、系统重启、你手动 `gw-oneshot-restart`）时对齐。不要为对齐字节码特意重启——打断消息流不值 |
| 已经挂了 | 走正常 Gateway 重启流程（见 §1.6d） |
| 日志有 `mixed sys.modules` 警告但功能正常 | 属于提示性质，可忽略。下次自然重启自动消失 |

**日志中的相关信号**：

```
⚠ A previous `hermes update` pulled new code but did not restart running gateways.
  Gateways may still be serving pre-update modules (mixed sys.modules).
```

这条警告是提示，不是故障。Gateway 会继续跑，只是内存里的模块版本可能是新的（如果升级脚本在 pull 完成后、`uv sync` 失败之前触发了重启），也可能是旧的。功能上不影响。

---

## 九、决策矩阵

面对 `uv sync` 失败，三条路：

| 情况 | 走哪条 | 命令概要 |
|---|---|---|
| 想要 31 个 commit，愿意花时间修 lock | 升级路径（§8.0c） | `uv lock --refresh`（后台 300s+）→ `uv lock --check` → `uv sync --locked` → 重跑 `hermes update` |
| 想稳，commit 可放弃 | 本食谱 | `git reset --hard <pre-upgrade>` + re-apply 本地改动 |
| 只想要其中 1 个 commit | cherry-pick | `git log HEAD..origin/main` 找目标 → `git diff <sha>^..<sha>` 给用户审 → `git cherry-pick <sha>` |

**不建议**：
- 直接 `git pull --ff-only` 反复试（lock 问题不会自己解决）
- 手动删 `uv.lock` 让 uv 重新生成（会丢失全部 SHA256 校验，安全姿态大幅降级）
- `hermes update` 反复重跑（每次都会 stash→pull→stash pop，把冲突面越滚越大）

---

## 十、常见坑速查

| 坑 | 现象 | 修复 |
|---|---|---|
| `git reset --hard` 后本地镜像 URL 消失 | `uv sync` 下次又会卡 GitHub | §六 手动 re-apply |
| 被遗弃会话在背景跑 `uv sync` | `uv.lock` 又变脏 | §二 kill 后再验证 |
| `git checkout HEAD -- pyproject.toml` 试图「只回滚部分」 | 把要保留的行也改回上游 URL | reset 后要用 Python 精准改，别用 checkout |
| 磁盘回滚但进程未重启，日志有 `mixed sys.modules` | 警告 | 让它跑，下次自然重启对齐 |
| 版本号显示 `.dirty` | 工作树有本地改动 | 只有预期改动就正常；否则再检查一遍 §七 |
| `git describe --tags` 输出空 | 该 commit 无 tag | 用 `git log -1 --format='%H'` 直接看 sha，不依赖 tag |
