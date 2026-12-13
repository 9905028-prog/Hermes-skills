---
name: agent-optimization
description: Hermes Agent配置优化与Git备份工作流
version: "1.0.0"
category: devops
tags: [optimization, soul, git, config]
---

# Agent 优化工作流

> 系统化优化 Hermes Agent 配置、人格定义和技能索引的标准流程。

## 触发场景

- 用户要求阅读文档并提出优化方案
- 需要初始化 Git 仓库管理配置
- 整合 IMA 知识库内容
- 配置 Skill 自进化机制

## 标准优化清单

### Phase 1: 配置检查
```bash
hermes config get skills.creation_nudge_interval
hermes config get dashboard.show_token_analytics
hermes config get moa.scenario_routing.complex_scenarios
```

### Phase 2: SOUL.md 定义
创建 `~/.hermes/SOUL.md`，定义：
- 思考模式（先验证后回答、先计划后执行）
- 自我约束（不确定时说明、发现冲突请求裁决）
- 输出纪律（结论先行、代码为主）
- 用户画像（偏好、风格、工作习惯）
- 常用配置记录

### Phase 3: 知识库整合
- 确认 IMA 知识库存在
- 将重要文档导入笔记系统
- 验证内容可检索

### Phase 4: 技能索引
创建 `~/.hermes/skills/HERMES_SKILL_INDEX.md`：
- 列出所有已安装技能
- 标注触发词和使用场景
- 区分已启用/已禁用

### Phase 5: 配置速查
创建 `~/.hermes/QUICKREF.md`：
- 常用命令速查
- 模型配置说明
- IMA API 使用方法

### Phase 6: Git 备份
```bash
cd ~/workspace
git init
git config user.name "zhangqing"
git config user.email "zhangqing@example.com"
git add .
git commit -m "chore: 初始化配置仓库"
```

## 验证命令

```bash
# 验证所有配置项
hermes config get skills.creation_nudge_interval  # 应返回 10
hermes config get dashboard.show_token_analytics  # 应返回 true
hermes config get moa.scenario_routing.complex_scenarios | grep -c pattern  # 应返回 9

# 验证辅助模型
hermes config get auxiliary.approval.model  # sensenova-6.8-flash-lite
hermes config get auxiliary.mcp.model  # agnes-2.5-flash
hermes config get auxiliary.title_generation.model  # sensenova-6.8-flash-lite

# 验证文件
ls -la ~/.hermes/SOUL.md
ls -la ~/.hermes/skills/HERMES_SKILL_INDEX.md
ls -la ~/.hermes/QUICKREF.md
```

## 失败模式

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| IMA API 调用失败 | 返回非 200 | 检查 .env 配置，重试 |
| git init 失败 | Permission denied | 检查目录权限 |
| 配置修改无效果 | hermes config get 返回旧值 | 重启 Gateway 生效 |

## 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 直接修改 config.yaml 不验证 | 使用 hermes config set 命令 |
| 不备份直接删除文件 | 先备份再操作 |
| 提交 .env 到 Git | .env 必须加入 .gitignore |

## 参考资源

- `references/validation-method.md` - IMA 内容验证方法
- `references/note-creation.md` - 笔记创建实践
- `references/git-setup-guide.md` - Git 仓库配置指南

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-09-06 | 初始版本：完整优化工作流 |