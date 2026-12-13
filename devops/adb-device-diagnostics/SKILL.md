---
name: adb-device-diagnostics
description: 诊断 Android 设备 adb 连 macOS 失败、USB 调试授权不弹窗。触发词：adb, usb调试
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [adb, android, usb-debug, device-diagnostics, xiaomi-tv]
    related_skills: [computer-use]
---

# Android/adb 设备连接诊断

## 使用时机
- Android 设备（小米电视、手机、电视盒子）无法被 adb 识别
- USB 调试授权弹窗不出现
- 刷机/清理任务卡在"等待设备"阶段

## 核心诊断流程（按序执行，每步排除一类根因）

### 第 1 步：确认 adb 设备列表
```bash
ADB=/Users/zhangqing/platform-tools/platform-tools/adb
$ADB devices -l
```
**本机 adb 不在 PATH 中**，必须用完整路径（二进制在 ~/platform-tools/platform-tools/）；裸调 `adb` 报 `command not found`(exit 127)。

- 列表为空 → 设备未枚举，进第 2 步
- 出现 `<device>`（无 unauthorized 后缀）→ 已授权，问题在刷机工具本身
- 出现 `unauthorized` → 设备已连上未授权，需在电视/手机上点"允许"（此时弹窗应已出现）

### 第 2 步：确认 USB 总线是否有设备
```bash
ioreg -p IOUSB -l -w 0 | grep -iE "Product Name|idVendor|idProduct" | head
ioreg -p IOUSB -l -w 0 | grep -c IOUSBDevice
system_profiler SPUSBDataType
```
- `IOUSBDevice` 计数仅 1（控制器自身）或 system_profiler 为空 → **USB 总线无任何外接设备** → 根因是物理连接/电视端设置，不是 adb
- 能看到设备但 adb devices 空 → 驱动/授权状态问题

### 第 3 步：排除 Mac 端口硬件故障
```bash
ioreg -r -c IOUSBHostDevice -l -w 0 | grep -iE "Apple.*USB|USBXHCI"
```
- 能看到 `AppleT8103USBXHCI`（M1 芯片）等控制器且 active → Mac 端口硬件正常，问题在物理连接

### 第 4 步：探测无线 adb（备选）
```python
import socket, ipaddress
for host in ipaddress.ip_network('192.168.50.0/24', strict=False).hosts():
    s = socket.socket(); s.settimeout(0.15)
    if s.connect_ex((str(host), 5555)) == 0: print('OPEN', host)
    s.close()
```
- 有开放端口 → `$ADB connect <ip>:5555` 绕过 USB

## 根因结论速查表

| 现象 | 根因 | 修复 |
|---|---|---|
| adb 空 + USB 总线无设备 | 未物理连接 / 线是充电线 / 电视口不支持 adb / 未开 USB 调试 | 换数据线、换口、电视端开开发者选项+USB调试 |
| adb 显示 unauthorized | 已连上未点授权 | 看弹窗点"允许" |
| adb 空 + USB 总线无设备(含macOS) | macOS 未枚举 USB 设备 / 线是充电线 / 电视口不支持 adb / 未开 USB 调试 | 换数据线(带数据标识)、换口、电视端开开发者选项+USB调试 |
| USB 总线有设备但 adb 空 | 驱动缺失/授权异常 | adb kill-server && adb start-server 重试 |
| 无线 5555 开放 | 开了网络调试 | adb connect <ip>:5555 |\n| 无线调试已开启但 5555 端口未开放 | 端口被系统修改或ROM随机分配 | 通过 `adb tcpip 0` 或在“开发者选项”中查看实际端口后使用 `adb connect <ip>:<actual_port>` 绕过 |

## 电视端开启 USB 调试（需用户操作）
设置 → 关于 → 连点版本号 7 次开启开发者选项 → 开发者选项 → 打开 USB 调试。
部分电视仅 U 盘播放口不支持 adb，需用背面标 `ADB`/`Service` 的数据口。

## 通用 Pitfalls（本机 macOS 环境）

1. **macOS 的 grep 不支持 `-P`**（BSD grep）——提取数字/正则用 `awk`/`sed` 替代；`grep -oP` 报 `invalid option -- P`。
2. **awk 的 `in` 是保留字**——不能用作变量名，改用 `tin`/`tot` 等。
3. **terminal 前台命令禁止 `&` 后台**——用 `terminal(background=true)` 或改写成不依赖 `&` 的写法，否则直接报错。
4. **多个 curl 进程竞争下载同一文件会损坏 zip**——先杀重复进程再单进程下载；GitHub codeload 国内不稳定，用镜像（ghproxy.net）下载；`unzip -l` 报 `cannot find zipfile directory` 即损坏。

## 交付要求
- 结论先行：直接给出根因（设备是否在 USB 总线上），再给排查清单
- 硬件操作（插线、电视端点击）明确标注"需用户动手"；软件部分主动脚本化，不留手动
- 附模型信息块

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
