# fpdf2 中文PDF生成指南（Windows环境）

> 用于 `report-production` 技能 — 当需要在Windows上生成含有中文内容的PDF时参考。

---

## 字体发现

### 系统字体路径

```bash
# Windows中文系统TTF/TTC路径
C:\Windows\Fonts\simhei.ttf     # 黑体（有粗体效果，适合标题）
C:\Windows\Fonts\simsun.ttc     # 宋体TrueType Collection（含多个子字体）
C:\Windows\Fonts\simsunb.ttf    # 宋体粗体
C:\Windows\Fonts\simkai.ttf     # 楷体
C:\Windows\Fonts\simfang.ttf    # 仿宋
C:\Windows\Fonts\msyh.ttc       # 微软雅黑（含多个子字体）
```

### 自动发现

```python
import os
for root, dirs, files in os.walk(r'C:\Windows\Fonts'):
    for f in files:
        if any(kw in f.lower() for kw in ['simhei', 'simsun', 'msyh', 'simkai']):
            print(os.path.join(root, f))
```

---

## fpdf2 字体注册

### Windows绝对路径注册

```python
from fpdf import FPDF

pdf = FPDF()
# SimHei（黑体）— 适合标题，字符集完整
pdf.add_font('F', '', r'C:\Windows\Fonts\simhei.ttf')
pdf.add_font('F', 'I', r'C:\Windows\Fonts\simsun.ttc')  # 宋体模拟斜体
pdf.add_font('F', 'B', r'C:\Windows\Fonts\simhei.ttf')  # 黑体也用作粗体
```

### SimSun.ttc 子字体索引

`.ttc`（TrueType Collection）包含多个子字体，通过索引引用：

```
simsun.ttc,0 → 宋体常规
simsun.ttc,1 → 仅简/繁体
simsun.ttc,2 → 宋体-PUA（额外字符）
```

### fpdf2 ≥2.5.2 的API变化

| 旧API | 新API（≥2.5.2） |
|-------|----------------|
| `cell(0,10,'text', ln=True)` | `cell(0,10,'text', new_x=XPos.LMARGIN, new_y=YPos.NEXT)` |
| `add_font('F','', fp, uni=True)` | `add_font('F','', fp)` — `uni` 参数已废弃 |

---

## 常见问题排查

| 问题 | 原因 | 解决 |
|------|------|------|
| 方块字/乱码 | 字体不含该字符 | 换用SimHei（字符集更全） |
| `Undefined font: F-I` | 未注册该样式 | 注册所有使用的样式组合（'', 'I', 'B', 'BI'） |
| glyph缺失警告 | 字体不含某些特殊字符 | 忽略（如星号/符号）或手动检查 |
| `MERG NOT subset` | 警告而非错误 | 不影响生成，可忽略 |
| 表格中超长文字被截断 | 单元格宽度不足 | 手动调整 `col_widths` |

---

## 示例：含中文字体的完整PDF

```python
from fpdf import FPDF

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=25)
pdf.add_font('F', '', r'C:\Windows\Fonts\simhei.ttf')
pdf.add_font('F', 'I', r'C:\Windows\Fonts\simsun.ttc')

pdf.add_page()
pdf.set_font('F','',28)
pdf.cell(0,15,'中文报告标题')
pdf.ln()
pdf.set_font('F','',10)
pdf.multi_cell(0,6,'这是包含中文内容的正文段落。使用multi_cell支持自动换行。')

pdf.output('output.pdf')
```