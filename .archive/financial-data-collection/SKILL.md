---
name: financial-data-collection
category: research
description: Multi-source financial/market data collection with fallback chains, rate limit handling, and structured report generation
triggers:
  - market data
  - stock data
  - financial data
  - API fallback
  - rate limit
  - data collection
  - market review
  - 股市复盘
  - 股票数据
version: "2.0.0"
created: 2026-06-17
updated: 2026-10-23
---

# Financial Data Collection

Multi-source data collection with automatic fallback chains for financial/market data. Handles rate limiting, API failures, and produces structured reports.

## 数据源优先级 (2026-10-23 更新)

### 大盘指数
1. **腾讯财经**: `qt.gtimg.cn/q=sh000001,sz399001,...` ✅ 主源
2. **新浪财经**: `hq.sinajs.cn/list=s_sh000001` ✅ 备用（GBK编码）

### 板块数据
1. **通达信(eltdx)**: `client.helpers.board_quotes()` ✅ 已验证可用（269个板块）
   - 无需鉴权，不封IP
   - 返回结构：`{code, name, last_price, change_pct, amount_billion}`
   - 需提前 `pip install eltdx`
2. **东方财富 push2**: ❌ WAF拦截（RemoteDisconnected）
3. **同花顺**: ❌ 403 Nginx封禁

### 北向资金
1. **东方财富实时接口**: ✅ 已验证（但2024-08起部分字段断供）

### 个股财务数据
1. **东方财富 datacenter**: ✅ 需加 `columns` 参数

## 🔴 失败模式

### 1. 东方财富 push2 板块接口 WAF 拦截
**触发条件**: `push2.eastmoney.com/api/qt/clist/get` 返回空响应
**缓解措施**: 改用通达信 eltdx 库

### 2. 新浪财经行业板块接口下线
**触发条件**: 返回 `{"__ERROR":3,"__ERRORMSG":"Service not found"}`
**缓解措施**: 已废弃，改用通达信

## 🛠 工具使用

```python
# 通达信板块数据
import eltdx
client = eltdx.Client()
client.connect()
data = client.helpers.board_quotes()

# 解析
rows = []
for row in data.rows:
    rows.append({
        "name": row.board_name,
        "code": row.board_code,
        "change_pct": round(row.change_pct, 2),
        "amount_billion": round(row.amount / 1e8, 2),
    })
```

## 📊 报告生成

板块数据包含：涨幅榜Top20、跌幅榜Top10、总板块数、涨跌家数统计。

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 硬编码东方财富 push2 / 同花顺作为板块主源 | 已失效（WAF RemoteDisconnected / 403 Nginx），板块主源固定用通达信 eltdx |
| 未 `pip install eltdx` 直接 import | 先装依赖；装失败则回退腾讯财经指数源，并显式报告板块数据缺口 |
| 用新浪财经接口做板块数据 | 该接口已下线（`{"__ERROR":3}`），仅用于大盘指数备用 |
| 北向资金字段为占位值仍出结论 | 检测占位值（2024-08 起部分字段断供），缺失即标注数据缺口 |
| 数据源失败后静默跳过 | 显式标注降级路径与缺口，供报告注明 |

## 验证清单

- [ ] eltdx 已安装并 `connect()` 成功
- [ ] 板块总数校验（当前约 269 个，数量明显偏离需报告）
- [ ] 每行含 name / code / change_pct / amount_billion 且金额已按 1e8 换算
- [ ] 东方财富 datacenter 请求带 `columns` 参数
- [ ] 大盘指数主源（腾讯）失败时已切新浪备用并报告
- [ ] 报告已标注数据缺口与所用降级路径

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.1 | 2026-10-25 | 每周技能维护补齐 🚫反例与黑名单、验证清单（内容取自既有失败模式与取数规则，无新增技术结论） |
| 2.0.0 | 2026-10-23 | 新增通达信eltdx作为板块数据源（替代失效东财接口） |
| 1.8.0 | 2026-09-01 | 新增Tavily Search API；更新api-status.md |
| 1.7.0 | 2026-08-04 | 北向资金占位值检测 |
