# SearXNG 公共实例测试结果 (2026-06-10)

## 测试环境
- 网络位置：中国
- 测试时间：2026-06-10 16:37
- 测试方法：`curl -s --max-time 5 -o /dev/null -w "%{http_code}" "${url}/search?q=test&format=json&limit=1"`

## 测试结果

| 实例 URL | HTTP 状态 | 说明 |
|---------|----------|------|
| `https://searx.tiekoetter.com` | 000 | ❌ 连接失败 |
| `https://search.bus-hit.me` | 000 | ❌ 连接失败 |
| `https://searxng.site` | 000 | ❌ 连接失败 |
| `https://searx.work` | 000 | ❌ 连接失败 |
| `https://search.sapti.me` | 000 | ❌ 连接失败 |
| `https://searx.be` | 000 | ❌ 连接失败 |
| `https://searx.si` | 000 | ❌ 连接失败 |
| `https://searx.funami.tech` | 000 | ❌ 连接失败 |
| `https://searx.zapashcanon.fr` | 000 | ❌ 连接失败 |
| `https://search.mdosch.de` | 000 | ❌ 连接失败 |
| `https://searxng.privacydev.net` | 000 | ❌ 连接失败 |
| `https://searx.datura.network` | 000 | ❌ 连接失败 |
| `https://search.ononoki.org` | 000 | ❌ 连接失败 |
| `https://searxng.easter-eggs.org` | 000 | ❌ 连接失败 |

## 结论

**所有测试的公共 SearXNG 实例均不可达**（HTTP 000 = 连接失败）。

原因：大多数公共 SearXNG 实例部署在海外，从中国大陆访问受限。

## 建议

1. **自托管** — 使用 Docker 部署本地实例（最可靠）
2. **寻找国内镜像** — 搜索是否有国内部署的 SearXNG 实例
3. **使用代理** — 如果网络环境允许，通过代理访问海外实例

## 参考资源

- 公共实例列表：https://searx.space/
- 自托管文档：https://docs.searxng.org/admin/installation.html