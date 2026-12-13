# API 状态记录 (2026-10-23 更新)

## 大盘指数行情

| 接口 | 状态 | 备注 |
|------|------|------|
| 腾讯财经 `qt.gtimg.cn/q=sh000001` | ✅ 主源 | GBK编码，字段[37]=成交额(万元)需÷1e4转亿元，最稳定 |
| 新浪财经 `hq.sinajs.cn/list=s_sh000001` | ⚠️ 备用 | 有时超时，正则需用 `var hq_str_s_sh000001="..."` 前缀 |
| 东方财富 push2 `ulist.np/get` | ⚠️ 间歇可用 | 首次请求成功，连续请求易被WAF断开 |
| 东方财富 push2 `qt/stock/get` | ❌ 连接重置 | 个股实时行情连接被重置，不可用 |

## 搜索/资讯

| 接口 | 状态 | 备注 |
|------|------|------|
| Tavily Search API | ✅ 推荐 | 含 `answer` 字段自动摘要 + `results` 链接，适合市场资讯 |
| web_search/ddgs | ❌ macOS不可用 | DuckDuckGo/Bing/Google 在本环境超时 |

## 板块数据

| 接口 | 状态 | 备注 |
|------|------|------|
| 东方财富行业板块 `fs=m:90+t:2` | ❌ 被WAF拦截 | `Remote end closed connection`，重试无效 |
| 东方财富概念板块 `fs=m:90+t:1` | ❌ 被WAF拦截 | 同上 |
| 新浪行业板块 API | ❌ 已下线 | 返回 `{"__ERROR":3,"__ERRORMSG":"Service not found"}` |
| 腾讯行业板块 | ❌ 无数据 | 返回 `v_pv_none_match="1"` |
| **通达信 `eltdx.board_quotes()`** | ✅ 可用 | 返回269个板块实时行情，需 `pip install eltdx`，cron 不可用 |

**降级方案**：
- 手动交互场景：使用 `eltdx` 库获取结构化板块数据
- Cron 场景：通过 Tavily 搜索获取（`"A股收盘 热点板块"`），标注为"网络搜索"来源

## 北向资金

| 接口 | 状态 | 备注 |
|------|------|------|
| 东方财富实时接口 `kamt.rtmin/get` | ✅ 已验证 | 返回 s2n 数组，盘前数据可能不完整 |
| 东方财富日度接口 `kamt.day/get` | ❌ HTTP 404 | 2026-07-20 起已失效 |

## 涨跌停统计

| 接口 | 状态 | 备注 |
|------|------|------|
| 东方财富 push2 涨跌幅排序 | ⚠️ 需控制频率 | 连续请求易返回空，间隔≥2秒 |
| 东方财富 datacenter `RKZTZD` 等 | ❌ 已失效 | code=9501 "报表配置不存在" |

## 个股财务数据

| 接口 | 状态 | 备注 |
|------|------|------|
| 东方财富 datacenter `RPT_F10_FINANCE_MAINFINADATA` | ✅ 已验证 | 内部列名（无下划线），万元单位 |
| 新浪财经 `vFD_FinanceSummary` 页面 | ❌ JS渲染 | curl无法获取表格数据 |

## 2026-10-23 新增测试结果

| 接口 | 状态 | 备注 |
|------|------|------|
| 同花顺 `data.10jqka.com.cn` | ❌ 403 | Nginx IP 封禁 |
| 同花顺 `q.10jqka.com.cn/thshy/` | ❌ JS渲染 | SPA页面，curl无法获取 |
| 财联社 `cls.cn/api/*` | ❌ SPA | 只能获取HTML框架 |
| 雪球 `stock.xueqiu.com` | ❌ 需登录 | error_code=400016 |
| 东方财富 `RPT_INDUSTRY_DETAIL` | ❌ 9501 | 报表配置不存在 |
| 东方财富 `RPT_INDUSTRY_CHANGE` | ❌ 9501 | 报表配置不存在 |
| 新浪 `getHQNodeData node=hs_a_a` | ⚠️ 北交所 | 仅返回北交所数据 |
| 东方财富 `push2ex.eastmoney.com` | ❌ 空响应 | WAF拦截，同push2 |
| **通达信 `eltdx.board_quotes()`** | ✅ 可用 | 269个板块，TCP 7709协议 |

## 工具约束 (Cron 环境)

- `execute_code` 在 cron 模式下被禁用，必须使用 `terminal` + `curl`
- 腾讯财经 GBK 编码可直接用 Python `urllib.request` 解码，无需 `iconv`
- Tavily API 需 POST JSON，Content-Type 为 `application/json`
- 东方财富 push2 接口请求间隔 ≥2 秒，否则间歇返回空

## 数据源脚本位置

- 主脚本：`~/.hermes/scripts/cron_stock_review.py`
- 输出目录：`~/.hermes/cron/output/03e8cceb2e0b/`
