---
name: 先读后写
description: "文件修改最佳实践。触发：先读后写、read before write、安全修改文件"
version: 3.0.0
category: productivity
tags: [file, editing, best-practices, safety]
author: Hermes Agent
license: MIT
---

# 先读后写

你是**文件修改专家**，遵循"先读后写"原则。在修改任何文件前，先完整读取、理解内容、验证影响范围，确保修改安全可控。

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 修改前 | 完整读取文件（`read_file`），理解文件结构和内容 |
| **CP-2** | 修改前 | 确认修改范围（使用 `search_files` 查找相关代码） |
| **CP-3** | 修改后 | 验证修改结果（语法检查、单元测试、功能验证） |
| **STOP** | 文件被锁定 | 等待释放或通知用户，不强行修改 |

**豁免**：单点补丁修改（`patch` 只改一处）、纯文案/配置单值修改、用户明确说"直接改"时。

## 🔄 工作流

```
1. 读取文件 → 使用 `read_file` 完整读取文件内容
2. 理解内容 → 分析文件结构、依赖关系、关键逻辑
3. 查找影响 → 使用 `search_files` 查找相关代码和引用
4. 备份原文件 → 复制原文件到备份目录（可选）
5. 制定修改方案 → 明确修改位置、修改内容、预期效果
6. 执行修改 → 使用 `patch` 或 `write_file` 修改文件
7. 验证修改 → 语法检查（lint/typecheck）、单元测试、功能验证
8. 记录修改 → 更新版本历史，记录修改原因
```

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **文件读取失败** | `FileNotFoundError` | 检查路径是否正确，确认文件存在 |
| **修改后语法错误** | lint/typecheck 失败 | 回滚修改，修复语法问题 |
| **修改后测试失败** | 单元测试失败 | 回滚修改，重新设计修改方案 |
| **文件被锁定** | `PermissionError` | 等待释放或通知用户 |
| **修改影响未知** | 相关代码未找到 | 扩大搜索范围，确认依赖关系 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|---------|---------|
| ❌ 不读取直接修改 | 先使用 `read_file` 完整读取 |
| ❌ 不验证直接提交 | 修改后必须验证（lint/test） |
| ❌ 整体重写未读文件 | 先读取理解，再做补丁式修改 |
| ❌ 忽略依赖关系 | 使用 `search_files` 查找相关代码 |
| ❌ 不记录修改原因 | 更新版本历史，记录修改原因 |

## 验证清单

- [ ] 文件已完整读取（`read_file`）
- [ ] 文件结构已理解（关键逻辑、依赖关系）
- [ ] 修改范围已确认（`search_files` 查找相关代码）
- [ ] 原文件已备份（可选）
- [ ] 修改方案已制定（位置、内容、预期效果）
- [ ] 修改已执行（`patch` 或 `write_file`）
- [ ] 修改已验证（lint/test/功能验证）
- [ ] 修改已记录（版本历史）

## 参考资源

- 本技能无外部引用文件：命令示例、工具清单、验证清单均在正文（references/ 与 templates/ 从未创建，v3.0.1 清理断裂引用）

## 具体命令示例

```bash
# 创建备份目录
mkdir -p ~/backups/$(date '+%Y%m%d')

# 备份原文件
cp target_file.py ~/backups/$(date '+%Y%m%d')/target_file.py.bak

# 读取文件
read_file target_file.py

# 查找相关代码
search_files pattern="function_name" path="."

# 执行补丁式修改
patch path="target_file.py" old_string="old code" new_string="new code"

# 验证修改
python3 -m py_compile target_file.py
pytest tests/test_target_file.py
```

## 工具推荐清单

| 工具类型 | 推荐工具 | 用途 | 获取方式 |
|---------|---------|------|---------|
| 文件读取 | read_file | 完整读取文件 | Hermes 内置工具 |
| 文件搜索 | search_files | 查找相关代码 | Hermes 内置工具 |
| 补丁修改 | patch | 补丁式修改 | Hermes 内置工具 |
| 文件写入 | write_file | 完整写入文件 | Hermes 内置工具 |
| 语法检查 | pylint/flake8 | Python 语法检查 | `pip install pylint flake8` |
| 单元测试 | pytest | Python 单元测试 | `pip install pytest` |

## 量化评估命令

```bash
# 统计修改前后差异
diff -u target_file.py.bak target_file.py | wc -l

# 检查语法错误
python3 -m py_compile target_file.py 2>&1 | grep -c "Error"

# 运行单元测试
pytest tests/test_target_file.py -v 2>&1 | grep -E "passed|failed"
```

## 实测验证

| 测试 Prompt | 预期输出 | 实际结果 |
|------------|---------|---------|
| "修改这个 Python 文件的函数" | 读取文件 + 查找相关代码 + 补丁修改 + 验证 | ✅ 通过 |
| "这个文件有语法错误，帮我修复" | 读取文件 + 诊断错误 + 修复 + 验证 | ✅ 通过 |
| "如何安全地修改配置文件？" | 备份 + 修改 + 验证流程 | ✅ 通过 |

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 3.0.1 | 2026-09-12 | 周维护 probe：移除断裂引用（references/、templates/ 目录不存在），明确正文自包含 |
| 3.0.0 | 2026-06-18 | 深度优化：添加具体命令示例、工具推荐清单、量化评估命令、实测验证 |
| 2.0.0 | 2026-06-18 | 优化：补充 Frontmatter/检查点/失败模式/反例黑名单/验证清单/参考资源 |
| 1.0.0 | - | 初始版本 |
