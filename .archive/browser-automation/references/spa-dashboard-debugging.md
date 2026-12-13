# SPA Dashboard Debugging — 前端图表空白/筛选不生效

> 来源：2026-07-23 sales-dashboard 项目排障

---

## 典型症状

- 用户说"图表空白"或"时间筛选后数据无变化"
- API 直连 curl 验证数据正常（返回完整 JSON）
- 前端 HTML/JS 渲染正常，但渲染结果为空或全量数据

## 根因诊断清单

### 1. 认证方式不匹配（最常见）

```
前端：URL 查询参数传密码 → /api/stats?password=***
cpolar 隧道：可能丢弃 URL 参数 → 请求实际不带密码
服务端：收到无密码请求 → 401 → 前端拿空数据 → 图表空白
```

**修复**：改为 HTTP Authorization 头
```javascript
headers['Authorization'] = 'Bearer ' + pwd;
```
服务端同时接受查询参数和 Bearer 头。

### 2. 服务端日志不够精细

仅记录 `pathname` 看不到查询参数，无法诊断前端传了什么：
```javascript
// ❌ 不够
console.log(`${method} ${pathname}`);
// ✅ 完整
console.log(`${method} ${req.url}`);
```

### 3. SPA 并发请求缓存污染（2026-07-23 根因）

```javascript
// onFilterChange 同时触发两个异步请求
onFilterChange = debounce(() => { loadStats(); refreshFilterOptions(); }, 350);
```

`loadStats()` 传日期 → `refreshFilterOptions()` 不传日期 → 后者响应先到，
用空日期的响应覆盖了同一个 cacheKey → 图表渲染全量数据。

**修复**：将 `refreshFilterOptions` 与 `loadStats` 串行化（loadStats 完成后才刷新选项），
或让 `refreshFilterOptions` 的 cacheKey 包含完整筛选参数。

### 4. Node 多进程残留

旧版 server.js 在另一个端口监听，杀掉后启动新版。需先 `netstat -ano | findstr :8080`
确认端口是否被旧进程占用，用 `taskkill /F /PID <pid>` 清理。

## 模拟操作获取日志方法（浏览器 CDP 不可用时）

```bash
# Step 1: 模拟 loadFilters 获取日期范围
curl -sH "Authorization: Bearer *** <cpolar_url>/api/dashboard/filters

# Step 2: 模拟 boot() 全量请求（无筛选）
curl -sH "Authorization: Bearer *** <cpolar_url>/api/dashboard/stats

# Step 3: 模拟用户改日期
curl -sH "Authorization: Bearer *** <cpolar_url>/api/dashboard/stats?date_from=2026-06-01&date_to=2026-06-30

# Step 4: 模拟清除筛选
curl -sH "Authorization: Bearer *** <cpolar_url>/api/dashboard/stats

# 观察服务端日志（改 console.log 打印 req.url）
tail -20 server.log
```

## 快速验证命令

```bash
# 检查端口占用
netstat -ano | findstr ":8080"

# 检查服务端日志是否显示完整 URL
grep "date_from" server.log

# 验证认证头
curl -sH "Authorization: Bearer *** <url>/api/dashboard/stats | python -c "import sys,json; print(json.load(sys.stdin).get('kpi',{}).get('order_count'))"
```

## 关键观察信号

| 信号 | 含义 |
|------|------|
| 全量 KPI 正确，筛选后还是全量 | 前端传了全量请求（日期被缓存覆盖） |
| 筛选后 KPI 数值变化，但图表显示旧数据 | 并发缓存污染 |
| 图表完全空白，KPI 为 0 | 401 或前端 JS 报错 |
| curl 直连正常，浏览器不正常 | 认证方式或浏览器缓存问题 |
