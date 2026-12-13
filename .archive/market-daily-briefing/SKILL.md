---
name: market-daily-briefing
description: "Create scheduled cron jobs for daily financial market briefings with global data collection, matplotlib chart generation, and anomaly detection. Covers: stock indices, index futures, forex, bonds, commodities, structured report formatting, MEDIA image delivery. 触发词：market briefing, 盘前简报, financial cron, daily market report, 全球市场速览, 异动解读, 趋势图"
version: 1.0.0
author: Hermes Agent
license: MIT
category: productivity
tags: [financial, briefing, cron, matplotlib, charts, market-data, anomaly-detection, chinese-fonts]
related_skills: [daily-weather-news-briefing, report-production, hermes-agent, provider-configuration]
---

# Market Daily Briefing

> **v1.1.0 — 2026-06-08** 基于盘前简报定时任务创建，覆盖全球市场数据+图表+异动解读
>
> 类级技能：创建当日金融数据聚合+趋势图+异动解读的定时简报。

---

## 适用场景

| 场景 | 说明 |
|------|------|
| **盘前简报** | 每天开盘前汇总全球市场数据、公告、研报，推送至微信 |
| **收盘复盘** | 收盘后汇总当日市场表现、资金流向、板块轮动 |
| **周度/月度回顾** | 定期汇总市场数据趋势，生成带图表的长周期分析 |
| **资产配置参考** | 跨资产类别（股/债/汇/商）的全面市场扫描 |

---

## 🔴 检查点

| 检查点 | 触发条件 | 说明 |
|--------|---------|------|
| **CHECKPOINT-1** | 创建cron前 | 确认数据源可访问、matplotlib已安装、中文字体可用 |
| **CHECKPOINT-2** | 编写prompt后 | 确认数据源URL有效、chart路径使用绝对路径 + MEDIA: 前缀 |
| **CHECKPOINT-3** | 首次测试 | 手动 run 一次验证输出和图表是否正常送达 |
| **STOP** | 所有数据源不可用 | 跳过数据部分，推送"数据获取失败"说明 |

---

## 工作流程

### 1. 数据源规划

| 数据类别 | 优先源 | 备用源 |
|---------|--------|--------|
| **全球股指** | Yahoo Finance `finance.yahoo.com` | Investing.com / 新浪财经 |
| **股指期货** | Investing.com `investing.com/indices/` | 东方财富期货 |
| **汇率** | Yahoo Finance `finance.yahoo.com/quote/DXY%3DX/` | XE.com |
| **国债收益率** | Yahoo Finance `^TNX` / `^TYX` | Investing.com |
| **大宗商品** | Yahoo Finance `GC=F` / `CL=F` / `HG=F` | 新浪财经 / 生意社 |
| **国内公告** | 巨潮资讯网 `cninfo.com.cn` | 上交所/深交所官网 |
| **行业新闻** | 财联社 `cls.cn` | 证券时报 / 新浪财经 |
| **研报观点** | 东方财富研报 `data.eastmoney.com/report/` | 慧博投研 |

> **Yahoo Finance ticker 对照表：** 参见 `references/yahoo-finance-tickers.md`

### 2. Cron 任务 Prompt 设计

创建 cron 任务时，使用以下结构组织 prompt：

```markdown
你是一名专业的全球金融市场资讯分析师。每天早上9点（北京时间），你需要收集全球主要市场的最新数据，整理成一份带趋势图表的盘前简报。

## 数据收集流程

### 第一阶段：获取市场数据
使用 terminal + Python / browser 收集：
A. 全球主要股指（美股/A股/港股/亚太/欧洲）
B. 股指期货（标普500期货 ES、IF/IC夜盘）
C. 汇率（美元指数、USDCNH、EUR/USD、USD/JPY）
D. 债券（美债10Y/2Y收益率、中国10Y国债收益率）
E. 大宗商品（WTI/布伦特、黄金、LME铜、铁矿石、BDI）

### 第二阶段：生成趋势图
编写Python脚本（matplotlib）生成4张图表：
1. 全球主要股指涨跌幅柱状图
2. 上证/恒指/标普5日走势线图
3. 主要资产涨跌幅一览图
4. 黄金/原油5日趋势图

图表保存路径：/c/Users/Administrator/.hermes/cron/charts/
文件名格式：briefing_YYYYMMDD_hhmmss_{chartname}.png

### 第三阶段：异常波动分析
识别涨跌幅超阈值：
- 股指 ±1.5%、汇率 ±0.5%、商品 ±2%、国债收益率 >10bp
- 对每个异常点做1-2句解读

### 输出格式
...
[MEDIA:/c/Users/Administrator/.hermes/cron/charts/briefing_*.png]
...
```

