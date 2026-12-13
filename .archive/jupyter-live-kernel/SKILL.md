---
name: jupyter-live-kernel
description: "Iterative Python via live Jupyter kernel (hamelnb). 触发词：jupyter, live kernel, hamelnb, interactive python"
---

# Jupyter Live Kernel

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 使用前 | 确认 hamelnb 已安装 |
| **CHECKPOINT-2** | 执行前 | 确认 kernel 已启动 |
| **CHECKPOINT-3** | 执行后 | 验证输出正确 |
| **STOP** | Kernel 无响应 | 重启 kernel |

---

## 功能

通过 live Jupyter kernel 进行迭代式 Python 执行。

---

## 安装

```bash
pip install hamelnb
```

---

## 使用

```bash
hamelnb start  # 启动 kernel
hamelnb exec "print('hello')"  # 执行代码
hamelnb stop   # 停止 kernel
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **工具未安装** | `command not found` | 安装 hamelnb |
| **Kernel 未启动** | 连接失败 | 先 `start` |
| **代码执行错误** | 异常返回 | 检查代码语法 |
| **Kernel 卡住** | 无响应 | 重启 kernel |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不启动 kernel** | 连接失败 | 先 `hamelnb start` |
| **执行阻塞代码** | kernel 卡住 | 避免无限循环 |
| **不关闭 kernel** | 资源泄漏 | 用 `stop` 关闭 |

---

## 验证清单

- [ ] hamelnb 已安装
- [ ] Kernel 已启动
- [ ] 代码执行成功
- [ ] Kernel 已关闭

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |