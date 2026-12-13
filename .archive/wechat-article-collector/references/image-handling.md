# 微信文章图片处理规范

## 问题背景

微信公众号文章中的图片链接存在以下问题：
1. **空图片引用**：提取时图片 URL 丢失，变成 `![]()` 格式
2. **微信 CDN 过期**：`mmbiz.qpic.cn` 链接有时效性，部分需要 Referer 验证
3. **二维码/头像**：文章末尾的公众号二维码和作者头像通常无法访问

这些失效图片会导致 IMA 知识库中文章显示异常（空白或红叉）。

## 清理规则

上传到 IMA 前，必须执行以下清理：

### 1. 移除空图片引用
```python
import re
content = re.sub(r'!\[\]\(\s*\)', '', content)
```

### 2. 移除微信 CDN 图片
```python
content = re.sub(r'!\[[^\]]*\]\(https?://mmbiz\.qpic\.cn[^\)]*\)', '', content)
```

### 3. 清理多余空行
```python
content = re.sub(r'\n{3,}', '\n\n', content)
```

## 完整清理流程

```python
def clean_wechat_images(content: str) -> str:
    """清理微信文章中的失效图片引用"""
    # 移除空图片
    content = re.sub(r'!\[\]\(\s*\)', '', content)
    # 移除微信 CDN 图片
    content = re.sub(r'!\[[^\]]*\]\(https?://mmbiz\.qpic\.cn[^\)]*\)', '', content)
    # 清理多余空行
    content = re.sub(r'\n{3,}', '\n\n', content)
    return content.strip()
```

## 注意事项

1. **图片清理不影响正文质量**：微信文章图片多为装饰性（二维码、头像），清理后正文更干净
2. **保留正文中的有效图片**：如果文章本身有内嵌图片且 URL 有效，应保留
3. **字符数变化**：清理后正文可能减少 10-20%，但这是正常现象
4. **IMA 兼容性**：IMA 笔记系统对图片链接要求严格，失效链接会导致渲染异常

## 验证方法

清理后检查剩余图片引用：
```python
remaining = re.findall(r'!\[[^\]]*\]\([^)]*\)', content)
print(f"剩余图片引用: {len(remaining)} 个")
```

理想情况：剩余图片引用为 0 或仅保留有效 CDN 链接。
