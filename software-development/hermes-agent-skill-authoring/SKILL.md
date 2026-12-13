---
name: hermes-agent-skill-authoring
description: "Author in-repo SKILL.md: frontmatter, validator, structure. Use for skill creation. Triggers: 'create skill', 'author skill', 'skill.md', 'hermes skill'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: software-development
tags: [skills, authoring, hermes-agent, conventions, skill-md]
related_skills: [writing-plans, requesting-code-review]
---

# Authoring Hermes-Agent Skills (in-repo)

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 创建前 | 确认SKILL.md格式符合规范 |
| **CHECKPOINT-2** | 提交前 | 运行validator检查 |
| **CHECKPOINT-3** | 提交前 | 确认frontmatter完整 |
| **STOP** | validator失败 | 修复格式问题 |

---

## 核心原则：Class-Level Umbrella 命名

**每个技能名必须是"类"级别的，不能是一次性任务的结果。**

| ✅ 正确（class-level） | ❌ 错误（narrow/one-shot） |
|---|---|
| `systematic-debugging` | `fix-api-403-error` |
| `tool-installation` | `install-skillclaw-v0.4` |
| `effective-communication` | `reply-format-preference` |
| `git-workflow` | `merge-pr-123-fix` |

**判断标准：** 如果技能名只能在今天的任务场景中理解，它就太窄了。名字应该在 6 个月后依然能让人一眼看出适用范围。

## 支持文件结构：references/templates/scripts

每个 class-level skill 可以有三种支持文件，放在子目录中：

```
skills/<category>/<skill-name>/
├── SKILL.md                   ← 主文件（含检查点/失败模式/黑名单/验证清单/版本历史）
├── references/<topic>.md      ← 会话细节、API文档摘录、错误日志、领域知识
├── templates/<name>.<ext>     ← 可复制的模板（boilerplate、scaffolding）
└── scripts/<name>.<ext>       ← 可重跑的验证/生成脚本
```

**使用规则：**
- `references/` — 存放该技能相关的深度知识：会话中发现的错误日志、领域笔记、API 文档摘录
- `templates/` — 需要用户"复制并修改"的起始文件：配置模板、示例结构
- `scripts/` — Agent 可以直接调用而非手动输入的确定性脚本：验证器、夹具生成器
- 主 `SKILL.md` 需要有一行简介指向新添加的支持文件

**创建方式：** `skill_manage(action='write_file', name='<skill>', file_path='references/<topic>.md', file_content='...')`

## 从会话中提炼技能：信号识别

每次会话结束后，主动审视是否存在以下信号。任一信号触发就应采取行动：

| 信号 | 说明 | 行动 |
|------|------|------|
| **用户纠正了风格/格式/语气** | "不要这样写"、"你太啰嗦了"、"直接给答案" | 更新涉及该工作流类的 skill |
| **用户纠正了工作流/步骤顺序** | 用户指出更有效的方法 | 以 pitfall 或显式步骤编码到对应 skill |
| **非平凡技术/修复/变通方案出现** | 解决了一个需要 5+ 步或跨多个工具的复杂问题 | 捕获为 skill（窄的放 references/，宽的放 SKILL.md）|
| **已加载的 skill 有误/过时/缺步骤** | 使用 skill 时发现它不对 | 立即 patch |

**优先级顺序：**
1. 先更新当前会话中已加载的 skill（该 skill 正在"靶区"）
2. 再更新已有的 class-level umbrella（skills_list 中找到最接近的）
3. 在已有 umbrella 下添加支持文件（references/templates/scripts）
4. 最后才考虑创建新 class-level umbrella

**不应当捕获的（会变成自约束）：**
- 环境依赖的失败（缺二进制、命令找不到、未配置凭据）— 捕获的是修复步骤，不是"这个工具不行"
- 工具/功能的负面断言（"浏览器工具不能用"）— 会变成后续数月的自我拒绝
- 会话内自动恢复的瞬时错误 — 如果重试成功，教训是重试模式而非原始失败
- 一次性任务叙述（"分析今天市场"）— 不是工作类

## 两种SKILL.md位置

| 位置 | 说明 | 创建方式 |
|------|------|---------|
| **User-local** | `~/.hermes/skills/<category>/<name>/SKILL.md` | `skill_manage(action='create')` |
| **In-repo** | `/home/bb/hermes-agent/skills/<category>/<name>/SKILL.md` | `write_file` + `git add` |

> ⚠️ `skill_manage(action='create')` 不针对in-repo树。

---

## 必需Frontmatter

来源：`tools/skill_manager_tool.py::_validate_frontmatter`

### 硬要求

- 以 `---` 开头（无前置空行）
- 以 `\n---\n` 结尾（before body）
- 解析为YAML mapping
- `name` 字段存在
- `description` 字段存在，≤1024 chars
- body非空

### 推荐格式

```yaml
---
name: my-skill-name               # lowercase, hyphens, ≤64 chars
description: Use when <trigger>. <one-line behavior>.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [short, descriptive, tags]
    related_skills: [other-skill, another-skill]
---
```

---

## 大小限制

| 字段 | 限制 | 说明 |
|------|------|------|
| Description | ≤1024 chars | 强制执行 |
| Name | ≤64 chars | 强制执行 |

---

## 验证

### 运行validator

```bash
python tools/skill_manager_tool.py validate skills/<category>/<name>/SKILL.md
```

### 常见错误

| 错误 | 原因 | 修复 |
|------|------|------|
| "Missing name" | name字段缺失 | 添加name |
| "Description too long" | >1024 chars | 缩短description |
| "Invalid YAML" | YAML格式错误 | 检查YAML语法 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **frontmatter格式错误** | validator失败 | 检查YAML格式 |
| **description过长** | >1024 chars | 缩短description |
| **description超60字符（技能索引）** | skill_manage create 报 "must fit the 60-char skill index (one sentence, trigger first)" | 写 description 时控制 ≤60 字符、单句、触发词优先、结尾不带句号 |
| **skill_view 引用不存在技能名** | 报 "Skill 'xxx' not found" | 先 skills_list 确认名称（注意拼写，如 hermes vs hermione）再引用 |
| **patch Escape-drift** | 报 "Escape-drift detected: old_string/new_string contain literal '\"' sequence" | 用 read_file 读原始字节确认，转义序列与文件实际内容一致后再构造 old_string |
| **name格式错误** | 含大写字母/下划线 | 使用lowercase+hyphens |
| **缺少必需字段** | validator失败 | 添加缺失字段 |
| **write_file路径穿越（Windows）** | 路径变成`C:\c\Users\...` | 用`os.path.expanduser`或终端heredoc |
| **终端heredoc复杂内容失败** | Python heredoc解析错误 | 先写文件再执行 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不运行validator** | 可能提交无效skill | 先验证 |
| **description过长** | validator失败 | 控制在1024 chars内 |
| **description超60字符** | skill_manage create 被拒 | 控制在60字符内、单句、触发词优先 |
| **name格式错误** | validator失败 | 使用lowercase+hyphens |

---

## 验证清单

- [ ] frontmatter格式正确
- [ ] description ≤1024 chars
- [ ] name格式正确（lowercase+hyphens）
- [ ] validator通过

---

## 参考资源

- `references/skill-frontmatter-schema.md` — Frontmatter Schema
- `references/skill-validator-guide.md` — Validator指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.1.0 | 2026-11-08 | 影子复盘：补3条真实失败模式（60字符技能索引/skill_view not found/patch Escape-drift）+1条黑名单 |
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
