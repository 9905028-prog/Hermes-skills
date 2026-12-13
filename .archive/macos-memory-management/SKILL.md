---
name: macos-memory-management
description: "macOS 内存诊断与清理。触发：内存诊断、清理内存、内存不足"
version: "1.0.0"
author: Hermes Agent
license: MIT
tags: [macos, memory, diagnostics, apple-silicon]
related_skills: [hermes-maintenance, memory-diagnosis]
---

# macOS 内存诊断与管理

> **v1.0.0** — Apple Silicon Mac 上的内存诊断、清理与部署评估

## When to Use

- 用户反馈"系统卡"、"内存不足"
- 需要诊断内存占用情况
- 执行内存清理操作
- 评估是否可部署本地模型（如 Laya-MLX、Ollama 等）
- 查询 Apple Silicon Mac 内存管理相关知识

> **v1.0.0** — Apple Silicon Mac 上的内存诊断、清理与部署评估

## 用法

```bash
# 快速内存状态
top -l 1 -n 0 | grep PhysMem
vm_stat | head -6

# Top 进程（按内存）
ps aux -m | head -15

# 缓存目录扫描（限制深度避免超时）
du -sh ~/Library/Caches/* 2>/dev/null | sort -hr | head -10
du -sh ~/.hermes/logs ~/.hermes/cache 2>/dev/null
```

## 核心指标解读

### PhysMem 输出格式（权威指标）

```
PhysMem: 7490M used (1251M wired, 2800M compressor), 143M unused.
```

| 字段 | 含义 | 健康阈值 |
|------|------|----------|
| `used` | 已用内存 | < 总内存 80% |
| `wired` | 系统锁定（不可释放） | 正常占比 10-20% |
| `compressor` | 压缩中内存（已交换但未写盘） | < 2GB 为舒适，> 2GB 表示高压 |
| `unused` | 真正空闲 | **< 500MB = 紧张，< 200MB = 危险** |

> ⚠️ **不要只看 `unused`**：`compressor` > 2GB 表示系统已在大量压缩内存，即使 `unused` 显示几百 MB 也处于高压状态。

> ⚠️ **高压下小 RSS ≠ 轻量**：unused 极低 + swap 已用时，空闲服务会被换出/压缩（实例：node 服务 RSS 仅 4MB），RSS 读数失真。判断真实占用须结合 `vm_stat` 的 compressor 与 `sysctl vm.swapusage`，别据此宣称「某服务内存占用可忽略」。

### 内存压力判断

```bash
# 计算空闲百分比
cat << 'EOF' | python3
import subprocess, re
result = subprocess.run(['top', '-l', '1', '-n', '0'], capture_output=True, text=True)
match = re.search(r'PhysMem:\s+(\d+)M\s+used.*?(\d+)M\s+unused', result.stdout)
if match:
    used, unused = int(match.group(1)), int(match.group(2))
    total = used + unused
    pct = unused / total * 100
    print(f"空闲: {pct:.1f}% ({unused}MB / {total}MB)")
    if pct < 5:
        print("⚠️ 内存极度紧张")
    elif pct < 15:
        print("🟡 内存压力较高")
    else:
        print("✅ 内存健康")
EOF
```

## 常见大内存占用进程

| 进程 | 典型占用 | 优化方案 |
|------|---------|----------|
| Hermes Python venv | 200-300 MB | 常驻，不可省 |
| Hermes Node (×5) | ~160 MB | 常驻，不可省 |
| WorkBuddy (每实例) | 100-160 MB | **合并窗口可省 200MB+** |
| 微信 | 100-150 MB | 必要，关闭不用的会话 |
| Safari/Chrome | 50-200 MB | 关闭不用的标签页 |
| Hermes 日志累积 | 数 GB | 定期清理（见下方） |

## 清理操作

```bash
# 1. Hermes 日志清理（保留 3 天）
find ~/.hermes/logs -name "*.log.*" -mtime +3 -delete

# 2. 系统临时文件（/private/tmp 大文件先 lsof +D 确认无占用；Hermes 状态文件勿删）
rm -rf ~/Library/Caches/TemporaryItems/* 2>/dev/null

# 3. Safari 缓存
rm -rf ~/Library/Caches/com.apple.Safari/* 2>/dev/null

# 4. Hermes cache（7 天前）
find ~/.hermes/cache -type f -mtime +7 -delete 2>/dev/null

# 5. 验证效果
top -l 1 -n 0 | grep PhysMem
```

## 删除前验证与度量（大目录/非常规缓存）

- **先找运行实例，再删"同类副本"**：临时目录里的服务副本删前确认服务实际跑在哪——`lsof -a -p <pid> -d cwd` 看运行目录；`lsof +D <目标目录>` 有输出=有进程占用，勿删。
- **大缓存 ≠ 垃圾**：应用缓存目录若含 `pending-update.json` 或 `downloads/`+`extracted/` 结构，是分阶段应用安装包（删了只会让应用重下）——列出来给用户裁决，不自动删。
- **磁盘效果量化用 KB 级前后差**：`df /System/Volumes/Data | awk 'NR==2{print $3}'` 取前后值相减；`df -h /` 读的是只读系统卷（容量看 `/System/Volumes/Data`），且 Gi 粒度显示 <1Gi 的变化不可见，别用人类可读数字报释放量。
- **uv 缓存**：本机 Hermes 的 uv cache 在 `~/.hermes/cache/uv`，清理须 `UV_CACHE_DIR=$HOME/.hermes/cache/uv uv cache prune`（裸 uv 指向默认位置，prune 不到这份）。
- **"清内存"请求**：macOS 文件缓存自动回收，删文件不降 RSS/压缩器占用；报告 unused+compressor 指标，给出关应用选项（见上表，如 WorkBuddy 合窗口），不宣称"已释放内存"。

## 本地模型部署评估

| 模型 | 参数 | 峰值内存 | 8GB Mac | 16GB+ Mac |
|------|------|----------|---------|-----------|
| Laya-MLX 322M | 3.2 亿 | ~688 MB | ❌ 临界 | ✅ 舒适 |
| Laya-MLX 421M | 4.2 亿 | ~944 MB | ❌ 临界 | ✅ 舒适 |

**8GB Mac 结论**：Hermes + WorkBuddy + 微信已用 7.5GB+/8GB，剩余 < 500MB，**避免部署本地决策模型**。

## 🔴 检查点

| 阶段 | 检查点 | STOP 条件 |
|------|--------|----------|
| 诊断 | PhysMem unused < 500MB | 提示用户内存紧张 |
| 清理 | du 扫描前确认无 state.db 操作 | guard 拦截时终止 |
| 部署评估 | 总内存 < 16GB + 常用进程占用 > 70% | 避免部署本地模型 |

## 🔴 失败模式

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| du 命令超时 | exit_code=124 | macOS 是 BSD du，无 `-maxdepth`（GNU 参数会静默失败、无输出）；改用 `du -d 1` 或逐子目录循环 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 直接 `du -sh ~/Library/Caches` 递归扫描 | 用 BSD 的 `du -d 1` 或 `for d in 目录/*/; do du -sk "$d"; done` 逐子目录；勿用 GNU 的 `-maxdepth`（macOS 上静默不输出） |
| 忽略 compressor 指标只看 unused | compressor > 2GB 才是高压信号 |
| 在 Gateway 在线时执行会碰 state.db 的命令 | 用外部脚本或等 Gateway 离线 |
## 验证清单

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-08-01 | 批量补充：检查点/失败模式/黑名单/验证清单/版本历史 |
