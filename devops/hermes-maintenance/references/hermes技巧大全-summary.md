# Hermes技巧大全 — 精华摘要与配置差距分析

> 来源：用户提供的《Hermes技巧大全.md》（1046行，33KB）
> 整理时间：2026-09-06
> 用途：快速定位文档中的关键功能，对照当前配置识别优化机会

---

## 一、文档结构速览

| 章节 | 内容 |
|------|------|
| 第一章 | Hermes 介绍（五大特性、核心架构） |
| 第二章 | 安装部署（一键/手动/Docker） |
| 第三章 | 新手上路（10件事：Camoufox/SOUL/auxiliary/记忆/Web搜索/Hooks/Docker/多Agent/备份/Skill沉淀） |
| 第四章 | 进阶技巧（Profile多分身/Skill进化/子Agent并发/Cron+混合架构/效率成本/生态导航） |
| 第五章 | 技能系统全景（95技能×19类，含组合建议） |
| 第六章 | 记忆系统详解（四层架构、分界原则、配置） |
| 第七章 | 常用命令速查表（聊天/配置/技能/网关/定时/维护/斜杠命令） |
| 第八章 | config.yaml 配置详解（模型/Agent行为/终端/压缩/安全/显示/语音/浏览器） |
| 第九章 | 消息网关配置（平台支持表、安全配置、会话重置策略） |
| 第十章 | MCP 集成 |
| 第十一章 | 实战场景（内容工厂/全栈助手/巡检报表/多入口） |
| 第十二章 | 常见问题 |
| 附录 | 资源链接 |

---

## 二、当前配置差距对照

| 文档功能 | 当前状态 | 差距 | 优先级 |
|---------|---------|------|--------|
| **SOUL.md 人格定制** | 默认通用助手，无定制 | 🔴 大 | 高 |
| **Skill 自动进化** | `creation_nudge_interval` 未配置 | 🔴 大 | 高 |
| **Profile 多分身** | 仅用 default | 🟡 中 | 中 |
| **第七章命令速查** | 无个人知识库 | 🟡 中 | 中 |
| **Token 消耗监控** | 未启用 tokscale/dashboard | 🟡 中 | 中 |
| **智能模型路由** | scenario_routing 不完整（仅3条） | 🟡 中 | 中 |
| **辅助模型配置** | vision/compression 已配，approval/title/session_search 用 auto | 🟡 中 | 中 |
| **Camoufox 反爬** | 已配置 | ✅ 已配 | — |
| **三层记忆** | 已启用（holographic） | ✅ 已配 | — |
| **多 Agent 并发** | delegation 已配置 | ✅ 已配 | — |
| **压缩配置** | threshold=75%, protect_last=50 | ✅ 已配 | — |

---

## 三、关键配置建议（来自文档）

### 3.1 SOUL.md 模板（推荐）

```markdown
---
name: 严谨架构师
version: 2.0
---

# 🧠 思考模式
- **先验证后回答**：不确定的 API/配置/路径，先查工具确认
- **先计划后执行**：3步以上任务，先列方案标风险
- **交付即验证**：做完主动给"怎么检查是否生效"

# 🛡️ 自我约束
- 不确定时直接说"我不确定"
- 发现记忆/技能冲突，主动指出请求裁决
- 任务失败时分析原因并沉淀为 Skill

# 🗣️ 输出纪律
- 结论先行，代码/命令为主，少废话
- 高危操作必须预警
```

### 3.2 Skill 自动进化配置

```yaml
# config.yaml
agent:
  creation_nudge_interval: 10  # 每10次工具调用后检查是否需要沉淀skill
  # 0 = 彻底关掉；5 = 更积极；30 = 更保守
```

### 3.3 智能模型路由扩展

```yaml
moa:
  scenario_routing:
    complex_scenarios:
      - pattern: 代码审查|code review|CR
        preset: complex
      - pattern: 架构设计|architecture|系统设计
        preset: complex
      - pattern: 技术方案对比|方案对比|trade-off
        preset: complex
      # 建议新增：
      - pattern: 日常问答|简单问题|help
        preset: daily
      - pattern: 数据分析|统计|计算
        preset: complex
      - pattern: 写作|文案|创作
        preset: daily
```

### 3.4 Token 优化

```yaml
# 启用 dashboard 看板
dashboard:
  show_token_analytics: true

# 安装 tokscale（可选）
# pip install tok_scale
# tokscale --hermes
```

---

## 四、命令速查（高频）

```bash
# 基础
hermes                      # 交互式对话
hermes -q "问题"            # 单次查询
hermes -c                   # 继续上次会话
hermes doctor               # 健康检查
hermes setup                # 配置向导

# 配置
hermes config show          # 查看当前配置
hermes config edit          # 编辑 config.yaml
hermes model                # 切换模型

# 技能
hermes skills list          # 已安装技能
hermes skills browse        # 浏览市场
hermes skills install ID    # 安装技能

# 网关
hermes gateway start        # 启动后台服务
hermes gateway status       # 查看状态
hermes gateway stop         # 停止

# 定时任务
hermes cron list            # 列出任务
hermes cron create "30m"    # 每30分钟
hermes cron run ID          # 立即触发

# 会话内斜杠命令
/new                        # 新会话
/model [提供商:模型]        # 切换模型
/compress                   # 手动压缩
/skills                     # 搜索/安装技能
/cron                       # 管理定时任务
/usage                      # Token 用量
```

---

## 五、Profile 多分身（未使用）

```bash
# 创建分身（复制当前配置）
hermes profile create work --clone

# 使用
hermes -p work chat
work chat  # 自动生成的快捷命令

# 管理
hermes profile list
hermes profile use work    # 设为默认
hermes profile export work # 导出
hermes profile import file.tar  # 导入
```

**关键**：各分身有独立的 SOUL.md，改人设就换人说话。

---

## 六、与用户偏好的交叉参考

用户的 effective-communication 偏好（直说不绕、少问多做、验证后才报）与文档中 SOUL.md 的"输出纪律"高度一致。建议在 SOUL.md 中直接嵌入用户偏好规则。

---

## 七、后续行动建议（待用户决策）

1. **创建个人 Hermes 知识库**：将本文件上传到 IMA
2. **配置 Skill 自动进化**：`agent.creation_nudge_interval: 10`
3. **完善 SOUL.md**：嵌入用户偏好 + 文档推荐的思考模式
4. **完善智能模型路由**：补充日常问答/数据分析/写作的路由规则
5. **配置辅助模型**：为 approval/title_generation/session_search 指定专用模型
