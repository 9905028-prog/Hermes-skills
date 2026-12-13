# 萌贝熊销售看板后端技术细节

> 来源: 2026-07-23 数据库架构优化 session

---

## 后端技术栈

- 后端 API: Node.js + http + better-sqlite3 (server.js, 端口 8080)
- 数据库: SQLite WAL 模式 (dashboard.db, 82MB+)
- ETL 管道: Python 3.13 + pandas + sqlite3 (etl.py)
- 前端: ECharts 5.5.0 (index.html, 1890 行 SPA)

---

## 关键发现与修复

### Python 版本与 numpy 不匹配
Hermes venv (Python 3.11, numpy cp311) 的 site-packages 优先加载，但销售看板用 workbuddy Python 3.13，导致 numpy import 失败。修复：运行 ETL 时显式设置 PYTHONPATH 指向 workbuddy site-packages：
```
PYTHONPATH=C:/Users/Administrator/.workbuddy/binaries/python/envs/default/Lib/site-packages
C:/Users/Administrator/.workbuddy/binaries/python/envs/default/Scripts/python.exe etl.py
```

### conn.executemany(sql, []) 静默无操作
executemany(sql, []) 传入空列表时 Python sqlite3 不执行任何 SQL（迭代器为空）。修复：改为 conn.execute(sql)。

### PRAGMA 在 schema.sql 中引起外键约束失败
schema.sql 顶部有 PRAGMA foreign_keys = ON，etl.py 先设 OFF 再 executescript 时被重新设回 ON。修复：移除 schema.sql 的 PRAGMA，由 etl.py 统一控制。

### schema.sql 列定义与 etl.py INSERT 字段不匹配
schema.sql 重写后与 etl.py 字段列表不同步。教训：改 schema 必须同步检查 etl INSERT 字段列表。

### whereAgg 模板变量跨表复用导致语法错误
whereAgg 含 AND store_id IS NULL，被 agg_daily_sales（需要）和 agg_store_daily（不需要）共用。修复：拆分为 whereAggFull 和 whereAggStore。

---

## API 性能基准（聚合表优化后）

- 全量（冷缓存）: ~2.2s
- 全量（热缓存）: ~2ms
- 区域筛选: ~1-4ms
- 单门店: ~126ms

---

## 文件清单

- server.js — Node.js HTTP 后端
- etl.py — Python ETL 管道
- schema.sql — 数据库结构（含预聚合表）
- index.html — 前端 ECharts 看板
- dashboard.db — SQLite 数据库