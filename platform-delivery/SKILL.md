---
name: platform-delivery
description: Delivering files and messages across Hermes messaging platforms (WeChat/iLink, Telegram, etc.) — path restrictions, format limits, and CLI capabilities. Use when sending PDFs, images, documents, or attachments to external platforms.
---

# Platform Delivery

Delivering files and messages from Hermes to external messaging platforms.

## Hermes MEDIA Path Security Policy

Hermes blocks MEDIA directives whose file paths contain:
- **Chinese characters** (or any non-ASCII filename/directory name)
- **Paths outside `~/.hermes/`** (workspace, temp, Downloads, etc.)

**Fix:** Copy the file into `~/.hermes/` with an ASCII-only name first.

```bash
# Wrong: Chinese in path → blocked
MEDIA:/c/Users/workspace/万科_年报.pdf

# Wrong: workspace path → blocked
MEDIA:/c/Users/workspace/wanke_2025.pdf

# Right: copy to .hermes with ASCII name
shutil.copy2(src, r"C:\Users\Administrator\AppData\Local\hermes\wanke_2025.pdf")
MEDIA:/c/Users/Administrator/AppData/Local/hermes/wanke_2025.pdf
```

## MEDIA 投递白名单的 config gate（macOS，先查这里）

Mac 上 MEDIA 指令能否送达，取决于 `config.yaml` 的 **`gateway:` 段**下的 `media_delivery_allow_dirs` 白名单 + `strict` + `trust_recent_files(_seconds)`。文件要么在某个白名单目录内，要么 mtime 落在 recent 窗口内（默认 300s），否则被判 "denied by the delivery policy" 静默丢弃（text 照常发、附件消失，日志只有 WARNING，不报失败——这就是"报成功但图没到"的典型成因）。

```bash
# 1. 查白名单落点（必须读 gateway 段，不是顶层）
python3 -c "import yaml;c=yaml.safe_load(open('$HOME/.hermes/config.yaml'));print(c['gateway'].get('media_delivery_allow_dirs'))"
# 2. 补白名单（用 hermes config set，patch 工具改不了 config.yaml）
hermes config set gateway.media_delivery_allow_dirs /Users/you/workspace
hermes config unset media_delivery_allow_dirs   # 清掉误写到顶层的同名键（顶层键代码不读，留着无意义）
```

- **顶层 `media_delivery_allow_dirs` 不生效**：代码只读 `gateway.media_delivery_allow_dirs`；写到顶层=白名单永远为空。改完用 `hermes config get gateway.media_delivery_allow_dirs` 验证。
- **运行中的 gateway 不热读**：媒体策略在 gateway 启动时桥接进 env。改 config 后，会话内回复直接带 MEDIA 仍走旧 env 被拒；**standalone `hermes send` 每次调用重读 config**，所以改完 config 走 `hermes send "MEDIA:/path"` 立即生效、无需重启。要让"会话内直接发图"也闭环，需外部重启一次 gateway（见 hermes-restart）。

## Hermes Send CLI（macOS 更新）

`hermes send` 在 macOS 上**能发附件**：把 `MEDIA:<路径>` 写进消息正文即可（iLink 平台走 live-adapter 上传，返回 `success` + `context_token_used`）。它每次独立调用、重读 config，是改完白名单后最快可靠的发图通道。

（Windows 早期版本的"仅发文本"限制不适用于当前 macOS iLink 路径。）

```bash
# 发图/附件（macOS/iLink）：MEDIA 写进正文
hermes send --to weixin "升级简报信息图：
MEDIA:/Users/zhangqing/workspace/hermes-upgrade-briefing.png"
```

- `hermes send --file` 只读文本正文，**不**上传附件；附件只能走 `MEDIA:` 正文指令。
- 附件路径须在 `gateway.media_delivery_allow_dirs` 白名单内（或在 recent 窗口内），否则被静默跳过（见上方 config gate）。
- 会话内回复带 MEDIA 被拒且白名单已配好 = 运行中 gateway 用的是旧 env → 走 `hermes send`（每次重读 config）或外部重启 gateway（见 hermes-restart）。

## WeChat / iLink Specifics

