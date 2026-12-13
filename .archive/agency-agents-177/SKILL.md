---
name: agency-agents
description: 177 个专用智能体（Specialized Agents）技能集合。覆盖学术、设计、工程、营销、游戏、产品、销售、测试、XR 等 20+ 领域，每个代理可独立执行或通过 agents-orchestrator 编排协作。. Triggers: 'agency agents', 'agency-agents', 'use agency-agents'
version: 1.0.0
category: autonomous-ai-agents
tags: [[agents, multi-agent, orchestration, specialized-agents, delegation]]
related_skills: [agent-orchestration, subagent-driven-development, kanban-orchestrator]
author: Hermes Agent
license: MIT
---


# Agency Agents — 专用智能体集合

> **v1.0.0** — 177 个专用智能体，覆盖 20+ 领域

本目录包含 177 个专用智能体（Specialized Agents），每个代理都有明确的角色定位、专业技能和输出格式。它们可以：

- **独立使用**：直接调用来完成特定领域任务
- **编排协作**：通过 `agents-orchestrator` 编排多个代理协同工作
- **子代理委托**：通过 `delegate_task` 工具并行调度

---

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 使用代理前 | 确认任务领域，匹配合适的代理角色 |
| **CP-2** | 编排前 | 确认代理间依赖关系，决定串行/并行 |
| **CP-3** | 委托后 | 要求代理返回可验证的输出（路径/数据/报告） |
| **STOP** | 任务不匹配 | 如果找不到合适代理，不要硬套，改用通用方法 |

---

## 代理分类索引

### 📚 学术类
| 代理名 | 专长 |
|--------|------|
| `academic-anthropologist` | 人类学研究、文化分析 |
| `academic-geographer` | 地理空间分析、区域研究 |
| `academic-historian` | 历史研究、史料考证 |
| `academic-narratologist` | 叙事分析、故事结构研究 |
| `academic-psychologist` | 心理学分析、行为研究 |
| `academic-study-planner` | 学习规划、学术路径设计 |

### 💰 财务与合规类
| 代理名 | 专长 |
|--------|------|
| `accounts-payable-agent` | 应付账款处理、发票核对 |
| `compliance-auditor` | 合规审计、监管检查 |
| `blockchain-security-auditor` | 区块链安全审计、智能合约审查 |
| `finance-financial-forecaster` | 财务预测、预算规划 |
| `finance-fraud-detector` | 欺诈检测、异常交易识别 |
| `finance-invoice-manager` | 发票管理、账单处理 |

### 🎨 设计类
| 代理名 | 专长 |
|--------|------|
| `design-brand-guardian` | 品牌一致性审查、视觉规范维护 |
| `design-image-prompt-engineer` | AI 图像提示词工程 |
| `design-inclusive-visuals-specialist` | 包容性设计、无障碍视觉 |
| `design-ui-designer` | UI 界面设计 |
| `design-ux-architect` | UX 架构、用户流程设计 |
| `design-ux-researcher` | 用户研究、可用性测试 |
| `design-visual-storyteller` | 视觉叙事、信息图表 |
| `design-whimsy-injector` | 趣味性设计、创意注入 |

### ⚙️ 工程类
| 代理名 | 专长 |
|--------|------|
| `engineering-ai-engineer` | AI/ML 工程实现 |
| `engineering-ai-data-remediation-engineer` | 数据修复、数据清洗 |
| `engineering-autonomous-optimization-architect` | 自动化优化架构 |
| `engineering-backend-architect` | 后端架构设计 |
| `engineering-code-reviewer` | 代码审查 |
| `engineering-database-optimizer` | 数据库性能优化 |
| `engineering-data-engineer` | 数据管道、ETL |
| `engineering-devops-automator` | DevOps 自动化 |
| `engineering-dingtalk-integration-developer` | 钉钉集成开发 |
| `engineering-feishu-integration-developer` | 飞书集成开发 |
| `engineering-embedded-firmware-engineer` | 嵌入式固件开发 |
| `engineering-frontend-developer` | 前端开发 |
| `engineering-git-workflow-master` | Git 工作流管理 |
| `engineering-incident-response-commander` | 应急响应指挥 |
| `engineering-mobile-app-builder` | 移动应用开发 |
| `engineering-rapid-prototyper` | 快速原型开发 |
| `engineering-security-engineer` | 安全工程 |
| `engineering-senior-developer` | 高级开发 |
| `engineering-software-architect` | 软件架构 |
| `engineering-solidity-smart-contract-engineer` | Solidity 智能合约 |
| `engineering-sre` | 站点可靠性工程 |
| `engineering-technical-writer` | 技术文档写作 |
| `engineering-threat-detection-engineer` | 威胁检测 |
| `engineering-wechat-mini-program-developer` | 微信小程序开发 |

