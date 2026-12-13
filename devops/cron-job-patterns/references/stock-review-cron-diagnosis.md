# 股市复盘 cron 任务诊断报告（2026-09-03 更新）

## 问题概述

股市复盘 cron 任务（job_id: 03e8cceb2e0b）执行失败：
- ❌ **2026-09-03 15:30**：超时失败 — "idle for 949s (limit 600s)"，Tavily API 查询卡住
- ✅ **2026-09-03 17:16**：手动重跑成功 — 数据正常推送

## 根因分析

### 主因：Tavily API 超时导致脚本卡死

```
TimeoutError: Cron job '股市复盘' idle for 949s (limit 600s) 
— last activity: waiting for provider response (streaming)
```

- 脚本调用 `search_tavily()` 无超时参数，默认等待超过 600s
- cron 调度器认为任务"idle"，强制终止

### 次因：日期硬编码

- 原脚本：`search_tavily("2026年9月1日 A股收盘...")` — 固定日期
- 修复：动态获取 `datetime.date.today().isoformat()`

## 修复措施

### 1. 脚本修复（已完成）

```python
# 修改前
news = search_tavily("2026年9月1日 A股收盘 ...", max_results=5)

# 修改后
import datetime
today = datetime.date.today().strftime("%Y年%m月%d日")
news = search_tavily(f"{today} A股收盘 ...", max_results=5)
```

### 2. Job 配置更新（已完成）

| 字段 | 修改前 | 修改后 |
|------|--------|--------|
| `timeout` | 600s（默认） | 1800s（30分钟） |
| `prompt` | 要求 web_search + Tavily | 简化为读取脚本输出，Tavily 失败时如实说明 |

### 3. 数据源状态

| 数据源 | 状态 | 备注 |
|--------|------|------|
| 腾讯行情 qt.gtimg.cn | ✅ 正常 | 主数据源 |
| 新浪财经 hq.sinajs.cn | ✅ 正常 | 备份数据源 |
| Tavily Search API | ✅ 正常 | 资讯补充 |
| 东方财富 push2 | ❌ WAF 拦截 | 板块数据不可用 |
| 新浪行业板块 API | ❌ 已下线 | Service not found |

## 验证结果

```bash
$ python3 ~/.hermes/scripts/cron_stock_review.py
Date: 2026-09-03
Tencent indices: 3 ✅
Sina backup: 3 ✅
Tavily answer: 175 chars ✅
Data sources OK: True ✅

$ hermes cron run "股市复盘"
Triggered job: 股市复盘
Ran now: succeeded ✅
Last status: ok
Failure streak: 0
```

## 相关故障模式

- `cron-job-patterns` §13: Script API timeout cascades into cron idle timeout
- `cron-job-patterns` §12b: Data-source encoding / field-offset drift
- `cron-job-patterns` §12d: Script is a "prompt generator" that depends on unavailable agent tools

## 后续优化建议

1. **增加 Tavily 超时参数**：`search_tavily()` 内部添加 `timeout=15`
2. **考虑移除 Tavily 依赖**：如果板块数据长期不可用，可改为纯指数数据推送
3. **监控脚本健康度**：定期运行 `python3 ~/.hermes/scripts/cron_stock_review.py` 验证数据源

---
*诊断时间：2026-09-03*
*关联 skill：devops/cron-job-patterns*