### 3. Matplotlib 图表生成（Windows + 中文）

#### 关键配置

```python
import matplotlib
matplotlib.use('Agg')  # 必须！cron运行无显示器
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import os

# 中文字体
FONT_PATH = 'C:/Windows/Fonts/msyh.ttc'  # 微软雅黑
font_prop = fm.FontProperties(fname=FONT_PATH)
plt.rcParams['font.family'] = font_prop.get_name()
plt.rcParams['axes.unicode_minus'] = False  # 负号正常显示

# 深色主题
BG_COLOR = '#1a1a2e'
TEXT_COLOR = 'white'
UP_COLOR = '#ff4444'    # 涨 - 红
DOWN_COLOR = '#00c853'  # 跌 - 绿

# 图表目录
CHART_DIR = '/c/Users/Administrator/.hermes/cron/charts'
os.makedirs(CHART_DIR, exist_ok=True)
```

#### 图表模板

**柱状图（涨跌幅对比）：**
```python
fig, ax = plt.subplots(figsize=(10, 5))
fig.patch.set_facecolor(BG_COLOR)
ax.set_facecolor(BG_COLOR)
colors = [UP_COLOR if v >= 0 else DOWN_COLOR for v in values]
bars = ax.barh(labels, values, color=colors, height=0.6)
ax.set_title('全球主要股指昨日涨跌幅', fontproperties=font_prop, color=TEXT_COLOR, fontsize=14)
ax.tick_params(colors=TEXT_COLOR, labelsize=9)
for bar, v in zip(bars, values):
    ax.text(bar.get_width() + 0.02 if v >= 0 else bar.get_width() - 0.02,
            bar.get_y() + bar.get_height()/2,
            f'{v:+.2f}%', va='center', fontsize=8,
            color=UP_COLOR if v >= 0 else DOWN_COLOR)
plt.tight_layout()
fig.savefig(f'{CHART_DIR}/briefing_{timestamp}_indices.png', dpi=100, facecolor=BG_COLOR)
plt.close()
```

**折线图（5日走势）：**
```python
fig, ax = plt.subplots(figsize=(10, 5))
fig.patch.set_facecolor(BG_COLOR)
ax.set_facecolor(BG_COLOR)
for name, data in series.items():
    ax.plot(dates, data, label=name, linewidth=2)
ax.legend(prop=font_prop, facecolor='#16213e', labelcolor=TEXT_COLOR)
ax.set_title('主要指数5日走势', fontproperties=font_prop, color=TEXT_COLOR)
ax.tick_params(colors=TEXT_COLOR)
plt.tight_layout()
fig.savefig(f'{CHART_DIR}/briefing_{timestamp}_trend.png', dpi=100, facecolor=BG_COLOR)
plt.close()
```

> 注：更多图表模板参考 `references/chart-templates.md`

### 4. MEDIA 图片推送

Cron 任务生成的图片通过 `MEDIA:` 路径嵌入在最终输出中，由 deliver 机制自动发送为原生图片：

```
[趋势图：全球主要股指涨跌幅对比]
MEDIA:/c/Users/Administrator/.hermes/cron/charts/briefing_20260608_090000_indices.png
```

**注意事项：**
- 必须使用 **绝对路径**（`/c/Users/...` 或 `C:/Users/...`）
- 路径中的文件必须真实存在
- 微信支持 `MEDIA:` 格式原生发送图片
- 每张图片 **<1MB**，手机竖屏阅读适配

### 5. Cron 任务参数

```bash
hermes cron create \
  --name "盘前简报" \
  --schedule "0 9 * * *" \           # 每天9:00
  --deliver weixin \                  # 推送到微信
  --prompt "$(cat briefing_prompt.md)" \
  --enabled-toolsets web,browser,terminal
```

