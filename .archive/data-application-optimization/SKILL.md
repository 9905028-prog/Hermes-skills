---
name: data-application-optimization
description: >
  数据驱动型应用的端到端优化流程：SQLite 数据库设计、SQL 查询优化、
  ETL 管道维护、schema-ETL 字段对齐、前端/后端性能调优。适用于
  Node.js+SQLite、Python+pandas ETL 类项目。
version: 1.1.0
author: Hermes Agent (derived from 2026-07-23 sales-dashboard optimization session)
license: MIT
category: software-development
tags: [sqlite, optimization, etl, schema, data-pipeline, aggregation, indexing, performance]
---

# Data Application Optimization

> 覆盖数据驱动型应用（SQLite 数据库 + 后端 API + 前端看板 + ETL 管道）的端到端优化工作流。
> 典型场景：销售看板、数据仓库、内部报表系统。

## 触发条件

- 用户要求优化数据库查询性能 / 数据库设计
- 用户要求修改 schema.sql 后 ETL 报错（字段不匹配）
- 用户要求 ETL 管道性能优化或增量改造
- 用户要求给现有数据项目加缓存、索引、预聚合
- 用户要求后端 API（Node.js）查询优化
- 用户要求对数据分析型前端（ECharts 等）做加载优化

## 标准工作流程

### 1. 现状摸底

```bash
# 数据库基本情况
python3 -c "import sqlite3; c=sqlite3.connect('db.db'); print([(r[0],r[1]) for r in c.execute('SELECT name, type FROM sqlite_master')])"
# 各表行数
python3 -c "import sqlite3; c=sqlite3.connect('db.db'); print([(r[0],) for r in c.execute('SELECT name FROM sqlite_master WHERE type=\"table\"')])"

# 现有索引
sqlite3 db.db ".schema" | grep -i index

# 现有索引（Python）
python3 -c "import sqlite3; c=sqlite3.connect('db.db'); print(c.execute('SELECT name, sql FROM sqlite_master WHERE type=\"index\"').fetchall())"

# 大表执行计划（最慢查询的 WHERE/GROUP BY 列）
python3 -c "import sqlite3; c=sqlite3.connect('db.db'); print(c.execute('EXPLAIN QUERY PLAN SELECT * FROM fact_sales WHERE order_date >= \"2024-01-01\"').fetchall())"

# 后端代码扫描（看 /stats API 执行了多少次 SQL）
grep -n "prepare|exec|\.all(|\.get(" server.js | head -50
```

### 2. 瓶颈识别

| 检查点 | 信号 | 行动 |
|--------|------|------|
| 查询慢 | API 响应 >500ms | 先看数据库查询耗时（`EXPLAIN QUERY PLAN`），再看后端代码 |
| 多次扫描 | server.js 中同一表出现 3+ 次 `SELECT` | 考虑 CTE 合并或预聚合 |
| 全表扫描 | 慢查询无索引，`EXPLAIN` 显示 `SCAN TABLE` | 加索引 |
| ETL 超时 | `etl.py` 中某张聚合表生成 >5 分钟 | 检查是否有相关子查询 |
| 前端慢 | 页面加载 >3s | 检查静态资源缓存头 + ECharts setOption |

### 3. 数据库优化三件套（按 ROI 排序）

**P0 — 预聚合表**（收益最大，从秒级降到毫秒级）

```sql
-- 全量汇总 + 明细分组：用 NULL 行做全量汇总
CREATE TABLE agg_daily_sales (
    order_date    TEXT NOT NULL,
    store_id      INTEGER,          -- NULL = 全量汇总
    store_type    TEXT,
    category_l1   TEXT,
    order_count   INTEGER,
    qty_sold      INTEGER,
    total_sales   REAL,
    total_profit  REAL,
    PRIMARY KEY (order_date, store_id, store_type, category_l1)
);
```

**P1 — 缓存**（收益大，实现简单）

```javascript
// LRU 淘汰，不要用"超限全清"
const cache = new Map();
function get(key) {
  const h = cache.get(key);
  if (!h) return null;
  // 命中：移到 Map 末尾（LRU）
  cache.delete(key); cache.set(key, h);
  return h.data;
}
function set(key, data) {
  cache.set(key, { ts: Date.now(), data });
  while (cache.size > CAPACITY) cache.delete(cache.keys().next().value);
}
```

**P2 — 索引**（收益中等，覆盖索引效果最好）

