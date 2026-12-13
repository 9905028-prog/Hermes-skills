# Cron 任务调试指南

## 常见症状

| 症状 | 诊断命令 | 原因 |
|------|----------|------|
| 任务显示"ok"但无内容 | `ls ~/AppData/Local/hermes/cron/output/<job_id>/` | 任务被中断，只有 prompt 模板 |
| 任务未推送 | `hermes cron list` 查看 `deliver` 字段 | `deliver: "origin"` 不回传微信 |
| 手动运行无输出 | `hermes cron run <job_id>` | 任务在下一个调度周期执行，非立即 |

## 诊断步骤

### 1. 检查输出文件

```bash
ls -la ~/AppData/Local/hermes/cron/output/<job_id>/
wc -l ~/AppData/Local/hermes/cron/output/<job_id>/*.md
```

**判断标准**：
- 正常：150+ 行，包含实际内容
- 异常：179 行左右，只有 prompt 模板（以 `## Response` 结尾但无实际输出）

### 2. 检查 deliver 配置

```bash
hermes cron list | grep -A5 "<job_id>"
```

**修复**：
```bash
hermes cron update <job_id> --deliver weixin
```

### 3. 手动触发验证

```bash
hermes cron run <job_id>
```

**注意**：`hermes cron run` 不会立即执行，任务会在下一个调度 tick 运行。

## 解决方案

### 方案 A：简化 prompt

**问题**：复杂 prompt（图表生成 + 多数据源）超时中断

**修复**：
1. 移除图表生成步骤
2. 减少数据源数量
3. 改用更轻量的 API（如新浪财经而非 Yahoo Finance）

```bash
hermes cron update <job_id> --prompt "简化后的 prompt..."
```

### 方案 B：拆分任务

**问题**：单个 cron 任务过于复杂

**修复**：
```bash
# 任务 A：数据收集（纯文本，5 分钟内）
hermes cron create --schedule "0 9 * * *" --name "数据收集" --prompt "..."

# 任务 B：简报生成（依赖任务 A 的输出）
hermes cron create --schedule "0 10 * * *" --name "简报生成" --prompt "..."
```

### 方案 C：增加超时

```bash
hermes cron update <job_id> --timeout 600
```

## Yahoo Finance 403 错误

**问题**：直接 curl/python 请求 Yahoo Finance 返回 403

**修复**：
1. 使用浏览器工具模拟（`browser_navigate`）
2. 改用新浪财经 API（`finance.sina.com.cn`）
3. 使用 Investing.com API

```python
# 新浪财经 API 示例
import urllib.request
url = "https://hq.sinajs.cn/t=sz000001"  # 上证指数
```

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-09 | 初始版本，源自 6 月 9 日盘前简报调试 |
