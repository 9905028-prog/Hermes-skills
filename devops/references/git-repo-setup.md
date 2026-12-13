# Git 仓库配置与管理（Hermes Agent）

> 针对 Hermes Agent 环境的 Git 配置最佳实践

## 现有仓库结构

| 仓库 | 路径 | 远程 | 状态 |
|------|------|------|------|
| Hermes Agent | `~/.hermes/hermes-agent` | gh-proxy.com 镜像 | ✓ 可同步 |
| Camofox Browser | `~/workspace/camofox-browser` | gh-proxy.com 镜像 | ✓ Clean |
| Hermes 配置 | `~/workspace` | 无远程 | 本地备份 |

## 初始化新仓库

```bash
# 1. 初始化
cd ~/workspace
git init
git config user.name "zhangqing"
git config user.email "your@email.com"

# 2. 创建 .gitignore
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
venv/
.env

# Node
node_modules/

# IDE
.vscode/
.idea/

# macOS
.DS_Store

# Logs
*.log
logs/
EOF

# 3. 提交
git add .gitignore
git commit -m "chore: 初始化配置仓库"
```

## 关键约束

**文件路径限制：** Git 只能追踪仓库目录内的文件。如需版本控制 `~/.hermes/SOUL.md` 等配置文件，有两种方案：

| 方案 | 操作 | 适用场景 |
|------|------|---------|
| 符号链接 | `ln -s ~/workspace/config/SOUL.md ~/.hermes/SOUL.md` | 保持单点编辑 |
| 复制备份 | 将文件复制到 workspace 子目录 | 仅备份，不共享编辑 |

本次会话采用方案2，创建了 `~/workspace/hermes-config/` 目录存放配置副本。

## 网络验证

```bash
# 测试 gh-proxy.com 连通性
curl -sI --connect-timeout 5 https://gh-proxy.com | grep HTTP
# 预期: HTTP/2 200

# 测试仓库同步
git -C ~/.hermes/hermes-agent fetch --dry-run
git -C ~/workspace/camofox-browser fetch --dry-run
```

**实测结果：**
- gh-proxy.com: 91ms 延迟，HTTP 200 ✓
- hermes-agent: fetch 成功，有新版本可用
- camofox-browser: fetch 成功，状态 clean

## 常见陷阱

| 问题 | 原因 | 解决 |
|------|------|------|
| `git add ~/.hermes/file.md` 失败 | 文件在仓库外 | 用符号链接或复制到仓库内 |
| fetch 超时 | 网络问题 | 测试 gh-proxy.com 连通性 |
| commit 被拒绝 | 未配置 user.email | `git config --global user.email "..."` |

## 版本控制策略

**不建议：**
- 为临时/一次性仓库投入过多维护成本
- 版本控制频繁变动的运行时配置（如日志）

**建议：**
- 仅版本控制有长期价值的配置文件
- 定期清理未跟踪文件（`git status --short` 审查）
- 关键配置变更附带说明（commit message 记录变更原因）

---

*最后更新: 2026-09-06*
