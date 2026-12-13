# Hermes 项目磁盘清理指南

> 覆盖 `~/.hermes/` 下的可清理文件：包管理器缓存、日志轮转、旧安装代、构建产物、临时缓存、备份文件。
> 顺序：先诊断后动手，大目标优先，每次删除前验证。
> **核心原则**：识别当前运行的 install/venv（从 `gateway.pid` 的 `argv[0]` 反查），永不删除。

## 清理目标与优先级（按可释放空间排序）

| 目标 | 典型大小 | 安全度 | 命令 |
|------|---------|--------|------|
| **旧安装代（installs/ 保留当前运行 1-2 个）** | **2-8 GB** | ⚠️ 需验证运行态 | `shutil.rmtree(...)` 逐个删 |
| `~/.hermes/cache/uv/` | 500 MB - 1 GB+ | ✅ 安全 | `shutil.rmtree(...)` |
| `~/.hermes/cache/pnpm/` | 500 MB - 1 GB+ | ✅ 安全 | `shutil.rmtree(...)` |
| `~/.hermes/tools/chromium-*` (旧版) | 300-400 MB | ⚠️ 确认无 browser_use 依赖 | `shutil.rmtree(...)` |
| `~/.hermes/tools/cua-driver-*` (旧版) | 150-200 MB | ⚠️ 确认 computer-use 用新版 | `shutil.rmtree(...)` |
| `~/.hermes/bin/obscura*` | ~140 MB | ✅ 无进程使用 | `os.remove(...)` |
| `~/.hermes/.cleanup-backup-*` | 50-300 MB | ✅ 旧清理产物 | `shutil.rmtree(...)` |
| `~/.hermes/.curator_backups/blobs/` | 20-50 MB | ✅ 不需要历史回滚 | `shutil.rmtree(...)` |
| 日志轮转（`.log.1`、`gateway.log.1` 等） | 10-20 MB | ✅ 安全 | 直接删除 |
| 模型缓存 JSON（`models_dev_cache.json`、`provider_models_cache.json` 等） | 5-10 MB | ✅ 可重建 | `os.remove(...)` |
| 根目录旧备份（`config.yaml.bak-*`、`.env.bak-*`、`SOUL.md.bak-*`） | <1 MB | ✅ config-snapshots/ 已有完整 | `os.remove(...)` |
| 技能备份目录（`skill_backups_*`） | <100 KB | ✅ 当前 skills/ 已有 | `shutil.rmtree(...)` |
| 非运行必需文档（`wanke_2025_annual_report.pdf` 等） | ~6 MB | ✅ 安全 | `os.remove(...)` |
| `~/.hermes/cache/python-mirror/` | 20-50 MB | ✅ 可重建 | `shutil.rmtree(...)` |
| 禁用脚本目录（`.disabled-*`） | <1 MB | ✅ 安全 | `shutil.rmtree(...)` |
| 死 venv（python 软链悬空） | 100-200 MB/个 | ⚠️ 需验证 | 先验再删 |

## 执行顺序

### 第 1 步：全量扫描（只读）

```bash
# 各目录占用
du -sh ~/.hermes/cache/uv ~/.hermes/logs ~/.hermes/installs ~/.hermes/cron 2>/dev/null | sort -hr

# 日志轮转文件
ls -lh ~/.hermes/logs/*.log.* 2>/dev/null

# Orphaned installs
ls -d ~/.hermes/.orphaned-installs-* 2>/dev/null && du -sh ~/.hermes/.orphaned-installs-*

# 禁用脚本目录
ls -d ~/.hermes/scripts/.disabled-* 2>/dev/null

# 各 install 下 environments 总占用
du -sh ~/.hermes/installs/*/environments 2>/dev/null | sort -hr
```

🔴 **macOS du 坑**：macOS 自带 BSD `du`，无 `-maxdepth` 参数（GNU 参数静默失败、无输出）。用 `du -d 1` 代替，或逐子目录循环。

