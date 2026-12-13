# SkillClaw 框架分析 — 外部技能进化方案参考

> **来源**: [AMAP-ML/SkillClaw](https://github.com/AMAP-ML/SkillClaw) · arXiv:2604.08377 · 2026-04-10开源
> **分析日期**: 2026-06-05 · Star: 1,617 · 论文入选 Hugging Face 当日 #2 Paper

---

## 核心架构对比

| 维度 | SkillClaw | Hermes + skill-evolver |
|------|-----------|----------------------|
| **进化触发** | 异步后台（事后进化循环） | 主动触发（用户请求或定时） |
| **进化单元** | SKILL.md 技能包 | SKILL.md 技能包 |
| **多用户共享** | 原生支持（OSS/S3 共享存储） | 需手动同步 |
| **验证机制** | PRM 评分 + 交叉验证 | 9维 rubric + 独立审计 |
| **框架兼容** | 10+ Agent 框架（统一 API 代理层） | Hermes 原生 |
| **部署模型** | 渐进式（客户端→Server→团队共享） | 单实例 |

## SkillClaw 值得借鉴的设计

### 1. 双层循环解耦
- **任务时循环**（Hermes 执行）与 **事后进化循环**（SkillClaw 分析）完全解耦
- 用户无感知，系统在后台持续优化
- **启示**: Hermes 可以引入独立的异步进化管道，不干扰当前对话流

### 2. 共享存储即通信
- Client 和 Server 只通过共享存储交互，不直接通信
- 客户端可独立运行，Server 可独立部署
- **启示**: 多设备/多实例场景下，用 OSS/S3 作为技能同步中枢，架构极度松耦合

### 3. 技能格式标准化
- SKILL.md + YAML Frontmatter，兼容 OpenClaw / MetaClaw / Pi coding-agent
- 一个格式打通多个 Agent 框架
- **启示**: 技能格式标准化可降低生态碎片化

### 4. 集体智能（Collective Intelligence）
- 用户A的经验 → 技能进化 → 用户B/C/D直接受益
- 从"经验孤岛"到"集体进化"
- **启示**: 技能进化不应局限于单用户，应设计跨用户共享机制

### 5. PRM 驱动的质量评估
- 用 Process Reward Model 对每个 turn 打分
- 量化指标驱动技能进化优先级
- **启示**: 可考虑将 PRM/ORM 评分纳入技能质量评估体系

### 6. 渐进式部署
```
单用户本地 → 单用户+本地进化Server → 团队共享OSS → 多团队多组
```
- 从最简单的客户端开始，按需添加 Server
- **启示**: 技能进化系统应支持从单机到团队的平滑扩展

## 进化管道（Workflow Engine）

```
会话 → 总结(Summarize) → 聚合(Aggregate) → 执行(Execute) → 验证(Verify) → 发布
  │         │                │               │              │
  │    提取技能和轨迹     按技能分组会话    LLM改写/创建    PRM评分验证
  │    打分(PRM/ORM)     无技能→新建      生成SKILL.md     达到阈值才发布
```

两种引擎：
- **workflow**: 固定3阶段LLM流水线（轻量、快速、低成本）
- **agent**: OpenClaw驱动的智能体工作空间（深度编辑、复杂重构）

## 对我们（Hermes + skill-evolver）的启示

| 方向 | 具体做法 |
|------|---------|
| **异步进化闭环** | 引入独立的事后进化管道，不干扰当前对话流 |
| **跨会话技能去重** | 用聚合逻辑自动合并相似技能、识别冗余 |
| **PRM 评分驱动** | 用过程奖励模型量化技能使用效果，指导进化优先级 |
| **共享存储架构** | 多设备/多实例场景下，用 OSS/S3 作为技能同步中枢 |
| **Dashboard 可视化** | 本地技能 vs 共享技能对比、版本历史、会话溯源 |

## 可超越的方向

| 方向 | 我们的机会 |
|------|----------|
| **中文场景优化** | SkillClaw 由高德地图团队开发，中文场景的技能和案例可以更深入 |
| **技能推荐系统** | 当前是被动注入，可以引入基于任务语义的主动技能推荐 |
| **技能组合/编排** | 支持多个技能自动组合形成更复杂的"超级技能" |
| **人类反馈回路** | 引入用户对技能使用效果的显式反馈（点赞/否定） |
| **技能版本灰度** | 新技能先在部分会话中灰度测试，再全量发布 |

## 技术实现细节

### GitHub 项目探索模式（当 raw content 不可用时）
```bash
# 1. 基础信息
curl -sL "https://api.github.com/repos/{owner}/{repo}"

# 2. 目录结构
curl -sL "https://api.github.com/repos/{owner}/{repo}/contents/{path}"

# 3. 文件内容（base64编码）
curl -sL "https://api.github.com/repos/{owner}/{repo}/contents/{path/to/file}"
# → 解析 content 字段，base64 解码

# 4. 完整树结构
curl -sL "https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"

# 5. arXiv 摘要
curl -sL "https://export.arxiv.org/api/query?id_list={paper_id}"
```

### Python 环境差异处理
- 某些环境 `python3` 不可用但 `python` 可用
- 用 `python -c "import sys,json; ..."` 替代 `python3`

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.0 | 2026-06-05 | 初始分析：架构、设计亮点、对我们的启示 |
