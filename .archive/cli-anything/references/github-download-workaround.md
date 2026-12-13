# GitHub 下载变通方案

当 GitHub 原站下载超时或被阻断时的替代方案。

---

## 方案1: gh-proxy.com 镜像

```bash
# 替换 https://github.com/ 为 https://gh-proxy.com/https://github.com/
curl -sL --max-time 60 "https://gh-proxy.com/https://github.com/owner/repo/archive/refs/heads/main.zip" -o /tmp/repo.zip
```

**注意**: 部分镜像站点可能不稳定，如超时可尝试其他镜像。

---

## 方案2: mirror.ghproxy.com 镜像

```bash
curl -sL --max-time 60 "https://mirror.ghproxy.com/https://github.com/owner/repo/archive/refs/heads/main.zip" -o /tmp/repo.zip
```

---

## 方案3: GitHub API 逐文件下载

当 zip 下载完全不可用时，通过 GitHub API 逐个下载文件：

```python
import urllib.request, json, base64, os

BASE = 'https://api.github.com/repos/owner/repo/contents'
DEST = '/tmp/repo-src'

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
    print(f'  ✓ {path}')

# 先获取文件列表
url = f'{BASE}'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=20) as resp:
    items = json.loads(resp.read())
for item in items:
    if item['type'] == 'file':
        download_file(item['path'], DEST)
```

---

## 方案4: 先 clone 再打包

```bash
# 如果 git clone 可用但下载 zip 不可用
git clone --depth 1 https://github.com/owner/repo.git /tmp/repo
cd /tmp/repo && git archive --format=zip HEAD > /tmp/repo.zip
```

---

## 国内镜像源汇总

| 类型 | 镜像地址 |
|------|---------|
| pip | `pypi.tuna.tsinghua.edu.cn` |
| npm | `registry.npmmirror.com` |
| GitHub zip | `gh-proxy.com` / `mirror.ghproxy.com` |
| GitHub API | 原站通常可用（通过 gh-proxy.com 代理） |