```sql
-- 复合索引：WHERE + GROUP BY 联合使用
CREATE INDEX IF NOT EXISTS idx_sales_covering
  ON fact_sales(store_id, order_date, deal_amount, quantity, profit)
  WHERE store_type <> '仓库';  -- 部分索引，更小
```

### 4. 代码优化

#### 4.1 后端查询优化（server.js）

- `/stats` 类 API：一次请求 8+ 次 SQL → 合并为 1-3 次
- 用 `conn.prepare(sql).all(...params)` 而非 `conn.exec(sql)`（带参数绑定）
- `whereAgg` 参数化：区分**全量汇总查询**（要求 `store_id IS NULL`）和**明细查询**（要求 `store_id = ?`）
- **关键教训**：同一个 WHERE 条件字符串不能同时用于两个不同语义的表，会查出错误数据

#### 4.2 ETL 优化（etl.py）

- `executemany(sql, [])` ⚠️ **陷阱**：传入空列表时**什么都不执行**
  - 正确做法：用 `execute(sql)`（无参数）或 `executemany(sql, [()])`
- 相关子查询超时：`SELECT ... (SELECT COUNT(*) FROM big_table WHERE ...) GROUP BY` 每行都扫一遍
  - 正确做法：`CREATE TEMP TABLE` 一次性算好，再 `LEFT JOIN`

```python
# ❌ 超时写法（逐行相关子查询）
conn.executemany("""
  INSERT INTO agg (date, store, member_orders)
  SELECT s.date, s.store,
    (SELECT COUNT(*) FROM fact_payment p WHERE p.order_id IN (SELECT order_id FROM fact_sales s2 WHERE s2.date=s.date AND s2.store=s.store))
  FROM fact_sales s GROUP BY s.date, s.store
""", [])

# ✅ 正确写法（TEMP TABLE 一次性算好）
conn.execute("""
  CREATE TEMP TABLE _mem AS
  SELECT s.date, s.store, COUNT(*) AS member_orders
  FROM fact_sales s JOIN fact_payment p ON s.order_id=p.order_id
  GROUP BY s.date, s.store
""")
conn.executemany("""
  INSERT INTO agg (date, store, member_orders)
  SELECT s.date, s.store, COALESCE(m.member_orders, 0)
  FROM fact_sales s LEFT JOIN _mem m ON s.date=m.date AND s.store=m.store
  GROUP BY s.date, s.store
""", [])
conn.execute("DROP TABLE IF EXISTS _mem")
```

### 5. 前端优化

- 静态资源缓存头：CSS/JS `max-age=3600`，图片/字体 `max-age=86400`，HTML `no-cache`
- ECharts `setOption`：首次 `notMerge: true`，后续 `notMerge: false`（增量更新，不重建）
- 懒加载：图表首次渲染时 `echarts.init()`，后续只 `setOption`

### 5.1 前端筛选/过滤 bug 排查

> 症状：筛选时正常返回数据，但取消筛选/清空筛选按钮不工作，或筛选面板不弹出。

**排查流程（不要先动后端代码）**：

1. 先确认后端 API 是否正常（`curl "URL?region=..."` 返回 200 且数据正确）
2. 如果后端正常 → 问题 100% 在前端 JS
3. 找前端的筛选管理函数：搜索 `resetFilter` / `clearFilter` / `removeFilter` / `toggleFilter` / `renderFilters`
4. 常见 bug 类型：
   - **状态不同步**：JS `currentFilters` 对象和 URL query string 各改各的，清除时只清一个
   - **筛选面板关闭时机不对**：清筛选后没触发重新渲染筛选面板
   - **DOM 选择器错**：按钮绑定到了不存在的 element，onclick 静默失败
   - **URL 参数未清空**：`window.location.search` 没有更新，刷新页面又回到旧筛选
5. 验证方式：打开浏览器 DevTools → Console，手动调用筛选 JS 函数看报错；Network 面板确认 API 请求 URL 参数变化

**关键原则**：前后端分离排查。先用 curl 验证 API，再查前端。如果 curl 正常但 UI 不正常，后端不用碰。

### 5.2 前端登录后数据空白排查

> 症状：用户输入密码登录成功，页面切换到了看板视图，但所有图表空白。curl API 直连确认数据正常返回。

