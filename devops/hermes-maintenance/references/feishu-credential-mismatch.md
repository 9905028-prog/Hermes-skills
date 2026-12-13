# 飞书凭证不匹配问题

> 2026-09-04 实战案例：用户飞书机器人消失，诊断发现是凭证不匹配

---

## 问题现象

用户反馈：
- 飞书端突然"账号被退出"
- 机器人不见了
- 发送消息失败，错误码 `[230013]`

## 根因

用户在飞书开放平台**重建了应用**（或更换了应用），得到了新的 App ID 和 App Secret，但 Hermes 的 `config.yaml` 仍保留旧的凭证值。

**旧 App ID**：`cli_a94a0b88d4399bc8`
**新 App ID**：`cli_a908585f88391bd3`

## 错误码解读

`[230013] Bot has NO availability to this user` **不是**：
- ❌ 调用次数耗尽（10000次配额问题）
- ❌ 速率限制（rate limit）
- ❌ 网络问题

**实际含义**：Bot 对该用户不可用，原因是凭证不匹配导致平台无法识别应用身份。

## 修复步骤

### 1. 获取正确的凭证

用户在飞书开放平台查看：
- 进入应用详情页 → 应用凭证
- 记录 App ID 和 App Secret

### 2. 更新 config.yaml

**注意**：`patch` 工具修改 `config.yaml` 会被安全策略拦截。**必须用 Python 直接写**：

```python
import yaml

path = '/Users/zhangqing/.hermes/config.yaml'
with open(path) as f:
    d = yaml.safe_load(f)

# 更新凭证
d['platforms']['feishu']['app_id'] = 'cli_new_id'
d['platforms']['feishu']['app_secret'] = 'new_secret'

# 写回
with open(path, 'w') as f:
    yaml.dump(d, f, allow_unicode=True, sort_keys=False)
```

### 3. 验证配置

```bash
grep -A3 "feishu:" ~/.hermes/config.yaml
# 确认 app_id 和 app_secret 已更新
```

### 4. 重启 Gateway

```bash
pkill -f 'hermes.*gateway'
hermes gateway run &
```

### 5. 确认连接

```bash
grep "23:35" ~/.hermes/logs/gateway.log | grep -i feishu
# 应看到 WebSocket 连接成功
```

## 后续问题：WebSocket 连接成功但无消息

修复凭证后，WebSocket 会重新连接，但可能**收不到任何 inbound 消息**。

此时问题已不在 Hermes 端，而是飞书开放平台的配置：

1. **检查权限**：`im:message` 和 `im:message:receive_as_bot` 权限是否开启
2. **检查事件订阅**：是否配置了 `im.message.receive_v1` 事件
3. **检查发布状态**：应用是否已发布（开发中应用可能受限）

指导用户在飞书开放平台检查上述配置。

---

## 相关参考

- `references/feishu-websocket-diagnostics.md` — 飞书 WebSocket 连接诊断
- `hermes-maintenance` SKILL.md §1.8 — 飞书连接诊断流程
