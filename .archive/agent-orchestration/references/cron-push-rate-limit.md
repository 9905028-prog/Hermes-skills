# Cron 推送限流诊断参考文档

## 问题现象

`hermes cron list` 输出显示：
```
Last run:  2026-06-10T07:01:26.546038+08:00  ok
⚠ Delivery failed: delivery error: Weixin send failed: iLink sendmessage rate limited: ret=-2 errcode=None errmsg=rate limited
```

## 诊断流程

1. **确认任务执行状态**：`Last run: ok` 表示任务本身执行成功
2. **确认推送失败原因**：`rate limited: ret=-2` 是微信 iLink 接口限流
3. **确认非永久失败**：限流是临时性的，等待后会自动恢复

## 限流根因：每日消息配额（非仅时间间隔）

**2026-06-28 诊断发现**：即使任务间隔 15~60 分钟，只要一天内推送次数超过 iLink 每日配额，后续全部报 `rate limited`。

| 场景 | 每日推送次数 | 结果 |
|------|------------|------|
| 修改前（工作日） | 5 次 | 部分触发限流 |
| 修改前（周日） | 8 次 | 全部限流 |
| 修改后（工作日） | 3 次 | 不触发限流 |
| 修改后（周日） | 4 次 | 不触发限流 |

**结论**：iLink 有每日消息配额上限，不是单纯的时间间隔问题。

## 解决方案

### 方案 1：合并同类任务（推荐）

将多个相似任务合并为一个，减少推送次数。

**合并原则**：
- 天气 + 新闻 → 一个任务（07:30）
- 盘前简报 + 期货简报 → 一个任务（09:15）
- 技能巡检 + 进化 + 整理 → 一个任务（周日 09:00）

**创建合并任务**：
```bash
# 正确方式：--script + --skill 组合
hermes cron create "30 7 * * *" --name "每日天气+新闻" --deliver weixin \
  --script cron_weather_news.py --skill research/financial-data-collection
```

**提示词要点**：在 prompt 中明确要求"所有内容合并为一条消息推送，不要分多次发送"。

### 方案 2：拉开时间间隔

将多个推送任务分散到不同时间点，避免同时触发限流。

**示例**：
```
任务 A: 07:00 每日武汉天气
任务 B: 07:50 每日新闻摘报  ← 拉开 50 分钟间隔
```

**修改命令**：
```bash
hermes cron edit <job-id> --schedule "50 7 * * *"
```

### 方案 3：本地 fallback

配置 cron 任务同时保存本地文件，推送失败时仍有记录可查。

## hermes cron create 命令要点

### 必需参数

`hermes cron create` **必须**提供以下之一：
- `--skill <skill_name>`（关联技能）
- 或 positional prompt 参数

### 不存在的参数

`--enabled-toolsets` **不是** `cron create` 的合法参数。工具集由关联的 skill 自动决定。

### 多行提示词问题

Positional prompt 参数无法处理多行文本（shell 会拆成多个参数）。**正确做法**：

```bash
# ✅ 正确：--script + --skill 组合
hermes cron create "30 7 * * *" --name "任务名" --deliver weixin \
  --script script_name.py --skill some-skill

# ❌ 错误：多行 prompt 作为 positional 参数
hermes cron create "30 7 * * *" --name "任务名" --deliver weixin "$(cat prompt.md)"
```

### 脚本模式

使用 `--script` 时，脚本输出会作为 agent 的 prompt 上下文注入。脚本应输出任务指令文本。

```python
#!/usr/bin/env python3
print("""你是助手，需要执行以下任务：
## 任务一：...
## 任务二：...
⚠️ 所有内容合并为一条消息推送。""")
```

## 验证方法

```bash
# 查看 cron 任务状态
hermes cron list

# 手动触发测试
hermes cron run <job-id>

# 查看推送结果
# 等待下次定时执行后检查是否 still rate limited
```

## 注意事项

1. **`deliver: "origin"` ≠ 推送**：`origin` 仅表示返回到当前会话，不主动推送
2. **`deliver: "weixin"` = 主动推送**：才会发送到微信 Home 频道
3. **Cron 中 `send_message` 不可用**：scheduler.py 第 75 行禁用了 messaging 工具集
4. **限流恢复时间**：通常几小时到一天，无需手动干预
5. **每日配额上限**：iLink 有每日消息配额，不是单纯的时间间隔问题

## 相关记忆

- 微信 iLink 推送限流问题已记录到 memory
- 2026-06-10 已将"每日武汉天气"和"每日新闻摘报"时间调整为 07:00 和 07:50
