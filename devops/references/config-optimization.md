# Hermes Agent 配置优化工作流

> 基于 Hermes技巧大全文档的结构化优化指南

## 优化项目清单（优先级排序）

### 🔴 高优先级（价值大、风险低）

#### 1. 创建个人知识库索引
**目的**: 快速检索已安装技能和配置信息
**执行步骤**:
```bash
# 生成技能索引
cd ~/.hermes/skills
grep -l "^triggers:" */SKILL.md | xargs -I {} basename {} SKILL.md > HERMES_SKILL_INDEX.md

# 或手动创建（见下方模板）
```
**验证**: `ls ~/.hermes/skills/*.md` 应包含索引文件

#### 2. 配置 Skill 自主进化
**原值**: `creation_nudge_interval: 15`  
**新值**: `creation_nudge_interval: 10`
**执行**:
```bash
hermes config set skills.creation_nudge_interval 10
```
**验证**: `hermes config get skills.creation_nudge_interval` → 输出 "10"
**效果**: 每10次工具调用后触发技能沉淀提醒

#### 3. 完善 SOUL.md 人格定义
**位置**: `~/.hermes/SOUL.md`
**内容模板**:
```markdown
---
name: 严谨架构师
version: 2.0
---

# 🧠 思考模式
- **先验证后回答**: 不确定的 API/配置，先查工具确认
- **先计划后执行**: 3步以上任务先列方案标风险
- **交付即验证**: 主动给出"怎么检查它是否生效"

# 👤 用户画像
- [记录用户偏好，如：财务审计/会计专业人士]
- [记录沟通风格：直说不绕、少问多做]
```
**验证**: 下次对话加载 SOUL.md 检查内容

---

### 🟡 中优先级

#### 4. 启用 Token 消耗监控
**配置**: `dashboard.show_token_analytics: true`
**执行**:
```bash
hermes config set dashboard.show_token_analytics true
```
**验证**: `hermes config get dashboard.show_token_analytics` → true
**注意**: 需安装辅助工具查看实际消耗
- 方案A: `pip install tok-scale` 或 `npm install -g hermes-dashboard`
- 方案B: 手动查看日志中的 token 统计

#### 5. 完善智能模型路由
**当前**: 7条复杂场景规则  
**建议新增**:
```yaml
scenario_routing:
  complex_scenarios:
    # ...现有7条...
    - pattern: "日常问答|简单查询|信息查询|help"
      preset: daily
    - pattern: "长文本处理|文档总结|摘要生成"
      preset: daily
```
**执行方式**: 编辑 `~/.hermes/config.yaml` 或使用 Python 脚本
**验证**: `hermes config get moa.scenario_routing.complex_scenarios` 显示9条

#### 6. 配置辅助模型
**需配置模块**: approval, mcp, title_generation
**配置示例**:
```yaml
auxiliary:
  approval:
    provider: sensenova
    model: sensenova-6.8-flash-lite
  mcp:
    provider: agnes
    model: agnes-2.5-flash
  title_generation:
    provider: sensenova
    model: sensenova-6.8-flash-lite
```
**执行**: 编辑 config.yaml 或使用 Python 脚本
**验证**: `hermes config get auxiliary.{approval,mcp,title_generation}.model`

---

## 自动化执行脚本

### Python 脚本配置更新器
```python
#!/usr/bin/env python3
import yaml

def update_hermes_config():
    config_path = '/Users/zhangqing/.hermes/config.yaml'
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # 1. 更新 creation_nudge_interval
    config['skills']['creation_nudge_interval'] = 10
    
    # 2. 启用 token analytics
    config['dashboard']['show_token_analytics'] = True
    
    # 3. 新增路由规则
    patterns = config['moa']['scenario_routing']['complex_scenarios']
    patterns.append({'pattern': '日常问答|简单查询|信息查询|help', 'preset': 'daily'})
    patterns.append({'pattern': '长文本处理|文档总结|摘要生成', 'preset': 'daily'})
    
    # 4. 配置辅助模型
    config['auxiliary']['approval'] = {'provider': 'sensenova', 'model': 'sensenova-6.8-flash-lite'}
    config['auxiliary']['mcp'] = {'provider': 'agnes', 'model': 'agnes-2.5-flash'}
    config['auxiliary']['title_generation'] = {'provider': 'sensenova', 'model': 'sensenova-6.8-flash-lite'}
    
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    print("✓ Config updated successfully")

if __name__ == '__main__':
    update_hermes_config()
```

---

## 验证清单

```bash
# 1. 验证 skill nudge interval
hermes config get skills.creation_nudge_interval
# 预期: 10

# 2. 验证 token analytics
hermes config get dashboard.show_token_analytics
# 预期: true

# 3. 验证路由规则数量
hermes config get moa.scenario_routing.complex_scenarios | grep -c pattern
# 预期: 9

# 4. 验证辅助模型
hermes config get auxiliary.approval.model
# 预期: sensenova-6.8-flash-lite

hermes config get auxiliary.mcp.model
# 预期: agnes-2.5-flash

# 5. 验证文件存在
ls -la ~/.hermes/SOUL.md
ls -la ~/.hermes/skills/HERMES_SKILL_INDEX.md
ls -la ~/.hermes/QUICKREF.md
```

---

## 后续优化方向

### 可选执行
- **Profile 多分身**: 创建 work/personal 分离
- **外部 Agent 集成**: 安装 claude-code skill
- **Cron 任务优化**: 调整采集频率和关键词

### 定期维护
- 每周检查 `hermes config show` 确认配置稳定
- 每月审计技能使用频率，清理无用技能
- 每季度回顾 SOUL.md 是否需要更新

---

*最后更新: 2026-09-06*
*来源: Hermes技巧大全文档分析*
