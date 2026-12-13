---
name: local-service-decommission
description: "本地常驻服务下线。Use when 用户要停用并移除本机服务（LaunchAgent+cron+磁盘+记录同步）。"
version: "1.0.0"
author: Hermes Agent
license: MIT
tags: [macos, launchagent, service, decommission, cron]
related_skills: [macos-memory-management, hermes-maintenance, devops]
metadata:
  hermes:
    tags: [macos, launchagent, service, decommission, cron]
    related_skills: [macos-memory-management, hermes-maintenance, devops]
---

# 本地服务下线

## When to Use

- 用户说「清理掉 X 服务 / 停掉 X / 不再用了」——本机常驻服务（LaunchAgent 托管，如 RSSHub、Web 面板、代理、隧道）
- 服务下线需同步删除其关联的 Hermes cron 任务
- 下线后要量化磁盘收益 + 同步持久记录，防后续会话被过期信息误导

## 流程（按序执行）

### 1. 侦察：先画清服务的 footprint
```bash
ls ~/Library/LaunchAgents/ | grep -i <svc>                 # plist
ps -axo pid,command | grep -E "<特征>" | grep -v grep       # 进程
lsof -nP -iTCP:<port> -sTCP:LISTEN                          # 端口
grep -rln "<port>\|<svc>" ~/.hermes/scripts/ 2>/dev/null    # 依赖脚本
lsof -a -p <pid> -d cwd                                     # 服务实际运行目录（区分常驻实例 vs 临时副本）
```
判定哪些脚本是服务专属（删）、哪些只是引用它但属于别的任务（不动，报告里注明）。

### 2. 停服务：KeepAlive 场景必须先 bootout
```bash
launchctl bootout gui/$(id -u)/<label>   # 失败再试 plist 路径形式
sleep 2; pgrep -f "<特征>" || echo "进程已退出"   # 仍存活才补 kill
lsof -nP -iTCP:<port> -sTCP:LISTEN | grep -q LISTEN && echo "⚠️ 端口仍占用" || echo "✅ 端口释放"
launchctl list | grep -i <label> || echo "✅ launchd 已注销"
```
先 kill 不 bootout = launchd 立即拉活，永远删不干净。顺序铁律：bootout → 验进程/端口/launchd → 才动文件。

### 3. 删工件
- 实例目录（整目录 rm -rf；若日志正被刚停的服务打开，进程退出后 rm 即可正常释放）
- `~/Library/LaunchAgents/<plist>`（不删它，下次开机自动复活）
- 服务专属脚本（按第 1 步清单）+ 服务的 log 文件
- 顺手清 /private/tmp 下的服务残留（tar.gz、临时解压副本）

### 4. 删关联 cron（用户要求删「服务的 cron 任务」时）
读 `~/.hermes/cron/jobs.json` 取 ID（name+prompt 定位哪些是目标服务的），`cronjob_manage`（deferred，tool_call 调）`action='remove'` 逐条删；再读 jobs.json 验总数与目标消失。详细步骤见 devops 技能「Cron 任务删除（已验证）」小节。

### 5. 磁盘核验（量化报告）
```bash
B=$(df /System/Volumes/Data | awk 'NR==2{print $3}')   # 操作前
A=$(df /System/Volumes/Data | awk 'NR==2{print $3}')   # 操作后
# 释放 = B-A KB（KiB 数值），df -h 的 Gi 粒度 + APFS 回收延迟会掩盖 <1G 的变化
```

### 6. 同步持久记录（必做，否则下次会话被过期记录误导）
- MEMORY.md：grep 服务名的条目（部署方案/端口/脚本路径），patch 为「已下线 + 恢复方法（clone→构建→启动命令→重建 LaunchAgent）」——恢复 recipe 写进记忆，用户改主意时秒恢复。
- SOUL.md / 常用配置记录：服务相关的 cron/端口行标注已删。
- 技能库：服务排障条目移除或标注过时（devops 失败模式表）。

## 磁盘清理前置判定（服务下线常伴随清缓存）

- **大缓存 ≠ 垃圾**：应用缓存目录若含 `pending-update.json` 或 `downloads/`+`extracted/` 结构，是分阶段安装包（如 WorkBuddy 更新包），列给用户裁决，不自动删。
- **同类副本先验运行实例**：`lsof -a -p <pid> -d cwd` 确认服务跑在哪，`lsof +D <目标目录>` 有输出=有进程占用勿删。删错运行目录 = 服务当场死亡且无法自愈。

## 🔴 检查点

| 检查点 | STOP 条件 |
|--------|----------|
| 删文件前 | 目标目录正被其他在跑服务引用（lsof +D 非空） |
| 停服务后 | 端口仍占用 / launchd 仍注册 → 不进入删文件步骤 |
| 删 cron 后 | jobs.json 验证目标仍在 → 重查 ID 再删 |

## 🚫 反例与黑名单

| 禁止 | 正确 |
|------|------|
| 先 kill 进程再删 plist | KeepAlive 下 launchd 立即重启；bootout 先行 |
| 把「仅引用该服务」的其他任务脚本一起删 | 只删服务专属；引用方保留并在报告中注明其失效部分 |
| 用 df -h 人类可读数字报释放量 | KB 级前后差（第 5 步） |
| 删完服务不同步记忆/SOUL | 第 6 步必做 |
## 验证清单

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-08-01 | 批量补充：检查点/失败模式/黑名单/验证清单/版本历史 |