- **短消息必须合并成单条气泡（硬性要求，用户多次纠正）**：面向微信的助手回复把所有信息合并进一个紧凑气泡，禁止分节/逐条刷屏。多小节的较长回复会被投递层拆成多条气泡，故控制总长度、少用硬分节。
- **iLink 会话激活（MEDIA 发送前置条件）**：`hermes send --to weixin` 返回 `iLink sendmessage session not ready: ret=-2 errcode=None errmsg=prepare failed` 时，iLink 会话未激活（超时或首次发送）。解法：先发送一条纯文本消息 `hermes send --to weixin "激活"` 激活会话，再重试带 MEDIA 的发送。会话激活后有效期约 30 分钟，超时后需重新激活。
- **File type limits:** Large PDFs (>10MB) may be dropped silently by iLink
- **Rate limiting:** Multiple rapid sends to the same user trigger cooldowns (30s)
- **File path must be ASCII + inside `~/.hermes/`** (see above)
- **`hermes send -t weixin`** delivers to the home channel (configured in `.env` `WEIXIN_HOME_CHANNEL`)
- **`hermes send -t weixin:<chat_id>`** delivers to a specific user
- **Gateway-level sends** (when processing user messages) use `send_document(chat_id, file_path)` with encryption/upload via CDN

## 企业微信 (WeCom Smart Bot) 接入与状态核查

长连接（WebSocket）模式 Smart Bot，**不需要公网回调/URL**：

- **配置**：`.env` 写 `WECOM_BOT_ID` + `WECOM_SECRET`（追加式写入，禁 sed/awk 一行流）；`config.yaml` 的 `plugins.enabled` 加 `platforms/wecom` + `platforms.wecom.enabled: true`。config 变更须外部重启 gateway 才生效（external-supervisor，见 hermes-restart）。
- **核查连接（不要用 `hermes status`）**：网关在线时 `hermes status`、`hermes gateway` 类维护命令会被 state-db-writer-guard 拦截（ps grep 同理措辞命中）。改读两处：`~/.hermes/gateway_state.json` 的 `platforms.wecom.state == connected` + `gateway.log` 的 `✓ wecom connected`。每 30s 一条 `Unrouted websocket payload ... req_id=ping-*` 是**正常保活 ping，不是错误**，勿误报。
- **入站与频道形态**：单聊回调 `chattype='single' chatid=None`，频道/会话键是**发送者用户 ID**（如 `GaoChao`），不是会话/会话ID。`channel_directory.json` 里 wecom 列表为空时，先让对端在企微侧发一条消息登记频道。
- **默认频道（主动投递必需）**：`hermes config set WECOM_HOME_CHANNEL <发送者uid>`（落在 `.env`）。不配则 `hermes send --to wecom` 报 "No home channel set"。配完立即 `hermes send --to wecom "自检"` 验证 `Sent to wecom home channel`。
- **频道定位（用户规定）**：个人版微信 weixin 是唯一默认主频道；飞书/企微仅作附加投递目标——cron 用 `deliver: wecom` / `deliver: feishu` 指到附加目标，不改 weixin 主频道地位。

## General Pitfalls

| Symptom | Root cause | Fix |
|---------|-----------|-----|
| "Skipping unsafe MEDIA directive path" | Path has Chinese chars or is outside `~/.hermes/` | Copy to `~/.hermes/` with ASCII name |
| "hermes send" 附件没附上 | 用了 `--file`（只读文本）或路径不在白名单 | 附件写进正文 `MEDIA:<路径>`，并确认 `gateway.media_delivery_allow_dirs` 含该目录 |
| 微信 never receives file | Large file, rate limit, or silent drop | Check `gateway.log`, retry after 30s cooldown; also verify MEDIA path is ASCII and inside `~/.hermes/` |
| `MEDIA:` 指令被 skip、图不到 | 白名单 `gateway.media_delivery_allow_dirs` 空/误写顶层键，或 gateway 启动早于改 config（旧 env 不热读） | 查 `hermes config get gateway.media_delivery_allow_dirs`；改完走 `hermes send`（每次重读 config）立即生效；详见「config gate」章节 |
| `hermes send` reports "Sent" but image never arrives | Gateway not restarted after `hermes update` — warning: "previous hermes update pulled new code but did not restart running gateways" | Media module is stale; run `hermes gateway restart` from external terminal, then resend |
| `hermes send --to feishu` 返回 Sent 但附件未投递 | Feishu 平台 `hermes send` 的 "Sent" 返回值**不保证** MEDIA 附件实际送达，需 grep 日志确认 | 发送后查 `grep -E "feishu.*MEDIA|Delivering.*MEDIA" ~/.hermes/logs/gateway.log`；无匹配行 = 附件未发出，改用 QQ Bot 或桌面交付 |
| `ret=-2 rate limited` | Too many rapid sends | Space scheduled pushes 30-45 min apart; manual verify-trigger → silence ≥3 min, then ONE trigger, confirm via agent.log `delivered to weixin:` line — never rapid re-triggers (every send and every assistant reply re-arms the 30s window) |
| `iLink sendmessage session not ready: ret=-2` | iLink 会话未激活（超时或首次发送） | 先 `hermes send --to weixin "激活"` 发纯文本激活会话，再重试 MEDIA 发送 |
| `hermes send --file` doesn't attach | CLI only sends text messages | Use `hermes send --to weixin "MEDIA:/path/to/image.png"` in message text instead |
| `No home channel set for wecom` | `WECOM_HOME_CHANNEL` 未设 | `hermes config set WECOM_HOME_CHANNEL <发送者uid>`（单聊键=发送者用户 ID，非 chatid） |
| 企微网关日志刷 `Unrouted websocket payload ... ping-*` | 正常 30s 保活心跳 | 非错误，勿修；连接健康以 `gateway_state.json` `wecom.state=connected` 为准 |
| 想跑 `hermes status` / `hermes gateway` 查状态被拦 | state-db-writer-guard（网关在线时保护 state.db WAL 世代） | 读 `gateway_state.json` + `gateway.log`，不改措辞硬闯 |

