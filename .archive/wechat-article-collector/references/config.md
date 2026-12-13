# IMA Knowledge Base Configuration

## Target Knowledge Base

**名称**：Hermes技巧  
**ID**：`aCyaP5n_0ZE3Mmo2i6sgHoJHfoLmGr5F5QNSzNgC74w=`  
**类型**：私有的 Knowledge Base  
**Folder ID**：7501877793000162  

## API Access

```python
from hermes_tools import imasdk

imsdk.init_apikey("[REDACTED]")

# 列出所有知识库
kbs = imasdk.list_knowledge_bases()

# 上传文章
result = imasdk.import_urls(
    kb_id="aCyaP5n_0ZE3Mmo2i6sgHoJHfoLmGr5F5QNSzNgC74w=",
    urls=["https://mp.weixin.qq.com/..."] * 10
)

# 验证上传
verified = imasdk.search_kb_content(kb_id="...", query="Hermes", limit=50)
```

## Upload Limits

- 单次最多 10 个 URL
- 需要分批处理大量文章
- 上传后需验证是否成功

## Keywords

### Primary (高优先级)
- `"Hermes Agent"` + `教程`
- `"Hermes Agent"` + `配置`
- `"Hermes Agent"` + `技巧`
- `"Hermes Agent"` + `更新`

### Secondary (时效性增强)
- `24小时`
- `热帖`
- `日报`
- `社区`
- `速报`

### 完整关键词列表
```python
keywords = [
    '"Hermes Agent" 教程',
    '"Hermes Agent" 配置',
    '"Hermes Agent" 技巧',
    '"Hermes Agent" 更新',
    '"Hermes Agent" 多智能体',
    '"Hermes Agent" 技能',
    '"Hermes Agent" cron',
    '"Hermes Agent" 24小时',
    '"Hermes Agent" 热帖',
    '"Hermes Agent" 日报',
    '"Hermes Agent" 社区',
    '"Hermes Agent" 速报',
]
```

## Filtering Rules

1. **时效性**：仅采集 15 天内的文章
2. **奢侈品过滤**：排除标题包含奢侈品关键词的文章
3. **日期验证**：尝试从正文提取发布日期
4. **去重**：同一 URL 仅保留第一篇

## Output Format

```markdown
# Hermes 文章日报 - 2026-09-05

## 精选文章 (50篇)

### 1. [文章标题](URL)
- **来源**: 公众号名称
- **摘要**: 简短说明...
- **日期**: 2026-09-05
```
