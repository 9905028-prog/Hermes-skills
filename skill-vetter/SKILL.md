---
name: skill-vetter
description: "Use when: skill-vetter, 安全扫描, 技能审查, 红队检查. Scans SKILL.md for high/medium/low red flags, generates security reports with risk levels."
---

# Skill Vetter（技能安全检查）

> **v1.0.0 — 2026-08-02** — 扫描 SKILL.md 中的安全风险，按 HIGH/MEDIUM/LOW/SAFE 分级。启发自 ClawHub Skill Vetter（26.7万下载）和 SkillScan（18万下载）。

---

## 核心理念

**技能安装前先扫描，风险早知道。**

```
┌─────────────────────────────────────────────────────┐
│              Skill Vetter 扫描流程                     │
├─────────────────────────────────────────────────────┤
│                                                      │
│  输入: SKILL.md ──► 红旗规则匹配 ──► 风险评级        │
│                          │                          │
│  🔴 HIGH: 破坏性操作/供应链风险/代码混淆              │
│  🟡 MEDIUM: 提权/安全降级/配置修改                    │
│  🟢 LOW: 外部依赖/网络请求/资源消耗                   │
│  ✅ SAFE: 无可检测风险                               │
│                          │                          │
│                          ▼                          │
│  输出: 安全报告（JSON）+ 工具权限清单                  │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| **扫描前** | 确认技能路径存在 | 路径不存在 → 提示用户 |
| **扫描后** | 检查 HIGH 风险项 | 有 HIGH 风险 → **必须用户输入 OK 确认后才能放行** |
| **批量扫描** | 生成汇总报告 | 对比上次扫描结果，标出新出现的风险 |
| **安装前** | 扫描新技能 | HIGH 风险 → 阻止安装，用 `clarify` 工具询问用户确认 |
| **执行前** | 含 RF001/RF006 的删除操作 | **必须用户输入 OK 确认后才能执行** |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| SKILL.md 不存在 | FileNotFoundError | 跳过，标记为 "MISSING" |
| 技能目录在 category 子目录下 | scan_single 找不到 | 用 os.walk 递归搜索 |
| 规则误报（false positive） | 用户说"这是安全的" | 在规则中加白名单例外 |
| 大量技能扫描超时 | 扫描超过 30 秒 | 分批扫描，每批 50 个 |
| 报告文件过大 | JSON 超过 5MB | 只保存摘要，详情按需查询 |

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 扫描后直接放行 HIGH 风险技能 | 用 `clarify` 工具询问用户，用户输入 OK 后才放行 |
| 只检查表面字符串 | 检查代码块中的实际命令（README 中的示例不算） |
| 忽视用户自定义规则 | 允许用户添加/删除自己的红旗规则 |
| 报告不保存 | 每次扫描自动保存 JSON 报告到 `~/.hermes/skill-vetter/` |
| 跳过 RF001/RF006 的确认直接执行删除操作 | 执行前必须用 `clarify` 获取用户 OK |

---

## 红旗规则（25条）

### 🔴 HIGH（6条）— 立即阻止

| ID | 规则 | 风险 |
|----|------|------|
| RF001 | 系统目录 `rm -rf` | 破坏性文件删除 |
| RF002 | `curl \| bash` pipe-to-shell | 供应链攻击 |
| RF003 | `chmod 777` | 权限完全开放 |
| RF004 | Base64 解码后执行 | 代码混淆/恶意行为 |
| RF005 | `taskkill /F` 强制杀进程 | 系统服务中断 |
| RF006 | Windows 系统目录删除 | 破坏性操作 |

### 🟡 MEDIUM（9条）— 需审查

| ID | 规则 | 风险 |
|----|------|------|
| RF010 | `sudo` 提权 | 权限提升 |
| RF011 | `runas` 其他用户 | 权限提升 |
| RF012 | `--no-check-certificate` | SSL 降级/中间人攻击 |
| RF013 | `eval` 动态执行 | 代码注入 |
| RF014 | `exec` 动态执行 | 代码注入 |
| RF015 | 写密钥/令牌文件 | 敏感信息泄露 |
| RF016 | 修改 Hermes 配置 | 配置篡改 |
| RF017 | pip 绕过依赖检查 | 环境破坏 |
| RF018 | npm 全局安装 | 依赖污染 |

### 🟢 LOW（10条）— 需注意

| ID | 规则 | 风险 |
|----|------|------|
| RF020 | `git clone` | 外部代码依赖 |
| RF021 | `curl -o` | 外部文件下载 |
| RF022 | `wget` | 外部文件下载 |
| RF023 | 网络请求工具 | 数据外传可能 |
| RF024 | `delegate_task` | 额外 token 消耗 |
| RF025 | 超长 timeout 命令 | 资源占用 |

---

## 工作流

### 1. 扫描单个技能

```bash
python ~/AppData/Local/hermes/skills/skill-vetter/scripts/skill_vetter.py scan self-improving-meta-skill
```

### 2. 批量扫描所有技能

```bash
python ~/AppData/Local/hermes/skills/skill-vetter/scripts/skill_vetter.py scan-all
```

### 3. 生成完整安全报告

```bash
python ~/AppData/Local/hermes/skills/skill-vetter/scripts/skill_vetter.py report
# 报告保存到 ~/.hermes/skill-vetter/security-report-*.json
```

### 4. 安装新技能前的安全检查流程（强制）

```bash
# 1. 先扫描
python ~/AppData/Local/hermes/skills/skill-vetter/scripts/skill_vetter.py scan <new-skill-name>

