# 调试 Web 应用端到端数据流问题

> 来源：2026-07-23 sales-dashboard 看板图表空白故障排查

---

## 问题模式

前端图表显示空白/0，但数据库有数据。典型信号：
- KPI 全部为 0
- 筛选器下拉正常填充
- 图表标题/骨架渲染正常

## 诊断路径（按优先级）

### Step 1: 验证 API 端点（直连）

```bash
curl -s "http://127.0.0.1:8080/api/endpoint?password=***" | python -m json.tool
```

- 直连成功返回数据 → 问题在**前端请求**或**中间件（cpolar/隧道）**
- 直连返回 401 → 问题在**认证逻辑**
- 直连返回 500 → 问题在**服务端代码/数据库**

### Step 2: 检查前端发出的实际请求

前端 `fetchAPI` 改了认证方式（URL 参数 → Bearer 头）但没改请求路径拼接方式时，会导致：
- 日期等筛选参数拼在 path 里传给 `fetchAPI`
- `fetchAPI` 直接发请求，Authorization 头正确但 URL 路径被误改

**关键检查：** 加 `console.log('[fetchAPI]', path)` 确认前端实际发出什么 URL。

### Step 3: 服务日志看实际收到什么

服务端日志只记 `pathname`（不含 query string）时，看不到前端传了什么参数。**修复：**

```js
// 改前：看不到参数
console.log(`${method} ${pathname}`);
// 改后：看到完整 URL
console.log(`${method} ${req.url}`);
```

### Step 4: 验证 cpolar/隧道是否正常转发参数

```bash
curl -sI -H "Authorization: Bearer ***" \
  "https://xxx.r6.cpolar.cn/api/endpoint?date_from=2026-06-01"
```

---

## 本次故障根因

**前端 URL 查询参数 `password` 在某些场景（cpolar 隧道 + 浏览器安全策略）可能被截断或丢弃**，导致：
1. 前端 `fetchAPI` 用 URL 参数传密码 → 被截断
2. 服务端收到无密码请求 → 返回 401
3. 前端 catch 静默吞掉错误 → 图表全部为 0

**修复方案：**
- 前端：认证改为 HTTP `Authorization: Bearer ***` 请求头
- 服务端：同时支持 query 参数和 Bearer 头（向后兼容）

### 服务端兼容代码

```js
function getAuthPassword(req, parsed) {
  if (parsed?.query?.password) return parsed.query.password;
  const auth = req.headers['authorization'] || '';
  if (auth.startsWith('Bearer ')) return auth.slice(7);
  return '';
}
```

### 前端修复代码

```js
async function fetchAPI(path, signal) {
  const pwd = getPwd();
  const headers = {};
  if (pwd) headers['Authorization'] = 'Bearer ' + pwd;
  console.log('[fetchAPI]', path, 'pwd=', pwd ? '***' : '(empty)');
  const resp = await fetch(path, signal ? { signal, headers } : headers);
  if (!resp.ok) throw new Error('HTTP ' + resp.status);
  return resp.json();
}
```

---

## 关键教训

1. **URL 查询参数不是可靠的认证传输方式** — 浏览器安全策略、CDN/隧道中间件可能截断
2. **服务端日志要记完整 URL（req.url），不只是 pathname** — 否则看不到前端实际传了什么
3. **前端 fetch 失败不要静默吞掉** — 用 `console.log` 打印实际 URL，便于调试
4. **向后兼容** — 服务端同时支持两种认证方式，避免旧客户端出问题
