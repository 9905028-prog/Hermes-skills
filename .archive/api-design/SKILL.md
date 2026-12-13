---
name: api-design
description: REST API 设计规范。资源命名、HTTP 状态码、分页策略、错误响应格式、认证授权、速率限制、版本策略。多语言实现示例。
origin: ECC v2.0 / skills/api-design
version: 1.1.0
---

# API 设计规范

生产级 REST API 设计标准。

## 何时使用

- 设计新的 API 端点
- 审查现有 API 契约
- 添加分页、过滤、排序
- 实现 API 错误处理
- 规划 API 版本策略
- 构建公开或合作伙伴 API

## 资源命名

### URL 结构

```
# 资源用复数名词、小写、kebab-case
GET    /api/v1/users
GET    /api/v1/users/:id
POST   /api/v1/users
PUT    /api/v1/users/:id
PATCH  /api/v1/users/:id
DELETE /api/v1/users/:id

# 子资源表示关系
GET    /api/v1/users/:id/orders
POST   /api/v1/users/:id/orders

# 非 CRUD 操作用动词（谨慎使用）
POST   /api/v1/orders/:id/cancel
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
```

### 命名规则

| 好 | 坏 |
|----|----|
| `/api/v1/team-members` | `/api/v1/getUsers`（动词） |
| `/api/v1/orders?status=active` | `/api/v1/user`（单数） |
| `/api/v1/users/123/orders` | `/api/v1/team_members`（蛇形） |

## HTTP 状态码

### 方法语义

| 方法 | 幂等 | 安全 | 用途 |
|------|------|------|------|
| GET | 是 | 是 | 检索资源 |
| POST | 否 | 否 | 创建、触发操作 |
| PUT | 是 | 否 | 完整替换 |
| PATCH | 否* | 否 | 部分更新 |
| DELETE | 是 | 否 | 删除资源 |

### 状态码速查

```
# 成功
200 OK         — GET、PUT、PATCH（有响应体）
201 Created    — POST（含 Location header）
204 No Content — DELETE、PUT（无响应体）

# 客户端错误
400 Bad Request           — 验证失败、JSON 格式错误
401 Unauthorized          — 缺少或无效认证
403 Forbidden             — 已认证但未授权
404 Not Found             — 资源不存在
409 Conflict              — 重复、状态冲突
422 Unprocessable Entity  — 语义无效
429 Too Many Requests     — 限流

# 服务端错误
500 Internal Server Error — 意外失败（不暴露详情）
502 Bad Gateway           — 上游服务失败
503 Service Unavailable   — 临时过载（含 Retry-After）
```

## 响应格式

### 成功响应
```json
{
  "data": { "id": "abc-123", "email": "alice@example.com" }
}
```

### 集合（含分页）
```json
{
  "data": [...],
  "meta": { "total": 142, "page": 1, "per_page": 20, "total_pages": 8 },
  "links": {
    "self": "/api/v1/users?page=1&per_page=20",
    "next": "/api/v1/users?page=2&per_page=20"
  }
}
```

### 错误响应
```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed",
    "details": [{ "field": "email", "message": "Must be a valid email", "code": "invalid_format" }]
  }
}
```

## 分页

| 类型 | 适用 | 说明 |
|------|------|------|
| Offset 分页 | 管理后台、小数据量 | 简单但大数据 OFFSET 慢 |
| Cursor 分页 | 无限滚动、feed、大数据 | 稳定性能，不可跳页 |

```python
# Cursor 实现
SELECT * FROM users
WHERE id > :cursor_id
ORDER BY id ASC
LIMIT 21  # 多取 1 条判断 has_next
```

## 版本策略

1. 从 `/api/v1/` 开始，不需要时不版本化
2. 最多维护 2 个活跃版本（当前 + 旧版）
3. 弃用时间线：公告 → Sunset header → 410
4. 非破坏性变更不需要新版本（仅添加）

## 验证清单

- [ ] URL 是否用复数名词、kebab-case？
- [ ] 状态码是否语义正确？
- [ ] 错误响应是否包含 code/message/details？
- [ ] 分页是否含 meta 和 links？
- [ ] 认证/授权是否正确？
- [ ] 速率限制是否就位？
- [ ] 版本策略是否明确？

## 🔴 检查点设计

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 设计前 | 确认 API 用途（公开/内部/合作伙伴） |
| **CP-2** | 命名时 | URL 用复数名词、kebab-case |
| **CP-3** | 状态码 | 确保语义正确（200/201/204/400/401/403/404/429/500） |
| **CP-4** | 错误响应 | 必须包含 code/message/details 三层结构 |
| **STOP** | 发现动词在 URL 中 | 改为资源名词 + POST 操作端点 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **URL 用单数** | `/api/v1/user` | 改为 `/api/v1/users` |
| **URL 用动词** | `/api/v1/getUsers` | 改为 `GET /api/v1/users` |
| **状态码滥用** | 200 用于所有响应 | 201 用于创建，204 用于删除 |
| **错误信息模糊** | `"error": "failed"` | 使用 code/message/details 结构 |
| **分页不一致** | 混合 offset 和 cursor | 统一使用一种分页策略 |
| **版本爆炸** | 维护 3+ 个版本 | 最多 2 个活跃版本 |
| **错误暴露细节** | 500 返回堆栈跟踪 | 返回通用消息，日志记录详情 |
| **缺少速率限制** | 公开端点无限流 | 添加 429 响应和 Retry-After |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ URL 用动词（`/getUser`） | 用资源名词（`/users`）+ HTTP 方法 |
| ❌ URL 用单数（`/user`） | 用复数（`/users`） |
| ❌ URL 用蛇形（`/team_members`） | 用 kebab-case（`/team-members`） |
| ❌ 所有响应用 200 | 201 创建，204 删除，422 验证失败 |
| ❌ 错误响应无 code 字段 | 必须包含 code/message/details |
| ❌ 500 返回堆栈跟踪 | 返回通用消息，日志记录详情 |
| ❌ 公开端点无限流 | 添加速率限制和 429 响应 |
| ❌ 维护 3+ 个 API 版本 | 最多 2 个活跃版本 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-08 | 源自 ECC skills/api-design |