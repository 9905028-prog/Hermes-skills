---
name: exalidraw
description: "Hand-drawn Excalidraw JSON diagrams (arch, flow, seq). Use for diagram creation. Triggers: 'excalidraw', 'draw diagram', 'architecture diagram', 'flowchart'."
version: 2.0.0
author: Hermes Agent (optimized via darwin-skill互优化)
license: MIT
category: creative
tags: [Excalidraw, Diagrams, Flowcharts, Architecture, Visualization, JSON]
related_skills: [architecture-diagram, claude-design]
---

# Excalidraw Diagram Skill

> **v2.0.0 — 2026-06-03** 经 darwin-skill 9维评估优化

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|---------|
| **CHECKPOINT-1** | 创建前 | 确认元素JSON格式正确 |
| **CHECKPOINT-2** | 保存前 | 确认文件路径有效 |
| **CHECKPOINT-3** | 上传前 | 确认 `cryptography` 已安装 |
| **STOP** | 元素格式错误 | 验证JSON结构 |

---

## Workflow

### 1. 编写元素JSON

Excalidraw使用标准元素JSON数组：

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "hermes-agent",
  "elements": [
    {
      "type": "rectangle",
      "version": 1,
      "versionNonce": 123456789,
      "isDeleted": false,
      "id": "element-1",
      "fillStyle": "hachure",
      "strokeWidth": 1,
      "strokeStyle": "solid",
      "roughness": 1,
      "opacity": 100,
      "angle": 0,
      "x": 100,
      "y": 100,
      "strokeColor": "#000000",
      "backgroundColor": "transparent",
      "width": 200,
      "height": 100,
      "seed": 987654321,
      "groupIds": [],
      "strokeSharpness": "sharp",
      "boundElements": [],
      "updated": 1234567890,
      "link": null,
      "locked": false,
      "text": "Component A"
    }
  ],
  "appState": {
    "viewBackgroundColor": "#ffffff"
  }
}
```

### 2. 保存文件

```python
write_file(
    path="~/diagrams/my_diagram.excalidraw",
    content=json.dumps(diagram_json, indent=2)
)
```

### 3. 上传获取分享链接（可选）

```bash
pip install cryptography  # 首次需要
python skills/creative/excalidraw/scripts/upload.py ~/diagrams/my_diagram.excalidraw
```

---

## 常用元素类型

| 类型 | 用途 |
|------|------|
| `rectangle` | 矩形框 |
| `ellipse` | 椭圆 |
| `diamond` | 菱形 |
| `arrow` | 箭头 |
| `line` | 直线 |
| `freedraw` | 手绘 |
| `text` | 文本 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **JSON格式错误** | 解析失败 | 验证JSON结构符合Excalidraw规范 |
| **元素ID重复** | 渲染异常 | 确保每个元素有唯一id |
| **上传失败** | 网络错误或依赖缺失 | 检查 `cryptography` 是否安装 |
| **坐标超出范围** | 元素不可见 | 检查x/y坐标在合理范围内 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证JSON格式** | 文件无法打开 | 先验证JSON结构 |
| **元素ID重复** | 渲染异常 | 生成唯一ID |
| **不安装依赖就上传** | 上传失败 | 先 `pip install cryptography` |

---

## 验证清单

- [ ] JSON格式正确
- [ ] 元素ID唯一
- [ ] 坐标在合理范围内
- [ ] 上传前安装 `cryptography`

---

## 参考资源

- `references/excalidraw-element-schema.md` — 元素Schema
- `references/excalidraw-examples.md` — 示例图表

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-06-03 | darwin-skill优化：检查点+失败模式+黑名单 |
| 1.0.0 | - | 初始版本 |
