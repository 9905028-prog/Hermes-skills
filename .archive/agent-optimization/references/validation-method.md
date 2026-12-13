# IMA 知识库验证方法

> 2026-09-06 实践记录

## 问题发现

使用 `get_knowledge_list` 验证知识库内容数时，始终返回 0 或空列表。

## 根因分析

| API | 行为 |
|-----|------|
| `get_knowledge_list` | 只返回根目录统计，不遍历子目录内容 |
| `search_knowledge_base` | 遍历搜索整个知识库，返回实际内容数 |

## 正确验证方法

```bash
# 验证知识库内容数量
cd ~/.hermes/skills/ima
node ima_api.cjs openapi/wiki/v1/search_knowledge_base '{"query":"","page":1,"page_size":20}'
```

输出示例:
```json
{
  "code": 0,
  "msg": "success",
  "data": {
    "knowledge_list": [
      {"title": "文章标题1", ...},
      {"title": "文章标题2", ...}
    ],
    "total": 37
  }
}
```

## 上传验证

上传后等待 5-10 分钟让 IMA 完成索引，然后用 search 验证：

```bash
node ima_api.cjs openapi/wiki/v1/search_knowledge_base '{"query":"","page":1,"page_size":10}'
```

## 相关配置

- 知识库 ID: `aCyaP5n_0ZE3Mmo2i6sgHoJHfoLmGr5F5QNSzNgC74w=`
- 知识库名称: Hermes技巧
- 笔记创建API: `openapi/note/v1/import_doc`
