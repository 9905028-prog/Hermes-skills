---
name: camerafox-browser
description: Camofox browser configuration manager for Hermes Agent. Handles browser profiles, proxy settings, and anti-detection. Triggers: camofox, browser config, anti-detection, browser profile. Do NOT use for: driving/automating a browser session (use agent-browser or the browser_* tools), configuring Hermes's built-in browser engine.
version: "0.1.0"
category: devops
tags: [browser, camofox, automation, anti-detection]
author: Hermes Agent
license: MIT
---

# Camofox Browser Manager

管理 Camofox 浏览器配置，处理反检测设置。

## 🔴 检查点设计

| 阶段 | 检查点 | STOP条件 |
|------|--------|----------|
| Phase 1 | 环境检查 | Camofox 未安装 → 停止并提示安装 |
| Phase 2 | 配置验证 | 配置文件损坏 → 回滚到默认配置 |
| Phase 3 | 启动验证 | 浏览器无法启动 → 检查端口占用 |

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| Camofox 未安装 | 命令 not found | 提供安装指引 |
| 端口冲突 | Address already in use | 停止占用进程或更换端口 |
| 配置损坏 | 启动报错 | 删除配置文件夹重试 |
| 反检测失败 | 被识别为自动化 | 检查指纹配置 |

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 忽略配置文件损坏 | 主动检测并修复 |
| 使用硬编码路径 | 使用环境变量或配置项 |
| 不验证浏览器启动 | 检查进程状态 |

## 验证清单

- [ ] Camofox 已安装
- [ ] 配置文件存在且有效
- [ ] 端口未被占用
- [ ] 浏览器可正常启动

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 0.1.0 | 2026-09-06 | 初始版本 |
