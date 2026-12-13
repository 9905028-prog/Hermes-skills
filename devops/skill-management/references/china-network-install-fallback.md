# ClawHub 中国网络环境安装方案

## 问题诊断

ClawHub 官方 CLI 在中国大陆网络环境下存在以下问题：
- `hermes skills install <skill>` 超时（120秒）
- 无法访问 GitHub 原始仓库（gh-proxy.com 有时不可用）
- ClawHub API 响应慢或不稳定

## 解决方案

### 方案 1: 检查本地已有技能

```bash
# 先检查是否已安装
ls ~/.hermes/skills/ | grep -E "skill-name"
hermes skills list | grep "skill-name"
```

### 方案 2: 手动创建技能

当 ClawHub 不可用时，根据公开内容手动创建：

```bash
# 1. 从 ClawHub 网页提取 SKILL.md 内容
curl -s "https://clawhub.ai/<owner>/<skill>" | grep -o '<article[^>]*>.*</article>' | head -c 5000

# 2. 创建技能目录
mkdir -p ~/.hermes/skills/<skill-name>

# 3. 编写 SKILL.md
cat > ~/.hermes/skills/<skill-name>/SKILL.md << 'EOF'
---
name: skill-name
description: "技能描述"
version: "1.0.0"
---

# 技能名称

## 核心理念

（从 ClawHub 页面提取的核心功能说明）

## 何时使用

| 触发词 | 操作 |
|--------|------|
| ... | ... |

## 安装验证

```bash
hermes skills list | grep "skill-name"
```
EOF
```

### 方案 3: 使用已验证的中国镜像

| 技能 | 本地版本来源 | 备注 |
|------|-------------|------|
| skill-vetter | 2026-08-07 安装 | 已验证可用 |
| self-improving-meta-skill | 2026-09-03 安装 | 基于 ClawHub 47万下载版 |
| ontology | 2026-09-05 创建 | 基于 ClawHub oswalpalash 版 |
| multi-search-engine | 2026-09-05 创建 | 基于 ClawHub gpyangyoujun 版 |

## 验证清单

- [ ] 技能目录存在: `ls ~/.hermes/skills/<skill-name>/`
- [ ] SKILL.md 文件存在且非空
- [ ] 技能已加载: `hermes skills list | grep <skill-name>`
- [ ] 核心功能可调用

## 失败模式

| 现象 | 原因 | 解决 |
|------|------|------|
| `hermes skills install` 超时 | 网络限制 | 改用手动创建方案 |
| 技能未出现在列表 | 目录结构错误 | 检查 SKILL.md 是否在根目录 |
| 功能不工作 | 内容缺失 | 补充 references/ 或 scripts/ |
