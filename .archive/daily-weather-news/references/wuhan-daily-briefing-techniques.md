# Wuhan Daily Briefing Techniques

## Weather Collection
Use wttr.in for concise weather information:
```bash
curl -s "wttr.in/Wuhan?format=%C+%t+%w+%h+%p"
```
Output format: `Condition +Temperature WindDirectionWindSpeed Humidity Precipitation`
Example: `Sunny +24°C ↘4km/h 71% 0.0mm`

Clothing advice mapping:
- <10°C: 夹克+毛衣
- 10-20°C: 长袖+薄外套
- 20-26°C: 短袖或薄外套
- >26°C: 短袖+防晒

## News Sources
### Weibo Hot Search
Primary: https://tophub.today/n/KqndgxeLl9
Alternative: https://s.weibo.com/top/summary?cate=realtimehot
Extract titles from markdown links: `\\*\\s*\\[([^\\]]+)\\]\\([^)]+\\)`

### Baidu News
Primary: https://news.baidu.com/
Extract titles from: `\\*\\s*\\[([^\\]]+)\\]\\([^)]+\\)`

## Processing Pipeline
1. Apply random delay 0-30 seconds before requests: `sleep $((RANDOM % 31))`
2. Fetch weather and news sources
3. Extract titles using regex patterns
4. Deduplicate titles across sources
5. Tag each title with source: `[weibo]` or `[baidu]`
6. Format output:
   - Weather and clothing advice (brief)
   - Numbered news list (50 items) with source tags

## Deduplication Example (execute_code)
```python
weibo_titles = [...]  # from Weibo source
baidu_titles = [...]  # from Baidu source
all_set = set()
all_list = []
for t in weibo_titles:
    if t not in all_set:
        all_set.add(t)
        all_list.append(('weibo', t))
for t in baidu_titles:
    if t not in all_set:
        all_set.add(t)
        all_list.append(('baidu', t))
```