# ECC 技能转化模式

## 来源

ECC (Everything Claude Code) v2.0 — `affaan-m/ECC` 仓库，467 个文件。

## 转化原则

ECC 是为 Claude Code 设计的框架，Hermes Agent 有自己的技能体系。转化时：

1. **保留方法论** — ECC 的核心流程、检查清单、工作流
2. **适配 Hermes** — 使用 Hermes 的工具集（terminal, read_file, write_file, patch 等）
3. **结构化输出** — 每个技能包含：触发条件、失败模式、验证清单、版本历史

## 转化的 9 个技能

| ECC 来源 | Hermes 技能 | 类别 |
|----------|-------------|------|
| AGENTS.md + agents/ | agent-orchestration | devops |
| code-reviewer agent | code-review | software-development |
| tdd-guide agent | tdd-workflow | software-development |
| security.md rules | security-review | software-development |
| coding-style.md rules | coding-standards | software-development |
| continuous-learning-v2 | continuous-learning | skill-evolution-system |
| skills/api-design | api-design | software-development |
| testing rules | verification-workflow | software-development |
| git-workflow.md rules | git-workflow | github |

## 关键模式

### 1. 分级审查模式

```
CRITICAL → 安全漏洞/数据丢失 → 阻止
HIGH     → Bug/重大质量问题 → 警告
MEDIUM   → 可维护性问题     → 信息
LOW      → 风格/次要建议    → 注意
```

### 2. TDD 强制流程

```
RED (写测试，应失败) → GREEN (最小实现，应通过) → REFACTOR (改进，覆盖率≥80%)
```

### 3. 置信度评分

```
0.3 试探性 → 0.5 适度 → 0.7 强 → 0.9 几乎确定
```

### 4. 作用域规则

```
project: 语言/框架约定、代码风格
global:  安全实践、通用最佳实践、Git 实践
```

## 验证清单

- [ ] 技能是否包含触发条件？
- [ ] 技能是否包含失败模式？
- [ ] 技能是否包含验证清单？
- [ ] 技能是否包含版本历史？
- [ ] 技能格式是否符合 SKILL.md 规范？

## 参考

- ECC 仓库: https://github.com/affaan-m/ECC
- Hermes 技能规范: https://hermes-agent.nousresearch.com/docs