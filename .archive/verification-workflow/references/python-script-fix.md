# Python3 vs Python 路径修复指南

## 问题描述

在某些 Windows 环境下，Hermes Agent 的 `python` 命令指向 Python 3.11，但脚本中仍使用 `python3` 导致 `command not found`。

## 诊断

```bash
which python
which python3
```

**预期结果**：
- `python` → 存在（如 `/c/Users/Administrator/.local/bin/python`）
- `python3` → 不存在

## 修复命令

```bash
# 修复单个文件
sed -i 's/python3/python/g' <file_path>

# 批量修复
find ~/.hermes -name "*.sh" -exec sed -i 's/python3/python/g' {} \;
```

## 常见受影响文件

| 文件 | 位置 |
|------|------|
| `check-lifecycle.sh` | `~/.hermes/skill-evolution/` |
| `generate-merge-suggestions.sh` | `~/.hermes/skill-evolution/` |
| 其他自定义脚本 | `~/.hermes/scripts/` |

## 预防措施

1. 编写新脚本时默认使用 `python` 而非 `python3`
2. 使用 shebang `#!/usr/bin/env python` 而非硬编码路径
3. 在脚本开头添加检查：

```bash
#!/bin/bash
if ! command -v python &> /dev/null; then
    echo "Error: python not found"
    exit 1
fi
```

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-09 | 初始版本，源自 6 月 9 日 cron 任务修复 |
