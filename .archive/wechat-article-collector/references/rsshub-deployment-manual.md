# RSSHub Node.js 22 部署手册

## 快速部署

```bash
# 1. 安装 nvm
curl -fsSL https://ghproxy.net/https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash

# 2. 加载 nvm 并安装 Node 22
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm install 22
nvm use 22

# 3. 克隆源码并初始化 git
git clone --depth 1 https://gitcode.com/diygod/RSSHub.git ~/.hermes/rsshub
cd ~/.hermes/rsshub
git init -q && git add -A && git commit -q -m "init"

# 4. 清理 npmrc 冲突
grep -q 'prefix=' ~/.npmrc && sed -i '' '/^prefix=/d' ~/.npmrc
grep -q 'globalconfig=' ~/.npmrc && sed -i '' '/^globalconfig=/d' ~/.npmrc

# 5. 安装依赖并构建
pnpm install --no-frozen-lockfile
pnpm build

# 6. 应用兼容性补丁
bash ~/.hermes/scripts/rsshub-patch.sh

# 7. 复制完整路由
cp assets/build/routes.js dist/routes-DundY43n.mjs

# 8. 启动
bash ~/.hermes/scripts/start-rsshub.sh
```

## 验证

```bash
# 检查进程
pgrep -f 'dist/index.mjs'

# 测试首页
curl http://localhost:1200/

# 测试微信公告
curl http://localhost:1200/wechat/announce
```

## 关键文件

| 文件 | 用途 |
|------|------|
| `~/.hermes/rsshub/` | RSSHub 源码和构建产物 |
| `~/.hermes/scripts/start-rsshub.sh` | 启动脚本（含自动补丁） |
| `~/.hermes/scripts/rsshub-patch.sh` | 补丁应用脚本 |
| `~/.hermes/logs/rsshub.log` | 运行日志 |
| `~/Library/LaunchAgents/com.user.rsshub.plist` | 开机自启配置 |

## 故障排查

见 `references/rsshub-troubleshooting.md`

## 已知限制

- 微信公众号详细路由可能返回 503（微信反爬）
- 每次 `pnpm build` 后需重新应用补丁
- GitHub trending 等路由需要特定配置
