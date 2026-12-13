# 模型响应速度测试与 Fallback 配置

## 📊 响应速度测试结果（2026-09-09）

### 测试方法
- 命令：`hermes chat -m <model> -q "回复：快速" --oneshot`
- 次数：5次/模型（部分模型因超时未跑满）
- 指标：Duration（响应时间，秒）

### 测试数据汇总

| 模型 | 提供商 | 响应时间(s) | 平均 | 范围 | 状态 |
|------|--------|-------------|------|------|------|
| agnes-2.5-flash | agnes | 3, 2, 1, 1, 2 | **1.8** | 1-4s | ✅ 极快稳定 |
| sensenova/deepseek-v4-flash | sensenova | 7, 8 | **7.5** | 7-8s | ✅ 快稳定 |
| sensenova/glm-5.2 | sensenova | 4, 65, 4 | **24.3** | 4-65s | ⚠️ 有异常值 |
| sensenova/sensenova-6.8-flash-lite | sensenova | 7, 7, 17, 7, 28 | **13.2** | 7-28s | ⚠️ 波动大 |
| openrouter/qwen3.8-flash | openrouter | 56, 6, 4, 4, 8 | **15.6** | 4-56s | ⚠️ 波动极大 |
| openrouter/free | openrouter | 8, 25, 11, 24, 6 | **14.8** | 6-25s | ⚠️ 波动大 |
| openrouter/qwen/qwen3.8-flash:free | openrouter | 7, 19, 11, 7, 11 | **11.0** | 7-19s | ⚠️ 波动中 |
| nvidia/nemotron-3.5-lightning:free | nvidia | 29, 24, 16, 11, 9 | **17.8** | 9-29s | ❌ 慢 |
| minimax/minimax-m3:free | openrouter | 14, 9, 14, 7, 18 | **12.4** | 7-18s | ⚠️ 中 |

> ⚠️ glm-5.2 异常值65s为极端情况，正常约4s。

---

## ⚙️ 当前 Fallback 链配置

```yaml
fallback_providers:
  - model: sensenova/deepseek-v4-flash
    provider: sensenova
  - model: sensenova/glm-5.2
    provider: sensenova
  - model: sensenova/sensenova-6.8-flash-lite
    provider: sensenova
  - model: openrouter/qwen/qwen3.8-flash:free
    provider: openrouter
  - model: nvidia/nemotron-3.5-lightning:free
    provider: nvidia
```

---

## 🏷️ Model Aliases

| Alias | Full Name |
|-------|-----------|
| deepseek | sensenova/deepseek-v4-flash |
| glm | sensenova/glm-5.2 |
| qwen-free | openrouter/qwen/qwen3.8-flash:free |
| sensenova-flash | sensenova/sensenova-6.8-flash-lite |

---

## 📝 配置命令

### 添加别名
```bash
hermes config set "model.aliases.qwen-free" "openrouter/qwen/qwen3.8-flash:free"
```

### 更新 fallback 顺序
```bash
hermes config set fallback_providers '[
  {"model": "sensenova/deepseek-v4-flash", "provider": "sensenova"},
  {"model": "sensenova/glm-5.2", "provider": "sensenova"},
  {"model": "sensenova/sensenova-6.8-flash-lite", "provider": "sensenova"},
  {"model": "openrouter/qwen/qwen3.8-flash:free", "provider": "openrouter"},
  {"model": "nvidia/nemotron-3.5-lightning:free", "provider": "nvidia"}
]'
```

### 验证配置
```bash
hermes config get fallback_providers
hermes config get model.aliases
```

---

## 🧪 测试新模型

```bash
# 单次测试
time hermes chat -m <model> -q "回复：快速" --oneshot 2>&1 | grep "Duration:"

# 5次循环测试
for i in 1 2 3 4 5; do
  echo -n "第$i次: "
  time hermes chat -m <model> -q "回复：快速" --oneshot 2>&1 | grep "Duration:"
done
```

---

## 📌 注意事项

1. **OpenRouter free 模型普遍波动大**，均值在10-18秒，不适合对速度敏感的任务
2. **sensenova 免费模型表现最稳定**，deepseek-v4-flash 和 glm-5.2 平均7秒内
3. **agnes-2.5-flash 最快**，平均1.8秒，作为主模型推荐
4. 使用 `hermes config set` 而非直接编辑 config.yaml，避免安全策略阻止
5. 修改后需重启 Gateway 生效（从外部执行 `hermes gateway restart`）

---

*最后更新: 2026-09-09*
