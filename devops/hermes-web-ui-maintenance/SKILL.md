---
name: hermes-web-ui-maintenance
description: 维护 hermes-web-ui Web 仪表盘服务
category: devops
version: 2.5.0
created: 2026-06-04
tags:
  - hermes-web-ui
  - web-dashboard
  - maintenance
  - devops
  - nodejs
---

# hermes-web-ui 维护技能

## 概述

`hermes-web-ui` 是 Hermes Agent 的 Web 仪表盘，提供多平台 AI 聊天、会话管理、定时任务、使用分析等功能。

**版本**: v0.6.13 (当前可用 v0.6.14)  
**安装位置**: `C:\home\gc\.npm-global\node_modules\hermes-web-ui`  
**运行端口**: 8648 (默认)  
**数据目录**: `C:\Users\Administrator\.hermes-web-ui`

---

## 快速命令

```bash
# 启动服务
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" start [port]

# 停止服务
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" stop

# 重启服务
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" restart [port]

# 查看状态
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" status

# 清除登录锁
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" clear-login-locks

# 重置默认登录 (admin / 123456)
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" reset-default-login

# 更新到最新版本
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" update
```

---

## 完整维护流程

### 1. 日常检查

```bash
# 检查服务状态
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" status

# 查看日志
type "C:\Users\Administrator\.hermes-web-ui\server.log"

# 检查端口占用
netstat -ano | findstr :8648
```

### 2. 启动服务

```bash
# 标准启动 (默认端口 8648)
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" start

# 指定端口启动
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" start 9000
```

### 3. 停止服务

```bash
# 正常停止
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" stop

# 如果停止失败，手动终止
taskkill /F /PID <PID>
```

### 4. 更新服务

```bash
# 更新到最新版本并重启
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" update

# 或者先更新 npm 包，再重启
npm update -g hermes-web-ui
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" restart
```

### 5. Windows 文件锁定问题（关键）

Windows 下 npm 更新经常失败，因为文件被进程锁定。遇到 `EBUSY` 或 `EINVAL` 错误时：

```bash
# 1. 停止服务
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" stop

# 2. 终止所有 node 进程（防止残留锁定）
taskkill /F /IM node.exe

# 3. 如果旧目录仍被锁定，安装到新目录
npm install -g hermes-web-ui --prefix "C:\home\gc\.npm-global-new"

# 4. 使用新目录启动
node "C:\home\gc\.npm-global-new\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" start
```

**注意**：`npm.cmd` 在 Windows 下可能报 `EINVAL` 错误，这是系统路径解析问题。优先使用 `npm`（不带 .cmd）或直接调用 `node` 运行 `.mjs` 脚本。

#### 服务无法启动

```bash
# 检查端口是否被占用
netstat -ano | findstr :8648

# 如果有占用，杀死进程
taskkill /F /PID <PID>

# 或者使用不同端口启动
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" start 8649
```

#### 登录被锁

```bash
# 清除登录 IP 锁
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" clear-login-locks --restart
```

#### 忘记登录密码

```bash
# 重置为默认 (admin / 123456)
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\bin\hermes-web-ui.mjs" reset-default-login
```

#### 查看日志排查错误

```bash
# Windows
type "C:\Users\Administrator\.hermes-web-ui\server.log"

# 或实时查看
Get-Content "C:\Users\Administrator\.hermes-web-ui\server.log" -Wait -Tail 50
```

#### PID 文件幽灵问题（关键）

**症状**: `hermes-web-ui status` 显示 "running"，但实际服务已死，无法访问。

**根因**: PID 文件残留，但进程已退出。`status` 命令仅检查 PID 文件是否存在，不验证进程是否存活。

**排查步骤**:
```bash
# 1. 检查 status 显示的状态
hermes-web-ui status

# 2. 验证 PID 文件中的进程是否真的存在
cat ~/.hermes-web-ui/server.pid
ps aux | grep <PID_from_pid_file> | grep -v grep

# 3. 如果进程不存在，强制清理并重启
hermes-web-ui stop
rm -f ~/.hermes-web-ui/server.pid
hermes-web-ui start 8648

# 4. 验证端口实际在监听
netstat -ano | findstr :8648
# 或
curl -s -o /dev/null -w "%{http_code}" http://localhost:8648
```

**替代启动方式（当 CLI 失效时）**:
```bash
# 直接用 node 启动，绕过 CLI 包装器
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\dist\server\index.js" --port 8648
```

#### 浏览器工具连接限制

**现象**: 当 hermes-web-ui 运行在 localhost:8648 时，`browser_navigate` 可能失败：
```
CDP WebSocket connect failed: IO error: 由于目标计算机积极拒绝，无法连接
```

**原因**: 浏览器工具（CDP/Chrome DevTools Protocol）无法连接到本地回环地址的服务。

**验证方法**: 使用 PowerShell 或 curl 验证服务实际在响应：
```bash
# PowerShell
powershell -Command "Invoke-WebRequest -Uri 'http://localhost:8648/' -UseBasicParsing -TimeoutSec 5"

# 或 curl
curl -s -o /dev/null -w "%{http_code}" http://localhost:8648
```

**解决方案**: 
- 直接用浏览器访问 `http://localhost:8648`（用户手动操作）
- 或使用 `browser_navigate` 访问远程地址而非 localhost

---

## 项目结构

```
hermes-web-ui/
├── bin/
│   └── hermes-web-ui.mjs      # CLI 入口
├── dist/
│   ├── client/                # 前端构建产物
│   ├── server/                # 后端构建产物
│   │   └── agent-bridge/      # Hermes Agent 桥接
│   └── website/               # 静态网站
├── node_modules/              # 依赖
└── package.json
```

---

## 数据目录

| 目录 | 路径 | 说明 |
|------|------|------|
| 日志 | `~/.hermes-web-ui/server.log` | 服务日志 |
| PID 文件 | `~/.hermes-web-ui/server.pid` | 进程 ID |
| 登录锁 | `~/.hermes-web-ui/login-locks/` | 登录 IP 锁 |
| 会话数据库 | `~/.hermes-web-ui/sessions.db` | SQLite 会话存储 |

---

## 与 Hermes Agent 集成

hermes-web-ui 通过 `agent-bridge` 与 Hermes Agent 通信：

1. **聊天运行**: 通过 Socket.IO `/chat-run` 端点
2. **会话管理**: 本地 SQLite 存储，Hermes state.db 为只读历史
3. **文件支持**: 支持本地/Docker/SSH/Singularity 后端的文件下载

---

## 内存管理

### 当前内存占用参考

| 进程 | 内存占用 | 说明 |
|------|----------|------|
| **Hermes Gateway** (Python) | ~70-100 MB | 自动 GC 管理，无硬限制 |
| **Hermes Web UI** (Node.js) | ~15-30 MB | 可通过 `NODE_OPTIONS` 限制 |

**查询命令**：
```bash
# Windows
tasklist | findstr "pythonw.exe"
tasklist | findstr "node.exe"

# 或使用 hermes status 查看
hermes status
```

### Web UI 内存限制（Node.js）

Web UI 是 Node.js 应用，可通过 `NODE_OPTIONS` 环境变量设置最大堆内存：

```bash
# 设置最大堆内存为 512MB
set NODE_OPTIONS=--max-old-space-size=512

# 然后启动
hermes-web-ui start 8648
```

**推荐值**：
| 机器内存 | 推荐 Web UI 限制 |
|----------|-----------------|
| 8 GB | 256-512 MB |
| 16 GB | 512-1024 MB |
| 32 GB+ | 不限制（默认） |

**永久配置**：在启动脚本中添加：
```bash
# hermes-start-all.sh
export NODE_OPTIONS=--max-old-space-size=512
```

### Gateway 内存限制（Python）

Python 应用没有类似 Node.js 的简单内存限制参数。可选方案：

| 方案 | 方法 | 推荐度 |
|------|------|--------|
| 系统级监控 | 使用任务管理器/资源监视器观察 | ⭐⭐⭐ |
| 第三方工具 | Process Lasso 等 | ⭐⭐ |
| 代码层面 | 调整 Python GC 参数 | ⭐ |

**通常不需要手动限制** — Python 的 GC 会自动管理内存，当前 Gateway 占用仅 ~70MB，非常健康。

