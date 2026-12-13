# 采集故障排查指南

## 1. create_time 提取失败排查

**现象**：所有文章返回"无发布时间"，采集结果 0 篇

**原因**：
- 微信页面 JS 动态渲染导致 HTML 中无 create_time 字段
- User-Agent 被识别为爬虫

**排查**：
```python
import requests
url = 'https://mp.weixin.qq.com/s/xxx'
H = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15'}
r = requests.get(url, headers=H, timeout=10)
print('create_time found:', 'create_time' in r.text)
# 若 False，尝试：
import re
m = re.search(r"create_time:\s*'?(\d{4})-(\d{2})-(\d{2})", r.text)
print('match:', m.group(0) if m else 'None')
```

## 2. 搜索引擎返回空或日期不准

**现象**：Tavily 返回 0 结果，或日期标签与实际不符

**原因**：
- 微信文章反爬（需 wxticket cookie，curl 直接访问通常 404）
- 搜索引擎索引滞后（Tavily date filter 对微信文章无效）

**应对**：
- 优先用 Hermes `web_search`（基于 Bing 国内镜像，对微信索引更新快于 Tavily）
- 搜索后必须用 create_time 验证，不能依赖搜索结果的时间戳
- 若 web_search 不可用，记录「搜索引擎索引问题」让用户确认是否放宽窗口

## 3. wxticket / weixin110.qq.com 搜索接口已失效

**现象**：`curl https://weixin110.qq.com/cgi-bin/newsearch?...` 返回 404

**原因**：微信官方搜索前端改到 SPA（Next.js），旧接口已下线

**应对**：浏览器自动化（chromedriver/CDP）+ 自动填 cookie 是唯一通路，但稳定性差、易超时；优先走 Tavily/web_search + 本地 create_time 验证

## 4. 浏览器自动化卡死

**现象**：browser_exec 反复超时无响应

**根因诊断（按序查）**：
```bash
# 1) CDP 端点是否正常：404 = 端口被非 Chrome 僵尸占用（如 Camoufox/Firefox，提供不了 CDP 协议）
curl -s http://localhost:9225/json/version   # 正常应返回 Browser 信息
lsof -iTCP:9225 -sTCP:LISTEN                 # 看占用进程
```

**修复**：
```bash
pkill -9 <占用9225的僵尸pid>
# 用真 Chrome 接管 9225（zsh 下 * 必须带引号，否则进程秒退不报错）
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --remote-debugging-port=9225 "--remote-allow-origins=*" \
  --user-data-dir=/tmp/hermes-chrome-profile --no-first-run about:blank   # 用 terminal background=true 启动
```

**bypass 兜底**：浏览器插件修不好时，直接 Python（websocket-client）连 CDP 驱动页面（Page.navigate / Runtime.evaluate），完全绕过 browser_exec——搜狗微信采集脚本即此路线（references/sogou-cdp-channel.md）。