## Platform Comparison

| Platform | Direct file attach | Path restriction | Rate limit |
|----------|-------------------|-----------------|------------|
| 微信 (iLink) | Via Gateway `send_document` | ASCII + `~/.hermes/` | 30s cooldown; pushes 30-45 min apart |
| Telegram | Via Gateway | None | High |
| Discord | Via Gateway | None | High |
| Signal | Via Gateway | None | Medium |
| 企业微信 (WeCom Smart Bot) | Via Gateway / `hermes send --to wecom` | 无（文本+附件走网关） | 长连接保活；无 iLink 式 30s 冷却；cron 用 `deliver: wecom` |

## 截长图交付

用户要求"截长图"时，目标是生成一张包含完整报告内容的 PNG 长图，不是文本报告。流程：

1. **渲染 HTML**：单页固定宽度（800px），深色主题，避免 CDN 字体/外链依赖
2. **托管 HTML**：`python -m http.server 8088 --bind 127.0.0.1`（`browser_navigate` 禁止访问 `file:///`）
3. **启动 Chrome CDP**：`--headless=new` + `--remote-allow-origins=*`（Chrome 150+ 必需，否则 WebSocket 返回 403）
4. **截全图**：通过 CDP `Page.captureScreenshot({captureBeyondViewport: true})` 直接生成完整长图，无需手动滚动拼接
5. **交付**：文件路径必须 ASCII + 位于 `~/.hermes/` 内，再用 MEDIA 指令发送

**CDP 截图要点**：
- 先 `Page.enable`，再 `Page.navigate`，轮询 `document.readyState == "complete"`
- 通过 `Runtime.evaluate("JSON.stringify({w:document.body.scrollWidth,h:document.body.scrollHeight})")` 获取页面尺寸
- `Page.captureScreenshot({format:'png', captureBeyondViewport:true})` 一次性截全页

## 交付避坑

| 问题 | 原因 | 解决方案 |
|------|------|---------|
| `browser_navigate file:///` 被拒 | 安全策略禁本地文件 | 用 python http.server 托管 |
| `ws` 连接 403 Forbidden | Chrome 150+ 缺少 `--remote-allow-origins=*` | 启动 Chrome 时加该参数 |
| 微信收到 .md 文件打不开 | 微信不认识 .md 后缀 | 交付时改 .txt / .png / .docx 等常见后缀 |
| 微信收到文件显示"未收到" | 路径不在 `~/.hermes/` 或含中文字符 | 先复制到 `~/.hermes/` 且用 ASCII 文件名 |
| MEDIA 报成功/被 skip，图始终不到（macOS） | 白名单 `gateway.media_delivery_allow_dirs` 空或误写到顶层键 | `hermes config set gateway.media_delivery_allow_dirs <dir>`，清顶层错位键，走 `hermes send` 立即生效；详见上文 config gate |

## See Also

- `~/.hermes/.env` — `WEIXIN_ACCOUNT_ID`, `WEIXIN_TOKEN`, `WEIXIN_BASE_URL`, `WEIXIN_CDN_BASE_URL`
- Hermes gateway adapter: `gateway/platforms/weixin.py` — `send_document()`, `send_image_file()`
- Hermes security: `tools/url_safety.py` — path validation
---

## 🔴 检查点设计

