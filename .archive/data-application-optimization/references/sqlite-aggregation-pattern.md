# SQLite 预聚合表设计模式

> 2026-07-23 sales-dashboard 优化实战总结

## 设计哲学

**核心思想**：用空间换时间。ETL 阶段一次性算好所有聚合，API 阶段只查小表。

关键原则：
- 聚合表行数 < 明细表行数的 1%（通常几百到几千行 vs 几十万行）
- API 查询聚合表 + 仅 TOP10 保留明细扫描
- 覆盖索引兜底 TOP10 明细查询

## 典型表结构

### 1. 日级聚合（全量 + 明细分组）

```sql
CREATE TABLE agg_daily_sales (
    order_date    TEXT    NOT NULL,
    store_id      INTEGER,          -- NULL = 全量汇总
    store_type    TEXT,             -- NULL = 全量汇总
    category_l1   TEXT,             -- NULL = 全量汇总
    order_count   INTEGER,
    qty_sold      INTEGER,
    total_sales   REAL,
    total_tag     REAL,
    total_profit  REAL,
    total_cost    REAL,
    member_orders INTEGER,
    PRIMARY KEY (order_date, store_id, store_type, category_l1)
);
```

**设计要点**：
- 用 `NULL` 行代表全量汇总，避免再建一张汇总表
- 查询全量时：`WHERE store_id IS NULL AND store_type IS NULL AND category_l1 IS NULL`
- 查询明细时：`WHERE store_id = ? AND order_date BETWEEN ? AND ?`

### 2. 门店日级聚合

```sql
CREATE TABLE agg_store_daily (
    order_date    TEXT    NOT NULL,
    store_id      INTEGER NOT NULL,
    store_type    TEXT,
    region        TEXT,
    order_count   INTEGER,
    qty_sold      INTEGER,
    total_sales   REAL,
    total_profit  REAL,
    PRIMARY KEY (order_date, store_id)
);
```

### 3. 轻量汇总（少量维度）

```sql
CREATE TABLE agg_category_rank (
    category_l1   TEXT    PRIMARY KEY,
    total_sales   REAL,
    total_qty     INTEGER,
    total_profit  REAL
);
```

## ETL 生成逻辑

```python
# 明细分组行
conn.execute("""
    INSERT INTO agg_daily_sales (order_date, store_id, store_type, category_l1,
                                 order_count, qty_sold, total_sales, total_profit)
    SELECT order_date, store_id, store_type, category_l1,
           COUNT(DISTINCT order_id), SUM(quantity), SUM(deal_amount), SUM(fixed_gross_profit)
    FROM fact_sales
    WHERE store_type <> '仓库'
    GROUP BY order_date, store_id, store_type, category_l1
""")

# 全量汇总行（NULL 行）
conn.execute("""
    INSERT INTO agg_daily_sales (order_date, store_id, store_type, category_l1,
                                 order_count, qty_sold, total_sales, total_profit)
    SELECT order_date, NULL, NULL, NULL,
           COUNT(DISTINCT order_id), SUM(quantity), SUM(deal_amount), SUM(fixed_gross_profit)
    FROM fact_sales
    WHERE store_type <> '仓库'
    GROUP BY order_date
""")
```

## 查询时的 WHERE 条件分离

**关键教训**：不能用同一个 WHERE 条件串同时查 `agg_daily_sales`（含 NULL 行）和 `agg_store_daily`（不含 NULL 行）。

```javascript
// 全量汇总（agg_daily_sales）
const whereAggFull = "WHERE store_id IS NULL AND store_type IS NULL AND category_l1 IS NULL";
// 加上时间筛选：whereAggFull + " AND order_date >= ?"

// 门店汇总（agg_store_daily）
const whereAggStore = "";  // 或 "WHERE order_date >= ?"
```

## 覆盖索引设计

```sql
-- TOP10 商品：product_id + 聚合列
CREATE INDEX IF NOT EXISTS idx_sales_top_products
  ON fact_sales(product_id, deal_amount, quantity)
  WHERE store_type <> '仓库';
```
