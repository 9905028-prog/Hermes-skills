---
name: platform-reset-message-i18n
description: 平台重置消息格式不一致诊断（QQ vs WeChat/WeCom/Feishu）
---

# 平台重置消息格式不一致

## 症状
- QQ 端 `/new` 显示：`✨ 会话已重置！重新开始。` + 露出 `gateway.reset.header_default` 等原始 i18n 键片段
- 微信/企微/飞书端 `/new` 显示：`✅ 已重置会话（/new）` + 完整模型信息（主模型 + Fallback 链 + session.info）

## 根因
`gateway/locales/zh.yaml` 里 `reset:` 段定义两套头部键：
- `header_default` → "✨ 会话已重置！重新开始。"
- `header_new` → "✨ 新会话已启动！"

QQ 平台适配器在生成重置通知时错误使用 `header_default` 而非 `header_new`，同时未正确注入 `gateway.session.info_model` / `provider` / `context` 的格式化值，导致用户看到干原始模板而非翻译后消息。

## 诊断步骤
```bash
# 1. 比对各平台 /new 响应（关注头部emoji与是否含模型信息）
grep -iE "header_default|header_new" ~/.hermes/logs/agent.log | tail -5

# 2. 查第 i18n 文件确认键存在
grep -A3 "reset:" ~/.hermes/hermes-app/*/gateway/locales/zh.yaml 2>/dev/null | head -10

# 3. 确认其他平台正常 = 不是全局翻译缺失，而是平台适配器选错键
```

## 修复方向
- 确保 QQ 平台适配器使用 `gateway.reset.header_new` 而非 `header_default`
- 验证 `gateway.session.info_model` / `info_provider` / `info_context` 在 QQ 端正确渲染（非指印出键名）
- 必要时重启 Gateway 让 i18n 加载生效

## 相关配置
- `~/.hermes/hermes-app/*/gateway/locales/zh.yaml`（重置消息模板）
- `gateway/session_context.py` 或平台适配器（`slach_commands.py` `_reset_notice_session_info`）
- `config.yaml` 中无直接控制项；属运行时平台适配行为

## 参考
- `gateway-outage-diagnosis`（平台连接差异诊断）
- `devops/hermes-maintenance` §1.12 Per-Channel 模型路由（平台级差异处理）
