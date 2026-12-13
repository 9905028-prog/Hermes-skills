# macOS pip 全局安装 + doctor 误报 Venv entry point not found 修复

## 背景

Hermes 通过 `pip install -e` 安装到 WorkBuddy 或系统 Python（非 venv 环境）。`hermes doctor` 检查 `PROJECT_ROOT/venv/bin/hermes` 是否存在，找不到时报告：

```
⚠ Venv entry point not found
  (hermes not in venv/bin/ or .venv/bin/ — reinstall with pip install -e '.[all]')
```

**这不是误报**——doctor 的检查逻辑期望 venv 存在，但实际 hermes 工作正常（通过 WorkBuddy Python PATH）。

## 诊断流程

```bash
# 1. 确认安装方式
which hermes
# → /Users/zhangqing/.workbuddy/binaries/python/versions/3.13.12/bin/hermes

# 2. 确认没有 venv 目录
ls ~/.hermes/hermes-app/hermes-agent-*/venv 2>/dev/null || echo "no venv"

# 3. 确认 hermes 可导入
python3 -c "import hermes_cli; print(hermes_cli.__file__)"

# 4. 确认 pip show
~/.workbuddy/binaries/python/versions/3.13.12/bin/python3 -m pip show hermes-agent
# → Editable project location: /Users/.../hermes-agent-xxx
```

## 修复步骤

```bash
# Step 1: 进入 Hermes 源码目录
cd ~/.hermes/hermes-app/hermes-agent-2026.8.31

# Step 2: 创建 venv（使用 WorkBuddy Python 以保证一致）
~/.workbuddy/binaries/python/versions/3.13.12/bin/python3 -m venv venv

# Step 3: 激活 venv 并重新安装（国内镜像）
source venv/bin/activate
pip install -e '.[all]'

# Step 4: 验证入口点
ls venv/bin/hermes

# Step 5: 运行 doctor --fix（自动创建 ~/.local/bin/hermes 符号链接）
hermes doctor --fix
```

## 验证

```bash
# 确认 venv 入口存在
ls -la ~/.hermes/hermes-app/hermes-agent-2026.8.31/venv/bin/hermes

# 确认符号链接已创建
ls -la ~/.local/bin/hermes
# → symlink to venv/bin/hermes

# 运行 doctor
hermes doctor
# → Command Installation: ✓ Venv entry point exists
# → ✓ ~/.local/bin/hermes → correct target
```

## 为什么这样做

| 方案 | 优点 | 缺点 |
|------|------|------|
| **创建 venv + pip install -e** | doctor 检查通过，PATH 兼容 | 占用 ~200MB 磁盘 |
| **忽略警告** | 零变更 | doctor 持续报 ⚠，可能误导 |
| **改用 Homebrew 安装** | 原生管理 | 需要重新安装 Hermes |

**推荐**：创建 venv 方案，因为 doctor 检查已通过，且不影响现有工作流。

## 相关文件

- `hermes_cli/doctor.py` 第 2203-2262 行：venv 入口点检查逻辑
- `references/2026-09-01-v0.21-migration.md`：v0.21 升级迁移实战
