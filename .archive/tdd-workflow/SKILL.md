---
name: tdd-workflow
description: 测试驱动开发强制流程。RED-GREEN-REFACTOR 三步循环、80%+ 覆盖率要求、测试失败排查指南。
origin: ECC v2.0 / tdd-guide agent
version: 1.1.0
---

# TDD 工作流

强制使用 RED-GREEN-REFACTOR 测试驱动开发流程。

## 核心原则

- **先写测试，再写实现**
- **最小实现** — 只写让测试通过的代码，不多写
- **80%+ 覆盖率** — 每轮重构后验证
- **测试即文档** — 测试描述了系统行为

## 强制流程

### 🔴 步骤 1: RED — 写测试（应该失败）

```python
# 先写测试用例
def test_create_user():
    result = create_user("alice@example.com", "Alice")
    assert result.email == "alice@example.com"
    assert result.name == "Alice"
    assert result.id is not None

def test_create_user_duplicate_email():
    create_user("alice@example.com", "Alice")
    with pytest.raises(DuplicateEmailError):
        create_user("alice@example.com", "Bob")
```

**验证**: 运行测试 → 应该失败（因为实现尚未编写）

### 🟢 步骤 2: GREEN — 最小实现

```python
# 只写让测试通过的最小代码
def create_user(email, name):
    # 最简单的实现
    return User(id=str(uuid4()), email=email, name=name)

def create_user(email, name):
    if email in _users:
        raise DuplicateEmailError("Email already registered")
    user = User(id=str(uuid4()), email=email, name=name)
    _users[email] = user
    return user
```

**验证**: 运行测试 → 全部通过（GREEN）

### 🔵 步骤 3: REFACTOR — 改进设计

- 提取公共逻辑
- 改善命名和结构
- 添加错误处理
- 验证覆盖率 ≥ 80%

## 测试类型

| 类型 | 覆盖 | 框架 |
|------|------|------|
| 单元测试 | 单函数/组件 | pytest / vitest / unittest |
| 集成测试 | API/数据库 | pytest / supertest |
| E2E 测试 | 关键用户流程 | Playwright / Cypress |

## 测试失败排查

| 症状 | 排查方向 |
|------|----------|
| 测试失败 | 检查测试隔离 → 验证 mock 是否正确 |
| 测试不隔离 | 每个测试独立，不共享状态 |
| Mock 失效 | Mock 是否配置正确？ |
| 实现错误 | 修复实现，**不要修改测试**（除非测试本身有误） |

## 覆盖率要求

```bash
# Python
pytest --cov=. --cov-report=term-missing

# TypeScript
npx vitest run --coverage
```

- **最低 80%**，关键模块要求 90%+
- **不上线无测试的代码**

## 失败模式

| 场景 | 触发 | 缓解 |
|------|------|------|
| 跳过了 RED 步骤 | 直接写实现 | 强制先写测试—测试应失败 |
| 覆盖率低于 80% | 未运行覆盖率检测 | 每轮 refactor 后跑覆盖率 |
| 测试与实现耦合 | 测试随实现修改 | 测试描述行为而非实现 |
| 写了过多实现 | 超出了最小实现 | 问：测试不通过的代码最小化？ |

## 验证清单

- [ ] RED: 先写测试 → 运行应失败
- [ ] GREEN: 最小实现 → 运行应通过
- [ ] REFACTOR: 改进设计 → 覆盖率 ≥ 80%
- [ ] 所有测试类型覆盖完成

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 跳过 RED 直接写实现 | 先写测试，运行应失败 |
| ❌ 实现超出最小代码 | 只写让测试通过的最小代码 |
| ❌ 修改测试让实现通过 | 修复实现，不要修改测试 |
| ❌ 覆盖率低于 80% 上线 | 每轮 refactor 后跑覆盖率 |
| ❌ 测试描述实现而非行为 | 测试描述系统行为 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-08 | 源自 ECC tdd-guide agent |