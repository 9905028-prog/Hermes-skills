---
name: agnes-ai-rate-limit-management
version: 1.0.0
description: Agnes AI rate limits and config.
tags: [agnes, rate-limit, rpm, enterprise-certification]
---

# Agnes AI Rate Limit Management

## When to Use

User reports `429 RateLimitError` from `api.agnes-ai.cn`; asks about Agnes AI RPM, enterprise certification, or token plans; needs to upgrade from 20 RPM.

## Procedure

### 1. Read official limits
最新官方值（2026-09-23 文本 RPM 统一下调 50%）：免费 `default` = 10 RPM，企业 `enterprise` = 20 RPM，Token Plan = 1,000 RPM。数据源：https://wiki.agnes-ai.com/zh-Hans/docs/tokenplan（reference 文件缺失，直接读在线文档）。

### 2. Identify current key type
Inspect `~/.hermes/.env` `HERMES_AGNES_KEY`; determine if free/default, enterprise, or token plan.

### 3. Upgrade via Agnes control panel (manual step)
- **Enterprise**: Login `https://platform.agnes-ai.cn` → 控制台找「实名认证 / 企业认证」→ 提交企业资质 → 免费 → 企业档（2026-09-23 后实际 10 → 20 RPM）。
- **Token Plan**: Login → subscribe Starter/Plus/Pro → 20 → 1,000 RPM + quotas.

### 4. Generate new key of correct type
Create a new API key matching the new user plan (enterprise or token plan). Different types use independent restriction pools.

### 5. Update Hermes environment
Replace `HERMES_AGNES_KEY` in `~/.hermes/.env`. Optionally backup old `.env` first.

### 6. Restart gateway
Run gateway restart script (`hermes gateway restart` or external restart script). Do not assume `.env` changes take effect without restart.

### 7. Verify
Check `~/.hermes/logs/agent.log` for `model=agnes-*` and absence of `RateLimitError` / `429`.

## Pitfalls

- **Manual platform step unavoidable**: Enterprise verification and Token Plan subscription require logging into Agnes control panel; no CLI/script can complete verification.
- **Key type determines pool**: Free key, enterprise key, and token plan key are independent pools; using an old free key keeps you at 20 RPM even after upgrading.
- **Multiple same-type keys share pool**: Creating multiple enterprise keys does not add 40 + 40 RPM; they share one enterprise pool.
- **Restart required**: `.env` updates only load after gateway restart; verify via logs, not by reading `.env` back.
- **Must create new enterprise key**: 认证完成后旧免费密钥仍走免费池（10 RPM）。必须在控制台新建「企业认证密钥」，替换 `HERMES_AGNES_KEY` 后重启 gateway，否则白认证。
- **RPM 已下调 50%**（2026-09-23）：企业认证文本实际只到 20 RPM（非旧文档 40），Token Plan 才到 1000。
- **429 meaning**: Error message "请登录platform进行实名认证以获取更高rpm" means free/default user exceeded 20 RPM; enterprise certification is the correct fix.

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
