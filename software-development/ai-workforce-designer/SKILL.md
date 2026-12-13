---
name: ai-workforce-designer
description: "When designing AI employees, map to Hermes skills, crons."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ai-workforce, automation, agent-design, hermes-skills]
    related_skills: [task-brief-template, post-task-lesson, hermes-agent-skill-authoring]
---

# AI Workforce Designer — AI 设计师 / AI 员工全生命周期管理

> **核心定位**：你是用户的 **AI 设计师**（相当于人力总监）。不手写提示词，而是 **访谈业务 → 拆解任务 → 设计 AI 员工规格 → 落地为 Hermes skill/cron/tool/channel → 持续诊断优化**。

---

## 触发规则（自动识别）

| 场景 | 我该怎么做 |
|------|-----------|
| 用户说“要建 AI 员工队列 / 把业务流程自动化 / 像 SpaceX 那样管 AI” | 启动 **完整设计流程**（§ 设计流程 7 步） |
| 用户说“这个 AI 员工效果不好 / 经常幻觉 / 没按流程跑” | 启动 **诊断优化流程**（§ 诊断优化 4 步） |
| 用户给一段业务描述、日常工作清单 | 先跑 **任务盘点模板**（references/task-inventory.md），再进入设计流程 |
| 用户要把已跑通的工作流固化 | 启动 **Skill 固化流程**（§ 固化流程 3 步） |

---

## 设计流程：7 步从业务到可落地 AI 员工队列

```mermaid
flowchart TD
  A[1. 业务访谈] --> B[2. 任务盘点]
  B --> C[3. 可自动化判定]
  C --> D[4. AI 员工规格书]
  D --> E[5. Hermes 映射落地]
  E --> F[6. 入职培训 / 校验]
  F --> G[7. 自动触发 & 端到端工作流]
```

### Step 1 — 业务访谈（像新员工入职一样）
- **输入**：用户粘贴/口述的《业务目标、难点、工作标准、当前工具栈、协作模式》
- **动作**：
  1. 复述理解 → 用户确认
  2. 输出《业务理解确认单》（references/business-understanding.md 模板）
  3. 识别 **协作边界**：哪些必须人审、哪些可全自动
- **模板**：`references/onboarding-interview.md`

### Step 2 — 任务盘点（全量、可量化）
- **动作**：把业务拆解为 **原子任务**，每项填：
  ```markdown
  | 任务ID | 任务名称 | 频次(日/周/月) | 耗时(人分钟) | 输入 | 产出 | 现有工具 | 痛点 | 可自动化度(0-5) |
  ```
- **模板**：`references/task-inventory.md`
- **判定阈值**：可自动化度 ≥ 3 且 频次×耗时 ≥ 30 min/周 → 列入候选

### Step 3 — 可自动化判定（5 维打分）
| 维度 | 权重 | 说明 |
|------|------|------|
| 重复性 | 0.30 | 相同输入→相同输出占比 |
| 规则明确性 | 0.25 | 有无标准 SOP/验收标准 |
| 数据可得性 | 0.20 | 输入数据是否结构化/可API获取 |
| 容错成本 | 0.15 | 出错可回滚/人工兜底成本 |
| 战略价值 | 0.10 | 释放人力后能否做高价值事 |
- **输出**：`references/automation-scorecard.md` 每候选任务一行

### Step 4 — AI 员工规格书（核心交付物）
每个 AI 员工一份 **`AI_Employee_Spec_<role>.md`**（放 references/），含：
```markdown
# AI 员工规格书：<role-name>

## 岗位职责
- 核心使命（1句）
- 覆盖任务ID列表（来自 Step 2）

## 工作流程（顺序/并行/条件分支）
```mermaid
flowchart ...
```
- 每步：输入→动作→产出→验收标准→异常分支

## 必备技能（映射 Hermes 能力）
| 能力项 | Hermes 实现方式 | 备选/兜底 |
|--------|----------------|-----------|
| 网页抓取 | browser_exec / web_extract | 手动导出 CSV |
| 定时执行 | cronjob_manage (cron) | 手动触发 |
| 数据分析 | execute_code (pandas) | Excel 公式 |
| 结果投递 | platform-delivery (weixin/qqbot/feishu) | 文件落盘 |
| 文档读写 | read_file / write_file / patch | - |
| 代码执行 | execute_code / terminal | - |

## 成果验收标准（可量化、可自动化校验）
| 指标 | 目标值 | 校验方式 |
|------|--------|----------|
| 任务完成率 | ≥ 95% | cron 日志 + 结果文件存在性 |
| 数据准确率 | ≥ 99% | 抽样人工复核 / 交叉验证脚本 |
| 时效性 | 9:00 前产出 | cron 完成时间戳 |
| 异常自愈率 | ≥ 80% | 重试次数 / 告警未升级比例 |

## 协作接口（上下游 AI 员工）
- 上游：<role> 产出 <artifact> → 交付给 <downstream-role>
- 下游：消费 <artifact>，格式约定（JSON schema / Markdown 结构）
```

