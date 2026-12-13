# 技能包审计流程

**用途**: 扫描已安装技能，分析使用频率、功能重叠和删除影响，生成清理建议。

## 触发条件
- 用户要求审计技能包
- 技能数量超过50个时主动建议
- 用户抱怨响应慢或配置混乱

## 审计步骤

### 1. 统计使用频率
```bash
# 获取所有技能列表
ls ~/.hermes/skills/

# 分析过去30天日志
grep -oP 'skill_name[s*:]\s*\K[a-z\-]+' ~/.hermes/logs/agent.log | sort | uniq -c | sort -rn
```

### 2. 识别功能重叠
按类别分组检查：
- 浏览器自动化：browser-use, agent-browser, camofox-browser
- 搜索工具：web, multi-search-engine, searxng-search
- PDF处理：nano-pdf, pdf-anthropic
- 知识图谱：ontology, knowledge-graph
- MCP管理：mcp, mcporter
- 内容润色：humanizer, humanizer-blader

### 3. 评估删除影响
| 技能 | 删除影响 | 替代方案 |
|------|---------|----------|
| web | 完全失去搜索 | 无 |
| ima | 失去知识库 | 手动操作 |
| github | 失去Git操作 | gh CLI |

### 4. 生成建议表
三栏分类：
- **建议留**: 高频使用（>10次）或核心能力
- **建议砍**: 从未使用且无替代价值
- **你看着办**: 低使用率但有潜在价值

## 输出模板
```markdown
## 📊 技能包审计报告

**总技能数**: N
**已使用**: X (Y%)
**未使用**: Z (W%)

### 建议保留（X个）
...

### 建议删除（Z个）
...

### 待定观察（N个）
...
```

## 执行后操作
- 保存报告到 `/Users/zhangqing/workspace/skill-audit-report-YYYY-MM-DD.md`
- 等待用户确认后再执行删除
- 生成清理报告 `skill-cleanup-report-YYYY-MM-DD.md`

## 注意事项
- 只报不删，等用户确认
- 核心能力（web, ima, github）不要建议删除
- 重叠技能保留使用频率高的，删除低频的
- 新安装的技能给予观察期（2周）
