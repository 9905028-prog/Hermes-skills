# 飞书 WebSocket 连接问题诊断

> 2026-09-02 实测：Gateway PID 8058 运行正常，但飞书 WebSocket 频繁断开重连

---

## 问题现象

- 微信渠道：正常工作
- 飞书渠道：WebSocket 每 15-20 分钟断开一次，自动重连成功
- Gateway 核心进程：正常（PID 存活，Unix socket 存在）
- Webhook 端口 8765：**未监听**（正常，因使用 WebSocket 模式）

## 根因分析

飞书服务器端对空闲 WebSocket 连接实施 keepalive 超时策略。当本地网络环境（NAT/防火墙）干扰长连接时，连接会在无活动时被服务器关闭。

Gateway 会自动重连，但断连期间飞书消息接收中断约 10-15 秒。

## 诊断步骤

### 1. 确认 Gateway 核心状态

```bash
# Unix socket 存在 = Gateway 正常
ls -la ~/.hermes/gateway.sock

# 检查 PID 文件
cat ~/.hermes/gateway.pid 2>/dev/null

# 验证进程
ps aux | grep -E "gateway" | grep -v grep
```

### 2. 检查飞书 WebSocket 日志

```bash
# 查看飞书连接状态
tail -100 ~/.hermes/logs/gateway.log | grep -E "(feishu|lark|websocket)" -i

# 查看断开-重连循环频率
grep -E "Lark.*connected|Lark.*disconnected|Lark.*reconnect" ~/.hermes/logs/gateway.log | tail -30
```

### 3. 确认 Webhook 端口状态

```bash
# webhook 端口默认 8765（仅 WebSocket 不可用时 fallback）
lsof -i :8765 2>/dev/null || echo "端口未监听（WebSocket 模式正常状态）"

# 检查 config.yaml 中的 webhook 配置
grep -A5 "webhook" ~/.hermes/config.yaml
```

### 4. 检查飞书平台配置

```bash
# 查看飞书 webhook 相关配置
grep -B2 -A10 "feishu:" ~/.hermes/config.yaml

# 检查是否有 webhook_port 配置
grep "webhook_port" ~/.hermes/config.yaml
```

## 状态判断表

| 发现 | 结论 | 行动 |
|------|------|------|
| Gateway socket 存在 + 进程存活 | Gateway 正常 | 无需操作 |
| 飞书 WebSocket 频繁断开但自动重连 | 服务器端 keepalive 超时 | 正常行为，无需修复 |
| 飞书 WebSocket 断开后无法重连 | 网络或凭据问题 | 检查网络连接、飞书 App 配置 |
| webhook 端口 8765 监听中 | WebSocket fallback 已激活 | 说明 WebSocket 完全失效，需排查 |
| Unix socket 不存在 | Gateway 异常 | 执行 Gateway 重启流程 |

## 优化建议（可选）

如果频繁断连影响使用，可尝试：

1. **调整 keepalive 频率**（需修改 Hermes 源码或飞书配置）
2. **使用固定 IP 域名**减少 NAT 超时风险
3. **配置负载均衡健康检查**避免连接被中间层关闭

## 与 Gateway 崩溃诊断的区别

本诊断针对**单平台（飞书）连接问题**，而 `gateway-crash-diagnosis.md` 针对 **Gateway 进程整体异常**。两者独立，按症状选择对应流程。
