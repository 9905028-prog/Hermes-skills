# RSSHub 部署故障排查

## 核心命令速查

```bash
# 一键部署（已验证可用）
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm install 22 && nvm use 22

cd ~/.hermes/rsshub
git init -q  # 必需！构建脚本需要 git 环境
pnpm install --no-frozen-lockfile
pnpm build

NODE_ENV=production PORT=1200 node dist/index.mjs
```

## 常见错误与解决

### 1. `fatal: not a git repository`

**原因**: RSSHub 构建脚本调用 `git rev-parse HEAD` 获取版本信息

**解决**:
```bash
cd ~/.hermes/rsshub
git init -q
git add -A
git commit -q -m "init"
pnpm build
```

### 2. `entities fromCodePoint` 错误（已修复）

**症状**: Node.js 26 下报 `TypeError: Function.prototype.call was called with undefined`

**原因**: htmlparser2 10.x 导入 `entities/decode`，entities 4.x 导出路径为 `./lib/decode.js`

**解决**: 使用 Node.js 22 LTS（RSSHub 最新版已兼容）

### 3. nvm 安装后 `nvm: command not found`

**原因**: 脚本内 nvm 未正确加载

**解决**: 脚本内显式 source：
```bash
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm use v22.23.3
```

### 4. pnpm install 卡住或失败

**原因**: `.npmrc` 中 `prefix` 配置与 nvm 冲突

**解决**:
```bash
# 检查并清理 npmrc
cat ~/.npmrc
# 移除 prefix=~/.npm-global 和 globalconfig 行
```

### 5. 生产模式路由加载不完整（关键 bug）

**症状**:
- RSSHub 启动成功，首页正常返回 200
- 大部分路由返回 404（如 `/bilibili/popular`、`/github/issues/...`）
- 路由文件存在但命名空间数只有 ~134 个（完整应为 2000+）

**原因**: RSSHub production 模式加载 `dist/routes-DundY43n.mjs`，该文件是 tsdown 压缩产物，只包含路由元数据（134个命名空间）。完整路由定义在 `assets/build/routes.js`（2072个命名空间），但 production 模式不加载此文件。

**解决**:
```bash
# 方案 1：复制完整路由文件（推荐，重建后需重新执行）
cp assets/build/routes.js dist/routes-DundY43n.mjs

# 方案 2：修改启动脚本自动复制
if [ -f "assets/build/routes.js" ] && [ $(stat -f%z dist/routes-DundY43n.mjs 2>/dev/null || echo 0) -lt 5000000 ]; then
    cp assets/build/routes.js dist/routes-DundY43n.mjs
fi
```

**验证**:
```bash
# 检查路由数量（应 > 3000）
grep -o '"path":' dist/routes-DundY43n.mjs | wc -l
# 检查命名空间数（应 > 2000）
grep -oE '"[a-zA-Z0-9_-]+":\s*\{' dist/routes-DundY43n.mjs | sort -u | wc -l
```

### 6. header-generator Node.js 22 兼容性（已修复）

**症状**:
```
Error: No headers based on this input can be generated.
Please relax or change some of the requirements you specified.
```

**原因**: `header-generator` v2.1.x 在 Node.js 22 下无法生成 Chrome 预设的请求头（`MODERN_MACOS_CHROME`、`MODERN_WINDOWS_CHROME` 等均失败，仅 `MODERN_IOS` 可用）

**解决**: 已修补 `lib/utils/header-generator.ts`，添加三层容错：
1. 标准模式 → 原始预设
2. 兼容模式 → iOS 预设 + 手动替换桌面版 Chrome UA 和 sec-ch-ua hints
3. 手动模式 → 完全手动构造请求头

**验证补丁是否生效**:
```bash
# 检查补丁文件是否存在
ls -la ~/.hermes/rsshub/lib/utils/header-generator.ts.bak
# 应有备份文件

# 检查构建产物是否包含兼容性处理
grep -c "compatibility" ~/.hermes/rsshub/dist/header-generator-*.mjs
# 应返回 > 0
```

**注意**: 每次 `pnpm build` 后需重新应用补丁并重建：
```bash
# 1. 重新应用补丁（如被覆盖）
cp ~/.hermes/rsshub/lib/utils/header-generator.ts.bak ~/.hermes/rsshub/lib/utils/header-generator.ts.bak.save
# 然后重新编辑 header-generator.ts 添加兼容性处理

# 2. 重建
pnpm build

# 3. 复制完整路由
cp assets/build/routes.js dist/routes-DundY43n.mjs
```

### 7. 微信路由返回 503（反爬限制）

**症状**:
```
HTTP Error 503: Service Unavailable
```

**原因**: 微信反爬虫机制拦截 POST 请求到 `mp.weixin.qq.com`，**非 RSSHub 或 Node.js 兼容性问题**。header-generator 补丁已解决请求头生成问题，但微信服务器仍可能拒绝请求。

**解决**:
- 短期: 用户手动提交链接（最可靠）
- 中期: 配置代理（`PROXY_ALL` 环境变量）或使用 puppeteer 模式
- 长期: 等待微信放宽限制或寻找替代数据源

**症状**: `curl https://rsshub.app/health/ping` 连接超时

**原因**: 国内访问 GitHub 原站受限

**解决**: 自建实例（见方式 B）或使用备用实例

## 验证清单

- [ ] `node --version` 返回 v22.x.x
- [ ] `pnpm --version` 返回 8.x+
- [ ] `git status` 在源码目录无报错
- [ ] `pnpm build` 成功生成 `dist/index.mjs`
- [ ] `curl http://localhost:1200/` 返回 Welcome to RSSHub
- [ ] 日志无 fatal error

## 文件位置

| 项目 | 路径 |
|------|------|
| 源码 | `~/.hermes/rsshub/` |
| 构建产物 | `~/.hermes/rsshub/dist/` |
| 启动脚本 | `~/.hermes/scripts/start-rsshub.sh` |
| 日志 | `~/.hermes/logs/rsshub.log` |
| LaunchAgent | `~/Library/LaunchAgents/com.user.rsshub.plist` |
