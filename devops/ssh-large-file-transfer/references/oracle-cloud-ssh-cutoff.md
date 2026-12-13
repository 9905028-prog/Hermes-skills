# Oracle Cloud 免费实例 SSH 连接切断行为实测记录

## 现象

Oracle Cloud 免费实例（ARM Ampere、2核、1G内存）的网络中间件会在 **持续数据流 ~8 秒后切断 SSH 连接**，表现为：
- `Connection to <host> closed by remote host`
- `lost connection`
- rsync: `unexpected end of file`
- sftp: 传输中断

## 实测数据（2026-11-21）

| 测试 | 文件大小 | 结果 | 耗时 | 备注 |
|------|----------|------|------|------|
| scp | 100KB | ✅ 成功 | ~8.7s | 阈值附近勉强通过 |
| scp | 1MB | ❌ 失败 | ~7.8s | 被切断 |
| scp | 5MB | ❌ 失败 | ~9.7s | 被切断 |
| scp | 30MB | ❌ 失败 | ~8-9s | 被切断 |
| rsync -az | 30MB (零文件) | ✅ 成功 | ~7.5s | 实际传输极小（可压缩） |
| rsync -a | 30MB (加密文件) | ❌ 失败 | ~5-8s | 高熵不可压缩，全量流 |
| rsync --partial | 21MB | 可行但慢 | 需~30次重试 | 每次仅传 ~600KB |
| sftp put | 21MB | ❌ 失败 | ~5-8s | 被切断 |
| 分块 scp (500KB) | 21MB | ✅ 成功 | ~30s | 42块 x 1.5s，单块<2s |

## 关键参数

- **切断阈值**：~8 秒持续数据流
- **安全分块大小**：500KB（单块传输 1-2 秒，留足裕度）
- **文件大小阈值**：1MB（经验值，<1MB 通常能在 8 秒内完成）

## 根因分析

Oracle Cloud 免费实例前置的网络中间件（非 sshd 配置）监控 TCP 连接的持续数据传输时长。一旦单连接持续发送数据超过 ~8 秒，中间件发送 RST 包切断连接。这解释为什么：
- sshd 配置的 ClientAliveInterval/CountMax 无效（中间件在 TCP 层切断）
- ServerAliveInterval 客户端心跳无效（心跳包不算持续数据流）
- rsync/scp/sftp 均受影响（本质都是单连接流式传输）
- 零文件 rsync 成功（实际传输字节极少，瞬间完成）

## 规避策略对比

| 策略 | 可行性 | 耗时 | 复杂度 |
|------|--------|------|--------|
| 调大 sshd ClientAliveInterval | ❌ 无效 | - | 低 |
| 客户端 ServerAliveInterval | ❌ 无效 | - | 低 |
| rsync --partial 重试 | ✅ 可行 | 数分钟 | 中 |
| **分块 scp + 远端 cat** | ✅ 推荐 | **~30秒** | 低 |
| 升级 VPS 付费规格/用 VLESS-Reality | ✅ 根治 | - | 高 |

## 推荐配置

```bash
# 1MB 阈值，500KB 分块
THRESHOLD=1048576
CHUNK_SIZE=500k
```
