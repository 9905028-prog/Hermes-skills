# Cron 任务投递机制

## 问题描述
Cron 任务执行后，内容没有推送到微信，而是静默丢失。

## 根因分析

### deliver 参数行为

| 值 | 行为 | 适用场景 |
|----|------|----------|
| `origin` | 投递回创建任务的会话上下文 | 交互式任务，用户当前在对话中 |
| `weixin` | 主动推送到微信 Home 频道 | 定时任务，用户不在对话中 |
| `all` | 推送所有连接渠道 | 广播式通知 |

### 关键发现
**`deliver: "origin"` 不会主动推送到微信！**

Cron 任务在后台独立运行，没有活跃的微信会话上下文。`origin` 只会把结果投递到"创建任务时的会话"，但如果用户不在那个会话中，就看不到结果。

## 解决方案

### 1. 修改 deliver 参数
```yaml
# 错误配置
deliver: "origin"

# 正确配置
deliver: "weixin"
```

### 2. 在 Prompt 中明确使用 send_message
```
## 推送
使用 send_message(target='weixin', message=格式化后的文本) 发送到微信。
```

### 3. 验证 send_message 是否可用
```bash
# 在终端测试
hermes send --to weixin --message "测试消息"
```

或在 Python 中：
```python
import json, urllib.request

# 调用 Hermes send_message API
data = json.dumps({"target": "weixin", "message": "测试"}).encode()
req = urllib.request.Request("http://localhost:8080/api/send", data=data, headers={"Content-Type": "application/json"})
resp = urllib.request.urlopen(req)
print(resp.read())
```

## 调试步骤

1. **检查 cron 任务配置**
   ```bash
   hermes cron list
   ```
   查看 `deliver` 字段

2. **检查输出文件**
   ```bash
   ls ~/AppData/Local/hermes/cron/output/<job_id>/
   ```
   确认任务是否实际执行并生成了内容

3. **验证 send_message 可用**
   手动执行一次 `send_message(target='weixin', ...)` 测试推送

4. **检查 delivery_error**
   ```bash
   hermes cron list | grep delivery_error
   ```
   如果有错误信息，根据错误调整配置

## 常见错误

| 错误 | 原因 | 修复 |
|------|------|------|
| 任务执行了但没收到消息 | `deliver: "origin"` | 改为 `deliver: "weixin"` |
| send_message 报错 tool not found | Cron 任务未加载 send_message 工具 | 在 enabled_toolsets 中添加 |
| 消息内容被截断 | 内容超过平台限制 | 分段发送或精简内容 |

## 参考
- `../openclaw-imports/search/references/cron-news-scraper.md` — 完整的 Cron 新闻抓取方案
