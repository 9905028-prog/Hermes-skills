---
name: report-production
description: "从调研数据生成结构化PDF报告。涵盖：多渠道数据采集 → 报告结构设计 → 专业PDF生成（含中文字体支持、表格/图表格式化）。触发词：行业报告, market report, PDF report, 调研报告, research report, PDF生成"
version: 1.0.0
author: Hermes Agent (class-level umbrella)
license: MIT
category: productivity
tags: [report, pdf-generation, research, data-collection, documentation, chinese-fonts]
related_skills: [research-paper-writing, nano-pdf, markdown-viewer, plan, search]
---

# Report Production

> **v1.0.0 — 2026-06-05** 基于母婴用品跨境电商调研报告生产经验创建
>
> 类级技能：从调研数据到结构化PDF报告的全流程。

---

## 适用场景

| 场景 | 示例 |
|------|------|
| **行业调研报告** | 母婴/跨境电商/新能源等行业的市场分析报告 |
| **商业分析报告** | 竞品分析、市场进入策略、投资尽调 |
| **数据摘要报告** | 将多来源数据整合为结构化文档 |
| **PDF报告生成** | 从Markdown/结构化内容生成专业排版的PDF |

---

## 🔴 检查点

| 检查点 | 触发条件 | 说明 |
|--------|---------|------|
| **CHECKPOINT-1** | 开始前 | 确认报告范围、目标受众、核心数据需求 |
| **CHECKPOINT-2** | 数据采集后 | 确认数据来源可验证、时效性符合要求 |
| **CHECKPOINT-3** | 报告撰写后 | 确认结构完整、数据一致、引用来源标注 |
| **CHECKPOINT-4** | PDF生成前 | 确认中文字体可用、表格格式正确 |
| **STOP** | 数据严重不足 | 扩大搜索范围或调整报告范围 |

---

## 工作流程

### 阶段一：数据采集策略

1. **搜索引擎**（首选直接URL访问/API搜索，备选浏览器）
   - 搜索关键词优化：`<行业> + <报告/市场> + <年份> + 数据/趋势`
   - 限定域：`site:qianzhan.com/<行业>`、`site:iresearch.com.cn`
   - 多轮搜索：宽泛 → 聚焦 → 验证

2. **行业报告网站**（直接访问已知URL结构）
   - 艾瑞咨询 `iresearch.com.cn`
   - 前瞻产业研究院 `qianzhan.com`
   - 中研网 `chinairn.com`
   - 月狐数据 `moonfox.cn`
   - 百度百科获取基础定义和市场规模数据
   - Statista、Research and Markets（英文数据）

3. **搜索引擎动态内容处理**
   - 当Bing/Google搜索页面不渲染搜索结果时：
     - 尝试使用 `search` 工具（Tavily API）
     - 改直接访问已知报告URL
     - 利用百度百科等结构化来源获取基础数据
     - 或在报告中标注"基于行业公开数据估算"

4. **数据验证**
   - 交叉验证：对比多家机构对同一指标的数字
   - 时效性检查：标注数据年份，区分实际数据和预测值
   - 来源标注：每条关键数据标注来源

### 阶段二：报告结构设计

推荐**10章节结构**：

```
1. 行业概述与定义
2. 市场规模与增长趋势
3. 核心主题分析（如跨境电商/出口现状）
4. 细分品类分析
5. 消费人群画像与特征
6. 竞争格局与主要玩家
7. 政策环境与监管趋势
8. 挑战、风险与机遇
9. 未来趋势与预测
10. 战略要点（分类别：企业/投资人等）
+ 附录：数据来源、术语表、免责声明
```

### 阶段三：PDF生成（fpdf2）

#### 中文PDF生成（Windows环境）

```python
from fpdf import FPDF

class ReportPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=25)
        # Windows中文TTF字体注册
        self.add_font('F', '', r'C:\Windows\Fonts\simhei.ttf')      # 黑体-标题
        self.add_font('F', 'I', r'C:\Windows\Fonts\simsun.ttc')     # 宋体-正文/斜体
        # 如需要粗体：self.add_font('F', 'B', r'C:\Windows\Fonts\simsunb.ttf')
```

#### 表格生成