**警告**: 设置过低的内存限制可能导致 OOM 崩溃。先监控实际使用情况，确认内存使用稳定后再设置限制。

---

---

## Hermes 升级流程（Windows）

升级 Hermes Agent 时，需按以下步骤操作以避免进程冲突和文件锁定：

```bash
# 1. 强制关闭所有 Hermes 进程
taskkill /F /IM hermes.exe 2>nul
taskkill /F /IM hermes-gateway.exe 2>nul
taskkill /F /IM hermes-webui.exe 2>nul

# 2. 进入 Hermes 项目目录
cd /c/Users/Administrator/AppData/Local/hermes/hermes-agent

# 3. 处理本地文件冲突（如有）
git stash --include-untracked  # 或 git checkout -- <file>

# 4. 拉取最新代码
git pull --ff-only origin main

# 5. 重新安装依赖（使用国内镜像加速）
pip install -e . -i https://pypi.tuna.tsinghua.edu.cn/simple

# 6. 验证版本
hermes --version

# 7. 重启服务
bash ~/AppData/Local/hermes/scripts/hermes-start-all.sh
```

**注意**：
- `git pull --ff-only` 可避免合并冲突，但如果有本地修改会报错，需先 stash 或 checkout
- `pip install -e .` 会重新安装当前版本的包，确保依赖与最新代码一致
- 升级后务必重启 Gateway 和 Web UI，避免旧进程残留

---

## Hermes 诊断与修复流程

完整的 Hermes 健康检查与修复流程：

```bash
# 1. 运行诊断（自动修复配置版本）
hermes doctor --fix

# 2. 数据库优化（VACUUM + FTS 合并）
hermes sessions optimize

# 3. 会话清理（删除 N 天前的已结束会话）
hermes sessions prune --older-than 30 -y

# 4. 查看会话统计
hermes sessions stats

# 5. 查看技能列表
hermes skills list

# 6. 查看定时任务
hermes cron list
```

**配置版本迁移**：`hermes doctor --fix` 可自动将配置从旧版本迁移到最新版本（如 v28 → v30）。

**数据库膨胀**：如果 `state.db` 超过 100MB，运行 `hermes sessions optimize` 进行 VACUUM 压缩。注意 `prune` 仅删除 `ended_at` 非 NULL 的会话，活跃会话（`ended_at IS NULL`）不会被删除。如果 prune 返回 0，说明所有会话都是活跃状态，需要手动排查或考虑使用 `hermes sessions delete` 逐个删除不需要的会话。

---

## 一键启动脚本

已创建 `~/AppData/Local/hermes/scripts/hermes-start-all.sh`，实现 Gateway + Web UI 联动启动：

```bash
# 一键启动两个服务
bash ~/AppData/Local/hermes/scripts/hermes-start-all.sh
```

脚本会自动：
1. 检查并启动 Hermes Gateway
2. 检查并启动 Hermes Web UI (端口 8648)
3. 显示服务状态摘要

**用户偏好**: 以后启动 Hermes Gateway 后，默认同时开启 Hermes Web UI。

---

## 常见问题

| 问题 | 解决方案 |
|------|---------|
| 服务启动失败 | 检查端口占用，查看日志 |
| 无法登录 | `clear-login-locks` 清除锁 |
| 忘记密码 | `reset-default-login` 重置 |
| 需要更新 | `update` 命令自动更新 |
| npm 包损坏 | `npm update -g hermes-web-ui` |

---

## 触发词

`hermes-web-ui`, `webui`, `hermes ui`, `hermes dashboard`, `hermes web`

---

## 参考链接

- [Hermes 升级与诊断参考](references/hermes-upgrade-and-diagnostic.md) — Hermes 升级流程、诊断修复
- [headroom-ai 安装 Workaround](references/headroom-install-workaround.md) — pip 超时/镜像不同步时的手动安装方法、API 使用示例
- [Windows 文件锁定问题排查](references/windows-file-locking.md) — 更新失败时的详细排查步骤
- [PID 文件幽灵问题排查](references/pid-ghost-issue.md) — status 误报 running 时的诊断流程

- GitHub: https://github.com/EKKOLearnAI/hermes-web-ui
- Releases: https://github.com/EKKOLearnAI/hermes-web-ui/releases
- 文档: https://hermes-agent.nousresearch.com/docs