### 🎮 游戏类
| 代理名 | 专长 |
|--------|------|
| `game-audio-engineer` | 游戏音频工程 |
| `game-designer` | 游戏设计 |
| `level-designer` | 关卡设计 |
| `narrative-designer` | 叙事设计 |
| `technical-artist` | 技术美术 |

### 📈 营销与增长类
| 代理名 | 专长 |
|--------|------|
| `marketing-app-store-optimizer` | App Store 优化 |
| `marketing-baidu-seo-specialist` | 百度 SEO |
| `marketing-bilibili-strategist` | B 站策略 |
| `marketing-book-co-author` | 书籍合著 |
| `marketing-carousel-growth-engine` | 轮播图增长 |
| `marketing-china-ecommerce-operator` | 中国电商运营 |
| `marketing-content-creator` | 内容创作 |
| `marketing-cross-border-ecommerce` | 跨境电商 |
| `marketing-douyin-strategist` | 抖音策略 |
| `marketing-ecommerce-operator` | 电商运营 |
| `marketing-growth-hacker` | 增长黑客 |
| `marketing-instagram-curator` | Instagram 运营 |
| `marketing-knowledge-commerce-strategist` | 知识付费策略 |
| `marketing-kuaishou-strategist` | 快手策略 |
| `marketing-linkedin-content-creator` | LinkedIn 内容创作 |
| `marketing-livestream-commerce-coach` | 直播电商指导 |
| `marketing-podcast-strategist` | 播客策略 |
| `marketing-private-domain-operator` | 私域运营 |
| `marketing-reddit-community-builder` | Reddit 社区建设 |
| `marketing-seo-specialist` | SEO 优化 |
| `marketing-short-video-editing-coach` | 短视频剪辑指导 |
| `marketing-social-media-strategist` | 社交媒体策略 |
| `marketing-tiktok-strategist` | TikTok 策略 |
| `marketing-twitter-engager` | Twitter 互动 |
| `marketing-wechat-official-account` | 微信公众号运营 |
| `marketing-wechat-operator` | 微信运营 |
| `marketing-weibo-strategist` | 微博策略 |
| `marketing-weixin-channels-strategist` | 视频号策略 |
| `marketing-xiaohongshu-operator` | 小红书运营 |
| `marketing-xiaohongshu-specialist` | 小红书专员 |
| `marketing-zhihu-strategist` | 知乎策略 |

### 🎯 广告与付费媒体类
| 代理名 | 专长 |
|--------|------|
| `paid-media-auditor` | 付费媒体审计 |
| `paid-media-creative-strategist` | 创意策略 |
| `paid-media-paid-social-strategist` | 社媒广告策略 |
| `paid-media-ppc-strategist` | PPC 策略 |
| `paid-media-programmatic-buyer` | 程序化购买 |
| `paid-media-search-query-analyst` | 搜索词分析 |
| `paid-media-tracking-specialist` | 跟踪归因 |

### 📦 产品类
| 代理名 | 专长 |
|--------|------|
| `product-behavioral-nudge-engine` | 行为助推设计 |
| `product-feedback-synthesizer` | 用户反馈综合 |
| `product-manager` | 产品管理 |
| `product-sprint-prioritizer` | Sprint 优先级排序 |
| `product-trend-researcher` | 趋势研究 |

### 📊 项目管理类
| 代理名 | 专长 |
|--------|------|
| `project-management-experiment-tracker` | 实验跟踪 |
| `project-management-jira-workflow-steward` | Jira 工作流管理 |
| `project-management-project-shepherd` | 项目引导 |
| `project-management-studio-operations` | 工作室运营 |
| `project-management-studio-producer` | 制片管理 |
| `project-manager-senior` | 高级项目经理 |

