---
metadata:
  hermes:
    tags: [hermes, python, mirror, pm, upgrade]
    related_skills: [devops/hermes-maintenance]
---

# Python Build Standalone 镜像配置（Hermes pm 子系统）

> **核心结论**：`UV_PYTHON_INSTALL_MIRROR` 对 Hermes 的 Python 下载**无效**——Hermes 的 `pm` 子系统（`pm/packages.py` 的 `fetch_url` 方法）硬编码 GitHub URL，不走 uv 的 mirror 机制。必须在源码级引入环境变量。

## When to Use

- `hermes update` / `hermes pm doctor` 报 Python digest mismatch 或下载失败
- 升级脚本需导出镜像环境变量
- 双 install 同步源码级镜像补丁
- 排查 Python 运行时下载走 GitHub 直连而非镜像

## 问题背景

`hermes update` / `hermes pm doctor` 会下载 `python-build-standalone` 的预编译包（如 `cpython-3.14.9+20261021-aarch64-apple-darwin-install_only.tar.gz`）。默认从 `https://github.com/astral-sh/python-build-standalone/releases/download/` 下载，国内直连遭遇 GFW TLS 干扰/握手失败（`SSL: SSLV3_ALERT_HANDSHAKE_FAILURE`）。

## 源码级修复（已实施）

### 1. `pm/packages.py`

在 imports 后、类定义前添加：

```python
_PBS_DOWNLOAD_MIRROR = os.environ.get("HERMES_PBS_DOWNLOAD_MIRROR", "https://github.com/astral-sh/python-build-standalone/releases/download")
_PBS_API_MIRROR = os.environ.get("HERMES_PBS_API_MIRROR", "https://api.github.com/repos/astral-sh/python-build-standalone")
```

在 `Python` 类的 `fetch_url` 方法中：

```python
# 原代码
return (
    "https://github.com/astral-sh/python-build-standalone/releases/download/"
    f"{tag}/cpython-{pyver}+{tag}-{triple}-install_only.tar.gz"
)
# 修改为
return (
    f"{_PBS_DOWNLOAD_MIRROR}/"
    f"{tag}/cpython-{pyver}+{tag}-{triple}-install_only.tar.gz"
)
```

### 2. `pm/update.py`

在 imports 后添加：

```python
_PBS_API_MIRROR = os.environ.get("HERMES_PBS_API_MIRROR", "https://api.github.com/repos/astral-sh/python-build-standalone")
```

在 `pbs_versions()` 函数中：

```python
# 原代码
data = _get_json(f"https://api.github.com/repos/astral-sh/python-build-standalone/releases?per_page=30&page={page}")
# 修改为
data = _get_json(f"{_PBS_API_MIRROR}/releases?per_page=30&page={page}")
```

## 环境变量（升级脚本中导出）

```bash
export HERMES_PBS_DOWNLOAD_MIRROR="https://gh-proxy.com/https://github.com/astral-sh/python-build-standalone/releases/download"
export HERMES_PBS_API_MIRROR="https://gh-proxy.com/https://api.github.com/repos/astral-sh/python-build-standalone"
```

> ⚠️ **关键 pitfall**：
> - `HERMES_PBS_DOWNLOAD_MIRROR` **不含尾部斜杠**（代码中拼接时已加 `/`）
> - `HERMES_PBS_API_MIRROR` **包含完整 API 基础路径**（代码中直接拼接 `/releases`）
> - 必须在 `hermes update` 启动**前**导出
> - 双 install 副本（git 副本 + gateway 副本）均需打补丁并同步

## 受影响的升级脚本

| 脚本 | 导出的环境变量 |
|------|----------------|
| `daily-update.sh` | 两个均导出 |
| `hermes-update-official-first.sh` | 两个均导出 |
| `hermes-update-mirror-run.sh` | 两个均导出 |
| `hermes-upgrade-macos.sh` | 两个均导出 |

## 验证

```bash
# 1. 确认环境变量生效
printenv HERMES_PBS_DOWNLOAD_MIRROR
printenv HERMES_PBS_API_MIRROR

# 2. 测试下载镜像可达
curl -sI --max-time 10 "https://gh-proxy.com/https://github.com/astral-sh/python-build-standalone/releases/download/20261021/cpython-3.14.9+20261021-aarch64-apple-darwin-install_only.tar.gz"
# 应返回 HTTP 200

# 3. 运行 pm doctor 观察 python digest
hermes pm doctor 2>&1 | grep python
# 应显示 ✓ 而非 ✗ digest mismatch
```

## 双 install 同步

修改源码后必须 rsync 到 gateway install 副本：

```bash
# 从 git 副本同步到 gateway 副本
rsync -a ~/.hermes/hermes-agent/pm/packages.py ~/.hermes/installs/ff2b13d63cfa9054/environments/26c52b75a7b547fba832f419d50d4696/workspace/pm/packages.py
rsync -a ~/.hermes/hermes-agent/pm/update.py ~/.hermes/installs/ff2b13d63cfa9054/environments/26c52b75a7b547fba832f419d50d4696/workspace/pm/update.py
```

## 常见失败模式

| 现象 | 原因 | 解决 |
|------|------|------|
| `hermes pm doctor` 仍报 `✗ python: realized bytes do not match recorded digest` | 补丁未生效或双 install 未同步 | 检查两侧 `pm/packages.py` 的 `_PBS_DOWNLOAD_MIRROR` 变量是否为镜像地址；rsync 同步 |
| `hermes update` 仍走 GitHub 直连下载 Python | 环境变量未导出或导出太晚 | 确保升级脚本在 `hermes update` 前导出；检查脚本顺序 |
| `UV_PYTHON_INSTALL_MIRROR` 设置了但无效 | uv mirror 仅用于 `uv python install`，Hermes pm 子系统不走此路径 | 必须用 `HERMES_PBS_DOWNLOAD_MIRROR` + `HERMES_PBS_API_MIRROR` |
| 源码改了但 guard 拦截 | f-string 拼接变量时 guard 静态分析误报 | 用 f-string（如 `f"{_PBS_API_MIRROR}/releases"`），不写字面量字符串拼接 |

## 相关配置文件

- `~/.hermes/scripts/daily-update.sh`
- `~/.hermes/scripts/hermes-update-official-first.sh`
- `~/.hermes/scripts/hermes-update-mirror-run.sh`
- `~/.hermes/scripts/hermes-upgrade-macos.sh`
- `~/.hermes/hermes-agent/pm/packages.py` (双 install)
- `~/.hermes/hermes-agent/pm/update.py` (双 install)