**根因模式**：前端通过 `sessionStorage` 保存密码，`fetchAPI()` 从 `sessionStorage` 读取并拼接到 URL 上。如果 `sessionStorage` 为空，请求不带密码 → 后端返回 401 → 前端 `catch` 静默吞掉 → 所有图表无数据。

**排查流程**：

1. **先验证后端 API 正常**（curl 带密码）：
   ```bash
   curl "https://cpolar-url/api/dashboard/stats?password=PASS" | head -c 200
   ```
   如果 200 且有数据 → 问题在前端

2. **检查前端 fetchAPI 实现**：
   ```javascript
   function fetchAPI(path) {
     return fetch(path + '?password=' + getPwd());
   }
   function getPwd() { return sessionStorage.getItem('mbx_pwd') || ''; }
   ```
   确认 `getPwd()` 返回的是密码还是空字符串

3. **检查登录成功后的 sessionStorage 写入**：
   ```javascript
   sessionStorage.setItem('mbx_pwd', password);
   ```
   确认这个代码在 `data.success` 回调中确实执行了

4. **常见原因（按可能性排序）**：
   - 浏览器缓存了旧版 HTML（不含密码保存逻辑）→ 强制刷新（Ctrl+F5）
   - 浏览器隐私模式/第三方 Cookie 被禁用 → sessionStorage 写入失败
   - 用户没真正完成登录步骤 → 只输入密码但没点登录按钮
   - 登录成功后立即跳转，sessionStorage 写入和 fetch 并发竞争

5. **验证**：浏览器 DevTools → Console → `sessionStorage.getItem('mbx_pwd')`，看是否等于密码值

**关键原则**：用户说"空白页"时，不要先怀疑后端或数据库。先 curl 验证 API，再查前端。

### 6. DuckDB 迁移与优化

当项目从 SQLite 迁移到 DuckDB 时，优化策略需要调整：

**6.1 架构差异**

| 维度 | SQLite | DuckDB |
|------|--------|--------|
| 存储 | 行存 | 列存（向量化） |
| 索引 | 关键（B-tree） | 收益低（列存自动压缩） |
| 预聚合 | 必要（行存慢） | 可选（列存快，<200ms） |
| 并发写 | 单写者 | 单写者 |
| 文件大小 | 较大（6.5GB/3M行） | 较小（187MB/3M行） |

**6.2 预聚合表精简**

DuckDB 列存下，保留 3-5 张最常用的聚合表即可，其余直接查事实表：

```sql
-- 保留：日级聚合、门店日级、订单聚合、库存聚合、时段
-- 移除：品类排行、支付方式汇总、库存汇总快照（可直接查事实表）
```

**6.3 版本化文件 + 指针切换**

```javascript
// database.current 指向最新版本文件
// ETL 每次创建新版本，更新指针，看板自动切换
function resolveDBPath() {
  const p = fs.readFileSync('dashboard.current', 'utf-8').trim();
  if (p && fs.existsSync(p)) return p;
  return null;
}
```

**6.4 看门狗 + 日志轮转**

```javascript
const MAX_LOG_SIZE = 5 * 1024 * 1024;  // 5MB 轮转
const MAX_LOG_FILES = 5;               // 保留最近 5 个
const MAX_DB_VERSIONS = 3;             // 保留最近 3 个版本

// 日志轮转 + 版本清理，每小时执行
setInterval(cleanupOldVersions, 3600000);
```

---

## 7. 验证

