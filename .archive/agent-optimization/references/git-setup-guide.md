# Git 仓库配置指南

> 2026-09-06 实践记录

## 当前 Git 仓库状态

| 仓库 | 路径 | 状态 |
|------|------|------|
| Hermes Agent | `~/.hermes/hermes-agent` | ✓ Clean (origin: gh-proxy.com) |
| Camofox Browser | `~/workspace/camofox-browser` | ✓ Clean |
| Workspace | `~/workspace` | ✓ 已初始化 (2026-09-06) |

## 新初始化仓库配置

### 1. 初始化与基础配置
```bash
cd ~/workspace
git init
git config user.name "zhangqing"
git config user.email "zhangqing@example.com"
```

### 2. .gitignore 模板
```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
.venv/

# Node
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# IDE
.vscode/
.idea/
*.swp
*.swo

# macOS
.DS_Store
Thumbs.db

# Hermes
.hermes/
!logs/

# Logs
*.log
logs/

# Cache
.cache/
.pytest_cache/
.ruff_cache/

# Environment
.env
.env.local
```

### 3. 首次提交
```bash
git add .gitignore
git add <files>
git commit -m "chore: 初始化仓库"
```

## Hermes Agent 配置备份策略

建议将以下配置纳入版本控制：

| 文件 | 说明 | 路径 |
|------|------|------|
| SOUL.md | 人格定义 | `~/.hermes/SOUL.md` |
| QUICKREF.md | 配置速查表 | `~/.hermes/QUICKREF.md` |
| SKILL_INDEX.md | 技能索引 | `~/.hermes/skills/HERMES_SKILL_INDEX.md` |
| config.yaml | 主配置 | `~/.hermes/config.yaml` |
| .env | API密钥 | `~/.hermes/.env` (不要提交) |

**注意**: `.env` 文件包含敏感密钥，必须添加到 `.gitignore`。

## 常用 Git 命令

```bash
# 查看状态
git status --short

# 查看日志
git log --oneline -10

# 查看变更
git diff --cached

# 添加文件
git add <file>

# 提交
git commit -m "message"

# 推送（需配置远程仓库）
git push origin main
```
