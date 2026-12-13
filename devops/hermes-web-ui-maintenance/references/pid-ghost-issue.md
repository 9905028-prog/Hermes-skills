# hermes-web-ui PID 文件幽灵问题排查

## 问题描述

`hermes-web-ui status` 显示服务正在运行，但实际无法访问，HTTP 请求失败。

## 根因分析

`hermes-web-ui` 的 `status` 命令仅检查 `~/.hermes-web-ui/server.pid` 文件是否存在，**不验证 PID 对应的进程是否真的存活**。

当服务异常退出（如 OOM、崩溃、被强制终止）时，PID 文件可能未被清理，导致 `status` 误报 "running"。

## 诊断流程

```bash
# Step 1: 查看 status 输出
hermes-web-ui status
# 输出: ✓ hermes-web-ui is running (PID: 12345)

# Step 2: 读取 PID 文件
cat ~/.hermes-web-ui/server.pid
# 输出: 12345

# Step 3: 验证进程是否真的存在
ps aux | grep 12345 | grep -v grep
# 如果无输出 → 进程已死，PID 文件是幽灵

# Step 4: 验证端口是否被监听
netstat -ano | findstr :8648
# 如果无输出 → 端口未被监听，服务确实已死

# Step 5: 验证 HTTP 响应
curl -s -o /dev/null -w "%{http_code}" http://localhost:8648
# 如果返回 000 或连接失败 → 服务不可用
```

## 修复步骤

```bash
# 1. 停止服务（即使它已死）
hermes-web-ui stop

# 2. 清理残留 PID 文件
rm -f ~/.hermes-web-ui/server.pid

# 3. 清理可能残留的 node 进程（谨慎使用）
# 仅当确认没有其他 hermes-web-ui 实例运行时才执行
taskkill /F /IM node.exe  # Windows
# 或
pkill -f "hermes-web-ui"  # Linux/macOS

# 4. 重新启动
hermes-web-ui start 8648

# 5. 验证
sleep 2
netstat -ano | findstr :8648
curl -s -o /dev/null -w "%{http_code}" http://localhost:8648
```

## 替代启动方式

当 `hermes-web-ui` CLI 包装器有问题时，直接用 node 启动：

```bash
node "C:\home\gc\.npm-global\node_modules\hermes-web-ui\dist\server\index.js" --port 8648
```

这绕过 CLI 的 PID 文件管理，直接启动服务器。

## 预防措施

1. **定期清理**: 每天检查一次 `hermes-web-ui status` 和端口监听状态
2. **添加 watchdog**: 用 cron 任务定期验证服务健康状态
3. **日志监控**: 关注 `~/.hermes-web-ui/server.log` 中的异常退出信息

## 相关

- [Windows 文件锁定问题排查](windows-file-locking.md)
- [Hermes Agent 状态检查](../../hermes-agent/references/status-check.md)