---

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| **CHECKPOINT-1** | 执行维护操作前 | 确认服务当前状态（running/stopped）|
| **CHECKPOINT-2** | 启动/重启后 | 服务进程是否在监听指定端口 |
| **CHECKPOINT-3** | 更新前 | 确认有 Internet 连接和 npm 访问权限 |
| **STOP** | 端口被占用 | 释放端口或更换端口 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| **服务启动失败** | `start` 返回错误或超时 | 检查端口占用、查看 server.log |
| **登录被锁** | 无法登录 Web UI | 运行 `clear-login-locks --restart` |
| **忘记密码** | 登录页面提示凭据错误 | 运行 `reset-default-login` 恢复默认 |
| **npm 更新失败** | `update` 或 `npm update` 报错 | 检查网络连接，重试或手动安装 |
| **PID 文件幽灵** | status 显示 running 但 curl 返回 000 | 验证进程存活，清理 PID 文件后重启 |
| **浏览器 CDP 连接失败** | browser_navigate 到 localhost 报错 10061 | 服务可能正常，用 curl/PowerShell 验证，或手动浏览器访问 |
| **端口监听但无法连接** | `netstat` 显示 LISTENING 但浏览器/CDP 拒绝连接 | 检查 `~/.hermes-web-ui/server.pid`，清理 stale PID，重启服务 |
| **execute_code 被拦截** | `BLOCKED: execute_code runs arbitrary local Python` | 当前环境限制 `execute_code` 的 subprocess 调用，使用纯 shell 命令完成操作 |
| **pip 安装超时** | `pip install` 长时间无响应 | 使用国内镜像 `-i https://pypi.tuna.tsinghua.edu.cn/simple`，或手动下载 wheel 安装（见 references/headroom-install-workaround.md） |
| **execute_code 被拦截** | `BLOCKED: execute_code runs arbitrary local Python` | 当前环境限制 `execute_code` 的 subprocess 调用，使用纯 shell 命令完成操作 |

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 在不确认服务状态时就执行操作 | 先用 `status` 确认当前状态 |
| 在 Windows 上用 `kill -9` 停止进程 | 使用 `stop` 命令或 `taskkill /F /PID` |
| 跳过日志查看直接重试 | 先 `type server.log` 查看错误原因 |
| 使用 `Get-Content` 等 PowerShell 命令 | 使用 `type` 命令（在 bash 中） |
| 依赖 `execute_code` 执行 subprocess 操作 | 使用纯 shell 命令（`terminal` 工具） |

---

## 验证清单

- [ ] 已确认当前服务状态
- [ ] 已确认端口是否可用
- [ ] 日志已检查（如有错误）
- [ ] 操作后再次 `status` 验证
- [ ] 如果是登录问题，token 已清除或密码已重置
- [ ] 升级后验证版本 `hermes --version`
- [ ] 升级后重启 Gateway + Web UI

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.5.0 | 2026-06-21 | 添加 headroom-ai 安装 workaround（references/headroom-install-workaround.md）；添加 execute_code 被拦截的失败模式；添加 sessions prune 返回 0 的排查说明；更新 Hermes 诊断流程 |
| 2.4.0 | 2026-06-21 | 添加 Web UI 端口监听但无法连接排查（stale PID 清理）；添加 Hermes 升级流程（taskkill → git pull → pip install → 重启）；添加 Hermes 诊断与修复流程（doctor --fix, sessions optimize/prune）；添加 headroom-ai 安装 workaround |
| 2.3.0 | 2026-06-12 | 添加内存管理章节：Web UI NODE_OPTIONS 限制、Gateway Python 内存说明、内存查询命令 |
| 2.2.0 | 2026-06-12 | 添加 PID 文件幽灵问题排查、直接 node 启动模式、浏览器 CDP 连接限制说明 |
| 2.1.0 | 2026-06-07 | 添加 Windows 文件锁定问题排查章节 + references/windows-file-locking.md |
| 2.0.0 | 2026-06-04 | darwin-skill 优化：添加检查点/失败模式/黑名单/验证清单 |
| 1.0.0 | 2026-06-04 | 初始版本 |