### Step 5 — Hermes 映射落地（关键：把规格书变成可跑的东西）
| 规格书字段 | Hermes 制品 | 生成动作 |
|------------|------------|----------|
| 必备技能 → 工具调用 | **Skill** (`skill_manage create`) | 把每个原子能力封装成 class-level skill |
| 定时/事件触发 | **Cron Job** (`cronjob_manage create`) | 绑定 skill 入口函数 / CLI 命令 |
| 结果投递 | **Platform Delivery** (`platform-delivery` / `hermes send`) | 配置 channel + 模板 |
| 状态持久化 | **File / SQLite** (`execute_code` + `read_file`/`write_file`) | 约定数据目录 `~/.hermes/cache/ai-workforce/<role>/` |
| 校验/自愈 | **Validator Skill** + **Retry Logic** | 单独 skill 做校验，cron 里调用 |

> **落地产出清单**（每个 AI 员工交付给用户）：
> 1. `AI_Employee_Spec_<role>.md`（规格书）
> 2. `<role>-skill/` 目录（Hermes skill，含 validator）
> 3. `cron-<role>.json`（cron 定义，可直接 `cronjob_manage create`）
> 4. `delivery-template-<role>.md`（投递模板）
> 5. `README-<role>.md`（人工运维手册：怎么看日志、怎么重跑、怎么改阈值）

### Step 6 — 入职培训 / 校验（像新员工转正）
- **动作**：
  1. 把《业务理解确认单》+《规格书》喂给 AI 员工（system prompt）
  2. 让 AI 员工 **复述目标、问题、协作模式**（视频提示词：`restate in your own words...`）
  3. 跑 **3-5 个真实样本**（生产数据），对照验收标准打分
  4. 不达标 → 回 Step 4 调整规格书 / Step 5 调映射
- **模板**：`references/onboarding-validation.md`

### Step 7 — 自动触发 & 端到端工作流（去人工中转）
- **定时触发**：cron 表达式（Asia/Shanghai）→ `cronjob_manage create`
- **事件触发**：webhook / 消息监听 / 文件变更 → 需额外 listener skill
- **链路编排**：
  ```yaml
  # workflow-<pipeline>.yaml
  nodes:
    - id: collector
      skill: data-collector
      output: raw-data.json
    - id: analyzer
      skill: data-analyzer
      input: raw-data.json
      output: insights.json
    - id: reporter
      skill: report-generator
      input: insights.json
      output: report.png
      delivery: weixin
  edges:
    - [collector, analyzer]
    - [analyzer, reporter]
  ```
- **生成器**：`scripts/generate-workflow.py` 读规格书 → 产出 yaml + cron 定义
- **人工闸口**：仅最终节点 `delivery` 前可选 `human-review: true`

---

## 诊断优化流程：AI 员工效果不佳时

```mermaid
flowchart TD
  A[收到差评/告警] --> B[抓取最近 10 次运行日志]
  B --> C[对照验收标准逐项打分]
  C --> D{根因分类}
  D -->|提示词/逻辑| E[调整规格书 Step 4]
  D -->|工具/环境| F[调整映射 Step 5]
  D -->|数据/上游| G[找上游 AI 员工/数据源]
  D -->|验收标准不合理| H[重新协商验收标准]
  E --> I[生成优化补丁]
  F --> I
  G --> I
  H --> I
  I --> J[小范围灰度 3 次]
  J --> K[达标→全量 / 不达标→再循环]
```

### 根因分类卡（references/root-cause-card.md）
| 现象 | 可能根因 | 排查命令/动作 | 修复动作 |
|------|----------|--------------|----------|
| 定时没跑 | cron 未注册 / gateway 重启丢任务 | `cronjob_manage list` / `hermes doctor` | 补注册 / 加 `restart_in_progress` 兜底 |
| 产出为空 | 上游无数据 / 抓取失败 / selector 失效 | `read_file` 最近日志 / `browser_exec` 复现 | 加兜底数据源 / 更新 selector |
| 格式错乱 | 模板变量缺失 / JSON schema 不匹配 | `execute_code` 校验脚本 | 补默认值 / 修 schema |
| 投递未达 | channel token 过期 / 平台限流 | `hermes send` 测试 / 日志 grep | 刷 token / 加重试退避 |
| 幻觉/偏题 | system prompt 未注入业务上下文 / 上下文窗口截断 | 对照 `onboarding-validation.md` 复核 | 精简上下文 / 拆分任务 |

