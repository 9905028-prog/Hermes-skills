# state-db-writer-guard Hook 损坏恢复

## 症状
`~/.hermes/agent-hooks/state-db-writer-guard.py` 报 `Exec format error` 或 `hook exited 1 with no directive`，且**所有** terminal 命令（含 `ls`/`diff`/`cp`）被 fail-closed 拦截；`execute_code`/`write_file` 走 hook 通道也被连带拦。

## 根因（两种模式）
1. **文件被 JSON 转义写坏**：整文件压成一行、换行变字面 `\n`、shebang `#!/usr/bin/python3\n"""` 失效 → 内核无法 exec → 守护进程判定 hook 不可执行 → fail-closed。
2. **Python 3.10+ 语法在系统 Python 3.9 崩溃**：hook 用了 PEP 604 联合类型注解（如 `-> int | None`），shebang 指向系统 `python3`（本机 3.9），import 时抛 `TypeError: unsupported operand type(s) for |: 'type' and 'NoneType'` → 脚本 exit 1 → fail-closed。**agent.log 的 `shell hook exited 1` 行带 stderr traceback，grep 它即见真凶。**

## 判据（区分 hook 坏 vs 命令命中规则）
- `Exec format error` + 连只读命令也被拦 = hook 自身无法执行
- `hook exited 1 with no directive` + agent.log 有 Python TypeError traceback = Python 版本不兼容
- 报中文「已阻止」提示 = hook 正常、命令命中规则

## 恢复
```bash
# 模式1：文件被写坏 → 从备份恢复
cp ~/.hermes/backups/rebuild-<ts>/agent-hooks/state-db-writer-guard.py \
   ~/.hermes/agent-hooks/state-db-writer-guard.py

# 模式2：Python 3.9 兼容 → 改 `-> int | None` 为 `-> Optional[int]`，并 `from typing import Optional`

# 验证：直接跑脚本（不入网关），放行命令应 exit 0 无输出，命中规则命令应 exit 2 或输出 {"action":...}
echo '{"tool_name":"terminal","tool_input":{"command":"echo hello"}}' \
  | /Users/zhangqing/.hermes/agent-hooks/state-db-writer-guard.py; echo "exit=$?"
```
备份完好判据：241 行、~9907B、shebang 首行。恢复后重发一条命令验证 hook 恢复执行。

**改动守卫脚本的纪律**：它是常驻配置，改动后必须用系统 `python3 --version` 自检 3.9 兼容（不是 venv 的 3.14）。`fail_closed: true` 下守卫崩溃 = 所有工具调用瘫痪，是「全部命令被拦」的第一嫌疑，先查守卫再查别的。
