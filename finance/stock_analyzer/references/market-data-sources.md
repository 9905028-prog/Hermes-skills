# A 股数据源可用性笔记（本机环境，curl 优先）

本机系统 Python（/Library/Frameworks/Python.framework 系）无 CA 证书：urllib/requests 对腾讯/新浪/Tavily 一律 SSL CERTIFICATE_VERIFY_FAILED。HTTP 数据抓取统一用 `subprocess` 调 curl（系统 TLS 正常），带 Referer 头。

## 可用（已验证）

| 数据 | 端点 | 要点 |
|---|---|---|
| 三大指数实时 | 腾讯 `qt.gtimg.cn/q=sh000001,sz399001,sz399006`（GBK 解码） | 字段 `~` 分隔：[3]收盘 [4]昨收 [31]涨跌 [32]涨跌% [37]成交额(万元) |
| 指数日 K 线 | 新浪 JSONP `quotes.sina.cn/cn/api/jsonp_v2.php/...CN_MarketDataService.getKLineData?symbol=<code>&scale=240&ma=no&datalen=10` | 响应带 `/*<script>...*/` 注释前缀：取**首个 `[` 到末个 `]`** 再 json.loads（正则 `var _=(\[.*\])` 不稳，find/rindex 更可靠）；连续请求间 sleep 1–2s，否则返回空/跳转页 |
| 行业板块 | 通达信 `eltdx`：`Client().connect()` 后 `helpers.board_quotes()` | 连接不稳：单次调用给 40–45s 超时上限，失败换解释器重试一次（第二次常成功）；全失败标 sectors missing |
| 新闻/催化 | Tavily 搜索 API（`cron_stock_review_deep.py` 已内置 curl 调用与取 key 逻辑，直接跑脚本即可，无需手配） | 对中文财经可用；失败时 `missing` 会列 news |
| 涨跌家数/涨跌停/六指数 | DSA `reports/market_review_<date>.md` 数据段 | LLM 分析层挂也不影响数据段 |
| 指数量能对比 | 新浪 K 线 `volume` 字段，今日 vs 昨日 | 成交额精确值以 DSA/腾讯为准 |

## 不要用（验证过失败）

- 东财 push2（板块/资金流 API）：WAF 拦截，返回 `rc:102, data:null`。
- 腾讯 K 线 API `web.ifzq.gtimg.cn/appstock/app/day/query`：参数格式报 `code param error`。
- 腾讯指数资金流 `qt.gtimg.cn/q=ff_sh000001`：返回 none_match（ff_ 前缀对指数无效）。

## 深度采集脚本

`~/.hermes/scripts/cron_stock_review_deep.py`（周末/节假日自动 gate）输出单 JSON：

```
{status, date, generated_at,
 indices_kline: {sh000001|sz399001|sz399006: {ok, close, prev_close, change_pct,
                          ma5, ma5_pos_pct, ma10, ma10_pos_pct,
                          kline[{date,close,volume}]x10, volume_today_vs_prev_pct}},
 dsa_report: {found, stale?, path, text},
 tdx_sectors: {ok, total, up[10], down[5]},
 news: {close_review: {answer, results[]}, catalysts: {answer, results[]}},
 missing: [维度名...]}
```

`status=market_closed` 直接跳过复盘；`missing` 里列的维度在报告中如实标注缺失，不脑补。
