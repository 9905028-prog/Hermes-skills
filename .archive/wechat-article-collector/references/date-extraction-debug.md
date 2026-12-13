# 微信文章日期提取常见问题

## 问题：Tavily Extract 返回空内容

### 现象
调用 `tavily_extract()` 提取微信文章时返回空字符串：
```
Tavily results: 1
Content length: 0
Extracted date: None
```

### 原因
微信文章页面有反爬保护，Tavily Extract 无法成功提取内容。

### 解决方案
直接使用 Python `requests` + `BeautifulSoup` 爬取页面：
```python
import requests
from bs4 import BeautifulSoup
import re

def extract_article_date(url):
    headers = {'User-Agent': 'Mozilla/5.0 (iPhone; ...)'}
    resp = requests.get(url, headers=headers, timeout=10)
    
    # 从页面文本中提取日期
    text = resp.text
    dates = re.findall(r'(20\d{2}[-./年]\d{1,2}[-./月]?\d{1,2}日?)', text)
    
    # 取最近的2026年日期
    for d in dates:
        if '2026' in d:
            return parse_date(d)
    return None
```

## 问题：日期提取返回旧日期（如2024年）

### 现象
页面中包含多个日期（发布日期、正文引用、参考文献），提取到错误的旧日期。

### 解决方案
**只认页面 `create_time` 字段**（作者名下方"YYYY年M月D日 HH:MM"发布时间栏的唯一数据源）：
```python
m = re.search(r"create_time:\s*'?(\d{4})-(\d{2})-(\d{2})\s*(\d{2}):(\d{2})", html)
```
正文里随便抓的日期（参考文献、示例文本、旧文内嵌链接）一律不算发布日。`create_time` 缺失才用标题日期兜底，仍无则直接过滤（不保守保留，避免旧文混入知识库）。

## 问题：IMA 显示文章日期为入库时间而非发布日期

### 现象
知识库里文章显示日期为 2026-05-17，但实际发布可能是更早。

### 原因
IMA 不存储文章的原始发布日期，只显示入库时间。

### 解决方案
- 采集时记录日期到本地文件（`cron.log`）
- 上传时附带标题信息，便于识别
- 在 IMA 中按标题搜索，而非按日期筛选
