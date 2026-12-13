# 智谱 (Zhipu) API 排查指南

## 端点信息

- **API 端点**: `https://open.bigmodel.cn/api/paas/v4/chat/completions`
- **模型列表**: `https://open.bigmodel.cn/api/paas/v4/models`
- **控制台**: https://open.bigmodel.cn

## 常见模型

| 模型 | 响应速度 | 特点 |
|------|---------|------|
| `glm-4.7-flash` | ~500-1500ms | 响应快，支持图像输入，适合高频调用 |
| `glm-4.7` | ~2000ms | 更智能，响应稍慢 |
| `glm-5` | ~1500ms | 最新旗舰 |
| `glm-4-flash` | ~800ms | 上一代 flash |

## 错误码解析

| HTTP 状态码 | 含义 | 应对策略 |
|------------|------|---------|
| **401** | 令牌已过期或验证不正确 | 检查 API Key 是否有效/过期，重新生成 |
| **403** | 权限不足 | 检查 Key 的权限配置 |
| **429** | 余额不足（非 rate limit） | 查看账户余额，充值或切换 provider |
| **5xx** | 服务端错误 | 等待重试或切换 provider |

## 401 错误排查流程

```
1. 登录控制台 https://open.bigmodel.cn
2. 检查 API Key 状态（是否有效/过期）
3. 查看账户余额/免费额度
4. 确认 Key 的权限配置
5. 重新生成 API Key
6. 更新 ~/.hermes/.env
```

## 测试命令

```bash
# 测试端点可达性
curl -s -o /dev/null -w "%{http_code}" https://open.bigmodel.cn/api/paas/v4/chat/completions

# 测试模型列表（需认证）
curl -H "Authorization: Bearer $ZHIPU_API_KEY" https://open.bigmodel.cn/api/paas/v4/models

# 测试对话
curl -X POST https://open.bigmodel.cn/api/paas/v4/chat/completions \
  -H "Authorization: Bearer $ZHIPU_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"glm-4.7-flash","messages":[{"role":"user","content":"你好"}]}'
```

## 费率参考

- glm-4.7-flash 输入: ~¥0.5 / 1M tokens
- 新用户免费额度: 赠送一定 tokens
- 详细定价: https://open.bigmodel.cn/pricing

## 2026-06-05 排查记录

**问题**: 两个 API Key 均返回 401 "令牌已过期或验证不正确"

**测试**:
- 端点可达性: ✅ 正常 (~290ms)
- 模型名: ✅ `glm-4.7-flash` 有效
- API Key 1: ❌ 401
- API Key 2: ❌ 401

**结论**: API Key 已失效，需要重新生成

**解决方案**:
1. 登录智谱控制台检查账户状态
2. 重新生成有效的 API Key
3. 更新 ~/.hermes/.env