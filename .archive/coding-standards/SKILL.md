---
name: coding-standards
description: 编码规范与质量要求。不可变性、文件大小限制、错误处理、输入验证、代码质量检查清单。覆盖 15+ 语言通用规则。
origin: ECC v2.0 / rules/zh/coding-style.md
version: 1.1.0
---

# 编码规范

多语言通用编码标准。

## 不可变性（重要）

**始终创建新对象，绝不改变现有对象**。返回应用变更后的新副本。

```python
# BAD: 改变
def activate_user(user):
    user.active = True
    return user

# GOOD: 不可变
def activate_user(user):
    return User(**{**user.dict(), "active": True})

# TypeScript
# BAD
user.active = true;
# GOOD
const updated = { ...user, active: true };
```

## 文件组织

- **小文件**：200-400 行典型，最多 800 行
- **按功能/领域组织**，不按类型
- **高内聚、低耦合**
- **函数聚焦**：< 50 行

## 错误处理

- 每一层级显式处理错误
- 用户界面代码提供友好消息
- 服务端日志详细上下文
- **绝不静默吞咽错误**

```python
# BAD: 静默吞咽
try:
    process(data)
except:
    pass

# GOOD: 显式处理
try:
    process(data)
except ValidationError as e:
    logger.error(f"Validation failed: {e}")
    raise
except Exception as e:
    logger.error(f"Unexpected error: {e}", exc_info=True)
    raise
```

## 输入验证

- 在系统边界验证所有用户输入
- 使用 schema-based 验证（pydantic/zod）
- **快速失败**，清晰的错误消息
- **绝不信任外部数据**

```python
from pydantic import BaseModel, EmailStr

class CreateUserRequest(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=0, le=150)

# 在边界处验证
def create_user(raw_data: dict):
    request = CreateUserRequest(**raw_data)
    # request 已完全验证
    ...
```

## 代码质量检查清单

- [ ] 函数 < 50 行，聚焦单一职责
- [ ] 文件 < 800 行，高内聚
- [ ] 嵌套 ≤ 4 层（使用提前返回/辅助函数）
- [ ] 错误显式处理（无静默异常）
- [ ] 无硬编码值（使用常量/环境变量）
- [ ] 标识符可读且命名良好
- [ ] 无重新赋值（优先 const/不可变）
- [ ] 测试覆盖新代码路径

## 通用规范（15+ 语言）

| 规范 | Python | TypeScript | Go | Rust | Java |
|------|--------|-----------|-----|------|------|
| 命名 | snake_case | camelCase | camelCase | snake_case | camelCase |
| 缩进 | 4 spaces | 2 spaces | tabs | 4 spaces | 4 spaces |
| 类型提示 | 强制 (3.10+) | 强制 | 隐式 | 强制 | 强制 |
| 错误处理 | try/except | try/catch | error return | Result<T,E> | try/catch |
| 格式化 | black | prettier | gofmt | rustfmt | google-java |

## 失败模式

| 场景 | 触发 | 缓解 |
|------|------|------|
| 大函数 | 函数 > 50 行 | 拆分为辅助函数 |
| 深层嵌套 | if 套 if > 4 层 | 提前返回、提取条件 |
| 静默错误 | except: pass | 至少 log + 重新抛出 |
| 可变模式 | 对象属性直接修改 | 使用 spread/copy 模式 |

## 验证清单

- [ ] 函数 < 50 行？文件 < 800 行？
- [ ] 嵌套 ≤ 4 层？
- [ ] 无静默错误吞咽？
- [ ] 输入已在系统边界验证？
- [ ] 不可变性遵循（无改变）？
- [ ] 命名清晰一致？

## 🔴 检查点设计

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 编写前 | 确认函数职责单一（<50 行） |
| **CP-2** | 编写中 | 使用不可变模式，不直接修改对象 |
| **CP-3** | 错误处理 | 显式处理，不静默吞咽 |
| **CP-4** | 输入验证 | 在系统边界使用 schema 验证 |
| **STOP** | 发现嵌套 >4 层 | 使用提前返回或提取辅助函数 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 直接修改传入对象 | 返回新副本（spread/copy/重构） |
| ❌ 静默 `except: pass` | log + 重新抛出 |
| ❌ 函数 >50 行 | 拆分为辅助函数 |
| ❌ 嵌套 >4 层 | 提前返回、提取条件 |
| ❌ 信任外部输入 | 在边界用 pydantic/zod 验证 |
| ❌ 硬编码值 | 使用常量或环境变量 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-08 | 源自 ECC coding-style.md |