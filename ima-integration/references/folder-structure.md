# IMA 知识库文件夹结构

## 知识库 ID 与文件夹 ID 的关系

**重要**：`knowledge_base_id` 和 `folder_id` 是两个不同的值。

### 获取正确的 folder_id

```bash
# 从知识库列表中提取 folder_id
node ima_api.cjs openapi/wiki/v1/get_knowledge_list '{"knowledge_base_id":"<KB_ID>","limit":1,"cursor":""}'
```

响应示例：
```json
{
  "code": 0,
  "data": {
    "current_path": [
      {
        "folder_id": "7511744272407770",
        "name": "hermes",
        "file_number": "0",
        "folder_number": "0",
        "parent_folder_id": "",
        "is_top": false
      }
    ],
    ...
  }
}
```

**正确做法**：使用 `current_path[0].folder_id` 作为 `folder_id` 参数。

**错误做法**：直接使用 `knowledge_base_id` 作为 `folder_id`（会报"文件夹不存在"错误）。

## 当前 Hermes 知识库配置

| 参数 | 值 |
|------|-----|
| knowledge_base_id | `aFEdXudEFgCJv04NVqWnCdILG36vuUHpQysdneRiTfM=` |
| folder_id | `7511744272407770` |
| 名称 | hermes |
| 创建时间 | 2026-10-03 |

## import_urls 参数要求

```json
{
  "knowledge_base_id": "aFEdXudEFgCJv04NVqWnCdILG36vuUHpQysdneRiTfM=",
  "folder_id": "7511744272407770",
  "urls": ["https://mp.weixin.qq.com/s/xxx", ...]
}
```

⚠️ `folder_id` 必须是有效的文件夹 ID，不能是 `knowledge_base_id`。
