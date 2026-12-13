# IMA 文章采集脚本 v6.1 - 技术文档（标题日期提取版）

## 核心改进（2026-09-06）

### 关键发现
**Tavily Extract API 无法获取微信公众号文章内容**（反爬机制）。

原方案尝试从文章内容提取日期，但 extract 返回空内容，导致所有文章标记为"无日期"并全部保留（包含2026年4-5月的旧文）。

### 解决方案
改为**从标题提取日期**，支持以下格式：
- `2026年5月3日` → 2026-05-03
- `2026-05-03` → 2026-05-03
- `2026.05.03` → 2026-05-03
- `5月7日` → 2026-05-07（默认今年）
- `27小时前` → 计算相对时间

### 过滤策略（更新）
```
有日期文章 → 验证是否在15天内 → 通过则保留，否则过滤
无日期文章 → 微信文章特性，保守保留
```

## 关键代码

### 日期提取函数（从标题）
```python
def extract_date_from_title(title):
    """从标题提取日期，返回datetime.date或None"""
    today = datetime.date.today()
    
    # 完整日期格式
    for pattern in [r'(\d{4})年(\d{1,2})月(\d{1,2})日',
                    r'(\d{4})-(\d{2})-(\d{2})',
                    r'(\d{4})\.(\d{1,2})\.(\d{1,2})']:
        match = re.search(pattern, title)
        if match:
            try:
                return datetime.date(int(match.group(1)),
                                    int(match.group(2)),
                                    int(match.group(3)))
            except:
                continue
    
    # 只有月日格式
    match = re.search(r'(\d{1,2})月(\d{1,2})日', title)
    if match:
        try:
            return datetime.date(today.year, int(match.group(1)), int(match.group(2)))
        except:
            pass
    
    # 相对时间
    match = re.search(r'(\d+)小时前', title)
    if match:
        return today - datetime.timedelta(hours=int(match.group(1)))
    
    return None
```

### 调用顺序
```python
# 优先从标题提取
article_date = extract_date_from_title(title)

# 标题无日期时，尝试从内容提取（通常失败）
if not article_date:
    article_date = extract_article_date(url)
```

## 测试结果

| 文章类型 | 标题示例 | 提取日期 | 过滤结果 |
|---------|---------|---------|---------|
| 热帖速报（含完整日期） | `Hermes Agent 24小时热帖速报（2026年09月05日）` | 2026-09-05 | ✓ 保留 |
| 社区日报（月日格式） | `Hermes Agent 中文社区日报 5月7日` | 2026-05-07 | ✗ 过滤（过期） |
| 相对时间 | `Hermes Agent 突然升级！27小时前刚改协议` | 2026-09-05 | ✓ 保留 |
| 无日期 | `Hermes Agent 使用技巧` | None | ✓ 保守保留 |

## 采集关键词

```python
keywords = [
    '"Hermes Agent"',
    '"Hermes Agent" 教程',
    '"Hermes Agent" 配置',
    '"Hermes Agent" 技巧',
    '"Hermes Agent" 更新',
    'hermes agent 多智能体',
    'hermes agent 技能',
    'hermes agent cron',
    '"Hermes Agent" 24小时',
    '"Hermes Agent" 热帖',
    '"Hermes Agent" 日报',
    '"Hermes Agent" 社区',
    '"Hermes Agent" 速报',
]
```

## 注意事项

1. **Tavily 限制**：不支持日期范围语法，需搜索后逐一验证
2. **微信文章特性**：多数文章不显示发布日期，部分只能从标题推断
3. **索引延迟**：上传后需等待5-10分钟才能在IMA中查看
4. **限流问题**：微信推送需间隔30秒以上，避免触发iLink限流