```bash
# 1. ETL 完整运行
PYTHONPATH="" python3 etl.py

# 2. 启动后端
node server.js

# 3. 测试 API（注意 URL 中文字符必须 URL-encode）
curl -s "http://127.0.0.1:8080/api/dashboard/stats?password=PASS" | head -c 200

# 4. 性能基准（测 3 次取最小）
for i in 1 2 3; do curl -s "URL" -o /dev/null -w "%{time_total}s\n"; done
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **executemany 空参数静默无动作** | ETL 跑完后某表行数为 0 | 改成 `execute(sql)` 或 `executemany(sql, [()])` |
| **schema 字段与 INSERT 不匹配** | `OperationalError: table X has no column named Y` | 读 etl.py 的 INSERT 列名列表，对比 schema.sql 的 CREATE 列名；缺什么补什么 |
| **INSERT 列数与 VALUES 占位符（?）不一致** | `sqlite3.OperationalError: N parameters to bind` | 数 SQL 声明的列数和 VALUES 中 `?` 的数量，必须一致 |
| **相关子查询导致 ETL 超时** | 某张聚合表生成 >5 分钟，其他表正常 | 检查 SQL 中是否有 `(SELECT ... FROM ...)` 在 SELECT 列中的子查询；改成 TEMP TABLE + JOIN |
| **VACUUM 后表仍大** | 删除数据后文件大小不变 | SQLite VACUUM 只在无 WAL 时缩文件；WAL 模式用 `PRAGMA compact` 或转 file format |
| **schema.sql 含 PRAGMA 导致 FOREIGN KEY 报错** | `executescript` 报错 "FOREIGN KEY constraint failed" | schema.sql 不写 `PRAGMA foreign_keys`，由调用方（etl.py）运行前设置 |
| **curl 返回 400 但 body 为空** | 中文参数未 URL-encode，或 request 被 Node 自身拒绝 | 用 `--data-urlencode` 或 `%XX` 编码 |
| **V4A patch 工具缩进损坏** | patch 后 template literal 缩进错误，`).all(...aggParams)` 缩进不对 | 修复后跑 `node -c server.js` 语法检查 |
| **Python 依赖版本冲突** | `numpy._core._multiarray_umath` module not found（cp311 vs cp313） | `PYTHONPATH=""` 清空环境变量后运行 |
| **WHERE 条件串语义混乱** | 全量汇总查回门店级数据 / 门店级查回全量数据 | 用两个独立的 where 字符串：`whereAggFull`（含 NULL 条件）和 `whereAggStore`（不含） |
| **Python triple-quoted SQL 字符串缺少闭合 `"""`** | `SyntaxError: unterminated triple-quoted string literal (detected at line 772)` | `grep -c '\"\"\"' file.py` 数总次数（应为偶数），奇数=有缺失 |
| **Python triple-quoted SQL 闭合写成单引号 `"`** | `SyntaxError: unterminated triple-quoted string`，目测闭合但实际只写了 `"` 而非 `"""` | 检查 SQL 字符串行末引号是 `"` 还是 `"""` |
| **动态 WHERE 字符串为空时缺少 WHERE 关键字** | `near "AND": syntax error`（`FROM table  AND condition`） | 固定条件放 `WHERE` 后，动态条件以 `AND` 拼接；不要 `$emptyString AND ...` |
| **Node.js 修改 server.js 后未重启进程** | curl 反复返回相同报错，代码已改但无效 | 每次改完 server.js 先确认 node 进程已重启 |
| **Python 写 .py 文件未指定 UTF-8 导致中文损坏** | `SyntaxError: invalid character` 或文件有乱码 | 写文件用 `open(path,'w',encoding='utf-8')` |
| **WHERE 条件表别名在查询中未定义** | `no such column: s.<col>`，但 `SELECT <col>` 或 `SELECT s.<col>` 能正常执行 | 检查 WHERE 条件中 `s.` 前缀的别名 `s` 是否在 `FROM fact_sales s` 中被定义 |
| **PYTHONPATH 跨 venv 污染** | `ImportError: numpy._core._multiarray_umath`（cp311 模块加载到 Python 3.13 进程中） | 运行前清空 `PYTHONPATH`：`PYTHONPATH="" python3 etl.py` |
| **DuckDB 迁移后 SQLite 旧文件未清理** | 6.5GB 旧 SQLite 文件占用磁盘，项目已迁移到 DuckDB | 确认 server 已切换到 DuckDB 后，`mv dashboard_3m.db dashboard_3m.db.old` 备份，验证无影响后删除 |
| **DuckDB 聚合表过多** | 12 张 agg_* 表（15M+ 行），DuckDB 列存本身快，不需要 SQLite 级别的预聚合 | 保留最常用的 3-5 张，其余直接查事实表。DuckDB 列存 + 向量化，聚合查询 <200ms 无需预聚合 |
| **单文件看板日志无限增长** | launcher.log 累积到 6.6MB 无轮转 | 加日志轮转：5MB 轮转，保留最近 5 个文件 |
| **ETL 版本文件累积** | 每次 ETL 创建 187MB 新版本文件，不清理 | 只保留最近 3 个版本，自动清理旧的 |
| **前端登录后数据空白但 API 正常** | 用户登录成功但图表空白，curl API 返回数据正常 | 检查前端 `sessionStorage` 是否保存了密码；强制刷新清除缓存；DevTools 验证 `sessionStorage.getItem('mbx_pwd')` |

---

## 🚫 反例与黑名单

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| `executemany(sql, [])` 期望执行一条无参 SQL | 什么都不做 | 用 `execute(sql)` |
| 同一 `whereAgg` 字符串同时用于全量汇总和明细查询 | 查出错误数据 | 拆分为 `whereAggFull` + `whereAggStore` |
| schema.sql 中写 `PRAGMA foreign_keys = ON` | executescript 时外键已生效，写入顺序错误报 FK 约束失败 | 删除 PRAGMA，由调用方在 openscript 前设置 |
| 聚合表用子查询逐行算 member_orders | 99 万行 × 每行扫 fact_payment = 5 分钟超时 | TEMP TABLE 一次性算好再 JOIN |
| 重写 schema.sql 时不看 etl.py 的 INSERT 列 | 字段缺失，ETL 报错 | 先读 etl.py 的 INSERT INTO 语句，把列名都列到 schema |
| 修改 Node.js template literal 后直接重启 | 缩进错误导致语法错误 | 修改后先跑 `node -c file.js` |
| curl 中文参数不编码 | Node 收到畸形 request | 用 `%XX` 或 `--data-urlencode` |
| INSERT 列和 VALUES 占位符个数不核对 | 运行时报 `N parameters to bind` | 写 ETL 时先数列数再数 `?` 数，保证一致 |
| 筛选"清除"按钮只清空图表联动筛选 | 用户选了下拉后无法重置 | `clearLinkage()` 必须同时清空图表联动 + 表单下拉所有字段 |
| `updateDrillTip()` 只检查 `chartSet` | 表单下拉被忽略，"已联动筛选"提示不出现在用户真正需要时 | 同时检查 `chartSet/drill.*` 和所有下拉元素的 `.value` |
| Python 写 .py 文件不用 `encoding='utf-8'` | Windows 上中文字符被替换为乱码，文件损坏 | 一律用 `open(path, 'w', encoding='utf-8')` |

---

## 验证清单

- [ ] ETL 完整运行成功，所有聚合表行数正确（>0）
- [ ] 后端 API 各筛选参数返回 200，数据与预期一致
- [ ] 性能基准测试：热缓存响应 <50ms
- [ ] 代码语法检查：`node -c server.js` / `python -m py_compile etl.py`
- [ ] 前端页面正常加载，图表渲染正确

---

## 参考资源

- `references/sqlite-aggregation-pattern.md` — 预聚合表设计与实现细节
- `references/etl-pitfalls.md` — ETL 常见陷阱及修复方法（INSERT 列数与 ? 不一致、executemany 空列表陷阱、相关子查询超时、schema 字段不匹配、ETL 中断导致数据全空、Python UTF-8 编码陷阱、Python triple-quoted SQL 闭合缺失、PYTHONPATH 跨 venv 污染、WHERE 条件表别名缺失、动态 WHERE 空字符串）
- `references/frontend-filter-bugs.md` — 前端筛选/清除按钮 bug 排查与修复模板
- `references/frontend-login-blank.md` — 前端登录后图表空白排查（sessionStorage 密码未保存、缓存旧版 HTML、隐私模式）
- `scripts/extract_content.py` — 通用网页正文提取脚本（BeautifulSoup/html2text），用于数据管道中抓取网页内容

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-07-23 | 初始版本。源自 sales-dashboard 第二轮优化（预聚合表 + LRU 缓存 + 覆盖索引） |
| 1.0.1 | 2026-07-23 | 新增：INSERT 列数与 VALUES 占位符不一致陷阱；前端筛选清除按钮覆盖范围不足 bug |
| 1.0.2 | 2026-07-23 | 新增：Python UTF-8 编码陷阱；Python 3.13 docstring `5s` 语法错误 |
| 1.0.3 | 2026-07-23 | 新增：WHERE 条件表别名在查询中未定义陷阱；PYTHONPATH 跨 venv 污染 |
| 1.0.4 | 2026-07-23 | 新增：动态 WHERE 字符串为空产生语法错误；Node.js 修改后未重启进程 |
| 1.1.0 | 2026-08-02 | 新增：DuckDB 迁移与优化（列存 vs 行存对比、预聚合表精简、版本化文件指针切换、看门狗日志轮转）；新增失败模式：SQLite 旧文件未清理、聚合表过多、日志无限增长、版本文件累积；新增脚本 extract_content.py |
