# CLI 模型选择指南

## 问题背景

CLI/TUI 是 Hermes 的重度执行入口，使用免费模型（openrouter/free）存在稳定性风险：
- 限流、排队、随机换模型
- 长任务时表现不可预测

## 推荐方案

### 方案A：稳定优先（推荐）
```yaml
model:
  default: agnes-2.5-flash
  provider: agnes
```

优点：
- 国内直连，延迟低
- 性能强，适合复杂任务
- 与飞书/微信主力模型一致

### 方案B：成本平衡
```yaml
model:
  default: sensenova-6.8-flash
  provider: sensenova
```

优点：
- 性价比高
- 国内访问稳定
- 适合日常使用

## 验证命令

```bash
# 查看当前配置
hermes config get model.default
hermes config get model.provider

# 验证实际路由
~/.hermes/installs/47aa1e57d83cb9a8/environments/80a122662e3e4cd9847fe93eb9482469/workspace/venv/bin/python -c "
from hermes_cli.config import load_config
c = load_config()
print('default:', c.get('model'))
"

# 查日志确认
grep "conversation turn" ~/.hermes/logs/agent.log | grep "platform=cron" | grep -oE "model=\S+ provider=\S+" | tail -5
```

## 不适用场景

以下场景可继续使用免费模型：
- 简单问答、一次性任务
- 测试/原型验证
- 成本控制严格的场景

## 决策流程图

```
需要高稳定性？
├─ 是 → agnes-2.5-flash
└─ 否 → 需要低成本？
   ├─ 是 → sensenova-6.8-flash
   └─ 否 → openrouter/free（接受不稳定风险）
```

---
*创建时间：2026-11-05*
*来源：用户 Hermes 配置分析会话*
