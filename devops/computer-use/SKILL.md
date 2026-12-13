---
name: computer-use
version: 1.0
author: Hermes Agent
license: MIT
description: Computer Use 安装与权限授权。触发词：computer-use, cua-driver, 桌面控制, 权限。
tags:
  - computer-use
  - cua-driver
  - desktop-control
related_skills:
  - browser-config-manager
---

## When to Use

用户问「computer-use」「cua-driver」「桌面操作」「安装」「授权」是否就绪。需区分：技能文件不存在（插件装在 Hermes core，非独立 skill），但执行逻辑固定。

## 流程（按顺序）

1. 装：
   - `hermes computer-use install`（准备 pinned cua-driver，Hermes PM 安装；等价于首次启用 Computer Use toolset 的 post-setup hook）
   - 若超时/失败，后台执行或重试（之前曾因网络 read timeout 失败，最终成功）
2. 状态确认：
   - `hermes computer-use status`（输出 cua-driver 版本/状态）
   - `hermes computer-use doctor`（cua-driver health_report，TCC/版本/平台）
3. 授权（macOS 必需，否则无实际控制）：
   - 系统设置 > 隐私与安全性 > 辅助功能（Accessibility）
   - 系统设置 > 隐私与安全性 > 屏幕录制（Screen Recording）
   - 允许 CuaDriver.app
   - 引导/授权：`hermes computer-use permissions grant`（for guidance）

## 当前状态（2026-10-29 实测，全部完成）

- cua-driver: **0.21.0 已 ready**（`hermes computer-use install` 退出码 0；`status` EXIT=0）
- 权限：**Accessibility + Screen Recording 均已授权**（TCC `auth_value=2`），`hermes computer-use doctor` 整体 **ok**，桌面控制可用。
- **直连截屏**（ScreenCaptureKit direct capture，绕过系统窗口选择器）：仍差**运行时弹窗点 Allow**，属可选增强；doctor ok ≠ 直连已通，两层授权需分别确认。

## 直连截屏（第二层授权，2026-10-29 实测）

- TCC 有 ScreenCapture 记录 ≠ 直连捕获已通。grant 会报 `CuaDriver still cannot use direct ScreenCaptureKit capture`，即使 `Accessibility and Screen Recording are granted`。
- 需在 macOS 弹窗（`Choose Allow to request and verify direct capture now…`）出现时点 **Allow**；或系统设置「屏幕与系统音频录制」（macOS 26 独立项，与「屏幕录制」不同）允许 CuaDriver。
- grant 是阻塞命令，弹窗必须点到；后台跑会因弹窗没人点而 exit 1，务必在用户可见终端跑并提醒点 Allow。
- 直连失败**不阻塞核心功能**：只有 Accessibility+ScreenCapture 时，`computer_use capture mode=ax` 仍返回完整 AX 树、`mode=vision` 仍出图+视觉分析。doctor 的 `screen_capture_capability` 显示 `not probed`（health_report 只读不探测）是**正常**，非失败。
- **勿循环**：grant 反复报 `still cannot use direct capture` 时，别再让用户反复授权；改用 capture ax/vision 实测核心，能出树/出图即判定可用并交付，直连截屏按可选增强说明。这是避免 5 次 grant 循环的关键出口。

## cua-driver PATH 陷阱（2026-10-29 实测）

- `cua-driver` **不在 PATH**，CLI 直接敲会 `command not found`；全路径 `~/.hermes/tools/cua-driver-<ver>-darwin-arm64/CuaDriver.app/Contents/MacOS/cua-driver`（当前 0.21.0）。
- `&&` 链（`tccutil reset ... && cua-driver stop && hermes ... grant`）会因 command not found 短路，后续 grant 不执行；用 `;` 分隔或用全路径。
- `hermes computer-use` 无 stop 子命令；`cua-driver stop` 用全路径（EXIT=0 即使未运行）。

## 授权验证（必查，勿只听用户「已授权」）

`hermes computer-use doctor` 逐项看：`tcc_accessibility` 与 `tcc_screen_recording` 必须都是 `granted` 才算可用；任一 NOT granted 即 degraded，桌面控制不可用。

用系统 TCC 库交叉确认，区分「从未授权 / 已授权 / 记录过期」：

```
sqlite3 "/Library/Application Support/com.apple.TCC/TCC.db" \
  "SELECT service,client,auth_value FROM access WHERE client LIKE '%trycua%' OR service LIKE '%creen%' OR service LIKE '%ccess%';"
```

