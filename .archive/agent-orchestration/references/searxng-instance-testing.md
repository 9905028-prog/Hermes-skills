# SearXNG 公共实例可达性测试（2026-06-10）

## 测试背景

安装 `searxng-search` 技能后，测试了多个公共 SearXNG 实例的可达性。

## 测试结果

### 第一轮测试（10 个实例）

| 实例 | 结果 | HTTP 状态 |
|------|------|-----------|
| `https://searx.tiekoetter.com` | ❌ 失败 | 000 |
| `https://search.bus-hit.me` | ❌ 失败 | 000 |
| `https://searxng.site` | ❌ 失败 | 000 |
| `https://searx.work` | ❌ 失败 | 000 |
| `https://search.sapti.me` | ❌ 失败 | 000 |
| `https://searx.be` | ❌ 失败 | 000 |
| `https://searx.si` | ❌ 失败 | 000 |
| `https://searx.funami.tech` | ❌ 失败 | 000 |
| `https://searx.zapashcanon.fr` | ❌ 失败 | 000 |
| `https://search.mdosch.de` | ❌ 失败 | 000 |
| `https://searxng.privacydev.net` | ❌ 失败 | 000 |
| `https://searx.datura.network` | ❌ 失败 | 000 |
| `https://search.ononoki.org` | ❌ 失败 | 000 |
| `https://searxng.easter-eggs.org` | ❌ 失败 | 000 |

### 网络连通性验证

```bash
curl -s --max-time 5 -o /dev/null -w "%{http_code}" "https://searxng.org"
# 返回 200，说明网络本身通畅，问题在实例可达性
```

## 根因分析

1. **地理位置限制**：大多数公共 SearXNG 实例部署在海外，国内访问受限
2. **GFW 干扰**：部分 SearXNG 域名被干扰或阻断
3. **实例不稳定**：公共实例可能随时下线或更换域名

## 解决方案

### 方案一：自托管（推荐）

```bash
docker run -d -p 8888:8080 \
  -v $(pwd)/searxng:/etc/searxng \
  searxng/searxng:latest
```

设置环境变量：
```bash
hermes config set SEARXNG_URL http://localhost:8888
```

**优点**：
- 完全不受网络限制
- 可自定义搜索引擎和配置
- 无 rate limit 限制

### 方案二：使用国内可访问的代理/镜像

如果用户有代理工具，可通过代理访问公共实例：
```bash
export SEARXNG_URL=https://searx.funami.tech
# 配合代理工具使用
```

### 方案三：使用其他搜索工具

- `web_search`（Tavily）— 当前默认工作正常
- `duckduckgo-search` — 可考虑安装作为备选

## 参考

- SearXNG 官方实例列表：https://searx.space
- SearXNG 文档：https://docs.searxng.org/
- 技能安装：`hermes skills install official/research/searxng-search`
