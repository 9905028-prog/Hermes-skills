---
name: memory-diagnosis
description: "内存诊断。触发词：内存泄漏、diagnose memory、explorer 泄漏"
---

# 内存诊断技能

> **v1.0.0** — 封装内存分析全流程为可复用技能

## 用法

```bash
# 完整诊断（推荐）
python ~/AppData/Local/hermes/skills/memory-diagnosis/scripts/memory_diagnosis.py

# 快速检查
python ~/AppData/Local/hermes/skills/memory-diagnosis/scripts/memory_diagnosis.py quick

# 泄漏检测（PM > 500MB 的进程）
python ~/AppData/Local/hermes/skills/memory-diagnosis/scripts/memory_diagnosis.py leak

# 检查 explorer 第三方 DLL
python ~/AppData/Local/hermes/skills/memory-diagnosis/scripts/memory_diagnosis.py explorer

# 查看指定进程详情
python ~/AppData/Local/hermes/skills/memory-diagnosis/scripts/memory_diagnosis.py process chrome
```

## 输出说明

| 模式 | 用途 | 输出内容 |
|------|------|----------|
| full | 完整诊断 | 系统概况、交换空间、Top15进程、泄漏检测、要求 |
| quick | 快速概览 | 总内存/可用/Top5进程 |
| leak | 泄漏检测 | 私有内存 > 500MB 的进程 + 总私有内存 |
| explorer | explorer检查 | 第三方 DLL 列表 |
| process | 单进程详情 | WS/PM/VM/线程数/句柄数/启动时间 |

## 常见泄漏处理

1. **explorer.exe 私有内存 > 1GB** → 重启: `taskkill /f /im explorer.exe && start explorer.exe`
2. **Python 进程 > 1GB** → 检查脚本是否有循环引用或大对象缓存
3. **浏览器 > 1GB** → 关闭未使用的标签页，或重启浏览器
4. **Everything 搜索索引 > 800MB** → 重启 Everything 服务

## 验证清单

- [ ] 脚本可执行
- [ ] full 模式输出完整诊断报告
- [ ] quick 模式 3 秒内返回
- [ ] leak 模式正确检测异常进程
- [ ] explorer 模式列出第三方 DLL

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-08-05 | 初始版本：full/quick/leak/explorer/process 五模式 |
## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 前置条件确认 | 依赖缺失或路径错误 → 终止并报告 |
| Phase 2 | 执行前验证 | 输出不符合预期 → 检查输入/参数 |
| Phase 3 | 结果校验 | 质量不达标 → 回滚或重试 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 依赖工具不可用 | 命令执行报错或超时 | 检查依赖安装，使用备用方案 |
| 网络请求失败 | HTTP错误/连接超时 | 重试3次，退化为手动处理 |
| 权限不足 | PermissionError | 检查文件权限或提权方式 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 跳过前置检查直接执行 | 先验证环境和依赖 |
| 忽略错误继续处理 | 立即停止，诊断问题 |
