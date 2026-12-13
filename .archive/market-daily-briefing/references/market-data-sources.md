# 金融数据源参考（中国市场）

> 备用数据源：当 Yahoo Finance 不可用时的替代方案

---

## A股市场

| 数据 | 源 | URL / API |
|------|----|-----------|
| 大盘行情 | 新浪财经 | `https://hq.sinajs.cn/list=sh000001,sz399001,sz399006,sh000688` |
| 个股行情 | 新浪财经 | `https://hq.sinajs.cn/list=sh600519,sz000858` |
| 实时资金流向 | 东方财富 | `https://data.eastmoney.com/zjlx/dpzjlx.html` |
| 板块资金 | 东方财富 | `https://data.eastmoney.com/bkzj/hy.html` |
| 北向资金 | 东方财富 | `https://data.eastmoney.com/hsgt/index.html` |
| 龙虎榜 | 东方财富 | `https://data.eastmoney.com/stock/tradedetail.html` |
| 融资融券 | 东方财富 | `https://data.eastmoney.com/rzrq/total.html` |

### 新浪实时行情API

```bash
# 返回格式：var hq_str_sh000001="上证指数,3060.12,..."
curl -s "https://hq.sinajs.cn/list=sh000001,sz399001,sz399006,sh000688" \
  -H "Referer: https://finance.sina.com.cn"
```

### 东方财富行情API

```bash
# 获取实时行情（JSON格式）
curl -s "https://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&secids=1.000001,0.399001,0.399006,1.000688&fields=f2,f3,f4,f12,f14"
# f2=最新价, f3=涨跌幅(%), f4=涨跌额, f12=代码, f14=名称
```

---

## 美股/港股/全球市场

| 数据 | 源 | URL / API |
|------|----|-----------|
| 美股实时 | Investing.com | `https://www.investing.com/indices/major-indices` |
| 港股行情 | 新浪财经 | `https://stock.finance.sina.com.cn/hkstock/quotes/HSI.html` |
| 全球股指 | Investing.com | `https://www.investing.com/indices/world-indices` |
| 异动数据 | Finviz | `https://finviz.com/screener.ashx` |

---

## 大宗商品（国内）

| 数据 | 源 | URL |
|------|----|-----|
| 国内期货 | 东方财富期货 | `https://futures.eastmoney.com/` |
| 铁矿石 | 生意社 | `https://www.100ppi.com/price/` |
| 螺纹钢 | 生意社 | `https://www.100ppi.com/price/` |
| 生猪/猪肉 | 生意社 | `https://www.100ppi.com/price/` |
| 大宗商品指数 | 东方财富 | `https://data.eastmoney.com/cjsj/commodity.html` |

---

## 债券市场

| 数据 | 源 | URL |
|------|----|-----|
| 中国国债收益率 | 中国货币网 | `https://www.chinamoney.com.cn/chinese/bkcurv/` |
| 银行间拆借Shibor | shibor.org | `https://www.shibor.org/shibor/web/ShiborDataServlet` |
| 信用债 | 东方财富 | `https://data.eastmoney.com/cfs/` |

---

## 宏观数据

| 数据 | 源 | URL |
|------|----|-----|
| 中国宏观经济 | 国家统计局 | `https://data.stats.gov.cn/` |
| 海关进出口 | 海关总署 | `https://www.customs.gov.cn/` |
| 央行公开市场操作 | 中国人民银行 | `https://www.pbc.gov.cn/zhengcehuobisi/125207/125213/` |

---

## 新闻公告

| 数据 | 源 | URL |
|------|----|-----|
| 上市公司公告 | 巨潮资讯网 | `https://www.cninfo.com.cn/new/commonUrl/pageOfAnnouncement` |
| 上交所监管 | 上交所 | `https://www.sse.com.cn/disclosure/credibility/supervision/measures/` |
| 深交所公告 | 深交所 | `https://www.szse.cn/disclosure/listed/announcement/` |
| 财经新闻聚合 | 财联社 | `https://www.cls.cn/telegraph` |
| 盘中快讯 | 证券时报网 | `https://www.stcn.com/` |
| 研报中心 | 东方财富 | `https://data.eastmoney.com/report/` |
| 慧博研报 | 慧博投研 | `https://www.hibor.com.cn/` |
| 淘股吧 | 淘股吧 | `https://www.taoguba.com.cn/` |

---

## 数据获取示例：Python版

```python
import json, urllib.request

def fetch_eastmoney(secids):
    """获取东方财富实时行情"""
    url = f"https://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&secids={secids}&fields=f2,f3,f4,f12,f14"
    with urllib.request.urlopen(url, timeout=10) as resp:
        data = json.loads(resp.read().decode('utf-8'))
    return data

def fetch_sina_realtime(codes):
    """获取新浪实时行情（返回text格式）"""
    url = f"https://hq.sinajs.cn/list={codes}"
    req = urllib.request.Request(url, headers={'Referer': 'https://finance.sina.com.cn'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.read().decode('gbk')  # 注意GBK编码
```

> **备用策略：** Yahoo Finance 被墙时，优先用东方财富 push API + 新浪财经 hq API；其次用浏览器访问 Investing.com 获取全球数据。
