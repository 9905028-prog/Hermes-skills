---
name: test-driven-development
description: "TDD: enforce RED-GREEN-REFACTOR, tests before code. Use for test-driven development. Triggers: 'tdd', 'test driven', 'red green refactor', 'write tests first'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: software-development
tags: [tdd, testing, red-green-refactor, development, quality]
related_skills: [systematic-debugging, requesting-code-review]
---

# Test-Driven Development

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 编码前 | 确认测试已编写 |
| **CHECKPOINT-2** | 测试前 | 确认测试失败（RED）|
| **CHECKPOINT-3** | 重构前 | 确认测试通过（GREEN）|
| **STOP** | 测试未通过 | 修复代码直到测试通过 |

---

## 核心原则

**Tests before code.**

TDD循环：RED → GREEN → REFACTOR

---

## RED-GREEN-REFACTOR 循环

### RED: 编写失败测试

1. 明确要添加的功能
2. 编写测试（此时测试应失败）
3. 运行测试确认失败

```python
# 测试文件
def test_addition():
    result = add(2, 3)
    assert result == 5  # 此时add函数还不存在
```

```bash
pytest tests/test_math.py::test_addition
# 预期：失败（NameError或AssertionError）
```

### GREEN: 使测试通过

1. 编写最少代码使测试通过
2. 运行测试确认通过
3. 不添加额外功能

```python
# 实现文件
def add(a, b):
    return a + b
```

```bash
pytest tests/test_math.py::test_addition
# 预期：通过
```

### REFACTOR: 重构代码

1. 在测试保护下重构
2. 运行测试确认无回归
3. 重复RED-GREEN-REFACTOR处理其他功能

---

## TDD工作流程

### 1. 识别功能

```markdown
## Feature: Add two numbers
- Given two numbers
- When add is called
- Then return the sum
```

### 2. 编写测试

```python
def test_add_positive_numbers():
    assert add(2, 3) == 5

def test_add_negative_numbers():
    assert add(-2, -3) == -5

def test_add_mixed_numbers():
    assert add(-2, 3) == 1
```

### 3. 运行测试（RED）

```bash
pytest tests/
# 预期：所有测试失败
```

### 4. 实现功能（GREEN）

```python
def add(a, b):
    return a + b
```

### 5. 运行测试（GREEN）

```bash
pytest tests/
# 预期：所有测试通过
```

### 6. 重构

```python
def add(a, b):
    """Add two numbers."""
    return a + b  # 可能添加类型检查等
```

### 7. 运行测试（验证）

```bash
pytest tests/
# 预期：所有测试通过
```

---

## TDD好处

| 好处 | 说明 |
|------|------|
| **设计驱动** | 测试强制思考API设计 |
| **文档** | 测试即文档 |
| **信心** | 测试套件提供重构信心 |
| **覆盖率** | 自然高测试覆盖率 |
| **调试** | 失败测试快速定位问题 |

---

## 测试类型

| 类型 | 说明 | 示例 |
|------|------|------|
| **单元测试** | 测试单个函数/类 | `test_add()` |
| **集成测试** | 测试组件交互 | `test_api_endpoint()` |
| **端到端测试** | 测试完整流程 | `test_user_signup()` |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **测试不失败** | 测试意外通过 | 检查测试逻辑 |
| **跳过RED阶段** | 直接写代码 | 回到测试先行 |
| **测试太宽泛** | 无法定位问题 | 细化测试 |
| **重构破坏测试** | 测试失败 | 回滚重构，重新设计 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **先写代码再写测试** | 违反TDD | 测试先行 |
| **测试不失败就继续** | 测试无效 | 确认测试失败 |
| **跳过重构** | 代码质量差 | 完成完整循环 |
| **测试覆盖不全** | 遗漏边界 | 添加边界测试 |

---

## 验证清单

- [ ] 测试已编写
- [ ] 测试失败（RED）
- [ ] 代码实现使测试通过（GREEN）
- [ ] 重构完成
- [ ] 所有测试通过

---

## 参考资源

- `references/tdd-patterns.md` — TDD模式
- `references/test-organization.md` — 测试组织指南

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