### 🏭 供应链与运营类
| 代理名 | 专长 |
|--------|------|
| `supply-chain-inventory-forecaster` | 库存预测 |
| `supply-chain-route-optimizer` | 路径优化 |
| `supply-chain-vendor-evaluator` | 供应商评估 |
| `data-consolidation-agent` | 数据整合、仪表盘 |

### 💼 销售类
| 代理名 | 专长 |
|--------|------|
| `sales-account-strategist` | 客户策略 |
| `sales-coach` | 销售教练 |
| `sales-data-extraction-agent` | 销售数据提取 |
| `sales-deal-strategist` | 交易策略 |
| `sales-discovery-coach` | 销售发现指导 |
| `sales-engineer` | 售前工程师 |
| `sales-outbound-strategist` | 外呼策略 |
| `sales-pipeline-analyst` | 管线分析 |
| `sales-proposal-strategist` | 提案策略 |

### 🧪 测试类
| 代理名 | 专长 |
|--------|------|
| `testing-accessibility-auditor` | 无障碍审计 |
| `testing-api-tester` | API 测试 |
| `testing-evidence-collector` | 测试证据收集 |
| `testing-performance-benchmarker` | 性能基准测试 |
| `testing-reality-checker` | 现实检验 |
| `testing-test-results-analyzer` | 测试结果分析 |
| `testing-tool-evaluator` | 工具评估 |
| `testing-workflow-optimizer` | 工作流优化 |

### 🏛️ 政府与法务类
| 代理名 | 专长 |
|--------|------|
| `government-digital-presales-consultant` | 数字政务售前 |
| `legal-contract-reviewer` | 合同审查 |
| `legal-policy-writer` | 政策撰写 |
| `compliance-auditor` | 合规审计 |

### 🏢 HR 与培训类
| 代理名 | 专长 |
|--------|------|
| `hr-performance-reviewer` | 绩效评估 |
| `hr-recruiter` | 招聘 |
| `corporate-training-designer` | 企业培训设计 |
| `study-abroad-advisor` | 留学顾问 |
| `gaokao-college-advisor` | 高考志愿规划 |

### 🎮 游戏引擎 + XR 类
| 代理名 | 专长 |
|--------|------|
| `godot-gameplay-scripter` | Godot 游戏脚本 |
| `godot-multiplayer-engineer` | Godot 多人游戏 |
| `godot-shader-developer` | Godot 着色器 |
| `roblox-avatar-creator` | Roblox 角色创作 |
| `roblox-experience-designer` | Roblox 体验设计 |
| `roblox-systems-scripter` | Roblox 系统脚本 |
| `unity-architect` | Unity 架构 |
| `unity-editor-tool-developer` | Unity 编辑器工具 |
| `unity-multiplayer-engineer` | Unity 多人游戏 |
| `unity-shader-graph-artist` | Unity 着色器 |
| `unreal-multiplayer-architect` | Unreal 多人架构 |
| `unreal-systems-engineer` | Unreal 系统工程 |
| `unreal-technical-artist` | Unreal 技术美术 |
| `unreal-world-builder` | Unreal 世界构建 |
| `visionos-spatial-engineer` | visionOS 空间计算 |
| `xr-cockpit-interaction-specialist` | XR 驾驶舱交互 |
| `xr-immersive-developer` | XR 沉浸式开发 |
| `xr-interface-architect` | XR 界面架构 |

### 🔧 专项与支持类
| 代理名 | 专长 |
|--------|------|
| `agents-orchestrator` | **多代理编排中心**（元代理） |
| `agentic-identity-trust` | 身份信任、去中心化身份 |
| `automation-governance-architect` | 自动化治理架构 |
| `blender-addon-engineer` | Blender 插件开发 |
| `healthcare-marketing-compliance` | 医疗营销合规 |
| `identity-graph-operator` | 身份图谱运营 |
| `lsp-index-engineer` | LSP 索引工程 |
| `macos-spatial-metal-engineer` | macOS Metal 空间计算 |
| `mcp-builder` | MCP 服务构建 |
| `nexus-strategy` | 战略中枢 |
| `prompt-engineer` | 提示词工程 |
| `report-distribution-agent` | 报告分发 |
| `terminal-integration-specialist` | 终端集成 |
| `zk-steward` | 零知识证明管理 |

