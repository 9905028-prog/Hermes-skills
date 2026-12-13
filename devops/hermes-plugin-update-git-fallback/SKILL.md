---
name: hermes-plugin-update-git-fallback
description: holographic 插件 Git 备用升级流程，hermes plugins update 卡死时用
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [plugin, update, git, fallback, holographic]
related_skills: [hermes-maintenance]
---

## 触发条件

`hermes plugins update holographic --force` 卡在 "Checking catalog pin"（耗时超 2min），或 GitHub 网络不通导致卡死。

# holographic 插件 Git 备用升级流程

## When to Use

触发条件：`hermes plugins update holographic --force` 卡在 "Checking catalog pin"（耗时超 2min），或 GitHub 网络不通导致卡死。

## 本次 2026-11-29 实录

| 项目 | 结果 | 备注 |
|------|--------|------|
| `hermes plugins update holographic --force` | exit -15 (SIGTERM，被 kill) | 卡在 "Checking catalog pin"，未自行完成 |
| `git fetch --all --tags --prune` | OK | 拉取所有 tag 成功 |
| Latest tag | v0.33.2 | `git tag --sort=-creatordate | head -1` |
| 旧 HEAD sha | e9c47ea499e45b456efa8ccad82e2d9d73793116 (v0.29.2) | |
| 新 HEAD sha | c810ff064b0c28a47ab5131a06feca027686a931 (v0.33.2) | |
| `.hermes-catalog.json` sha | e9c47ea... 改为 c810ff0... | |
| 最终验证 | `hermes plugins list | grep holographic` | holographic │ enabled │ 0.33.2 │ Holographic │ catalog:community │ |

## 可复用步骤

```bash
# Step 1: 进入插件目录
cd ~/.hermes/plugins/holographic

# Step 2: 拉取所有 tag 与远程变化
git fetch --all --tags --prune

# Step 3: 检出最新 tag
git checkout v0.33.2

# Step 4: 验证当前 HEAD
# 预期输出：c810ff064b0c28a47ab5131a06feca027686a931
git rev-parse HEAD

# Step 5: 同步 catalog sha 到 .hermes-catalog.json
# 只改 sha 字段，其它字段保持不变
cat .hermes-catalog.json | sed 's/"sha": "e9c47ea499e45b456efa8ccad82e2d9d73793116"/"sha": "c810ff064b0c28a47ab5131a06feca027686a931"/' > .hermes-catalog.json.tmp
mv .hermes-catalog.json.tmp .hermes-catalog.json

# Step 6: 清理遗留临时目录
rm -rf ~/.hermes/plugins/.update-* ~/.hermes/plugins/.repin-*

# Step 7: 验证升级结果
hermes plugins list | grep holographic
# 预期输出：│ holographic     │ enabled     │ 0.33.2  │ Holographic      │ catalog:community │
```

## 备注与风险点

| 项目 | 内容 |
|------|------|
| 网络依赖 | 需要能 git fetch 到 GitHub（或已配置国内镜像）。官方源不可达时，先设置 HERMES_REPO_URL 或使用 git 镜像。 |
| catalog sha 唯一性 | .hermes-catalog.json 中的 sha 必须是该插件 Git commit 的完整 SHA（40 位 hex），否则 Hermes 可能因校验失败而回退到旧版本或报错。 |
| 临时目录清理 | hermes plugins list 运行时会在 .hermes/plugins/ 下创建 .update-<random>/.repin-* 临时目录，升级后必须手动执行 `rm -rf .update-<random> .repin-*`，防止下次排查时产生干扰。 |
| 双 install 同步 | 若有第二套 install，同步前确认 ~/.hermes/hermes-agent 与 ~/.hermes/installs/ff2b13d6.../workspace 的 holographic 目录内容一致。需要时可用 rsync -a ~/.hermes/plugins/holographic/ <target>/holographic/。 |
| revert | 若升级后出现兼容性问题，`git checkout e9c47ea499e45b456efa8ccad82e2d9d73793116` 即可回滚到 v0.29.2。同时把 .hermes-catalog.json 的 sha 改回原值。 |

## 与官方 CLI 的区别

| 特性 | hermes plugins update（CLI） | 本技能（Git 备用） |
|------|--------------------------|---------------------------|
| 卡顿原因 | 网络超时 / Git 长操作 / pin 检查逻辑 | 直接绕过 CLI，用原生 git 操作 |
| catalog sha 更新 | 由 CLI 自动完成（内部调用） | 手动 patch 或 sed .hermes-catalog.json |
| 需要用户干预 | 需要手动中断卡死进程 + 执行本技能步骤 | 无需等待 CLI 超时，直接执行 git 命令 |
| 成功判据 | CLI 退出码 + 日志文本 | hermes plugins list 输出版本为新版 + catalog sha 匹配 |

## 相关技能

- hermes-maintenance（~/.hermes/skills/devops/hermes-maintenance） — 涵盖 gateway 重启、升级、维护窗口等更广的维护流程。本技能侧重插件层面的 git fallback。

---
*创建时间: 2026-11-29*
*最后验证: holographic 已升级至 0.33.2，hermes plugins list 显示 enabled 0.33.2*


## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 接收任务 | 确认需求明确、必要输入已就位 |
| **CP-2** | 执行前 | 校验前置条件与依赖（命令/路径/权限） |
| **CP-3** | 完成后 | 验证输出并回读确认 |
| **STOP** | 遇到阻碍 | 暂停并说明原因，不强行继续 |


## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| 前置命令缺失 | `command not found` | 先 `command -v <cmd>` 探测，缺失则给替代方案 |
| 目标路径不存在 | `FileNotFoundError` / 目录缺失 | 停下报告，不自动创建父目录 |
| 输出为空 | stdout 空串 | 视为失败，换数据源或报告，不静默通过 |
| 外部依赖超时 | >30s 无响应 | 重试 1 次，仍失败则中止并说明 |


## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|---------|
| 把用户动作推回给用户 | 优先脚本化自动完成 |
| 忽略失败静默通过 | 失败必须显式报告 |
| 用模糊措辞代替阈值 | 写具体数字/格式/示例 |
| 未验证就宣称成功 | 回读文件/进程/接口再下结论 |


## 验证清单

- [ ] 前置命令/依赖已确认可用
- [ ] 目标文件已存在并已先读再写
- [ ] 输出已回读验证，非空且符合预期
- [ ] 失败分支有明确报告，未静默


## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-12-06 | 每周维护巡检补齐核心要素（检查点/失败模式/黑名单/验证清单） |
| 1.0.0 | - | 初始版本 |
