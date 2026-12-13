# SenseNova Provider API Quirks

**日期**: 2026-09-02
**Provider**: `sensenova-deepseek` / `sensenova-flash` (base_url: `https://token.sensenova.cn/v1`)

## 已知问题

### `sensenova-6.7-flash-lite` — models 列表中有但 chat completions 返回 404

**现象**:
```
GET /v1/models → 返回 sensenova-6.7-flash-lite ✅
POST /v1/chat/completions (model=sensenova-6.7-flash-lite) → 404 "model route not found" ❌
```

**根因**: 该模型仅在 `/models` 枚举中注册，未在 chat completions 路由注册。可能是 API 侧的临时 bug 或模型尚未完全上线。

**Fix**: 改用 `sensenova-6.8-flash-lite`（同一系列，功能相同，完全可用）。

## 可用模型清单

| 模型 ID | chat completions | 备注 |
|---------|-----------------|------|
| `sensenova-6.7-flash-lite` | ❌ 404 | API bug，勿用 |
| `sensenova-6.8-flash-lite` | ✅ | 推荐替代品 |
| `deepseek-v4-flash` | ✅ | 需 max_tokens ≥ 200，否则截断返回空内容 |
| `glm-5.2` | ✅ | 可能只返回 reasoning_content（reasoning-only 响应） |
| `deepseek-v4-pro` | ✅ | 付费模型 |
| `kimi-k3` | ⚠️ 偶发 429 | 速率限制较频繁 |
| `sensenova-u1-fast` | ❌ 404 | 图片生成模型，不支持 chat |
| `sensenova-u1.5-lite` | ❌ 404 | 图片生成模型，不支持 chat |

## 双 provider 说明

`sensenova-deepseek` 和 `sensenova-flash` 是两个独立的 provider 配置项：
- **不同 API key**（config.yaml 中分别配置）
- **同一 base_url**（`https://token.sensenova.cn/v1`）
- **相同模型列表**（`/models` 返回一致）

切换 provider 时需确保 API key 与 provider 名匹配，否则会 401 Forbidden。

## 诊断命令

```python
import yaml, json, urllib.request

with open('/Users/zhangqing/.hermes/config.yaml') as f:
    config = yaml.safe_load(f)

provider = 'sensenova-deepseek'
api_key = config['providers'][provider]['api_key']
base_url = config['providers'][provider]['base_url']

# 1. 验证 models 端点
req = urllib.request.Request(
    f'{base_url}/models',
    headers={'Authorization': f'Bearer {api_key}'}
)
with urllib.request.urlopen(req) as resp:
    models = [m['id'] for m in json.loads(resp.read())['data']]
    print(f'Models: {models}')

# 2. 测试 chat completions（目标模型）
for model in ['sensenova-6.8-flash-lite', 'deepseek-v4-flash']:
    payload = {'model': model, 'messages': [{'role': 'user', 'content': 'hi'}], 'max_tokens': 20}
    req2 = urllib.request.Request(
        f'{base_url}/chat/completions',
        data=json.dumps(payload).encode(),
        headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {api_key}'}
    )
    try:
        with urllib.request.urlopen(req2, timeout=15) as resp2:
            result = json.loads(resp2.read())
            content = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            print(f'{model}: OK -> {repr(content[:50])}')
    except urllib.error.HTTPError as e:
        print(f'{model}: {e.code} {e.read().decode()[:100]}')
```

## 相关记录

- 主模型当前已切换至 `sensenova-6.8-flash-lite` via `sensenova-deepseek` provider
- Memory entry 已更新此变更
