# IMA 笔记创建与知识库内容验证

> 2026-09-06 实践记录

## 问题

尝试通过 `import_doc` API 创建笔记失败，IMA 返回错误。

## 解决方案

### 方案 1：创建笔记而非知识库文章

```bash
cd ~/.hermes/skills/ima
node ima_api.cjs openapi/note/v1/import_doc '{"title":"Hermes技巧大全","content":"...","content_format":"markdown"}'
```

成功创建笔记 ID: `7502145737726153`

### 方案 2：验证知识库内容

```bash
# 使用 search_knowledge_base 而非 get_knowledge_list
node ima_api.cjs openapi/wiki/v1/search_knowledge_base '{"query":"","page":1,"limit":20}'
```

## 关键发现

1. `get_knowledge_list` 只返回统计信息，不遍历内容
2. `search_knowledge_base` 返回实际内容列表
3. 笔记创建使用 `note/v1/import_doc` API
4. 笔记列表使用 `note/v1/list_note` API，参数是 `limit` 不是 `page_size`
