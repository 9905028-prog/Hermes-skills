# IMA OpenAPI wiki/v1 端点清单

所有端点均通过 `node ~/.hermes/skills/ima/ima_api.cjs <endpoint> <payload> <creds>` 调用。
凭证从 `~/.hermes/.env` 读取 `IMA_OPENAPI_CLIENTID` / `IMA_OPENAPI_APIKEY`。

## 可用端点

### 知识库浏览/搜索
- `openapi/wiki/v1/get_knowledge_base` — 获取知识库基本信息
- `openapi/wiki/v1/get_addable_knowledge_base_list` — 列出当前 client 可操作的知识库（用于核对 ID）
- `openapi/wiki/v1/get_knowledge_list` — 分页拉取知识库条目列表
  - 参数：`knowledge_base_id`, `offset`, `limit`（最大 50）
  - ⚠️ 根目录统计有 bug：`total_count` 可能为 0 即使有内容；改用 `search_knowledge_base` 验总数
- `openapi/wiki/v1/search_knowledge_base` — 按关键词搜索知识库
  - 参数：`knowledge_base_id`, `query`, `limit`（最大 20）
  - 返回 `actual_count` 字段 = 真实条目数，可用于验证

### 知识库导入
- `openapi/wiki/v1/import_urls` — 批量导入微信文章 URL
  - 参数：`knowledge_base_id`, `folder_id`, `urls[]`（最多 10 条/次）
  - `folder_id` 取 root = `knowledge_base_id` 本身
  - 响应 code=0 表示成功

### ❌ 不存在的端点（实测 404）
- `openapi/wiki/v1/delete_knowledge_base`
- `openapi/wiki/v1/remove_knowledge_base`
- `openapi/wiki/v1/delete`
- `openapi/wiki/v1/delete_media`
- `openapi/wiki/v1/discard`

**结论**：IMA knowledge-base 模块不支持程序化删除单条或整个知识库。去重必须在源头拦截。

## 响应结构

### get_knowledge_list
```json
{
  "code": 0,
  "data": {
    "list": [{ "media_id": "...", "title": "...", "url": "...", ... }],
    "total_count": 127
  }
}
```

### search_knowledge_base
```json
{
  "code": 0,
  "data": {
    "actual_count": 89,
    "list": [...]
  }
}
```

## 分页策略

```python
offset = 0
page_size = 50  # get_knowledge_list 最大 50
all_items = []
while True:
    result = ima_call(f'openapi/wiki/v1/get_knowledge_list',
        json.dumps({'knowledge_base_id': KB_ID, 'offset': offset, 'limit': page_size}))
    items = result.get('data', {}).get('list', [])
    all_items.extend(items)
    total = result.get('data', {}).get('total_count', offset)
    if offset + page_size >= total:
        break
    offset += page_size
```
