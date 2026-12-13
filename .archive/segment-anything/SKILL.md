---
name: segment-anything
description: "SAM: zero-shot image segmentation via points, boxes, masks. 触发词：sam, segment anything, image segmentation, mask"
---

# Segment Anything Model (SAM)

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 分割前 | 确认 SAM 已安装 |
| **CHECKPOINT-2** | 分割前 | 确认图像已加载 |
| **CHECKPOINT-3** | 分割后 | 验证 mask 合理 |
| **STOP** | 显存不足 | 用 sam-vit-h 或 CPU |

---

## 功能

SAM：通过点、框、掩码进行零样本图像分割。

---

## 安装

```bash
pip install segment-anything
```

---

## 使用

```python
from segment_anything import SamPredictor
predictor = SamPredictor(sam_model)
predictor.set_image(image)
masks, scores, logits = predictor.predict(point_coords=points, point_labels=labels)
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **工具未安装** | `command not found` | 安装 segment-anything |
| **模型未下载** | 文件未找到 | 下载 SAM 权重 |
| **显存不足** | OOM 错误 | 用 sam-vit-b 或 CPU |
| **mask 不合理** | 分割错误 | 调整输入点/框 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不检查显存** | OOM | 先检查可用显存 |
| **用大模型不降精度** | OOM | 用 sam-vit-b |
| **不验证 mask** | 错误分割 | 检查 mask 合理性 |

---

## 验证清单

- [ ] segment-anything 已安装
- [ ] SAM 模型已下载
- [ ] 显存充足
- [ ] mask 合理

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |