# AGNES API Key 位置诊断

> 2026-09-05 实测：AGNES provider 的 api_key 在 config.yaml 中，不在 ~/.env。

## 关键认知

| 位置 | 是否存 API key | 说明 |
|------|---------------|------|
| `~/.hermes/config.yaml` → `providers.agnes.api_key` | ✅ 是 | Hermes 读取此位置 |
| `~/.hermes/.env` | ❌ 否 | 用于系统环境变量（WEIXIN_TOKEN 等），不用来存 provider key |

## 诊断流程

当用户问"API key 是否正确"或出现认证失败时：

```bash
# 1. 检查 config.yaml 中的 provider 配置
python3 -c "
import yaml
c = yaml.safe_load(open('/Users/zhangqing/.hermes/config.yaml'))
p = c.get('providers', {})
for name, v in p.items():
    key = v.get('api_key', '')
    print(f'{name}: len={len(key)}, starts_with={key[:8] if key else \"(empty)\"}')

# 2. 确认主模型使用的 provider
model_cfg = c.get('model', {})
print(f'model.default: {model_cfg.get(\"default\")}')
print(f'model.provider: {model_cfg.get(\"provider\")}')

# 3. 验证 key 是否有效（可选）
import urllib.request, json
prov_name = model_cfg.get('provider')
key = p[prov_name]['api_key']
base_url = p[prov_name]['base_url']
try:
    req = urllib.request.Request(
        f'{base_url}/models',
        headers={'Authorization': f'Bearer {key}'}
    )
    resp = urllib.request.urlopen(req, timeout=5)
    data = json.loads(resp.read())
    print(f'✅ API 可达，模型数: {len(data.get(\"data\", []))}')
except Exception as e:
    print(f'⚠️ API 测试失败: {e}')
"
```

## 常见误判

| 误判 | 原因 | 正确做法 |
|------|------|---------|
| "~/.env 没有 AGNES_API_KEY" | 以为 provider key 应存在 ~/.env | provider key 在 config.yaml 的 providers 段 |
| "api_key 是空的" | 看了 ~/.env 没看到 | 改看 config.yaml providers 段 |
| curl 返回"无效令牌" | 手动复制 key 有误，或 key 已过期 | 用 Python 精确读取+测试，不要手敲 key |

## Gateway 日志确认

实际 API 调用在 gateway 日志中可验证：

```bash
# 查看最近 API 调用是否成功
grep 'API call' ~/.hermes/logs/agent.log | tail -5
# 正常输出：API call #N: model=agnes-2.5-flash provider=custom ...

# 查看响应时间
grep 'response ready' ~/.hermes/logs/gateway.log | tail -3
# 正常：time=X.Xs api_calls=N response=Y chars
```

如果日志显示 API call 成功（有 latency 和 response），则 key 配置正确。

## 版本历史

| 日期 | 变更 |
|------|------|
| 2026-09-05 | 初始版本：记录 AGNES key 位置诊断模式 |
