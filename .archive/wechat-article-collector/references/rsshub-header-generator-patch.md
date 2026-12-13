# RSSHub Node.js 22 兼容性补丁说明

## 问题描述

`header-generator` 库 v2.1.x 在 Node.js 22 下无法生成 Chrome 预设的请求头：

```
Error: No headers based on this input can be generated.
Please relax or change some of the requirements you specified.
```

## 根因

Node.js 22 的 undici 客户端对请求头有更严格的验证，`header-generator` 的 `MODERN_MACOS_CHROME` 等预设生成的 `sec-ch-ua` hints 不符合新规范。

**可用预设**:
- ✅ `MODERN_IOS` - 可用但缺少 sec-ch-ua
- ❌ `MODERN_MACOS_CHROME` - 失败
- ❌ `MODERN_WINDOWS_CHROME` - 失败
- ❌ `MODERN_LINUX_CHROME` - 失败

## 补丁方案

修改 `lib/utils/header-generator.ts`，添加三层容错：

1. **标准模式**: 尝试原始预设生成
2. **兼容模式**: iOS 预设 + 手动替换桌面版 Chrome UA 和 sec-ch-ua hints
3. **手动模式**: 完全手动构造请求头

## 补丁代码

```typescript
const COMPAT_PRESET: HeaderGeneratorOptions = {
    ...PRESETS.MODERN_IOS,
};

export const generateHeaders = (preset: Partial<HeaderGeneratorOptions> = PRESETS.MODERN_MACOS_CHROME) => {
    // ... 原有逻辑 ...
    try {
        // 标准模式
        return generator.getHeaders();
    } catch (e) {
        // 兼容模式
        try {
            const compatGen = new HeaderGenerator(COMPAT_PRESET);
            const headers = compatGen.getHeaders();
            headers['user-agent'] = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36...';
            headers['sec-ch-ua'] = '"Chromium";v="128", "Not_A Brand";v="24"';
            headers['sec-ch-ua-mobile'] = '?0';
            headers['sec-ch-ua-platform'] = '"macOS"';
            return headers;
        } catch (fallbackErr) {
            // 手动模式
            return {
                'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)...',
                'sec-ch-ua': '"Chromium";v="128", "Not_A Brand";v="24"',
                // ...
            };
        }
    }
};
```

## 部署步骤

```bash
# 1. 克隆源码
git clone --depth 1 https://gitcode.com/diygod/RSSHub.git ~/.hermes/rsshub
cd ~/.hermes/rsshub
git init -q && git add -A && git commit -q -m "init"

# 2. 安装依赖
pnpm install --no-frozen-lockfile

# 3. 应用补丁
bash ~/.hermes/scripts/rsshub-patch.sh

# 4. 构建
pnpm build

# 5. 复制完整路由
cp assets/build/routes.js dist/routes-DundY43n.mjs

# 6. 启动
NODE_ENV=production PORT=1200 node dist/index.mjs
```

## 验证

```bash
# 测试首页
curl http://localhost:1200/

# 测试微信公告
curl http://localhost:1200/wechat/announce

# 测试知乎热榜
curl http://localhost:1200/zhihu/hot
```

## 已知限制

- 微信公众号详细路由（`/wechat/mp/homepage/:biz/:hid`）仍可能返回 503
- 这是微信反爬虫机制的限制，非 RSSHub 问题
- 解决方案：用户手动提交链接或配置代理

## 文件位置

| 文件 | 路径 |
|------|------|
| 补丁脚本 | `~/.hermes/scripts/rsshub-patch.sh` |
| 原始文件备份 | `~/.hermes/rsshub/lib/utils/header-generator.ts.bak` |
| 补丁标记 | `~/.hermes/rsshub/.patch-applied` |