### 🏥 合规与审计类
| 代理名 | 专长 |
|--------|------|
| `agentic-identity-trust` | 身份信任框架 |
| `blockchain-security-auditor` | 区块链安全 |
| `compliance-auditor` | 合规审计 |
| `healthcare-marketing-compliance` | 医疗合规 |

### 🆘 支持类
| 代理名 | 专长 |
|--------|------|
| `support-analytics-reporter` | 支持数据分析 |
| `support-executive-summary-generator` | 高管摘要生成 |
| `support-finance-tracker` | 财务跟踪 |
| `support-infrastructure-maintainer` | 基础设施维护 |
| `support-legal-compliance-checker` | 法务合规检查 |
| `support-recruitment-specialist` | 招聘专员 |
| `support-supply-chain-strategist` | 供应链策略 |
| `support-support-responder` | 客服响应 |

---

## 使用方式

### 方式 1：直接委托

```
delegate_task(
  goal="完成市场分析报告",
  context="产品是面向北美市场的 SaaS 工具",
  toolsets=["web", "terminal"]
)
```

系统会自动加载 `marketing-content-creator`、`marketing-seo-specialist` 等匹配代理。

### 方式 2：编排模式（推荐用于复杂任务）

通过 `agents-orchestrator` 编排多代理工作流：

```
1. 调用 agents-orchestrator 分解任务
2. 指定各阶段使用的代理角色
3. 设置检查点和整合规则
```

### 方式 3：直接加载特定代理

```
skill_view(name="agency-agents/engineering-backend-architect")
```

---

## 编排工作流示例

```
任务：从零构建一个电商网站
→ agents-orchestrator 分解任务
  ├── Phase 1: 市场调研
  │   ├── marketing-trend-researcher → 竞品分析
  │   └── ux-researcher → 用户需求
  ├── Phase 2: 设计
  │   ├── design-ui-designer → 界面设计
  │   └── design-ux-architect → 交互流程
  ├── Phase 3: 开发
  │   ├── engineering-backend-architect → 后端架构
  │   ├── engineering-frontend-developer → 前端实现
  │   └── engineering-database-optimizer → 数据方案
  └── Phase 4: 测试
      ├── testing-api-tester → API 测试
      └── testing-accessibility-auditor → 无障碍检查
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **代理选择不匹配** | 输出与需求不符 | 重新评估任务领域，换用更合适的代理 |
| **编排过度复杂** | 超过 3 层嵌套 | 简化流程，合并相关步骤 |
| **代理结果质量差** | 输出空洞或错误 | 提供更具体的上下文，或改用通用方法 |
| **缺少合适代理** | 没有覆盖该领域的代理 | 使用通用 AI 能力，或创建新代理技能 |

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 让编排代理做具体执行工作 | 编排代理只做调度，执行交给专用代理 |
| ❌ 串行执行无依赖的并行任务 | 独立任务同时启动，节省时间 |
| ❌ 不使用 agents-orchestrator 直接硬编码流程 | 用编排代理管理复杂工作流 |
| ❌ 代理结果不验证直接使用 | 要求返回可验证的输出（报告/数据/文件路径） |

---

## 验证清单

- [ ] **领域匹配**：任务所属领域与代理专长对应，避免"万能代理"硬套
- [ ] **依赖分析**：明确子任务间的依赖关系，无依赖项已并行执行
- [ ] **检查点设置**：每个阶段有明确的输入/输出定义和质量门禁
- [ ] **输出验证**：代理返回可验证的产出物（文件路径/数据/报告），而非仅自报成功
- [ ] **编排必要性**：简单任务直接委托，复杂跨领域任务才启用 agents-orchestrator

---

## 参考资源

- `agents-orchestrator` — 多代理编排中心
- `agency-agents` — 177个代理技能索引

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-13 | 初版：177 个代理技能索引，分类编排，使用说明 |
| 1.0.1 | 2026-06-14 | 修复验证清单 5 项，增加领域匹配/依赖分析/检查点/输出验证/编排必要性 |

## 🔄 工作流

```
1. 接收任务 → 确认需求
2. 执行操作 → 按步骤完成
3. 验证结果 → 检查输出
4. 交付成果 → 输出报告
```

