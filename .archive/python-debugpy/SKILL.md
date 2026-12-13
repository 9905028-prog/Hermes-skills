---
name: python-debugpy
description: "Debug Python: pdb REPL + debugpy remote (DAP). 触发词：python debug, debug python, pdb, debugpy, breakpoint"
---

# Python Debugger (pdb + debugpy)

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

Three tools, picked by situation:

| Tool | When |
|------|------|
| **`breakpoint()` + pdb** | Local, interactive, simplest. Add `breakpoint()` in source, run normally. |
| **`python -m pdb`** | Launch existing script under pdb with no source edits. |
| **`debugpy`** | Remote/headless/attach to running process. Works for long-lived processes. |

**Start with `breakpoint()`.** It's the cheapest thing that works.

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 调试前 | 确认能复现问题 |
| **CHECKPOINT-2** | 设置断点前 | 确认代码路径正确 |
| **CHECKPOINT-3** | 附加前 | 确认进程 PID 有效 |
| **STOP** | 无法复现 | 先收集更多信息 |

---

## 何时使用

- 测试失败，traceback 无法揭示原因
- 需要单步执行观察集合变化
- 长运行进程（gateway, tui_gateway）行为异常
- Post-mortem：生产代码异常，想检查崩溃现场
- 子进程是 bug 源头

**不要用：** `print()` / `logging.debug` 能在 1 分钟内解决的问题，或 `pytest -vv` 已揭示的问题。

---

## pdb 快速参考

| 命令 | 动作 |
|------|------|
| `h` | help |
| `n` | next line (step over) |
| `s` | step into |
| `r` | return from current function |
| `c` | continue |
| `unt N` | continue until line N |
| `j N` | jump to line N |
| `l` / `ll` | list source |
| `w` | where (stack trace) |
| `u` / `d` | move up/down stack |
| `a` | print args of current function |
| `p expr` / `pp expr` | print / pretty-print |
| `display expr` | auto-print on every stop |
| `b file:line` | set breakpoint |
| `b func` | break on function entry |
| `b file:line, cond` | conditional breakpoint |
| `cl N` | clear breakpoint N |
| `tbreak file:line` | one-shot breakpoint |
| `!stmt` | execute arbitrary Python |
| `interact` | drop into full Python REPL |
| `q` | quit |

---

## 用法示例

### Recipe 1: Local breakpoint

```python
def compute(x, y):
    result = some_helper(x)
    breakpoint()  # <-- drops into pdb here
    return result + y
```

### Recipe 2: Post-mortem

```python
try:
    risky_operation()
except Exception:
    import pdb; pdb.post_mortem()
```

### Recipe 3: debugpy 远程附加

```bash
# 在代码中添加
import debugpy
debugpy.listen(5678)
print("Waiting for debugger attach...")
debugpy.wait_for_client()
breakpoint()

# 附加
python -m debugpy --listen 5678 script.py
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **断点未命中** | 代码未暂停 | 确认断点位置正确，检查代码路径 |
| **无法附加进程** | 连接失败 | 确认端口开放，进程正在运行 |
| **pdb 卡住** | 无响应 | 用 `c` continue 或 `q` quit |
| **变量不可见** | NameError | 确认作用域，用 `interact` 进入 REPL |
| **多线程调试混乱** | 线程切换 | 用 `thread` 命令切换线程 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **在不相关代码设断点** | 断点未命中 | 确认代码执行路径 |
| **忽略 pdb 提示** | 操作失败 | 仔细阅读 (Pdb) 提示 |
| **用 print 替代调试** | 效率低 | 用 breakpoint() 直接检查 |
| **不退出 pdb** | 进程卡住 | 用 `q` 或 `c` 退出 |

### 限制

- ❌ pdb 不适合生产环境（会阻塞）
- ❌ 异步代码调试复杂
- ❌ 多线程调试需要额外命令

---

## 验证清单

- [ ] 问题可复现
- [ ] 断点位置正确
- [ ] 能进入调试器
- [ ] 变量可检查
- [ ] 能正常退出

---

## 参考资源

- `systematic-debugging` — 四阶段调试流程
- `node-inspect-debugger` — Node.js 调试

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |