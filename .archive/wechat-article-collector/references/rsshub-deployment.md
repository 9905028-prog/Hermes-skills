# RSSHub 部署指南

解决微信公众号文章索引滞后问题的核心方案。

## 问题根因

| 数据源 | 索引时效 | 适用场景 |
|--------|----------|----------|
| Tavily | 30天+ 滞后 | 仅能搜到旧文 |
| Exa | 中等 | 中文索引稍好，但仍滞后 |
| RSSHub | 实时（分钟级） | 公众号发文章后几分钟内可采集 |
| 用户提交 | 实时 | 最可靠但需人力 |

## 部署方式

### 方式 A：Docker（推荐，零配置）

```bash
# 启动 RSSHub
docker run -d --name rsshub -p 1200:1200 diygod/rsshub

# 或有 Chromium 依赖的完整版
docker run -d --name rsshub -p 1200:1200 diygod/rsshub:chromium-bundled
```

**验证**：
```bash
curl -s http://localhost:1200/ | head -5
# 返回 Welcome to RSSHub! 即成功
```

**环境变量配置**：
```bash
echo 'RSSHUB_HOST=http://localhost:1200' >> ~/.hermes/.env
```

### 方式 B：Node.js 原生部署（可用，但微信路由受限）

**前置依赖**：
- nvm（Node 版本管理器）
- Node.js 22 LTS（非 Node 26）
- pnpm（包管理器）
- git（构建时需要，源码目录需初始化）

**安装步骤**：
```bash
# 1. 安装 nvm（如未安装）
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash

# 2. 加载 nvm 并安装 Node 22
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm install 22
nvm use 22

# 3. 克隆源码并初始化 git（必需！）
git clone --depth 1 https://gitcode.com/diygod/RSSHub.git ~/.hermes/rsshub
cd ~/.hermes/rsshub
git init -q  # 构建脚本需要 git 环境

# 4. 清理 npmrc 冲突配置（如有）
grep -q 'prefix=' ~/.npmrc && sed -i '' '/^prefix=/d' ~/.npmrc
grep -q 'globalconfig=' ~/.npmrc && sed -i '' '/^globalconfig=/d' ~/.npmrc

# 5. 安装依赖并构建
pnpm install --no-frozen-lockfile
pnpm build

# 6. 【关键】修复生产模式路由加载问题
cp assets/build/routes.js dist/routes-DundY43n.mjs
```

**启动服务**：
```bash
# 方式 1：手动启动
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm use v22.23.3
cd ~/.hermes/rsshub
# 确保路由文件完整（如被压缩则修复）
[ ! -s dist/routes-DundY43n.mjs ] || [ $(stat -f%z dist/routes-DundY43n.mjs 2>/dev/null || echo 0) -lt 5000000 ] && cp assets/build/routes.js dist/routes-DundY43n.mjs
NODE_ENV=production PORT=1200 node dist/index.mjs

# 方式 2：使用启动脚本
bash ~/.hermes/scripts/start-rsshub.sh

# 方式 3：LaunchAgent 开机自启
launchctl load ~/Library/LaunchAgents/com.user.rsshub.plist
```

**验证**：
```bash
curl -s http://localhost:1200/ | grep -o '<title>[^<]*</title>'
# 应返回: <title>Welcome to RSSHub!</title>
```

**⚠️ 已知限制**：
- **微信公众号路由返回 503**：微信反爬虫机制拦截请求（"No headers based on this input can be generated"），非 Node 版本问题
- **生产模式路由加载不完整**：默认只加载 134 个命名空间，需手动复制 `assets/build/routes.js` 到 `dist/routes-DundY43n.mjs`
- **解决方案**：配置代理或使用 puppeteer 模式；启动时自动修复路由文件

**源码位置**：`~/.hermes/rsshub/`
**日志位置**：`~/.hermes/logs/rsshub.log`

### 方式 C：公共实例（零部署，有限制）

```bash
echo 'RSSHUB_HOST=https://rsshub.app' >> ~/.hermes/.env
```

**限制**：频率限制、稳定性无保障，仅适合测试。

## 微信公众号 RSS 路由

### 获取公众号 biz 参数

1. 打开公众号任意文章
2. F12 查看页面源码
3. 搜索 `var biz = '...'`
4. 复制 biz 值（Base64 编码）

### RSSHub 路由格式

```
https://rsshub.app/weixinmp/{biz}
```

**示例**：
```
# AI人工智能时代
https://rsshub.app/weixinmp/MzIyNDcwNjQyMA==

# 杰森的效率工坊
https://rsshub.app/weixinmp/MzUxNjI2MTYwNA==
```

### 验证 RSS 源

```bash
curl -s "http://localhost:1200/weixinmp/MzIyNDcwNjQyMA==" | head -30
```

返回 XML 格式 RSS 内容即成功。

## 采集脚本集成

在 `cron_collect_wechat_v7.py` 中配置 RSS 源：

```python
WECHAT_RSS_SOURCES = [
    ('AI人工智能时代', 'MzIyNDcwNjQyMA=='),
    ('杰森的效率工坊', 'MzUxNjI2MTYwNA=='),
    ('PAPAYA电脑教室', 'MjM5OTM5NTEzNw=='),
]
```

脚本会自动：
1. 遍历所有 RSS 源
2. 提取 mp.weixin.qq.com 链接
3. 去重（按 URL）
4. 保存为 JSON

## 内存占用

| 部署方式 | 内存占用 | 适用场景 |
|----------|----------|----------|
| Docker 基础版 | ~100MB | 轻量部署 |
| Docker Chromium 版 | ~400MB | 需要渲染的源 |
| Node.js 原生 | ~150MB | 自定义路由 |

**注意**：8GB Mac 上同时运行 Hermes + RSSHub + 微信可能接近临界，建议监控内存使用。

## 故障排查

| 症状 | 原因 | 解决 |
|------|------|------|
| RSS 返回空 | 公众号禁用 RSS | 换其他公众号或手动提交 |
| 403 错误 | RSSHub 限频 | 自建实例或降低采集频率 |
| 连接超时 | 网络问题 | 检查代理配置 |
| XML 解析失败 | 公众号格式变化 | 更新 RSSHub 版本 |
| **微信路由 503** | 微信反爬虫拦截 POST 请求 | 配置代理或使用 puppeteer 模式；短期改用用户手动提交链接 |
| **公共实例超时** | rsshub.app 被墙或限频 | 自建私有实例或使用备用实例 |
| **构建失败: fatal: not a git repository** | RSSHub 构建脚本需要 git 环境 | 在源码目录执行 `git init -q && git add -A && git commit -q -m "init"` |
| **nvm 安装失败（curl timeout）** | GitHub raw 内容被墙 | 使用国内镜像：`curl -fsSL https://ghproxy.net/https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash` |
| **pnpm install 卡住** | npmrc 中 prefix/globalconfig 与 nvm 冲突 | 移除 `prefix=~/.npm-global` 和 `globalconfig` 行后再安装 |
