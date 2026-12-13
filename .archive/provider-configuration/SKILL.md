---
name: provider-configuration
description: "Manage AI model provider configurations: inspect active provider, test API connectivity, check rate limits and billing status, switch models. Use when investigating API failures, checking provider status, or comparing model availability. Triggers: 'provider', 'model config', 'API key', 'rate limit', 'switch model', 'check provider', 'can I use X model'."
version: 1.0.0
author: Hermes Agent (provider investigation patterns, 2026-06-04)
license: MIT
category: devops
tags: [provider, model, api-configuration, rate-limit, model-switching]
related_skills: [hermes-agent, effective-communication]
---

# Provider Configuration

> **v1.0.0 — 2026-06-04** 基于腾讯混元 provider 排查实践构建

---

## 🔴 检查点

| 检查点 | 触发条件 | 行动 |
|--------|---------|------|
| **CP-1** | 用户问"当前模型"或"能不能换模型" | `hermes config show \| grep -A4 "◆ Model"` 查看当前配置 |
| **CP-2** | API 调用异常 | 区分是 provider 端故障还是本配置问题，先直接测 API |
| **CP-3** | 新增或修改 provider | 更新 fallback_providers 链 |
| **CP-4** | 需要切换模型 | 用 `hermes config set model.provider` + `hermes config set model.default` 原子操作 |
| **STOP** | API Key 泄露风险 | 不要在回复中暴露完整 key，只显示前缀+后缀 |

---

## 一、查看当前配置

### CLI 方式
```bash
hermes config show
```
输出中搜索 `◆ Model` 段，显示当前 provider、model、base_url、api_mode。

### 读取 config.yaml
```bash
cat ~/.hermes/config.yaml
```
或直接在 Python 里用 yaml 解析：
```python
import yaml
with open('~/.hermes/config.yaml') as f:
    cfg = yaml.safe_load(f)
```

### 关键字段
```
model:
  default: <model_name>       # 发到 API 的 model 字段
  provider: <provider_key>    # 对应 providers 段下的 key
  base_url: <endpoint_url>    # API 基础地址
  api_mode: chat_completions  # 请求模式
```

---

## 二、测试 Provider 连通性

### 直接调用 API（不依赖 Hermes 路由）

```python
import json, urllib.request, yaml

with open('~/.hermes/config.yaml') as f:
    cfg = yaml.safe_load(f)

provider_key = cfg['model']['provider']
model_name = cfg['model']['default']
provider = cfg['providers'][provider_key]

url = f"{provider['base_url']}/chat/completions"
payload = json.dumps({
    "model": model_name,
    "messages": [{"role": "user", "content": "Hello"}],
    "max_tokens": 10
}).encode()

req = urllib.request.Request(url, data=payload, headers={
    "Authorization": f"Bearer {provider['api_key']}",
    "Content-Type": "application/json"
})

try:
    resp = urllib.request.urlopen(req, timeout=15)
    body = json.loads(resp.read())
    print(f"OK | latency={elapsed}ms | model={body.get('model')}")
except urllib.error.HTTPError as e:
    print(f"HTTP {e.code}: {e.read().decode()[:200]}")
```

### 测试指标
| 指标 | 含义 |
|------|------|
| 200 + 响应内容 | 正常 |
| 401/403 | API Key 无效或权限不足 |
| 404 | 端点路径或模型名错误 |
| 429 | Rate limit 已达 / 余额不足 |
| 超时 | 网络问题或端点不可达 |

---

## 三、各 Provider 已知问题与限制

### 腾讯混元 (hunyuan)

