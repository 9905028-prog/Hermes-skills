# Hermes 健康检查与维护手册

> 2026-11-25 更新：现代化健康检查端点、restart_loop 熔断、cron 交付修复、PM GC 141 码、fallback 链验活、OpenRouter 路径错误模式。

## 快速诊断流程（现代端点）

```bash
# 核心三件套（只读，30 秒）
# ① 网关健康 + 版本 + Agent Bridge 状态
curl -s http://127.0.0.1:8648/health
# 返回：status=ok, gateway=running, version=0.23.4+102, webui_version=0.8.28, agent_bridge.ready=true

# ② 版本端点（需 auth，仅返回版本）
curl -s http://127.0.0.1:8648/api/version
# 返回 401 Unauthorized 属正常，说明端点存活

# ③ 生命周期账本（定位重启来源）
cat ~/.hermes/gateway/lifecycle_ledger.log
# 空 = 无异常；含 UNCLEANLY = 被 SIGKILL 兜底；含 cleanly = 正常重启

# ④ 熔断哨兵（KeepAlive 连拉 3 次 <300s 触发）
cat ~/.hermes/gateway/restart_loop.json
# 存在 = auto-resume 已熔断，需删除恢复；内容为 boot 时间戳数组

# ⑤ 进程核验
ps aux | grep -E '(hermes|gateway)' | grep -v grep
lsof -i -P -n | grep -E '(node|hermes)' | grep LISTEN
# 8648 应由 node 进程监听（Web UI 同端口服务）
```

## 定时任务健康检查

```bash
# 列出所有 cron 任务（含交付状态、失败记录）
hermes cron list
# 关键 grep：Last failure / interpreter is missing / delivery error

# 单任务状态查询
hermes cron status <job_id>

# 交付目标修复（CLI 被 guard 拦时用原生工具）
# cronjob_manage action=update job_id=<id> deliver=<target>
# 可选 target: weixin, wecom, feishu, qqbot, telegram, origin, local, none
```

## PM GC 维护（月度 / 手动）

```bash
# 核心命令（退出码 141=SIGPIPE 属预期成功）
yes | hermes pm gc
# 输出示例：removing .staging-... gc: removed 9, kept 10; removed 0 dependency generations...

# GC 后必查：cron 交叉坑（runtime 解释器被 GC 清理导致）
hermes cron list | grep -E 'Last failure|interpreter is missing'
# 命中 → 重 pin 到现存 venv
```

## Fallback 链验活（升级前/后必跑）

```bash
# 静态检查（只验 config+auth，不发请求）
hermes fallback list

# 真发验证（金标准，无审批拦截）
hermes fallback check --live

# 结果解读：
# ready + 延迟 = 可用
# live_format_error / Request path cannot be relayed = provider 配置或路由问题
# FAIL + 429 / rate limit = 额度耗尽，需切换或升级
```

### 已知失败模式（2026-11-25）

| Provider / Model | 错误 | 根因 | 处置 |
|------------------|------|------|------|
| openrouter / nemotron-* | `live_format_error: Request path cannot be relayed` | OpenRouter provider 路由配置或网关转发路径错误 | 暂时依赖 sensenova/longcat 链；排查 openrouter provider config |
| sensenova / sensenova-6.8-flash-lite | ready (1970ms) | 正常 | 主力 fallback |
| longcat / LongCat-2.0 | ready (2338ms) | 正常 | 备用 fallback |

## 关键指标与阈值

| 指标 | 正常 | 需关注 | 紧急 |
|------|------|--------|------|
| Gateway health.status | ok | degraded | down |
| agent_bridge.ready | true | false | false + unreachable |
| lifecycle_ledger | 空 / 仅 cleanly | 含 UNCLEANLY | 连续 UNCLEANLY |
| restart_loop.json | 不存在 | 存在（3+ boots <300s） | 存在且 auto-resume 失效 |
| hermes pm gc 退出码 | 0 / 141 | 其他非零 | - |
| fallback check --live | ≥2 ready | 1 ready | 0 ready |
| cron 任务交付 | 全部 ok | 个别 delivery_failed | 批量失败 |
| 磁盘可用 | >50GiB | 25-50GiB | <25GiB |

## Database 维护

### state.db 膨胀诊断

```bash
# 查看数据库大小
du -sh ~/.hermes/state.db

# 检查空闲页和膨胀
sqlite3 ~/.hermes/state.db "PRAGMA integrity_check; PRAGMA page_count; PRAGMA freelist_count;"

# 查看会话统计
sqlite3 ~/.hermes/state.db "SELECT COUNT(*) FROM sessions; SELECT COUNT(*) FROM messages;"

# 检查旧会话
sqlite3 ~/.hermes/state.db "SELECT COUNT(*) FROM sessions WHERE ended_at < datetime('now', '-7 days');"
```

