# ETL 管道常见陷阱与修复

> 2026-07-23 sales-dashboard 第二轮优化实战记录

## 陷阱 1：INSERT 列数与 VALUES 占位符（?）不一致

**症状**：ETL 运行到某张表时卡在 executemany，后面所有表数据全为 0 行。

**定位方法**：
1. 检查数据库：哪些表是空的（`SELECT COUNT(*) FROM <table>`）
2. 检查 ETL 日志：`tail -30 etl_run.log` 看卡在哪一步
3. 数 SQL 声明列数 vs VALUES 中 ? 的数量——两者必须一致

**根因**：修改了 INSERT 列名但没同步修改 VALUES 行的 ? 个数。

**修复**：保证列数和 ? 数一致。多一个 ? 删掉多余，少一列补进去。

**防御性检查**（写 ETL 时养成习惯）：
```python
assert len(col_list) == sql.count('?')
```

## 陷阱 2：executemany(sql, []) 静默无动作

**症状**：某张聚合表行数为 0，ETL 没报错。

**根因**：executemany 传入空列表时 SQLite 什么都不做。

**修复**：
- 无参数：用 `conn.execute(sql)`
- 或：`conn.executemany(sql, [()])`

## 陷阱 3：相关子查询导致 ETL 超时

**症状**：某张聚合表生成超过 5 分钟。

**根因**：SELECT 列中的相关子查询每行全表扫描一次。

**修复**：CREATE TEMP TABLE 一次性算好，再 LEFT JOIN。

## 陷阱 4：schema.sql 字段与 etl.py INSERT 不匹配

**症状**：OperationalError: table X has no column named Y。

**定位**：
```python
import sqlite3
c = sqlite3.connect('db.db')
for t in ['fact_sales','fact_inventory']:
    print([r[1] for r in c.execute(f'PRAGMA table_info({t})').fetchall()])
```
然后读 etl.py INSERT 列名列表对比，缺什么补什么。

## 陷阱 5：ETL 因错误中断 -> 数据全空

**症状**：刷新页面后所有图表全 0。

**根因**：ETL 中途失败，DROP TABLE 重建了但数据写入没完成，所有表为 0 行。

**应对**：
1. 先确认 `SELECT COUNT(*) FROM fact_sales` 是否为 0
2. 如果是 -> 修好 ETL 再重跑
3. 成功标志：etl_run.log 最后一行显示 "✓ ETL 完成"

## 陷阱 6：Python 写 .py 文件未指定 UTF-8 编码导致中文损坏

**症状**：etl.py 的 docstring/注释里中文字符被替换成乱码（`347 233 221...` octal），Python 报 `SyntaxError: invalid character '\uff0c'` 或 `unterminated triple-quoted string`。

**根因**：用 `open('file.py','w')` 时未加 `encoding='utf-8'`，在非 UTF-8 默认编码的系统（Windows）上写中文会损坏文件。

**修复**：所有写 .py 文件的代码必须用 `open(path, 'w', encoding='utf-8')`。已损坏的文件用编辑器手动替换乱码行，或从 git 还原。

## 陷阱 7：Python 3.13 docstring 中 `5s` 触发语法错误

**症状**：docstring 写 `"... after 5s debounce"` 报 `SyntaxError: invalid decimal literal`，内容看起来正常。

**根因**：Python 3.13 编译器在特定上下文中把 `5s` 误解析为非法语法（`s` 作为整数 suffix 触发）。

**修复**：把 `5s` 改成 `5 seconds`。

## 陷阱 8：WHERE 条件中表别名在 FROM 子句中未定义

**症状**：SQL 报 `no such column: s.store_type`，但 `SELECT s.store_type FROM fact_sales s LIMIT 1` 能正常返回数据。

**根因**：一个 `buildWhere()` 函数生成了带表别名前缀的 WHERE 条件（如 `s.store_type <> '仓库'`），但该 WHERE 串被拼接到一个没有表别名的查询中（`FROM fact_sales WHERE s.store_type <> '仓库'`），此时 `s` 不存在。

