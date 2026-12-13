# Hermes 升级情报简报生成管道

## 概览

官方完整简报管道，生成**分类卡片式情报简报**（非线性 git log 列表），含指标卡、模块化变更卡片、CEO 研判区。

## 管道组件

| 组件 | 路径 | 职责 |
|------|------|------|
| 生成器 | `~/workspace/gen_upgrade_briefing.py` | 读 `git log OLD..NEW`，按模块归类抽取高价值 fix/feat，渲染 1080px 深底 HTML |
| 编排器 | `~/workspace/upgrade_briefing_and_push.sh` | 调用生成器 → Chrome headless 截图 → PIL 裁剪 → `hermes send -t weixin MEDIA:<png>` |
| 裁剪器 | `~/workspace/crop_briefing.py` | 自底向上扫描非背景像素，裁掉底部纯背景留 28px 边距 |
| 推送 | `hermes send -t weixin "MEDIA:<path>"` | 微信投递图片附件 |

## 生成器逻辑（`gen_upgrade_briefing.py`）

### 数据源
- `git -C ~/.hermes/hermes-agent log --no-merges OLD..NEW`
- 全量统计：total commits、fix/feat/refactor 计数、去重 authors、git describe 标签
- 调度器相关计数：`scheduler` 关键词

### 噪音过滤
- 固定剔除：`chore`、`attribution`、`entropicmem`、`OrcaSlicer`、`plugin-catalog`、`catalog`（不区分大小写）

### 高价值模块归类（按优先级，每模块取 top 3）
1. **🗂️ provider / keyless 清理** — `keyless`、`provider`、`OpenRouter`、`Zen`、`Go selector`
2. **📬 cron / 投递链路** — `cron`、`deliver`、`dispatch`、`scheduler`
3. **🖥️ Desktop / 桌面端** — `desktop`、`GUI`、`tray`、`window`
4. **🧠 memory / 会话** — `memory`、`session`、`compaction`、`context`
5. **📦 工具 / CLI / TTS** — `cli`、`tool`、`tts`、`voice`、`gateway`、`profile`、`mcp`

### 输出结构
- **指标行**：4 卡片（total commits、fix 提交、贡献者、cron/scheduler 相关）
- **分类卡片**：每模块 1 卡，最多 4 卡，2 列网格
- **其它高价值**：剩余未归类高价值提交，宽卡片
- **CEO 研判区**：4 条红利判读（cron/投递、keyless/provider、本地 patch 共存、核验清单）
- **页脚**：情报来源、执行流程、出品信息

## 编排器流程（`upgrade_briefing_and_push.sh`）

```bash
# 1. 前置校验：Chrome 可执行、venv python 可执行、NEW HEAD 可达
# 2. 生成 HTML
$PY ~/workspace/gen_upgrade_briefing.py OLD NEW HTML
# 3. Chrome headless 渲染（1080x2600）
$CHROME --headless --no-sandbox --disable-gpu --hide-scrollbars \
  --window-size=1080,2600 --screenshot=$TMP_RAW file://$HTML
# 4. PIL 裁剪
$PY ~/workspace/crop_briefing.py $TMP_RAW $PNG
# 5. 推送微信（重试 3 次，间隔 30s）
hermes send -t weixin "MEDIA:$PNG"
```

## 关键参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `OLD` | `0b8dee00fa` | 上次升级后的 commit/tag（可从 `install-stamp.json` 读取） |
| `NEW` | `HEAD` | 当前 HEAD |
| `HTML` | `~/workspace/hermes-upgrade-briefing.html` | 中间产物 |
| `PNG` | `~/workspace/hermes-upgrade-briefing.png` | 最终产物 |
| `CHROME` | `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` | 渲染引擎 |

## 调用入口

### 直接调用（指定区间）
```bash
bash ~/workspace/upgrade_briefing_and_push.sh OLD_COMMIT NEW_COMMIT
```

### 通过包装脚本（自动取 OLD）
```bash
bash ~/workspace/upgrade_and_push_briefing.sh
# 或指定 NEW
bash ~/workspace/upgrade_and_push_briefing.sh OLD_COMMIT NEW_COMMIT
```

> `upgrade_and_push_briefing.sh` 是包装脚本，自动从 `install-stamp.json` 或 `HEAD~20` 推导 OLD，再调用官方管道。

## 用户偏好（硬性）

- **必须生成分类卡片式情报简报**，而非线性 git log 列表
- **1080px 宽、深色背景（`#1a1a1a`）、绿/橙标签**
- **指标卡**：total commits / fix+feat+refactor / 贡献者 / cron相关
- **模块化卡片**：provider/keyless、cron/dispatch、Desktop、memory/session、工具/CLI
- **CEO 研判区**：4 条红利判读（针对日常使用）
- **页脚**：标注“本机 git log 一手统计（gh-proxy 镜像直拉，本地加固 patch 无冲突合回）”
- 推送必须成功，失败重试 3 次（间隔 30s），最终失败保留图片并报错

## 常见坑

| 坑 | 症状 | 规避 |
|----|------|------|
| 脚本名记错 | 找不到 `upgrade_and_push_briefing.sh` | 官方管道脚本名是 `upgrade_briefing_and_push.sh`（注意词序） |
| OLD/NEW 为 tag 而非 commit | `git cat-file` 报错 | 调用前用 `git rev-parse <tag>^{commit}` 转为 commit |
| Chrome 截图名带 `$$` 后缀 | 裁剪器读不到新图 | `crop_briefing.py` 接收 raw 路径参数，不写死文件名 |
| 微信 `ret=-2` session not ready | 推送失败 | 不重试，降级 `hermes send -t qqbot:<chat_id>` 并告知用户微信需先发消息配对 |
| `install-stamp.json` 的 commit 已过期 | 生成 0 commits 简报 | 包装脚本兜底用 `HEAD~20`，且校验 NEW HEAD 可达 |

## 验证清单

- [ ] 生成的 HTML 含 4 个指标卡 + 分类卡片 + CEO 研判区
- [ ] Chrome 截图尺寸 1080x2600
- [ ] 裁剪后高度 < 2600（已去底部空白）
- [ ] 微信推送返回 `Sent to weixin home channel`
- [ ] 图片可在微信直接查看（非文件传输）

---

*来源：2026-11-30 会话实测，官方管道文件均已存在且可用。*

---

## 关联脚本位置速查

```
~/workspace/
├── gen_upgrade_briefing.py      # 生成器
├── upgrade_briefing_and_push.sh  # 编排器（官方管道入口）
├── crop_briefing.py              # 裁剪器
├── upgrade_and_push_briefing.sh  # 包装脚本（供手动调用，自动推导 OLD）
└── briefings/                    # 包装脚本生成的带时间戳产物（官方管道输出固定名）
```