- 无 `com.trycua.driver` 记录 → 从未授权（需去系统设置勾选）
- `auth_value=2` → 已授权
- 系统设置显示 ON 但 doctor 仍报 NOT granted → 记录过期（签名不匹配），先 `tccutil reset` 再重授

## 授权陷阱

- `hermes computer-use permissions grant` 会**阻塞等待用户在系统设置确认**（实测 90s 超时 exit 124），属正常等待不是故障；应后台运行或告知用户它在等确认，勿当挂死 kill。
- 屏幕录制页若未自动列出 CuaDriver.app，需点「+」手动添加：`/Users/zhangqing/.hermes/tools/cua-driver-<ver>-darwin-arm64/CuaDriver.app`（bundle `com.trycua.driver`）。
- 过期授权重置：`tccutil reset ScreenCapture com.trycua.driver`（及 `tccutil reset Accessibility com.trycua.driver`）后重新 `hermes computer-use permissions grant`。
- 授权完成后若 doctor 仍不识别，重启驱动会话（kill 旧 `cua-driver serve` 进程后重新 grant，或让 Hermes 重启 MCP 会话）。

## 定位澄清（用户常问错）

`computer_use` 是 Hermes **内建工具**（tools/computer_use/），**不是 MCP 服务器**。项目 mcp_servers 里没有桌面控制 MCP：ekko-studio-* 是 Studio 家族（API/设备/计划/use），REA 是逆向分析。用户问「有没有操作电脑的 MCP」时，答内建 computer_use + terminal + browser_exec 即可，勿称 MCP。

## 用户偏好（桌面/浏览器操作）

桌面、浏览器、应用窗口这类任务**首选 `computer_use`（cua-driver 桌面控制）驱动**，不用 browser_exec / Playwright CDP。用户已明确纠正过：CDP 连不上也要换 computer_use 而非排查 CDP。

## 桌面驱动实战（computer_use 工具，实测）

### 打开应用 / 网页
- `computer_use` **没有 launch/open_url action**。应用已运行且有窗口 → focus_app/capture；应用运行但**无窗口**（focus_app 报 `No on-screen window found`，list_apps 显示 windows 空）→ 用系统 `open -a <App> "<URL>"` 起窗口，之后 computer_use 可接管。
- 验证已打开：capture(app=...) 看 `window_title`（如网易 → 「网易」）。

### Screen Recording 未授权时仍可操作
- capture mode=som 图像是 0x0（无画面），但 **mode=ax 仍返回完整 AX 树**（元素 + label + bounds）。盲操作按 ax 树 label 定位即可，无需截图。授权修复走 `hermes computer-use permissions grant`。

### input target 规则（关键 pitfall）
- input actions（click/type/key）**总是命中上次 capture/focus_app 的 sticky target**。带 app 参数若与 sticky target 不符 → `input_target_mismatch`。解决：去掉 app 参数（命中当前 target），或先 capture(app=...) 设 target 再操作。

### key/type 后验证（勿盲目重试）
- key 交付后 effect 常为 `unverifiable` + verdict=verify_fresh_state：**先 capture 验证结果**再决定重试或升级 foreground。实测 background 模式 `cmd+q` 能退出 Safari（窗口消失 + `pgrep -x Safari` 进程退出双验证）。

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 参数/输入确认完成 | 输入无效 → 停止，要求用户澄清 |
| Phase 2 | 核心操作执行完成 | 执行失败 → 触发 fallback 路径 |
| Phase 3 | 输出/结果交付 | 输出为空或异常 → 停止，报告错误 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 命令/工具不可用 | command not found / exit != 0 | 降级到替代命令；仍失败则报告用户 |
| 网络/API 请求超时 | timeout / connection refused | 重试 2 次（指数退避）；仍失败则返回错误摘要 |
| 文件/路径不存在 | FileNotFoundError | 确认路径或提示用户手动创建 |
| 输出为空/异常 | 结果长度 < 阈值 / 格式不对 | 重新执行 + 检查参数；仍异常则停止 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 未确认输入就执行有副作用的命令 | 先展示将要执行的命令，确认后再执行 |
| 忽略失败信号继续执行 | 遇到非零 exit code 立即停止 |
| 使用模糊/软化措辞描述操作步骤 | 使用具体命令、具体参数、具体路径 |

## 验证清单

- [ ] 前置依赖（命令/包/权限）已确认可用
- [ ] 核心步骤按顺序执行无报错
- [ ] 输出非空且格式符合预期
- [ ] 失败路径已触发并正确处理

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.1 | 2026-08-01 | 批量补充：检查点/失败模式/黑名单/验证清单/版本历史 |