### 第 2 步：清理 uv 缓存

```bash
# 备份 scan（记录大小）
du -sh ~/.hermes/cache/uv
# 直接删除（uv 缓存会自动重建，无副作用）
rm -rf ~/.hermes/cache/uv
```

### 第 3 步：清理日志轮转

```bash
# 删除 .log.1 文件（当前日志仍在滚动写入，轮转文件可安全删）
find ~/.hermes/logs -name '*.log.1' -delete
# 可选：删除 >10KB 的一次性日志（非 agent.log / gateway.log）
find ~/.hermes/logs -name '*.log' -size +10k ! -name 'agent.log' ! -name 'gateway.log' -delete
```

### 第 4 步：清理 Orphaned / 禁用目录

```bash
# Orphaned installs
rm -rf ~/.hermes/.orphaned-installs-*

# 禁用脚本目录
rm -rf ~/.hermes/scripts/.disabled-*
```

### 第 5 步：识别并清理死 venv（高风险步骤）

**必须按以下顺序验证，不可跳步：**

```bash
# 1. 列出所有 install 的 environments
ls ~/.hermes/installs/*/environments/

# 2. 对每个 environment，检查 venv/bin/python3 软链是否存活
for env in ~/.hermes/installs/*/environments/*/; do
    pylink="$env/venv/bin/python3"
    if [ -L "$pylink" ]; then
        target=$(readlink "$pylink")
        if [ -e "$target" ]; then
            echo "✓ $env python OK → $target"
        else
            echo "✗ $env python DEAD → $target（悬空）"
        fi
    else
        echo "? $env 无 python3 软链"
    fi
done
```

**规则**：只有 `python3` 软链悬空（`-e target` 为 false）的 venv 才删除。当前 gateway 跑的 venv（由 `gateway.pid` 的 `argv[0]` 指明的路径）**永远不删**。

```bash
# 3. 从 gateway.pid 取活跃 venv 路径（排除用）
ACTIVE_VENV=$(python3 -c "import json;print(json.load(open('$HOME/.hermes/gateway.pid'))['argv'][0])")
echo "活跃 venv: $ACTIVE_VENV"

# 4. 对每个死 venv（已确认 python 悬空且非活跃），安全删除
# 用 shutil.rmtree（execute_code），不要裸 rm（避免误操作）
```

## Pitfall：du 输出解析

`du -sh` 输出格式是 `SIZE<TAB>PATH`，两字段用 tab 分隔。Python 解析时：

```python
# 正确做法：split 取最后一列作为路径，第一列解析大小
output = subprocess.run(['du', '-sh', path], capture_output=True, text=True).stdout.strip()
size_str, path_str = output.split('\t', 1)  # 只分一次，路径可能有特殊字符
mb = int(float(size_str.rstrip('M').rstrip('G')) * (1024 if 'G' in size_str else 1))
```

**常见错误**：`int(size)` 直接解析含 tab 和路径的整行 → `ValueError`。

## Pitfall：不要用终端工具直接删 venv

对 venv 级别的删除操作，**必须用 `execute_code`（Python shutil.rmtree）而非 `terminal`（shell rm）**。原因：
- `execute_code` 有内核级确认，删除前可打印目标路径二次确认
- `terminal` 的 `rm -rf` 如果路径参数有误，直接执行不可逆
- 这是用户明确纪律：\"不要让我手动操作\"，但同时也要求\"所有高危操作先验证\"

## 已清理目录参考（2026-11-06 实测）

| 目录 | 清理前 | 清理后 |
|------|--------|--------|
| `~/.hermes/cache/uv/` | 576MB | 0 |
| `~/.hermes/logs/*.log.1` | 10MB | 0 |
| `~/.hermes/.orphaned-installs-*` | 295MB | 0 |
| 死 venv（2个） | 446MB | 0 |
| **合计** | **~1.3GB** | — |
