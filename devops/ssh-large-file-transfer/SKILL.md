---
name: ssh-large-file-transfer
description: SSH 大文件分块传输策略
version: 1.0.0
author: Hermes Agent
license: MIT
category: devops
metadata:
  hermes:
    tags: [ssh, file-transfer, oracle-cloud, chunked-transfer]
    related_skills: [vps-watchdog, proxy-server, cron-job]
---

# SSH 大文件分块传输

Oracle Cloud 免费实例网络中间件在 ~8 秒持续数据流后切断 SSH 连接。

## When to Use

- 向 Oracle Cloud 免费实例传输大文件（>1MB）时出现 "Connection closed by remote host"
- 任何 SSH 传输大文件时 scp/rsync/sftp 在 ~8 秒后被切断
- 需要可靠传输加密文件（高熵、不可压缩）到易断连的 VPS

## 核心规则

Oracle Cloud 免费实例网络中间件在 ~8 秒持续数据流后切断 SSH 连接。

1. **阈值判定**：文件 **>=1MB** 必须分块传输；<1MB 直接 scp
2. **分块大小**：500KB（`split -b 500k`），单块传输 ~1-2 秒，远低于 8 秒切断阈值
3. **传输流程**：本地 split -> 逐块 scp -> 远端 cat 合并 -> 删除分块 -> SHA256 校验
4. **校验必须**：合并后必须做 SHA256 对比，防止静默损坏

## 标准实现模板（Bash 函数）

```bash
transfer_file() {
  local host="$1" local_file="$2" remote_file="$3"
  local lsize=$(stat -f%z "$local_file" 2>/dev/null || stat -c%s "$local_file" 2>/dev/null)
  local lsha=$(shasum -a 256 "$local_file" | awk '{print $1}')

  if [ "$lsize" -lt 1048576 ]; then          # <1MB
    scp $SCP_OPTS "$local_file" "$host:$remote_file" 2>/dev/null || return 1
  else                                        # >=1MB：分块
    local chunk_dir="/tmp/ssh-chunks-$$"
    rm -rf "$chunk_dir"; mkdir -p "$chunk_dir"
    cd "$chunk_dir"
    split -b 500k "$local_file" chunk_
    for chunk in chunk_*; do
      scp $SCP_OPTS "$chunk" "$host:$remote_dir/$chunk" 2>/dev/null || { cd -; rm -rf "$chunk_dir"; return 1; }
    done
    ssh $SSH_OPTS "$host" "cat $remote_dir/chunk_* > '$remote_file' && rm -f $remote_dir/chunk_*" 2>/dev/null || { cd -; rm -rf "$chunk_dir"; return 1; }
    cd -; rm -rf "$chunk_dir"
  fi
  local rsha=$(ssh $SSH_OPTS "$host" "sha256sum '$remote_file' | awk '{print \$1}'" 2>/dev/null)
  [ "$rsha" = "$lsha" ] || return 1
}
```

## SSH 选项常量

```bash
SSH_OPTS="-o BatchMode=yes -o ConnectTimeout=15 -o ServerAliveInterval=10"
SCP_OPTS="-o BatchMode=yes -o ConnectTimeout=15 -q"
```

## 为什么不直接用 rsync --partial

- rsync --partial 可行但需 **~30 次重试**（每次仅传 ~600KB 即被切断），总耗时数分钟
- 分块 scp 单次通过，总耗时 ~30 秒（21MB / 500KB = 42 块 x 1.5s）
- rsync -z 压缩对加密文件（高熵）无效，仍走全量流

## 实际应用：hermes-backup-to-vps.sh（2026-11-21 固化）

双 VPS 加密备份脚本已按此策略重写，解决每天凌晨 3 点固定告警（scp 21MB full 文件被 8 秒切断）。

**防误报三层设计（新增，核心）：**

1. **分块传输**：`split -b 500k` + 逐块 scp + 远端 `cat` 合并 + SHA256 校验（单块 <2 秒，避开 8 秒切断）
2. **自动重试**：每个文件失败重试 2 次（间隔 30s，覆盖瞬时抖动）
3. **新鲜度兜底**：若 VPS 上存在 **48h 内**的成功备份，即使本次传输失败也降级为 `ℹ️ info` 不推送（exit 0）
   - **关键**：只有 VPS 上连续无 48h 备份才真正告警，避免每天固定刷屏误报

**为何必须 48h 兜底：** Oracle Cloud 8 秒切断是持续性的（不是偶发），若无兜底，备份任务会每天固定失败告警——这正是用户抱怨的"频繁错报"根源。

## SSH 握手被拒（kex_exchange_identification: Connection closed）

**现象：** TCP 22 可达但 SSH 在 KEX 阶段被拒（`kex_exchange_identification: Connection closed by remote host`）。

**根因：** 大量高频 SSH 连接（探活 + 备份 + 手动测试）触发 VPS 侧 **fail2ban 或 sshd 速率限制**，临时封禁源 IP（通常 10min-1h 自动解除）。

**规避：**
- 探活脚本 **TCP 预检**：TCP 不可达直接 down，不再浪费 SSH 连接
- 探活 SSH 尝试 3→2 次，DEGRADED 阈值 3→4 轮
- 备份用分块传输（单连接时长 <2 秒，降低触发概率）
- 长期方案：VPS 侧 fail2ban 白名单 Mac 出口 IP（需 SSH 恢复后 sudo 配置）

## 失败模式编码

| 现象 | 根因 | 规避 |
|------|------|------|
| scp 大文件卡住 8 秒后 "Connection closed" | Oracle Cloud 中间件按流持续时间切断 | 分块 <=500KB，单块 <2 秒 |
| rsync 大文件反复 "unexpected end of file" | 同根因，rsync 单连接流式传输 | 改分块 scp + 远端 cat |
| sftp put 大文件中断 | 同根因 | 分块 scp + 远端 cat |
| 合并后文件损坏无感知 | 网络中间件可能截断未报错 | **必须** SHA256 校验 |

## 验证清单

- [ ] 文件大小判定逻辑正确（1MB 阈值）
- [ ] 分块大小 500KB（可按实测调整 256KB-1MB）
- [ ] 远端合并用 cat 通配符，按字典序自动排序
- [ ] 合并后立即删除分块，不留垃圾
- [ ] 本地/远端 SHA256 全等才算成功
- [ ] 失败任一步骤立即返回非 0，上层记录失败详情

## 相关参考

- `references/oracle-cloud-ssh-cutoff.md` — Oracle Cloud 免费实例 SSH 切断行为实测记录

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收任务 | 确认源文件路径、目标主机、远程路径已提供 |
| **CP-2** | 传输前 | 验证 SSH 连通性（`ssh -o BatchMode=yes -o ConnectTimeout=5 host true`） |
| **CP-3** | 分块决策 | 文件 >=1MB → 分块；<1MB → 直传 |
| **CP-4** | 合并后 | 本地/远端 SHA256 对比，不等则回滚并报错 |
| **STOP** | 任一步骤失败 | 立即清理临时分块，返回非 0，上层记录失败详情 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 大文件直接 scp/rsync/sftp | >=1MB 必须分块 (500KB) |
| 合并后不做 SHA256 校验 | 必须校验，防止静默损坏 |
| 分块传输失败不清理临时文件 | 失败分支立即 rm -rf chunk_dir |
| 忽略 8 秒切断阈值 | 单块传输必须 <2 秒 |
| 探活/备份高频 SSH 不加 TCP 预检 | 先 TCP 预检，不可达直接 down |
| 单一备份失败即告警 | 48h 新鲜度兜底：VPS 有 48h 内成功备份则降级 info |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-11-21 | 初始：Oracle Cloud 8 秒切断分块传输策略 |
| 1.1.0 | 2026-11-22 | 补充🔴检查点、🚫反例与黑名单、版本历史（周维护修复 P1） |
