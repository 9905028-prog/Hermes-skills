# Cron 任务 no_agent 脚本模式数据采集方案

> 适用环境：Windows + Hermes Agent + 无 Chrome + 无 Tavily API key
> 验证时间：2026-06-09

---

## 背景

Cron 任务默认的 LLM 模式需要加载浏览器或搜索技能，但：
- **浏览器** → 需要 Chrome/Chromium，cron 无 GUI 环境无法启动
- **搜索** → 需要 Tavily/Brave API key，未配置则无法搜索

**no_agent + script 模式** 绕过 LLM 直接运行 Python 脚本，用 `urllib` 从免费数据源抓取数据。

---

## 完整示例：商品期货简报

### 1. 脚本位置

```
~/AppData/Local/hermes/scripts/futures_report.py
```

### 2. 脚本源码

```python
#!/usr/bin/env python
"""
国际商品期货简报 - 数据采集脚本
纯 Python stdlib + urllib，零外部依赖。
stdout = 推送内容，空输出 = 静默。
"""
import urllib.request
import re
import datetime
from html.parser import HTMLParser


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'):
            self.ignore = True

    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.ignore = False

    def handle_data(self, data):
        if not getattr(self, 'ignore', False):
            t = data.strip()
            if t:
                self.text.append(t)


def get_html(url):
    """通用 HTML 抓取函数"""
    req = urllib.request.Request(url, headers={
        'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                       'AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36'),
        'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    })
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read()
        try:
            return raw.decode('utf-8', errors='ignore')
        except:
            return raw.decode('gbk', errors='ignore')


def extract_text(html):
    parser = TextExtractor()
    parser.feed(html)
    return ' '.join(parser.text)


def get_tencent_index(code, name=""):
    """腾讯行情接口 - 免费、无需鉴权"""
    url = f"https://qt.gtimg.cn/q={code}"
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            raw = resp.read().decode('gbk', errors='ignore')
            match = re.search(r'v_\w+="([^"]+)"', raw)
            if match:
                parts = match.group(1).split('~')
                if len(parts) > 4:
                    price, last_close = parts[3], parts[4]
                    p, lc = float(price), float(last_close)
                    cp = round((p - lc) / lc * 100, 2) if lc > 0 else 0
                    arrow = "▴" if cp >= 0 else "▾"
                    return f"{name or parts[1]}：{p:.2f}（{arrow}{abs(cp):.2f}%）"
    except:
        pass
    return None


def scrape_jin10_commodity_news():
    """金十数据 - 商品期货相关新闻抓取"""
    highlights = []
    try:
        html = get_html("https://www.jin10.com/")
        text = extract_text(html)
        keywords = ['原油', '黄金', '白银', '铜', '铝', '锌', '镍',
                     '螺纹', '铁矿石', '大豆', '玉米', '小麦', '白糖',
                     '甲醇', 'PTA', '焦煤', '焦炭', '天然气',
                     '期货', 'OPEC', 'EIA', '美联储', '加息', '降息']
        seen = set()
        for line in text.replace('\xa0', ' ').split(' '):
            line = line.strip()
            if any(k in line for k in keywords) and len(line) > 15 and line not in seen:
                seen.add(line)
                highlights.append(f"  • {line[:150]}")
    except:
        highlights.append("  （数据源暂不可用）")
    return highlights[:10]


def build_report():
    today = datetime.date.today()
    weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    lines = [
        f"📦 商品期货简报 | {today}（{weekdays[today.weekday()]}）",
        f"⏰ {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
        "📊 市场指数",
    ]
    for code, name in [("sh000001", "上证指数"),
                        ("sz399001", "深证成指"),
                        ("sz399006", "创业板指")]:
        r = get_tencent_index(code, name)
        if r:
            lines.append(f"  • {r}")

    lines += ["", "📰 商品期货快讯"]
    lines += scrape_jin10_commodity_news()

    lines += ["", "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
               "数据：金十数据 / 腾讯财经"]
    return '\n'.join(lines)


if __name__ == '__main__':
    print(build_report())
```

### 3. 定时任务配置

```bash
# 创建任务（no_agent 模式）
hermes cron create \
  --name "商品期货简报" \
  --script futures_report.py \
  --no-agent \
  --enabled_toolsets terminal \
  --deliver weixin \
  --schedule "0 10 * * *"

# 手动测试
hermes cron run <job_id>
```

### 4. 输出效果

脚本的 stdout 直接被捕获并推送到微信，格式示例：

```
📦 商品期货简报 | 2026-06-09（周二）
⏰ 2026-06-09 11:08
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 市场指数
  • 上证指数：3975.15（▴0.40%）
  • 深证成指：14951.46（▴0.88%）
  • 创业板指：3857.44（▴1.20%）

📰 商品期货快讯
  • 海关总署：中国5月原油进口3308.1万吨
  • 嘉信研究警告：美联储的加息门槛正不断降低
  • 黄金的"结构性价格地板"...
```

---

## 故障排查

| 问题 | 诊断 | 修复 |
|------|------|------|
| `Script not found` | 脚本路径不对 | 脚本放 `~/AppData/Local/hermes/scripts/` 下 |
| 输出为空 | 脚本 stdout 为空 | no_agent 模式下空 stdout = 静默不推送 |
| HTTP 403/418 | 被 WAF 拦截 | 添加合适的 User-Agent header |
| 编码乱码 | 字符集不对 | 中文网站用 `.decode('gbk')` 或 `chardet` 自动检测 |
| 推送失败 | 微信限流 | 等待几分钟重试，不同任务错开推送时间 |

---

## 数据源稳定性

| 数据源 | 稳定性 | 限制 | 替代方案 |
|--------|--------|------|---------|
| 腾讯行情 `qt.gtimg.cn` | ⭐⭐⭐⭐⭐ | 仅 A 股指数，无期货实时价 | 东方财富 API |
| 金十数据 `jin10.com` | ⭐⭐⭐⭐ | 实时资讯，无精确价格 | 新浪财经 |
| 东方财富 `push2.eastmoney.com` | ⭐⭐⭐⭐⭐ | 全品种行情 | - |
