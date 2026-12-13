---
name: security-review
description: 安全审查技能。强制安全检查清单、安全响应协议、常见漏洞模式与修复示例。提交前必须执行。
origin: ECC v2.0 / security-reviewer agent
version: 1.1.0
---

# 安全审查

代码安全审查流程。**在每次提交前必须执行**。

## 强制安全检查清单

- [ ] **无硬编码凭据** — API 密钥、密码、令牌不在源代码中
- [ ] **用户输入验证** — 所有外部输入已验证
- [ ] **SQL 注入防护** — 使用参数化查询，不拼接字符串
- [ ] **XSS 防护** — 用户输入已净化后再渲染
- [ ] **CSRF 保护已启用** — 状态变更端点有 CSRF token
- [ ] **认证/授权已验证** — 受保护路由需要认证
- [ ] **速率限制已启用** — 所有公开端点有限流
- [ ] **错误消息不泄露敏感数据** — 内部错误不返回给客户端

## 凭据管理

```
# 绝不在源代码中硬编码
const API_KEY = "sk-abc123";           // BAD
const API_KEY = process.env.API_KEY;   // GOOD

# .gitignore 必须包含
.env
.env.local
*.key
*.pem
credentials.*
```

## OWASP Top 10 模式

### 1. 注入（Injection）

```python
# BAD: 字符串拼接
query = f"SELECT * FROM users WHERE name = '{name}'"

# GOOD: 参数化
query = "SELECT * FROM users WHERE name = $1"
cursor.execute(query, [name])
```

### 2. 失效的认证

```
# BAD: 无速率限制的登录
POST /login → 无限尝试

# GOOD: 5 次失败后锁定/延迟
POST /login → 5 次失败后等待 30 秒
```

### 3. 敏感数据泄露

```python
# BAD: 日志记录密码
logger.info(f"Login attempt: {username}:{password}")

# GOOD: 日志只记录非敏感信息
logger.info(f"Login attempt: {username}")
```

### 4. 失效的访问控制

```
# BAD: 未检查所有者
DELETE /api/orders/:id → 任何用户可删除任意订单

# GOOD: 检查所有权
DELETE /api/orders/:id → 验证 order.user_id == current_user.id
```

### 5. 安全配置错误

```
# BAD: 默认凭据、调试模式开启
DEBUG=True
SECRET_KEY="default"

# GOOD: 环境变量注入，生产环境禁用调试
SECRET_KEY=${{secrets.SECRET_KEY}}
```

## 安全响应协议

如果发现安全问题：

1. **立即停止**当前操作
2. 使用 security-review 流程修复 CRITICAL 问题
3. **轮换任何已暴露的凭据**
4. 审查整个代码库中**类似问题**
5. 确认修复后继续

## 安全审查触发条件

**以下代码必须触发安全审查**：

- 认证或授权代码
- 用户输入处理
- 数据库查询
- 文件系统操作
- 外部 API 调用
- 加密操作
- 支付或金融代码

## 失败模式

| 场景 | 触发 | 缓解 |
|------|------|------|
| 硬编码凭据遗漏 | 未扫描 .env 和配置文件 | 使用 grep 搜索 'api_key'/'password'/'secret' |
| SQL 注入遗漏 | 使用了 ORM 但仍有 raw SQL | 检查所有 cursor.execute / db.query |
| XSS 遗漏 | 用户输入在服务端渲染 | 检查所有 render_template / dangerouslySetInnerHTML |
| 凭据轮换遗漏 | 发现暴露但忘记轮换 | 轮换后标记在 checklist |

## 验证清单

- [ ] 安全检查清单 8 项全部通过
- [ ] 凭据管理正确（环境变量 + .gitignore）
- [ ] 敏感代码路径已触发安全审查
- [ ] 无暴露凭据

## 🔴 检查点设计

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 触发前 | 确认代码属于安全敏感路径（认证/输入/数据库/加密/支付） |
| **CP-2** | 审查中 | 逐项过 8 项强制安全检查清单 |
| **CP-3** | OWASP 检查 | 逐项过 OWASP Top 10 模式 |
| **STOP** | 发现 CRITICAL 问题 | 立即停止当前操作，修复后继续 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 跳过安全检查清单 | 8 项必须全部通过 |
| ❌ 硬编码凭据在源代码中 | 使用环境变量 |
| ❌ 字符串拼接 SQL 查询 | 使用参数化查询 |
| ❌ 未转义用户输入渲染 | 净化后再渲染 |
| ❌ 受保护路由无认证检查 | 添加认证中间件 |
| ❌ 公开端点无限流 | 添加速率限制 |
| ❌ 内部错误返回客户端 | 返回通用消息，日志记录详情 |
| ❌ 发现暴露后不轮换凭据 | 立即轮换并标记在 checklist |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-08 | 源自 ECC security.md rules |
| 1.0.1 | 2026-06-09 | 确认 skill-name-mappings.md 已包含 security-review 映射 |