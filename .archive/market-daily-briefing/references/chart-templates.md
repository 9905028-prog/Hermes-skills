# Matplotlib 图表模板（金融简报）

> Windows + 中文 + 深色主题

## 通用配置

```python
import matplotlib
matplotlib.use('Agg')  # 非交互环境必须！
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import os
from datetime import datetime

# 中文字体
FONT_PATH = 'C:/Windows/Fonts/msyh.ttc'  # 微软雅黑
font_prop = fm.FontProperties(fname=FONT_PATH)

# 配色
BG_COLOR = '#1a1a2e'
TEXT_COLOR = 'white'
UP_COLOR = '#ff4444'      # 涨 - 红色
DOWN_COLOR = '#00c853'    # 跌 - 绿色
GRID_COLOR = '#2a2a4e'
SUB_BG = '#16213e'

# 图表目录
CHART_DIR = '/c/Users/Administrator/.hermes/cron/charts'
os.makedirs(CHART_DIR, exist_ok=True)
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
```

---

## 模板1：全球主要股指涨跌幅柱状图

```python
def plot_indices_bar(labels, values, title='全球主要股指昨日涨跌幅'):
    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    
    # 颜色：涨红跌绿
    colors = [UP_COLOR if v >= 0 else DOWN_COLOR for v in values]
    bars = ax.barh(labels, values, color=colors, height=0.6, edgecolor='white', linewidth=0.3)
    
    # 标题和轴
    ax.set_title(title, fontproperties=font_prop, color=TEXT_COLOR, fontsize=14, fontweight='bold')
    ax.tick_params(colors=TEXT_COLOR, labelsize=9)
    ax.set_xlabel('涨跌幅 (%)', fontproperties=font_prop, color=TEXT_COLOR, fontsize=10)
    ax.spines['bottom'].set_color(GRID_COLOR)
    ax.spines['left'].set_color(GRID_COLOR)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='x', alpha=0.2, color=GRID_COLOR)
    ax.axvline(0, color='gray', linewidth=0.5)
    
    # 数值标注
    for bar, v in zip(bars, values):
        offset = 0.3 if v >= 0 else -0.3
        ax.text(bar.get_width() + offset, bar.get_y() + bar.get_height()/2,
                f'{v:+.2f}%', va='center', ha='left' if v >= 0 else 'right',
                fontsize=8, color=UP_COLOR if v >= 0 else DOWN_COLOR,
                fontweight='bold')
    
    # 来源标注
    ax.text(0.5, -0.12, '数据来源：Yahoo Finance',
            transform=ax.transAxes, ha='center', fontsize=7, color='gray')
    
    plt.tight_layout()
    path = f'{CHART_DIR}/briefing_{timestamp}_indices.png'
    fig.savefig(path, dpi=100, facecolor=BG_COLOR, bbox_inches='tight')
    plt.close()
    return path
```

---

## 模板2：主要指数5日走势折线图

```python
def plot_trend_lines(data_dict, title='主要指数5日走势'):
    """data_dict: {名称: [(日期标签, 收盘价), ...]} """
    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    
    LINE_COLORS = ['#ff6b6b', '#4ecdc4', '#ffe66d', '#95e1d3', '#f38181']
    
    for idx, (name, points) in enumerate(data_dict.items()):
        dates = [p[0] for p in points]
        values = [p[1] for p in points]
        color = LINE_COLORS[idx % len(LINE_COLORS)]
        ax.plot(range(len(values)), values, color=color, linewidth=2.5, marker='o', markersize=4, label=name)
    
    ax.set_title(title, fontproperties=font_prop, color=TEXT_COLOR, fontsize=14, fontweight='bold')
    ax.legend(prop=font_prop, facecolor=SUB_BG, labelcolor=TEXT_COLOR, fontsize=9)
    ax.tick_params(colors=TEXT_COLOR, labelsize=9)
    ax.spines['bottom'].set_color(GRID_COLOR)
    ax.spines['left'].set_color(GRID_COLOR)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.15, color=GRID_COLOR)
    
    plt.tight_layout()
    path = f'{CHART_DIR}/briefing_{timestamp}_trend.png'
    fig.savefig(path, dpi=100, facecolor=BG_COLOR, bbox_inches='tight')
    plt.close()
    return path
```

---

## 模板3：主要资产涨跌一览图（热力图/对比图）

```python
def plot_asset_heatmap(categories, items):
    """
    categories: ['股指', '汇率', '商品']
    items: [('资产名', 涨跌幅%), ...] 按类别分组
    """
    fig, axes = plt.subplots(1, len(categories), figsize=(12, 4))
    fig.patch.set_facecolor(BG_COLOR)
    
    for ax, cat, group in zip(axes, categories, items):
        ax.set_facecolor(BG_COLOR)
        names = [g[0] for g in group]
        values = [g[1] for g in group]
        
        colors = [UP_COLOR if v >= 0 else DOWN_COLOR for v in values]
        bars = ax.barh(names, values, color=colors, height=0.5, edgecolor='white', linewidth=0.3)
        
        ax.set_title(cat, fontproperties=font_prop, color=TEXT_COLOR, fontsize=11, fontweight='bold')
        ax.tick_params(colors=TEXT_COLOR, labelsize=7)
        ax.set_xlim(-max(abs(v) for v in values)*1.3, max(abs(v) for v in values)*1.3)
        ax.axvline(0, color='gray', linewidth=0.5)
        ax.spines['bottom'].set_color(GRID_COLOR)
        ax.spines['left'].set_color(GRID_COLOR)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(axis='x', alpha=0.1, color=GRID_COLOR)
        
        for bar, v in zip(bars, values):
            offset = 0.15 if v >= 0 else -0.15
            ax.text(bar.get_width() + offset, bar.get_y() + bar.get_height()/2,
                    f'{v:+.2f}%', va='center', fontsize=7,
                    color=UP_COLOR if v >= 0 else DOWN_COLOR)
    
    plt.tight_layout()
    path = f'{CHART_DIR}/briefing_{timestamp}_all.png'
    fig.savefig(path, dpi=100, facecolor=BG_COLOR, bbox_inches='tight')
    plt.close()
    return path
```

---

## 模板4：黄金/原油5日趋势图

```python
def plot_commodity_trend(data_dict, title='黄金/原油5日趋势'):
    fig, ax1 = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor(BG_COLOR)
    ax1.set_facecolor(BG_COLOR)
    
    ax2 = ax1.twinx()
    ax2.set_facecolor(BG_COLOR)
    
    # 黄金 - 左轴
    gold_dates = [p[0] for p in data_dict.get('黄金', [])]
    gold_values = [p[1] for p in data_dict.get('黄金', [])]
    if gold_values:
        line1, = ax1.plot(range(len(gold_values)), gold_values, color='#ffd700',
                          linewidth=2.5, marker='o', markersize=4, label='黄金 ($/oz)')
        ax1.set_ylabel('黄金 ($/oz)', color='#ffd700', fontsize=10)
        ax1.tick_params(axis='y', labelcolor='#ffd700')
    
    # 原油 - 右轴
    oil_dates = [p[0] for p in data_dict.get('WTI原油', [])]
    oil_values = [p[1] for p in data_dict.get('WTI原油', [])]
    if oil_values:
        line2, = ax2.plot(range(len(oil_values)), oil_values, color='#00bcd4',
                          linewidth=2.5, marker='s', markersize=4, label='WTI原油 ($/bbl)')
        ax2.set_ylabel('原油 ($/bbl)', color='#00bcd4', fontsize=10)
        ax2.tick_params(axis='y', labelcolor='#00bcd4')
    
    ax1.set_title(title, fontproperties=font_prop, color=TEXT_COLOR, fontsize=14, fontweight='bold')
    ax1.tick_params(colors=TEXT_COLOR, labelsize=9)
    ax2.tick_params(colors=TEXT_COLOR, labelsize=9)
    
    # 合并图例
    lines = [l for l in [line1, line2] if l]
    labels = [l.get_label() for l in lines]
    if lines:
        ax1.legend(lines, labels, prop=font_prop, facecolor=SUB_BG, labelcolor=TEXT_COLOR)
    
    ax1.grid(alpha=0.15, color=GRID_COLOR)
    ax1.spines['bottom'].set_color(GRID_COLOR)
    ax1.spines['left'].set_color(GRID_COLOR)
    ax2.spines['right'].set_color(GRID_COLOR)
    
    plt.tight_layout()
    path = f'{CHART_DIR}/briefing_{timestamp}_commodity.png'
    fig.savefig(path, dpi=100, facecolor=BG_COLOR, bbox_inches='tight')
    plt.close()
    return path
```

---

## VIX 波动率

```python
def plot_vix(points, title='VIX恐慌指数'):
    dates = [p[0] for p in points]
    values = [p[1] for p in points]
    
    fig, ax = plt.subplots(figsize=(10, 4))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    
    # 填色区域
    ax.fill_between(range(len(values)), values, alpha=0.3, color='#ff6b6b')
    ax.plot(range(len(values)), values, color='#ff6b6b', linewidth=2, marker='o', markersize=3)
    
    # 参考线
    ax.axhline(20, color='gray', linestyle='--', alpha=0.5, linewidth=0.8, label='恐慌阈值 (20)')
    ax.axhline(30, color='red', linestyle='--', alpha=0.3, linewidth=0.8, label='高恐慌 (30)')
    
    ax.set_title(title, fontproperties=font_prop, color=TEXT_COLOR, fontsize=14, fontweight='bold')
    ax.legend(prop=font_prop, facecolor=SUB_BG, labelcolor=TEXT_COLOR, fontsize=8)
    ax.tick_params(colors=TEXT_COLOR, labelsize=9)
    ax.grid(alpha=0.1, color=GRID_COLOR)
    
    plt.tight_layout()
    path = f'{CHART_DIR}/briefing_{timestamp}_vix.png'
    fig.savefig(path, dpi=100, facecolor=BG_COLOR, bbox_inches='tight')
    plt.close()
    return path
```

> **提示：** 所有图表保存后返回绝对路径，配合 `MEDIA:` 前缀在简报中推送。