| 项目 | 详情 |
|------|------|
| **API 端点** | `https://api.hunyuan.tencent.com/v1/chat/completions` |
| **模型名** | 裸 `hunyuan` = 最新稳定版（无后缀）。可用子型号：`hunyuan-turbos`, `hunyuan-t1`, `tencent-hy-2.0-think` 等 |
| **直接调用 404 问题** | 配置的端点直接调可能返回 404（stgw 层），但通过 Hermes 网关路由后可正常工作。不要因直接测试失败就判定整个 provider 不可用 |
| **默认并发** | **5个并发**（主线+子账号共享），可增购 800元/并发/月 |
| **免费额度** | 首次开通赠送 **100万 tokens**，有效期 1 年，全模型共享 |
| **Hunyuan-lite 免费** | lite 版本完全免费，无额度限制 |
| **计费陷阱** | 免费额度用完后**不会自动转入后付费**，需手动在[控制台](https://console.cloud.tencent.com/hunyuan) → 设置 → 后付费设置 开通 |
| **反馈 404/403 的原因** | 通常不是端点不存在，而是免费额度用尽 + 后付费未开启，API 拒接请求 |

### 智谱 (zhipu)

| 项目 | 详情 |
|------|------|
| **端点** | `https://open.bigmodel.cn/api/paas/v4` |
| **常见模型** | `glm-4.7-flash`, `glm-5` |
| **429 问题** | 余额不足时返回 429，非 rate limit |
| **视觉支持** | glm-4.7-flash 支持图像输入 |
| **401 问题** | "令牌已过期或验证不正确" - Key 已失效，需重新生成 |

**参考**: `references/zhipu-troubleshooting.md` - 完整排查指南
**外部工具共享**: `references/provider-sharing-with-external-tools.md` - 将 Hermes provider 配置共享给 SkillClaw 等外部工具
**Cron 投递**: `references/cron-send_message-fix.md` - Cron 任务 send_message 不可用修复指南（2026-06-08）
| **响应速度** | ~290ms 端点响应（认证前），~500-1500ms 首 Token |
| **费率** | ~¥0.5 / 1M tokens (输入) |
| **官网** | https://open.bigmodel.cn |

#### Zhipu 401 错误排查

**常见错误**:
```json
{"error":{"code":"401","message":"令牌已过期或验证不正确"}}
```

**排查步骤**:
1. 登录 https://open.bigmodel.cn 检查 API Key 状态
2. 查看账户余额/免费额度是否用尽
3. 确认 Key 权限包含对话 API
4. 重新生成 API Key 并更新配置

**配置方法**:
```bash
# 编辑 ~/.hermes/.env
echo "ZHIPU_API_KEY=your_key" >> ~/.hermes/.env

# 或设置环境变量
export ZHIPU_API_KEY=your_key
```

### 讯飞 (iflytek)

| 项目 | 详情 |
|------|------|
| **端点** | `https://spark-api.xf-yun.com/v3` |
| **Auth** | 使用 api_key + api_secret（非 Bearer token） |
| **403 问题** | 权限配置不当时返回 403 |

### sensenova (商汤)

| 项目 | 详情 |
|------|------|
| **sensenova-flash** | 响应快（~500ms），支持视觉，**推荐作为主模型** |
| **sensenova-deepseek** | `deepseek-v4-flash`，不支持视觉，延迟~1.5s |
| **API 端点** | `https://token.sensenova.cn/v1` |

### 其他

| Provider | 注意 |
|----------|------|
| openrouter | 模型列表动态，需 `hermes model --refresh` 刷新 |
| nvidia | 通过 OpenRouter 路由的免费模型 |

---

## 四、Fallback 链

当主模型不可用时，按以下顺序自动回退：

```
1. hunyuan → hunyuan           (主)
2. zhipu → glm-4.7-flash
3. iflytek → spark-lite
4. sensenova-deepseek → deepseek-v4-flash
5. nvidia → minimaxai/minimax-m2.7
6. openrouter → nvidia/nemotron-3-super-120b-a12b:free
```

在 config.yaml 的 `fallback_providers` 段配置。

---

## 五、切换 Provider 命令

```bash
# 查看当前
hermes config show | grep -A4 "◆ Model"

# 切换 provider + model（原子操作）
hermes config set model.provider <provider_key>
hermes config set model.default <model_name>

# 验证
hermes config show
```

Provider key 映射（来自 config.yaml providers 段）：`hunyuan`, `zhipu`, `iflytek`, `sensenova-flash`, `sensenova-deepseek`, `openrouter`, `nvidia`

---

## 六、🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **直接调 API 返回 404** | HTTP 404，body 显示 stgw | 模型可能仍通过 Hermes 网关正常工作，用 `hermes config show` 确认配置 |
| **免费额度耗尽** | API 返回计费异常 / 调用失败 | 1. 开通后付费 2. 购买资源包 3. 切到 hunyuan-lite（免费） |
| **余额不足** | 429 Too Many Requests | 充值或切换 provider |
| **API Key 无效** | 401/403 | 检查 .env / config.yaml 中 key 是否正确，Zhipu 返回 401 "令牌已过期或验证不正确" 时重新生成 Key |
| **Provider 不可用** | 超时或 5xx | fallback 链自动生效，也可手动切到其他 provider |
| **模型名不存在** | 404 且错误信息包含 model name | 查看官方文档确认可用模型名 |
| **fallback 链全挂** | 所有 provider 都失败 | 检查网络 + API Key 是否有效 |

---

## 七、🚫 反例与黑名单

| 行为 | 问题 | 正确做法 |
|------|------|---------|
| API 返回 404 就断定 provider 不可用 | 可能只是端点路径问题或 billing 问题 | 检查 fallback 链，用 Hermes 网关验证 |
| 回复中暴露完整 API Key | 安全风险 | 只显示 `sk-xxx...yyy` 格式 |
| 直接测试失败就放弃 | 忽略 Hermes 网关路由机制 | 区分"provider 不可用"和"配置问题" |
| 忘记 fallback 链的存在 | 主模型失败时以为对话挂了 | fallback 链自动处理，检查实际响应模型 |
| 逐字段手动切换模型 | 容易漏掉 provider/base_url | 用 `hermes config set` 原子操作 |

---

## 八、验证清单

- [ ] 用户问模型时：用 `hermes config show` 而非猜测
- [ ] provider 异常时：区分 API 返回错误还是配置错误
- [ ] 切换模型时：同时设 model.provider + model.default
- [ ] 显示 key 时：截断为前缀+后缀格式
- [ ] 报告 provider 问题时：包含实际 HTTP 状态码和返回内容片段
- [ ] 账单相关：说明免费额度到期不自动转付费的陷阱

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.1 | 2026-06-08 | 更新 Cron 投递参考：指向 cron-send_message-fix.md（含 Windows 日志锁定诊断） |
| 1.0.0 | 2026-06-04 | 初版：provider 检查方法、Hunyuan 调用限制与计费陷阱、各 provider 已知问题、fallback 链 |
| 1.0.0 | 2026-06-04 | 初版：provider 检查方法、Hunyuan 调用限制与计费陷阱、各 provider 已知问题、fallback 链 |