### 优化操作

```bash
# 1. 清理旧会话（>30天）
sqlite3 ~/.hermes/state.db "DELETE FROM sessions WHERE ended_at < strftime('%s','now','-30 days');"

# 2. VACUUM 压缩
sqlite3 ~/.hermes/state.db "VACUUM;"

# 3. 验证结果
du -sh ~/.hermes/state.db
```

**预期效果**：251MB → 240MB（本案例删除了 140 个旧会话）

### ⚠️ 重要注意事项

1. **messages 表无 created_at 字段**：按 `timestamp`（unix epoch）查询
   ```sql
   SELECT COUNT(*) FROM messages WHERE timestamp < strftime('%s', '2026-07-01');
   ```

2. **VACUUM 不删除数据**：只回收已删除行的空间，需先 DELETE 再 VACUUM

3. **WAL 文件**：`state.db-wal` 可能达 64MB，`hermes doctor --fix` 会执行 checkpoint

## 内存文件管理

### 尺寸限制

| 文件 | 限制 | 当前大小 |
|------|------|---------|
| MEMORY.md | 10,000 chars | 14,170 chars ⚠️ |
| USER.md | 5,000 chars | 5,809 chars ⚠️ |

### 精简策略

```bash
# 查看当前大小
wc -c ~/.hermes/memories/MEMORY.md ~/.hermes/memories/USER.md

# 精简 MEMORY.md：删除过时条目，保留核心事实
# 精简 USER.md：删除重复偏好，保留关键配置
```

**优先删除的内容**：
- 过时的诊断结果（如具体错误码）
- 已完成的任务记录
- 临时配置信息（迁移后失效的）

## 孤儿进程清理

### 识别 orphaned kernel 进程

```bash
# 查看残留的 hermes_kernel 进程
ps aux | grep "hermes_kernel" | grep -v grep

# 典型输出：
# zhangqing  95971  0.0  0.1  ... hermes_kernel_runner.py
# zhangqing  94994  0.0  0.1  ... hermes_kernel_runner.py
```

### 安全清理

```bash
# 杀掉所有孤儿 kernel 进程
ps aux | grep "hermes_kernel" | grep -v grep | awk '{print $2}' | xargs kill 2>/dev/null

# 验证清理结果
ps aux | grep "hermes_kernel" | grep -v grep | wc -l
```

**说明**：这些是旧会话残留的 Python kernel，占用约 7MB 内存/进程，不影响运行但应定期清理。

## 配置迁移追踪

### Config 版本检查

```bash
grep "_config_version" ~/.hermes/config.yaml
hermes doctor 2>&1 | grep -E "Config version"
```

### 版本历史（2026-09）

| 日期 | 版本 | 主要变更 |
|------|------|---------|
| 2026-09-01 | v40 | Breaking: Nemo Relay 插件迁移，delegation 预算重置 |
| 2026-08-31 | v39 | 基础配置更新 |

## 日志分析要点

### 错误频率统计

```bash
# Gateway 错误统计
grep -c "Connection error" ~/.hermes/logs/gateway.error.log
grep -c "WARNING" ~/.hermes/logs/gateway.error.log
grep -c "ERROR" ~/.hermes/logs/gateway.error.log

# 错误类型分布
grep -oE "(APIConnectionError|PermissionDeniedError|RateLimitError|timeout)" \
  ~/.hermes/logs/gateway.error.log | sort | uniq -c | sort -rn
```

### Agent log 关键模式（2026-11 新增）

```bash
# Agnes 限流 429
grep -i '429\|rate.limit' ~/.hermes/logs/agent.log | tail -5

# state-db-writer-guard 拦截
grep 'state-db-writer-guard' ~/.hermes/logs/agent.log | tail -5

# fallback 切换
grep -i 'fallback\|failover' ~/.hermes/logs/agent.log | tail -5
```

## 版本历史

| 日期 | 变更 |
|------|------|
| 2026-11-25 | 新增现代端点检查（/health, /api/version）、restart_loop.json 熔断模式、cronjob_manage 交付修复、PM GC 141 码、fallback --live 验活、OpenRouter live_format_error 模式、关键指标阈值表 |
| 2026-09-03 | 新增 Database 维护、内存文件管理、孤儿进程清理、配置迁移追踪章节 |
