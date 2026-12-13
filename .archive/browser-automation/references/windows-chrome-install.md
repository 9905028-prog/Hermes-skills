# Windows 环境 Chrome/Chromium 安装指南

> **日期**: 2026-06-09
> **来源**: 国际商品期货简报 browser_vision 失败排查

---

## 问题现象

```
browser_navigate: [WinError 2] 系统找不到指定的文件。
browser_vision: Failed to take screenshot (local mode): [WinError 2] 系统找不到指定的文件。
```

---

## 根因分析

Hermes 的 browser 工具集（Local Chrome 引擎）依赖主机安装的 Chrome 或 Chromium 浏览器。Windows 环境下，如果未安装 Chrome，browser 工具将无法启动。

---

## 解决方案

### 方案一：安装 Chrome（推荐）

```powershell
# 使用 winget 安装 Chrome
winget install Google.Chrome

# 或使用 choco
choco install googlechrome
```

安装后配置 Chrome 路径：

```bash
hermes config set browser.chrome_path "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
```

### 方案二：安装 Chromium（轻量级）

```powershell
# 使用 winget 安装 Chromium
winget install Chromium.Chromium
```

### 方案三：配置启动参数（沙箱环境）

如果在沙箱/容器环境中，需要添加启动参数：

```bash
hermes config set browser.chrome_args "--no-sandbox --disable-gpu --disable-dev-shm-usage"
```

---

## 验证

```bash
# 检查 Chrome 是否可执行
"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --version

# 测试 browser 工具
hermes browser test
```

---

## 配置参考

| 配置键 | 说明 | 示例 |
|--------|------|------|
| `browser.chrome_path` | Chrome 可执行文件路径 | `C:/Program Files/Google/Chrome/Application/chrome.exe` |
| `browser.chrome_args` | Chrome 启动参数 | `--no-sandbox --disable-gpu` |

---

## 相关技能

- `browser-automation` — 浏览器工具使用指南