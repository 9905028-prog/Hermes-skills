---
name: browser-config-manager
description: "浏览器引擎配置管理。Triggers: browser config, Chrome CDP, Camofox, 浏览器切换"
version: "1.2.0"
category: devops
tags: [browser, config, cdp, camofox]
author: Hermes Agent
license: MIT
---

# Browser Config Manager

管理浏览器引擎配置，支持 Chrome CDP、Camofox 和 Obscura。

## 执行工作流

### 1. 确认当前引擎

```bash
grep -E "^(engine|cdp_url):" ~/.hermes/config.yaml
```

`engine: chrome-cdp` → 走 CDP 分支；`engine: camofox` → 走 Camofox 分支；未设置 → 默认 `chrome-cdp`。

### 2. Chrome CDP 分支

**启动带远程调试的 Chrome**（后台运行，禁止带 `&`）：

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --remote-debugging-port=9225 \
  --user-data-dir=/tmp/hermes-chrome-profile \
  --no-first-run --no-default-browser-check \
  --disable-background-networking --disable-sync \
  --disable-extensions --disable-component-update \
  --disable-default-apps --no-service-autorun \
  --disable-features=Translate
```

**探活**：

```bash
lsof -iTCP:9225 -sTCP:LISTEN
curl -s http://127.0.0.1:9225/json/version
```

两项都返回非空才算就绪。config.yaml 中对应 `browser.cdp_url: http://127.0.0.1:9225`。

### 3. Camofox 分支

配置文件 `~/.hermes/camofox.json`，字段：`{"port": 9225, "user_data_dir": "~/.cache/camofox/profile", "extra_args": []}`。
启动：`camofox start`（若命令缺失，回退到 Chrome CDP 分支并在报告中标注降级）。

### 4. Obscura 分支（实验性）

**安装**：`cargo install obscura` 或下载 release 二进制（~70MB 单文件）。
**启动 CDP 服务**：
```bash
obscura serve --port 9226 --stealth
```
- `--stealth` 开启反检测（指纹随机化、navigator.webdriver 伪装、tracker 拦截）
- CDP 端点：`ws://127.0.0.1:9226/devtools/browser`（browser-level，非 page-level）
**探活**：
```bash
curl -s http://127.0.0.1:9226/json/version
```
返回 `Browser: Chrome/xxx`、`Protocol-Version: 1.3` 即就绪。
**配置 Hermes 指向 Obscura**：
```yaml
browser:
  engine: chrome          # 仍写 chrome，因 Obscura 讲 CDP
  cdp_url: ws://localhost:9226
```
改完**必须重启 gateway**。

⚠️ **已知限制**：
- 不支持 `Memory` CDP 域（调用报 `Unknown domain: Memory`），客户端需优雅降级
- 不支持 `Target.createTarget` 返回 `result.targetId`，需监听 `Target.targetCreated` 事件取 `targetId`
- 导航已在 `createTarget` 时发起，attach 后 `Page.loadEventFired` 可能已过，需兜底轮询 `document.readyState === 'complete'`
- 性能：实测比 Chrome 慢 5~10 倍（单页 30~60s vs 0.5~30s），仅适合低并发、强反爬场景旁路尝试

### 5. 引擎切换

修改 `~/.hermes/config.yaml` 的 `browser.engine` 字段（chrome-cdp ↔ camofox），改完**必须重启 gateway**（`launchctl load ai.hermes.oneshot-restart.plist`），否则新引擎不生效。

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 引擎选择 | 目标引擎未安装 → 停止 |
| Phase 2 | 配置验证 | 配置文件损坏 → 回滚默认 |
| Phase 3 | 连接验证 | CDP 端口不通 → 检查服务状态 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 引擎切换失败 | 连接超时 | 重启引擎服务 |
| CDP 端口占用 | Address in use | 更换端口或停止占用进程 |
| 配置丢失 | 文件不存在 | 重建默认配置 |
| 反检测失效 | 被识别为 bot | 检查指纹配置 |
| Obscura Memory 域不支持 | Unknown domain: Memory | 客户端捕获异常并跳过 Memory.enable |
| Obscura 导航事件错过 | attach 后 loadEventFired 不触发 | 轮询 document.readyState 兜底 |
| Obscura createTarget 无 result.targetId | 响应无 targetId | 监听 Target.targetCreated 事件取 targetId |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 硬编码配置路径 | 使用环境变量 |
| 不验证引擎状态 | 启动前检查进程 |
| 忽略端口冲突 | 自动检测并解决 |

## 验证清单

- [ ] 引擎已安装且可启动
- [ ] 配置文件完整
- [ ] CDP 端口可用
- [ ] 连接测试通过
- [ ] Obscura: json/version 返回 Browser/Protocol-Version
- [ ] Obscura: Target.createTarget + attachToTarget 能建立 session
- [ ] Obscura: 导航后能收到 loadEventFired 或 readyState=complete

## 引擎对比测试工作流（旁路 A/B）

1. **同时运行两引擎**：Chrome 9225 + Obscura 9226
2. **同一组 URL 双跑**：用支持双模型的测试脚本（见 references/ab-test-cdp.py）
3. **采集指标**：成功率、加载时间、内存、截图
4. **决策阈值**：Obscura 平均耗时 < 2x Chrome 且成功率 ≥ 95% 才考虑迁移核心链路
5. **回滚零成本**：改回 cdp_url: 9225 + 重启 gateway

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.0 | 2026-12-11 | 增加 Obscura 分支：安装/启动/探活/配置/已知限制/性能基线；补充失败模式与验证清单；新增旁路 A/B 测试工作流 |
| 1.1.0 | 2026-11-29 | 补充执行工作流：当前引擎确认、Chrome CDP 启动+探活、Camofox 配置、引擎切换流程 |
| 1.0.0 | 2026-09-06 | 初始版本 |