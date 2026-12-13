# AgnesAI 免费模型配置与维护

> 2026-09-03 实测：AgnesAI 提供免费模型（agnes-2.5-flash 等），但 API key 可能过期或余额耗尽。

## 免费模型清单

| 模型 | 类型 | 特点 |
|------|------|------|
| `agnes-2.5-flash` | 主模型推荐 | 417ms 响应，中文友好，免费 |
| `agnes-2.5-pro` | 高质量备用 | 751ms，质量更高 |
| `agnes-2.0-flash` | 旧版 | 可用但非首选 |
| `agnes-3.0-flash` | 新一代 | 512K 上下文，但中国站偶发 503 |

## API 端点

```
https://api.agnes-ai.cn/v1/chat/completions    # 中国站
https://apihub.agnes-ai.com/v1/chat/completions # 国际站
https://api.agnes-ai.cn/v1/models
```

**关键区分**：中国站和国际站 API key **不通用**。中国站 key 访问国际站返回 401。

## Key 有效性检查

```python
import yaml, urllib.request, json

with open('/Users/zhangqing/.hermes/config.yaml') as f:
    c = yaml.safe_load(f)

key = c['providers']['agnes']['api_key']

# 1. 检查 key 是否有效
try:
    req = urllib.request.Request(
        'https://api.agnes-ai.cn/v1/models',
        headers={'Authorization': f'Bearer {key}'}
    )
    resp = urllib.request.urlopen(req, timeout=10)
    data = json.loads(resp.read().decode())
    print("✅ API key 有效")
    print("可用模型:", [m['id'] for m in data.get('data', [])])
except Exception as e:
    print(f"❌ API key 失效: {e}")
    # 常见错误：无效的令牌 / insufficient_user_quota

# 2. 测试实际调用
try:
    req2 = urllib.request.Request(
        'https://api.agnes-ai.cn/v1/chat/completions',
        data=json.dumps({
            'model': 'agnes-2.5-flash',
            'messages': [{'role': 'user', 'content': 'hi'}],
            'max_tokens': 5
        }).encode(),
        headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'},
        method='POST'
    )
    resp2 = urllib.request.urlopen(req2, timeout=15)
    data2 = json.loads(resp2.read().decode())
    print(f"✅ 调用成功: {data2.get('choices',[{}])[0].get('message',{}).get('content','')}")
except urllib.error.HTTPError as e:
    if e.code == 401 or '无效的令牌' in str(e):
        print("❌ Key 已过期，需重新获取")
    elif e.code == 402 or 'quota' in str(e).lower():
        print("❌ 余额不足，需充值")
    else:
        print(f"❌ HTTP {e.code}: {e.read().decode()[:200]}")
except Exception as e:
    print(f"⚠️ 连接超时/网络问题: {e}")
```

## 常见问题

### 1. 错误：无效的令牌 (request id: ...)
**原因**：API key 已失效或过期  
**解决**：登录 https://api.agnes-ai.cn 控制台重新生成 key

### 2. 错误：insufficient_user_quota / 预扣费额度不足
**原因**：账户余额耗尽  
**解决**：充值或切换到免费模型

### 3. 连接超时
**原因**：服务端偶发超时  
**解决**：增加 fallback 模型，或使用重试机制

### 4. 错误：No available channel for model (503)
**现象**：
```
Error code: 503 - {'error': {'code': 'model_not_found', 
'message': 'No available channel for model agnes/agnes-3.0-flash 
under group default (distributor)'}}
```

**原因**：
- 模型名称格式问题：Hermes 使用 `agnes/agnes-3.0-flash`（带 provider 前缀），但 API 只接受 `agnes-3.0-flash`
- 模型未正式发布或配额限制
- **中国站/国际站不通用**：同一 API key 不能跨站使用

**诊断步骤**：
1. 直接用 curl 测试：
   ```bash
   curl -X POST "https://api.agnes-ai.cn/v1/chat/completions" \
     -H "Authorization: Bearer $KEY" \
     -H "Content-Type: application/json" \
     -d '{"model":"agnes-3.0-flash","messages":[{"role":"user","content":"test"}],"max_tokens":10}'
   ```
2. 如果 curl 成功但 Hermes 失败 → provider 名称问题
3. 如果 curl 也失败 → 模型确实不可用

**解决方案**：
- **方案 A**：回退到稳定版本
  ```bash
  hermes config set model.default "agnes/agnes-2.5-flash"
  hermes config unset model.aliases.agnes-flash
  ```
- **方案 B**：切换到国际站（需重新注册获取 API key）
  ```bash
  hermes config set providers.agnes.base_url "https://apihub.agnes-ai.com/v1"
  hermes config set providers.agnes.api_key "新key"
  ```

**已知状态**（2026-09-09）：
- `agnes-2.5-flash`：✅ 稳定可用
- `agnes-3.0-flash`：⚠️ 中国站偶发 503，建议回退到 2.5-flash

## Fallback 链配置建议

当 AgnesAI 不稳定时，配置多层免费 fallback：

```yaml
model:
  default: agnes-2.5-flash
  provider: agnes
fallback_providers:
  - model: agnes-2.5-flash
    provider: agnes
  - model: sensenova/deepseek-v4-flash
    provider: sensenova
  - model: openrouter/free
    provider: openrouter
```

## 版本历史

| 日期 | 变更 |
|------|------|
| 2026-09-03 | 初始版本：AgnesAI 免费模型配置 + key 失效诊断 |
| 2026-09-09 | 新增 503 错误诊断 + 中国站/国际站不通用说明 |