**诊断技巧**（关键，避免误判 schema 问题）：
```sql
-- 有别名 → OK
SELECT s.store_type FROM fact_sales s WHERE s.store_type <> '仓库' LIMIT 1;
-- 无别名但 WHERE 带 s. → 报错
SELECT s.store_type FROM fact_sales WHERE s.store_type <> '仓库' LIMIT 1;
-- 无别名无 s. 前缀 → OK
SELECT store_type FROM fact_sales WHERE store_type <> '仓库' LIMIT 1;
```
这个诊断能 100% 区分 "schema 字段不存在" 和 "WHERE 条件别名不匹配" 两种 bug。

**修复**：
- 要么在 FROM 子句中定义别名：`FROM fact_sales s`
- 要么去掉 WHERE 中所有 `s.` 前缀：`store_type <> '仓库'`

**防御**：后端 `buildWhere()` 函数生成的默认条件应避免表别名前缀，或确保所有使用该 WHERE 串的查询都带对应别名。


## 陷阱 9：PYTHONPATH 跨 venv 污染导致 numpy 版本冲突

**症状**：`ImportError: numpy._core._multiarray_umath`，错误信息指出 cp311 模块与 Python 3.13 不兼容。

**根因**：`PYTHONPATH` 被设置为另一个 venv 的 `site-packages` 路径（如指向 Hermes venv 下的 `cp311` 编译模块），但实际运行的 Python 是另一个版本（如 3.13），导致加载了不兼容的 .pyd 文件。

**诊断技巧**：
```bash
# 检查 PYTHONPATH 指向
echo $PYTHONPATH
# 检查 numpy 实际加载路径
python3 -c "import numpy; print(numpy.__file__)"
# 检查 numpy .pyd 文件名（看 cp311 vs cp313）
ls /path/to/site-packages/numpy/_core/_multiarray_umath.*.pyd
```

**修复**：运行前清空 PYTHONPATH（`PYTHONPATH="" python3 etl.py`），或确保 PYTHONPATH 只指向当前 Python 解释器对应的 site-packages。

## 陷阱 10：动态 WHERE 字符串为空时产生 `FROM table AND ...` 语法错误

**症状**：SQL 报 `near "AND": syntax error`，但带筛选条件时正常。

**根因**：动态生成的 `WHERE` 字符串为空（如 `whereAggStore = ''`）时，模板字面量拼接出：
```sql
FROM agg_store_daily        -- whereAggStore 为空
AND region IS NOT NULL      -- 直接跟 AND，缺少 WHERE
```
这产生 `FROM ... AND ...` 而非 `FROM ... WHERE ... AND ...`。

**诊断**：查看三元表达式 `whereAggStore.length ? 'WHERE ' + ... : ''` 是否被用在固定 `AND ...` 的上下文中。

**修复**：把固定条件写在 `WHERE` 关键字后面，动态条件以 `AND` 拼接：
```javascript
// ❌ 错误写法（空 whereAggStore 时坏掉）
`FROM agg_store_daily
  ${whereAggStore}
  AND region IS NOT NULL`

// ✅ 正确写法
`FROM agg_store_daily
  WHERE region IS NOT NULL
  ${whereAggStore.length ? 'AND ' + whereAggStore : ''}`
```

**防御**：动态 WHERE 字符串要么始终包含 `WHERE` 关键字（空时也含），要么不要与固定 `AND` 混合使用。

## 陷阱 11：Node.js 修改文件后未重启进程，curl 仍返回旧报错

**症状**：已修复 server.js 代码，但 `curl` 测试仍返回相同错误。

**根因**：Node.js 是单进程常驻服务，`server.js` 文件修改后**进程内存中代码不变**，必须显式 `kill` 旧进程 + 启动新进程。

**常见循环**：反复 curl 测试 → 怀疑修复没生效 → 又改了一遍代码 → 忘记重启 → 继续循环。

**防御**：每次修改 `server.js` 后，先确认 node 进程已重启（看 server.log 最后一条日志时间戳，或 `ps`/`tasklist` 确认 PID 变了），再 curl 测试。


## 修复后验证流程

```bash
# 1. 检查核心表行数
python3 -c "
import sqlite3; c=sqlite3.connect('dashboard.db')
for t in ['fact_sales','fact_payment','fact_inventory','dim_store']:
    n=c.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]
    print(f'{t}: {n:,}' + (' OK' if n>0 else ' EMPTY'))
"

# 2. 检查 ETL 日志
tail -1 etl_run.log

# 3. 测试 API
curl -s "http://127.0.0.1:8080/api/dashboard/stats?password=PASS" | head -c 200
```