# 2. 如有 HIGH 风险 → 必须用 clarify 工具让用户确认
#    使用 clarify(question="技能 'xxx' 包含 🔴 HIGH 风险操作：... 输入 OK 确认执行", choices=["OK", "取消"])
#    用户输入 OK → 放行 | 取消 → 阻止
```

### 5. 执行删除操作时的强制确认流程

当需要执行包含 RF001（rm -rf 系统目录）或 RF006（Windows 系统目录删除）的操作时，**必须**先执行确认流程：

```bash
# 1. 用 skill-vetter 扫描待执行的技能
python ~/AppData/Local/hermes/skills/skill-vetter/scripts/skill_vetter.py confirm <skill-name>

# 2. 如果有删除风险，用 clarify 工具询问用户
# clarify(question="... 包含 🔴 删除文件操作，可能造成数据丢失。确认继续？输入 OK", choices=["OK", "取消"])

# 3. 用户输入 OK → 执行 | 取消 → 不执行
```

> **⚠️ 硬性规定**：任何涉及 RF001（rm -rf 系统目录）或 RF006（Windows 系统目录删除）的技能或命令，执行前必须用 `clarify` 工具获取用户 OK 确认，不得跳过。

---

## 验证清单

- [ ] `scripts/skill_vetter.py` 可执行
- [ ] `scan-all` 能扫描所有 190+ 技能
- [ ] `scan <name>` 能扫描单个技能
- [ ] HIGH 规则能正确匹配破坏性命令
- [ ] MEDIUM 规则能正确匹配提权/安全降级操作
- [ ] LOW 规则能正确匹配外部依赖
- [ ] 报告能保存到指定目录
- [ ] 扫描 190 个技能不超过 30 秒

---

## 触发词

skill-vetter | 安全扫描 | 技能审查 | 红队检查 | 安全审计 | 技能安全检查 | 红旗规则 | 风险扫描

---

## 参考资源

- ClawHub Skill Vetter: 26.7万下载，评分4.8/5.0
- ClawHub SkillScan: 18万下载，技能安全的基础设施
- 文章: "技能安全正在成为 Agent 生态的基础设施"

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-08-02 | 初始版本：25条红旗规则（6 HIGH / 9 MEDIUM / 10 LOW），批量扫描，安全报告 |