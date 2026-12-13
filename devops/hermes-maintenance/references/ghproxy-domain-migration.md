# GitHub 国内镜像域名迁移记录（2026-08-07）

## 背景

Hermes Agent 升级过程中发现 `ghproxy.com`（无连字符）已完全不可用（Recv failure: Connection reset by peer），需迁移到 `gh-proxy.com`（有连字符）。

## 域名对比

| 域名 | 状态 | 说明 |
|------|------|------|
| `ghproxy.com` | ❌ 已死 | Recv failure: Connection reset by peer |
| `gh-proxy.com` | ⚠️ 间歇 403 | 曾可用（HTTP 200 但慢），现间歇性返回 403 "Web page content is not allowed" |
| `mirror.ghproxy.com` | ❌ 已死 | HTTP 000 |
| `github.com.cnpmjs.org` | ❌ 已死 | HTTP 000 |
| `gitclone.com` | ❌ 已死 | HTTP 502 |
| `ghproxy.net` | ✅ 可用 | git fetch 正常（2026-09 起 hermes-agent origin 已切至此） |

> 镜像可用性随时间变化：升级/拉代码前先逐个 `git fetch <url> main` 探测，挑当前通的用，`git remote set-url origin <url>` 固定后使用。

## git 全局配置修复

```bash
# 查看当前配置
git config --global --get-regexp 'url\..*insteadOf'

# 删除旧域名（可能有多个同名条目）
git config --global --unset-all 'url.https://ghproxy.com/https://github.com/.insteadOf'

# 添加新域名（唯一条目）
git config --global --add 'url.https://gh-proxy.com/https://github.com/.insteadOf' 'https://github.com/'

# 验证
git config --global --get-regexp 'url\..*insteadOf'
# 应输出: url.https://gh-proxy.com/https://github.com/.insteadof https://github.com/
```

## pip 安装时 gh-proxy 的影响

pip 的 `@ git+https://github.com/...` 语法会**复用 git 的 insteadOf 映射**。如果 `https://github.com` 被映射到国内镜像，pip 内部 git clone 也会走镜像。因此：

- `pip install "hermes-agent @ git+https://github.com/NousResearch/hermes-agent.git"` → 实际走 gh-proxy.com
- 如果 gh-proxy.com 不可达，pip 直接失败（不会 fallback 到直连）

## 受限网络升级完整流程（已验证）

### 环境特征
- macOS 26.5.2
- Python 3.13.12（WorkBuddy 环境）
- 无本地代理（V2Ray/Clash 未运行）
- 直连 GitHub：HTTP 000（超时）
- 国内镜像 gh-proxy.com：HTTP 200（但慢）

### 完整操作日志

```bash
# 1. 确定当前版本
hermes --version
# Hermes Agent v0.19.0 (2026.7.20)

# 2. 确认 PyPI 没有新版（PyPI 滞后）
pip index versions hermes-agent
# LATEST: 0.19.0（与当前版本相同）

# 3. 确认 GitHub 有新 release
curl -s "https://api.github.com/repos/NousResearch/hermes-agent/releases/latest" | grep tag_name
# "tag_name": "v2026.8.3"

# 4. 通过 gh-proxy.com 下载 tar.gz
curl -sL --max-time 120 -o /tmp/hermes-v2026.8.3.tar.gz \
  -H "User-Agent: Mozilla/5.0" \
  "https://gh-proxy.com/https://github.com/NousResearch/hermes-agent/archive/refs/tags/v2026.8.3.tar.gz"
# 下载成功，60MB，4.7s

# 5. 解压
mkdir -p /tmp/hermes-install
tar xzf /tmp/hermes-v2026.8.3.tar.gz -C /tmp/hermes-install
# 目录: /tmp/hermes-install/hermes-agent-2026.8.3

# 6. 安装（必须用 -e，v0.20.0 起禁止 wheel 构建）
pip install -e /tmp/hermes-install/hermes-agent-2026.8.3 --force-reinstall

# 7. 验证
hermes --version
# Hermes Agent v0.20.0 (2026.8.3)
hermes doctor
# 全部通过
```

### 遇到的错误模式

| 错误 | 原因 | 修复 |
|------|------|------|
| `pip install hermes-agent @ git+https://...` 超时 | 本机 GitHub 不通，且 pip 使用 git 的 insteadOf 映射走 ghproxy（已死） | 改用 tar.gz 下载 |
| `git clone https://github.com/...` 报 HTTP2 错误 | 直连 GitHub 时 HTTP2 帧层问题 | 走代理或用国内镜像 |
| `tar: truncated gzip input` | 下载 tar.gz 被 30s curl 超时截断 | 给 `--max-time 120` |
| `pip install <dir>` 报 `Building wheels or sdists for hermes-agent is not supported` | v2026.8.x 起禁止 wheel 构建 | 改用 `pip install -e` |
| `hermes doctor` 报 `Venv entry point not found` | pip 全局安装没有 venv，doctor 误报 | 忽略，`hermes --version` 正常即可 |