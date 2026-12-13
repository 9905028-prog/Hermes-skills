# 语言设置配置陷阱

> 2026-09-04 实测：用户反馈回复混入日语，诊断发现 `agent.language` 配置为 `en`

---

## 问题现象

- 用户明确要求中文回复
- 模型偶尔输出日语或英文混合内容
- 无明确的语言切换指令

## 根因

**Hermes 配置默认值问题**：
- `agent.language` 默认值为 `en`（英文）
- Context Compression（上下文压缩）使用此配置生成摘要
- 压缩摘要用英文生成后存入上下文
- 后续请求处理受污染上下文影响，输出语言不统一

**触发条件**：
1. 会话积累超过压缩阈值（75%，约 143K tokens）
2. 压缩调用失败（输出截断）
3. 原始上下文（含外语摘要）直接传给主 API
4. 模型继承之前语言模式

## 诊断命令

```bash
# 检查当前语言设置
hermes config get agent.language
# 预期：zh（如返回 en 需修复）

# 查看配置文件中的 language 字段
grep -n 'language:' ~/.hermes/config.yaml

# 检查压缩配置
grep -A5 'compression:' ~/.hermes/config.yaml
```

## 修复步骤

```bash
# 修改语言设置为中文
hermes config set agent.language zh

# 验证修改成功
hermes config get agent.language
# 应返回：zh

# 重启 Gateway 使配置生效（如需要）
pkill -f 'hermes.*gateway'
hermes gateway run &
```

## 预防措施

1. **定期 `/new` 重置会话**：避免积累过多已污染上下文
2. **监控会话长度**：超过 100K tokens 考虑手动清理
3. **压缩失败处理**：如压缩失败，检查是否有语言污染迹象

## 相关配置

| 配置项 | 默认值 | 推荐值 | 说明 |
|--------|--------|--------|------|
| `agent.language` | `en` | `zh` | 全局语言设置 |
| `compression.language` | `en` | `zh` | 压缩摘要语言 |
| `compression.threshold` | `0.75` | `0.75` | 触发压缩的 token 比例 |
| `protect_last_n` | `30` | `50` | 保护最近 N 条消息 |

## 参考

- `devops/hermes-maintenance` §1.6d 语言设置陷阱
- `references/chrome-cdp-camofox-switch.md` 浏览器配置切换
