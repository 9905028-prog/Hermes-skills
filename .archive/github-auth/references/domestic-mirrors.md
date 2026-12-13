# 国内镜像源配置

所有项目代码获取优先使用国内镜像地址。

---

## 已配置镜像

| 工具 | 镜像地址 | 状态 |
|------|---------|------|
| **pip** | `https://pypi.tuna.tsinghua.edu.cn/simple` | ✅ 全局默认 |
| **npm** | `https://registry.npmmirror.com` | ✅ 已配置 |
| **git (GitHub)** | `https://gh-proxy.com/` → `https://github.com/` | ✅ `insteadOf` 配置 |

---

## 配置命令

### pip (清华源)

```bash
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

### npm (npmmirror)

```bash
npm config set registry https://registry.npmmirror.com
```

### git (GitHub 代理)

```bash
git config --global url."https://gh-proxy.com/".insteadOf https://github.com/
```

---

## 验证

```bash
# pip
pip config list

# npm
npm config get registry

# git
git config --global --get url."https://gh-proxy.com/".insteadOf
```

---

## 其他常用镜像

| 源 | 地址 |
|----|------|
| 阿里云 npm | `https://npm.aliyun.org` |
| 淘宝 pip | `https://pypi.tuna.tsinghua.edu.cn/simple` |
| 中科大 pip | `https://pypi.mirrors.ustc.edu.cn/simple` |
| GitHub 代理 | `https://gh-proxy.com/` |
| GitHub 代理2 | `https://mirror.ghproxy.com/` |

---

## 注意事项

- 镜像源可能偶尔不可用，如超时可尝试切换其他镜像
- GitHub API 通常可直接访问（通过 gh-proxy.com 代理）
- 大文件下载（zip/tar.gz）优先使用镜像代理
- 小文件（单个文件 via API）通常可直接访问原站
