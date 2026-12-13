# 多平台内容聚合方案

当微信公众号文章无法及时获取时，从其他平台聚合 Hermes 相关内容。

## 数据源优先级

| 优先级 | 数据源 | 时效性 | 质量 | 备注 |
|--------|--------|--------|------|------|
| 1 | 用户手动提交 | 实时 | 高 | 最可靠 |
| 2 | RSSHub + 公众号 RSS | 分钟级 | 高 | 需部署 |
| 3 | 知乎文章 | 天级 | 中 | 中文社区活跃 |
| 4 | CSDN 博客 | 天级 | 中 | 技术教程多 |
| 5 | 博客园 | 天级 | 中 | 国内开发者社区 |
| 6 | Tavily 搜索 | 月级+ | 低 | 索引严重滞后 |

## 知乎文章采集

```bash
# 搜索关键词
"Hermes Agent 教程"
"Hermes Agent 配置"
"Hermes Agent 踩坑"

# 典型 URL 格式
https://zhuanlan.zhihu.com/p/xxxxxx
```

## CSDN 文章采集

```bash
# 搜索关键词
"Hermes Agent 教程"
"Hermes Agent 部署"
"Hermes Agent 使用"

# 典型 URL 格式
https://blog.csdn.net/xxx/article/details/xxxxx
```

## 博客园文章采集

```bash
# 搜索关键词
"Hermes Agent"
"Hermes Agent 教程"

# 典型 URL 格式
https://www.cnblogs.com/xxx/p/xxxxxxx.html
```

## 实施建议

**短期**：用户手动提交链接 + 定期从知乎/CSDN 聚合
**中期**：部署私有 RSSHub + 关注公众号 RSS
**长期**：建立多平台监控体系

## 注意事项

- 各平台文章质量参差不齐，需人工筛选
- 部分内容可能重复，去重时用标题归一化比对
- 优先选择原创技术教程，过滤营销号内容
