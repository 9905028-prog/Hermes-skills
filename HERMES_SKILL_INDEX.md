# Hermes Agent 技能索引

> 自动生成，记录已安装技能的触发场景和用途

## 核心技能（已启用）

### 系统与配置
| 技能 | 触发词 | 用途 |
|------|--------|------|
| hermes-maintenance | hermes维护/诊断/更新/故障 | Gateway重启、配置检查、故障排查 |
| hermes-runtime-security | 安全/加固/硬化工 | 运行时安全检查、凭据加固 |
| devops | Cron任务/定时任务/调度 | Cron任务管理、创建、监控 |
| openrouter-model-validation | OpenRouter 403/模型存活/免费模型周检 | OpenRouter 双关判定、身份头、fallback 存活验证 |
| browser-config-manager | 浏览器配置/Camofox/Chrome CDP | 浏览器引擎切换、CDP管理 |

### 搜索与采集
| 技能 | 触发词 | 用途 |
|------|--------|------|
| wechat-article-collector | 微信文章/公众号采集/wechat | 公众号文章采集、日期过滤、IMA上传 |
| multi-search-engine | 搜索/multi-search | 多搜索引擎集成（16+引擎） |
| last30days-cn | 最近30天/近30天 | 中文平台近期内容追踪 |
| research-first | 研究/评估/值不值得 | 先研究判断再决定投入 |

### 知识与记忆
| 技能 | 触发词 | 用途 |
|------|--------|------|
| ima | IMA/知识库/笔记/腾讯文档 | IMA知识库管理、文章导入 |
| ontology | 知识图谱/结构化记忆 |  typed knowledge graph |
| self-improving-meta-skill | 自进化/技能优化 | 技能自动捕获和优化 |
| skill-evolution-system | 技能自进化/技能统计 | 技能生命周期管理 |
| skill-vetter | 安全扫描/技能审查 | 技能安全审计 |

### 内容创作
| 技能 | 触发词 | 用途 |
|------|--------|------|
| humanizer | 人话/去AI味/润色 | 去除AI风格，自然表达 |
| effective-communication | 沟通/表达/清晰 | 高效沟通技巧 |
| prompt-optimizer | 提示词优化/prompt | 结构化提示词生成 |
| creative | ASCII艺术/图表/可视化 | 创意内容生成 |

### 开发辅助
| 技能 | 触发词 | 用途 |
|------|--------|------|
| debug-systematically | 调试/排查/问题定位 | 4阶段根因分析 |
| code-review | 代码审查/CR | 分级代码审查 |
| test-then-report | 测试报告/验证 | 先测试再汇报 |
| read-before-write | 先读后写/修改前先读 | 文件修改最佳实践 |

### 财经与分析
| 技能 | 触发词 | 用途 |
|------|--------|------|
| rodya-caijing-studio | 财经/财报/估值/排雷 | A股港股专业研究 |
| lbo-model | LBO模型/杠杆收购 | Excel建模IRR/MOIC |

### 平台集成
| 技能 | 触发词 | 用途 |
|------|--------|------|
| feishu | 飞书 | 飞书平台集成 |
| wechat | 微信 | 微信平台集成 |
| yuania | 元宝 | 腾讯元宝群管理 |

## 已禁用技能（不再使用）

以下技能已在 config.yaml 中禁用，如需重新启用请执行 `hermes skills enable <技能名>`：

- markdown-viewer, remotion, baoyu-article-illustrator, baoyu-infographic
- claude-design, comfyui, creative-ideation, exalidraw, sketch
- songwriting-and-ai-music, jupyter-live-kernel, cloud-share-download
- hermes-web-ui-maintenance, kanban-orchestrator, kanban-worker
- provider-configuration, webhook-subscriptions, weekly-skill-cleanup
- minecraft-modpack-server, codebase-inspection, git-workflow
- github-code-review, github-pr-workflow, native-mcp, dspy
- huggingface-hub, llama-cpp, vllm, airtable
- google-workspace, linear
- market-daily-briefing, ocr-and-documents, powerpoint
- report-production, a-share-review, arxiv, blogwatcher
- financial-data-collector, polymarket, research-paper-writing
- search, continuous-learning, api-design, coding-standards
- debugging-hermes-tui-cli, hermes-agent-skill-auto-generator
- hermes-s6-container-supervision, node-inspect-debugger
- python-debugpy, request-code-review, simplify-code, spike
- subagent-driven-development, systematic-debugging, tdd-workflow
- verification-workflow, apikey-image-gen, grok-image-to-video, hyperframes

## 快速参考

### 常用命令
```bash
# 查看所有技能
hermes skills list

# 搜索技能
hermes skills search <关键词>

# 安装技能
hermes skills install <仓库ID>

# 启用/禁用技能
hermes skills enable <技能名>
hermes skills disable <技能名>

# 查看技能详情
hermes skills show <技能名>
```

### 技能目录结构
```
~/.hermes/skills/
├── SKILL.md          # 主技能定义
├── references/       # 参考文档
├── assets/          # 资源文件
└── scripts/         # 执行脚本
```

---
*生成时间: 2026-09-06*
*技能总数: 70+ (已启用)*
