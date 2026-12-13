---
name: cli-anything
description: "Install and use CLI-Anything, making software agent-native via Hermes. 触发词：cli-anything, agent-native, gimp harness, blender harness"
---

# CLI-Anything

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

CLI-Anything 是一个框架，将任何 CLI 软件转换为 agent-native 工具，提供 harness 和 REPL 接口。

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 安装前 | 确认 Python 3.9+ 和 Node.js 18+ |
| **CHECKPOINT-2** | 安装前 | 确认源代码已获取 |
| **CHECKPOINT-3** | 使用前 | 确认 harness 已构建 |
| **STOP** | 依赖冲突 | 解决依赖问题 |

---

## 安装（离线友好）

### 步骤

1. **获取源代码**
   - USB 驱动复制：`C:\tools\CLI-Anything`
   - 或从国内镜像克隆：
   ```bash
   git clone https://gitee.com/HKUDS/CLI-Anything.git C:\tools\CLI-Anything --depth 1
   ```

2. **安装依赖**
   ```bash
   cd C:\tools\CLI-Anything
   pip install -r requirements.txt
   npm install
   ```

3. **构建 harness**
   ```bash
   cd gimp/agent-harness
   pip install -e .
   ```
   对其他工具重复（Blender, Inkscape, Audacity 等）。

4. **注册到 Hermes**
   脚本位置：`scripts/cli-anything-runner.py`

---

## 使用

```bash
/terminal python ~/AppData/Local/hermes/scripts/cli-anything-runner.py gimp "export --path C:/tmp/output.png"
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **依赖冲突** | 安装失败 | 检查 Python/Node 版本 |
| **Harness 构建失败** | 编译错误 | 检查系统依赖 |
| **REPL 无响应** | 超时 | 检查进程状态 |
| **命令执行失败** | 错误返回 | 验证命令语法 |
| **GitHub 下载超时** | `ConnectTimeoutError` / `ReadTimeoutError` | 使用 gh-proxy.com 镜像或 GitHub API 逐文件下载（见 `references/github-download-workaround.md`） |
| **npm bin 不可用** | `command not found` | 创建 `.cmd` 和 shell wrapper（见 `references/npm-bin-wrapper-windows.md`） |
| **hatchling 重复 force-include** | `ValueError: A second file is being added to the wheel archive at the same path` | 删除 `pyproject.toml` 中 `tool.hatch.build.targets.wheel.force-include` 表（见 `references/hatchling-force-include-fix.md`） |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查依赖** | 安装失败 | 先验证 Python/Node 版本 |
| **跳过构建步骤** | 无法使用 | 完整构建每个 harness |
| **不验证 harness** | 运行时错误 | 先测试基本命令 |
| **直接访问 GitHub 原站下载大文件** | 网络超时/被阻断 | 优先使用国内镜像（gh-proxy.com、mirror.ghproxy.com） |
| **忽略 npm global bin 路径问题** | Windows 下 npm 全局命令不可用 | 检查 `npm root -g` 和 `npm bin -g`，必要时创建 wrapper |

---

## 验证清单

- [ ] Python 3.9+ 可用
- [ ] Node.js 18+ 可用
- [ ] 源代码已获取
- [ ] 依赖已安装
- [ ] Harness 已构建
- [ ] 基本命令可执行

---

## 参考资源

- `references/offline-installation.md` — 离线安装指南
- `references/github-download-workaround.md` — GitHub 下载超时变通方案
- `references/npm-bin-wrapper-windows.md` — Windows npm bin 不可用修复
- `references/hatchling-force-include-fix.md` — Hatchling force-include 重复文件修复

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.2.0 | 2026-06-08 | 添加 GitHub 下载变通方案、npm bin wrapper、hatchling fix |
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |