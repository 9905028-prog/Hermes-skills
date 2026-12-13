# Agent Runtime Hardening — Hermes 安全加固实践

> 基于 ECC AgentShield/GateGuard 安全模式提炼，2026-07-21 实测落地。

---

## 一、攻击面总览

```
外部输入 ─→ Prompt Injection ─→ Agent 工具执行 ─→ 数据泄露/Shell 执行
     ↓                                    ↓
   文件/图片/网页                      凭据/API Key
     ↓                                    ↓
   恶意内容污染 Memory ─→ 后续会话被污染
```

**关键原则：模型不是安全边界，政策层（工具权限 + 审批流）才是。**

---

## 二、Hermes 已加固项（v0.19.0）

| 项目 | 配置 | 效果 |
|------|------|------|
| **tool_loop_guardrails** | hard_stop_enabled=true | 循环失败超过阈值后硬停止，不无限重试 |
| **hard_stop_after** | exact_failure=3, idempotent_no_progress=3, same_tool_failure=5 | 收紧阈值，快速阻断异常 |
| **gateway.strict** | true | 禁止跳过安全检查 |
| **trust_recent_files** | 300s | 恶意文件自动信任窗口缩短 |
| **web_dist 编译** | npm run build | Web UI 加载最新安全修复 |

---

## 三、运行时安全加固清单

### 3.1 工具权限收紧（Least Agency）

```yaml
# config.yaml — 按需 deny 敏感路径
tools:
  bash:
    deny_patterns:
      - "curl \\| bash"
      - "wget \\| bash"
      - "rm -rf /"
      - "sudo "
      - "scp "
      - "nc "
  read_file:
    deny_patterns:
      - "~/.ssh/**"
      - "~/.env"
      - "**/credentials.*"
```

### 3.2 Memory 卫生

```
# 不要在 memory 中存储：
- API Key / Token / 密码
- 用户的敏感个人数据

# 高风险工作流应：
- 禁用持久化 memory（memory.enabled=false）
- 或使用项目级隔离 memory（scope=project）
```

### 3.3 外部内容消毒

所有外部输入（web_extract / 文件读取 / 图片 OCR）在送入模型前应先消毒：

```python
import re
# 零宽字符 + 双向覆盖字符扫描
def detect_hidden_unicode(text):
    patterns = [
        r'[\x{200B}\x{200C}\x{200D}\x{2060}\x{FEFF}]',   # zero-width
        r'[\x{202A}-\x{202E}]',                             # bidi override
    ]
    for p in patterns:
        if re.search(p, text, re.UNICODE):
            return True
    return False
```

---

## 四、安全事件响应协议

### 发现疑似 Prompt Injection

```
1. 立即停止当前工具执行
2. 切断外部输入源（不再读取可疑文件/网页）
3. 检查 memory 是否被污染（grep 可疑指令模式）
4. 如发现凭据暴露 → 立即轮换 API Key
5. 记录事件到日志，标记 session_id
```

### 发现凭据泄露

```
1. 立即轮换所有相关 API Key
2. 从 .env 和 config.yaml 中移除旧凭据
3. 检查是否有凭据写入 memory（必须清除）
4. 检查是否被写入日志（需要清理日志）
```

---

## 五、定期安全巡检（cron 建议）

```bash
# 每周安全巡检脚本
#!/bin/bash
echo "=== Hermes Security Scan ==="

# 1. 检查凭据是否在 memory 中
grep -rE "sk-|api_key|token|password" ~/.hermes/memories/ 2>/dev/null

# 2. 检查 config 中是否有明文密钥
grep -rE "api_key.*=.*[^\"]{10,}" ~/.hermes/config.yaml 2>/dev/null

# 3. 检查 SSH 密钥权限
ls -la ~/.ssh/ 2>/dev/null

# 4. 检查 Hermes 版本是否为最新
hermes version 2>/dev/null
```

---

## 六、ECC 安全模式对比（借鉴来源）

| ECC 模式 | 说明 | Hermes 对应 | 差距 |
|----------|------|-------------|------|
| **GateGuard** | 危险命令前置硬拦截 | tool_loop_guardrails（仅循环检测） | Hermes 无 `rm -rf /` 硬拦截 |
| **AgentShield** | `/security-scan` 命令，系统级安全审计 | 无系统化命令 | 需构建 |
| **Kill Switch** | 心跳检测，超时无响应自动杀进程组 | Hermes watchdog（仅进程恢复） | 无任务级心跳 |
| **Least Agency** | 最小权限策略 | disabled_toolsets（全局禁用） | Hermes 无动态 per-session 权限 |
| **Supply-chain IOC** | 技能/插件供应链扫描 | 无 | 需构建 |

---

## 七、版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-07-22 | 基于 ECC 安全模式提炼 Hermes 运行时加固实践 |