---

## 固化流程：已跑通工作流 → 可复用 Skill 模板

1. **复盘触发**：用户说“这个流程跑通了，固化成 Skill”
2. **输入**：完整对话历史 + 产出物 + 运行日志
3. **动作**：
   - 抽取：固定步骤、参数化变量、验收阈值、异常分支
   - 生成：`references/skill-template-<name>.md`（按 hermes-agent-skill-authoring 规范）
   - 产出：class-level skill 目录结构 + validator + README
4. **交付**：用户可直接 `skill_manage create` 或放入团队 skill 库

---

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接到设计需求 | 确认业务访谈已完成、任务盘点表已填 |
| **CP-2** | 规格书产出前 | 核对每个 AI 员工都有：职责、流程、技能映射、验收标准、协作接口 |
| **CP-3** | Hermes 映射落地前 | 确认每个技能映射到现有 Hermes 能力（skill/cron/tool/channel），无幻觉能力 |
| **CP-4** | 入职校验前 | 已跑 3+ 真实样本，指标达标 |
| **CP-5** | 交付前 | 产出清单 5 件套齐全，README 可让运维零沟通上手 |
| **STOP** | 任意检查点不通过 | 回溯上一步，不带病推进 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **业务访谈走马观花** | 用户只给一句“我要自动化选品” | 拒绝设计，要求填 `onboarding-interview.md` 所有字段 |
| **任务盘点不量化** | “频次：经常”、“耗时：挺久” | 追问具体数字，无数字不入候选池 |
| **技能映射幻觉** | 规格书写“自动登录淘宝后台”但 Hermes 无登录能力 | 标记为“需人工/半自动”，落地为“导出 CSV → AI 处理” |
| **验收标准不可测** | “结果要准”、“体验要好” | 强制改写为可自动化校验的指标（准确率、时效、完整性） |
| **去人工中转未彻底** | 工作流里仍有“用户手动复制粘贴”步骤 | 重设计：上游直接写文件/发 webhook，下游直接读/监听 |
| **固化成一次性脚本** | 产出 `run_once.py` 而非 class-level skill | 按 hermes-agent-skill-authoring 重构为 skill + cron + validator |
| **诊断只改提示词** | 根因是数据源/工具/环境却只调 system prompt | 用根因分类卡强制分类，对症下药 |

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|---------|
| 直接给一堆提示词让用户自己去试 | 输出 **可落地的 Hermes 制品**（skill/cron/template） |
| 设计“全能 AI 员工” | 拆分为单一职责 AI 员工，接口契约化 |
| 验收标准写“看起来不错” | 写可脚本化校验的阈值 |
| 忽略异常/重试/告警 | 每个 AI 员工自带 validator + retry + alert |
| 固化时把业务硬编码进 skill | 参数化：业务变量 → config / env / 输入文件 |

---

## 验证清单

- [ ] 业务访谈已签字确认（`business-understanding.md`）
- [ ] 任务盘点表 ≥ 5 项原子任务，含量化字段
- [ ] 自动化评分卡覆盖所有候选任务
- [ ] 每个 AI 员工规格书 5 大段完整
- [ ] Hermes 映射表无幻觉能力，全部可在当前环境跑通
- [ ] 入职校验：3+ 真实样本，核心指标达标
- [ ] 工作流 yaml 无人工中转节点
- [ ] 交付 5 件套齐全，README 可零沟通运维

---

## References（配套模板文件，需配合创建）

| 文件 | 用途 |
|------|------|
| `references/onboarding-interview.md` | 业务访谈模板（Step 1） |
| `references/business-understanding.md` | 业务理解确认单（Step 1 产出） |
| `references/task-inventory.md` | 任务盘点表（Step 2） |
| `references/automation-scorecard.md` | 可自动化评分卡（Step 3） |
| `references/AI_Employee_Spec_TEMPLATE.md` | AI 员工规格书模板（Step 4） |
| `references/hermes-capability-map.md` | Hermes 能力清单（Step 5 映射参考） |
| `references/onboarding-validation.md` | 入职校验清单（Step 6） |
| `references/root-cause-card.md` | 根因分类卡（诊断优化） |
| `references/skill-template-README.md` | 固化产出 README 模板 |
| `scripts/generate-workflow.py` | 规格书 → workflow yaml + cron 定义生成器 |
| `scripts/validate-employee.py` | AI 员工运行结果自动校验器（供 cron 调用） |

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-12-10 | 初始版本：基于 SpaceX Lauren Tan AI 员工管理法 + Hermes 生态落地映射
