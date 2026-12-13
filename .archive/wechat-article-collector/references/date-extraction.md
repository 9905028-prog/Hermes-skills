# 微信文章日期提取规则（create_time 精确版）

## 权威字段：create_time

微信文章页（mp.weixin.qq.com/s/xxx）HTML 里，作者名下方"YYYY年M月D日 HH:MM"发布时间栏的数据来源是内嵌 JS 字段：

```
create_time: '2026-04-22 15:09'
create_time: '1776841777' * 1     （同一时刻的时间戳变体）
```

**只认这个字段**。正文里出现的日期（引用、转载说明、示例）不等于发布时间——用正文乱抓日期会把 4 月旧文误判为"最近"混入采集结果。

```python
import requests, re, datetime

headers = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15'}
r = requests.get(url, headers=headers, timeout=10)
m = re.search(r"create_time:\s*'(\d{4})-(\d{2})-(\d{2})\s*(\d{2}):(\d{2})", r.text)
if m:
    pub_date = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
```

实测确认：create_time 与页面显示栏位一致。

## 提取优先级

| 优先级 | 方法 | 说明 |
|--------|------|------|
| 1 | 爬取页面 HTML 匹配 `create_time` | 唯一权威源 |
| 2 | 标题日期（`2026年5月3日` / `5月7日` / `N小时前`） | create_time 缺失时的兜底，仅限标题本身带日期的文章 |
| 3 | Tavily Extract 正文解析 | 最后兜底，微信反爬下常返回空 |
| 无 | 全部失败 | **直接过滤，不保守保留**（避免旧文混入） |

## 时效窗口

脚本常量 `TIME_WINDOW_DAYS = 30`（用户指定 1 个月）。所有搜索、过滤、摘要统一引用该常量；窗口外的文章记"过滤旧文(日期)"日志。

## 典型场景（30天窗口）

| 文章 | 提取结果 | 处理 |
|------|---------|------|
| create_time = 今天-5天 | 2026-09-05 | ✓ 保留 |
| 旧教程（create_time = 4月） | 2026-04-19 | ✗ 过滤旧文 |
| 无 create_time、标题无日期 | None | ✗ 过滤（无发布时间） |
