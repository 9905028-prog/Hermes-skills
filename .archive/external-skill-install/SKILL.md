---
name: external-skill-install
description: "Use when installing multi-file external skills."
version: 1.0.0
author: Hermes Agent
license: MIT
category: devops
tags: [skill, install, external, security-scan, github]
related_skills: [skill-management, skill-vetter, hermes-upgrade-mirror]
---

# External Multi-File Skill Install

安装带子目录（scripts/agents/eval-viewer 等）的外部技能仓库到 `~/.hermes/skills/`。单文件 SKILL.md 用 CDN 方案即可，只有多文件技能需要本流程——缺了 scripts 和子代理目录，技能的评测/工作流环节就是残缺的。

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 复制进库前 | 红旗扫描在临时目录完成；发现向外部域 POST 数据 = HIGH → 走 skill-vetter clarify 确认后才可安装 |
| **CP-2** | 安装完成后 | 三层检验全过 + 依赖缺失项已在报告中如实标注 |
| **STOP** | 依赖 CLI 缺失 | 不阻断安装，标注哪些环节不可用，其余照常交付 |

## 流程

### 1. 国内镜像浅克隆

```bash
git clone --depth 1 https://gh-proxy.com/https://github.com/<owner>/<repo> ~/workspace/<repo>-tmp
```

gh-proxy 挂死切 ghfast/ghproxy 备用（见 hermes-upgrade-mirror）。临时目录放 workspace，装完必删。

### 2. 定位技能在仓库内的真实路径

技能目录未必在仓库顶层（anthropics/skills 的技能在 `skills/<name>/`）。直接找会报 No such file，先全仓定位：

```bash
find <tmp> -type d -iname "*<skill-name>"
```

### 3. 装前红旗扫描（在临时目录做）

装后再 grep 会被 200+ 技能淹没信号，必须在复制前扫：

```bash
cd <tmp>/<repo-internal-path>
grep -rniE "requests\.|urllib|socket\.|subprocess|os\.system|curl |wget " --include="*.py" .
grep -rniE "base64|api[_-]?key|token|password" --include="*.py" . | grep -viE "import|def |#"
grep -rnoE "https?://[a-zA-Z0-9./-]+" --include="*.py" . | sort -u
grep -rniE "fetch\(|innerHTML|eval\(|document\.cookie" --include="*.html" .
```

判读基线：subprocess 仅调本地 CLI、base64 只为本地图片生成 data URI、fetch 只连 localhost 自身 API、外链只有字体 CDN → 均可放行。向外部域 POST 数据 → HIGH 风险，按 skill-vetter 走 clarify 让用户 OK 后才装。

### 4. 全目录复制安装

装到 `~/.hermes/skills/` 顶层（与 ima 等并列），逐文件核对：

```bash
cp -R <tmp>/<repo-internal-path>/. ~/.hermes/skills/<skill-name>/
find ~/.hermes/skills/<skill-name> -type f | sort
```

### 5. 三层检验

```bash
# 1) 全部 Python 脚本语法
python3 -m py_compile $(find ~/.hermes/skills/<skill-name> -name "*.py")
# 2) 技能自带验证器 dogfooding（按它的 usage 传参，如 quick_validate 传技能目录）
python3 ~/.hermes/skills/<skill-name>/scripts/quick_validate.py ~/.hermes/skills/<skill-name>
# 3) 依赖盘点：逐 import 验证外部库 + CLI 是否存在
which claude   # 对照实验类技能的典型 CLI 依赖
```

### 6. 收尾

```bash
rm -rf ~/workspace/<repo>-tmp
grep -m1 '^name:' ~/.hermes/skills/<skill-name>/SKILL.md   # 确认 name 字段，Hermes 可识别
```

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| 技能不在仓库顶层 | `find <tmp>/<name>` 报 No such file | 全仓 `find -type d -iname` 定位真实路径 |
| 红旗扫描误报/漏报 | subprocess/base64 命中 | 按判读基线逐条读上下文再定性，不凭命中即判死 |
| 依赖 CLI 缺失 | `which <cli>` 无输出 | 标注"X 环节因缺 Y 不可用"，其余环节照常交付，不整体判"装不了" |
| 自带验证器参数用错 | Usage 提示 | 按脚本 usage 传参（多要求传技能目录本身），别凭猜 |
| 只拷了 SKILL.md | find 核对文件数与源不一致 | 评测流程依赖 scripts/ 与子代理目录约定，必须全目录 cp -R |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 只下载 SKILL.md 单文件 | 多文件技能必须全目录安装 |
| 装完才扫安全问题 | 红旗扫描在临时目录、复制前完成 |
| 依赖缺失就判安装失败 | 如实标注不可用环节，其余交付 |
| 临时克隆目录留在 workspace | 装完立即 rm -rf |
| 空 __init__.py 误判为文件损坏 | 0 字节 __init__.py 是正常的包标记 |

## 验证清单

- [ ] 全目录文件数与源仓库一致
- [ ] py_compile 全过
- [ ] 自带验证器通过（或已说明原因）
- [ ] 依赖盘点完成，缺失项已标注
- [ ] 临时目录已删除
- [ ] SKILL.md name 字段确认，Hermes skills_list 可见

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-09-17 | 初始版本：多文件技能全目录安装流程（克隆→定位→装前红旗扫描→复制→三层检验→依赖盘点） |
