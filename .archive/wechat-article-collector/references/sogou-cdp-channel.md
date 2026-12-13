# 搜狗微信「文章+最新」CDP 通道配方

## 何时用
- 要**近 30 天内**的微信公众号文章（主题如 Hermes Agent）。
- 公开搜索引擎（Tavily/Bing/百度/DDG）对微信文章索引滞后，只能回旧文——此场景先走本通道。
- 本通道能拿到发布几小时到几天内的文章，"按最新排序"即 tsn=3。

## Step 1: 拉起 Chrome CDP（macOS，端口 9225）
```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --remote-debugging-port=9225 "--remote-allow-origins=*" \
  --user-data-dir=/tmp/hermes-sogou-chrome --no-first-run --no-default-browser-check about:blank
```
- **zsh 下 `--remote-allow-origins=*` 必须加引号**，否则 `*` 被当 glob（"no matches found"）进程秒退且不报错。
- Hermes terminal 里启动用 background=true（`&`/`nohup` 会被拒）。
- 验证：`curl -s http://localhost:9225/json/version` 返回 200 + `"Browser": "Chrome/…"` 即就绪。
- `/json/version` 返回 404 = 端口被非 Chrome 僵尸进程（如 Camoufox/Firefox）占用，`lsof -iTCP:9225` 找到并 kill 后重拉。

## Step 2: 驱动搜狗搜索（必须表单提交，不能直连 URL）
1. 打开 `https://weixin.sogou.com/`（拿到 SUID cookie，2s）。
2. JS：`input[type=text]` 赋值关键词 → 勾选 `input[name=tsn][value="3"]`（最新）与 `input[name=type][value="2"]`（文章）→ `form.submit()`。
3. 等 ~6s，校验 `location.href` 含 `weixin?`；被弹回首页 = 触发验证码，**当天停止，不硬闯**。
4. 多关键词之间间隔 ≥4s。
- 直接 `GET /weixin?type=2&query=…` 会被 302 弹回首页（反爬判定无 SUID 上下文的裸查询）。

## Step 3: DOM 解析（结果页）
| 选择器 | 内容 |
|---|---|
| `#main li` | 一条结果 |
| `li h3 a` | 标题 + 搜狗跳转链接（`/link?url=…&token=…`） |
| `li .s2` | 时间（"3小时前" / "1天前" / "昨天" / "2026-9-1"） |
| `li .all-time-y2` | 公众号名 |

时间解析 → days-ago：`\d+小时前`=h/24，`\d+天前`=d，昨天=1，前天=2，`\d{4}-\d{1,2}-\d{1,2}`=与 today 相减。窗口过滤用 days-ago ≤ 30。

## Step 4: 解析真实 URL + 日期仲裁
- 同一 CDP tab 导航到搜狗 `/link` 跳转 URL，等 1.2s 后读 `location.href` → 得到 `mp.weixin.qq.com/s?…`。
- 需要仲裁发布日期时，在 mp 页面 HTML 里正则 `create_time:\s*'?([0-9]{4}-[0-9]{2}-[0-9]{2})` —— 这是唯一权威发布时间。

## Python CDP 连接要点
- 需要 `websocket-client`：系统 `/usr/local/bin/python3` 有，Hermes venv 没有 → 脚本头部加 re-exec（import 失败且 `sys.executable != '/usr/local/bin/python3'` 时 subprocess 切过去跑）。
- 会话骨架：取 `/json/list` 里 `type=page` 目标的 `webSocketDebuggerUrl`；每条 CDP 消息带自增 id 并匹配响应；导航用 `Page.navigate` + 等 `Page.loadEventFired` 事件；取 DOM 用 `Runtime.evaluate`（`returnByValue: true`）。

## 现成脚本
`~/.hermes/scripts/cron_sogou_hermes.py`：自动拉起 Chrome CDP（launch_chrome()）→ 3 关键词节流搜索 → 30 天窗口过滤 → 解析真实 mp URL + 去重 → IMA import_urls 分批（≤10/批）上传「Hermes技巧-2026」。输出 `~/.hermes/cron/hermes-articles/sogou_recent.json`。cron prompt 须钉死 KB_ID 并禁止子 agent 修改。