```python
def add_table(self, headers, data, col_widths=None):
    if cw is None:
        cw = [190/len(headers)] * len(headers)
    # 表头：深蓝底色+白字
    self.set_fill_color(30,60,120); self.set_text_color(255,255,255)
    for i,h in enumerate(headers):
        self.cell(cw[i],8,h,1,align='C',fill=True)
    # 数据行：浅蓝间隔色
    self.set_fill_color(245,248,252)
    for ri,row in enumerate(data):
        for i,cell in enumerate(row):
            al='C' if i==0 else 'L'
            self.cell(cw[i],7,str(cell),1,align=al,fill=(ri%2==0))
```

#### 封面模板

```python
pdf.set_font('F','',28); pdf.set_text_color(30,60,120); pdf.ln(40)
pdf.cell(0,15,'报告主标题'); pdf.ln()
pdf.cell(0,15,'报告副标题'); pdf.ln(15)
pdf.set_font('F','',11); pdf.set_text_color(100,100,100)
pdf.cell(0,8,'English Title'); pdf.ln(25)
pdf.cell(0,8,'报告日期：YYYY年MM月DD日'); pdf.ln()
pdf.set_font('F','',9); pdf.set_text_color(120,120,120)
pdf.cell(0,6,'数据来源：来源1、来源2、来源3')
```

#### 页面样式
- Header：页眉+分页线（首页除外）
- Footer：页码居中
- 二级标题：深蓝14号粗体+下划线
- 正文：10号宋体，行距6
- 表格：表头深蓝底白字，数据行交替浅蓝底

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **搜索引擎不渲染结果** | 搜索结果页显示为空或只有框架 | 改直接访问已知URL、用百度百科等结构化源、或用search工具(Tavily) |
| **报告URL返回404** | 页面未找到 | 搜索更新后的URL、尝试其他网站（艾瑞/前瞻/中研）的镜像 |
| **字体缺失** | 中文字符显示为方块 | 先 `find /c/Windows/Fonts -name "*.ttf" -o -name "*.ttc"` 找到字体路径再注册 |
| **字体注册失败** | fpdf2报 `Undefined font` | 确保SimHei对应''/''/ 'B'各自注册，SimSun.ttc可能需要加点号索引（如`simsun.ttc,0`） |
| **fpdf2版本API变更** | `ln=True`被废弃警告 | 使用 `new_x=XPos.LMARGIN, new_y=YPos.NEXT` 代替 `ln=True`（fpdf2≥2.5.2） |
| **表格溢出** | 表格跨页被截断 | 使用 `set_auto_page_break(auto=True, margin=25)` 或手动检测分页 |
| **数据不一致** | 多来源数据冲突 | 标注两个来源/使用范围值/选择公认数据 |

---

## 🚫 反例与黑名单

| 禁止操作 | 问题 | 正确做法 |
|---------|------|---------|
| **虚构数据** | 无法验证 | 标注为"行业估算"或添加数据来源 |
| **单来源依赖** | 数据偏差 | 交叉验证2-3个独立来源 |
| **无时间标注** | 时效性不可知 | 每条关键数据标注年份，区分实际值和预测值 |
| **不验证字体** | PDF中文乱码 | PDF生成前先检查字体文件存在性 |
| **硬编码字体路径** | 跨环境失效 | 先搜索字体文件再注册 |
| **仅用搜索引擎** | 遗漏高质量数据源 | 直接访问行业报告网站（艾瑞/前瞻等） |
| **报告无目录/页码** | 阅读困难 | 生成封面+页眉+页码+结构化目录 |

---

## 验证清单

- [ ] 报告范围明确（行业/时间/地域）
- [ ] 数据来源≥3个独立来源
- [ ] 每条关键数据有时间标注
- [ ] 实际数据与预测数据明确区分
- [ ] 报告结构完整（10板块推荐）
- [ ] 中文字体已验证可用
- [ ] PDF生成后检查页数和文件大小
- [ ] 表格无截断问题
- [ ] 附录含数据来源、术语表、免责声明

---

## 参考资源

- `references/fpdf2-chinese-fonts.md` — Windows中文PDF生成详细指南
- `references/report-structure-template.md` — 报告结构模板

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-05 | 创建：基于母婴用品跨境电商报告生产经验，涵盖数据采集→报告设计→PDF生成全流程 |