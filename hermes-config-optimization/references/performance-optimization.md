# Hermes 性能优化参考

## 延迟诊断流程

用户反馈"慢" → 查 agent.log 确认延迟分布 → 定位瓶颈环节

### 延迟分布判断（从日志提取）

```bash
# 查看最近 10 次 API 调用延迟分布
grep "API call" ~/.hermes/logs/agent.log | tail -10
```

输出示例：
```
API call #10: model=agnes-2.5-flash provider=agnes in=180K out=692 total=180,692 latency=13.5s cache=98%
```

**解读：**
- `latency` > 10s：LLM 推理瓶颈，考虑换快模型
- `cache` < 90%：缓存未命中，检查 prompt_caching 配置
- `in` 字段大（>150K）：prompt 体积过大，检查 AGENTS.md/工具 Schema

### 瓶颈定位决策表

| 症状 | 可能原因 | 诊断命令 | 优化方向 |
|------|---------|---------|---------|
| latency 高 + cache 高 | 模型本身慢 | 同上 | 换 Flash 类模型 |
| latency 高 + cache 低 | 缓存未生效 | `hermes config get prompt_caching` | 调整 strategy |
| in 字段大 (>150K) | prompt 冗余 | `wc -c ~/.hermes/hermes-agent/AGENTS.md` | 移除 AGENTS.md |
| in 字段大 + 工具多 | 工具 Schema 膨胀 | `hermes config get toolsets` | 禁用不用的工具集 |
| 前几轮慢后续快 | 缓存预热 | 同上日志 | 正常现象，无需处理 |

## AGENTS.md 处理

**何时需要移除：**
- 用户场景：微信聊天、日常问答、财务审计等非开发场景
- 文件存在且 >30KB：`ls -lh ~/.hermes/hermes-agent/AGENTS.md`

**操作：**
```bash
# 备份并重命名（避免被 prompt_builder 自动加载）
mv ~/.hermes/hermes-agent/AGENTS.md ~/.hermes/hermes-agent/AGENTS.dev.md

# 恢复时（如需开发 Hermes）：
mv ~/.hermes/hermes-agent/AGENTS.dev.md ~/.hermes/hermes-agent/AGENTS.md
```

**效果：** 每轮节省 ~17K token，延迟降低 30-50%

## 工具集精简

**检查当前工具集：**
```bash
hermes config get toolsets
```

**推荐最小集（微信聊天场景）：**
```yaml
toolsets:
  - hermes-cli
  - browser  # 如需网页操作保留
```

## 模型选择建议

| 场景 | 推荐模型 | 预期延迟 | 特点 |
|------|---------|---------|------|
| 微信日常问答 | agnes-3.0-flash | 5-10s | 速度快，适合聊天 |
| 复杂推理任务 | agnes-2.5-flash | 10-20s | 推理能力强 |
| 成本敏感场景 | sensenova-6.8-flash-lite | 3-8s | 性价比高 |
| 超长上下文 | deepseek-v4-flash | 5-15s | 128K 上下文 |

## 配置验证检查清单

完成优化后验证：

- [ ] `ls ~/.hermes/hermes-agent/AGENTS.md` → 不存在
- [ ] `hermes config get prompt_caching.strategy` → `system_tools_and_2`
- [ ] `hermes config get display.runtime_footer.enabled` → `true`
- [ ] `hermes config get platforms.weixin.channel_overrides` → 正确的模型
- [ ] 发消息后回复末尾显示 `model=... context_pct=...`

## 典型优化案例：15秒→2.6秒

来源：https://api.treerouter.ai/blog/hermes-agent-speed-optimization-guide

**优化前：**
- 模型：MiMo v2.5
- Prompt：180K token（含 17K AGENTS.md + 23K 工具 Schema）
- 延迟：13-15秒
- 缓存：95-99%

**优化措施：**
1. 移除 AGENTS.md（-17K token）
2. 禁用不用的工具集（-8K token）
3. 换 DeepSeek V4 Flash 模型
4. 设置 prompt_caching.strategy = system_tools_and_2

**优化后：**
- 延迟：2.6秒（5倍提升）
- 缓存：98%
- 新 token/轮：~1,926（↓66%）
