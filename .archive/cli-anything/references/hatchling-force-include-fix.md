# Hatchling force-include 重复文件修复

当使用 hatchling 构建 wheel 时出现 `ValueError: A second file is being added to the wheel archive at the same path` 错误。

---

## 错误原因

`pyproject.toml` 中的 `tool.hatch.build.targets.wheel.force-include` 表指定了要强制包含的文件/目录，但这些文件可能已经是 `packages` 的一部分，导致重复。

---

## 错误示例

```
ValueError: A second file is being added to the wheel archive at the same path: `agent_reach/guides/setup-exa.md`.
```

---

## 修复方法

### 方案1: 删除 force-include 表

如果文件已经作为 package 的一部分被包含，直接删除 `force-include` 表：

```toml
# 删除前
[tool.hatch.build.targets.wheel.force-include]
"agent_reach/guides" = "agent_reach/guides"
"agent_reach/skill" = "agent_reach/skill"
"agent_reach/scripts" = "agent_reach/scripts"

# 删除后
# force-include removed - guides/skill/scripts are already part of agent_reach package
```

### 方案2: 使用 exclude 排除重复文件

```toml
[tool.hatch.build.targets.wheel]
packages = ["agent_reach"]
exclude = ["agent_reach/guides", "agent_reach/skill", "agent_reach/scripts"]

[tool.hatch.build.targets.wheel.force-include]
"agent_reach/guides" = "agent_reach/guides"
```

---

## 验证

```bash
pip install /path/to/package
```

如果修复成功，wheel 构建将顺利完成。
