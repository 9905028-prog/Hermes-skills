# WeChat Album Extraction — 微信公众号专辑抓取

> 2026-07-22 从 "量子智元 Hermes Agent 爱马仕" 专辑（137 篇）抓取实战。

---

## 方法：cgiData 脚本标签提取

微信公众号文章列表的 HTML 中包含 `window.cgiData` JSON 数据块，直接解析即可拿到全部文章。

### 命令

```bash
curl -sL \
  -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36" \
  --max-time 15 \
  "https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum&__biz=MzkwMTc4NTkwNg%3D%3D&album_id=4499672883023069188" 2>/dev/null \
  | python -c "
import sys, re
html = sys.stdin.read()
start = html.find('window.cgiData')
if start != -1:
    end = html.find('</script>', start)
    print(html[start:end])
"
```

### 文章列表解析

从 cgiData 中提取文章列表：

```python
import re, json

# cgiData 输出中的 articleList 字段包含所有文章
# 每个文章有 title, url, create_time, cover_img_1_1
for m in re.finditer(r"{'title': '([^']+)'.*?'url': '([^']+)'", cgiData_text, re.DOTALL):
    print(m.group(1), "->", m.group(2))
```

### URL 构造规则

```
https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum
  &__biz=MzkwMTc4NTkwNg%3D%3D     # 公众号 base64 ID
  &album_id=4499672883023069188  # 专辑 ID
```

### 注意事项

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| curl 返回 HTML 但无文章数据 | 缺少 User-Agent | 添加 Chrome User-Agent |
| cgiData 不完整（分页） | `continue_flag: '1'` | 需要带分页参数请求下一页 |
| 浏览器工具失败 | 微信页面编码问题 | 用 curl + python 解析替代 |
| 单篇文章详情 | cgiData 只有标题+链接 | 需要单独 curl 文章 URL |

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-07-22 | 微信公众号专辑抓取方法 |
