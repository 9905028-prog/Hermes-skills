# Hermes 状态诊断完整流程

> 2026-09-05 实测：一次完整的 Hermes 状态诊断覆盖了 Gateway、模型、Cron、平台连接等多维度。

## 快速状态检查命令

```bash
# 1. 全局状态总览
hermes status

# 2. 进程验证（替代 gateway.pid 文件）
ps aux | grep -E 'hermes|gateway' | grep -v grep | awk '{printf "%-8s %5s %5s %s\n", $1, $2, $3, $11}'

# 3. Cron 任务状态
hermes cron list | grep -E "(error|failed|⚠|Name|Last run)"

# 4. Gateway 日志（最近响应时间）
tail -20 ~/.hermes/logs/gateway.log | grep 'response ready'
tail -20 ~/.hermes/logs/agent.log | grep 'API call'

# 5. API 连通性测试（直接 curl，不用 hermes config）
curl -s --connect-timeout 5 https://api.agnes-ai.cn/v1/models \
  -H "Authorization: Bearer $(python3 -c "import yaml; print(yaml.safe_load(open('/Users/zhangqing/.hermes/config.yaml'))['providers']['agnes']['api_key'])")" 2>&1 | head -5
```

## 关键文件位置

| 文件/目录 | 用途 | 注意 |
|----------|------|------|
| `~/.hermes/gateway.pid` | Gateway PID | JSON 格式，含 pid/start_time 字段 |
| `~/.hermes/logs/gateway.log` | Gateway 运行日志 | grep 'response ready' 看响应时间 |
| `~/.hermes/logs/agent.log` | Agent API 调用日志 | grep 'API call' 看延迟和缓存命中率 |
| `~/.hermes/config.yaml` | 主配置文件 | providers 段含所有 provider key |
| `~/.hermes/.env` | 系统环境变量 | 仅 WEIXIN_TOKEN 等，不含 provider key |
| `~/.hermes/sessions.json` | 会话索引 | 包含所有活跃会话 |

## 状态报告标准结构

```
## Hermes 状态报告（时间戳）

### ✅ 运行中
| 组件 | 状态 | 详情 |
|------|------|------|
| Gateway | ✓ 运行中 | PID XXXXX |
| Chrome CDP | ✓ 运行中 | 端口 XXXX |
| 平台连接 | ✓ 微信/飞书 | 均正常 |
| 模型 | agnes-2.5-flash | provider: agnes |

### ⚠️ 问题清单
| 问题 | 状态 | 说明 |
|------|------|------|
| iLink 微信限流 | 🟡 | 短时间内多次投递触发限流 |
| Cron 投递失败 | 🟡 | 具体任务名称和时间 |

### 📊 Cron 任务状态
| 任务 | 下次运行 | 上次状态 |
|------|----------|----------|
| 股市复盘 | 15:30 | ✓ ok |
| ... | ... | ... |

### 💾 系统资源
- 磁盘：XXGB / 已用 XXGB / 可用 XXGB
- 内存：加载时 X.X，系统运行 X 天
- 技能：XXX enabled / XX disabled
```

## 常见状态码解释

| 日志关键词 | 含义 | 处理 |
|-----------|------|------|
| `response ready: time=X.Xs` | 响应成功，X 为耗时 | <60s 正常，>120s 需排查 |
| `cache=N/M (XX%)` | 缓存命中率 | <50% 考虑降低压缩阈值 |
| `iLink sendmessage rate limited` | 微信限流 | 错开投递时间 >30min |
| `Cannot connect to host` | 网关连接失败 | 检查 Gateway 是否运行 |

## 版本历史

| 日期 | 变更 |
|------|------|
| 2026-09-05 | 初始版本：从实际诊断提取的标准流程 |