> 关于 cron 创建/更新/测试的完整命令，参见 hermes-agent 技能。

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|---------|---------|
| **Yahoo Finance 被墙/超时** | 请求超时/空响应 | 切换备用源（Investing.com / 新浪财经） |
| **matplotlib 未安装** | ModuleNotFoundError | `pip install matplotlib`（在prompt中写自动安装） |
| **中文字体缺失** | 方块/乱码 | 查找 `C:/Windows/Fonts/` 下可用中文字体（msyh.ttc > simhei.ttf > simsun.ttc） |
| **图表路径不存在** | FileNotFoundError | 用 `os.makedirs(chart_dir, exist_ok=True)` 确保目录存在 |
| **MEDIA 图片不显示** | 微信收到文字但无图 | 检查路径是否为绝对路径，文件是否存在，文件是否 <1MB |
| **数据源返回反爬** | 403/503/空白内容 | 换备用源或降级为文字版简报 |
| **HTML渲染页面** | curl返回空白 | 改用 browser 工具导航到页面读取内容 |
| **休市日** | 数据无变化 | 标注"休市"，简报改为本周累计涨跌幅分析 |
| **cronjob create 参数类型错误** | `'<= ' not supported between instances of 'str' and 'int'` | `repeat` 参数不要传字符串 `"forever"`，用默认值（omit 即可） |
| **图表生成慢** | 首次运行超时 | 在 prompt 中写明 `pip install matplotlib` 自动安装，图表尺寸控制在 1200×600 |

---

## 🚫 反例与黑名单

| 禁止操作 | 问题 | 正确做法 |
|---------|------|---------|
| **单个数据源依赖** | 数据源挂了整份简报无法生成 | 每个数据类别准备至少2个备用源 |
| **忘记 matplotlib.use('Agg')** | cron运行时报 `TclError` | cron prompt 第一行就设置 Agg 后端 |
| **MEDIA 路径用相对路径** | 图片找不到，发送失败 | 始终用绝对路径 |
| **图表尺寸过大** | 微信无法加载/加载极慢 | 控制 DPI=100，尺寸 1200×600，文件 <1MB |
| **忽略休市日判断** | 推送重复的静态数据 | 判断当日是否为交易日，休市日换用周累计数据 |
| **同时运行的cron任务过多** | 资源竞争/限流加重 | 错开各cron执行时间至少15分钟 |
| **图片文件名不含时间戳** | 旧图片不覆盖，磁盘膨胀 | 文件名含 `{timestamp}`（`%Y%m%d_%H%M%S`） |

---

## 验证清单

- [ ] matplotlib 已安装（`pip install matplotlib`）
- [ ] 中文字体可用（`msyh.ttc` / `simhei.ttf` / `simsun.ttc`）
- [ ] `matplotlib.use('Agg')` 设置在 prompt 中
- [ ] 图表保存目录已创建（`os.makedirs(chart_dir, exist_ok=True)`）
- [ ] MEDIA 路径为绝对路径
- [ ] 每个数据类别有 ≥2 个备用源
- [ ] 首次创建后手动 `cronjob run` 验证
- [ ] 异常波动阈值已预设（股指±1.5%、汇率±0.5%、商品±2%）
- [ ] 休市日处理逻辑已包含
- [ ] cron 执行时间与其他任务错开至少15分钟

---

## 参考资源

- `references/yahoo-finance-tickers.md` — 常用金融 ticker 对照表
- `references/chart-templates.md` — matplotlib 图表模板（柱状图/折线图/一览图）
- `references/market-data-sources.md` — 各市场数据源URL及API参考

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.0.0 | 2026-06-08 | 创建：基于盘前简报创建经验，涵盖数据源规划、cron prompt设计、matplotlib图表、MEDIA推送、异动分析 |
| 1.1.0 | 2026-06-08 | 扩展：新增全球股指/期货/汇率/债券/大宗商品完整数据维度；4张图表模板（柱状图/5日走势/资产一览/商品趋势）；异常波动阈值规则；Windows环境matplotlib+中文字体验证 |
| 1.2.0 | 2026-06-08 | 新增 cronjob create 参数类型错误修复（repeat 不要传字符串 `"forever"`，用默认值 omit 即可）；图表生成超时应对策略 |
