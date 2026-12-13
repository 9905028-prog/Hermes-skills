# 每日新闻摘报 — 浏览器抓取方案

## 任务目标
每天定时抓取最新新闻资讯，通过微信推送给用户。

## 搜索策略（不使用 Tavily）
使用浏览器直接访问新闻聚合网站，提取标题+摘要+链接：

### 新闻源（优先级）
1. **澎湃新闻** - https://www.thepaper.cn/  → 综合时政
2. **腾讯新闻** - https://news.qq.com/     → 综合热点
3. **新浪新闻** - https://news.sina.com.cn/ → 综合热点
4. **知乎热榜** - https://www.zhihu.com/bangdan → 社会讨论
5. **微博热搜** - https://s.weibo.com/top/summary → 实时热点

### 数据提取模式
```javascript
// 通用卡片提取
JSON.stringify(Array.from(document.querySelectorAll('.news-item, .article-item, .item, .card, li')).slice(0, 20).map(el => ({
  title: (el.querySelector('h2, h3, a, .title, .name') || el).textContent.trim().slice(0, 80),
  url: el.querySelector('a')?.href || '',
  summary: (el.querySelector('.desc, .summary, .info, p') || el).textContent.trim().slice(0, 150),
  source: '新闻源名称'
})));
```

## 输出格式
```
📰 每日新闻摘报 | {日期} {星期}

━━━━━━━━━━━━━━━━━━━━━━

【今日热点 TOP 10】

1. {标题}
   📍 {来源} | {摘要}

2. ...

━━━━━━━━━━━━━━━━━━━━━━

*数据来源：澎湃新闻、腾讯新闻、知乎热榜等*
```

## 失败处理
- 某个新闻源抓取失败 → 跳过，继续下一个
- 全部失败 → 输出 "[SILENT]" 不推送
- 网络超时 → 降级到下一个新闻源

## 执行步骤
1. 依次 navigate 到各新闻源
2. 用 console(expression) 提取数据
3. 合并去重（按标题相似度）
4. 筛选前10-15条
5. 生成推送文本
6. 通过 send_message(target='weixin') 发送
