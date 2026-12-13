# Cron 任务微信推送故障排查指南

> **文档日期**: 2026-06-21
> **适用场景**: Cron 任务推送微信失败

---

## 常见故障类型

### 1. 依赖缺失

**症状**:
```
delivery error: Weixin requirements not met. Need aiohttp + cryptography.
```

**诊断**:
```bash
pip show aiohttp cryptography
```

**修复**:
```bash
# 检查是否版本显示为 None（表示包损坏）
# 修复损坏的包
pip install --ignore-installed --no-deps cryptography
```

---

### 2. 推送限流

**症状**:
```
delivery error: Weixin send failed: iLink sendmessage rate limited; cooldown active for 30.0s
```

**原因**:
- 多个 cron 任务在同一时间段推送
- 微信 iLink 对短时间内多次推送有频率限制

**修复**:
1. 拉开推送时间间隔（最小 15 分钟）
2. 避免早间任务（07:30-08:30）集中推送
3. 将任务分散到不同时间段

**推荐时间分布**:
| 任务 | 推荐时间 | 间隔 |
|------|----------|------|
| 每日武汉天气 | 07:30 | - |
| 每日新闻摘报 | 08:00 | +30 分钟 |
| 技能库日常巡检 | 08:15（周日） | +15 分钟 |
| 盘前简报 | 09:15 | +60 分钟 |
| 国际商品期货简报 | 10:15 | +60 分钟 |
| 股市复盘 | 15:30 | - |

---

### 3. 脚本路径缺失

**症状**:
```
Script not found: C:\Users\Administrator\AppData\Local\hermes\scripts\skill_inspection.sh
```

**原因**:
- 脚本被删除或移动
- cron 任务引用了不存在的脚本

**修复**:
1. 恢复脚本到预期路径
2. 或修改 cron 任务，移除 `script` 字段，改用 agent 模式执行

---

### 4. 推送内容为空

**症状**:
- 任务执行成功但微信未收到消息

**原因**:
- `no_agent: true` + 脚本无输出 = silent
- 输出被压缩或截断

**修复**:
1. 改用 agent 模式（`no_agent: false`）
2. 确保脚本有非空输出
3. 检查压缩配置

---

## 诊断流程

```bash
# 1. 查看 cron 任务状态
hermes cron list

# 2. 检查最近推送错误
hermes cron list | grep -A5 "last_delivery_error"

# 3. 验证 Python 依赖
pip show aiohttp cryptography

# 4. 检查脚本是否存在
ls -la ~/.hermes/scripts/

# 5. 查看 cron 输出文件
ls -la ~/.hermes/cron/output/<job-id>/
```

---

## 快速修复命令

```bash
# 修复依赖
pip install --ignore-installed --no-deps cryptography

# 调整推送时间（示例：将新闻摘报改为 08:00）
hermes cron update <job-id> --schedule "0 8 * * *"

# 手动触发测试
hermes cron run <job-id>
```

---

## 验证清单

- [ ] `aiohttp` 和 `cryptography` 已安装且版本正常
- [ ] 推送时间间隔 ≥ 15 分钟
- [ ] 脚本路径存在（如使用脚本模式）
- [ ] 输出内容非空
- [ ] 手动触发测试成功