| 阶段 | 检查点 | STOP 条件 |
|------|--------|----------|
| 发送前 | CP-1: 平台连接状态 | 未连接 → 报告不可用 |
| 发送后 | CP-2: 发送结果验证 | 未返回成功状态 → 报告失败 |

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|----------|----------|----------|
| 平台未连接 | disconnected | 先连接平台 |
| 文件格式限制 | 微信不接受 .tar.gz | 改用 .zip |
| 消息限流 | HTTP 429 | 等待 60s 后重试 |
| QQ Bot 连接失败 (invalid appid or secret) | 日志中 `code: 100016`，Hermes 凭证配置正确但 QQ 服务器拒绝 | 直接 curl 测试 bots.qq.com 端点确认是 QQ 服务端问题，不是 Hermes 配置问题；提醒用户去 q.qq.com 后台核查应用状态和密钥 |

## QQ Bot 连接诊断路径（2026-09-21 新增）

当 QQ Bot 出现 `invalid appid or secret` 时，按以下顺序排查：
1. **先确认 Hermes 读取了正确的值**：`grep -E "^QQ_" ~/.hermes/.env`
2. **直接 curl 测试 QQ API**：`curl -s -X POST https://bots.qq.com/app/getAppAccessToken -H 'Content-Type: application/json' -d '{"appId":"<ID>","clientSecret":"<SECRET>"}'`
3. 若 curl 也返回 100016 → 凭证在 QQ 服务端无效，不是 Hermes 问题
   - 可能原因：应用未上线、密钥已被重置、应用被审核拒绝
   - 解决：去 q.qq.com 重新复制最新 AppSecret
4. 若 curl 返回成功但有 access_token → Hermes 网关需要重启以加载新配置

---

## 🚫 反例与黑名单

| 禁止操作 | 正确做法 |
|----------|----------|
| 发送前不检查连接 | 先验证平台已连接 |
| 无视格式限制 | 按平台支持的格式发送 |
| 撞 iLink 限流后连环重发（sleep 30s→重发→再撞） | 静默 ≥3 分钟（期间该 chat 上助手也不回复，每条出站都会重臂 30s 窗口 + 服务端洪泛窗口），单次触发，以 agent.log `delivered to weixin:` 行判定成败，不再重发 |

## 手动验证投递的正确姿势（避免连环失败）

- 手动触发 cron 任务验证投递：`hermes cron run <job_id>` 是阻塞的（等任务跑完才返回，超时被终端切断≠任务失败，任务在 gateway 后台继续）；长任务改用后台进程 + 查 `jobs.json` 的 `last_status`/`last_delivery_error` 与 agent.log 的投递日志。
- 限流判定看错误文本：`blocked_config`=配置错（改 `deliver`/config）、`token missing`=凭证缺（补 `.env`）、`rate limited`=时序问题（静默后单次触发）。只有前两类需要改配置。

---

## 验证清单

- [ ] 目标平台已连接
- [ ] 附件格式符合平台要求
- [ ] 发送返回成功状态

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.6.0 | 2026-10-24 | 新增 iLink 会话激活步骤（`ret=-2 prepare failed` 错误解法：先发纯文本激活会话再重试 MEDIA）；pitfalls 表加 session not ready 行 |
| 1.5.0 | 2026-10-19 | WeChat/iLink 增「短消息合并成单条气泡」硬性要求（多小节长回复被投递层拆成多气泡，故控长度少硬分节），源自用户多次纠正 |
| 1.4.0 | 2026-09-20 | 新增「企业微信 (WeCom Smart Bot) 接入与状态核查」章节（长连接配置、WECOM_HOME_CHANNEL 用发送者 uid、gateway_state.json/gateway.log 替代 hermes status 核查、ping-* 日志为正常保活、weixin 主频道/企微飞书附加目标的频道定位）；pitfalls 与平台对比表各加 wecom 行 |
| 1.3.0 | 2026-09-19 | 新增「MEDIA 投递白名单的 config gate」章节（`gateway.media_delivery_allow_dirs` 误写顶层键不生效、运行中 gateway 不热读、`hermes send` 每次重读 config 立即生效）；更正 macOS 上 `hermes send` 可发 MEDIA 附件；pitfalls 表加白名单被拒行 |
| 1.2.0 | 2026-09-12 | 修正 iLink 限流冷却/间隔数据（15min→30s 冷却+30-45min 错峰）；新增「撞限流后静默≥3min 单次触发」协议与「手动验证投递」章节（`hermes cron run` 阻塞语义、限流错误文本三分类） |
| 1.1.0 | 2026-07-15 | 补充检查点/失败模式/黑名单/验证清单/版本历史 |

