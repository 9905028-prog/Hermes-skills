# GitHub 下载阻断应对方案

## 问题现象

在 Windows + 国内网络环境下，GitHub 相关操作全部失败：

```
git clone https://github.com/... → Could not connect to github.com
curl https://raw.githubusercontent.com/... → 空响应/超时
curl https://github.com/.../archive/main.zip → 空响应/超时
pip install https://github.com/... → Connection timeout
```

## 原因

GitHub 的 CDN 和 API 在国内网络环境下被部分阻断，但 GitHub REST API (`api.github.com`) 通常仍可访问。

## 解决方案

### 方案 1：GitHub API + Base64 解码（推荐，适用于小文件）

通过 GitHub API 获取文件内容（Base64 编码），然后解码写入本地：

```python
import urllib.request, json, base64, os

BASE = 'https://api.github.com/repos/{owner}/{repo}/contents'

def download_file(path, dest_dir):
    url = f'{BASE}/{path}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read())
    content = base64.b64decode(data['content']).decode('utf-8')
    full_path = os.path.join(dest_dir, path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return full_path

# 批量下载
files = ['pyproject.toml', 'README.md', 'agent_reach/cli.py', ...]
for f in files:
    download_file(f, '/tmp/agent-reach-src')
```

### 方案 2：GitHub API 获取 tree + 逐文件下载

```python
# 1. 获取完整文件树
curl -sL 'https://api.github.com/repos/{owner}/{repo}/contents' | python -c "
import sys,json; data=json.load(sys.stdin)
[print(f'{i[\"type\"]}: {i[\"name\"]}') for i in data]
"

# 2. 对需要的文件逐个下载
```

### 方案 3：pip 本地安装

下载源码到本地后，用本地路径安装：

```bash
pip install "/path/to/local/source/dir"
```

### 方案 4：镜像代理（不稳定）

```bash
# 以下镜像在国内可能可用，但不保证
curl -sL "https://mirror.ghproxy.com/https://github.com/.../archive/main.zip" -o file.zip
curl -sL "https://kkgithub.com/..." -o file.zip
```

> ⚠️ 镜像代理成功率低，优先用方案 1。

## 已验证可用的操作

| 操作 | 状态 |
|------|------|
| `api.github.com` REST API | ✅ 可访问 |
| `raw.githubusercontent.com` | ❌ 不可访问 |
| `github.com` 页面/下载 | ❌ 不可访问 |
| `github.com` git clone | ❌ 不可访问 |
| PyPI 清华源 | ✅ 可访问 |

## 适用场景

- 安装 GitHub 上的 Python 包（如 agent-reach）
- 获取 GitHub 上的配置文件/脚本
- 任何需要从 GitHub 下载文件的场景

## 注意事项

1. GitHub API 有速率限制（未认证 60 次/小时），批量下载时注意
2. 大文件（>1MB）的 content 字段可能过大，考虑用 `per_page` 分页
3. 二进制文件需要用 `base64.b64decode()` 解码后以二进制模式写入
4. Windows 下 `/tmp/` 映射为 `C:\tmp\`，确保目录存在
