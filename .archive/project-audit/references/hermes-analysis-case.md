# Hermes 项目分析案例

> 2026-08-04 实战记录，作为 project-audit 技能的参考案例

---

## 分析流程

### 1. 加载技能
- 加载 `hermes-agent` skill（获取文档和配置参考）
- 加载 `research-first` skill（检查是否覆盖当前任务）

### 2. 文档网站扫描
- 访问 `https://hermes-agent.nousresearch.com/docs` 首页
- 记录所有页面链接及其状态（可用/404）
- 检查 `/llms.txt` 和 `/llms-full.txt` 机器可读入口

### 3. ⚠️ 用户纠正
- 用户说"项目文档"实际指项目本身（代码库+架构+功能）
- 不是文档网站
- 立即切换分析方向

### 4. GitHub 仓库深度分析
- 访问 `https://github.com/NousResearch/hermes-agent`
- 记录 Stars (225k) / Forks (43.6k) / Open Issues (5k+) / Open PRs (18,447)
- 按 reactions 排序查看热门 Issue
- 查看 open PRs 列表
- 查看贡献者统计
- 浏览代码目录结构（`hermes_cli/` ~100文件, `tools/` ~90文件）

### 5. 代码结构分析
- 浏览器工具族：`browser_camofox.py`, `browser_cdp_tool.py`, `browser_tool.py`, `browser_dialog_tool.py`, `browser_supervisor.py` — 5个文件，存在重构空间
- `hermes_cli/` 目录下 100+ 文件，功能分散

### 6. 发现的关键问题
- **PR 积压**：18,447 开放 PR，sweeper.ai 自动生成但审核跟不上
- **无里程碑**：0 个里程碑，122 个标签
- **Windows 体验**：进程管理、路径兼容、.pyd 文件锁定
- **Cron 健壮性**：调度冲突、推送失败、静默空输出
- **记忆系统**：prune 对 ended_at=NULL 无效

### 7. 输出结构化报告
- 按 🔴 严重 / 🟡 重要 / 🟢 可优化 三级分类
- 每条问题配具体建议和预期收益
- 量化评分表（3.5/10 文档评分，但项目本身质量高）

---

## 关键技巧

### 数据采集顺序
1. GitHub 首页（Stars/Forks/Issues/PRs × 1 次调用）
2. Issues 页 + sort:reactions-+1-desc（热门 Issue）
3. Pull Requests 页 + sort:reactions-+1-desc（热门 PR）
4. 代码目录结构（`/tree/main/` 路径）
5. Contributors graph（可选）

### 注意点
- GitHub 页面可能会 timeout，使用浏览器工具而非 web_extract
- 热门 Issue 按 reactions 排序比按时间排序更有价值
- 检查「最近提交时间」判断维护活跃度，不要只看星星数
- 18k+ 开放 PR 是严重的项目管理信号，不要遗漏