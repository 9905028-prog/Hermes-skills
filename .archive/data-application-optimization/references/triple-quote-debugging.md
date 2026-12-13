# Triple-Quoted String Debugging for Python

> 当 Python 报 `SyntaxError: unterminated triple-quoted string literal (detected at line N)` 时，实际出错位置往往在文件前面几百行。Python 3.13 报错信息中的 "detected at line N" 是 Python 扫描到文件结尾才发现字符串未闭合的位置，不是出错位置。

## 诊断方法

用字节级扫描统计所有 `"""` 出现的位置，奇数个即说明有一个未闭合：

```python
with open('etl.py', 'rb') as f:
    data = f.read()
import re
positions = []
for m in re.finditer(b'"""', data):
    ln = data[:m.start()].count(b'\n') + 1
    positions.append((m.start(), ln))

print(f'Total triple-quotes: {len(positions)} (odd={len(positions)%2==1})')
# 奇数个 → 最后一个 position 就是孤儿

# 配对展示（开 -> 闭）
for i in range(0, len(positions)-1, 2):
    p1, ln1 = positions[i]
    p2, ln2 = positions[i+1]
    print(f'  opener line {ln1} (pos {p1}) -> closer line {ln2} (pos {p2})')

if len(positions) % 2 == 1:
    p, ln = positions[-1]
    print(f'ORPHAN at line {ln} pos {p}: {data[max(0,p-20):p+20]!r}')
```

## 修复策略

**最常见根因**：`executemany("""INSERT INTO ... VALUES (?,?...?)""", ...)` 中三引号被误写成单引号，导致前一个三引号字符串一直延伸到文件结尾才被发现。

- 检查每个 `conn.executemany("""` 的闭合处是否为 `""")`
- 特别关注 multi-line SQL 的 VALUES 行末尾
- 修复后验证：`python -c "import ast; ast.parse(open('etl.py').read())"`

## 相关陷阱

- **docstring 中类似 `5s` 的内容**：Python 3.13 会尝试解析为表达式引发 `invalid decimal literal`；改为 `5 seconds` 或使用普通注释
- **文件未指定 UTF-8 编码写入**：`open(path,'w',encoding='utf-8')`，否则 Windows 上中文字符被替换为乱码

## 真实案例

etl.py 中 `executemany("""INSERT INTO fact_inventory ... VALUES (?,?...?)""", inv_rows)` 被错误写成 `", inv_rows)`（缺少两个引号）。Python 3.13 报 `unterminated triple-quoted string literal (detected at line 772)`，实际孤儿在 line 677（差 95 行）。修复：加回 `"""`。